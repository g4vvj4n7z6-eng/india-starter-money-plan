/* Touch screens have no hover, so a tap on a short form shows its meaning. */
(function () {
  "use strict";
  if (window.matchMedia("(hover: hover)").matches) return;
  var bubble = document.createElement("div");
  bubble.className = "sm-hint";
  bubble.setAttribute("role", "status");
  bubble.hidden = true;
  document.body.appendChild(bubble);
  var owner = null;

  function close() {
    bubble.hidden = true;
    owner = null;
  }

  function open(term) {
    owner = term;
    bubble.textContent = term.title;
    bubble.hidden = false;
    var gap = 8;
    var box = term.getBoundingClientRect();
    var width = document.documentElement.clientWidth;
    var size = Math.min(360, width - 2 * gap);
    bubble.style.width = size + "px";
    bubble.style.left = Math.max(gap, Math.min(box.left, width - size - gap)) + "px";
    var below = box.bottom + gap + bubble.offsetHeight < window.innerHeight;
    var top = below ? box.bottom + gap : box.top - gap - bubble.offsetHeight;
    bubble.style.top = top + "px";
  }

  document.addEventListener("click", function (event) {
    var term = event.target.closest("abbr[title]");
    if (term && term !== owner) open(term);
    else close();
  });
  document.addEventListener("keydown", function (event) { if (event.key === "Escape") close(); });
  window.addEventListener("scroll", close, { passive: true });
})();
