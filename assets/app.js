/* memosim.com — shared behaviour: menu, download routing, library filter, calculator. */
(function () {
  "use strict";

  var ASSETS = {
    mac: {
      label: "macOS 11+ · Apple silicon",
      file: "MemoSim-1.1.4-macOS.dmg",
      size: "368.8 MB",
      sha: "0cbb8dd375b40cad062d2d864376c6f422f6ad00931f3441e178560bfe49750a",
      url: "https://github.com/MemoSim/app/releases/download/v1.1.4/MemoSim-1.1.4-macOS.dmg"
    },
    win: {
      label: "Windows 10/11 · x64",
      file: "MemoSim-1.1.4.exe",
      size: "363.6 MB",
      sha: "0a580bea03550800f0db0bbfd8722361359c757595a5e238e55277ed85344481",
      url: "https://github.com/MemoSim/app/releases/download/v1.1.4/MemoSim-1.1.4.exe"
    }
  };

  function detectOS() {
    var ua = navigator.userAgent || "";
    if (/Mac|iPhone|iPad/.test(ua)) return "mac";
    if (/Win/.test(ua)) return "win";
    return null;
  }

  function initHeader() {
    var btn = document.querySelector(".menu-btn");
    var nav = document.querySelector(".nav");
    if (btn && nav) {
      btn.addEventListener("click", function () {
        var open = nav.hasAttribute("data-open");
        if (open) { nav.removeAttribute("data-open"); btn.setAttribute("aria-expanded", "false"); }
        else { nav.setAttribute("data-open", ""); btn.setAttribute("aria-expanded", "true"); }
      });
      nav.addEventListener("click", function (e) {
        if (e.target.tagName === "A") { nav.removeAttribute("data-open"); btn.setAttribute("aria-expanded", "false"); }
      });
    }
    var y = document.querySelectorAll("[data-year]");
    for (var i = 0; i < y.length; i++) y[i].textContent = new Date().getFullYear();
  }

  function initDownloads() {
    var os = detectOS();
    document.querySelectorAll("[data-dl]").forEach(function (el) {
      var key = el.getAttribute("data-dl");
      var a = ASSETS[key];
      if (!a) return;
      el.setAttribute("href", a.url);
      el.setAttribute("data-file", a.file);
      el.addEventListener("click", function () {
        if (window.plausible) window.plausible("download", { props: { os: key } });
      });
    });
    /* the primary button points at the visitor's own platform */
    if (os) {
      document.querySelectorAll("[data-dl-primary]").forEach(function (el) {
        var a = ASSETS[os];
        el.setAttribute("href", a.url);
        var strong = el.querySelector("[data-dl-label]");
        if (strong) strong.textContent = os === "mac" ? "Download for macOS" : "Download for Windows";
      });
      document.querySelectorAll("[data-dl-hint]").forEach(function (el) {
        el.textContent = (os === "mac" ? "macOS build" : "Windows build") + " · " + ASSETS[os].size +
          " · also on the download page";
      });
    }
  }

  function initLibrary() {
    var grid = document.querySelector("[data-library]");
    if (!grid) return;
    var cards = Array.prototype.slice.call(grid.querySelectorAll("[data-model]"));
    var filters = document.querySelectorAll("[data-filter]");
    var input = document.querySelector("[data-search]");
    var count = document.querySelector("[data-count]");
    var empty = document.querySelector("[data-empty]");
    var sector = "all";

    function apply() {
      var q = (input && input.value || "").trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (c) {
        var okSector = sector === "all" || c.getAttribute("data-sector") === sector;
        var okQuery = !q || c.textContent.toLowerCase().indexOf(q) !== -1;
        var show = okSector && okQuery;
        c.classList.toggle("hide", !show);
        if (show) shown++;
      });
      if (count) count.textContent = shown + (shown === 1 ? " model" : " models");
      if (empty) empty.classList.toggle("hide", shown !== 0);
    }

    filters.forEach(function (b) {
      b.addEventListener("click", function () {
        sector = b.getAttribute("data-filter");
        filters.forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
        apply();
      });
    });
    if (input) input.addEventListener("input", apply);
    apply();
  }

  function initCalculator() {
    var form = document.querySelector("[data-calc]");
    if (!form) return;
    var out = form.querySelector("[data-calc-out]");
    var fields = form.querySelectorAll("input[type=number]");

    function compute() {
      var build = { tokensIn: 0, tokensOut: 0 };
      fields.forEach(function (f) { if (f.name in build) build[f.name] = parseFloat(f.value) || 0; });
      var rateIn = parseFloat((form.querySelector("[name=rateIn]") || {}).value) || 0;
      var rateOut = parseFloat((form.querySelector("[name=rateOut]") || {}).value) || 0;
      var cost = (build.tokensIn / 1e6) * rateIn + (build.tokensOut / 1e6) * rateOut;
      if (out) {
        out.textContent = cost > 0 ? "$" + cost.toFixed(cost < 0.01 ? 4 : 2) : "—";
      }
    }
    fields.forEach(function (f) { f.addEventListener("input", compute); });
    compute();
  }

  function initCopy() {
    document.querySelectorAll("[data-copy]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = document.querySelector(btn.getAttribute("data-copy"));
        if (!target) return;
        var text = target.textContent;
        navigator.clipboard.writeText(text).then(function () {
          var old = btn.textContent;
          btn.textContent = "Copied";
          setTimeout(function () { btn.textContent = old; }, 1400);
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initHeader();
    initDownloads();
    initLibrary();
    initCalculator();
    initCopy();
  });
})();
