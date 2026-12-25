"""The privacy policy page.

What an account keeps comes from site_progress.KEPT, so the policy and the My
progress page always say the same thing. Every claim here is something the code
does: change the code in account/ or site-assets/ and this page together, and
move UPDATED. tests/test_privacy.py checks the figures against the code.

SITE_OWNER names who runs the site. It is set when the site is built, because a
copy of this guide on another site is run by somebody else.
"""

from __future__ import annotations

import html
import os

import site_art
import site_progress
import site_words
from site_words import t

PAGE = "privacy.md"
UPDATED = "25 December 2026"

SHORT = (
    "You can read everything, use the calculators and tick the checklists without giving us any details.",
    "There are no adverts and no visitor tracking, and we sell nothing about you.",
)
SHORT_ACCOUNT = "If you make an account, we keep your ticks and a scrambled fingerprint of your email, not the email address itself. You can delete it all yourself, at any time."

READING = """## When you only read

We do not ask for your name, email or anything else, and we set no cookies.

**On your device.** Your browser remembers the chapters and items you ticked, and whether you chose light or dark colours. That stays on your device until you clear it.

**The company that hosts the site.** Cloudflare delivers these pages. Like any web host, it handles your internet (IP) address and basic details such as your browser type, to send you the page and keep the site safe. Its own [privacy policy](https://www.cloudflare.com/privacypolicy/) explains this.

**What you type.** The calculators and the quiz work inside your browser. What you type in them is not saved or sent to us.

**Links to other sites.** Once you open a bank's, insurer's or government page, that site's own policy applies."""

ACCOUNT = """## When you make an account

An account is optional. It does one thing: it carries your progress to your other devices.

{kept}

**Your agreement.** We use these details only because you agree to it when you ask for a sign-in code. You can change your mind at any time by deleting the account, and the rest of the site works just the same.

## Who else handles it

Only the two companies that make accounts work. Both may handle the details outside India.

- **Cloudflare** hosts the site and the database.
- **Resend** (Plus Five Five, Inc., in the United States) sends the code. It receives your email address and the message, and keeps its record of them for 30 days. Here is its [privacy policy](https://resend.com/legal/privacy-policy).

We do not sell or rent your details, or share them with banks, insurers, advisers or advertisers. Beyond these two companies, we would share them only if the law required it.

## What you can do yourself

Sign in and open [My profile](profile.md). The buttons are there.

- **See it:** Download my data gives you a copy of everything you marked.
- **Correct it:** tick or untick anything, and the account follows.
- **Sign out:** on this device, or on all your other devices.
- **Delete your progress:** Delete my progress removes everything you marked, on every device, and keeps the account open. We keep only the time you did it, so an old copy on another device cannot come back.
- **Delete the account:** Delete my account removes the account, your sign-ins and your saved progress straight away. Three things fade out by themselves after either one: Cloudflare's safety copy within seven days, the scrambled count of codes sent after about two days, and Resend's record of the emails after 30 days.

India's Digital Personal Data Protection Act, 2023 gives people rights to see, correct and erase their data, and to complain to the Data Protection Board of India. Those parts of the law start in May 2027. The buttons above work today.

## How it is kept safe

The connection is encrypted. There is no password to steal or forget. A code works for ten minutes, once, and stops after five wrong tries. Our database holds no email addresses. No system is perfect, so if people's details were ever exposed we would say so on this site, because we would have no addresses to write to."""

UNDER_18 = """## If you are under 18

Accounts are for people aged 18 or over, so please do not make one. Everything else on the site is open to you, and your ticks stay on your own device."""

CHANGES = """## If this policy changes

We will change the date at the top and say here what is different. This is the first version. Later on the same day we added the My profile page, the Delete my progress button, and the note that your browser remembers your email while you are signed in.

This policy is also in Hindi. If the two ever differ, the English page is the one that counts."""


def owner() -> str:
    return os.environ.get("SITE_OWNER", "").strip()


def privacy_page(run_by: str, has_accounts: bool) -> str:
    if has_accounts and not run_by:
        raise ValueError("Set SITE_OWNER: a site with accounts has to say who keeps people's data")
    banner = (
        '<div class="sm-banner sm-tint-2" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{t("Last updated {date}").format(date=t(UPDATED))}</p>\n\n# {t("Privacy policy")}\n\n</div>\n\n{site_art.scene(22)}\n\n</div>'
    )
    short = "\n".join(f"- {t(line)}" for line in (SHORT + (SHORT_ACCOUNT,) if has_accounts else SHORT))
    ran = t("Starter Money is run by {owner}. It decides how the details described here are used, and is responsible for them.").format(owner=html.escape(run_by))
    who = f"\n\n## {t('Who runs this site')}\n\n{ran}" if run_by else ""
    parts = [site_words.lines(READING)]
    if has_accounts:
        kept = "\n\n".join(f"**{t(name)}{site_words.stop()}** {t(words)}" for name, words in site_progress.KEPT if name != site_progress.UNDER_18)
        parts += [site_words.lines(ACCOUNT).format(kept=kept), site_words.lines(UNDER_18)]
    return (
        f'---\ntitle: "{t("Privacy policy")}"\nhide:\n  - toc\n---\n\n{banner}\n\n{short}{who}\n\n' + "\n\n".join([*parts, site_words.lines(CHANGES)]) + "\n"
    )
