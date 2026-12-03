/* memosim.com — the guided walkthrough at /how-it-works/ */
(function () {
  "use strict";

  var root = document.querySelector("[data-tour]");
  if (!root) return;

  var steps = Array.prototype.slice.call(root.querySelectorAll("[data-panel]"));
  var scenes = Array.prototype.slice.call(root.querySelectorAll("[data-scene]"));
  var rail = Array.prototype.slice.call(root.querySelectorAll("[data-rail]"));
  var nextBtn = root.querySelector("[data-next]");
  var prevBtn = root.querySelector("[data-prev]");
  var counter = root.querySelector("[data-counter]");
  var current = 1;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var NEXT_LABELS = {
    1: "Write the question",
    2: "Approve &amp; build",
    3: "Run the experiment",
    4: "Look at the results",
    5: "Change one assumption",
    6: "Start again"
  };

  function activate(n, scroll) {
    n = Math.max(1, Math.min(steps.length, n));
    var dir = n > current ? 1 : -1;
    current = n;

    steps.forEach(function (p) {
      var on = Number(p.getAttribute("data-panel")) === n;
      p.classList.toggle("is-active", on);
      p.setAttribute("aria-hidden", on ? "false" : "true");
    });
    rail.forEach(function (r) {
      var i = Number(r.getAttribute("data-rail"));
      r.classList.toggle("is-done", i < n);
      r.classList.toggle("is-now", i === n);
      r.setAttribute("aria-current", i === n ? "step" : "false");
    });
    scenes.forEach(function (s) {
      var i = Number(s.getAttribute("data-scene"));
      var on = i === n;
      s.classList.toggle("is-active", on);
      s.setAttribute("aria-hidden", on ? "false" : "true");
      if (on) {
        s.classList.remove("in-from-right", "in-from-left");
        if (!reduce) {
          void s.offsetWidth;
          s.classList.add(dir > 0 ? "in-from-right" : "in-from-left");
        }
        s.querySelectorAll("[data-anim]").forEach(function (el) {
          el.classList.remove("played");
          if (!reduce) { void el.offsetWidth; el.classList.add("played"); }
        });
        if (i === 4 && !reduce) playRun(s);
        if (i === 5 && !reduce) drawChart(s);
      }
    });

    if (counter) counter.textContent = "Step " + n + " of " + steps.length;
    if (nextBtn) {
      nextBtn.innerHTML = NEXT_LABELS[n] || "Next";
      nextBtn.hidden = n === steps.length;
    }
    if (prevBtn) prevBtn.hidden = n === 1;
    if (scroll) {
      var top = root.getBoundingClientRect().top + window.scrollY - 24;
      window.scrollTo({ top: top, behavior: reduce ? "auto" : "smooth" });
    }
    if (history.replaceState) history.replaceState(null, "", "#step-" + n);
  }

  function playRun(scene) {
    var bar = scene.querySelector("[data-bar]");
    var label = scene.querySelector("[data-run-label]");
    if (!bar) return;
    bar.style.width = "0%";
    var runs = 0;
    var timer = setInterval(function () {
      runs += 4;
      bar.style.width = Math.min(100, (runs / 96) * 100) + "%";
      if (label) label.textContent = Math.min(96, runs) + " of 96 runs";
      if (runs >= 96) { clearInterval(timer); if (label) label.textContent = "96 of 96 runs · 2 m 11 s"; }
    }, 55);
  }

  function drawChart(scene) {
    var svg = scene.querySelector("svg[data-chart]");
    if (!svg) return;
    svg.style.opacity = "0";
    requestAnimationFrame(function () { svg.style.transition = "opacity .6s ease"; svg.style.opacity = "1"; });
  }

  if (nextBtn) nextBtn.addEventListener("click", function () {
    if (current === steps.length) { activate(1, true); return; }
    activate(current + 1, false);
  });
  if (prevBtn) prevBtn.addEventListener("click", function () { activate(current - 1, false); });

  rail.forEach(function (r) {
    r.addEventListener("click", function () { activate(Number(r.getAttribute("data-rail")), false); });
  });

  root.querySelectorAll("[data-advance]").forEach(function (b) {
    b.addEventListener("click", function () { activate(current + 1, false); });
  });

  document.addEventListener("keydown", function (e) {
    if (e.target && /input|textarea|select/i.test(e.target.tagName)) return;
    if (e.key === "ArrowRight" && !nextBtn.hidden) nextBtn.click();
    if (e.key === "ArrowLeft" && !prevBtn.hidden) prevBtn.click();
  });

  /* the real model, loaded only when asked */
  var loadBtn = root.querySelector("[data-load-nlw]");
  if (loadBtn) loadBtn.addEventListener("click", function () {
    var holder = root.querySelector("[data-nlw-holder]");
    if (!holder || holder.dataset.loaded) return;
    var frame = document.createElement("iframe");
    frame.src = "nlw/index.html?url=/library/files/residential-segregation.nlogox";
    frame.title = "NetLogo Web — Residential segregation";
    frame.style.cssText = "display:block;width:100%;height:560px;border:0;background:#F4F1E8";
    holder.appendChild(frame);
    holder.dataset.loaded = "true";
    loadBtn.textContent = "Loaded — press Setup, then Go inside the model";
    loadBtn.disabled = true;
  });

  /* step six: drag the assumption and see the measured number move */
  var slider = root.querySelector("[data-slider]");
  if (slider) {
    var out = root.querySelector("[data-slider-out]");
    var read = root.querySelector("[data-slider-read]");
    var table = {};
    root.querySelectorAll("[data-mf]").forEach(function (el) {
      table[el.getAttribute("data-mf")] = el.getAttribute("data-share");
    });
    slider.addEventListener("input", function () {
      var v = Number(slider.value) / 100;
      if (out) out.textContent = slider.value + "%";
      var key = v.toFixed(1);
      var share = table[key];
      var cmLabel = root.querySelector("[data-cm-label]");
      var cmBar = root.querySelector("[data-cm-bar]");
      var cmVal = root.querySelector("[data-cm-val]");
      if (cmLabel) cmLabel.textContent = "at " + key;
      if (share) {
        if (cmBar) cmBar.style.width = (Number(share) * 100).toFixed(0) + "%";
        if (cmVal) cmVal.textContent = (Number(share) * 100).toFixed(0) + "%";
        if (read) read.textContent = "measured mean same-group share";
      } else {
        if (cmVal) cmVal.textContent = "—";
        if (read) read.textContent = "no runs at this value — the sweep used steps of 0.1";
      }
    });
  }

  var m = (location.hash || "").match(/step-(\d+)/);
  activate(m ? Number(m[1]) : 1, false);
})();
