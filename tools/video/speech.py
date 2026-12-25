"""Rewrites script lines the way they should be said aloud.

Captions keep the written form ("₹12 lakh", "45%"). The voice gets words, so it
cannot misread a figure. Numbers follow the Indian system: lakh and crore.
"""

from __future__ import annotations

import re

from . import hindi

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
        "fifteen sixteen seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORDINALS = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
HELPLINES = {"1930", "14416", "15100", "112", "1098", "181"}
LETTERS = {"PPF", "EPF", "NPS", "SIP", "EMI", "GST", "UPI", "KYC", "HRA", "CTC", "ITR", "LIC", "TDS", "TCS", "RTO", "UAN",
           "RBI", "FD", "NRI", "ATM", "OTP", "ID", "ETF", "SMS", "PF", "NAV", "EDLI", "CVV", "FIR", "PDF", "EV", "HR", "AI"}
WORDS = {"ULIP": "you-lip", "ULIPs": "you-lips", "EMIs": "E M eyes", "SIPs": "S I peas", "PAN": "pan", "SEBI": "Sebi", "RERA": "Rera",
         "CIBIL": "Sibil", "Aadhaar": "Aadhaar", "vs": "versus", "PIN": "pin", "km": "kilometres"}


def number_words(value: int) -> str:
    """Whole numbers in the Indian system, up to 99,99,99,999."""
    for size, name in ((10_000_000, "crore"), (100_000, "lakh"), (1000, "thousand"), (100, "hundred")):
        if value >= size:
            rest = value % size
            return f"{number_words(value // size)} {name}" + (f" {number_words(rest)}" if rest else "")
    if value < 20:
        return ONES[value]
    return TENS[value // 10] + (f" {ONES[value % 10]}" if value % 10 else "")


def figure_words(figure: str) -> str:
    """'1,92,400' or '8.25' in words."""
    whole, _, decimals = figure.replace(",", "").partition(".")
    said = number_words(int(whole))
    return f"{said} point {' '.join(ONES[int(d)] for d in decimals)}" if decimals else said


def ordinal_words(value: int) -> str:
    *start, last = number_words(value).split()
    last = ORDINALS.get(last) or (last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return " ".join([*start, last])


def year_words(year: str) -> str:
    high, low = int(year[:2]), int(year[2:])
    if year.startswith("200"):
        return number_words(int(year))
    return f"{number_words(high)} {number_words(low) if low else 'hundred'}"


def _money(match: re.Match) -> str:
    unit = match.group(2)
    said = figure_words(match.group(1))
    return f"{said} {unit} rupees" if unit else f"{said} rupee{'' if match.group(1) == '1' else 's'}"


def _money_range(match: re.Match) -> str:
    low, high, unit = match.groups()
    return f"{figure_words(low)} to {figure_words(high)} {unit + ' ' if unit else ''}rupees"


HELPLINE = r"(?i:(call|dial|helpline,?(?: is| number)?|on)) "
FIGURE = r"\d(?:[\d,]*\d)?(?:\.\d+)?"
RULES: tuple[tuple[re.Pattern, object], ...] = (
    (re.compile(rf"₹({FIGURE})[-–]₹?({FIGURE})(?: (lakh|crore)s?\b)?"), _money_range),
    (re.compile(rf"(?<=\d)[-–](?={FIGURE}%)"), " to "),
    (re.compile(rf"₹({FIGURE})(?: (lakh|crore)s?\b)?"), _money),
    (re.compile(rf"\$({FIGURE})"), lambda m: f"{figure_words(m.group(1))} dollars"),
    (re.compile(rf"({FIGURE})%"), lambda m: f"{figure_words(m.group(1))} percent"),
    (re.compile(rf"\b(\d{{1,2}}) ({MONTHS})(?: (\d{{4}}))?\b"),
     lambda m: f"the {ordinal_words(int(m.group(1)))} of {m.group(2)}" + (f", {year_words(m.group(3))}" if m.group(3) else "")),
    (re.compile(r"\b(\d+)(?:st|nd|rd|th)\b"), lambda m: ordinal_words(int(m.group(1)))),
    (re.compile(r"\b(20\d\d)-(\d\d)\b"), lambda m: f"{year_words(m.group(1))} {number_words(int(m.group(2)))}"),
    (re.compile(HELPLINE + "(" + "|".join(sorted(HELPLINES, key=len, reverse=True)) + r")\b(?!,\d)"),
     lambda m: f"{m.group(1)} " + " ".join(ONES[int(d)] for d in m.group(2))),
    (re.compile(r"\b((?:19|20)\d\d)\b"), lambda m: year_words(m.group(1))),
    (re.compile(rf"\b{FIGURE}\b"), lambda m: figure_words(m.group(0))),
    (re.compile(r"\b[A-Za-z]+\b"), lambda m: WORDS.get(m.group(0)) or (" ".join(m.group(0)) if m.group(0) in LETTERS else m.group(0))),
)


def spoken(text: str) -> str:
    """The line as the voice should say it, always ending in punctuation."""
    if hindi.is_hindi(text):
        return hindi.spoken(text)
    said = " ".join(text.replace("“", "").replace("”", "").replace("’", "'").split())
    for pattern, replacement in RULES:
        said = pattern.sub(replacement, said)
    return said + "." if said[-1:].isalnum() else said


def sentences(text: str) -> list[str]:
    """Split narration into the pieces that are recorded one at a time."""
    if hindi.is_hindi(text):
        return hindi.sentences(text)
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+(?=[A-Z₹0-9“])", text.strip()) if s.strip()]


def point_in(sentence: str, phrase: str) -> float:
    """How far into a spoken sentence a phrase begins, from 0 to 1."""
    at = sentence.lower().find(phrase.lower())
    if at < 0:
        raise ValueError(f"{phrase!r} is not in {sentence!r}")
    total = len(spoken(sentence))
    return min(len(spoken(sentence[:at])) / total, 1.0) if sentence[:at].strip() else 0.0
