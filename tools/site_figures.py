"""Key figures and charts shown at the top of each chapter on the site.

Every figure carries `proof`: text that must appear word for word in the
chapter or in NUMBERS.md. If the guide changes and a figure here does not, the
build stops, so a picture can never disagree with the text.
"""

from __future__ import annotations

import html
from dataclasses import dataclass

from site_words import t


@dataclass(frozen=True)
class Fact:
    value: str
    label: str
    proof: str


@dataclass(frozen=True)
class Bar:
    label: str
    value: float
    shown: str
    proof: str
    strong: bool = False


@dataclass(frozen=True)
class Chart:
    title: str
    note: str
    bars: tuple[Bar, ...]
    anchor: str = ""


@dataclass(frozen=True)
class Stack:
    """Rows split into two parts, for example interest and loan repaid."""

    title: str
    note: str
    names: tuple[str, str]
    rows: tuple[tuple[str, float, str, float, str], ...]
    anchor: str = ""


FACTS: dict[int, tuple[Fact, ...]] = {
    1: (
        Fact("20%", "of income saved is the common starting split", "50% needs, 30% wants and 20% saving"),
        Fact("45%", "a year is what a card balance can cost. Clear it first", "costs up to 45% a year"),
        Fact("1 month", "of tracked spending shows where the money goes", "Track one full month of spending"),
    ),
    2: (
        Fact("12%", "of basic pay goes into the provident fund, and the employer matches it", "You put in 12% of basic pay"),
        Fact("6 to 12 months", "of spending in the emergency fund if income is irregular", "Often 6 to 12 months"),
        Fact("₹10,000", "of tax still due for the year means paying advance tax", "is ₹10,000 or more"),
    ),
    3: (
        Fact("79%", "of CTC ÷ 12 reaches the bank in the worked example", "79% of it"),
        Fact("₹12.75 lakh", "of salary is tax-free under the new regime, with no other income", "no tax on salary up to ₹12.75 lakh"),
        Fact("2 days", "is the working-day limit for paying unpaid wages after you resign", "within two working days of your resignation"),
    ),
    4: (
        Fact("₹500", "a year is the least a PPF account takes", "minimum ₹500 a year"),
        Fact("1 to 3 weeks", "for a term plan's medical test and approval", "take 1 to 3 weeks"),
        Fact("100×", "the yearly rent is the most a bank pays for a locker loss it caused", "at most 100 times the yearly rent"),
    ),
    5: (
        Fact("3 to 6 months", "of spending is the usual size", "3 to 6 months of spending"),
        Fact("1 to 2 days", "is how quickly you should be able to reach it", "within a day or two"),
        Fact("₹5 lakh", "per person per bank is covered by deposit insurance", "covers ₹5 lakh per person per bank"),
    ),
    6: (
        Fact("₹16,000", "a year and up buys a 25-year-old man ₹2 crore of term cover", "about ₹16,000 to ₹19,300 a year"),
        Fact("3 years", "is the longest wait before existing illnesses are covered", "Pre-existing conditions are covered after a wait of up to 3 years"),
        Fact("30 days", "to cancel a new policy for a refund", "You get 30 days after the policy arrives"),
    ),
    7: (
        Fact("7.1%", "tax-free from PPF, October to December 2026", "It is 7.1% for October to December 2026"),
        Fact("70%+", "of active funds in every category trailed their index over ten years", "more than 70% of active funds in every category trailed"),
        Fact("50%", "is about how far large-cap shares fell in 2008", "fell about 50% in 2008"),
    ),
    8: (
        Fact("Capacity", "How much loss can your situation absorb?", "How much loss can your situation absorb?"),
        Fact("Tolerance", "How much loss can you watch without selling?", "How much loss can you watch without selling?"),
        Fact("Need", "How much return do your goals require?", "How much return do your goals require?"),
    ),
    9: (
        Fact("₹12 lakh", "of taxable income carries no tax in the new regime", "No tax if taxable income is ₹12 lakh or less"),
        Fact("₹1.25 lakh", "of long-term equity gains is tax-free every year", "₹1.25 lakh of long-term equity gains is tax-free every year"),
        Fact("31 July", "is the filing date for most salaried people", "For most salaried people the date is 31 July"),
    ),
    10: (
        Fact("₹3.45 crore", "from ₹10,000 a month between 26 and 60, at 10% a year", "grows to about ₹3.45 crore"),
        Fact("₹1.20 crore", "from the same amount if you start at 36", "Starting at 36 gives about ₹1.20 crore"),
        Fact("8.25%", "was the provident fund rate for 2025-26", "8.25% for 2025-26"),
    ),
    11: (
        Fact("17 to 20 years", "is the average life still ahead of someone aged 60", "another 17 to 20 years"),
        Fact("₹14,700", "a month from 46 reaches ₹1 crore by 65, at 10% a year", "about ₹14,700 a month by 65"),
        Fact("85", "is the oldest age at which you can join the National Pension System", "open from 18 to 85"),
    ),
    12: (
        Fact("750+", "is a score lenders generally treat as good", "treat 750 and above as good"),
        Fact("45%", "a year is what an unpaid card balance can cost", "which is 45% a year"),
        Fact("4", "free credit reports a year, one from each bureau", "Each bureau must give you one free full report a year"),
    ),
    13: (
        Fact("30%", "of income is a common rule of thumb for the whole cost of housing", "should take no more than about 30% of income"),
        Fact("2 months", "of rent is the most a landlord may hold as a deposit under the model law", "no more than two months' rent for a home"),
        Fact("₹50,000", "a month: above this rent, the tenant must deduct tax", "Rent above ₹50,000 for a month or part of a month: you must deduct tax"),
    ),
    14: (
        Fact("27%", "of the price is about what you need in cash for a ready home", "About 27% of the price"),
        Fact("₹54 lakh", "of interest on a ₹50 lakh loan at 8.5% over 20 years", "₹54,13,879"),
        Fact("3 to 4.5%", "of the price is a year's rent in the large cities", "about 3 to 4.5% of its price"),
    ),
    15: (
        Fact("20/4/10", "20% down, 4 years, 10% of income: a common yardstick", "the 20/4/10 rule"),
        Fact("41%", "of the on-road price is gone after five years, on average", "41% after five"),
        Fact("₹16,135", "a month to own a ₹10 lakh car for five years, in the worked example", "₹16,135"),
    ),
    16: (
        Fact("₹7.5 lakh", "can be borrowed with no collateral at public banks", "Up to ₹7.5 lakh: no collateral"),
        Fact("Course + 1 year", "before repayment has to start", "The course period plus one year"),
        Fact("15 years", "is the longest repayment period after that", "Up to 15 years after the holiday"),
    ),
    17: (
        Fact("$250,000", "a year is the most a resident can send or spend abroad", "The yearly limit is 250,000 dollars"),
        Fact("4.13%", "extra on spending abroad with a standard credit card", "₹4,130, or 4.13%"),
        Fact("20%", "tax collected on most transfers above ₹10 lakh a year. You claim it back", "20% of the amount above ₹10 lakh in the year"),
    ),
    18: (
        Fact("₹20 lakh", "of yearly turnover from services before GST registration, in most states", "₹20 lakh for services, or ₹40 lakh if you sell only goods"),
        Fact("45 days", "is the longest a buyer may take to pay a registered small supplier", "no later than 45 days after accepting"),
        Fact("Free", "to register as a small enterprise, on the official Udyam portal only", "Free, only at [udyamregistration.gov.in]"),
    ),
    19: (
        Fact("26 weeks", "of paid maternity leave under the Code on Social Security", "26 weeks of paid maternity leave"),
        Fact("12 months", "out of work before a full provident fund withdrawal, if you resign", "only after 12 months out of covered work"),
        Fact("15100", "is the free national legal aid helpline", "legal aid helpline on 15100"),
    ),
    20: (
        Fact("21 days", "to register the birth. It is free", "Register within 21 days, and it is free."),
        Fact("9 months or more", "is the usual wait before a policy pays for a birth", "anywhere from nine months to four years"),
        Fact("Free", "delivery in a government hospital, caesarean included", "gets the delivery free, caesarean included"),
    ),
    21: (
        Fact("21 days", "to register a death. It is free, and the first certificate is free", "A death has to be registered within 21 days"),
        Fact("15 days", "is how long a bank has to settle a claim once it has all the papers", "A bank has 15 days from receiving all the papers"),
        Fact("14416", "is free, day and night, if you would like to talk to someone", "open day and night on **14416**"),
    ),
    22: (
        Fact("1930", "is the cybercrime helpline. Call it straight away", "national cybercrime helpline, **1930**"),
        Fact("5 days", "to report bank fraud, for transactions from 1 January 2027", "five calendar days from the transaction"),
        Fact("4", "nominees at most on a bank account", "up to four nominees"),
    ),
    23: (
        Fact("₹1.17 lakh", "lost per futures and options trader studied, in 2025-26", "about ₹1.17 lakh per trader"),
        Fact("43%", "of those traders were under 30", "People under 30 were 43% of all traders"),
        Fact("30%", "flat tax on crypto gains, plus surcharge and cess", "taxed at a flat 30%"),
    ),
    24: (
        Fact("5 April", "is the date to have the PPF deposit in by", "PPF deposit by 5 April"),
        Fact("31 July", "is the return date for most salaried people", "| 31 July | Income tax return"),
        Fact("Once a year", "credit reports, provident fund passbook and nominees", "Check the provident fund passbook. Check nominees"),
    ),
}

