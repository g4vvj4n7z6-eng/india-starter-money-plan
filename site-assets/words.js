/* Words for the scripts on the page. English is written in each script. The
   Hindi site also loads words-hi.js, which gives each phrase its Hindi one.
   StarterWords("{done} of {total} ticked", { done: 2, total: 9 }) fills in the values. */
(function () {
  "use strict";
  var hindi = window.StarterHindi || {};
  function words(text, values) {
    var out = Object.prototype.hasOwnProperty.call(hindi, text) ? hindi[text] : text;
    Object.keys(values || {}).forEach(function (name) { out = out.split("{" + name + "}").join(values[name]); });
    return out;
  }
  words.lang = document.documentElement.lang === "hi" ? "hi" : "en";
  /* The Hindi site sits one folder below the English one. Accounts and films are shared. */
  words.root = function (base) { return words.lang === "en" ? base : new URL("../", base); };
  window.StarterWords = words;

  /* The language menu goes to the same page in the other language, not to its home page.
     Without scripts, its links still lead to each language's home page. */
  document.addEventListener("click", function (event) {
    var link = event.target.closest && event.target.closest(".md-select__link[hreflang]");
    var base = typeof window.__md_scope === "object" ? window.__md_scope : null;
    if (!link || !base) return;
    event.preventDefault();
    event.stopPropagation();
    if (link.hreflang === words.lang) return;
    var english = words.root(base), home = link.hreflang === "hi" ? new URL("hi/", english) : english;
    location.href = new URL(location.pathname.slice(base.pathname.length) + location.hash, home).href;
  }, true);
})();
