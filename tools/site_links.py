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

PAGE = "links.md"
TITLE = "Where to do this"
SECTION = re.compile(r"^## Where to do this\n(.*?)(?=^## |\Z)", re.M | re.S)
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

    @property
    def anchor(self) -> str:
        return "do-" + re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")


def read_jobs(text: str) -> tuple[Job, ...]:
    """Read a chapter's jobs. A line that does not fit the shape is an error, not a silent gap."""
    match = SECTION.search(text)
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
    return tuple(jobs)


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


def show_section(text: str) -> str:
    """Turn the chapter's Markdown section into cards."""
    jobs = read_jobs(text)
    if not jobs:
        return text
    cards = "\n\n".join(job_html(job) for job in jobs)
    block = f'## {TITLE}\n\n<p class="sm-do__promise" data-links="{sum(len(j.links) for j in jobs)}">{PROMISE}</p>\n\n{cards}\n\n'
    return SECTION.sub(lambda _: block, text, count=1)


def links_page(chapters: list[tuple[str, str, int, str]]) -> str:
    """Every job in the guide on one page: (file name, title, chapter number, text)."""
    found = [(name.removesuffix(".md"), title, read_jobs(text)) for name, title, number, text in chapters if number]
    blocks, jumps, total = [], [], 0
    for stem, title, jobs in found:
        if not jobs:
            continue
        total += len(jobs)
        jumps.append(f'<li><a href="#from-{stem}">{html.escape(title)}</a></li>')
        cards = "\n\n".join(job_html(job) for job in jobs)
        blocks.append(f'<h2 id="from-{stem}">{html.escape(title)}</h2>\n\n{cards}\n\n<p class="sm-do__more"><a href="../{stem}/">Read the chapter: {html.escape(title)}</a></p>')
    banner = (
        '<div class="sm-banner sm-tint-3" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{total} jobs, with the page for each</p>\n\n# Do it now\n\n</div>\n\n{site_art.scene(4)}\n\n</div>'
    )
    return (
        f'---\ntitle: "Do it now"\nhide:\n  - toc\n---\n\n{banner}\n\n{PROMISE}\n\n'
        f'<ul class="sm-jumps">{"".join(jumps)}</ul>\n\n' + "\n\n".join(blocks) + "\n"
    )
