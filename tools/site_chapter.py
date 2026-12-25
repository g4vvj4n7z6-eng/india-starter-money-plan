"""Turn a chapter's Markdown into its website layout.

The text itself is unchanged. The site adds an illustrated banner, key figures
and a chart, puts the bold opening of a bullet on its own line so lists can be
skimmed, and shows the yearly calendar as a timeline.
"""

from __future__ import annotations

import re

import site_art
import site_calc
import site_figures
import site_films
import site_glossary
import site_links
import site_progress
import site_words
from site_words import t

CHAPTER_FILE = re.compile(r"^(\d\d)-")
HEADING = re.compile(r"^# (.+)$", re.M)
LEAD = re.compile(r"^(\s*)- \*\*([^*]+[.:?।])\*\* (?=\S)", re.M)
BOLD_LINE = re.compile(r"^\*\*([^*]+)\*\*$", re.M)


def lift_leads(text: str) -> str:
    """'- **Lead.** rest' becomes a bullet whose lead sits on its own line."""

    def fix(match: re.Match) -> str:
        indent, lead = match.groups()
        return f'{indent}- **{lead.rstrip(".:।")}**{{ .sm-lead }} '

    return LEAD.sub(fix, text)


def promote_bold_lines(text: str) -> str:
    """Chapters without sections use bold lines as headings; make them real ones."""
    return text if "\n## " in text else BOLD_LINE.sub(r"## \1", text)


def timeline(text: str) -> str:
    """Show the 'When / What' calendar table as a timeline."""

    def build(match: re.Match) -> str:
        steps = []
        for row in match.group(1).strip().splitlines():
            when, what = (cell.strip() for cell in row.strip("|").split("|", 1))
            steps.append(
                '<div class="sm-step" markdown>\n\n'
                f'<p class="sm-step__when">{when}</p>\n\n{what.rstrip("|").strip()}\n\n</div>'
            )
        return '<div class="sm-timeline" markdown>\n\n' + "\n\n".join(steps) + "\n\n</div>\n"

    head = rf"^\| {re.escape(t('When'))} \| {re.escape(t('What'))} \|\n"
    return re.sub(head + r"\|[-| ]+\|\n((?:\|.*\|\n)+)", build, text, count=1, flags=re.M)


def glossary_page(text: str) -> str:
    """Add a row of letters to jump to, and room for the filter box."""
    letters = re.findall(r"^## ([A-Z])$", text, re.M)
    links = "".join(f'<a href="#{letter.lower()}">{letter}</a>' for letter in letters)
    jump = f'<nav class="sm-letters" data-glossary aria-label="{t("Jump to a letter")}">{links}</nav>\n\n'
    title = HEADING.search(text).group(1).strip()
    terms = t("{count} terms").format(count=len(re.findall(r"^- [*][*]", text, re.M)))
    banner = (
        f'---\ntitle: "{title}"\n---\n\n<div class="sm-banner sm-tint-3" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{terms}</p>\n\n# {title}\n\n</div>\n\n'
        f"{site_art.glossary_scene()}\n\n</div>"
    )
    return HEADING.sub(lambda _: banner, lift_leads(text).replace("## ", jump + "## ", 1), count=1)


def chapter_page(name: str, text: str, total: int, numbers: str = "", hints: dict[str, str] | None = None, english: str = "") -> str:
    """Lay out one chapter. Pages that are not chapters come back unchanged.

    For a translated chapter, `english` is the same chapter in English: its checklist and link ids are reused.
    """
    match = CHAPTER_FILE.match(name)
    if not match:
        return text
    number = int(match.group(1))
    missing = [] if english else site_figures.missing_proofs(number, text, numbers)
    if missing and numbers:
        raise ValueError(f"{name}: figures in site_figures.py no longer match the text: {missing}")
    heading = HEADING.search(text)
    title = heading.group(1).strip() if heading else name
    body = text[heading.end():].lstrip("\n") if heading else text
    body = timeline(promote_bold_lines(lift_leads(body.replace(f"[{t('Back to the guide')}](index.md)\n\n", "", 1))))
    front = f'---\ntitle: "{title.replace(chr(34), chr(39))}"\n---\n\n'
    film = site_films.film_html(name.removesuffix(".md"), title)
    shape = " sm-banner--film" if film else ""  # the film's first picture is the chapter's drawing
    banner = (
        f'<div class="sm-banner{shape} sm-tint-{(number - 1) % 4}" data-foldable markdown>\n\n'
        f'<div class="sm-banner__text" markdown>\n\n<p class="sm-eyebrow">{t("Chapter {number} of {total}").format(number=number, total=total)}</p>\n\n'
        f"# {title}\n\n</div>\n\n{film or site_art.scene(number)}\n\n</div>\n\n"
    )
    extras = "\n\n".join(p for p in (site_figures.facts_html(number), site_calc.chapter_calculator(number), site_figures.chart_html(number)) if p)
    ids = site_progress.item_ids(english) if english else None
    body = site_glossary.add_hints(site_progress.mark_items(site_links.show_section(body, english), ids), hints or {})
    intro, marker, rest = body.partition("\n## ")
    sections = f"\n## {rest}" if marker else ""
    return front + banner + site_progress.page_marker(name) + intro.strip() + "\n\n" + extras + "\n" + sections + site_progress.read_button(name)
