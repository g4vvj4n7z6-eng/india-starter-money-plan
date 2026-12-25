/* A filter box for the glossary page. */
(function () {
  "use strict";
  var marker = document.querySelector("[data-glossary]");
  if (!marker) return;
  var article = marker.closest("article");
  var groups = Array.prototype.map.call(article.querySelectorAll("h2"), function (heading) {
    var list = heading.nextElementSibling;
    return { heading: heading, list: list, items: Array.prototype.slice.call(list.children) };
  });

  var label = document.createElement("label");
  label.className = "sm-filter";
  var T = window.StarterWords, name = document.createElement("span");
  name.className = "sm-visually-hidden";
  name.textContent = T("Find a term");
  label.appendChild(name);
  var input = document.createElement("input");
  input.type = "search";
  input.placeholder = T("Find a term, for example CTC or nominee");
  label.appendChild(input);
  var empty = document.createElement("p");
  empty.className = "sm-filter__empty";
  empty.setAttribute("role", "status");
  marker.before(label);
  marker.after(empty);

  input.addEventListener("input", function () {
    var query = input.value.trim().toLowerCase();
    var shown = 0;
    groups.forEach(function (group) {
      var any = false;
      group.items.forEach(function (item) {
        var lead = item.querySelector(".sm-lead");
        var text = (query.length < 3 && lead ? lead : item).textContent.toLowerCase();
        var match = !query || text.indexOf(query) !== -1;
        item.hidden = !match;
        if (match) { any = true; shown += 1; }
      });
      group.heading.hidden = !any;
      group.list.hidden = !any;
    });
    marker.hidden = Boolean(query);
    empty.textContent = shown ? "" : T("No term matches. Try the site search at the top.");
  });
})();
