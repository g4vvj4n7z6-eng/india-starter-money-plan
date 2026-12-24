"""Build the site's home page (index.md) from README.md.

The README's chapter table becomes cards grouped by life stage, its intro
becomes a hero, and the rest of the README follows below the cards.
"""

from __future__ import annotations

import html
import pathlib
import re
from dataclasses import dataclass

ROW = re.compile(r"^\| (\d+) \| \[(.+?)\]\(docs/([^)]+)\.md\) \| (.+?) \|\s*$")

STAGES: tuple[tuple[str, str, range], ...] = (
    ("Start here", "The base: habits, your salary, accounts and safety nets.", range(1, 7)),
    ("Grow it", "Investing for the long run, and the tax and retirement rules around it.", range(7, 11)),
    ("Big decisions", "Borrowing, a home, a car, a degree and money abroad.", range(11, 16)),
    ("When life changes", "Events, paperwork and the traps worth knowing early.", range(16, 19)),
    ("Every year", "The routine to come back to, and the workings behind the guide.", range(19, 20)),
)

ICONS: dict[int, str] = {
    1: "sprout", 2: "briefcase-outline", 3: "cash", 4: "bank-outline", 5: "lifebuoy",
    6: "shield-check-outline", 7: "chart-line", 8: "scale-balance", 9: "receipt-text-outline",
    10: "beach", 11: "credit-card-outline", 12: "home-outline", 13: "car-outline",
    14: "school-outline", 15: "airplane", 16: "heart-outline", 17: "file-document-outline",
    18: "alert-octagon-outline", 19: "calendar-check-outline",
}

EXTRA_CARDS: tuple[tuple[str, str, str, str], ...] = (
    ("NUMBERS", "The numbers", "Every worked figure, with the formulas.", "calculator-variant-outline"),
    ("SELF-INTERVIEW", "Self-interview", "The questions a wealth manager would ask you.", "account-question-outline"),
    ("SOURCES", "Sources", "Where every figure comes from.", "bookshelf"),
)

HERO_LEAD = (
    "Your first salary, saving, insurance, investing, tax, and the big decisions that come after. "
    "Written in plain English, with nothing to sell you."
)

HERO_STATS: tuple[tuple[str, str], ...] = (
    ("₹59,117", "a month in hand from a ₹9 lakh CTC, in the guide's worked example"),
    ("4.13%", "extra on spending abroad with a standard credit card"),
    ("3 to 6 months", "of spending is the usual size of an emergency fund"),
)


@dataclass(frozen=True)
class Chapter:
    number: int
    title: str
    slug: str
    summary: str


def parse_chapters(readme: str) -> list[Chapter]:
    chapters = []
    for line in readme.splitlines():
        match = ROW.match(line)
        if match:
            number, title, slug, summary = match.groups()
            chapters.append(Chapter(int(number), title, slug, summary))
    return chapters


def icon_svg(icons_dir: pathlib.Path, name: str) -> str:
    path = icons_dir / f"{name}.svg"
    return path.read_text(encoding="utf-8").strip() if path.is_file() else ""


def card(href: str, eyebrow: str, title: str, summary: str, icon: str) -> str:
    return (
        f'<a class="sm-card" href="{href}/">'
        f'<span class="sm-card__icon" aria-hidden="true">{icon}</span>'
        f'<span class="sm-card__eyebrow">{html.escape(eyebrow)}</span>'
        f'<span class="sm-card__title">{html.escape(title)}</span>'
        f'<span class="sm-card__text">{html.escape(summary)}</span>'
        "</a>"
    )


def stage_sections(chapters: list[Chapter], icons_dir: pathlib.Path) -> str:
    total = len(chapters)
    blocks = []
    for name, blurb, numbers in STAGES:
        cards = [
            card(c.slug, f"Chapter {c.number}", c.title, c.summary, icon_svg(icons_dir, ICONS.get(c.number, "")))
            for c in chapters
            if c.number in numbers
        ]
        if name == "Every year":
            cards += [card(slug, "Reference", title, text, icon_svg(icons_dir, icon)) for slug, title, text, icon in EXTRA_CARDS]
        if not cards:
            continue
        first, last = numbers.start, min(numbers.stop - 1, total)
        span = f"Chapter {first}" if first == last else f"Chapters {first} to {last}"
        blocks.append(
            '<section class="sm-stage">'
            f'<div class="sm-stage__head"><p class="sm-stage__span">{span}</p>'
            f"<h2>{html.escape(name)}</h2><p>{html.escape(blurb)}</p></div>"
            f'<div class="sm-cards">{"".join(cards)}</div>'
            "</section>"
        )
    return "\n".join(blocks)


def readme_parts(readme: str) -> tuple[str, str, str, str]:
    """Return (intro, disclaimer, last_checked, rest) from the README."""
    intro = re.search(r"^# .+?\n\n(.+?)\n", readme, re.S).group(1).strip()
    disclaimer = re.search(r"^> \*\*Educational only\.\*\* (.+)$", readme, re.M).group(1).strip()
    checked = re.search(r"^\*\*(Figures last checked: [^*]+)\*\*", readme, re.M).group(1).rstrip(".")
    rest = readme[readme.index("## The short version"):]
    rest = rest[: rest.index("## Licence")].rstrip() if "## Licence" in rest else rest
    return intro, disclaimer, checked, rest


def hero(chapter_count: int, checked: str) -> str:
    stats = "".join(
        f'<div class="sm-stat"><span class="sm-stat__value">{html.escape(v)}</span>'
        f'<span class="sm-stat__label">{html.escape(label)}</span></div>'
        for v, label in HERO_STATS
    )
    return (
        '<section class="sm-hero">'
        '<div class="sm-hero__copy">'
        f'<p class="sm-hero__eyebrow">A free guide for India · {chapter_count} chapters</p>'
        '<h1 class="sm-hero__title">Money, sorted for your <span>twenties</span>.</h1>'
        f'<p class="sm-hero__lead">{html.escape(HERO_LEAD)}</p>'
        '<div class="sm-hero__actions">'
        '<a class="sm-button sm-button--primary" href="01-money-basics/">Start with chapter 1</a>'
        '<a class="sm-button" href="03-first-salary/">I just got my first job</a>'
        "</div>"
        f'<p class="sm-hero__meta">{html.escape(checked)} · every figure has a listed source</p>'
        "</div>"
        f'<div class="sm-hero__stats" aria-label="Examples from the guide">{stats}</div>'
        "</section>"
    )


def build_home(readme: str, icons_dir: pathlib.Path) -> str:
    chapters = parse_chapters(readme)
    if not chapters:
        raise ValueError("No chapter rows found in the README table")
    _, disclaimer, checked, rest = readme_parts(readme)
    note = f'<div class="sm-note"><strong>Educational only.</strong> {html.escape(disclaimer)}</div>'
    return "\n\n".join(
        [
            "---\ntitle: Home\nhide:\n  - navigation\n  - toc\n---",
            hero(len(chapters), checked),
            note,
            '<div class="sm-stages">\n' + stage_sections(chapters, icons_dir) + "\n</div>",
            '<div class="sm-home-rest" markdown>\n\n' + rest + "\n\n</div>",
        ]
    ) + "\n"
