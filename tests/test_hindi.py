"""The Hindi version must say what the English says, and the site must have Hindi for everything it prints."""

import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site  # noqa: E402
import check_hindi  # noqa: E402
import share_cards  # noqa: E402
import site_calc  # noqa: E402
import site_share  # noqa: E402
import site_words  # noqa: E402

WORDS = json.loads((ROOT / "hi" / "words.json").read_text(encoding="utf-8"))
PLACE = re.compile(r"\{[a-z]+\}")
FIGURE = re.compile(r"\d+(?:,\d+)*(?:\.\d+)?")
USED = re.compile(r'\b(?:T|W|StarterWords)\("((?:[^"\\]|\\.)*)"')
MADE_BY_SCRIPT = {"month", "months", "year", "years"}  # calc.js builds these from a field's unit


@pytest.fixture(autouse=True)
def back_to_english():
    yield
    site_words.use("en")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """Both languages, built into a spare folder with accounts open and no films."""
    folder = tmp_path_factory.mktemp("sites")
    patch = pytest.MonkeyPatch()
    patch.setattr(build_site, "OUT", folder / "en")
    patch.setattr(build_site, "HINDI_OUT", folder / "hi")
    for name, value in (("FILMS", str(folder / "none")), ("ACCOUNTS", "on"), ("SITE_OWNER", "A Books"), ("SITE_URL", "https://guide.example/")):
        patch.setenv(name, value)
    english = build_site.build()
    build_site.build("hi", english)
    missing = list(site_words.missing)
    config = build_site.hindi_config()
    missing += site_words.missing
    patch.undo()
    return folder, missing, config


def test_every_hindi_page_mirrors_its_english_page():
    assert check_hindi.is_complete()
    assert check_hindi.check(check_hindi.pages()) == {}


def test_the_check_catches_a_changed_figure_a_changed_link_and_a_lost_line():
    english = "- **Lead.** Keep ₹1,50,000 at 7.1% in [PPF](07-investing.md#ppf) for 15 years.\n\nNext.\n"
    hindi = "- **लीड।** ₹1,50,000 को 7.1% पर 15 साल के लिए [PPF](07-investing.md#ppf) में रखें।\n\nआगे।\n"
    assert check_hindi.problems(english, hindi) == []
    assert any("figures differ" in p for p in check_hindi.problems(english, hindi.replace("7.1%", "7.5%")))
    assert any("links differ" in p for p in check_hindi.problems(english, hindi.replace("#ppf", "")))
    assert any("Hindi digits" in p for p in check_hindi.problems(english, hindi.replace("15", "१५")))
    assert check_hindi.problems(english, hindi.replace("\n\nआगे।", ""))
    assert any("not translated" in p for p in check_hindi.problems("Leave it alone through every fall.\n", "Leave it alone through every fall.\n"))


def test_the_site_has_hindi_for_everything_its_tools_print(built):
    _, missing, config = built
    assert missing == []
    assert "language: hi" in config and "- assets/words-hi.js\n" in config and 'site_url: "https://guide.example/hi/"' in config


def test_headings_ticks_and_jobs_keep_the_english_ids(built):
    folder, _, _ = built
    for name in ("09-tax.md", "SELF-INTERVIEW.md", "21-when-a-parent-dies.md", "links.md"):
        english, hindi = ((folder / lang / name).read_text(encoding="utf-8") for lang in ("en", "hi"))
        assert site_words.heading_ids(english) == re.findall(r"^#{1,6} .*\{ #([^ }]+) \}$", hindi, re.M), name
        for mark in (r'data-tick="([0-9a-f]{8})"', r'class="sm-do" id="([^"]+)"', r'<h2 id="([^"]+)"'):
            assert re.findall(mark, english) == re.findall(mark, hindi), (name, mark)
    assert "{ #the-two-regimes }" in (folder / "hi" / "09-tax.md").read_text(encoding="utf-8")


def test_a_hindi_page_that_is_behind_says_so(built, monkeypatch, tmp_path):
    monkeypatch.setattr(check_hindi, "behind", lambda: ["docs/09-tax.md"])
    monkeypatch.setattr(build_site, "OUT", tmp_path / "en")
    monkeypatch.setattr(build_site, "HINDI_OUT", tmp_path / "hi")
    monkeypatch.setenv("FILMS", str(tmp_path / "none"))
    monkeypatch.setenv("SITE_OWNER", "A Books")
    build_site.build("hi", build_site.build())
    assert 'href="../09-tax/" lang="en"' in (tmp_path / "hi" / "09-tax.md").read_text(encoding="utf-8")
    assert 'lang="en" hreflang="en">Read this page' not in (tmp_path / "hi" / "10-retirement.md").read_text(encoding="utf-8")


def test_every_phrase_in_the_scripts_has_hindi():
    used = set(MADE_BY_SCRIPT)
    for script in (ROOT / "site-assets").glob("*.js"):
        used |= {json.loads(f'"{m.group(1)}"') for m in USED.finditer(script.read_text(encoding="utf-8"))}
    assert len(used) > 250
    assert sorted(used - set(WORDS["scripts"])) == []


def test_hindi_phrases_keep_their_blanks_and_figures():
    for part in WORDS.values():
        for english, hindi in part.items():
            assert sorted(PLACE.findall(english)) == sorted(PLACE.findall(hindi)), english
            assert sorted(FIGURE.findall(english)) == sorted(FIGURE.findall(hindi)), english
            assert hindi.strip() and not re.search(r"[\u0966-\u096f]", hindi), english


def test_calculators_name_chapters_by_their_hindi_titles():
    site_words.use("hi")
    for calc in site_calc.CALCULATORS.values():
        title = site_share.page_title((ROOT / "hi" / "docs" / f"{calc.chapter}.md").read_text(encoding="utf-8"))
        assert site_words.t(calc.chapter_title) == title


def test_every_hindi_page_has_its_share_picture():
    site_words.use("hi")
    assert site_share.missing_pictures(share_cards.titles()) == []
