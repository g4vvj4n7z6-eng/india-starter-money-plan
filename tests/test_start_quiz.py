"""The quiz must always give a sensible, complete reading order."""

import itertools
import json
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = ROOT / "site-assets" / "start-rules.js"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is not installed")

READY = {"age": "25to34", "work": "salary", "debt": "no", "have": ["fund", "health", "life", "nominee"], "soon": []}


def node(code: str, data: object = None) -> object:
    script = f"const s=require({json.dumps(str(RULES))});const d=JSON.parse(require('fs').readFileSync(0,'utf8'));process.stdout.write(JSON.stringify({code}))"
    done = subprocess.run([NODE, "-e", script], input=json.dumps(data), capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(done.stdout)


def chapters(**changes: object) -> list[int]:
    return [item["chapter"] for item in node("s.chaptersFor(d)", {**READY, **changes})]


def test_someone_with_nothing_yet_starts_with_the_base():
    assert chapters(have=[])[:3] == [1, 5, 6]


def test_someone_with_the_base_done_moves_to_investing():
    assert chapters() == [8, 7, 10, 24]


def test_debt_comes_before_investing():
    found = chapters(debt="yes")
    assert found[0] == 12 and not {7, 8, 10} & set(found)


def test_a_death_comes_before_everything_else():
    assert chapters(debt="yes", have=[], soon=["home", "parent"])[:2] == [21, 12]


def test_late_starters_and_retired_people_get_their_chapter():
    assert chapters(age="35to54", have=[])[0] == 11
    retired = chapters(age="55up", work="retired")
    assert retired[0] == 11 and 10 not in retired


def test_each_way_of_earning_changes_the_list():
    assert 2 in chapters(work="self") and 2 not in chapters()
    assert chapters(work="none", age="under25", have=[])[:2] == [1, 4]


def test_missing_life_cover_or_nominee_is_noticed():
    assert 6 in chapters(have=["fund", "health", "nominee"]) and 22 in chapters(have=["fund", "health", "life"])


def test_every_event_leads_to_its_own_chapter():
    [soon] = [q for q in node("s.QUESTIONS") if q["key"] == "soon"]
    firsts = [chapters(soon=[key])[0] for key, _ in soon["options"]]
    assert sorted(firsts) == [3, 13, 14, 15, 16, 17, 18, 19, 20, 21]


def test_every_combination_gives_real_chapters_once():
    questions = {q["key"]: q for q in node("s.QUESTIONS")}
    single = [[key for key, _ in questions[name]["options"]] for name in ("age", "work", "debt")]
    many = {name: [key for key, _ in questions[name]["options"]] for name in ("have", "soon")}
    haves = [list(c) for n in range(5) for c in itertools.combinations(many["have"], n)]
    soons = [[]] + [[key] for key in many["soon"]] + [many["soon"]]
    cases = [dict(zip(("age", "work", "debt", "have", "soon"), case)) for case in itertools.product(*single, haves, soons)]
    exist = {int(p.name[:2]) for p in (ROOT / "docs").glob("[0-9][0-9]-*.md")}
    for case, found in zip(cases, node("d.map(s.chaptersFor)", cases)):
        numbers = [item["chapter"] for item in found]
        assert len(numbers) >= 2 and len(set(numbers)) == len(numbers) and set(numbers) <= exist, case
        assert all(item["why"].endswith(".") for item in found)
