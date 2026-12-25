"""Checklist items need steady, unique ids, and the progress page must list every chapter."""

import json
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site  # noqa: E402
import site_profile  # noqa: E402
import site_progress  # noqa: E402

RULES = (ROOT / "site-assets" / "progress-rules.js").read_text(encoding="utf-8")


def test_an_item_keeps_its_id_when_it_moves_or_gains_a_link():
    assert site_progress.item_id("A will  written") == site_progress.item_id("A [will](x.md) written")
    assert site_progress.page_key("03-first-salary.md") == site_progress.page_key("09-first-salary.md") == "first-salary"


def test_items_are_marked_and_other_bullets_are_not():
    text = site_progress.mark_items("- plain\n- [ ] Tick [me](a.md)\n")
    assert text == f'- plain\n- [ ] <span class="sm-tick" data-tick="{site_progress.item_id("Tick me")}">Tick [me](a.md)</span>\n'


def test_every_page_has_unique_ids_the_server_accepts():
    key = re.compile(re.search(r"KEY = /(.+)/;", RULES).group(1))
    limit = int(re.search(r"MAX_ITEMS = (\d+)", RULES).group(1))
    pages = build_site.progress_pages()
    names = [site_progress.page_key(name) for name, *_ in pages]
    assert len(set(names)) == len(names)
    total = 0
    for name, _, _, text in pages:
        ids = site_progress.item_ids(text)
        assert len(set(ids)) == len(ids), name
        assert key.match(f"done:{site_progress.page_key(name)}")
        assert all(key.match(f"tick:{site_progress.page_key(name)}:{i}") for i in ids)
        total += len(ids) + 1
    assert total < limit / 2


def test_the_progress_page_lists_every_chapter():
    page = site_progress.progress_page(build_site.progress_pages())
    rows = json.loads(re.search(r'id="sm-progress-data">(.+?)</script>', page).group(1))
    assert [r["number"] for r in rows if r["number"]] == list(range(1, len(list((ROOT / "docs").glob("[0-9][0-9]-*.md"))) + 1))
    with_lists = {r["key"] for r in rows if r["items"]}
    assert {"first-salary", "having-a-baby", "when-a-parent-dies", "yearly-routine", "self-interview"} <= with_lists


def test_the_page_only_mentions_accounts_when_they_are_open():
    pages = build_site.progress_pages()
    closed, opened = site_progress.progress_page(pages), site_progress.progress_page(pages, has_accounts=True)
    assert "account" not in closed.split('<script type="application/json"')[0].lower()
    assert 'data-accounts="on"' in opened and "What an account keeps" in opened


def test_the_profile_page_has_every_way_to_take_or_delete_the_data():
    page = site_profile.profile_page(build_site.progress_pages())
    assert 'data-account="full"' in page and "../privacy/" in page
    panel = (ROOT / "site-assets" / "account.js").read_text(encoding="utf-8")
    for button in ("Sign out", "Sign out my other devices", "Download my data", "Delete my progress", "Delete my account"):
        assert f'"{button}"' in panel, button


def test_the_email_is_forgotten_on_sign_out():
    script = (ROOT / "site-assets" / "progress.js").read_text(encoding="utf-8")
    assert re.search(r"if \(!on\) \[[^\]]*EMAIL[^\]]*\]\.forEach", script)


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node 24")
def test_the_account_server():
    done = subprocess.run(["node", "--test", "tests/account/*.test.js"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stdout[-3000:]
