"""The words the site's tools print, in the language being built.

English is written in the code. For Hindi, hi/words.json gives each English
phrase its Hindi one: "pages" for these tools and "scripts" for the scripts in
site-assets/. A phrase with no Hindi is noted in `missing`, and the build stops
if there are any, so the two languages cannot drift apart.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

from markdown.extensions.toc import slugify, unique

ROOT = Path(__file__).resolve().parent.parent
WORDS = ROOT / "hi" / "words.json"
LETTER = re.compile(r"[A-Za-z]")
# A figure with a unit, such as "₹59.7 lakh", needs no entry of its own.
UNITS = {"lakh": "लाख", "crore": "करोड़", "Nil": "शून्य"}
ONLY_UNITS = re.compile(r"^(?:[^A-Za-z]|\b(?:" + "|".join(UNITS) + r")\b)+$")
HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")

lang = "en"
missing: list[str] = []
_words: dict[str, dict[str, str]] = {}


def use(language: str) -> None:
    """Choose the language for everything built from here on: "en" or "hi"."""
    global lang, _words
    lang = language
    missing.clear()
    _words = json.loads(WORDS.read_text(encoding="utf-8")) if language != "en" and WORDS.is_file() else {}


def t(text: str) -> str:
    """The phrase in the language being built."""
    if lang == "en" or not LETTER.search(text):
        return text
    found = _words.get("pages", {}).get(text)
    if found:
        return found
    if ONLY_UNITS.match(text):
        return re.sub("|".join(UNITS), lambda m: UNITS[m.group(0)], text)
    if text not in missing:
        missing.append(text)
    return text


def stop() -> str:
    """The mark that ends a sentence."""
    return "।" if lang == "hi" else "."


def lines(text: str) -> str:
    """A block of Markdown, put into the language being built one line at a time."""
    return "\n".join(t(line) if line.strip() else line for line in text.split("\n"))


def scripts() -> dict[str, str]:
    """The phrases the scripts in site-assets/ need."""
    return dict(_words.get("scripts", {}))


def heading_ids(page: str) -> list[str]:
    """The id the site gives each Markdown heading on a page, in order."""
    ids: list[str] = []
    used: set[str] = set()
    in_code = False
    for line in page.split("\n"):
        if line.startswith("```"):
            in_code = not in_code
        match = None if in_code else HEADING.match(line)
        if not match:
            continue
        words = html.unescape(re.sub(r"[*`]", "", LINK.sub(r"\1", re.sub(r"\s*\{[^}]*\}$", "", match.group(2)))))
        ids.append(unique(slugify(words, "-"), used))
        used.add(ids[-1])
    return ids


def pin_ids(english: str, page: str) -> str:
    """Give each heading on a translated page the id of the same heading in English, so links work in both."""
    ids = heading_ids(english)
    made, at, in_code = [], 0, False
    for line in page.split("\n"):
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and HEADING.match(line):
            if at >= len(ids):
                raise ValueError("The translated page has more headings than the English page")
            line = f"{line.rstrip()} {{ #{ids[at]} }}"
            at += 1
        made.append(line)
    if at != len(ids):
        raise ValueError(f"The translated page has {at} headings, but the English page has {len(ids)}")
    return "\n".join(made)
