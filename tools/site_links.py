"""The "Where to do this" sections: real pages where a reader can do each job.

The links live in the chapters' Markdown, in one fixed shape:

    ## Where to do this

    **Open a savings account online**

    What to have ready, or how the choices were picked.

    - [Bank: account name](https://example.com/page): short facts

On the website each job becomes a card that also shows the site's address, so
people can check it. links.md gathers every job from every chapter.
tools/check_links.py opens every link.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from urllib.parse import urlsplit

import site_art
from site_words import t

PAGE = "links.md"
TITLE = "Where to do this"
JOB = re.compile(r"^\*\*(.+?)\*\*$", re.M)
ITEM = re.compile(r"^- \[([^\]]+)\]\((https://[^)\s]+)\)(?:: (.+))?$")
PROMISE = "Official pages only. Nobody pays to be listed, and being listed is not a recommendation. Read the terms on the page before you apply."


@dataclass(frozen=True)
class Link:
    name: str
    url: str
    facts: str

    @property
    def site(self) -> str:
        return urlsplit(self.url).hostname.removeprefix("www.")


@dataclass(frozen=True)
class Job:
    title: str
    note: str
    links: tuple[Link, ...]
    english: str = ""  # a translated job keeps the address of the English one

    @property
    def anchor(self) -> str:
        return "do-" + re.sub(r"[^a-z0-9]+", "-", (self.english or self.title).lower()).strip("-")


def section(title: str) -> re.Pattern:
    return re.compile(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", re.M | re.S)


def read_jobs(text: str, english: str = "") -> tuple[Job, ...]:
    """Read a chapter's jobs. A line that does not fit the shape is an error, not a silent gap.

    For a translated chapter, `english` is the same chapter in English.
    """
    match = section(t(TITLE)).search(text)
    if not match:
        return ()
    parts = JOB.split(match.group(1))
    if parts[0].strip():
        raise ValueError(f"Text before the first job in 'Where to do this': {parts[0].strip()[:60]}")
    jobs = []
    for title, body in zip(parts[1::2], parts[2::2]):
        lines = [line for line in body.splitlines() if line.strip()]
        links = tuple(Link(*(part or "" for part in m.groups())) for m in map(ITEM.match, lines) if m)
        notes = [line for line in lines if not line.startswith("- ")]
        if len(links) + len(notes) != len(lines) or not links or len(notes) > 1:
            raise ValueError(f"'{title}' does not follow the shape in tools/site_links.py")
        jobs.append(Job(title, notes[0] if notes else "", links))
    if not english:
        return tuple(jobs)
    first = section(TITLE).search(english)
    titles = JOB.findall(first.group(1)) if first else []
    if len(titles) != len(jobs):
        raise ValueError(f"The translated chapter has {len(jobs)} jobs, but the English one has {len(titles)}")
    return tuple(Job(job.title, job.note, job.links, title) for job, title in zip(jobs, titles))


def job_html(job: Job, heading: str = "h3") -> str:
    rows = "".join(
        f'<li><a href="{html.escape(link.url, quote=True)}" target="_blank" rel="noopener">'
        f'<span class="sm-do__name">{html.escape(link.name)}</span><span class="sm-do__site">{html.escape(link.site)}</span></a>'
        + (f'<span class="sm-do__facts">{html.escape(link.facts)}</span>' if link.facts else "")
        + "</li>"
        for link in job.links
    )
    note = f'<p class="sm-do__note">{html.escape(job.note)}</p>' if job.note else ""
    return f'<div class="sm-do" id="{job.anchor}"><{heading} class="sm-do__job">{html.escape(job.title)}</{heading}>{note}<ul>{rows}</ul></div>'


def show_section(text: str, english: str = "") -> str:
    """Turn the chapter's Markdown section into cards."""
    jobs = read_jobs(text, english)
    if not jobs:
        return text
    cards = "\n\n".join(job_html(job) for job in jobs)
    block = f'## {t(TITLE)}\n\n<p class="sm-do__promise" data-links="{sum(len(j.links) for j in jobs)}">{t(PROMISE)}</p>\n\n{cards}\n\n'
    return section(t(TITLE)).sub(lambda _: block, text, count=1)


def links_page(chapters: list[tuple[str, str, int, str]], english: list[tuple[str, str, int, str]] | None = None) -> str:
    """Every job in the guide on one page: (file name, title, chapter number, text)."""
    same = {name: text for name, _, _, text in english or []}
    found = [(name.removesuffix(".md"), title, read_jobs(text, same.get(name, ""))) for name, title, number, text in chapters if number]
    blocks, jumps, total = [], [], 0
    for stem, title, jobs in found:
        if not jobs:
            continue
        total += len(jobs)
        jumps.append(f'<li><a href="#from-{stem}">{html.escape(title)}</a></li>')
        cards = "\n\n".join(job_html(job) for job in jobs)
        blocks.append(f'<h2 id="from-{stem}">{html.escape(title)}</h2>\n\n{cards}\n\n<p class="sm-do__more"><a href="{stem}.md">{t("Read the chapter: {title}").format(title=html.escape(title))}</a></p>')
    banner = (
        '<div class="sm-banner sm-tint-3" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{t("{total} jobs, with the page for each").format(total=total)}</p>\n\n# {t("Do it now")}\n\n</div>\n\n{site_art.scene(4)}\n\n</div>'
    )
    return (
        f'---\ntitle: "{t("Do it now")}"\nhide:\n  - toc\n---\n\n{banner}\n\n{t(PROMISE)}\n\n'
        f'<ul class="sm-jumps">{"".join(jumps)}</ul>\n\n' + "\n\n".join(blocks) + "\n"
    )