CHARTS: dict[int, Chart | Stack] = {
    1: Chart(
        "₹50,000 a month, split 50/30/20",
        "A rule of thumb to start from, not a law.",
        (
            Bar("Needs", 25000, "₹25,000", "| ₹50,000 | ₹25,000 | ₹15,000 | ₹10,000 |"),
            Bar("Wants", 15000, "₹15,000", "| ₹50,000 | ₹25,000 | ₹15,000 | ₹10,000 |"),
            Bar("Saving", 10000, "₹10,000", "| ₹50,000 | ₹25,000 | ₹15,000 | ₹10,000 |", True),
        ),
        "budget-split",
    ),
    3: Chart(
        "Where a ₹9 lakh CTC goes in a year",
        "The guide's worked example, paid in Maharashtra under the new tax regime. The provident fund line adds both shares.",
        (
            Bar("Reaches your bank, monthly pay", 709308, "₹7,09,308", "| **In-hand pay** | **₹59,117** |", True),
            Bar("Variable pay, if paid in full", 90000, "₹90,000", "| Variable pay, if paid in full | ₹90,000 | |"),
            Bar("Your provident fund", 72000, "₹72,000", "₹72,000 a year goes into the provident fund"),
            Bar("Set aside for gratuity", 20192, "₹20,192", "The ₹20,192 a year is what the employer sets aside"),
            Bar("Group health premium", 6000, "₹6,000", "| Group health premium | ₹6,000 | |"),
            Bar("Professional tax", 2500, "₹2,500", "at most ₹2,500 a year"),
        ),
        "first-salary-from-ctc-to-in-hand-pay",
    ),
    5: Chart(
        "How big the fund is if you spend ₹30,000 a month",
        "Size it on what you spend, not on what you earn.",
        (
            Bar("3 months", 90000, "₹90,000", "| ₹30,000 | ₹90,000 | ₹1,80,000 |"),
            Bar("6 months", 180000, "₹1,80,000", "| ₹30,000 | ₹90,000 | ₹1,80,000 |", True),
        ),
        "emergency-fund",
    ),
    6: Chart(
        "₹1 lakh a year for 25 years: a ULIP against an index fund",
        "At the regulator's 8% illustration rate, not a forecast. The ULIP includes ₹10 lakh of life cover; the index fund has none.",
        (
            Bar("ULIP, after its charges", 5971827, "₹59.7 lakh", "| ₹59,71,827 |", True),
            Bar("Index fund, after tax", 6755000, "₹67.6 lakh", "about ₹67,55,000"),
            Bar("Index fund, before tax", 7373000, "₹73.7 lakh", "about ₹73,73,000"),
        ),
        "ulip-against-an-index-fund",
    ),
    7: Chart(
        "₹1.5 lakh a year for 15 years",
        "Each rate is held constant, which real life never does. Equity is before tax and is not guaranteed.",
        (
            Bar("What you put in", 22.5, "₹22.5 lakh", "Total put in: ₹22,50,000"),
            Bar("PPF at 7.1%", 40.68, "₹40.7 lakh", "| ₹1,50,000 a year | ₹40.68 lakh | ₹52.42 lakh | ₹62.63 lakh |", True),
            Bar("Equity at 10%", 52.42, "₹52.4 lakh", "| ₹1,50,000 a year | ₹40.68 lakh | ₹52.42 lakh | ₹62.63 lakh |"),
            Bar("Equity at 12%", 62.63, "₹62.6 lakh", "| ₹1,50,000 a year | ₹40.68 lakh | ₹52.42 lakh | ₹62.63 lakh |"),
        ),
        "equity-15-yearly-deposits-of-150000",
    ),
    8: Chart(
        "What ₹10 lakh in shares becomes in a fall",
        "Large Indian indices fell about 50% in 2008 and about 38% in early 2020.",
        (
            Bar("Before", 1000000, "₹10 lakh", "| ₹10,00,000 | ₹2,00,000 | ₹3,50,000 | ₹5,00,000 |"),
            Bar("After a 20% fall", 800000, "₹8 lakh", "| ₹10,00,000 | ₹2,00,000 | ₹3,50,000 | ₹5,00,000 |"),
            Bar("After a 35% fall", 650000, "₹6.5 lakh", "| ₹10,00,000 | ₹2,00,000 | ₹3,50,000 | ₹5,00,000 |"),
            Bar("After a 50% fall", 500000, "₹5 lakh", "| ₹10,00,000 | ₹2,00,000 | ₹3,50,000 | ₹5,00,000 |", True),
        ),
        "what-a-fall-looks-like",
    ),
    9: Chart(
        "Tax for the year, by salary",
        "New regime, salaried, tax year 2026-27, including cess.",
        (
            Bar("₹8 lakh", 0, "Nil", "| ₹8,00,000 | ₹7,25,000 | Nil |"),
            Bar("₹12.75 lakh", 0, "Nil", "| ₹12,75,000 | ₹12,00,000 | Nil |", True),
            Bar("₹15 lakh", 97500, "₹97,500", "| ₹15,00,000 | ₹14,25,000 | ₹97,500 |"),
            Bar("₹20 lakh", 192400, "₹1,92,400", "| ₹20,00,000 | ₹19,25,000 | ₹1,92,400 |"),
            Bar("₹30 lakh", 475800, "₹4,75,800", "| ₹30,00,000 | ₹29,25,000 | ₹4,75,800 |"),
        ),
        "income-tax",
    ),
    10: Chart(
        "₹10,000 a month until 60, by the age you start",
        "At a constant 10% a year, before tax and inflation. Not guaranteed.",
        (
            Bar("Start at 26", 34539344, "₹3.45 crore", "| 26 | ₹40,80,000 | ₹3,45,39,344 |", True),
            Bar("Start at 31", 20518043, "₹2.05 crore", "| 31 | ₹34,80,000 | ₹2,05,18,043 |"),
            Bar("Start at 36", 11996057, "₹1.20 crore", "| 36 | ₹28,80,000 | ₹1,19,96,057 |"),
            Bar("Start at 41", 6816491, "₹68 lakh", "| 41 | ₹22,80,000 | ₹68,16,491 |"),
        ),
        "retirement",
    ),
    11: Chart(
        "Saving ₹1 crore: what you need to put in every month",
        "At a constant 10% a year, before tax. Not guaranteed. Five more years of work roughly halves it.",
        (
            Bar("Start at 46, stop at 60", 27260, "₹27,260", "| 46 | ₹27,260 | ₹14,670 |"),
            Bar("Start at 46, stop at 65", 14670, "₹14,670", "| 46 | ₹27,260 | ₹14,670 |", True),
            Bar("Start at 51, stop at 60", 56979, "₹56,979", "| 51 | ₹56,979 | ₹27,260 |"),
            Bar("Start at 51, stop at 65", 27260, "₹27,260", "| 51 | ₹56,979 | ₹27,260 |", True),
        ),
        "starting-later",
    ),
    12: Chart(
        "A ₹50,000 card balance left alone for a year",
        "At 3.5% a month, with nothing paid.",
        (
            Bar("What you spent", 50000, "₹50,000", "Credit card balance of ₹50,000 at 3.5% a month"),
            Bar("What you owe a year later", 75553, "₹75,553", "| ₹25,553 |", True),
        ),
        "loans",
    ),
    13: Chart(
        "Moving into a home at ₹30,000 a month",
        "With a three-month deposit and a broker. The first day costs five months of rent, ₹1,50,000.",
        (
            Bar("Security deposit", 90000, "₹90,000", "| Deposit, three months | ₹90,000 |", True),
            Bar("First month's rent", 30000, "₹30,000", "| First month's rent | ₹30,000 |"),
            Bar("Brokerage", 30000, "₹30,000", "| Brokerage, one month | ₹30,000 |"),
        ),
        "renting-a-home",
    ),
    14: Stack(
        "Where each year's home loan instalments go",
        "A ₹48 lakh loan at 8.5% over 20 years. The instalment is ₹41,656 throughout.",
        ("Interest", "Loan repaid"),
        (
            ("Year 1", 404335, "₹4,04,335", 95531, "₹95,531"),
            ("Year 5", 365811, "₹3,65,811", 134055, "₹1,34,055"),
            ("Year 10", 295123, "₹2,95,123", 204743, "₹2,04,743"),
            ("Year 15", 187163, "₹1,87,163", 312704, "₹3,12,704"),
            ("Year 20", 22274, "₹22,274", 477593, "₹4,77,593"),
        ),
        "home-loan",
    ),
    15: Chart(
        "What a ₹10 lakh car is worth as it ages",
        "Average fall in value in a 2026 resale study, on the on-road price.",
        (
            Bar("The day you buy", 1000000, "₹10 lakh", "On-road price ₹10,00,000"),
            Bar("After 1 year", 790000, "₹7.9 lakh", "| 1 year | ₹7,90,000 |"),
            Bar("After 3 years", 670000, "₹6.7 lakh", "| 3 years | ₹6,70,000 |"),
            Bar("After 5 years", 590000, "₹5.9 lakh", "| 5 years | ₹5,90,000 |", True),
        ),
        "car-loan-and-ownership",
    ),
    16: Chart(
        "What a ₹7.5 lakh education loan costs in the end",
        "At 10%: a two-year course, a one-year holiday, then ten years of repayment.",
        (
            Bar("Borrowed", 7.5, "₹7.5 lakh", "Take ₹7.5 lakh at 10%"),
            Bar("Total paid, interest paid from the start", 14.14, "₹14.14 lakh", "| Total paid | ₹15.46 lakh | ₹14.14 lakh |"),
            Bar("Total paid, interest left to build up", 15.46, "₹15.46 lakh", "| Total paid | ₹15.46 lakh | ₹14.14 lakh |", True),
        ),
        "education-loan",
    ),
    17: Chart(
        "Extra cost of spending ₹1 lakh abroad on a card",
        "The card's foreign currency markup plus 18% GST on it.",
        (
            Bar("Standard card, 3.5%", 4130, "₹4,130", "| ₹4,130, or 4.13% |", True),
            Bar("Lower-fee card, 2%", 2360, "₹2,360", "| ₹2,360, or 2.36% |"),
            Bar("Zero-markup card", 0, "Nil", "| Nil | Nil | Nil | Nil |"),
        ),
        "travel-and-foreign-money",
    ),
    18: Chart(
        "Income tax on ₹20 lakh of profit left in the business",
        "Tax year 2026-27, with no other income. Pay to partners or directors changes these figures.",
        (
            Bar("Sole owner, new regime", 208000, "₹2,08,000", "| ₹2,08,000 |", True),
            Bar("Company, 22% option", 503360, "₹5,03,360", "| ₹5,03,360 |"),
            Bar("LLP or partnership", 624000, "₹6,24,000", "| ₹6,24,000 |"),
        ),
        "starting-a-business",
    ),
    20: Chart(
        "What families paid for a birth, on average",
        "Paid from their own pocket, across all of India, in the government's 2025 health survey. A big-city private hospital can charge far more.",
        (
            Bar("Government hospital", 2299, "₹2,299", "| Government hospital or health centre | ₹2,299 | ₹801 |", True),
            Bar("Private hospital", 37630, "₹37,630", "| Private hospital | ₹37,630 | ₹32,000 |"),
        ),
    ),
    23: Chart(
        "How many individual traders lost money",
        "SEBI's studies: futures and options in 2025-26, intraday in 2022-23.",
        (
            Bar("Futures and options, all", 87.7, "87.7%", "**87.7% lost money**", True),
            Bar("Futures and options, under 30", 89, "89%", "**89% of them lost**"),
            Bar("Intraday, all", 71, "71%", "**71% of individual intraday traders lost money**"),
            Bar("Intraday, under 30", 76, "76%", "Among traders under 30, 76% lost"),
        ),
    ),
}

