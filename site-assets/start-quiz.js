/* "Where should I start?" on the home page. The rules are in start-rules.js.
   Titles, links and drawings come from the chapter cards on the same page.
   Nothing chosen here is saved or sent anywhere. */
(function () {
  "use strict";
  var rules = window.StarterStart, T = window.StarterWords;
  var place = document.querySelector("[data-start-quiz]");
  if (!rules || !place) return;
  var FIRST = 4;
  var answers = {}, step = 0;

  function make(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function button(className, text, onClick) {
    var node = make("button", className, text);
    node.type = "button";
    node.addEventListener("click", onClick);
    return node;
  }

  function show(nodes, focus) {
    var panel = make("div", "sm-quiz__panel");
    panel.append.apply(panel, nodes);
    place.replaceChildren(panel);
    if (!focus) return;
    panel.querySelector("h3").focus({ preventScroll: true });
    var top = place.closest(".sm-quiz").getBoundingClientRect().top;
    if (top < 0) place.closest(".sm-quiz").scrollIntoView();
  }

  function heading(text) {
    var node = make("h3", "sm-quiz__ask", text);
    node.tabIndex = -1;
    return node;
  }

  function go(to) {
    step = to;
    if (step < rules.QUESTIONS.length) question(true);
    else result();
  }

  function question(focus) {
    var q = rules.QUESTIONS[step], total = rules.QUESTIONS.length;
    var progress = make("p", "sm-quiz__step", T("Question {number} of {total}", { number: step + 1, total: total }));
    var bar = make("div", "sm-quiz__bar");
    bar.setAttribute("aria-hidden", "true");
    for (var i = 0; i < total; i += 1) bar.append(make("span", i <= step ? "is-done" : ""));
    var options = make("div", "sm-quiz__options"), foot = make("div", "sm-quiz__foot"), next = null;
    var picked = q.many ? answers[q.key] || [] : [];

    function label() { next.textContent = picked.length ? T("Next") : T("None of these"); }

    q.options.forEach(function (option) {
      var node = button("sm-quiz__option", T(option[1]), function () {
        if (!q.many) {
          answers = Object.assign({}, answers, pair(q.key, option[0]));
          go(step + 1);
          return;
        }
        picked = picked.indexOf(option[0]) >= 0 ? picked.filter(function (key) { return key !== option[0]; }) : picked.concat(option[0]);
        node.setAttribute("aria-pressed", String(picked.indexOf(option[0]) >= 0));
        label();
      });
      var chosen = q.many ? picked.indexOf(option[0]) >= 0 : answers[q.key] === option[0];
      if (q.many) node.setAttribute("aria-pressed", String(chosen));
      else if (chosen) node.classList.add("is-chosen");
      options.append(node);
    });
    if (step > 0) foot.append(button("sm-quiz__back", T("Back"), function () { go(step - 1); }));
    if (q.many) {
      next = button("sm-button sm-button--primary", "", function () {
        answers = Object.assign({}, answers, pair(q.key, picked));
        go(step + 1);
      });
      label();
      foot.append(next);
    }
    var nodes = [progress, bar, heading(T(q.ask))];
    if (q.hint) nodes.push(make("p", "sm-quiz__hint", T(q.hint)));
    show(nodes.concat(options, foot), focus);
  }

  function pair(key, value) {
    var made = {};
    made[key] = value;
    return made;
  }

  function cardOf(chapter) {
    var card = document.querySelector('.sm-card[href^="' + (chapter < 10 ? "0" : "") + chapter + '-"]');
    return card && { href: card.getAttribute("href"), tint: card.className.match(/sm-tint-\d/)[0], title: card.querySelector(".sm-card__title").textContent, art: card.querySelector(".sm-card__art svg") };
  }

  function result() {
    var found = rules.chaptersFor(answers).map(function (item) { return { why: item.why, number: item.chapter, card: cardOf(item.chapter) }; })
      .filter(function (item) { return item.card; });
    var list = make("ol", "sm-quiz__list");
    found.slice(0, FIRST).forEach(function (item) {
      var row = make("li"), link = make("a", "sm-quiz__pick " + item.card.tint), art = make("span", "sm-quiz__art"), words = make("span", "sm-quiz__words");
      link.href = item.card.href;
      if (item.card.art) art.append(item.card.art.cloneNode(true));
      words.append(make("span", "sm-quiz__title", item.card.title), make("span", "sm-quiz__why", T(item.why)));
      link.append(art, words);
      row.append(link);
      list.append(row);
    });
    var gentle = (answers.soon || []).indexOf("parent") >= 0;
    var nodes = [
      heading(gentle ? T("We are sorry for your loss. Start here.") : T("Start with these")),
      make("p", "sm-quiz__hint", gentle ? T("There is no rush. Read the first one now, and the rest when you are ready.") : T("Read them in this order. Each one opens with a short film.")),
      list
    ];
    var rest = found.slice(FIRST);
    if (rest.length) {
      var then = make("p", "sm-quiz__then", T("Then, when you have time:") + " ");
      rest.forEach(function (item, i) {
        var link = make("a", "", item.card.title);
        link.href = item.card.href;
        then.append(link, i < rest.length - 1 ? ", " : T("."));
      });
      nodes.push(then);
    }
    var foot = make("div", "sm-quiz__foot");
    foot.append(button("sm-quiz__back", T("Back"), function () { go(rules.QUESTIONS.length - 1); }),
      button("sm-quiz__back", T("Start again"), function () { answers = {}; go(0); }));
    show(nodes.concat(foot), true);
  }

  question(false);
})();
