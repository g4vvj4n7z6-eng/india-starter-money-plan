/* The questions of "Where should I start?" and which chapters each answer leads to.
   No page code here, so tests can run it. It gives a reading order, not advice. */
(function (root, make) {
  "use strict";
  if (typeof module === "object" && module.exports) module.exports = make();
  else root.StarterStart = make();
})(this, function () {
  "use strict";

  var QUESTIONS = [
    { key: "age", ask: "How old are you?", options: [["under25", "Under 25"], ["25to34", "25 to 34"], ["35to54", "35 to 54"], ["55up", "55 or over"]] },
    { key: "work", ask: "How do you earn?", options: [["salary", "A salary"], ["self", "I work for myself"], ["none", "Not earning right now"], ["retired", "I am retired"]] },
    { key: "debt", ask: "Do you owe money on a credit card or a personal loan?", options: [["yes", "Yes"], ["no", "No, or I clear it every month"]] },
    { key: "have", ask: "Which of these do you already have?", hint: "Pick all that fit.", many: true, options: [
      ["fund", "3 months of spending set aside"], ["health", "My own health insurance"],
      ["life", "Life cover, or nobody depends on my income"], ["nominee", "A nominee on every account"]] },
    { key: "soon", ask: "Is any of this happening now, or soon?", hint: "Pick all that fit.", many: true, options: [
      ["job", "A first or new job"], ["rent", "Renting a home"], ["home", "Buying a home"], ["car", "Buying a car"], ["study", "Higher studies"],
      ["travel", "A trip abroad"], ["business", "Starting a business"], ["baby", "Having a baby"],
      ["change", "Marriage, separation or a career break"], ["parent", "A parent has died"]] }
  ];

  var SOON = [
    ["job", 3, "Check the offer, and see what will really reach your bank."],
    ["baby", 20, "The costs, the leave and the papers, most of them easier before the birth."],
    ["change", 19, "What to sort out, and in what order, when life changes."],
    ["rent", 13, "Know the deposit, the agreement and your rights before you sign."],
    ["home", 14, "The full cost, the loan, and what to check before you pay anything."],
    ["study", 16, "Weigh the course, and see what the loan adds up to."],
    ["business", 18, "Test the idea and register it properly, without risking your home."],
    ["car", 15, "What it costs to own, not only to buy."],
    ["travel", 17, "Avoid the extra charges on cards, cash and transfers."]
  ];

  /* Returns the chapters to read, most useful first: [{ chapter, why }]. */
  function chaptersFor(answers) {
    var have = answers.have || [], soon = answers.soon || [], list = [];
    function has(item) { return have.indexOf(item) >= 0; }
    function add(chapter, why) {
      if (!list.some(function (item) { return item.chapter === chapter; })) list.push({ chapter: chapter, why: why });
    }
    var retired = answers.work === "retired", debt = answers.debt === "yes";
    var late = answers.age === "35to54" || answers.age === "55up";

    if (soon.indexOf("parent") >= 0) add(21, "What needs doing now, and what can wait. Take it slowly.");
    if (debt) add(12, "Card and personal loan debt is costly. Clearing it comes before investing.");
    SOON.forEach(function (rule) { if (soon.indexOf(rule[0]) >= 0) add(rule[1], rule[2]); });
    if (retired) add(11, "Covers the senior schemes, health cover and tax after you retire.");
    else if (late) add(11, "Made for people who start at 35, 45, 55 or after.");
    if (!has("fund")) add(1, "The habits that everything else is built on.");
    if (answers.work === "none") add(4, "Which accounts to open first, and the papers you need.");
    if (!has("fund")) add(5, "Money set aside keeps a bad month from turning into a loan.");
    if (!has("health")) add(6, "One hospital stay can undo years of saving.");
    else if (!has("life")) add(6, "If someone depends on your income, life cover protects them.");
    if (answers.work === "self") add(2, "Nothing is automatic when you work for yourself. See what to set up.");
    if (!has("nominee")) add(22, "Name nominees and keep one list, so your family can find everything.");
    if (!debt && has("fund") && has("health")) {
      add(8, "Work out how much risk suits you before choosing where money goes.");
      add(7, "How each kind of investment works, and what it costs.");
      if (!retired) add(10, "How much you may need, and what the provident fund and NPS do.");
    }
    add(24, "A few dates a year keep all of this in order.");
    return list;
  }

  return Object.freeze({ QUESTIONS: QUESTIONS, chaptersFor: chaptersFor });
});
