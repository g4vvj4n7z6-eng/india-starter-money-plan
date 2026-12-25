"""Tickable checklists, "mark as read", and the My progress page.

This marks each checklist item with an id made from its words, so ticks survive
reordering and renumbering. site-assets/progress.js does the ticking and saving,
and my-progress.js runs the My progress page. The account server is in account/.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re

import site_art
from site_words import t

PAGE = "progress.md"
ITEM = re.compile(r"^(\s*- \[ \] )(.+)$", re.M)
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
SELF_INTERVIEW = "SELF-INTERVIEW.md"


def page_key(name: str) -> str:
    """'03-first-salary.md' becomes 'first-salary', so renumbering keeps people's ticks."""
    return re.sub(r"^\d\d-", "", name.removesuffix(".md")).lower()


def item_id(words: str) -> str:
    plain = re.sub(r"\s+", " ", LINK.sub(r"\1", words)).strip().lower()
    return hashlib.sha1(plain.encode("utf-8")).hexdigest()[:8]


def item_ids(text: str) -> list[str]:
    return [item_id(words) for _, words in ITEM.findall(text)]


def mark_items(text: str, ids: list[str] | None = None) -> str:
    """Give each '- [ ] item' an id the page can remember. A translated page is given the English page's ids, in order."""
    left = list(ids) if ids is not None else None
    if left is not None and len(left) != len(ITEM.findall(text)):
        raise ValueError(f"The translated page has {len(ITEM.findall(text))} checklist items, but the English page has {len(left)}")
    return ITEM.sub(lambda m: f'{m[1]}<span class="sm-tick" data-tick="{left.pop(0) if left is not None else item_id(m[2])}">{m[2]}</span>', text)


def page_marker(name: str) -> str:
    """Tells progress.js which page this is."""
    return f'<span data-progress-page="{page_key(name)}" hidden></span>\n\n'


def read_button(name: str) -> str:
    """Sits after the last section. progress.js puts the button in it."""
    return f'\n\n<div class="sm-read" data-after-sections data-read="{page_key(name)}"></div>\n'


def home_strip() -> str:
    return f'<div class="sm-strip" data-progress-strip><p><a href="progress/">{t("Keep track of what you have read and done")}</a></p></div>'


def progress_data(pages: list[tuple[str, str, int, str]], english: list[tuple[str, str, int, str]] | None = None) -> str:
    """The list of chapters and their items: (file name, title, chapter number or 0, text).

    For a translated site, `english` is the same list in English: its item ids are the ones used.
    """
    same = {name: text for name, _, _, text in english or []}
    rows = [
        {"key": page_key(name), "href": f"../{name.removesuffix('.md')}/", "title": title, "number": number, "items": item_ids(same.get(name, text))}
        for name, title, number, text in pages
    ]
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


UNDER_18 = "Under 18?"
KEPT = (
    ("What is kept", "A random account number, a scrambled fingerprint of your email that cannot be turned back into the address, the chapters and items you marked with the time of each, your sign-ins, and when you last used the account. One cookie keeps you signed in for up to 180 days, and another lasts ten minutes while you type the code. Your browser also remembers your email on this device, to show who is signed in, until you sign out."),
    ("Your email address", "It is used to send you the code and is not stored in our database. The code is sent by Resend, an email company in the United States, which keeps its own record of emails sent for 30 days. To stop misuse, a scrambled count of codes sent to your email and from your internet connection is kept for about two days."),
    ("What is never asked", "Your name, phone number, or anything about your money. What you type in the calculators and the quiz is not saved."),
    ("Where", "In the database of Cloudflare, the company that hosts this site. It is used only to show you your own progress. It is not sold, and there is no newsletter."),
    ("For how long", "Until you delete the account, or just your progress, which you can do on the My profile page at any time. An account nobody uses for two years is deleted. Old details are cleared the first time anyone uses the account service each day. Cloudflare can restore deleted data for up to seven days, in case of a fault."),
    (UNDER_18, "Accounts are for people aged 18 or over. Everything else works without one, and your ticks stay on this device."),
)


KEPT_ON_DEVICE = (
    ("Where", "In this browser, on this device. It is not sent to us or to anyone else."),
    ("What is kept", "The chapters and items you marked, with the time of each. Nothing about your money. What you type in the calculators and the quiz is not saved."),
    ("For how long", "Until you clear it here, or clear your browser's data. A private window forgets it when you close it."),
)


def accounts_are_open() -> bool:
    """Accounts need a mail service to send the codes. Until there is one, progress stays on the device."""
    return os.environ.get("ACCOUNTS") == "on"


def progress_page(pages: list[tuple[str, str, int, str]], has_accounts: bool = False, english: list[tuple[str, str, int, str]] | None = None) -> str:
    banner = (
        '<div class="sm-banner sm-tint-0" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{t("Read it, tick it, keep it")}</p>\n\n# {t("My progress")}\n\n</div>\n\n{site_art.scene(24)}\n\n</div>'
    )
    kept = "".join(f"<dt>{html.escape(t(name))}</dt><dd>{html.escape(t(words))}</dd>" for name, words in (KEPT if has_accounts else KEPT_ON_DEVICE))
    title = t("What an account keeps") if has_accounts else t("Where this is kept")
    promise = " " + t("With an account, they follow you to your other devices.") if has_accounts else ""
    switch = ' data-accounts="on"' if has_accounts else ""
    return (
        f'---\ntitle: "{t("My progress")}"\nhide:\n  - toc\n---\n\n{banner}\n\n'
        f"{t('The chapters you have read and the checklist items you have ticked. They are saved on this device by themselves.')}{promise}\n\n"
        f'<div class="sm-mine" data-my-progress{switch}><p>{t("This page needs JavaScript, which is switched off in your browser.")}</p></div>\n\n'
        f'<section class="sm-kept" id="what-is-kept"><h2>{title}</h2><dl>{kept}</dl><p><a href="privacy.md">{t("Read the full privacy policy")}</a></p></section>\n\n'
        f'<script type="application/json" id="sm-progress-data">{progress_data(pages, english)}</script>\n'
    )
