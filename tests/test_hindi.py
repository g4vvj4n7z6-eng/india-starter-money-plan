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


# ---- the films ----

import check_hindi_films  # noqa: E402
import site_films  # noqa: E402
from video import captions, film, hindi, script, speech  # noqa: E402


@pytest.mark.parametrize("written, said", [
    ("₹12.75 लाख तक टैक्स नहीं लगता।", "बारह दशमलव सात पाँच लाख रुपये तक टैक्स नहीं लगता।"),
    ("इसकी कीमत ₹1,92,400 है, यानी 4.13%।", "इसकी कीमत एक लाख बानवे हज़ार चार सौ रुपये है, यानी चार दशमलव एक तीन प्रतिशत।"),
    ("31 जुलाई तक भरें। 1930 पर कॉल करें।", "इकतीस जुलाई तक भरें। एक नौ तीन शून्य पर कॉल करें।"),
    ("₹10-15 लाख के बीच, 181 दिन में", "दस से पंद्रह लाख रुपये के बीच, एक सौ इक्यासी दिन में।"),
    ("2026-27 में EMI घटती है और ULIP नहीं", "दो हज़ार छब्बीस सत्ताईस में ई एम आई घटती है और यूलिप नहीं।"),
])
def test_hindi_speech_says_figures_in_hindi_words(written, said):
    assert speech.spoken(written) == said


def test_hindi_narration_splits_into_sentences_and_finds_a_phrase():
    line = "उसकी सैलरी ₹12.75 लाख है। क्या टैक्स लगेगा? नहीं!"
    assert speech.sentences(line) == ["उसकी सैलरी ₹12.75 लाख है।", "क्या टैक्स लगेगा?", "नहीं!"]
    assert 0.2 < speech.point_in("उसकी सैलरी ₹12.75 लाख है।", "₹12.75 लाख") < 0.5


@pytest.mark.parametrize("written, heard", [
    ("₹12.75 लाख तक, 2026-27 के लिए", "12 .75 लाख रुपए तक 2026 -27 के लिए"),
    ("कीमत ₹1,92,400 है, यानी 4.13%", "कीमत एक लाख 92 हजार 400 रुपए है यानी 4 .13 प्रतिशत"),
    ("1930 पर कॉल करें", "एक 930 पर कॉल करें"),
    ("3 से 6 महीने और 150 दिन", "तीन से छे महीने और एक सौ पचास दिन"),
])
def test_a_figure_is_the_same_however_the_listener_writes_it(written, heard):
    assert hindi.figures_heard(speech.spoken(written)) == hindi.figures_heard(heard)
    assert hindi.figures_heard(speech.spoken(written)) != hindi.figures_heard(heard.replace("4 .13", "4 .31").replace("12 .75", "12 .57").replace("930", "390").replace("छे", "सात"))


def test_every_film_has_a_hindi_script_that_mirrors_the_english_one():
    assert check_hindi_films.is_complete()
    assert check_hindi_films.check() == {}


def test_a_changed_figure_in_a_hindi_script_is_reported():
    english = script.load(script.SCRIPTS / "09-tax.json")
    ours = json.loads((check_hindi_films.HINDI_SCRIPTS / "09-tax.json").read_text(encoding="utf-8"))
    assert hindi.problems(ours, english) == []
    ours["scenes"][2]["say"] = ours["scenes"][2]["say"].replace("12.75", "12.57")
    assert any("figures in 'say' differ" in p for p in hindi.problems(ours, english))
    ours["scenes"] = ours["scenes"][:-1]
    assert any("scenes" in p for p in hindi.problems(ours, english))


def _timing(data):
    at, scenes = 0.5, []
    for scene in data["scenes"]:
        rows = []
        for text in speech.sentences(scene["say"]):
            rows.append({"text": text, "start": at, "duration": 3.0})
            at += 3.3
        scenes.append(rows)
    return {"duration": at + 1, "scenes": scenes}


@pytest.mark.parametrize("path", sorted(check_hindi_films.HINDI_SCRIPTS.glob("[0-9][0-9]-*.json")), ids=lambda p: p.stem)
def test_every_hindi_script_draws_and_captions(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    page = film.composition(data, _timing(data))
    assert page.count('class="scene clip"') == len(data["scenes"]) and '<html lang="hi">' in page
    cues = captions.cues(_timing(data))
    assert " ".join(text for _, _, text in cues).split() == " ".join(s["say"] for s in data["scenes"]).split()


def _put_film(folder, stem):
    folder.mkdir(parents=True, exist_ok=True)
    for end in site_films.FILM_FILES:
        (folder / f"{stem}{end}").write_text("WEBVTT\n\n00:00:00.500 --> 00:01:41.200 line:88%\nHi\n", encoding="utf-8")
    (folder / stem).mkdir()
    (folder / stem / "play.m3u8").write_text("#EXTM3U", encoding="utf-8")


def test_a_hindi_page_plays_the_hindi_film_and_falls_back_to_english(tmp_path, monkeypatch):
    monkeypatch.setenv("FILMS", str(tmp_path))
    _put_film(tmp_path, "01-x")
    site_words.use("hi")
    english_only = site_films.film_html("01-x", "X")
    assert 'src="../films/01-x.vtt" srclang="en"' in english_only and "अंग्रेज़ी में हैं" in english_only
    _put_film(tmp_path / "hi", "01-x")
    own = site_films.film_html("01-x", "X")
    assert 'src="films/01-x.vtt" srclang="hi" label="हिंदी"' in own and "अंग्रेज़ी" not in own
    assert site_films.copy_films(tmp_path / "out") == 1 and (tmp_path / "out" / "films" / "01-x" / "play.m3u8").is_file()
    site_words.use("en")
    assert 'src="films/01-x.vtt" srclang="en" label="English"' in site_films.film_html("01-x", "X")


def test_only_the_listeners_known_slip_is_let_through():
    assert hindi.same_figures("6056979", "6056989") and hindi.same_figures("59117", "69117") and hindi.same_figures("39000", "49000")
    for wanted, heard in (("59117", "59118"), ("59117", "79117"), ("58117", "68117"), ("59117", "49117"), ("59117", "591170"), ("12.75", "12.57"), ("75000", "85000")):
        assert not hindi.same_figures(wanted, heard), (wanted, heard)


def test_the_sign_in_code_email_follows_the_page_language():
    panel = (ROOT / "site-assets" / "account.js").read_text(encoding="utf-8")
    mail = (ROOT / "account" / "mail.js").read_text(encoding="utf-8")
    assert 'save.api("POST", "code", { email: email, lang: T.lang })' in panel
    hindi_words = mail[mail.index("  hi: {"):mail.index("export function codeEmail")]
    assert "Starter Money कोड" in hindi_words and 'home: "/hi/"' in hindi_words
    assert not re.search(r"[०-९]", hindi_words) and "${CODE_MINUTES} मिनट" in hindi_words
