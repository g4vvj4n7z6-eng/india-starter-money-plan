"""The privacy policy must match what the code really does."""

import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import site_privacy  # noqa: E402

STORE = (ROOT / "account" / "store.js").read_text(encoding="utf-8")
PANEL = (ROOT / "site-assets" / "account.js").read_text(encoding="utf-8")
WORDS = {5: "five", 10: "ten", 180: "180", 730: "two years"}


def figure(name: str) -> int:
    return int(re.search(rf"{name} = (\d+)", STORE).group(1))


def test_the_policy_names_who_runs_the_site():
    assert "run by A &amp; B Books." in site_privacy.privacy_page("A & B Books", True)
    with pytest.raises(ValueError):
        site_privacy.privacy_page("", True)


def test_the_policy_only_mentions_accounts_when_they_are_open():
    assert "account" not in site_privacy.privacy_page("", False).lower()


def test_the_time_limits_match_the_account_service():
    page = site_privacy.privacy_page("A Books", True)
    assert f"for up to {WORDS[figure('SESSION_DAYS')]} days" in page
    assert f"works for {WORDS[figure('CODE_MINUTES')]} minutes" in page
    assert f"after {WORDS[figure('MAX_GUESSES')]} wrong tries" in page
    assert f"nobody uses for {WORDS[figure('UNUSED_ACCOUNT_LIFE')]}" in page


def test_the_policy_covers_what_the_browser_and_the_profile_page_do():
    page = site_privacy.privacy_page("A Books", True)
    assert "remembers your email on this device" in page and "Delete my progress" in page and "(profile.md)" in page


def test_people_see_the_policy_before_they_ask_for_a_code():
    assert "By asking for a code" in PANEL and '"privacy/"' in PANEL
    assert 'href="/privacy/"' in (ROOT / "mkdocs.yml").read_text(encoding="utf-8")


def test_no_page_loads_anything_that_tracks_visitors():
    code = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "site-assets").glob("*.js")) + (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    assert not re.search(r"analytics|gtag|beacon|document\.cookie|<iframe", code, re.I)
