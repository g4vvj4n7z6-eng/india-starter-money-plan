"""The My profile page: who is signed in, and the buttons to download or delete.

It is only built when accounts are open. site-assets/account.js runs it, and
site-assets/progress.js puts the link to it in the header while someone is signed in.
"""

from __future__ import annotations

import site_art
import site_progress
from site_words import t

PAGE = "profile.md"


def profile_page(pages: list[tuple[str, str, int, str]], english: list[tuple[str, str, int, str]] | None = None) -> str:
    banner = (
        '<div class="sm-banner sm-tint-1" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{t("Your account")}</p>\n\n# {t("My profile")}\n\n</div>\n\n{site_art.profile_scene()}\n\n</div>'
    )
    return (
        f'---\ntitle: "{t("My profile")}"\nhide:\n  - toc\n---\n\n{banner}\n\n'
        f'<section class="sm-account" id="account" data-account="full"><p>{t("This page needs JavaScript, which is switched off in your browser.")}</p></section>\n\n'
        f'<p class="sm-account__more"><a href="progress.md#what-is-kept">{t("What an account keeps")}</a> · <a href="privacy.md">{t("Privacy policy")}</a></p>\n\n'
        f'<script type="application/json" id="sm-progress-data">{site_progress.progress_data(pages, english)}</script>\n'
    )
