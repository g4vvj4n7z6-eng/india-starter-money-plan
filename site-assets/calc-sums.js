/* The sums behind the calculators. No page code here, so tests can run them.
   The tax figures are for one tax year: change TAX when the rules change. */
(function (root, make) {
  "use strict";
  if (typeof module === "object" && module.exports) module.exports = make();
  else root.StarterSums = make();
})(this, function () {
  "use strict";

  var TAX = Object.freeze({
    year: "2026-27", standardDeduction: 75000, step: 400000, rates: Object.freeze([0, 0.05, 0.1, 0.15, 0.2, 0.25]), topRate: 0.3,
    rebateUpTo: 1200000, cess: 0.04, surchargeFrom: 5000000
  });
  var PF = Object.freeze({ rate: 0.12, ceiling: 25000 });
  var ESI = Object.freeze({ upTo: 21000, employee: 0.0075, employer: 0.0325 });
  var GRATUITY = 15 / 26;

  /* New regime, resident, no income taxed at special rates. Includes cess. */
  function incomeTax(taxable) {
    var tax = 0;
    TAX.rates.forEach(function (rate, i) {
      tax += rate * Math.max(0, Math.min(taxable, (i + 1) * TAX.step) - i * TAX.step);
    });
    tax += TAX.topRate * Math.max(0, taxable - TAX.rates.length * TAX.step);
    if (taxable <= TAX.rebateUpTo) tax = 0;
    else tax = Math.min(tax, taxable - TAX.rebateUpTo);
    return tax * (1 + TAX.cess);
  }

  function salaryTax(salary) {
    return incomeTax(Math.max(0, salary - TAX.standardDeduction));
  }

  /* pf: "ceiling", "full" or "none". Yearly: ctc, variable, insurance. Monthly: basic, professionalTax. */
  function takeHome(v) {
    var pf = v.pf === "none" ? 0 : PF.rate * (v.pf === "full" ? v.basic : Math.min(v.basic, PF.ceiling));
    var gratuity = v.gratuity ? v.basic * GRATUITY : 0;
    var fixed = v.ctc - v.variable - v.insurance - gratuity - 12 * pf;
    var gross = fixed / 12;
    var hasEsi = gross <= ESI.upTo;
    if (hasEsi) gross = gross / (1 + ESI.employer);
    if (gross < v.basic) return { problem: "basic" };
    var yearly = gross * 12;
    if (yearly + v.variable - TAX.standardDeduction > TAX.surchargeFrom) return { problem: "surcharge" };
    var tax = salaryTax(yearly);
    var taxWithVariable = salaryTax(yearly + v.variable);
    var esi = hasEsi ? gross * ESI.employee : 0;
    return {
      gross: gross, pf: pf, esi: esi, professionalTax: v.professionalTax, tax: tax / 12,
      inHand: gross - pf - esi - v.professionalTax - tax / 12,
      variableAfterTax: v.variable - (taxWithVariable - tax), pfYearly: 24 * pf
    };
  }

  function loan(v) {
    var months = Math.round(v.years * 12);
    var r = v.rate / 1200;
    var emi = r === 0 ? v.amount / months : v.amount * r / (1 - Math.pow(1 + r, -months));
    return { emi: emi, months: months, total: emi * months, interest: emi * months - v.amount };
  }

  /* Paid in at the start of each month; the yearly rate is divided by 12. */
  function grow(v) {
    var value = 0, paid = 0, monthly = v.monthly;
    for (var month = 0; month < v.years * 12; month += 1) {
      if (month > 0 && month % 12 === 0) monthly *= 1 + v.raise / 100;
      value = (value + monthly) * (1 + v.rate / 1200);
      paid += monthly;
    }
    return { value: value, paid: paid, growth: value - paid, today: value / Math.pow(1 + v.inflation / 100, v.years) };
  }

  function emergency(v) {
    var target = v.spending * v.months;
    var left = Math.max(0, target - v.saved);
    return { target: target, left: left, saved: Math.min(v.saved, target), wait: left === 0 ? 0 : v.saving > 0 ? Math.ceil(left / v.saving) : null };
  }

  function cover(v) {
    var living = v.spending * 12 * v.years;
    var needed = living + v.loans + v.goals;
    var has = v.savings + v.existing;
    var gap = Math.max(0, needed - has);
    return { living: living, needed: needed, has: has, gap: gap, times: v.income > 0 ? gap / v.income : null };
  }

  /* 1234567 becomes 12,34,567. */
  function commas(number) {
    var digits = String(Math.abs(Math.round(number)));
    var head = digits.slice(0, -3).replace(/\B(?=(\d\d)+$)/g, ",");
    return (Math.round(number) < 0 ? "\u2212" : "") + (head ? head + "," : "") + digits.slice(-3);
  }

  function rupees(number) {
    return commas(number).replace(/^(\u2212?)/, "$1\u20b9");
  }

  function trim(number) {
    return number.toFixed(2).replace(/\.?0+$/, "");
  }

  /* 4800000 becomes "₹48 lakh". Under a lakh the figure is shown in full. */
  function inWords(number) {
    if (Math.round(number / 1e3) >= 1e4) return "\u20b9" + trim(number / 1e7) + " crore";
    if (number >= 1e5) return "\u20b9" + trim(number / 1e5) + " lakh";
    return rupees(number);
  }

  return Object.freeze({
    TAX: TAX, PF: PF, incomeTax: incomeTax, salaryTax: salaryTax, takeHome: takeHome, loan: loan, grow: grow,
    emergency: emergency, cover: cover, commas: commas, rupees: rupees, inWords: inWords
  });
});
