/* Remembers what a reader has read and ticked. Everything is kept on the device
   and works without an account. When someone is signed in, changes are also sent
   to their account. The rules for joining two copies are in progress-rules.js. */
(function () {
  "use strict";
  var rules = window.StarterProgress, T = window.StarterWords;
  if (!rules) return;
  var ITEMS = "sm-progress", ACCOUNT = "sm-account", SYNCED = "sm-synced", OWNER = "sm-owner", LEAVING = "sm-leaving", EMAIL = "sm-email", CLEARED = "sm-cleared";
  var WAIT = 1500, FRESH = 60000;
  var listeners = [], timer = null, sending = null;
  var canSave = true, inMemory = {};
  var base = typeof window.__md_scope === "object" ? window.__md_scope : new URL("/", location.href);
  var root = T.root(base); // accounts live with the English site, whichever language is open

  function read(store, name) {
    try { return store.getItem(name); } catch (error) { canSave = false; return null; }
  }

  function write(store, name, value) {
    try {
      if (value === null) store.removeItem(name);
      else store.setItem(name, value);
    } catch (error) { canSave = false; }
  }

  function items() {
    var text = read(localStorage_(), ITEMS);
    if (!canSave) return inMemory;
    try { return rules.clean(JSON.parse(text || "{}"), Date.now()); } catch (error) { return {}; }
  }

  /* Some browsers throw as soon as storage is touched when it is switched off. */
  function localStorage_() {
    try { return window.localStorage; } catch (error) { canSave = false; return { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} }; }
  }

  function put(next) {
    inMemory = next;
    write(localStorage_(), ITEMS, JSON.stringify(next));
    tell();
  }

  function tell() { listeners.forEach(function (fn) { fn(); }); }
  function isOn(key) { var item = items()[key]; return Boolean(item && item.v); }
  function signedIn() { return read(localStorage_(), ACCOUNT) === "1"; }

  /* When this account's saved progress was last deleted, or 0. Anything marked before then is gone. */
  function cleared() { return Number(read(localStorage_(), CLEARED)) || 0; }
  function learn(moment) { if (moment > cleared()) write(localStorage_(), CLEARED, String(moment)); }

  /* Turns several keys on or off together. */
  function set(keys, on) {
    var changed = {}, now = Math.max(Date.now(), cleared() + 1), before = items();
    keys.forEach(function (key) {
      var t = before[key] ? Math.max(now, before[key].t + 1) : now;
      changed[key] = { v: on ? 1 : 0, t: t };
    });
    put(rules.merge(before, changed));
    later();
  }

  function later() {
    if (!signedIn()) return;
    clearTimeout(timer);
    timer = setTimeout(sync, WAIT);
  }

  function api(method, path, body, keepalive) {
    return fetch(new URL("api/" + path, root), {
      method: method, credentials: "same-origin", keepalive: Boolean(keepalive),
      headers: method === "GET" ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body)
    }).then(function (response) {
      return response.json().catch(function () { return { error: "server" }; }).then(function (json) {
        if (response.ok) return json;
        var error = new Error(json.error || "server");
        error.status = response.status;
        throw error;
      });
    });
  }

  /* The email stays on this device only, to show who is signed in, and goes when they sign out. */
  function setAccount(on, email) {
    write(localStorage_(), ACCOUNT, on ? "1" : null);
    if (on && email) write(localStorage_(), EMAIL, email);
    if (!on) [SYNCED, EMAIL, CLEARED].forEach(function (name) { write(localStorage_(), name, null); });
    tell();
  }

  /* Sends this device's copy and takes back the joined one. */
  function sync() {
    clearTimeout(timer);
    timer = null;
    if (!signedIn()) return Promise.resolve(false);
    if (sending) return sending.then(sync, sync);
    sending = api("POST", "progress", { items: items() }).then(function (json) {
      sending = null;
      if (!signedIn()) return false;
      write(localStorage_(), SYNCED, String(Date.now()));
      learn(json.cleared);
      put(rules.after(rules.merge(items(), rules.clean(json.items, Date.now())), cleared()));
      return true;
    }, function (error) {
      sending = null;
      if (error.status === 401) setAccount(false);
      throw error;
    });
    return sending;
  }

  /* Deletes the saved progress from the account and this device. Other devices follow when they next save. */
  function forget() {
    clearTimeout(timer);
    timer = null;
    return (sending || Promise.resolve()).catch(function () {}).then(function () { return api("DELETE", "progress"); }).then(function (json) {
      learn(json.cleared);
      write(localStorage_(), SYNCED, String(Date.now()));
      put(rules.after(items(), cleared()));
    }, function (error) {
      if (error.status === 401) setAccount(false);
      throw error;
    });
  }

  /* Marks this device's ticks as newer than that deletion, when the reader asks to add them. */
  function keepFrom(moment) {
    var made = {}, old = items();
    Object.keys(old).forEach(function (key) { made[key] = { v: old[key].v, t: Math.max(old[key].t, (moment || 0) + 1) }; });
    put(made);
  }

  /* Ends the sign-in on the server. If that fails, it is tried again on the next page. */
  function leave() {
    write(localStorage_(), LEAVING, "1");
    return api("DELETE", "session", undefined, true).then(function () { write(localStorage_(), LEAVING, null); });
  }

  function quietly(promise) { promise.catch(function () { tell(); }); }

  var save = window.StarterSave = {
    base: base, forget: forget, keepFrom: keepFrom, make: make, button: button, avatar: avatar,
    email: function () { return read(localStorage_(), EMAIL) || ""; },
    items: items, isOn: isOn, set: set, sync: sync, api: api, signedIn: signedIn, setAccount: setAccount, leave: leave,
    /* A new sign-in replaces the old one, so there is nothing left to end. */
    arrived: function () { write(localStorage_(), LEAVING, null); },
    clear: function () { write(localStorage_(), OWNER, null); put({}); },
    /* The account these ticks belong to, or null for ticks made without one. */
    owner: function () { return read(localStorage_(), OWNER); },
    setOwner: function (tag) { write(localStorage_(), OWNER, tag); },
    works: function () { items(); return canSave; },
    lastSync: function () { return Number(read(localStorage_(), SYNCED)) || 0; },
    onChange: function (fn) { listeners.push(fn); }
  };

  window.addEventListener("storage", function (event) { if (event.key === ITEMS || event.key === ACCOUNT) tell(); });
  window.addEventListener("pagehide", function () {
    if (timer && signedIn()) api("POST", "progress", { items: items() }, true).catch(function () {});
  });
  window.addEventListener("online", function () { quietly(isLeaving() ? leave() : sync()); });
  function isLeaving() { return read(localStorage_(), LEAVING) === "1" && !signedIn(); }
  if (isLeaving()) quietly(leave());
  if (signedIn() && Date.now() - save.lastSync() > FRESH) quietly(sync());

  /* ---- What readers see on the page ---- */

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

  var marker = document.querySelector("[data-progress-page]");
  var page = marker && marker.getAttribute("data-progress-page");
  var refreshers = [];
  function refresh() { refreshers.forEach(function (fn) { fn(); }); }
  save.onChange(refresh);

  headerLink();
  profileLink();
  homePage();
  if (page) { checklist(); linksPill(); readButton(); }
  refresh();

  function headerLink() {
    var search = document.querySelector(".md-header .md-search");
    if (!search) return;
    var link = make("a", "md-header__button md-icon sm-mine-link");
    link.href = new URL("progress/", base).href;
    link.title = T("My progress");
    link.setAttribute("aria-label", T("My progress"));
    link.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16m4.6-12.4L10 14.2l-2.6-2.6L6 13l4 4 8-8z"/></svg>';
    search.before(link);
  }

  /* The first letter of the email, or a person if this device does not know it. */
  function avatar() {
    var node = make("span", "sm-avatar"), letter = save.email().charAt(0).toUpperCase();
    node.setAttribute("aria-hidden", "true");
    if (letter) node.textContent = letter;
    else node.innerHTML = '<svg viewBox="0 0 24 24"><path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8m0 2c-4 0-8 2-8 5v1h16v-1c0-3-4-5-8-5"/></svg>';
    return node;
  }

  /* At the right end of the header: the way to sign in, or to the profile of whoever is signed in. */
  function profileLink() {
    var nav = document.querySelector(".md-header__inner");
    if (!nav || !document.querySelector('meta[name="sm-accounts"]')) return;
    var link = make("a", "sm-profile-link");
    link.href = new URL("profile/", base).href;
    if (link.pathname === location.pathname) link.setAttribute("aria-current", "page");
    nav.append(link);
    refreshers.push(function () {
      var isIn = signedIn();
      link.title = !isIn ? T("Sign in to keep your progress on all your devices") : save.email() ? T("Signed in as {email}", { email: save.email() }) : T("You are signed in");
      link.classList.toggle("is-out", !isIn);
      link.replaceChildren(avatar(), make("span", "sm-profile-link__name", isIn ? T("My profile") : T("Sign in")));
    });
  }

  function homePage() {
    var strip = document.querySelector("[data-progress-strip]");
    if (!strip) return;
    var cards = Array.prototype.slice.call(document.querySelectorAll('.sm-card[class*="sm-tint-"]')).map(function (card) {
      return { card: card, key: "done:" + card.getAttribute("href").replace(/^\d\d-|\/$/g, ""), eyebrow: card.querySelector(".sm-card__eyebrow") };
    });
    refreshers.push(function () {
      var done = 0, next = null;
      cards.forEach(function (item) {
        var on = isOn(item.key);
        if (on) done += 1;
        else if (!next) next = item.card;
        item.card.classList.toggle("is-read", on);
        var chip = item.eyebrow.querySelector(".sm-chip");
        if (on && !chip) item.eyebrow.append(make("span", "sm-chip", T("✓ Read")));
        if (!on && chip) chip.remove();
      });
      if (!done) return;
      var count = { done: done, total: cards.length };
      var words = make("p", "", (done === cards.length ? T("You have read all {done} chapters.", count) : T("You have read {done} of {total} chapters.", count)) + " ");
      if (next) {
        var link = make("a", "", T("Next: {title}", { title: next.querySelector(".sm-card__title").textContent }));
        link.href = next.getAttribute("href");
        words.append(link, " · ");
      }
      var mine = make("a", "", T("My progress"));
      mine.href = "progress/";
      words.append(mine);
      strip.replaceChildren(bar(done, cards.length), words);
    });
  }

  function bar(done, total) {
    var node = make("div", "sm-meter");
    node.setAttribute("aria-hidden", "true");
    var fill = make("span");
    fill.style.width = (total ? (done / total) * 100 : 0) + "%";
    node.append(fill);
    return node;
  }
  save.bar = bar;

  function readButton() {
    var place = document.querySelector("[data-read]");
    if (!place) return;
    var key = "done:" + place.getAttribute("data-read");
    var toggle = button("sm-button sm-button--primary", "", function () { set([key], !isOn(key)); });
    var words = make("p", "sm-read__words");
    var mine = make("a", "", T("See my progress"));
    mine.href = new URL("progress/", base).href;
    place.append(toggle, words);
    refreshers.push(function () {
      var on = isOn(key);
      toggle.textContent = on ? T("✓ Read") : T("Mark as read");
      toggle.setAttribute("aria-pressed", String(on));
      toggle.classList.toggle("sm-button--primary", !on);
      words.replaceChildren(on ? T("Marked as read.") + " " : T("Finished this chapter?") + " ", on ? mine : "");
    });
  }

  function checklist() {
    var ticks = Array.prototype.slice.call(document.querySelectorAll("[data-tick]")).map(function (words, i) {
      var row = words.closest("li"), box = row && row.querySelector('input[type="checkbox"]');
      if (!box) return null;
      var key = "tick:" + page + ":" + words.getAttribute("data-tick");
      words.id = "tick-" + i;
      box.disabled = false;
      box.setAttribute("aria-labelledby", words.id);
      box.addEventListener("change", function () { set([key], box.checked); });
      words.addEventListener("click", function (event) {
        if (event.target.closest("a, abbr")) return;
        box.click();
      });
      row.classList.add("sm-tick-row");
      return { key: key, box: box, row: row, list: row.parentElement };
    }).filter(Boolean);
    if (!ticks.length) return;

    var panel = ticks[0].list.closest(".sm-fold__panel");
    var first = panel ? panel.firstElementChild : ticks[0].list;
    var tools = make("div", "sm-tools"), count = make("p", "sm-tools__count"), meter = make("div");
    count.setAttribute("role", "status");
    var undo = [];
    var clear = button("sm-tools__button", T("Clear ticks"), function () {
      if (undo.length) { set(undo, true); undo = []; }
      else { undo = ticks.map(function (t) { return t.key; }).filter(isOn); set(undo, false); }
      refresh();
    });
    var print = button("sm-tools__button", T("Print the list"), function () {
      document.documentElement.classList.add("sm-print-list");
      window.print();
    });
    window.addEventListener("afterprint", function () { document.documentElement.classList.remove("sm-print-list"); });
    var home = make("p", "sm-tools__note"), mine = make("a", "", T("See all your progress"));
    mine.href = new URL("progress/", base).href;
    tools.append(count, meter, print, clear, home);
    first.before(tools);
    markPrintable(panel, ticks);

    var jump = null;
    if (panel) {
      jump = make("a", "sm-jump-list");
      jump.href = "#" + panel.previousElementSibling.id;
      var start = document.querySelector(".sm-facts, .sm-calc, .sm-fold-all") || panel.previousElementSibling;
      start.before(jump);
    }

    refreshers.push(function () {
      var done = 0;
      ticks.forEach(function (t) {
        t.box.checked = isOn(t.key);
        t.row.classList.toggle("is-ticked", t.box.checked);
        if (t.box.checked) done += 1;
      });
      if (done) undo = [];
      count.textContent = T("{done} of {total} done", { done: done, total: ticks.length });
      meter.replaceChildren(bar(done, ticks.length));
      clear.textContent = undo.length ? T("Undo") : T("Clear ticks");
      clear.hidden = !done && !undo.length;
      if (!save.works()) home.textContent = T("Your browser is not letting this site save, so ticks will be lost when you close the page.");
      else if (signedIn()) home.textContent = T("Saved to your account.");
      else home.replaceChildren(T("Saved on this device.") + " ", mine, T("."));
      if (jump) jump.textContent = done ? T("Checklist: {done} of {total} done", { done: done, total: ticks.length }) : T("Go to the checklist: {total} things to tick", { total: ticks.length });
    });
  }

  /* A shortcut at the top of a chapter to its real links. */
  function linksPill() {
    var promise = document.querySelector("[data-links]"), panel = promise && promise.closest(".sm-fold__panel");
    if (!panel) return;
    var go = make("a", "sm-jump-list", T("Where to do this: {count} official links", { count: promise.getAttribute("data-links") }));
    go.href = "#" + panel.previousElementSibling.id;
    var other = document.querySelector(".sm-jump-list");
    (other || document.querySelector(".sm-facts, .sm-calc, .sm-fold-all") || panel.previousElementSibling).before(go);
  }

  /* Marks what stays on paper when only the list is printed. */
  function markPrintable(panel, ticks) {
    var top = panel ? [panel.previousElementSibling, panel] : ticks.map(function (t) { return t.list; });
    top.forEach(function (node) {
      node.classList.add("sm-keep");
      for (var up = node.parentElement; up && up !== document.documentElement; up = up.parentElement) up.classList.add("sm-keep-path");
    });
  }
})();
