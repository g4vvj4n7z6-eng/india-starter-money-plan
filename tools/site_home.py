"""Build the site's home page (index.md) from README.md.

The README's chapter table becomes cards grouped by life stage, its intro
becomes a hero, and the rest of the README follows below the cards.
"""

from __future__ import annotations

import html
import pathlib
import re
from dataclasses import dataclass

import check_hindi
import site_art
import site_films
import site_progress
import site_words
from site_words import t

ROW = re.compile(r"^\| (\d+) \| \[(.+?)\]\(docs/([^)]+)\.md\) \| (.+?) \|\s*$")

STAGES: tuple[tuple[str, str, range], ...] = (
    ("Start here", "The base: habits, your salary, accounts and safety nets.", range(1, 7)),
    ("Grow it", "Investing for the long run, and the tax and retirement rules around it.", range(7, 12)),
    ("Big decisions", "Borrowing, renting, a home, a car, a degree, money abroad and a business.", range(12, 19)),
    ("When life changes", "Events, a baby, loss, paperwork and the traps worth knowing early.", range(19, 24)),
    ("Every year", "The routine to come back to, and the workings behind the guide.", range(24, 25)),
)

EXTRA_CARDS: tuple[tuple[str, str, str, str], ...] = (
    ("calculators", "Calculators", "Take-home pay, loans, life cover and more, with your own numbers.", "calculator-variant-outline"),
    ("GLOSSARY", "Glossary", "Every term and short form in plain English.", "book-alphabet"),
    ("NUMBERS", "The numbers", "Every worked figure, with the formulas.", "table-large"),
    ("SELF-INTERVIEW", "Self-interview", "The questions a wealth manager would ask you.", "account-question-outline"),
    ("SOURCES", "Sources", "Where every figure comes from.", "bookshelf"),
)

