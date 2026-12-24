import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import site_films  # noqa: E402
from video import captions, film, script, speech  # noqa: E402


@pytest.mark.parametrize("written, said", [
    ("Tax is nil up to ₹12.75 lakh.", "Tax is nil up to twelve point seven five lakh rupees."),
    ("It costs ₹1,92,400, or 4.13%.", "It costs one lakh ninety two thousand four hundred rupees, or four point one three percent."),
    ("File by 31 July. Call 1930.", "File by the thirty first of July. Call one nine three zero."),
    ("It takes 181 days, or 1,181 rupees.", "It takes one hundred eighty one days, or one thousand one hundred eighty one rupees."),
    ("From ₹10-15 lakh. Then ₹5 lakhs.", "From ten to fifteen lakh rupees. Then five lakh rupees."),
    ("In 2026-27 the EMI falls", "In twenty twenty six twenty seven the E M I falls."),
])
def test_speech_says_indian_figures(written, said):
    assert speech.spoken(written) == said


def test_sentences_split_without_breaking_figures():
    assert speech.sentences("She earns ₹50,000. ₹9.5 lakh is more! Why?") == ["She earns ₹50,000.", "₹9.5 lakh is more!", "Why?"]


def test_every_chapter_has_a_script_that_matches_the_guide():
    chapters = {p.stem for p in (ROOT / "docs").glob("[0-9][0-9]-*.md")}
    assert chapters | {"00-start-here"} == {p.stem for p in script.all_scripts()}
    assert script.check_all() == {}


def test_a_changed_figure_is_reported():
    data = script.load(script.SCRIPTS / "01-money-basics.json")
    chapter = (ROOT / "docs" / "01-money-basics.md").read_text(encoding="utf-8")
    numbers = (ROOT / "NUMBERS.md").read_text(encoding="utf-8").replace("45%", "42%")
    assert script.problems(data, chapter, numbers) == []
    assert any("45%" in p for p in script.problems(data, chapter.replace("45%", "42%"), numbers))


def _timing(data):
    at, scenes = 0.5, []
    for scene in data["scenes"]:
        rows = []
        for text in speech.sentences(scene["say"]):
            rows.append({"text": text, "start": at, "duration": 3.0})
            at += 3.3
        scenes.append(rows)
    return {"duration": at + 1, "scenes": scenes}


@pytest.mark.parametrize("path", script.all_scripts(), ids=lambda p: p.stem)
def test_every_script_draws(path):
    data = script.load(path)
    page = film.composition(data, _timing(data))
    assert page.count('class="scene clip"') == len(data["scenes"])
    assert 'window.__timelines["main"]' in page


def test_captions_cover_every_word_in_order():
    data = script.load(script.SCRIPTS / "01-money-basics.json")
    cues = captions.cues(_timing(data))
    said = " ".join(s["say"] for s in data["scenes"])
    assert " ".join(text for _, _, text in cues).split() == said.split()
    assert all(a < b for a, b, _ in cues)
    assert all(len(line) <= captions.LINE for _, _, text in cues for line in text.split("\n"))


def test_caption_clock_never_shows_sixty_seconds():
    assert captions._clock(59.9999) == "00:01:00.000" and captions._clock(3725.5) == "01:02:05.500"


def test_player_appears_only_when_the_film_exists(tmp_path, monkeypatch):
    monkeypatch.setenv("FILMS", str(tmp_path))
    assert site_films.film_html("01-x", "X") == ""
    for end in site_films.FILM_FILES:
        (tmp_path / f"01-x{end}").write_text("WEBVTT\n\n00:00:00.500 --> 00:01:41.200 line:88%\nHi\n", encoding="utf-8")
    (tmp_path / "01-x").mkdir()
    (tmp_path / "01-x" / "play.m3u8").write_text("#EXTM3U", encoding="utf-8")
    page = site_films.film_html("01-x", 'A "quoted" title')
    assert "1 min 41 s" in page and "&quot;quoted&quot;" in page and page.index("m3u8") < page.index('type="video/mp4"')
    out = tmp_path / "site"
    assert site_films.copy_films(out) == 1 and (out / "films" / "01-x" / "play.m3u8").is_file()