PERCENT_CHARTS = {23}


def missing_proofs(number: int, chapter: str, numbers: str) -> list[str]:
    """Proof texts for this chapter that appear in neither the chapter nor NUMBERS.md."""
    proofs = [f.proof for f in FACTS.get(number, ())]
    chart = CHARTS.get(number)
    if isinstance(chart, Chart):
        proofs += [b.proof for b in chart.bars]
    elif isinstance(chart, Stack):
        proofs += [f"| {row[0].split()[-1]} | {row[2]} | {row[4]} |" for row in chart.rows]
    return [p for p in proofs if p not in chapter and p not in numbers]


def facts_html(number: int) -> str:
    facts = FACTS.get(number, ())
    if not facts:
        return ""
    items = "".join(
        f'<li class="sm-fact"><span class="sm-fact__value">{html.escape(t(f.value))}</span>'
        f'<span class="sm-fact__label">{html.escape(t(f.label))}</span></li>'
        for f in facts
    )
    return f'<ul class="sm-facts" aria-label="{t("Key figures in this chapter")}">{items}</ul>'


def _figure(title: str, note: str, body: str, anchor: str) -> str:
    link = f' <a href="NUMBERS.md#{anchor}">{t("See the workings")}</a>' if anchor else ""
    return (
        f'<figure class="sm-chart"><figcaption><strong>{html.escape(t(title))}</strong></figcaption>'
        f'{body}<p class="sm-chart__note">{html.escape(t(note))}{link}</p></figure>'
    )


