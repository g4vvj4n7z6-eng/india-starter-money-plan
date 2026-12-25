/* The My progress page: what has been read and ticked. The account panel on it
   is in account.js. */
(function () {
  "use strict";
  var save = window.StarterSave;
  var place = document.querySelector("[data-my-progress]");
  var source = document.getElementById("sm-progress-data");
  if (!save || !place || !source) return;
  var hasAccounts = place.dataset.accounts === "on";
  var pages = JSON.parse(source.textContent);
  var chapters = pages.filter(function (p) { return p.number; });

  var make = save.make, button = save.button, T = window.StarterWords;

  function ticksOf(page) { return page.items.map(function (id) { return "tick:" + page.key + ":" + id; }); }
  function countOn(keys) { return keys.filter(save.isOn).length; }

  /* ---- What has been done ---- */

  var overview = make("section", "sm-mine__top"), list = make("ol", "sm-mine__list");
  var account = make("section", "sm-account");
  account.id = "account";
  account.dataset.account = "short";
  place.replaceChildren(overview, list);
  if (hasAccounts) overview.after(account);

  var rows = pages.map(function (page) {
    var row = make("li", "sm-mine__row"), key = "done:" + page.key;
    var name = make("a", "sm-mine__name", (page.number ? page.number + ". " : "") + page.title);
    name.href = page.href;
    var ticks = make("span", "sm-mine__ticks");
    row.append(name, ticks);
    var toggle = null;
    if (page.number) {
      toggle = button("sm-mine__read", "", function () { save.set([key], !save.isOn(key)); });
      row.append(toggle);
    }
    list.append(row);
    return function () {
      var keys = ticksOf(page), on = page.number && save.isOn(key);
      ticks.textContent = keys.length ? T("{done} of {total} ticked", { done: countOn(keys), total: keys.length }) : "";
      if (!toggle) return;
      toggle.textContent = on ? T("✓ Read") : T("Mark as read");
      toggle.setAttribute("aria-pressed", String(on));
      toggle.setAttribute("aria-label", on ? T("Read: {title}", { title: page.title }) : T("Mark as read: {title}", { title: page.title }));
    };
  });

  function drawOverview() {
    var done = countOn(chapters.map(function (p) { return "done:" + p.key; }));
    var all = pages.reduce(function (keys, p) { return keys.concat(ticksOf(p)); }, []);
    var next = chapters.find(function (p) { return !save.isOn("done:" + p.key); });
    var big = make("p", "sm-mine__big", T("{done} of {total}", { done: done, total: chapters.length }));
    var nodes = [big, make("p", "sm-mine__label", T("chapters read, and {done} of {total} checklist items ticked", { done: countOn(all), total: all.length })), save.bar(done, chapters.length)];
    if (next) {
      var link = make("a", "sm-button sm-button--primary", done ? T("Next: {title}", { title: next.title }) : T("Start with: {title}", { title: next.title }));
      link.href = next.href;
      nodes.push(link);
    }
    overview.replaceChildren.apply(overview, nodes);
  }

  var clearDevice = button("sm-tools__button", T("Clear everything on this device"), function () {
    if (window.confirm(T("Clear all your ticks and read chapters from this device?"))) save.clear();
  });
  list.after(clearDevice);

  function draw() {
    drawOverview();
    rows.forEach(function (fn) { fn(); });
    clearDevice.hidden = save.signedIn() || !Object.keys(save.items()).length;
  }

  save.onChange(draw);
  draw();
})();
