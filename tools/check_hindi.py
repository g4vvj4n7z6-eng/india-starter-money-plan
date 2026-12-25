"""Check that each Hindi page still says what its English page says.

The pages in hi/ mirror the English pages line by line (see hi/STYLE.md). This
compares every line pair: the kind of line, the figures, the links and the
fixed lines the site looks for. It cannot judge the Hindi itself, but a changed
figure, a dropped bullet or a broken link never gets past it.

    python tools/check_hindi.py                    # every page
    python tools/check_hindi.py hi/docs/09-tax.md  # some pages
    python tools/check_hindi.py --stamp            # after updating: record which English text each page was made from

Each page's English text is recorded in hi/made-from.json. A Hindi page whose
English page has changed since is "behind": the site says so on that page.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HINDI = ROOT / "hi"
MADE_FROM = HINDI / "made-from.json"
ROOT_PAGES = ("README.md", "GLOSSARY.md", "NUMBERS.md", "SELF-INTERVIEW.md", "SOURCES.md")

# English line start: what the Hindi line has to start with.
FIXED = {
    "[Back to the guide](": "[गाइड पर वापस](",
    "## Where to do this": "## यह कहाँ करें",
    "| When | What |": "| कब | क्या |",
    "> **Educational only.**": "> **केवल जानकारी के लिए।**",
    "**Figures last checked: ": "**आँकड़े आखिरी बार जाँचे गए: ",
    "## The short version": "## संक्षेप में",
    "## How to use it": "## इसे कैसे इस्तेमाल करें",
    "## The guide": "## गाइड",
    "## Licence": "## लाइसेंस",
    "- Rather watch than read?": "- पढ़ने के बजाय देखना चाहेंगे?",
}

# Each README points at the other one, so this pair of lines is not compared.
OTHER_LANGUAGE = ("Also in Hindi: ", "अंग्रेज़ी में भी: ")

TARGET = re.compile(r"\]\(([^)\s]+)\)")
NUMBER = re.compile(r"\d+(?:,\d+)*(?:\.\d+)?")
CODE = re.compile(r"`[^`]*`")
DEVANAGARI = re.compile(r"[\u0900-\u097f]")
HINDI_DIGIT = re.compile(r"[\u0966-\u096f]")
# Letters of any other script, such as Bengali or Khmer, slip in as look-alikes of Hindi letters.
STRAY = re.compile(r"[\u0370-\u08ff\u0980-\u1fff\u2c00-\ua8df\ua900-\ufaff]")
LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
LEAD = re.compile(r"^\s*- \*\*([^*]+)\*\*")


def pages() -> list[str]:
    """Every page that has a Hindi version to keep: 'README.md', 'docs/01-money-basics.md', ..."""
    return list(ROOT_PAGES) + [f"docs/{p.name}" for p in sorted((ROOT / "docs").glob("[0-9][0-9]-*.md"))]


def kind(line: str) -> str:
    text = line.strip()
    if not text:
        return "blank"
    if text.startswith("```"):
        return "code fence"
    heading = re.match(r"^(#{1,6}) ", line)
    if heading:
        return f"heading {len(heading.group(1))}"
    indent = len(line) - len(line.lstrip())
    if re.match(r"^\s*- \[ \] ", line):
        return f"checklist item, indent {indent}"
    if re.match(r"^\s*- ", line):
        return f"bullet, indent {indent}"
    if re.match(r"^\s*\d+\. ", line):
        return f"numbered item, indent {indent}"
    if text.startswith("|"):
        return f"table row with {text.count('|') - 1} cells"
    if text.startswith(">"):
        return "quote"
    if re.match(r"^\*\*[^*]+\*\*$", text):
        return "bold line"
    return "paragraph"


def _figures(line: str) -> Counter:
    return Counter(NUMBER.findall(TARGET.sub("]()", CODE.sub("", line))))


def _line_problems(english: str, hindi: str, glossary: bool) -> list[str]:
    found = []
    if english.startswith(OTHER_LANGUAGE[0]):
        return [] if hindi.startswith(OTHER_LANGUAGE[1]) else [f"must start with: {OTHER_LANGUAGE[1]}"]
    if kind(english) != kind(hindi):
        return [f"is a {kind(hindi)}, but the English line is a {kind(english)}"]
    if kind(english) == "blank":
        return found
    if re.fullmatch(r"[|\-: ]+", english.strip()) and english.strip() != hindi.strip():
        found.append("table separator differs from the English")
    if Counter(TARGET.findall(english)) != Counter(TARGET.findall(hindi)):
        found.append("links differ: the part in round brackets must stay exactly as in English")
    if _figures(english) != _figures(hindi):
        only_en, only_hi = _figures(english) - _figures(hindi), _figures(hindi) - _figures(english)
        found.append(f"figures differ (English only: {sorted(only_en.elements())}, Hindi only: {sorted(only_hi.elements())})")
    for sign in ("₹", "%", "**"):
        if english.count(sign) != hindi.count(sign):
            found.append(f"'{sign}' appears {english.count(sign)} times in English and {hindi.count(sign)} in Hindi")
    if Counter(CODE.findall(english)) != Counter(CODE.findall(hindi)):
        found.append("text inside backticks differs")
    if HINDI_DIGIT.search(hindi):
        found.append("uses Hindi digits (०-९): use 0-9")
    stray = sorted(set(STRAY.findall(hindi)) - set(STRAY.findall(english)))
    if stray:
        found.append(f"has letters that are neither Hindi nor English: {' '.join(stray)}")
    for start, wanted in FIXED.items():
        if english.startswith(start) and not hindi.startswith(wanted):
            found.append(f"must start with: {wanted}")
    lead = LEAD.match(english)
    if glossary and lead and (not LEAD.match(hindi) or LEAD.match(hindi).group(1) != lead.group(1)):
        found.append(f"the bold term must stay as in English: **{lead.group(1)}**")
    words = TARGET.sub("]()", CODE.sub("", english))
    if len(LATIN_WORD.findall(words)) >= 4 and not re.fullmatch(r"[|\-: ]+", english.strip()):
        if english.strip() == hindi.strip():
            found.append("is not translated")
        elif not DEVANAGARI.search(hindi):
            found.append("has no Hindi in it")
    return found


def problems(english: str, hindi: str, name: str = "") -> list[str]:
    """Everything wrong with one Hindi page, as 'line N: what'."""
    en_lines, hi_lines = english.rstrip("\n").split("\n"), hindi.rstrip("\n").split("\n")
    found = []
    if len(en_lines) != len(hi_lines):
        found.append(f"has {len(hi_lines)} lines, but the English page has {len(en_lines)}. Lines below are compared in order, so the first mismatch is near the missing or extra line.")
    in_code = False
    for number, (en, hi) in enumerate(zip(en_lines, hi_lines), start=1):
        if in_code and not en.strip().startswith("```"):
            if en != hi:
                found.append(f"line {number}: code must stay exactly as in English")
            continue
        if en.strip().startswith("```"):
            in_code = not in_code
        for problem in _line_problems(en, hi, glossary=name.endswith("GLOSSARY.md")):
            found.append(f"line {number}: {problem}")
        if len(found) > 40:
            found.append("(stopped after 40 problems)")
            break
    return found


def fingerprint(english: str) -> str:
    return hashlib.sha256(english.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:16]


def made_from() -> dict[str, str]:
    return json.loads(MADE_FROM.read_text(encoding="utf-8")) if MADE_FROM.is_file() else {}


def behind() -> list[str]:
    """Hindi pages whose English page has changed since they were last brought in step."""
    stamps = made_from()
    return [name for name in pages() if (HINDI / name).is_file() and stamps.get(name) != fingerprint((ROOT / name).read_text(encoding="utf-8"))]


def is_complete() -> bool:
    return all((HINDI / name).is_file() for name in pages())


def check(names: list[str]) -> dict[str, list[str]]:
    report = {}
    for name in names:
        hindi = HINDI / name
        if not hindi.is_file():
            report[name] = ["has no Hindi page yet"]
            continue
        found = problems((ROOT / name).read_text(encoding="utf-8"), hindi.read_text(encoding="utf-8"), name)
        if found:
            report[name] = found
    return report


def main(args: list[str]) -> int:
    stamp = "--stamp" in args
    chosen = [a.replace("\\", "/").removeprefix("hi/") for a in args if not a.startswith("--")] or pages()
    report = check(chosen)
    for name, found in report.items():
        print(f"hi/{name}")
        for problem in found:
            print(f"  {problem}")
    if report:
        print(f"{len(report)} of {len(chosen)} pages need fixing")
        return 1
    if stamp:
        stamps = {**made_from(), **{name: fingerprint((ROOT / name).read_text(encoding="utf-8")) for name in chosen}}
        MADE_FROM.write_text(json.dumps(dict(sorted(stamps.items())), indent=1) + "\n", encoding="utf-8", newline="\n")
    late = [name for name in behind() if name in chosen]
    print(f"{len(chosen)} pages match their English pages" + (f"; {len(late)} are behind the English text: {', '.join(late)}. Update them, then run with --stamp." if late else ""))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
