/* memosim.com — the live Schelling-style model on the home page and in Memo 01.
   Visualisation only: the numbers in Memo 01 come from the same model run headless
   in MemoSim, not from this canvas. */
(function () {
  var W = 48, H = 27, EMPTY = 0, A = 1, B = 2;

  function Model(w, h, threshold, density) {
    this.w = w; this.h = h;
    this.grid = new Uint8Array(w * h);
    this.threshold = threshold;
    this.step = 0;
    this.init(density == null ? 0.9 : density);
  }

  Model.prototype.init = function (density) {
    var g = this.grid, i, r;
    for (i = 0; i < g.length; i++) {
      r = Math.random();
      g[i] = r > density ? EMPTY : (Math.random() < 0.5 ? A : B);
    }
    this.step = 0;
  };

  Model.prototype.neighbours = function (i) {
    var x = i % this.w, y = (i / this.w) | 0, g = this.grid,
        same = 0, occupied = 0, dx, dy, j, v;
    for (dy = -1; dy <= 1; dy++) {
      for (dx = -1; dx <= 1; dx++) {
        if (!dx && !dy) continue;
        j = ((y + dy + this.h) % this.h) * this.w + ((x + dx + this.w) % this.w);
        v = g[j];
        if (v !== EMPTY) {
          occupied++;
          if (v === g[i]) same++;
        }
      }
    }
    return { same: same, occupied: occupied };
  };

  Model.prototype.stats = function () {
    var g = this.grid, i, sameShare = 0, occupied = 0, unhappy = [];
    for (i = 0; i < g.length; i++) {
      if (g[i] === EMPTY) continue;
      var n = this.neighbours(i);
      occupied++;
      if (n.occupied) {
        var s = n.same / n.occupied;
        sameShare += s;
        if (s < this.threshold) unhappy.push(i);
      }
    }
    return {
      agents: occupied,
      meanSame: occupied ? sameShare / occupied : 0,
      unhappy: unhappy
    };
  };

  Model.prototype.tick = function () {
    var g = this.grid, i, st = this.stats(), empties = [], movers = st.unhappy, k;
    if (!movers.length) return false;
    for (i = 0; i < g.length; i++) if (g[i] === EMPTY) empties.push(i);
    if (!empties.length) return false;
    /* shuffle the unhappy agents and the empty cells so no corner wins */
    for (k = movers.length - 1; k > 0; k--) {
      var j = (Math.random() * (k + 1)) | 0, t = movers[k]; movers[k] = movers[j]; movers[j] = t;
    }
    for (k = empties.length - 1; k > 0; k--) {
      var m = (Math.random() * (k + 1)) | 0, u = empties[k]; empties[k] = empties[m]; empties[m] = u;
    }
    var moves = Math.min(movers.length, empties.length);
    for (k = 0; k < moves; k++) {
      g[empties[k]] = g[movers[k]];
      g[movers[k]] = EMPTY;
    }
    this.step++;
    return true;
  };

  function mount(root) {
    var canvas = root.querySelector("canvas");
    if (!canvas) return;
    var ctx = canvas.getContext("2d");
    var thr = root.querySelector("[data-threshold]");
    var out = root.querySelector("[data-threshold-out]");
    var sameOut = root.querySelector("[data-same]");
    var unhOut = root.querySelector("[data-unhappy]");
    var stepOut = root.querySelector("[data-step]");
    var statusEl = root.querySelector("[data-status]");
    var runBtn = root.querySelector("[data-run]");
    var resetBtn = root.querySelector("[data-reset]");
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var model = new Model(W, H, thr ? parseFloat(thr.value) / 100 : 0.3);
    var timer = null;

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var rect = canvas.getBoundingClientRect();
      var cw = Math.max(240, Math.round(rect.width || 480));
      canvas.width = Math.round(cw * dpr);
      canvas.height = Math.round(cw * (H / W) * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw();
    }

    function draw() {
      var cw = canvas.width / (Math.min(window.devicePixelRatio || 1, 2));
      var ch = canvas.height / (Math.min(window.devicePixelRatio || 1, 2));
      var cwCell = cw / W, chCell = ch / H, r = Math.min(cwCell, chCell) * 0.36;
      ctx.fillStyle = "#17384A";
      ctx.fillRect(0, 0, cw, ch);
      for (var i = 0; i < model.grid.length; i++) {
        var v = model.grid[i];
        if (v === EMPTY) continue;
        var x = (i % W) * cwCell + cwCell / 2;
        var y = ((i / W) | 0) * chCell + chCell / 2;
        ctx.fillStyle = v === A ? "#60E0C3" : "#F4BE69";
        if (v === A) {
          ctx.beginPath();
          ctx.arc(x, y, r, 0, Math.PI * 2);
          ctx.fill();
        } else {
          var s = r * 1.6;
          ctx.fillRect(x - s / 2, y - s / 2, s, s);
        }
      }
      var st = model.stats();
      if (sameOut) sameOut.textContent = Math.round(st.meanSame * 100) + "%";
      if (unhOut) unhOut.textContent = String(st.unhappy.length);
      if (stepOut) stepOut.textContent = String(model.step);
      return st;
    }

    function stop(label) {
      if (timer) { clearInterval(timer); timer = null; }
      if (runBtn) runBtn.textContent = "Run";
      if (statusEl) statusEl.textContent = label || "Paused";
    }

    function start() {
      if (timer) return;
      if (runBtn) runBtn.textContent = "Pause";
      if (statusEl) statusEl.textContent = "Running";
      timer = setInterval(function () {
        var moved = model.tick();
        var st = draw();
        if (!moved || !st.unhappy.length) {
          stop(model.step ? "Settled after " + model.step + " steps" : "Settled");
        }
      }, 140);
    }

    if (thr) {
      thr.addEventListener("input", function () {
        model.threshold = parseFloat(thr.value) / 100;
        if (out) out.textContent = thr.value + "%";
        var st = draw();
        if (!timer && st.unhappy.length && !reduce) start();
      });
    }
    if (runBtn) runBtn.addEventListener("click", function () { if (timer) stop(); else start(); });
    if (resetBtn) resetBtn.addEventListener("click", function () {
      model.init();
      draw();
      if (reduce) { stop("Ready"); return; }
      if (!timer) start();
    });

    var rt;
    window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(resize, 120); });
    resize();
    if (reduce) { stop("Ready: press Run"); }
    else { start(); }

    /* stop work when the figure scrolls away */
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { if (!reduce && !timer) start(); }
          else stop("Paused off-screen");
        });
      }, { threshold: 0.15 }).observe(canvas);
    }
    root.dataset.ready = "true";
  }

  document.addEventListener("DOMContentLoaded", function () {
    var nodes = document.querySelectorAll("[data-schelling]");
    for (var i = 0; i < nodes.length; i++) mount(nodes[i]);
  });
  window.MemoSimSchelling = { Model: Model, W: W, H: H };
})();
