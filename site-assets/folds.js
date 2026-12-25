/* Folds each section of a chapter so the page opens short. Without JavaScript
   everything stays open. Links, search results and find-in-page open the
   section they point into. */
(function () {
  "use strict";
  var article = document.querySelector("article.md-content__inner");
  if (!article || !article.querySelector("[data-foldable]")) return;

  var headings = Array.prototype.filter.call(article.children, function (el) {
    return el.tagName === "H2";
  });
  if (headings.length < 2) return;

  function setOpen(heading, open) {
    heading.classList.toggle("is-open", open);
    heading.querySelector(".sm-fold__button").setAttribute("aria-expanded", String(open));
    var panel = heading.nextElementSibling;
    if (open) panel.removeAttribute("hidden");
    else panel.setAttribute("hidden", "until-found");
    refresh();
  }

  function isOpen(heading) {
    return heading.classList.contains("is-open");
  }

  var toggleAll = document.createElement("button");
  toggleAll.type = "button";
  toggleAll.className = "sm-fold-all";

  function refresh() {
    var allOpen = headings.every(isOpen);
    toggleAll.textContent = allOpen ? window.StarterWords("Fold all sections") : window.StarterWords("Open all sections");
  }

  headings.forEach(function (heading) {
    var panel = document.createElement("div");
    panel.className = "sm-fold__panel";
    while (heading.nextElementSibling && heading.nextElementSibling.tagName !== "H2" && !heading.nextElementSibling.hasAttribute("data-after-sections")) {
      panel.appendChild(heading.nextElementSibling);
    }
    heading.after(panel);

    var anchor = heading.querySelector(".headerlink");
    var button = document.createElement("button");
    button.type = "button";
    button.className = "sm-fold__button";
    Array.prototype.slice.call(heading.childNodes).forEach(function (node) {
      if (node !== anchor) button.appendChild(node);
    });
    heading.prepend(button);
    heading.classList.add("sm-fold");
    button.addEventListener("click", function () { setOpen(heading, !isOpen(heading)); });
    panel.addEventListener("beforematch", function () { setOpen(heading, true); });
    setOpen(heading, Boolean(panel.querySelector(".sm-timeline, [data-tick], .sm-do")));
  });

  headings[0].before(toggleAll);
  toggleAll.addEventListener("click", function () {
    var open = !headings.every(isOpen);
    headings.forEach(function (heading) { setOpen(heading, open); });
  });

  function openTarget(hash, scroll) {
    if (!hash || hash.length < 2) return;
    var target = document.getElementById(decodeURIComponent(hash.slice(1)));
    if (!target) return;
    var owner = headings.find(function (h) { return h === target || h.nextElementSibling.contains(target); });
    if (!owner) return;
    if (!isOpen(owner)) setOpen(owner, true);
    if (scroll) target.scrollIntoView();
  }

  openTarget(location.hash, true);
  window.addEventListener("hashchange", function () { openTarget(location.hash, true); });
  document.addEventListener("click", function (event) {
    var link = event.target.closest('a[href*="#"]');
    if (link && link.pathname === location.pathname) openTarget(link.hash, false);
  });
  window.addEventListener("beforeprint", function () {
    headings.forEach(function (heading) { setOpen(heading, true); });
  });
})();
