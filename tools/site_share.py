"""What search results and shared links show for each page.

Every page has its own description here and its own picture in
site-assets/share/. The pictures are made by tools/share_cards.py; run it again
after changing a title or a drawing.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import site_words
from site_words import t

ROOT = Path(__file__).resolve().parent.parent
PICTURES = ROOT / "site-assets" / "share"
MADE_FROM = PICTURES / "made-from.json"
HOME_TITLE = "Money, sorted at any age"

DESCRIPTIONS: dict[str, str] = {
    "index": "A free money guide for India, at any age: salary, savings, insurance, investing, tax, loans and big life events, in plain English with short films.",
    "01-money-basics": "Where to begin with money in India: track your spending, save first, clear costly debt and set goals with dates. A plain-English start.",
    "02-salaried-or-self-employed": "How money works differently for employees and freelancers in India: provident fund, tax, insurance, income proof and the safety net you need.",
    "03-first-salary": "Read an offer letter, turn CTC into in-hand pay and understand your payslip. With a take-home pay calculator for India's new tax regime.",
    "04-accounts-and-setup": "Which accounts to open in India and in what order: bank, PPF, demat and trading, plus the papers you need and how bank lockers work.",
    "05-emergency-fund": "How many months of spending to keep aside, and where: savings account, fixed deposit or liquid fund. With a calculator for your own target.",
    "06-insurance": "Term and health insurance in plain English, what to check before buying, and why ULIPs and endowment plans cost so much. With a life cover calculator.",
    "07-investing": "PPF, mutual funds, shares, gold and silver compared: how each works, what it costs and how it is taxed. See what a monthly amount could grow to.",
    "08-risk-profile": "How much risk can you take with your money, how much can you stomach, and how much do you need? A simple way to think it through.",
    "09-tax": "The new and old income tax regimes side by side, how each investment is taxed in India, and how to file on time. For tax year 2026-27.",
    "10-retirement": "How much you may need to retire in India, what the provident fund and NPS do, and why an early start does most of the work.",
    "11-starting-later": "Starting to save at 35, 45, 55 or after you retire? What to do first, how to catch up, and the schemes made for senior citizens.",
    "12-credit-and-loans": "Credit scores, credit cards and what a loan really costs in India. Work out your EMI and the total interest before you sign.",
    "13-renting-a-home": "What renting really costs in India: the deposit, brokerage and agreement, tax on rent, your rights, moving out and the scams to avoid.",
    "14-buying-a-home": "Rent or buy? The full cost of a home in India, how a home loan works, what to check before paying, and how to finish the loan sooner.",
    "15-buying-a-car": "The on-road price, the loan, insurance and what a car costs to own each month. New or used, petrol or electric, with a loan calculator.",
    "16-higher-studies": "Is the course worth it? How education loans work in India, what the interest adds up to, government help, tax and studying abroad.",
    "17-travel-and-foreign-money": "Pay less abroad: card markups, forex cards, tax collected at source, cash limits and travel insurance for people travelling from India.",
    "18-starting-a-business": "Test the idea, choose between sole owner, LLP and company, then register, fund it and get paid. Starting a business in India, step by step.",
    "19-life-events": "Marriage, children, parents, losing a job, a career break, separation or a windfall: the money steps to take when life changes.",
    "20-having-a-baby": "What a birth costs in India, maternity cover and its waiting period, leave, the baby's papers, and how to save for a child.",
    "21-when-a-parent-dies": "A gentle, step-by-step guide to what needs doing after a parent dies in India: the first days, accounts, insurance, pension, the house and tax.",
    "22-paperwork-and-safety": "Nominees, a will, the records to keep, and how to protect yourself from calls, links and digital arrest scams.",
    "23-money-traps": "Futures and options, tip groups, crypto, guaranteed returns and no-cost EMIs: how each one is sold, and what the numbers really say.",
    "24-yearly-routine": "A few dates a year keep your money in order: tax, insurance, nominees, investments and a checklist for each stage of life.",
    "calculators": "Free money calculators for India: take-home pay from CTC, emergency fund, life cover, monthly investing and loan EMI. Nothing you type is saved.",
    "GLOSSARY": "Every money term and short form used in India, from AIS and CTC to ULIP and UAN, explained in plain English.",
    "NUMBERS": "The workings behind the guide's figures: PPF, funds, loans, tax, take-home pay, retirement and more, with the formulas.",
    "links": "Straight to the official page for each money job in India: open an account, check your credit report, file a return, claim, complain and more.",
    "profile": "Your Starter Money account: see who is signed in, sign out, download your data, or delete your progress or your whole account.",
    "privacy": "What this site keeps about you, what it does not, who handles it and how to delete it. No adverts, no tracking and nothing sold.",
    "progress": "Mark the chapters you have read and tick off your money checklists. Saved on your device by itself. An account is optional.",
    "SELF-INTERVIEW": "The questions a wealth manager would ask you, to answer for yourself before deciding how much to save, insure and invest.",
    "SOURCES": "Where every figure in the guide comes from, with links to the official Indian bodies and the date it was checked.",
}


def page_title(text: str) -> str:
    match = re.search(r"^# (.+?)\s*$", text, re.M)
    return match.group(1) if match else HOME_TITLE


def with_meta(name: str, text: str) -> str:
    """Add the description and share picture to a page's front matter."""
    stem = name.removesuffix(".md")
    if stem not in DESCRIPTIONS:
        raise ValueError(f"{name}: add a description to tools/site_share.py")
    title = t(HOME_TITLE) if stem == "index" else page_title(text)
    lines = "".join(f"{key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in (
        ("description", t(DESCRIPTIONS[stem])), ("share", stem), ("share_title", title)))
    if text.startswith("---\n"):
        return "---\n" + lines + text[4:]
    return f"---\n{lines}---\n\n{text}"


def pictures() -> Path:
    """Where the share pictures of the language being built are kept."""
    return PICTURES if site_words.lang == "en" else PICTURES / site_words.lang


def missing_pictures(titles: dict[str, str]) -> list[str]:
    """Pages whose picture is missing or was made with an older title."""
    record = pictures() / MADE_FROM.name
    made = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
    return [stem for stem, title in titles.items() if made.get(stem) != title or not (pictures() / f"{stem}.jpg").is_file()]
