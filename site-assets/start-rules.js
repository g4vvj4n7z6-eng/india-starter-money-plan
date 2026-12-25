/* The questions of "Where should I start?" and which chapters each answer leads to.
   No page code here, so tests can run it. It gives a reading order, not advice. */
(function (root, make) {
  "use strict";
  if (typeof module === "object" && module.exports) module.exports = make();
  else root.StarterStart = make();
})(this, function () {
  "use strict";

  /* W() marks a phrase for tools/ to find. The page puts it into the reader's language when it shows it. */
  function W(text) { return text; }

  var QUESTIONS = [
    { key: "age", ask: W("How old are you?"), options: [["under25", W("Under 25")], [W("25to34"), W("25 to 34")], [W("35to54"), W("35 to 54")], [W("55up"), W("55 or over")]] },
    { key: "work", ask: W("How do you earn?"), options: [["salary", W("A salary")], ["self", W("I work for myself")], ["none", W("Not earning right now")], ["retired", W("I am retired")]] },
    { key: "debt", ask: W("Do you owe money on a credit card or a personal loan?"), options: [["yes", W("Yes")], ["no", W("No, or I clear it every month")]] },
    { key: "have", ask: W("Which of these do you already have?"), hint: W("Pick all that fit."), many: true, options: [
      ["fund", W("3 months of spending set aside")], ["health", W("My own health insurance")],
      ["life", W("Life cover, or nobody depends on my income")], ["nominee", W("A nominee on every account")]] },
    { key: "soon", ask: W("Is any of this happening now, or soon?"), hint: W("Pick all that fit."), many: true, options: [
      ["job", W("A first or new job")], ["rent", W("Renting a home")], ["home", W("Buying a home")], ["car", W("Buying a car")], ["study", W("Higher studies")],
      ["travel", W("A trip abroad")], ["business", W("Starting a business")], ["baby", W("Having a baby")],
      ["change", W("Marriage, separation or a career break")], ["parent", W("A parent has died")]] }
  ];

  var SOON = [
    ["job", 3, W("Check the offer, and see what will really reach your bank.")],
    ["baby", 20, W("The costs, the leave and the papers, most of them easier before the birth.")],
    ["change", 19, W("What to sort out, and in what order, when life changes.")],
    ["rent", 13, W("Know the deposit, the agreement and your rights before you sign.")],
    ["home", 14, W("The full cost, the loan, and what to check before you pay anything.")],
    ["study", 16, W("Weigh the course, and see what the loan adds up to.")],
    ["business", 18, W("Test the idea and register it properly, without risking your home.")],
    ["car", 15, W("What it costs to own, not only to buy.")],
    ["travel", 17, W("Avoid the extra charges on cards, cash and transfers.")]
  ];

  /* Returns the chapters to read, most useful first: [{ chapter, why }]. */
  function chaptersFor(answers) {
    var have = answers.have || [], soon = answers.soon || [], list = [];
    function has(item) { return have.indexOf(item) >= 0; }
    function add(chapter, why) {
      if (!list.some(function (item) { return item.chapter === chapter; })) list.push({ chapter: chapter, why: why });
    }
    var retired = answers.work === "retired", debt = answers.debt === "yes";
    var late = answers.age === W("35to54") || answers.age === W("55up");

    if (soon.indexOf("parent") >= 0) add(21, W("What needs doing now, and what can wait. Take it slowly."));
    if (debt) add(12, W("Card and personal loan debt is costly. Clearing it comes before investing."));
    SOON.forEach(function (rule) { if (soon.indexOf(rule[0]) >= 0) add(rule[1], rule[2]); });
    if (retired) add(11, W("Covers the senior schemes, health cover and tax after you retire."));
    else if (late) add(11, W("Made for people who start at 35, 45, 55 or after."));
    if (!has("fund")) add(1, W("The habits that everything else is built on."));
    if (answers.work === "none") add(4, W("Which accounts to open first, and the papers you need."));
    if (!has("fund")) add(5, W("Money set aside keeps a bad month from turning into a loan."));
    if (!has("health")) add(6, W("One hospital stay can undo years of saving."));
    else if (!has("life")) add(6, W("If someone depends on your income, life cover protects them."));
    if (answers.work === "self") add(2, W("Nothing is automatic when you work for yourself. See what to set up."));
    if (!has("nominee")) add(22, W("Name nominees and keep one list, so your family can find everything."));
    if (!debt && has("fund") && has("health")) {
      add(8, W("Work out how much risk suits you before choosing where money goes."));
      add(7, W("How each kind of investment works, and what it costs."));
      if (!retired) add(10, W("How much you may need, and what the provident fund and NPS do."));
    }
    add(24, W("A few dates a year keep all of this in order."));
    return list;
  }

  return Object.freeze({ QUESTIONS: QUESTIONS, chaptersFor: chaptersFor });
});