def _bars(chart: Chart, top: float) -> str:
    rows = []
    for bar in chart.bars:
        width = round(bar.value / top, 4)
        strong = " sm-bar--strong" if bar.strong else ""
        rows.append(
            f'<li class="sm-bar{strong}" title="{html.escape(t(bar.label))}: {html.escape(t(bar.shown))}">'
            f'<span class="sm-bar__label">{html.escape(t(bar.label))}</span>'
            f'<span class="sm-bar__track"><span class="sm-bar__fill" style="--w:{width}"></span>'
            f'<span class="sm-bar__value">{html.escape(t(bar.shown))}</span></span></li>'
        )
    return f'<ul class="sm-bars">{"".join(rows)}</ul>'


def _stack(chart: Stack) -> str:
    first, second = (t(name) for name in chart.names)
    legend = (
        f'<p class="sm-legend"><span class="sm-key sm-key--one"></span>{html.escape(first)}'
        f'<span class="sm-key sm-key--two"></span>{html.escape(second)}</p>'
    )
    rows = []
    for label, a, a_shown, b, b_shown in chart.rows:
        label = t(label)
        share = round(100 * a / (a + b), 2)
        rows.append(
            f'<li class="sm-bar" title="{label}: {first.lower()} {a_shown}, {second.lower()} {b_shown}">'
            f'<span class="sm-bar__label">{label}</span><span class="sm-split">'
            f'<span class="sm-split__one" style="width:{share}%"></span><span class="sm-split__two"></span></span>'
            f'<span class="sm-visually-hidden">{first} {a_shown}, {second} {b_shown}</span></li>'
        )
    return f'{legend}<ul class="sm-bars">{"".join(rows)}</ul>'


def chart_html(number: int) -> str:
    chart = CHARTS.get(number)
    if chart is None:
        return ""
    if isinstance(chart, Stack):
        return _figure(chart.title, chart.note, _stack(chart), chart.anchor)
    top = 100 if number in PERCENT_CHARTS else max(b.value for b in chart.bars)
    return _figure(chart.title, chart.note, _bars(chart, top), chart.anchor)
