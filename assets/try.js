/* memosim.com — model picker on /try/ (external file: the page's CSP forbids inline script) */
(function () {
  "use strict";
  var pick = document.getElementById("model-pick");
  var frame = document.getElementById("nlw");
  if (!pick || !frame) return;

  function load() {
    frame.src = "../nlw/index.html?url=/library/files/" + pick.value + ".nlogox";
  }
  pick.addEventListener("change", load);

  var wanted = new URLSearchParams(location.search).get("model");
  if (wanted) {
    var exists = Array.prototype.some.call(pick.options, function (o) { return o.value === wanted; });
    if (exists) { pick.value = wanted; load(); }
  }
})();
