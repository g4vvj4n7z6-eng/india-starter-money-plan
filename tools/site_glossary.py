"""Use GLOSSARY.md to explain short forms wherever they appear on the site.

An entry written as '**CTC (cost to company).** Meaning.' gives CTC a hint. The
hint is attached to the first use in each section, so pages stay easy to read.
"""

from __future__ import annotations

import html
import re

import site_words

ENTRY = re.compile(r"^- \*\*([A-Z&]{2,6}) \(([^)]+)\)\.\*\* (.+)$", re.M)
PROTECTED = re.compile(r"(\[[^\]]*\]\([^)]*\)|<[^>]+>|`[^`]*`|\{[^}]*\})")
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def short_forms(glossary: str) -> dict[str, str]:
    """Map each short form to 'Expansion. First sentence of its meaning.'"""
    hints = {}
    for short, expansion, meaning in ENTRY.findall(glossary):
        sentence = re.split(r"(?<=[a-z0-9)])\. |(?<=।) ", LINK.sub(r"\1", meaning))[0].rstrip(".।")
        hints[short] = f"{expansion[0].upper()}{expansion[1:]}. {sentence}{site_words.stop()}"
    return hints


def add_hints(text: str, hints: dict[str, str]) -> str:
    """Mark the first use of each short form in every section of a page."""
    if not hints:
        return text
    word = re.compile(r"(?<![\w&])(" + "|".join(sorted(map(re.escape, hints), key=len, reverse=True)) + r")(s?)(?![\w&])")
    seen: set[str] = set()

    def mark(match: re.Match) -> str:
        short, plural = match.groups()
        if short in seen:
            return match.group(0)
        seen.add(short)
        hint = html.escape(hints[short], quote=True)
        return f'<abbr title="{hint}" tabindex="0">{short}{plural}</abbr>'

    lines = []
    for line in text.split("\n"):
        if line.startswith("## "):
            seen.clear()
        if line.startswith(("#", "<")):
            lines.append(line)
            continue
        parts = PROTECTED.split(line)
        lines.append("".join(p if i % 2 else word.sub(mark, p) for i, p in enumerate(parts)))
    return "\n".join(lines)
