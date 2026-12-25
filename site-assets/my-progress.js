/* The My progress page: what has been read and ticked, and the account that
   carries it to other devices. People sign in with a code sent by email. */
(function () {
  "use strict";
  var save = window.StarterSave;
  var place = document.querySelector("[data-my-progress]");
  var source = document.getElementById("sm-progress-data");
  if (!save || !place || !source) return;
  var hasAccounts = place.dataset.accounts === "on";
  var pages = JSON.parse(source.textContent);
  var chapters = pages.filter(function (p) { return p.number; });

  var ERRORS = {
    "bad-email": "That does not look like an email address. Please check it.",
    "wrong-code": "That code is not right. Please check the email and try again.",
    "code-ended": "That code no longer works. Please ask for a new one.",
    "too-many": "Too many codes were asked for today. Please try again tomorrow.",
    "busy": "All of today's sign-in emails have been used. Your progress is safe on this device. Please try again tomorrow.",
    "mail-failed": "The email could not be sent just now. Please try again in a few minutes.",
    "signed-out": "You have been signed out. Please sign in again."
  };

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

  function ticksOf(page) { return page.items.map(function (id) { return "tick:" + page.key + ":" + id; }); }
  function countOn(keys) { return keys.filter(save.isOn).length; }

  /* ---- What has been done ---- */

  var overview = make("section", "sm-mine__top"), list = make("ol", "sm-mine__list");
  var account = make("section", "sm-account");
  account.id = "account";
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
      ticks.textContent = keys.length ? countOn(keys) + " of " + keys.length + " ticked" : "";
      if (!toggle) return;
      toggle.textContent = on ? "✓ Read" : "Mark as read";
      toggle.setAttribute("aria-pressed", String(on));
      toggle.setAttribute("aria-label", (on ? "Read: " : "Mark as read: ") + page.title);
    };
  });

  function drawOverview() {
    var done = countOn(chapters.map(function (p) { return "done:" + p.key; }));
    var all = pages.reduce(function (keys, p) { return keys.concat(ticksOf(p)); }, []);
    var next = chapters.find(function (p) { return !save.isOn("done:" + p.key); });
    var big = make("p", "sm-mine__big", done + " of " + chapters.length);
    var nodes = [big, make("p", "sm-mine__label", "chapters read, and " + countOn(all) + " of " + all.length + " checklist items ticked"), save.bar(done, chapters.length)];
    if (next) {
      var link = make("a", "sm-button sm-button--primary", (done ? "Next: " : "Start with: ") + next.title);
      link.href = next.href;
      nodes.push(link);
    }
    overview.replaceChildren.apply(overview, nodes);
  }

  /* ---- The account panel ---- */

  var message = make("p", "sm-account__message");
  message.setAttribute("role", "status");
  var shown = "", email = "";
  var GONE = "deleted"; // marks ticks that belonged to an account which was deleted

  function say(words, isBad) {
    message.textContent = words || "";
    message.classList.toggle("is-bad", Boolean(isBad));
  }

  function explain(error) {
    say(ERRORS[error && error.message] || "The account service cannot be reached just now. Your progress is safe on this device. Please try again later.", true);
  }

  /* Runs one action at a time and shows what went wrong, if anything does. */
  function busy(action) {
    var buttons = account.querySelectorAll("button");
    buttons.forEach(function (b) { b.disabled = true; });
    say("One moment…");
    return action().then(function () {}, explain).then(function () {
      account.querySelectorAll("button").forEach(function (b) { b.disabled = false; });
    });
  }

  /* Joins this device's ticks with the account's. */
  function join(tag, words) {
    save.setOwner(tag);
    save.setAccount(true);
    return save.sync().then(function () { panel("in"); say(words); }, function (error) { panel("in"); explain(error); });
  }

  /* On a shared device, one person's ticks must not end up in another's account. */
  function enter(json) {
    save.arrived();
    if (save.owner() === GONE && Object.keys(save.items()).length) return Promise.resolve(askAboutTicks(json.tag));
    var isTheirs = save.owner() === json.tag;
    if (save.owner() && !isTheirs) save.clear();
    if (isTheirs || !Object.keys(save.items()).length) return join(json.tag, "Signed in. Your progress is up to date.");
    if (json.isNew) return join(json.tag, "Your account is ready and your progress is saved.");
    askAboutTicks(json.tag);
    return Promise.resolve();
  }

  function askAboutTicks(tag) {
    shown = "asking";
    fill("Add the ticks on this device?", [
      make("p", "", "There is progress on this device that is not in your account. Add it to your account only if it is yours."),
      row([
        button("sm-button sm-button--primary", "Yes, it is mine", function () { busy(function () { return join(tag, "Signed in, and this device's progress was added."); }); }),
        button("sm-button", "No, leave it out", function () { busy(function () { save.clear(); return join(tag, "Signed in. Your progress is up to date."); }); })
      ])
    ]);
  }

  function fill(title, nodes) {
    account.replaceChildren.apply(account, [make("h2", "", title)].concat(nodes, message));
    say("");
  }

  function row(buttons) {
    var node = make("div", "sm-account__row");
    node.append.apply(node, buttons);
    return node;
  }

  function panel(name) {
    shown = name;
    ({ out: emailForm, code: codeForm, "in": inPanel, unsaved: unsavedPanel, remove: removePanel })[name]();
  }

  function form(label, input, submitText, others, onSubmit, agreement) {
    var node = make("form", "sm-account__form"), name = make("label", "", label);
    name.htmlFor = input.id;
    var go = make("button", "sm-button sm-button--primary", submitText);
    go.type = "submit";
    node.noValidate = true;
    node.append(name, input);
    if (agreement) node.append(agreement);
    node.append(row([go].concat(others)));
    node.addEventListener("submit", function (event) {
      event.preventDefault();
      busy(onSubmit);
    });
    return node;
  }

  function sendCode() {
    return save.api("POST", "code", { email: email }).then(function () {
      panel("code");
      account.querySelector("input").focus();
    });
  }

  function emailForm() {
    var input = make("input"), note = make("p", "sm-account__small", "We use your email only to send the code. We do not store it. "), link = make("a", "", "What an account keeps");
    input.id = "sm-email";
    input.type = "email";
    input.autocomplete = "email";
    input.value = email;
    link.href = "#what-is-kept";
    note.append(link);
    var agree = make("p", "sm-account__small sm-account__agree", "By asking for a code, you confirm that you are 18 or over and agree to our "), policy = make("a", "", "privacy policy");
    policy.href = new URL("privacy/", save.base).href;
    policy.target = "_blank"; // so the email already typed is not lost
    agree.append(policy, ".");
    fill("Keep it on all your devices", [
      make("p", "", "Type your email and we send you a six-digit code. The same email brings back your progress on your phone, tablet or computer. There is no password."),
      form("Your email", input, "Send me a code", [], function () {
        email = input.value.trim();
        return sendCode();
      }, agree),
      note
    ]);
  }

  function codeForm() {
    var input = make("input", "sm-account__digits");
    input.id = "sm-code";
    input.inputMode = "numeric";
    input.autocomplete = "one-time-code";
    input.maxLength = 12;
    fill("Check your email", [
      make("p", "", "We sent a six-digit code to " + email + ". It can take a minute, and may be in your spam folder. The code works for ten minutes."),
      form("Six-digit code", input, "Sign in", [
        button("sm-button", "Send a new code", function () { busy(function () { return sendCode().then(function () { say("A new code is on its way. Use the newest one."); }); }); }),
        button("sm-button", "Use another email", function () { panel("out"); account.querySelector("input").focus(); })
      ], function () { return save.api("POST", "session", { code: input.value }).then(enter); })
    ]);
  }

  /* Removes this device's copy, so the next person starts clean, and ends the sign-in. */
  function leave() {
    email = "";
    save.setAccount(false);
    save.clear();
    panel("out");
    say("Signing out…");
    return save.leave().then(function () {
      say("Signed out. Your account keeps what was saved, and nothing is left on this device.");
    }, function () {
      say("Your progress is off this device. The sign-in itself could not be ended without a connection. Open this page again when you are online and it will finish by itself.", true);
    });
  }

  function signOut() {
    return save.sync().then(leave, function (error) { return error.status === 401 ? leave() : panel("unsaved"); });
  }

  /* Closing the page without answering "is this yours?" must not leave a hidden sign-in behind. */
  window.addEventListener("pagehide", function () { if (shown === "asking") save.leave().catch(function () {}); });

  function unsavedPanel() {
    fill("Your last changes are not saved yet", [
      make("p", "", "The account service cannot be reached. If you sign out now, anything you ticked since the last save is lost."),
      row([
        button("sm-button sm-button--primary", "Try again", function () { busy(signOut); }),
        button("sm-button", "Sign out anyway", function () { busy(leave); }),
        button("sm-button", "Stay signed in", function () { panel("in"); })
      ])
    ]);
  }

  function inPanel() {
    var state = make("p", "sm-account__state");
    var others = button("sm-button", "Sign out my other devices", function () {
      busy(function () { return save.api("DELETE", "sessions/others").then(function () { say("Done. Only this device is signed in now."); }); });
    });
    var download = button("sm-button", "Download my data", function () {
      var link = make("a");
      link.href = URL.createObjectURL(new Blob([JSON.stringify(save.items(), null, 2)], { type: "application/json" }));
      link.download = "my-progress.json";
      link.click();
      setTimeout(function () { URL.revokeObjectURL(link.href); }, 1000);
    });
    var remove = button("sm-button sm-button--danger", "Delete my account", function () { panel("remove"); });
    fill("Your account", [state, row([button("sm-button", "Sign out", function () { busy(signOut); }), others]), row([download, remove])]);
    drawState();
  }

  function drawState() {
    var state = account.querySelector(".sm-account__state");
    if (!state) return;
    var last = save.lastSync();
    state.textContent = last ? "Signed in. Last saved " + new Date(last).toLocaleString("en-IN", { day: "numeric", month: "long", hour: "numeric", minute: "2-digit" }) + "." : "Signed in. Not saved to your account yet.";
  }

  function removePanel() {
    fill("Delete your account?", [
      make("p", "", "This removes your account and everything saved in it, for good. What you have ticked stays on this device until you clear it."),
      row([button("sm-button sm-button--danger", "Yes, delete it", function () {
        busy(function () {
          return save.api("DELETE", "account").then(function () { save.setAccount(false); save.setOwner(GONE); panel("out"); say("Your account has been deleted."); });
        });
      }), button("sm-button", "Keep my account", function () { panel("in"); })])
    ]);
  }

  var clearDevice = button("sm-tools__button", "Clear everything on this device", function () {
    if (window.confirm("Clear all your ticks and read chapters from this device?")) save.clear();
  });
  list.after(clearDevice);

  function draw() {
    drawOverview();
    rows.forEach(function (fn) { fn(); });
    if (save.signedIn() && (shown === "out" || shown === "code")) panel("in");
    if (!save.signedIn() && (shown === "in" || shown === "remove")) { panel("out"); say(ERRORS["signed-out"]); }
    clearDevice.hidden = save.signedIn() || !Object.keys(save.items()).length;
    drawState();
  }

  if (hasAccounts) panel(save.signedIn() ? "in" : "out");
  save.onChange(draw);
  draw();
  if (hasAccounts && save.signedIn()) save.sync().catch(explain);
  if (hasAccounts && location.hash === "#account") account.scrollIntoView();
})();
