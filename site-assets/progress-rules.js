/* What a reader's progress looks like, and how two copies of it are joined.
   Used by the page and by the account server, so both follow the same rules.
   { "done:first-salary": { v: 1, t: 1766620800000 }, "tick:first-salary:1a2b3c4d": { v: 0, t: ... } }
   v is 1 for done and 0 for undone, t is when it last changed. */
(function (root, make) {
  "use strict";
  if (typeof module === "object" && module.exports) module.exports = make();
  else root.StarterProgress = make();
})(typeof self === "object" ? self : this, function () {
  "use strict";
  var KEY = /^(done:[a-z0-9-]{1,60}|tick:[a-z0-9-]{1,60}:[0-9a-f]{8})$/;
  var MAX_ITEMS = 400;
  var CLOCK_SLACK = 5 * 60 * 1000;

  /* Keeps only well-formed entries. A time in the future becomes now, so a wrong clock cannot win for ever. */
  function clean(raw, now) {
    var made = {}, count = 0;
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) return made;
    Object.keys(raw).forEach(function (key) {
      var item = raw[key];
      if (count >= MAX_ITEMS || !KEY.test(key) || !item || (item.v !== 0 && item.v !== 1)) return;
      if (!Number.isSafeInteger(item.t) || item.t < 0) return;
      made[key] = { v: item.v, t: item.t > now + CLOCK_SLACK ? now : item.t };
      count += 1;
    });
    return made;
  }

  /* The newer change to each item wins. If both changed at the same moment, done wins. */
  function merge(a, b) {
    var made = Object.assign({}, a);
    Object.keys(b).forEach(function (key) {
      var mine = made[key], other = b[key];
      if (!mine || other.t > mine.t || (other.t === mine.t && other.v > mine.v)) made[key] = other;
    });
    return made;
  }

  /* Drops everything marked up to a moment: the time the reader deleted their saved progress. */
  function after(items, moment) {
    var made = {};
    Object.keys(items).forEach(function (key) { if (items[key].t > moment) made[key] = items[key]; });
    return made;
  }

  function same(a, b) {
    var keys = Object.keys(a);
    return keys.length === Object.keys(b).length && keys.every(function (key) {
      return b[key] && a[key].v === b[key].v && a[key].t === b[key].t;
    });
  }

  return Object.freeze({ MAX_ITEMS: MAX_ITEMS, clean: clean, merge: merge, after: after, same: same });
});