HERO_LEAD = (
    "Starting out or starting over, it is never too late. Saving, insurance, investing, tax and the big decisions, step by step. "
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


def chapter_card(chapter: Chapter) -> str:
    return (
        f'<a class="sm-card sm-tint-{(chapter.number - 1) % 4}" href="{chapter.slug}/">'
        f'<span class="sm-card__art">{site_art.scene(chapter.number)}</span>'
        f'<span class="sm-card__body"><span class="sm-card__eyebrow">{t("Chapter {number}").format(number=chapter.number)}</span>'
        f'<span class="sm-card__title">{html.escape(chapter.title)}</span>'
        f'<span class="sm-card__text">{html.escape(chapter.summary)}</span></span></a>'
    )


def reference_card(slug: str, title: str, text: str, icon: str) -> str:
    return (
        f'<a class="sm-card sm-card--plain" href="{slug}/"><span class="sm-card__body">'
        f'<span class="sm-card__icon" aria-hidden="true">{icon}</span>'
        f'<span class="sm-card__title">{html.escape(title)}</span>'
        f'<span class="sm-card__text">{html.escape(text)}</span></span></a>'
    )


def stage_sections(chapters: list[Chapter], icons_dir: pathlib.Path) -> str:
    total = len(chapters)
    blocks = []
    for name, blurb, numbers in STAGES:
        cards = [chapter_card(c) for c in chapters if c.number in numbers]
        if name == "Every year":
            cards += [reference_card(slug, t(title), t(text), icon_svg(icons_dir, icon)) for slug, title, text, icon in EXTRA_CARDS]
        if not cards:
            continue
        first, last = numbers.start, min(numbers.stop - 1, total)
        span = t("Chapter {number}").format(number=first) if first == last else t("Chapters {first} to {last}").format(first=first, last=last)
        blocks.append(
            '<section class="sm-stage">'
            f'<div class="sm-stage__head"><p class="sm-stage__span">{span}</p>'
            f"<h2>{html.escape(t(name))}</h2><p>{html.escape(t(blurb))}</p></div>"
            f'<div class="sm-cards sm-cards--{len(cards)}">{"".join(cards)}</div>'
            "</section>"
        )
    return "\n".join(blocks)


def readme_parts(readme: str) -> tuple[str, str, str, str]:
    """Return (intro, disclaimer, last_checked, rest) from the README."""
    intro = re.search(r"^# .+?\n\n(.+?)\n", readme, re.S).group(1).strip()
    disclaimer = re.search(rf"^> \*\*{re.escape(t('Educational only.'))}\*\* (.+)$", readme, re.M).group(1).strip()
    checked = re.search(rf"^\*\*({re.escape(t('Figures last checked:'))} [^*]+)\*\*", readme, re.M).group(1).rstrip(".।")
    rest = readme[readme.index(f"## {t('The short version')}"):]
    licence = f"## {t('Licence')}"
    rest = rest[: rest.index(licence)].rstrip() if licence in rest else rest
    return intro, disclaimer, checked, rest


def other_language() -> str:
    """A link to this page in the other language, when the guide has a Hindi version."""
    if not check_hindi.is_complete():
        return ""
    if site_words.lang == "en":
        return ' · <a href="hi/" lang="hi" hreflang="hi">हिंदी में पढ़ें</a>'
    return ' · <a href="../" lang="en" hreflang="en">Read in English</a>'


def hero(chapter_count: int, checked: str) -> str:
    stats = "".join(
        f'<div class="sm-stat"><span class="sm-stat__value">{html.escape(t(v))}</span>'
        f'<span class="sm-stat__label">{html.escape(t(label))}</span></div>'
        for v, label in HERO_STATS
    )
    return (
        '<section class="sm-hero">'
        '<div class="sm-hero__copy">'
        f'<p class="sm-hero__eyebrow">{t("A free guide for India · {count} chapters").format(count=chapter_count)}</p>'
        f'<h1 class="sm-hero__title">{t("Money, sorted at <span>any age</span>.")}</h1>'
        f'<p class="sm-hero__lead">{html.escape(t(HERO_LEAD))}</p>'
        '<div class="sm-hero__actions">'
        f'<a class="sm-button sm-button--primary" href="#where-to-start">{t("Where should I start?")}</a>'
        f'<a class="sm-button" href="01-money-basics/">{t("Chapter {number}").format(number=1)}</a>'
        f'<a class="sm-button" href="links/">{t("Do it now: official links")}</a>'
        f'<a class="sm-button" href="calculators/">{t("Calculators")}</a>'
        "</div>"
        f'<p class="sm-hero__meta">{t("{checked} · every figure has a listed source").format(checked=html.escape(checked))}{other_language()}</p>'
        "</div>"
        f'<div class="sm-hero__art">{site_art.hero_scene()}</div>'
        "</section>"
        f'<div class="sm-stats" aria-label="{t("Examples from the guide")}">{stats}</div>'
    )


def quiz_section() -> str:
    """Five questions that lead to a short reading list. start-quiz.js builds it."""
    return (
        f'<section class="sm-quiz" id="where-to-start"><h2>{t("Where should I start?")}</h2>'
        f'<p class="sm-quiz__lead">{t("Five quick questions, then the chapters to read first. Your answers are not saved.")}</p>'
        f'<div data-start-quiz><p>{t("Read chapters 1 to 6 first, in order. They are the base for everything else.")}</p></div></section>'
    )


def film_section() -> str:
    """The overview film, when it has been made."""
    return site_films.film_html("00-start-here", t("Where to start"))


def build_home(readme: str, icons_dir: pathlib.Path) -> str:
    chapters = parse_chapters(readme)
    if not chapters:
        raise ValueError("No chapter rows found in the README table")
    _, disclaimer, checked, rest = readme_parts(readme)
    note = f'<div class="sm-note"><strong>{t("Educational only.")}</strong> {html.escape(disclaimer)}</div>'
    return "\n\n".join(
        [
            f"---\ntitle: {t('Home')}\nhide:\n  - navigation\n  - toc\n---",
            hero(len(chapters), checked),
            site_progress.home_strip(),
            film_section(),
            note,
            quiz_section(),
            '<div class="sm-stages">\n' + stage_sections(chapters, icons_dir) + "\n</div>",
            '<div class="sm-home-rest" markdown>\n\n' + rest + "\n\n</div>",
        ]
    ) + "\n"
