"""Loads and checks the film scripts in videos/.

A script is a list of scenes. Each scene has the words to say (`say`), a `kind`
of picture, and the things that picture shows. `proof` lists text that must
appear word for word in the chapter or in NUMBERS.md, so a film can never say a
figure the guide does not. When the guide changes, the check names the films
that need to be made again.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .props import PROPS
from .speech import point_in, sentences

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "videos"
FIGURE = re.compile(r"₹?\d(?:[\d,]*\d)?(?:\.\d+)?(?: (?:lakh|crore)\b|%)?")

# kind: (fields it needs, fewest items, most items)
KINDS: dict[str, tuple[tuple[str, ...], int, int]] = {
    "open": (("title",), 0, 0),
    "talk": (("who", "bubble"), 0, 0),
    "big": (("value", "label", "prop"), 0, 0),
    "bars": (("title",), 2, 5),
    "versus": ((), 2, 2),
    "steps": ((), 2, 4),
    "split": (("title",), 2, 4),
    "grow": (("title",), 2, 4),
    "myth": (("wrong", "right"), 0, 0),
    "date": (("month", "day", "label"), 0, 0),
    "flow": ((), 2, 3),
    "guard": (("prop", "label"), 2, 4),
    "list": (("title",), 2, 5),
    "close": (("title",), 0, 0),
}
LIMITS = {"title": 60, "label": 44, "value": 16, "bubble": 80, "wrong": 70, "right": 80, "name": 24, "sub": 60}
ITEM_LIMITS = {"label": 26, "value": 16, "sub": 44}
SAY_WORDS = (6, 48)
FILM_WORDS = (170, 265)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def all_scripts() -> list[Path]:
    return sorted(SCRIPTS.glob("[0-9][0-9]-*.json"))


def _anchor_problem(scene: dict, phrase: str) -> bool:
    return not any(phrase.lower() in s.lower() for s in sentences(scene["say"]))


def _plain(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", "").replace("’", "'"))


def problems(script: dict, chapter: str, numbers: str = "") -> list[str]:
    """Everything wrong with a script, as short sentences. Empty means it is ready."""
    found: list[str] = []
    source = _plain(chapter + "\n" + numbers)
    scenes = script.get("scenes", [])
    if not scenes or scenes[0].get("kind") != "open" or scenes[-1].get("kind") != "close":
        found.append("must start with an 'open' scene and end with a 'close' scene")
    for number, scene in enumerate(scenes, 1):
        where = f"scene {number}"
        kind = scene.get("kind")
        if kind not in KINDS:
            found.append(f"{where}: unknown kind {kind!r}")
            continue
        needs, fewest, most = KINDS[kind]
        items = scene.get("items", [])
        found += [f"{where}: {kind} needs '{f}'" for f in needs if not scene.get(f)]
        if not fewest <= len(items) <= most:
            found.append(f"{where}: {kind} takes {fewest} to {most} items, not {len(items)}")
        if number > 1 and kind == scenes[number - 2].get("kind"):
            found.append(f"{where}: {kind} twice in a row")
        words = len(scene.get("say", "").split())
        if not SAY_WORDS[0] <= words <= SAY_WORDS[1]:
            found.append(f"{where}: {words} words to say, outside {SAY_WORDS}")
        for sentence in sentences(scene.get("say", "")):
            if len(sentence.split()) > 24:
                found.append(f"{where}: sentence too long to say: {sentence!r}")
        found += [f"{where}: '{k}' is over {n} characters" for k, n in LIMITS.items() if len(str(scene.get(k, ""))) > n]
        found += [f"{where}: item '{k}' is over {n} characters: {i.get(k)!r}" for i in items for k, n in ITEM_LIMITS.items() if len(str(i.get(k, ""))) > n]
        drawings = [scene.get("prop"), scene.get("who"), *(i.get("prop") for i in items)]
        found += [f"{where}: no drawing called {d!r}" for d in drawings if d and d not in PROPS]
        found += [f"{where}: '{a}' is not in the words said" for a in [scene.get("at"), *(i.get("at") for i in items)] if a and _anchor_problem(scene, a)]
        found += [f"{where}: proof not in the chapter: {p!r}" for p in scene.get("proof", []) if _plain(p) not in source]
        shown = " ".join(str(v) for v in [*(scene.get(k, "") for k in ("say", "title", "label", "value", "bubble", "wrong", "right", "sub")),
                                          *(i.get(k, "") for i in items for k in ("label", "value", "sub"))])
        proof = _plain(" ".join(scene.get("proof", [])))
        for figure in sorted(set(FIGURE.findall(shown))):
            if (figure.startswith("₹") or figure.endswith("%")) and figure not in proof and figure not in scene.get("illustrative", []):
                found.append(f"{where}: {figure} has no proof")
    said = sum(len(s.get("say", "").split()) for s in scenes)
    if not FILM_WORDS[0] <= said <= FILM_WORDS[1]:
        found.append(f"{said} words said in all, outside {FILM_WORDS}")
    return found


def check_all() -> dict[str, list[str]]:
    """Problems for every script, by file name. Scripts without problems are left out."""
    numbers = (ROOT / "NUMBERS.md").read_text(encoding="utf-8")
    result = {}
    for path in all_scripts():
        source = ROOT / "docs" / f"{path.stem}.md"
        chapter = source.read_text(encoding="utf-8") if source.is_file() else "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / "docs").glob("*.md")))
        found = problems(load(path), chapter, numbers)
        if found:
            result[path.name] = found
    return result


def anchor_time(scene: dict, timing: list[dict], phrase: str) -> float:
    """When a phrase is said, in seconds from the start of the film."""
    for spoken in timing:
        if phrase.lower() in spoken["text"].lower():
            return spoken["start"] + point_in(spoken["text"], phrase) * spoken["duration"]
    raise ValueError(f"{phrase!r} is not said in this scene")
