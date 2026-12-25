"""Puts each chapter's film on its page.

The films are not kept in the repository. When the folder named by the FILMS
environment variable (default: films/) holds a chapter's film, the page shows a
player; when it does not, the page is simply without one.

Each film is offered twice: cut into short pieces with a playlist, which iPhones
need because the host sends whole files only, and as one ordinary video file.
"""

from __future__ import annotations

import html
import os
import re
import shutil
from pathlib import Path

import site_words
from site_words import t

ROOT = Path(__file__).resolve().parent.parent
CUE_END = re.compile(r"--> (\d\d):(\d\d):(\d\d)\.\d+")
FILM_FILES = (".mp4", ".webp", ".vtt")


LABELS = {"en": "English", "hi": "हिंदी"}


def films_folder(lang: str = "") -> Path:
    """Where a language's films are kept. English ones are in the folder itself, another language's in a folder named after it."""
    home = Path(os.environ.get("FILMS") or ROOT / "films")
    lang = lang or site_words.lang
    return home if lang == "en" else home / lang


def has_film(stem: str, lang: str = "") -> bool:
    folder = films_folder(lang)
    return all((folder / f"{stem}{end}").is_file() for end in FILM_FILES) and (folder / stem / "play.m3u8").is_file()


def length_words(captions: str) -> str:
    """'1 min 40 s' from the last caption's end time."""
    hours, minutes, seconds = (int(x) for x in CUE_END.findall(captions)[-1])
    minutes += 60 * hours
    return t("{minutes} min {seconds} s").format(minutes=minutes, seconds=seconds) if minutes else t("{seconds} s").format(seconds=seconds)


def film_html(stem: str, title: str) -> str:
    """The player for one page, or nothing when the film has not been made.

    A page in another language shows the film in that language when there is one, and the English film, with a note, when there is not.
    """
    lang = site_words.lang if has_film(stem) else "en"
    if not has_film(stem, lang):
        return ""
    captions = (films_folder(lang) / f"{stem}.vtt").read_text(encoding="utf-8")
    name = html.escape(title, quote=True)
    root = f"films/{stem}" if lang == site_words.lang else f"../films/{stem}"  # the English films sit one folder above another language's pages
    note = "" if lang == site_words.lang else " " + t("The film and its captions are in English.")
    return (
        '<figure class="sm-film">'
        f'<video controls playsinline preload="none" poster="{root}.webp" width="1920" height="1080" aria-label="{t("Film: {name}").format(name=name)}">'
        f'<source src="{root}/play.m3u8" type="application/vnd.apple.mpegurl">'
        f'<source src="{root}.mp4" type="video/mp4">'
        f'<track kind="captions" src="{root}.vtt" srclang="{lang}" label="{LABELS[lang]}" default>'
        "</video>"
        "<figcaption>" + t("<strong>Watch instead of reading.</strong> {length}, with captions. The voice is computer-made.").format(length=length_words(captions)) + note + "</figcaption></figure>"
    )


def copy_films(out: Path) -> int:
    """Copy every finished film of the language being built into the site. Returns how many there were."""
    folder = films_folder()
    stems = [p.stem for p in sorted(folder.glob("*.vtt")) if has_film(p.stem)] if folder.is_dir() else []
    for stem in stems:
        shutil.copytree(folder / stem, out / "films" / stem)
        for end in FILM_FILES:
            shutil.copy(folder / f"{stem}{end}", out / "films" / f"{stem}{end}")
    return len(stems)
