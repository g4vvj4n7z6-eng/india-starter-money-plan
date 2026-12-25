/* Builds the calculators on a page. The sums are in calc-sums.js.
   Nothing typed here is saved or sent anywhere. */
(function () {
  "use strict";
  var S = window.StarterSums, T = window.StarterWords;
  var places = document.querySelectorAll("[data-calc]");
  if (!S || !places.length) return;

  var MONEY = "money", PERCENT = "percent", COUNT = "count";
  var CR = 1e7, LAKH = 1e5;

  function money(key, label, value, top, step, extra) {
    return Object.assign({ key: key, label: label, value: value, kind: MONEY, min: 0, max: 100 * CR, top: top, step: step }, extra);
  }
  function percent(key, label, value, top, max, extra) {
    return Object.assign({ key: key, label: label, value: value, kind: PERCENT, min: 0, max: max, top: top, step: 0.25 }, extra);
  }
  function count(key, label, value, unit, min, top, max, extra) {
    return Object.assign({ key: key, label: label, value: value, kind: COUNT, unit: unit, min: min, max: max, bottom: min, top: top, step: 1 }, extra);
  }
  function months(n) { return n === 1 ? T("{n} month", { n: n }) : T("{n} months", { n: n }); }
  function years(n) { return n === 1 ? T("{n} year", { n: n }) : T("{n} years", { n: n }); }
  function monthsInWords(count) {
    var whole = Math.floor(count / 12), rest = count % 12;
    if (!whole) return months(rest);
    return rest ? T("{years} and {months}", { years: years(whole), months: months(rest) }) : years(whole);
  }
  /* "₹48 lakh", with the unit in the reader's language. */
  function inWords(number) {
    return S.inWords(number).replace(" crore", " " + T("crore")).replace(" lakh", " " + T("lakh"));
  }

  /* Each calculator: its boxes, and what to show for the values typed.
     follows: until the reader changes this box, it stays the same share of another box. */
  var CALCULATORS = {
    pay: {
      fields: [
        money("ctc", T("CTC a year"), 900000, 5000000, 10000, { min: 60000 }),
        money("variable", T("Variable or bonus pay in that CTC, a year"), 90000, 1000000, 5000, { follows: ["ctc", 0.1, 1000] }),
        money("basic", T("Basic pay and dearness allowance, a month"), 35000, 200000, 500, { follows: ["ctc", 35 / 900, 500], hint: T("Use the figure in your offer letter or payslip.") }),
        { key: "pf", label: T("Provident fund, from you and your employer"), kind: "choice", value: "ceiling",
          options: [["ceiling", T("12% of \u20b925,000 at most")], ["full", T("12% of full basic pay")], ["none", T("None")]] },
        money("insurance", T("Insurance counted in CTC, a year"), 6000, 50000, 500),
        money("professionalTax", T("Professional tax, a month"), 200, 300, 10, { max: 2500, hint: T("\u20b9200 in Maharashtra and Karnataka. Some states charge none.") }),
        { key: "gratuity", label: T("Gratuity is counted in CTC"), kind: "tick", value: true }
      ],
      show: function (v) {
        var r = S.takeHome(v);
        if (r.problem === "basic") return { problem: T("The basic pay is more than what is left of this CTC. Check the CTC, the variable pay and the basic pay.") };
        if (r.problem === "surcharge") return { problem: T("This calculator stops at \u20b950 lakh of taxable pay a year. Above that an extra tax, called a surcharge, begins.") };
        var paper = v.ctc / 12;
        return {
          label: T("Reaches your bank each month"), value: S.rupees(r.inHand),
          sub: T("{share}% of CTC \u00f7 12, which is {amount}", { share: Math.round(100 * r.inHand / paper), amount: S.rupees(paper) }),
          split: [[T("In hand"), r.inHand, "two"], [T("Everything else"), paper - r.inHand, "one"]],
          lines: [
            [T("Monthly pay before deductions"), S.rupees(r.gross)],
            [T("Your provident fund"), minus(r.pf)],
            r.esi ? [T("State insurance (ESI), 0.75%"), minus(r.esi)] : null,
            [T("Professional tax"), minus(v.professionalTax)],
            [T("Income tax, new regime"), r.tax ? minus(r.tax) : T("Nil")],
            v.variable ? [T("Variable pay after tax, if paid in full"), T("{amount} a year", { amount: S.rupees(r.variableAfterTax) })] : null,
            r.pf ? [T("Going into your provident fund"), T("{amount} a year", { amount: S.rupees(r.pfYearly) })] : null
          ]
        };
      }
    },
    fund: {
      fields: [
        money("spending", T("Your spending a month"), 30000, 200000, 1000, { min: 1000 }),
        count("months", T("Months to cover"), 6, "month", 1, 12, 36, { hint: T("3 to 6 is usual. Often 6 to 12 if your income is irregular.") }),
        money("saved", T("Already set aside"), 40000, 1000000, 5000),
        money("saving", T("You can add each month"), 10000, 100000, 500)
      ],
      show: function (v) {
        var r = S.emergency(v);
        var wait = r.left === 0 ? T("You are there") : r.wait === null ? T("Add a monthly amount to see") : monthsInWords(r.wait);
        return {
          label: T("Your emergency fund"), value: S.rupees(r.target),
          sub: r.left === 0 ? T("You already have this much.") : T("{amount} left to save", { amount: S.rupees(r.left) }),
          split: [[T("Set aside"), r.saved, "two"], [T("Left to save"), r.left, "one"]],
          lines: [[T("Time to get there"), wait], [T("If spending rises by \u20b91,000 a month, the fund grows by"), S.rupees(1000 * v.months)]]
        };
      }
    },
    cover: {
      fields: [
        money("spending", T("What your family spends a month, without you"), 40000, 300000, 1000, { min: 1000 }),
        count("years", T("Years they would need it"), 20, "year", 1, 40, 60),
        money("loans", T("Loans to clear"), 2000000, 2 * CR, LAKH / 2),
        money("goals", T("Big goals to pay for, such as education"), 1500000, 2 * CR, LAKH / 2),
        money("savings", T("Savings they could use"), 1000000, 2 * CR, LAKH / 2, { hint: T("Leave out the home they live in.") }),
        money("existing", T("Life cover you already have"), 0, 3 * CR, LAKH, { hint: T("Cover from your employer ends with the job.") }),
        money("income", T("Your income a year"), 1200000, 5000000, 10000)
      ],
      show: function (v) {
        var r = S.cover(v);
        return {
          label: T("The gap life cover would fill"), value: inWords(r.gap),
          sub: r.gap === 0 ? T("What they have already covers this.") : r.times === null ? "" : T("About {times} times your yearly income", { times: r.times.toFixed(1).replace(".0", "") }),
          split: [[T("Already there"), Math.min(r.has, r.needed), "two"], [T("The gap"), r.gap, "one"]],
          lines: [
            [T("Living costs for {years}", { years: years(v.years) }), inWords(r.living)],
            [T("Loans and goals"), inWords(v.loans + v.goals)],
            [T("Less savings and cover you have"), minus(r.has, inWords)]
          ],
          after: r.times > 25 ? T("Insurers limit cover by income, from about 15 to 25 times a year\u2019s income or more for people under 35. This gap may be above what one would sell you.") : ""
        };
      }
    },
    grow: {
      fields: [
        money("monthly", T("Amount each month"), 10000, 200000, 500, { min: 100 }),
        count("years", T("For how long"), 15, "year", 1, 40, 60),
        percent("rate", T("Return a year"), 10, 15, 20, { hint: T("A guess, not a promise. 10 to 12% is roughly what large Indian companies have returned over long periods.") }),
        percent("raise", T("Raise the amount each year by"), 0, 20, 50, { step: 1 }),
        percent("inflation", T("Prices rise a year by"), 6, 12, 20)
      ],
      show: function (v) {
        var r = S.grow(v);
        var low = S.grow(Object.assign({}, v, { rate: Math.max(0, v.rate - 3) }));
        return {
          label: T("Might grow to"), value: inWords(r.value),
          sub: T("In today\u2019s money, about {amount}", { amount: inWords(r.today) }),
          split: [[T("You pay in"), r.paid, "two"], [T("Growth"), r.growth, "one"]],
          lines: [
            [T("You pay in"), inWords(r.paid)],
            [T("Growth, before tax"), inWords(r.growth)],
            v.rate >= 3 ? [T("If the return is 3 points lower"), inWords(low.value)] : null
          ]
        };
      }
    },
    loan: {
      fields: [
        money("amount", T("Loan amount"), 5000000, 2 * CR, LAKH / 2, { min: 1000 }),
        percent("rate", T("Interest rate a year"), 8.5, 20, 60, { step: 0.05 }),
        count("years", T("To repay over"), 20, "year", 1, 30, 40),
        money("pay", T("Your take-home pay a month"), 0, 500000, 1000, { hint: T("Leave at 0 to skip this.") })
      ],
      show: function (v) {
        var r = S.loan(v);
        var longer = v.years > 1 ? S.loan(Object.assign({}, v, { years: Math.max(1, Math.round(v.years * 0.75)) })) : null;
        return {
          label: T("Monthly instalment (EMI)"), value: S.rupees(r.emi),
          sub: v.pay > 0 ? T("{share}% of your take-home pay", { share: Math.round(100 * r.emi / v.pay) }) : T("for {months}", { months: months(r.months) }),
          split: [[T("Loan"), v.amount, "two"], [T("Interest"), r.interest, "one"]],
          lines: [
            [T("Total interest"), inWords(r.interest)],
            [T("Total you repay"), inWords(r.total)],
            longer && longer.months < r.months ? [T("Over {years} instead", { years: years(longer.months / 12) }), T("{emi} a month, {interest} interest", { emi: S.rupees(longer.emi), interest: inWords(longer.interest) })] : null
          ]
        };
      }
    }
  };

  function minus(number, write) {
    return (number > 0 ? "\u2212 " : "") + (write || S.rupees)(number);
  }

  function make(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function read(text) {
    var clean = text.replace(/[\u20b9,%\s]/g, "");
    return /^\d*\.?\d+$|^\d+\.$/.test(clean) ? parseFloat(clean) : NaN;
  }

  function write(field, value) {
    return field.kind === MONEY ? S.commas(value) : String(Math.round(value * 100) / 100);
  }

  function limits(field) {
    var show = function (n) { return field.kind === MONEY ? inWords(n) : write(field, n) + (field.kind === PERCENT ? "%" : ""); };
    var values = { from: show(field.min), to: show(field.max) };
    return field.kind === COUNT ? T("Type a whole number from {from} to {to}.", values) : T("Type a number from {from} to {to}.", values);
  }

  function build(place, index) {
    var plan = CALCULATORS[place.dataset.calc];
    if (!plan) return;
    var start = JSON.parse(place.dataset.start || "{}");
    var boxes = [];
    var form = make("form", "sm-calc__form");
    var result = make("div", "sm-calc__result");
    form.noValidate = true;

    plan.fields.forEach(function (original) {
      var field = Object.assign({}, original, original.key in start ? { value: start[original.key] } : {});
      boxes.push(field.kind === "choice" ? choiceBox(field) : field.kind === "tick" ? tickBox(field) : numberBox(field));
    });

    function id(field) { return "calc-" + index + "-" + field.key; }

    function numberBox(field) {
      var wrap = make("div", "sm-field");
      var label = make("label", "sm-field__label", field.label);
      var row = make("div", "sm-field__row");
      var input = make("input", "sm-field__input");
      var range = make("input", "sm-field__range");
      var words = make("p", "sm-field__note");
      label.htmlFor = input.id = id(field);
      words.id = id(field) + "-note";
      input.type = "text";
      input.inputMode = field.kind === PERCENT ? "decimal" : "numeric";
      input.autocomplete = "off";
      input.setAttribute("aria-describedby", words.id);
      range.type = "range";
      range.min = field.bottom || 0; range.max = field.top; range.step = field.step;
      range.tabIndex = -1;
      range.setAttribute("aria-hidden", "true");
      if (field.kind === MONEY) row.append(make("span", "sm-field__unit", "\u20b9"));
      row.append(input);
      if (field.kind === PERCENT) row.append(make("span", "sm-field__unit", "%"));
      var unit = field.kind === COUNT ? make("span", "sm-field__unit") : null;
      if (unit) row.append(unit);
      wrap.append(label, row, range, words);

      var box = { field: field, node: wrap, touched: false };
      box.value = function () {
        var value = read(input.value);
        if (field.kind === COUNT && value % 1) return NaN;
        return value >= field.min && value <= field.max ? value : NaN;
      };
      box.paint = function () {
        var value = box.value(), bad = isNaN(value);
        wrap.classList.toggle("is-wrong", bad);
        input.setAttribute("aria-invalid", String(bad));
        var big = field.kind === MONEY && value >= LAKH ? inWords(value) + (field.hint ? ". " : "") : "";
        words.textContent = bad ? limits(field) : big + (field.hint || "");
        if (unit) unit.textContent = T(field.unit + (value === 1 ? "" : "s"));
        if (bad) return;
        range.value = value;
        range.style.setProperty("--at", 100 * (range.value - range.min) / (range.max - range.min) + "%");
      };
      box.set = function (value) { input.value = write(field, value); };
      box.reset = function () { box.touched = false; box.set(field.value); };
      input.addEventListener("input", function () { changed(box); });
      input.addEventListener("blur", function () { if (!isNaN(box.value())) box.set(box.value()); });
      range.addEventListener("input", function () { box.set(Math.max(field.min, parseFloat(range.value))); changed(box); });
      return box;
    }

    function choiceBox(field) {
      var wrap = make("fieldset", "sm-field sm-field--choice");
      wrap.append(make("legend", "sm-field__label", field.label));
      var row = make("div", "sm-field__options");
      field.options.forEach(function (option) {
        var label = make("label", "sm-option");
        var input = make("input");
        input.type = "radio"; input.name = id(field); input.value = option[0];
        input.addEventListener("change", update);
        label.append(input, make("span", "", option[1]));
        row.append(label);
      });
      wrap.append(row);
      return {
        field: field, node: wrap, paint: function () {},
        value: function () { return row.querySelector("input:checked").value; },
        reset: function () { row.querySelector('input[value="' + field.value + '"]').checked = true; }
      };
    }

    function tickBox(field) {
      var wrap = make("label", "sm-field sm-field--tick");
      var input = make("input");
      input.type = "checkbox";
      input.addEventListener("change", update);
      wrap.append(input, make("span", "", field.label));
      return {
        field: field, node: wrap, paint: function () {},
        value: function () { return input.checked; },
        reset: function () { input.checked = field.value; }
      };
    }

    function changed(box) {
      box.touched = true;
      var value = box.value();
      if (!isNaN(value)) {
        boxes.forEach(function (other) {
          var rule = other.field.follows;
          if (rule && !other.touched && rule[0] === box.field.key) other.set(Math.round(value * rule[1] / rule[2]) * rule[2]);
        });
      }
      update();
    }

    var label = make("p", "sm-calc__label"), big = make("p", "sm-calc__value"), sub = make("p", "sm-calc__sub");
    var bar = make("div", "sm-calc__bar"), legend = make("p", "sm-calc__legend");
    var lines = make("dl", "sm-calc__lines"), after = make("p", "sm-calc__after");
    var headline = make("div", "sm-calc__headline"), detail = make("div", "sm-calc__detail");
    headline.setAttribute("role", "status");
    bar.setAttribute("aria-hidden", "true");
    headline.append(label, big, sub);
    detail.append(bar, legend, lines, after);
    result.append(headline, detail);

    function update() {
      var values = {}, wrong = false;
      boxes.forEach(function (box) {
        box.paint();
        values[box.field.key] = box.value();
        if (typeof values[box.field.key] === "number" && isNaN(values[box.field.key])) wrong = true;
      });
      var out = wrong ? { problem: T("Fix the box marked in red to see the answer.") } : plan.show(values);
      result.classList.toggle("is-empty", Boolean(out.problem));
      label.textContent = out.problem ? T("No answer yet") : out.label;
      big.textContent = out.problem ? "" : out.value;
      sub.textContent = out.problem || out.sub;
      bar.replaceChildren(); legend.replaceChildren(); lines.replaceChildren();
      after.textContent = out.after || "";
      if (out.problem) return;
      var total = out.split.reduce(function (sum, part) { return sum + Math.max(0, part[1]); }, 0);
      out.split.forEach(function (part) {
        var share = total ? 100 * Math.max(0, part[1]) / total : 0;
        var slice = make("span", "sm-calc__slice sm-calc__slice--" + part[2]);
        slice.style.width = share + "%";
        slice.hidden = share === 0;
        bar.append(slice);
        var key = make("span", "sm-calc__key");
        key.append(make("span", "sm-key sm-calc__dot--" + part[2]), part[0] + " " + Math.round(share) + "%");
        legend.append(key);
      });
      out.lines.filter(Boolean).forEach(function (line) {
        var row = make("div");
        row.append(make("dt", "", line[0]), make("dd", "", line[1]));
        lines.append(row);
      });
    }

    var again = make("button", "sm-calc__reset", T("Back to the example"));
    again.type = "button";
    again.addEventListener("click", function () { boxes.forEach(function (box) { box.reset(); }); update(); });

    boxes.forEach(function (box) { form.append(box.node); box.reset(); });
    form.append(again);
    form.addEventListener("submit", function (event) { event.preventDefault(); });
    var body = make("div", "sm-calc__body");
    body.append(form, result);
    place.replaceChildren(body);
    update();
  }

  places.forEach(build);
})();
