"""The calculators must give the figures the guide already prints."""

import json
import pathlib
import re
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SUMS = ROOT / "site-assets" / "calc-sums.js"
NODE = shutil.which("node")
NUMBERS = (ROOT / "NUMBERS.md").read_text(encoding="utf-8")
needs_node = pytest.mark.skipif(NODE is None, reason="Node.js is not installed")

SALARY = {"ctc": 900000, "variable": 90000, "basic": 35000, "pf": "ceiling", "gratuity": True, "insurance": 6000, "professionalTax": 200}


def run(*calls: tuple) -> list:
    """Run [name, argument] calls in Node and return their results."""
    code = (
        f"const s=require({json.dumps(str(SUMS))});const c=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(c.map(([n,a])=>s[n](a))))"
    )
    done = subprocess.run([NODE, "-e", code], input=json.dumps(calls), capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(done.stdout)


def table_rows(heading: str, count: int) -> list[list[str]]:
    """The first table with `count` columns after a line of NUMBERS.md that starts with `heading`."""
    rows, text = [], NUMBERS[NUMBERS.index(heading):]
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")] if line.startswith("|") else []
        if len(cells) == count and not set(line) <= set("|- "):
            rows.append(cells)
        elif rows and not cells:
            break
    return rows[1:]


def rupee(text: str) -> int:
    return 0 if text.lower().startswith("nil") else int(re.sub(r"[^\d]", "", text))


@needs_node
def test_loan_matches_the_printed_table():
    rows = table_rows("## Loans", 6)
    assert len(rows) == 4
    for (name, amount, rate, term, emi, interest) in rows:
        [got] = run(("loan", {"amount": rupee(amount), "rate": float(rate.strip("%")), "years": int(term.split()[0])}))
        assert (round(got["emi"]), round(got["interest"])) == (rupee(emi), rupee(interest)), name


@needs_node
def test_loan_without_interest():
    [got] = run(("loan", {"amount": 120000, "rate": 0, "years": 1}))
    assert got["emi"] == 10000 and got["interest"] == 0


@needs_node
def test_tax_matches_the_printed_table():
    rows = table_rows("## Income tax", 3)
    assert len(rows) == 5
    got = run(*[("salaryTax", rupee(salary)) for salary, _, _ in rows])
    assert [round(g) for g in got] == [rupee(tax) for _, _, tax in rows]


@needs_node
def test_tax_just_above_the_rebate_is_limited():
    """Before cess, the tax cannot exceed the income above ₹12 lakh."""
    at, just_over, well_over = run(("incomeTax", 1200000), ("incomeTax", 1210000), ("incomeTax", 1300000))
    assert at == 0 and round(just_over) == 10400 and round(well_over) == round(75000 * 1.04)


@needs_node
def test_take_home_matches_the_worked_example():
    [got] = run(("takeHome", SALARY))
    assert "**₹59,117**" in NUMBERS and round(got["inHand"]) == 59117
    assert round(got["gross"]) == 62317 and got["pf"] == 3000 and got["tax"] == 0 and got["pfYearly"] == 72000
    assert got["variableAfterTax"] == 90000


@needs_node
def test_take_home_with_provident_fund_on_full_basic_falls_by_the_printed_amount():
    ceiling, full = run(("takeHome", SALARY), ("takeHome", {**SALARY, "pf": "full"}))
    assert "₹2,400 a month" in NUMBERS and round(ceiling["inHand"] - full["inHand"]) == 2400


@needs_node
def test_take_home_adds_up_and_taxes_variable_pay():
    [got] = run(("takeHome", {**SALARY, "ctc": 2400000, "variable": 240000, "basic": 90000}))
    parts = got["pf"] + got["esi"] + got["professionalTax"] + got["tax"] + got["inHand"]
    assert abs(parts - got["gross"]) < 0.01 and got["tax"] > 0 and 0 < got["variableAfterTax"] < 240000


@needs_node
def test_take_home_small_salary_pays_state_insurance():
    [got] = run(("takeHome", {**SALARY, "ctc": 216000, "variable": 0, "basic": 10000, "insurance": 0}))
    assert got["gross"] <= 21000 and round(got["esi"], 2) == round(got["gross"] * 0.0075, 2)


@needs_node
def test_take_home_says_when_it_cannot_answer():
    low, high = run(("takeHome", {**SALARY, "basic": 80000}), ("takeHome", {**SALARY, "ctc": 9000000, "basic": 300000}))
    assert low == {"problem": "basic"} and high == {"problem": "surcharge"}


@needs_node
def test_monthly_investing_matches_the_printed_figures():
    base = {"raise": 0, "inflation": 6}
    plain, ten, raised = run(
        ("grow", {**base, "monthly": 40000, "years": 15, "rate": 12}),
        ("grow", {**base, "monthly": 10000, "years": 34, "rate": 10}),
        ("grow", {**base, "monthly": 10000, "years": 34, "rate": 10, "raise": 10}),
    )
    assert "₹2,01,83,040" in NUMBERS and round(plain["value"]) == 20183040
    assert "₹3,45,39,344" in NUMBERS and round(ten["value"]) == 34539344 and ten["paid"] == 4080000
    assert "about ₹48 lakh buys now" in NUMBERS and 4.75e6 < ten["today"] < 4.85e6
    assert "₹10.75 crore on ₹2.95 crore" in NUMBERS
    assert round(raised["value"] / 1e7, 2) == 10.75 and round(raised["paid"] / 1e7, 2) == 2.95


@needs_node
def test_emergency_fund():
    case = {"spending": 30000, "months": 6, "saved": 40000, "saving": 10000}
    normal, stuck, done = run(("emergency", case), ("emergency", {**case, "saving": 0}), ("emergency", {**case, "saved": 500000}))
    assert "| ₹30,000 | ₹90,000 | ₹1,80,000 |" in NUMBERS
    assert (normal["target"], normal["left"], normal["wait"]) == (180000, 140000, 14)
    assert stuck["wait"] is None and done["left"] == 0 and done["wait"] == 0 and done["saved"] == 180000


@needs_node
def test_cover_is_the_gap_and_never_negative():
    case = {"spending": 40000, "years": 20, "loans": 2000000, "goals": 1500000, "savings": 1000000, "existing": 0, "income": 1200000}
    gap, none = run(("cover", case), ("cover", {**case, "savings": 90000000}))
    assert gap["living"] == 9600000 and gap["gap"] == 12100000 and round(gap["times"], 1) == 10.1
    assert none["gap"] == 0


@needs_node
def test_money_is_written_the_indian_way():
    shown = run(("rupees", 59117), ("rupees", 1234567), ("rupees", 500), ("rupees", 0), ("rupees", -12345), ("rupees", 100000))
    assert shown == ["₹59,117", "₹12,34,567", "₹500", "₹0", "−₹12,345", "₹1,00,000"]
    words = run(("inWords", 4800000), ("inWords", 16716971), ("inWords", 9999999), ("inWords", 99999), ("inWords", 100000), ("inWords", 10000000))
    assert words == ["₹48 lakh", "₹1.67 crore", "₹1 crore", "₹99,999", "₹1 lakh", "₹1 crore"]
