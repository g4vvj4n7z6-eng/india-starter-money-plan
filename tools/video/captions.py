"""WebVTT captions from a script's recorded timings."""

from __future__ import annotations

import textwrap

from . import hindi
from .speech import spoken

LINE = 42
HINDI_LINE = 36  # letter-widths: Hindi letters are wider, and the signs on them take no room


def _clock(seconds: float) -> str:
    whole, thousandths = divmod(round(seconds * 1000), 1000)
    return f"{whole // 3600:02d}:{whole // 60 % 60:02d}:{whole % 60:02d}.{thousandths:03d}"


def wrapped(text: str) -> list[str]:
    """A sentence in lines short enough for a caption."""
    if not hindi.is_hindi(text):
        return textwrap.wrap(text, LINE)
    lines: list[str] = []
    for word in text.split():
        if lines and hindi.width(f"{lines[-1]} {word}") <= HINDI_LINE:
            lines[-1] = f"{lines[-1]} {word}"
        else:
            lines.append(word)
    return lines


def cues(timing: dict) -> list[tuple[float, float, str]]:
    """Up to two short lines at a time, timed by how much of the sentence has been said."""
    result = []
    for sentence in (s for scene in timing["scenes"] for s in scene):
        lines = wrapped(sentence["text"])
        pairs = ["\n".join(lines[i: i + 2]) for i in range(0, len(lines), 2)]
        weights = [len(spoken(p.replace("\n", " "))) for p in pairs]
        at = sentence["start"]
        for text, weight in zip(pairs, weights):
            length = sentence["duration"] * weight / sum(weights)
            result.append((at, at + length, text))
            at += length
    return result


def webvtt(timing: dict) -> str:
    rows = [f"{_clock(a)} --> {_clock(max(a + 0.5, b - 0.02))} line:88%\n{text}\n" for a, b, text in cues(timing)]
    return "WEBVTT\n\n" + "\n".join(rows)
