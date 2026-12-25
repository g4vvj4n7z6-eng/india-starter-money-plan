"""Where the calculators appear on the site, and the page that lists them all.

This writes only the title, the introduction and the notes. site-assets/calc.js
builds the boxes and calc-sums.js does the sums. How each one works is
explained in NUMBERS.md, under "The calculators".
"""

from __future__ import annotations

import html
import json
from dataclasses import dataclass, field

import site_art
import site_words
from site_words import t

PAGE = "calculators.md"
WORKINGS = "NUMBERS.md#the-calculators"


@dataclass(frozen=True)
class Calculator:
    title: str
    lead: str
    note: str
    chapter: str
    chapter_title: str


CALCULATORS: dict[str, Calculator] = {
    "pay": Calculator(
        "What will reach your bank?", "Turn the yearly cost to company (CTC) in an offer letter into monthly pay.",
        "Tax year 2026-27, new regime, resident, with no other income. It assumes the employer's provident fund share is counted in the CTC. "
        "If allowances are more than half of pay, the provident fund and gratuity can be worked out on more than basic pay.",
        "03-first-salary", "Your first salary",
    ),
    "fund": Calculator(
        "How big should your emergency fund be?", "Your spending, times the months you want to be safe for.",
        "Count what you must spend each month: rent, food, bills, loan instalments and insurance.",
        "05-emergency-fund", "Emergency fund",
    ),
    "cover": Calculator(
        "How much would your family need?", "What they would need without your income, less what they already have.",
        "It assumes their savings grow only as fast as prices do, so today's figures are used throughout. If nobody depends on your income, you may not need life cover.",
        "06-insurance", "Insurance",
    ),
    "grow": Calculator(
        "What could a monthly amount grow to?", "See what time, returns and rising prices each do.",
        "Real returns jump around, and some years are losses. This assumes the same return every year, which will not happen. Before tax and fund fees.",
        "07-investing", "Investing",
    ),
    "loan": Calculator(
        "What will the loan really cost?", "The monthly instalment, and the interest behind it.",
        "It assumes the rate stays the same. Processing fees and insurance are extra.",
        "12-credit-and-loans", "Credit and loans",
    ),
}


@dataclass(frozen=True)
class Placing:
    kind: str
    start: dict[str, float] = field(default_factory=dict)


# Chapter number: the calculator shown there, and any starting figures that suit the chapter.
IN_CHAPTERS: dict[int, Placing] = {
    3: Placing("pay"),
    5: Placing("fund"),
    6: Placing("cover"),
    7: Placing("grow"),
    10: Placing("grow", {"years": 30}),
    12: Placing("loan", {"amount": 300000, "rate": 14, "years": 3}),
    14: Placing("loan", {"amount": 5000000, "rate": 8.5, "years": 20}),
    15: Placing("loan", {"amount": 800000, "rate": 9.5, "years": 5}),
}


def calculator_html(kind: str, start: dict[str, float] | None = None, chapter_link: bool = False) -> str:
    calc = CALCULATORS[kind]
    read = t("Read the chapter: {title}").format(title=html.escape(t(calc.chapter_title)))
    end = site_words.stop()
    more = f' <a href="{calc.chapter}.md">{read}</a>{end}' if chapter_link else ""
    return (
        f'<section class="sm-calc" id="calculator-{kind}" aria-labelledby="calculator-{kind}-title">'
        f'<p class="sm-calc__tag">{t("Calculator")}</p><h2 class="sm-calc__title" id="calculator-{kind}-title">{html.escape(t(calc.title))}</h2>'
        f'<p class="sm-calc__lead">{html.escape(t(calc.lead))}</p>'
        f'<div data-calc="{kind}" data-start="{html.escape(json.dumps(start or {}), quote=True)}">'
        f"<p>{t('This calculator needs JavaScript, which is switched off in your browser.')}</p></div>"
        f'<p class="sm-calc__note">{html.escape(t(calc.note))} {t("An example to learn from, not advice. What you type stays on your device.")} '
        f'<a href="{WORKINGS}">{t("How it works")}</a>{end}{more}</p></section>'
    )


def chapter_calculator(number: int) -> str:
    placing = IN_CHAPTERS.get(number)
    return calculator_html(placing.kind, placing.start) if placing else ""


def calculators_page() -> str:
    jumps = "".join(f'<li><a href="#calculator-{kind}">{html.escape(t(calc.title))}</a></li>' for kind, calc in CALCULATORS.items())
    banner = (
        '<div class="sm-banner sm-tint-1" markdown>\n\n<div class="sm-banner__text" markdown>\n\n'
        f'<p class="sm-eyebrow">{t("{count} calculators").format(count=len(CALCULATORS))}</p>\n\n# {t("Calculators")}\n\n</div>\n\n{site_art.calculator_scene()}\n\n</div>'
    )
    intro = t("Try the guide's sums with your own numbers. Each one opens with an example, so change what you like.")
    blocks = "\n\n".join(calculator_html(kind, chapter_link=True) for kind in CALCULATORS)
    return f'---\ntitle: "{t("Calculators")}"\nhide:\n  - toc\n---\n\n{banner}\n\n{intro}\n\n<ul class="sm-jumps">{jumps}</ul>\n\n{blocks}\n'
