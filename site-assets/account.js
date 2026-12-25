/* The account panel: sign in with a code sent by email, sign out, and delete.
   My progress shows a short one. The My profile page shows all of it. */
(function () {
  "use strict";
  var save = window.StarterSave;
  var account = document.querySelector("[data-account]");
  if (!save || !account) return;
  var isShort = account.dataset.account === "short";
  var source = document.getElementById("sm-progress-data");
  var make = save.make, button = save.button;

  var ERRORS = {
    "bad-email": "That does not look like an email address. Please check it.",
    "wrong-code": "That code is not right. Please check the email and try again.",
    "code-ended": "That code no longer works. Please ask for a new one.",
    "too-many": "Too many codes were asked for today. Please try again tomorrow.",
    "busy": "All of today's sign-in emails have been used. Your progress is safe on this device. Please try again tomorrow.",
    "mail-failed": "The email could not be sent just now. Please try again in a few minutes.",
    "signed-out": "You have been signed out. Please sign in again."
  };

  var message = make("p", "sm-account__message");
  message.setAttribute("role", "status");
  var shown = "", email = "";
  var isBusy = false;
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
    isBusy = true;
    buttons.forEach(function (b) { b.disabled = true; });
    say("One moment…");
    return action().then(function () {}, explain).then(function () {
      isBusy = false;
      account.querySelectorAll("button").forEach(function (b) { b.disabled = false; });
    });
  }

  /* Joins this device's ticks with the account's. */
  function join(tag, words) {
    save.setOwner(tag);
    save.setAccount(true, email);
    return save.sync().then(function () { panel("in"); say(words); }, function (error) { panel("in"); explain(error); });
  }

  /* On a shared device, one person's ticks must not end up in another's account. */
  function enter(json) {
    save.arrived();
    if (save.owner() === GONE && Object.keys(save.items()).length) return Promise.resolve(askAboutTicks(json));
    var isTheirs = save.owner() === json.tag;
    if (save.owner() && !isTheirs) save.clear();
    if (isTheirs || !Object.keys(save.items()).length) return join(json.tag, "Signed in. Your progress is up to date.");
    if (json.isNew) return join(json.tag, "Your account is ready and your progress is saved.");
    askAboutTicks(json);
    return Promise.resolve();
  }

  function askAboutTicks(json) {
    var tag = json.tag;
    shown = "asking";
    fill("Add the ticks on this device?", [
      make("p", "", "There is progress on this device that is not in your account. Add it to your account only if it is yours."),
      row([
        button("sm-button sm-button--primary", "Yes, it is mine", function () { busy(function () { save.keepFrom(json.cleared); return join(tag, "Signed in, and this device's progress was added."); }); }),
        button("sm-button", "No, leave it out", function () { busy(function () { save.clear(); return join(tag, "Signed in. Your progress is up to date."); }); })
      ])
    ]);
  }

  function fill(title, nodes) {
    var wasHere = isBusy || account.contains(document.activeElement), heading = make("h2", "", title);
    account.replaceChildren.apply(account, [heading].concat(nodes, nodes.indexOf(message) < 0 ? message : []));
    say("");
    if (!wasHere) return;
    heading.tabIndex = -1; // the button just pressed is gone, so keyboard and screen reader users start here
    heading.focus({ preventScroll: true });
  }

  function row(buttons) {
    var node = make("div", "sm-account__row");
    node.append.apply(node, buttons);
    return node;
  }

  function panel(name) {
    shown = name;
    ({ out: emailForm, code: codeForm, "in": isShort ? shortPanel : profilePanel, unsaved: unsavedPanel, wipe: wipePanel, remove: removePanel })[name]();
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
    var input = make("input"), note = make("p", "sm-account__small", "We use your email only to send the code. Our database does not keep it. "), link = make("a", "", "What an account keeps");
    input.id = "sm-email";
    input.type = "email";
    input.autocomplete = "email";
    input.value = email;
    link.href = new URL("progress/#what-is-kept", save.base).href;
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

  function stateLine() {
    var last = save.lastSync(), when = new Date(last).toLocaleString("en-IN", { day: "numeric", month: "long", hour: "numeric", minute: "2-digit" });
    return last ? "Last saved " + when + "." : "Not saved to your account yet.";
  }

  /* On My progress: who is signed in, and the way to the profile. */
  function shortPanel() {
    var link = make("a", "sm-button", "My profile");
    link.href = new URL("profile/", save.base).href;
    fill("Saved to your account", [
      make("p", "sm-account__who", save.email() ? "Signed in as " + save.email() + "." : "You are signed in."),
      make("p", "sm-account__state", stateLine()),
      row([link, button("sm-button", "Sign out", function () { busy(signOut); })])
    ]);
  }

  function profilePanel() {
    var who = make("div", "sm-profile"), words = make("div");
    words.append(make("p", "sm-account__who", save.email() || "Your account"), make("p", "sm-account__state", stateLine()));
    who.append(save.avatar(), words);
    fill("You are signed in", [who, message, make("div", "sm-profile__done"), row([
      button("sm-button", "Sign out", function () { busy(signOut); }),
      button("sm-button", "Sign out my other devices", function () {
        busy(function () { return save.api("DELETE", "sessions/others").then(function () { say("Done. Only this device is signed in now."); }); });
      })
    ]), make("h3", "", "Your data"),
      choice("Download my data", "A copy of everything you marked, as a file.", "", download),
      choice("Delete my progress", "Unticks everything, here and on your other devices. Your account stays open.", " sm-button--danger", function () { panel("wipe"); }),
      choice("Delete my account", "Removes the account and everything saved in it.", " sm-button--danger", function () { panel("remove"); })
    ]);
    drawState();
  }

  function choice(label, words, style, onClick) {
    var node = make("div", "sm-profile__choice");
    node.append(make("p", "", words), button("sm-button" + style, label, onClick));
    return node;
  }

  function download() {
    var link = make("a");
    link.href = URL.createObjectURL(new Blob([JSON.stringify(save.items(), null, 2)], { type: "application/json" }));
    link.download = "my-progress.json";
    link.click();
    setTimeout(function () { URL.revokeObjectURL(link.href); }, 1000);
  }

  function drawState() {
    var state = account.querySelector(".sm-account__state"), done = account.querySelector(".sm-profile__done");
    if (state) state.textContent = stateLine();
    if (!done || !source) return;
    var pages = JSON.parse(source.textContent), chapters = pages.filter(function (p) { return p.number; });
    var read = chapters.filter(function (p) { return save.isOn("done:" + p.key); }).length;
    var line = make("p", "", read + " of " + chapters.length + " chapters read. "), link = make("a", "", "See my progress");
    link.href = new URL("progress/", save.base).href;
    line.append(link);
    done.replaceChildren(save.bar(read, chapters.length), line);
  }

  function wipePanel() {
    fill("Delete your progress?", [
      make("p", "", "This removes every chapter and item you marked, from your account, this device and your other signed-in devices, for good. Your account stays open, so you can start again."),
      row([button("sm-button sm-button--danger", "Yes, delete my progress", function () {
        busy(function () { return save.forget().then(function () { panel("in"); say("Your progress has been deleted."); }); });
      }), button("sm-button", "Keep my progress", function () { panel("in"); })])
    ]);
  }

  function removePanel() {
    var hasTicks = Object.keys(save.items()).length > 0;
    function remove(alsoHere) {
      return function () {
        busy(function () {
          return save.api("DELETE", "account").then(function () {
            save.setAccount(false);
            if (alsoHere) save.clear();
            else save.setOwner(GONE);
            panel("out");
            say(alsoHere ? "Your account has been deleted, and nothing is left on this device." : "Your account has been deleted. Your ticks are still on this device.");
          });
        });
      };
    }
    fill("Delete your account?", [
      make("p", "", "This removes your account and everything saved in it, for good." + (hasTicks ? " You can also clear your ticks from this device, or keep them here without an account." : "")),
      row([button("sm-button sm-button--danger", hasTicks ? "Delete account and ticks" : "Yes, delete it", remove(true))]
        .concat(hasTicks ? [button("sm-button sm-button--danger", "Delete account, keep ticks here", remove(false))] : [], button("sm-button", "Keep my account", function () { panel("in"); })))
    ]);
  }

  function draw() {
    if (save.signedIn() && (shown === "out" || shown === "code")) panel("in");
    if (!save.signedIn() && ["in", "wipe", "remove"].indexOf(shown) >= 0) { panel("out"); if (!isBusy) say(ERRORS["signed-out"]); }
    drawState();
  }

  panel(save.signedIn() ? "in" : "out");
  save.onChange(draw);
  if (save.signedIn()) save.sync().catch(explain);
  if (location.hash === "#account") account.scrollIntoView();
})();
