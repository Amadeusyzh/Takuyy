/* Compounding model error in the phase plane of a pendulum (world-models post 07).
   Real step F, with the constants of Gymnasium's Pendulum-v1 (m = l = 1, g = 10, dt = 0.05 s, |w| <= 8 rad/s) and no
   torque; th is the angle from upright (positive to the right), w its velocity:
     w' = clip(w + 15 dt sin th),   th' = th + dt w'.
   Distance between two states: d = sqrt(dth^2 + (dw / w0)^2) in rad, w0 = sqrt(15) = 3.87 1/s, with dth taken the short
   way round. The phase plane is drawn to this scale, so distances in the picture are distances d.
   Five models start in the same state as the real pendulum and feed their own predictions back in.
   Mode 1, error set by hand: every prediction is wrong by exactly eps,
     s' = F(s) + eps (cos a, w0 sin a),   a = a0(s) + (1 - p) am(s),
     where a0 is a smooth direction shared by all five and am (m = 1..5) are directions spread evenly over the circle,
     also smooth in s. p = 1 makes the five models equal.
   Mode 2, learned from data: every model is a small network with 48 random tanh units on (cos th, sin th, w, u); its
     output layer predicts the change of the state and is fitted by least squares (ridge 1e-5) to a bootstrap sample of
     N transitions of the real pendulum with noise 0.002 (in units of d). The transitions come from random torques
     starting near rest at the bottom (100 steps per episode), from episodes that pump energy up to the level of the
     upright state (30% random torques), or from states drawn uniformly over the plane. All of this runs in the browser.
   Curves over the step k: error = root mean square of the five distances to the real state; spread = root mean square
     of the distances of the five from their mean. As long as no model is half a turn off,
     error^2 = (distance of the mean from the real state)^2 + spread^2.
   Grey reference curves, from the one-step errors e_k that the models make at the states they have imagined
   (e_k = root mean square of the five; it is eps in mode 1): "only added up" c' = c + e_k, "worst case" c' = L c + e_k
     with L = 1 + a/2 + sqrt(a + a^2/4) = 1.2133, a = 15 dt^2. L is the largest factor by which F can stretch a
     distance (reached at upright), so the error can never cross the second curve.
   The dashed circle has the mean of the five as its centre and the spread as its radius; it is left out above 1.3.
   Played at half speed. */
(function () {
  "use strict";
  var NAME = "world-models-compounding-error";
  var TXT = {
    en: {
      tip: "Drag the orange start. Black: the real pendulum. Purple: five models imagine the same swing.",
      hand: "Error set by hand", learn: "Learned from data", play: "Play (half speed)", pause: "Pause", fresh: "New models", reset: "defaults",
      len: "rollout steps", lenV: "{k} ({t} s)", eps: "error per step", share: "shared by all five", num: "training transitions",
      from: "data from", src: ["random torques", "swing-ups", "whole plane"],
      one: "error after 1 step", end: "error after {k} steps", spread: "spread of the five", good: "error below 0.3 for", goodV: "{k} steps",
      plane: "phase plane: angle \u03b8, velocity \u03c9 (rad/s)", chart: "distance after k steps (rad, log scale)", up: "upright", down: "hanging",
      lReal: "real pendulum", lErr: "models, and their error", lSpr: "spread of the five", lAdd: "if one-step errors only added up", lMax: "worst case: \u00d71.21 per step", lData: "training data",
      hint: "Error\u00b2 = (error of the mean)\u00b2 + spread\u00b2: the spread does not show what all five get wrong together.",
      hintL: "Each model is a small network, fitted in your browser to its own resample of the data. It knows only the region that the data cover."
    },
    zh: {
      tip: "\u62d6\u52a8\u6a59\u8272\u7684\u8d77\u70b9\u3002\u9ed1\u8272\uff1a\u771f\u5b9e\u7684\u6446\uff1b\u7d2b\u8272\uff1a\u4e94\u4e2a\u6a21\u578b\u5404\u81ea\u60f3\u8c61\u540c\u4e00\u6b21\u6446\u52a8\u3002",
      hand: "\u624b\u52a8\u8bbe\u5b9a\u8bef\u5dee", learn: "\u4ece\u6570\u636e\u5b66\u4e60", play: "\u534a\u901f\u64ad\u653e", pause: "\u6682\u505c", fresh: "\u6362\u4e00\u7ec4\u6a21\u578b", reset: "\u9ed8\u8ba4\u503c",
      len: "\u63a8\u6f14\u6b65\u6570", lenV: "{k}\uff08{t} \u79d2\uff09", eps: "\u6bcf\u4e00\u6b65\u7684\u8bef\u5dee", share: "\u4e94\u4e2a\u6a21\u578b\u5171\u6709\u7684\u90e8\u5206", num: "\u8bad\u7ec3\u8f6c\u79fb\u6570",
      from: "\u6570\u636e\u6765\u6e90", src: ["\u968f\u673a\u529b\u77e9", "\u7529\u8d77\u8fc7\u7a0b", "\u6574\u4e2a\u5e73\u9762"],
      one: "1 \u6b65\u540e\u7684\u8bef\u5dee", end: "{k} \u6b65\u540e\u7684\u8bef\u5dee", spread: "\u4e94\u4e2a\u6a21\u578b\u7684\u5206\u6b67", good: "\u8bef\u5dee\u4fdd\u6301\u4f4e\u4e8e 0.3", goodV: "{k} \u6b65",
      plane: "\u76f8\u5e73\u9762\uff1a\u89d2\u5ea6 \u03b8\uff0c\u89d2\u901f\u5ea6 \u03c9\uff08rad/s\uff09", chart: "k \u6b65\u4e4b\u540e\u7684\u8ddd\u79bb\uff08rad\uff0c\u5bf9\u6570\u5750\u6807\uff09", up: "\u76f4\u7acb", down: "\u4e0b\u5782",
      lReal: "\u771f\u5b9e\u7684\u6446", lErr: "\u6a21\u578b\u53ca\u5176\u8bef\u5dee", lSpr: "\u4e94\u4e2a\u6a21\u578b\u7684\u5206\u6b67", lAdd: "\u82e5\u5355\u6b65\u8bef\u5dee\u53ea\u662f\u76f8\u52a0", lMax: "\u6700\u574f\u60c5\u5f62\uff1a\u6bcf\u6b65 \u00d71.21", lData: "\u8bad\u7ec3\u6570\u636e",
      hint: "\u8bef\u5dee\u00b2 = (\u5747\u503c\u7684\u8bef\u5dee)\u00b2 + \u5206\u6b67\u00b2\uff1a\u4e94\u4e2a\u6a21\u578b\u4e00\u8d77\u72af\u7684\u9519\uff0c\u5206\u6b67\u91cc\u770b\u4e0d\u51fa\u6765\u3002",
      hintL: "\u6bcf\u4e2a\u6a21\u578b\u90fd\u662f\u4e00\u4e2a\u5c0f\u7f51\u7edc\uff0c\u5728\u6d4f\u89c8\u5668\u91cc\u7528\u5404\u81ea\u91cd\u91c7\u6837\u7684\u6570\u636e\u62df\u5408\uff0c\u53ea\u4e86\u89e3\u6570\u636e\u8986\u76d6\u7684\u533a\u57df\u3002"
    },
    ja: {
      tip: "\u30aa\u30ec\u30f3\u30b8\u8272\u306e\u958b\u59cb\u70b9\u3092\u30c9\u30e9\u30c3\u30b0\u3002\u9ed2\uff1a\u5b9f\u969b\u306e\u632f\u308a\u5b50\u3002\u7d2b\uff1a5 \u3064\u306e\u30e2\u30c7\u30eb\u304c\u60f3\u50cf\u3057\u305f\u540c\u3058\u904b\u52d5\u3002",
      hand: "\u8aa4\u5dee\u3092\u624b\u3067\u8a2d\u5b9a", learn: "\u30c7\u30fc\u30bf\u304b\u3089\u5b66\u7fd2", play: "\u534a\u5206\u306e\u901f\u3055\u3067\u518d\u751f", pause: "\u505c\u6b62", fresh: "\u5225\u306e\u30e2\u30c7\u30eb", reset: "\u65e2\u5b9a\u5024",
      len: "\u30b9\u30c6\u30c3\u30d7\u6570", lenV: "{k}\uff08{t} \u79d2\uff09", eps: "1 \u30b9\u30c6\u30c3\u30d7\u306e\u8aa4\u5dee", share: "5 \u3064\u306b\u5171\u901a\u3059\u308b\u5272\u5408", num: "\u5b66\u7fd2\u3059\u308b\u9077\u79fb\u306e\u6570",
      from: "\u30c7\u30fc\u30bf", src: ["\u30e9\u30f3\u30c0\u30e0\u30c8\u30eb\u30af", "\u632f\u308a\u4e0a\u3052", "\u5e73\u9762\u5168\u4f53"],
      one: "1 \u30b9\u30c6\u30c3\u30d7\u5f8c\u306e\u8aa4\u5dee", end: "{k} \u30b9\u30c6\u30c3\u30d7\u5f8c\u306e\u8aa4\u5dee", spread: "5 \u3064\u306e\u3070\u3089\u3064\u304d", good: "\u8aa4\u5dee 0.3 \u672a\u6e80\u304c\u7d9a\u304f", goodV: "{k} \u30b9\u30c6\u30c3\u30d7",
      plane: "\u4f4d\u76f8\u5e73\u9762\uff1a\u89d2\u5ea6 \u03b8\u3001\u89d2\u901f\u5ea6 \u03c9\uff08rad/s\uff09", chart: "k \u30b9\u30c6\u30c3\u30d7\u5f8c\u306e\u8ddd\u96e2\uff08rad\u3001\u5bfe\u6570\u76ee\u76db\uff09", up: "\u76f4\u7acb", down: "\u771f\u4e0b",
      lReal: "\u5b9f\u969b\u306e\u632f\u308a\u5b50", lErr: "\u30e2\u30c7\u30eb\u3068\u305d\u306e\u8aa4\u5dee", lSpr: "5 \u3064\u306e\u3070\u3089\u3064\u304d", lAdd: "1 \u30b9\u30c6\u30c3\u30d7\u8aa4\u5dee\u304c\u8db3\u3057\u5408\u308f\u3055\u308b\u3060\u3051\u306e\u5834\u5408", lMax: "\u6700\u60aa\u306e\u5834\u5408\uff1a\u6bce\u30b9\u30c6\u30c3\u30d7 \u00d71.21", lData: "\u5b66\u7fd2\u30c7\u30fc\u30bf",
      hint: "\u8aa4\u5dee\u00b2 = (\u5e73\u5747\u306e\u8aa4\u5dee)\u00b2 + \u3070\u3089\u3064\u304d\u00b2\u30025 \u3064\u304c\u305d\u308d\u3063\u3066\u9593\u9055\u3048\u305f\u5206\u306f\u3001\u3070\u3089\u3064\u304d\u306b\u306f\u73fe\u308c\u307e\u305b\u3093\u3002",
      hintL: "\u5404\u30e2\u30c7\u30eb\u306f\u5c0f\u3055\u306a\u30cd\u30c3\u30c8\u30ef\u30fc\u30af\u3067\u3001\u305d\u308c\u305e\u308c\u518d\u6a19\u672c\u5316\u3057\u305f\u30c7\u30fc\u30bf\u306b\u30d6\u30e9\u30a6\u30b6\u5185\u3067\u5f53\u3066\u306f\u3081\u3066\u3044\u307e\u3059\u3002\u30c7\u30fc\u30bf\u306e\u3042\u308b\u9818\u57df\u3057\u304b\u77e5\u308a\u307e\u305b\u3093\u3002"
    }
  };
  var PI = Math.PI, TAU = 2 * PI, DT = 0.05, GRAV = 15, MOTOR = 3, WMAX = 8, W0 = Math.sqrt(GRAV), M = 5, KMAX = 100;
  var A0 = GRAV * DT * DT, STRETCH = 1 + A0 / 2 + Math.sqrt(A0 + A0 * A0 / 4), LIMIT = 0.3;
  var NS = [50, 100, 200, 500, 1000, 2000];
  var DEF = { th: 0.5, w: 0, k: 30, eps: -2, share: 0, n: 3, src: 0 }, SEED = 9;
  var COL = { real: "#222222", model: "#8a56b8", spread: "#1f77b4", start: "#f07800", data: "#0f9d8a", good: "#1f7d33", grid: "#d9d9e2", ref: "#8b8b98", text: "#5b5b66" };

  // ---------- pendulum, distances, random numbers ----------
  function wrap(x) { return x - TAU * Math.round(x / TAU); }
  function clip(x, m) { return Math.max(-m, Math.min(m, x)); }
  function real(th, w, u) { w = clip(w + DT * (GRAV * Math.sin(th) + MOTOR * u), WMAX); return [th + DT * w, w]; }
  function dist(p, q) { return Math.hypot(wrap(p[0] - q[0]), (p[1] - q[1]) / W0); }
  function generator(a) {                                     // mulberry32, values in [0, 1)
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function normal(r) { var a = Math.sqrt(-2 * Math.log(1 - r())); return a * Math.cos(TAU * r()); }

  // ---------- mode 1: errors of a given size ----------
  function handModels(eps, share, seed) {
    var r = generator(seed), q = [], m, list = [];
    for (m = 0; m <= M; m++) q.push([TAU * r(), TAU * r(), TAU * r()]);
    function make(m) {
      return function (th, w) {
        var n = real(th, w, 0), v = w / W0;
        var common = q[0][0] + 1.2 * Math.sin(th + q[0][1]) + 1.2 * Math.sin(v + q[0][2]);
        var own = TAU * ((m + 0.5) / M - 0.5) + 0.6 * Math.sin(th + q[m + 1][1]) + 0.6 * Math.sin(v + q[m + 1][2]);
        var a = common + (1 - share) * own;
        return [n[0] + eps * Math.cos(a), n[1] + eps * W0 * Math.sin(a)];
      };
    }
    for (m = 0; m < M; m++) list.push(make(m));
    return list;
  }

  // ---------- mode 2: random tanh units and a least-squares output layer ----------
  var UNITS = 48, RIDGE = 1e-5, NOISE = 0.002, SCALE = 0.6;
  function collect(N, src, r) {                               // rows: th, w, u, change of th, change of w / w0
    var D = [], th = 0, w = 0, i, u, n;
    for (i = 0; i < N; i++) {
      if (src === 2) { th = TAU * r() - PI; w = 2 * WMAX * r() - WMAX; }
      else if (i % 100 === 0) { th = PI + 0.6 * (r() - 0.5); w = r() - 0.5; }
      u = 4 * r() - 2;
      if (src === 1 && r() < 0.7) u = (0.5 * w * w + GRAV * Math.cos(th) < GRAV ? 2 : -2) * (w < 0 ? -1 : 1);
      n = real(th, w, u);
      D.push([wrap(th), w, u, n[0] - th + NOISE * normal(r), (n[1] - w) / W0 + NOISE * normal(r)]);
      th = n[0]; w = n[1];
    }
    return D;
  }
  function train(D, r) {
    var N = D.length, q = UNITS + 1, W = [], A = new Float64Array(q * q), Y = [new Float64Array(q), new Float64Array(q)], h = new Float64Array(q);
    var times = new Int32Array(N), i, j, a, b, v, d;
    for (j = 0; j < UNITS; j++) { W.push([]); for (a = 0; a < 5; a++) W[j].push(SCALE * normal(r)); }
    for (i = 0; i < N; i++) times[Math.floor(r() * N)]++;     // bootstrap: how often each transition was drawn
    function units(th, w, u) {
      var c = Math.cos(th), s = Math.sin(th);
      for (var j = 0; j < UNITS; j++) { var z = W[j]; h[j] = Math.tanh(z[0] * c + z[1] * s + z[2] * w / 4 + z[3] * u / 2 + z[4]); }
      h[UNITS] = 1;
    }
    for (i = 0; i < N; i++) {                                 // normal equations A x = y
      if (!times[i]) continue;
      d = D[i]; units(d[0], d[1], d[2]);
      for (a = 0; a < q; a++) { v = times[i] * h[a]; for (b = 0; b <= a; b++) A[a * q + b] += v * h[b]; Y[0][a] += v * d[3]; Y[1][a] += v * d[4]; }
    }
    for (a = 0; a < q; a++) A[a * q + a] += RIDGE;
    for (a = 0; a < q; a++) for (b = 0; b <= a; b++) {        // Cholesky factor in the lower half of A
      v = A[a * q + b];
      for (j = 0; j < b; j++) v -= A[a * q + j] * A[b * q + j];
      A[a * q + b] = a === b ? Math.sqrt(v) : v / A[b * q + b];
    }
    Y.forEach(function (x) {
      for (a = 0; a < q; a++) { v = x[a]; for (j = 0; j < a; j++) v -= A[a * q + j] * x[j]; x[a] = v / A[a * q + a]; }
      for (a = q - 1; a >= 0; a--) { v = x[a]; for (j = a + 1; j < q; j++) v -= A[j * q + a] * x[j]; x[a] = v / A[a * q + a]; }
    });
    return function (th, w) {
      units(th, w, 0);
      for (var j = 0, a = 0, b = 0; j < q; j++) { a += Y[0][j] * h[j]; b += Y[1][j] * h[j]; }
      return [th + a, clip(w + W0 * b, WMAX)];
    };
  }

  // ---------- rollouts and their distances ----------
  function rollouts(models, s0) {
    var R = { real: [s0], sim: models.map(function () { return [s0]; }), err: [], spr: [], mid: [], add: [0], max: [0] }, k, m, s, e;
    for (k = 0; k < KMAX; k++) {
      s = R.real[k]; R.real.push(real(s[0], s[1], 0));
      for (m = 0, e = 0; m < M; m++) {
        var p = R.sim[m][k], n = models[m](p[0], p[1]); R.sim[m].push(n);
        e += Math.pow(dist(n, real(p[0], p[1], 0)), 2) / M;
      }
      e = Math.sqrt(e); R.add.push(R.add[k] + e); R.max.push(STRETCH * R.max[k] + e);
    }
    for (k = 0; k <= KMAX; k++) {
      var c = 0, d = 0, x = 0, y = 0, q = 0; e = 0;
      for (m = 0; m < M; m++) { s = R.sim[m][k]; c += Math.cos(s[0]); d += Math.sin(s[0]); e += Math.pow(dist(s, R.real[k]), 2) / M; }
      var ref = Math.atan2(d, c);                             // angles are averaged around their circular mean
      for (m = 0; m < M; m++) { s = R.sim[m][k]; x += wrap(s[0] - ref) / M; y += s[1] / M; }
      for (m = 0; m < M; m++) { s = R.sim[m][k]; q += Math.pow(Math.hypot(wrap(s[0] - ref) - x, (s[1] - y) / W0), 2) / M; }
      R.err.push(Math.sqrt(e)); R.spr.push(Math.sqrt(q)); R.mid.push([ref + x, y]);
    }
    return R;
  }
  // orbits of the real map for the background: one period, or one passage from -pi to pi
  var ORBITS = (function () {
    var out = [];
    [0.7, 1.4, 2.1, 2.7].forEach(function (a) {
      var p = [[PI + a, 0]], s = p[0], n = 0;
      do { s = real(s[0], s[1], 0); p.push(s); n++; } while (n < 9 || !(p[n - 1][1] > 0 && s[1] <= 0));
      p.pop(); p.push(p[0]); out.push(p);
    });
    [0.02, 1.9].forEach(function (w) {                       // just over the top, and nearly at the speed limit at the bottom
      [w, -w].forEach(function (v) {
        for (var s = [0, v], p = [s]; Math.abs(s[0]) < TAU; p.push(s)) s = real(s[0], s[1], 0);
        out.push(p);
      });
    });
    return out;
  })();

  function el(tag, css, parent, text) {
    var e = document.createElement(tag);
    e.style.cssText = "color:inherit;" + (css || "");          // the site gives div and span the colour of its theme
    if (text) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function fill(t, o) { return t.replace(/\{(\w+)\}/g, function (m, q) { return o[q]; }); }
  function digits(x) { return x === 0 ? "0" : x < 0.0095 ? x.toPrecision(1) : x < 0.095 ? x.toFixed(3) : x.toFixed(2); }

  function setup(root) {
    if (root.dataset.ready) return;
    root.dataset.ready = "1";
    var T = TXT[root.dataset.lang] || TXT.en, P = {}, q;
    root.innerHTML = "";
    root.style.background = "#fbfbfd"; root.style.color = "#222"; root.style.colorScheme = "light";
    root.style.fontFamily = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"; root.style.fontSize = "13px"; root.style.fontWeight = 400; root.style.lineHeight = "1.4";
    var box = el("div", "display:grid;gap:7px 12px;padding:9px 9px 10px;font-variant-numeric:tabular-nums", root);
    function area(name, css) { return el("div", "grid-area:" + name + ";min-width:0;" + (css || ""), box); }
    el("div", "font-weight:600", area("tip"), T.tip);

    // ---------- buttons and sliders ----------
    function button(parent, text, fn, css) {
      var b = el("button", "font:inherit;margin:0;padding:6px 11px;border:1px solid #b9b9c4;border-radius:6px;background:#fff;color:#222;cursor:pointer;touch-action:manipulation;" + (css || ""), parent, text);
      b.type = "button"; b.addEventListener("click", fn);
      return b;
    }
    function press(b, on) { b.style.background = on ? "#ece3f6" : "#fff"; b.style.borderColor = on ? COL.model : "#b9b9c4"; b.style.fontWeight = on ? 600 : 400; b.setAttribute("aria-pressed", on); }
    var tabs = area("tabs", "display:flex;gap:6px;flex-wrap:wrap"), learned = false;
    var tHand = button(tabs, T.hand, function () { mode(false); }), tLearn = button(tabs, T.learn, function () { mode(true); });
    var bar = area("bar", "display:flex;gap:6px;flex-wrap:wrap");
    var bPlay = button(bar, "", function () { if (playing) playing = false; else run(); look(); }, "display:inline-grid;font-weight:600;border-color:" + COL.model);
    var tPlay = el("span", "grid-area:1/1", bPlay, T.play), tPause = el("span", "grid-area:1/1", bPlay, T.pause);
    button(bar, T.fresh, function () { seed++; build(); });
    var sl = area("sl", "display:grid;gap:4px 16px;align-items:end"), show = {}, row = {};
    function slider(key, label, min, max, step, text) {
      var l = row[key] = el("label", "display:block;min-width:0;margin:0;font-weight:400", sl), r = el("div", "display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;line-height:1.3", l);
      el("span", "", r, label);
      var o = el("b", "font-weight:600;white-space:nowrap", r);
      var i = el("input", "display:block;width:100%;height:26px;margin:0;padding:0;accent-color:" + COL.model + ";touch-action:pan-y", l), saved = null;
      i.type = "range"; i.min = min; i.max = max; i.step = step;
      function set(v) { P[key] = v; o.textContent = text(v); if (key === "k") { stop(); ask(); } else build(); }
      i.addEventListener("input", function () { set(parseFloat(i.value)); });
      // a page scroll that starts on the slider must not change it
      i.addEventListener("pointerdown", function () { saved = P[key]; });
      i.addEventListener("pointerup", function () { saved = null; });
      i.addEventListener("pointercancel", function () { if (saved !== null) { i.value = saved; set(saved); saved = null; } });
      show[key] = function () { i.value = P[key]; o.textContent = text(P[key]); };
    }
    slider("k", T.len, 1, KMAX, 1, function (v) { return fill(T.lenV, { k: v, t: (v * DT).toFixed(2) }); });
    slider("eps", T.eps, -3, -1, 0.1, function (v) { return digits(Math.pow(10, v)); });
    slider("share", T.share, 0, 1, 0.05, function (v) { return Math.round(100 * v) + "%"; });
    slider("n", T.num, 0, NS.length - 1, 1, function (v) { return String(NS[v]); });
    row.src = el("div", "min-width:0", sl); el("div", "line-height:1.3;margin-bottom:3px", row.src, T.from);
    var chips = el("div", "display:flex;gap:4px;flex-wrap:wrap", row.src);
    chips = T.src.map(function (t, i) { return button(chips, t, function () { P.src = i; sync(); build(); }, "padding:4px 7px"); });
    function sync() { for (var q in show) show[q](); chips.forEach(function (b, i) { press(b, P.src === i); }); }

    // ---------- pictures, numbers, legend ----------
    var D = {};
    function canvas(name, parent, label, css) {
      var c = el("canvas", "display:block;width:100%;background:#fff;border-radius:5px;touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;" + (css || ""), parent);
      c.setAttribute("role", "img"); c.setAttribute("aria-label", label);
      D[name] = { cv: c, g: c.getContext("2d"), w: 0, h: 0 };
      return c;
    }
    var aPlane = area("plane"), aCard = area("card", "display:flex;gap:10px;align-items:center"), aChart = area("chart");
    var cvP = canvas("plane", aPlane, T.plane, "cursor:crosshair"), dRods = el("div", "flex:none;width:96px", aCard);
    canvas("rods", dRods, T.end.replace("{k}", "k"));
    var cvC = canvas("chart", aChart, T.chart, "cursor:ew-resize");
    var list = el("div", "flex:1;min-width:0;display:grid;grid-template-columns:1fr auto;gap:3px 8px;align-items:baseline", aCard), cell = {}, name = {};
    [["one", "#222"], ["end", COL.model], ["spread", COL.spread], ["good", COL.good]].forEach(function (r) {
      name[r[0]] = el("span", "line-height:1.25;color:" + COL.text, list, T[r[0]]);
      cell[r[0]] = el("b", "font-weight:600;text-align:right;white-space:nowrap;color:" + r[1], list);
    });
    var leg = area("leg", "display:flex;flex-wrap:wrap;gap:3px 14px;font-size:12px;line-height:1.3;color:#444"), lData;
    [["border-top:3px solid " + COL.real, T.lReal], ["border-top:3px solid " + COL.model, T.lErr], ["border-top:3px dashed " + COL.spread, T.lSpr],
     ["border-top:2px dotted " + COL.ref, T.lAdd], ["border-top:2px dashed " + COL.ref, T.lMax], ["width:7px;height:7px;margin:0 11px 0 7px;border-radius:50%;background:" + COL.data, T.lData]].forEach(function (r) {
      lData = el("div", "display:flex;align-items:center", leg);
      el("span", "flex:none;width:20px;margin-right:5px;" + r[0], lData); el("span", "", lData, r[1]);
    });
    var foot = area("hint", "display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 12px;font-size:12px;color:" + COL.text);
    var hint = el("span", "flex:1 1 260px", foot);
    var bDef = el("button", "font:inherit;font-size:13px;align-self:center;margin:0;padding:2px 0;border:0;background:none;color:" + COL.model + ";text-decoration:underline;cursor:pointer;touch-action:manipulation", foot, T.reset);
    bDef.type = "button"; bDef.addEventListener("click", function () { for (var q in DEF) P[q] = DEF[q]; seed = SEED; stop(); sync(); mode(false); });

    // ---------- state ----------
    var seed = SEED, models = [], data = null, R = null, playing = false, now = null, clock = 0;   // now: step on show while playing or paused
    function mode(on) {
      learned = on; press(tHand, !on); press(tLearn, on);
      row.eps.style.display = row.share.style.display = on ? "none" : "block"; row.n.style.display = row.src.style.display = on ? "block" : "none";
      hint.textContent = on ? T.hintL : T.hint; layout(); build();
    }
    function build() {
      if (learned) {
        var r = generator(1000 * seed + 7), m; data = collect(NS[P.n], P.src, r); models = [];
        for (m = 0; m < M; m++) models.push(train(data, r));
      } else { data = null; models = handModels(Math.pow(10, P.eps), P.share, seed); }
      roll();
    }
    function roll() { R = rollouts(models, [P.th, P.w]); ask(); }
    function step() { return now === null ? P.k : Math.min(now, P.k); }
    function run() { if (now === null) now = clock = 0; playing = true; lastTs = 0; ask(); }
    function stop() { playing = false; now = null; look(); }
    function look() { tPlay.style.visibility = playing ? "hidden" : "visible"; tPause.style.visibility = playing ? "visible" : "hidden"; }

    // ---------- drawing ----------
    function fit(o, w, h) {
      var dpr = Math.min(3, window.devicePixelRatio || 1), pw = Math.round(w * dpr), ph = Math.round(h * dpr);
      if (o.cv.width !== pw || o.cv.height !== ph) { o.cv.width = pw; o.cv.height = ph; o.cv.style.height = h + "px"; }
      o.w = w; o.h = h; o.g.setTransform(dpr, 0, 0, dpr, 0, 0); o.g.clearRect(0, 0, w, h);
      o.g.font = "12px system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"; o.g.lineJoin = o.g.lineCap = "round";
      return o.g;
    }
    function dot(g, x, y, r, col, rim) { g.beginPath(); g.arc(x, y, r, 0, TAU); g.fillStyle = col; g.fill(); if (rim) { g.strokeStyle = rim; g.lineWidth = 2; g.stroke(); } }
    var box2 = { x: 0, y: 0, w: 1, h: 1, s: 1 };
    function drawPlane() {
      var w = aPlane.clientWidth, L = 30, s = (w - L - 8) / TAU, ph = 2 * WMAX / W0 * s, h = Math.round(ph) + 58, g = fit(D.plane, w, h), B = box2;
      B.x = L; B.y = 22; B.w = TAU * s; B.h = ph; B.s = s;
      function X(th) { return B.x + (th + PI) * s; }
      function Y(v) { return B.y + (WMAX - v) / W0 * s; }
      g.fillStyle = "#333"; g.textAlign = "left"; g.textBaseline = "alphabetic"; g.fillText(T.plane, 6, 14);
      g.strokeStyle = COL.grid; g.lineWidth = 1; g.fillStyle = COL.text; g.textAlign = "center";
      ["\u2212\u03c0", "\u2212\u03c0/2", "0", "\u03c0/2", "\u03c0"].forEach(function (t, i) {
        var x = X(-PI + i * PI / 2); g.beginPath(); g.moveTo(x, B.y); g.lineTo(x, B.y + ph); g.stroke();
        g.textAlign = i === 0 ? "left" : i === 4 ? "right" : "center"; if (i === 0) x -= 8; if (i === 4) x += 6;
        g.fillText(t, x, B.y + ph + 15); if (i % 2 === 0) g.fillText(i === 2 ? T.up : T.down, x, B.y + ph + 30);
      });
      g.textAlign = "right"; g.textBaseline = "middle";
      [-8, -4, 0, 4, 8].forEach(function (v) { g.beginPath(); g.moveTo(B.x, Y(v)); g.lineTo(B.x + B.w, Y(v)); g.stroke(); g.fillText(v < 0 ? "\u2212" + -v : String(v), B.x - 5, Y(v)); });
      g.save(); g.beginPath(); g.rect(B.x, B.y, B.w, ph); g.clip();
      function curve(p, n) {                                  // polyline, repeated so that it leaves on one side and enters on the other
        var lo = Infinity, hi = -Infinity, i, c;
        for (i = 0; i <= n; i++) { lo = Math.min(lo, p[i][0]); hi = Math.max(hi, p[i][0]); }
        for (c = Math.ceil((-PI - hi) / TAU); c <= Math.floor((PI - lo) / TAU); c++) {
          g.beginPath(); for (i = 0; i <= n; i++) g.lineTo(X(p[i][0] + TAU * c), Y(p[i][1])); g.stroke();
        }
      }
      g.strokeStyle = "#e3e3ea"; g.lineWidth = 1.5; ORBITS.forEach(function (p) { curve(p, p.length - 1); });
      if (data) { g.fillStyle = "rgba(15,157,138,0.38)"; for (var i = 0, j = Math.max(1, Math.floor(data.length / 1000)); i < data.length; i += j) g.fillRect(X(data[i][0]) - 1.3, Y(data[i][1]) - 1.3, 2.6, 2.6); }
      var K = step(), m, k, p, e, c;
      e = R.real[K];                                          // circle: mean and spread of the five states at step k
      if (K > 0 && R.spr[K] > 0.02 && R.spr[K] < 1.3) for (c = -1; c <= 1; c++) {
        g.beginPath(); g.arc(X(wrap(R.mid[K][0]) + TAU * c), Y(R.mid[K][1]), R.spr[K] * s, 0, TAU);
        g.fillStyle = "rgba(31,119,180,0.10)"; g.fill(); g.setLineDash([5, 4]); g.strokeStyle = COL.spread; g.lineWidth = 1.6; g.stroke(); g.setLineDash([]);
      }
      g.strokeStyle = COL.real; g.lineWidth = 4; curve(R.real, K);
      g.strokeStyle = "rgba(138,86,184,0.85)"; g.lineWidth = 1.7; for (m = 0; m < M; m++) curve(R.sim[m], K);
      for (k = 10; k < K; k += 10) { for (m = 0; m < M; m++) { p = R.sim[m][k]; dot(g, X(wrap(p[0])), Y(p[1]), 2, COL.model); } p = R.real[k]; dot(g, X(wrap(p[0])), Y(p[1]), 2.4, "#fff", COL.real); }
      for (m = 0; m < M; m++) { p = R.sim[m][K]; dot(g, X(wrap(p[0])), Y(p[1]), 4.2, COL.model, "#fff"); }
      dot(g, X(wrap(e[0])), Y(e[1]), 5.5, COL.real, "#fff");
      g.restore();
      dot(g, X(P.th), Y(P.w), 9, COL.start, "#fff");
      g.strokeStyle = "#8a8a96"; g.lineWidth = 1; g.strokeRect(B.x, B.y, B.w, ph);
    }
    function drawRods() {
      var w = 96, h = 96, g = fit(D.rods, w, h), c = w / 2, L = 39, K = step();
      g.strokeStyle = COL.grid; g.lineWidth = 1.5; g.beginPath(); g.arc(c, c, L, 0, TAU); g.stroke();
      function rod(th, col, lw) { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.moveTo(c, c); g.lineTo(c + L * Math.sin(th), c - L * Math.cos(th)); g.stroke(); }
      rod(R.real[K][0], COL.real, 6);
      R.sim.forEach(function (p) { rod(p[K][0], "rgba(138,86,184,0.8)", 2.4); dot(g, c + L * Math.sin(p[K][0]), c - L * Math.cos(p[K][0]), 3.6, COL.model); });
      dot(g, c + L * Math.sin(R.real[K][0]), c - L * Math.cos(R.real[K][0]), 5, "#fff", COL.real); dot(g, c, c, 4, COL.real);
    }
    var TOP = Math.log10(6), LOW = -3.6, chartX = { x: 40, w: 1 };
    function drawChart() {
      var K = step(), w = aChart.clientWidth, h = wide ? Math.max(150, D.plane.h - aCard.offsetHeight - 7) : 168, g = fit(D.chart, w, h), L = 40, y0 = 22, y1 = h - 18, k;
      chartX = { x: L, w: w - L - 15 };
      function X(k) { return L + k / KMAX * chartX.w; }
      function Y(v) { return y0 + (TOP - Math.log10(Math.max(v, 1e-9))) / (TOP - LOW) * (y1 - y0); }
      g.fillStyle = "#333"; g.textAlign = "left"; g.textBaseline = "alphabetic"; g.fillText(T.chart, 6, 14);
      g.strokeStyle = COL.grid; g.lineWidth = 1; g.fillStyle = COL.text; g.textAlign = "right"; g.textBaseline = "middle";
      [1, 0.1, 0.01, 0.001].forEach(function (v) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(X(KMAX), Y(v)); g.stroke(); g.fillText(String(v), L - 4, Y(v)); });
      g.fillStyle = COL.good; g.fillText(String(LIMIT), L - 4, Y(LIMIT)); g.fillStyle = COL.text;
      g.textAlign = "center"; g.textBaseline = "alphabetic";
      [0, 20, 40, 60, 80, 100].forEach(function (k) { g.fillText(k === 0 ? "k = 0" : String(k), X(k) + (k === 0 ? 8 : 0), h - 4); });
      g.save(); g.beginPath(); g.rect(L, y0, chartX.w + 6, y1 - y0); g.clip();
      function curve(a, from, to) { g.beginPath(); for (k = from; k <= to; k++) g.lineTo(X(k), Y(a[k])); g.stroke(); }
      g.strokeStyle = COL.good; g.lineWidth = 1.2; g.beginPath(); g.moveTo(L, Y(LIMIT)); g.lineTo(X(KMAX), Y(LIMIT)); g.stroke();
      g.strokeStyle = COL.ref; g.lineWidth = 2; g.setLineDash([1, 4]); curve(R.add, 1, KMAX); g.setLineDash([7, 5]); g.lineWidth = 1.6; curve(R.max, 1, KMAX); g.setLineDash([]);
      [[K, 1], [KMAX, 0.28]].forEach(function (q, i) {
        var from = i ? Math.max(1, K) : 1; g.globalAlpha = q[1];
        g.strokeStyle = COL.model; g.lineWidth = 3.4; curve(R.err, from, q[0]);
        g.setLineDash([5, 6]); g.strokeStyle = COL.spread; g.lineWidth = 2.4; curve(R.spr, from, q[0]); g.setLineDash([]);
      });
      g.globalAlpha = 1; g.strokeStyle = "#8a8a96"; g.lineWidth = 1; g.beginPath(); g.moveTo(X(K), y0); g.lineTo(X(K), y1); g.stroke();
      g.restore();
      if (K > 0) { dot(g, X(K), Y(R.err[K]), 5.5, COL.model, "#fff"); if (R.spr[K] > 3e-4) dot(g, X(K), Y(R.spr[K]), 3.2, COL.spread, "#fff"); }
      g.strokeStyle = "#8a8a96"; g.lineWidth = 1; g.beginPath(); g.moveTo(L, y0); g.lineTo(L, y1); g.lineTo(X(KMAX), y1); g.stroke();
    }
    function write() {
      var k, K = step(); for (k = 1; k <= KMAX && R.err[k] < LIMIT; k++);
      cell.one.textContent = digits(R.err[1]); name.end.textContent = K === 1 ? T.one : fill(T.end, { k: K });
      cell.end.textContent = digits(R.err[K]) + (K > 1 ? " (\u00d7" + (R.err[K] / R.err[1] < 9.95 ? (R.err[K] / R.err[1]).toFixed(1) : Math.round(R.err[K] / R.err[1])) + ")" : "");
      cell.spread.textContent = R.spr[K] < 1e-6 ? "0" : digits(R.spr[K]);
      cell.good.textContent = fill(T.goodV, { k: k > KMAX ? "100+" : k - 1 });
      lData.style.display = learned ? "flex" : "none";
    }

    // ---------- time ----------
    var raf = 0, lastTs = 0, dirty = false, visible = true, wide = true, lastW = 0;
    function ask() { dirty = true; if (!raf) raf = requestAnimationFrame(tick); }
    function tick(ts) {
      raf = 0;
      if (!visible || document.hidden || !root.clientWidth) { lastTs = 0; return; }
      if (playing) {
        clock += lastTs ? 0.5 * Math.min(0.1, (ts - lastTs) / 1000) : 0; lastTs = ts;
        var k = Math.floor(clock / DT + 1e-6); if (k !== now) { now = k; dirty = true; }
        if (k >= P.k) { stop(); dirty = true; } else raf = requestAnimationFrame(tick);
      }
      if (!dirty) return;
      dirty = false; resized();                               // a pending frame can come before the ResizeObserver
      drawPlane(); drawRods(); write(); drawChart();
    }

    // ---------- pointer: the start state on the phase plane, the step k on the chart ----------
    function at(cv, e) { var r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    function place(p) {
      var B = box2; P.th = clip((p[0] - B.x) / B.s - PI, PI); P.w = clip(WMAX - (p[1] - B.y) / B.s * W0, WMAX);
      roll();
    }
    function handle() { var B = box2; return [B.x + (P.th + PI) * B.s, B.y + (WMAX - P.w) / W0 * B.s]; }
    function off(p) { var c = handle(); return Math.hypot(p[0] - c[0], p[1] - c[1]); }
    var drag = null, tap = null;
    cvP.addEventListener("touchstart", function (e) {         // a finger on the orange dot drags it, elsewhere it scrolls the page
      if (e.touches.length === 1 && off(at(cvP, e.touches[0])) < 34) e.preventDefault();
    }, { passive: false });
    cvP.addEventListener("pointerdown", function (e) {
      if (e.button || drag) return;
      var p = at(cvP, e), mouse = e.pointerType === "mouse", c = handle();
      if (off(p) < (mouse ? 12 : 34)) drag = { id: e.pointerId, dx: c[0] - p[0], dy: c[1] - p[1] };   // held off-centre: keep the offset
      else if (mouse) { drag = { id: e.pointerId, dx: 0, dy: 0 }; place(p); }
      else tap = { id: e.pointerId, x: p[0], y: p[1] };
      if (drag) cvP.setPointerCapture(e.pointerId);
    });
    cvP.addEventListener("pointermove", function (e) {
      var p = at(cvP, e);
      if (drag && e.pointerId === drag.id) place([p[0] + drag.dx, p[1] + drag.dy]);
      else if (tap && e.pointerId === tap.id) { if (Math.hypot(p[0] - tap.x, p[1] - tap.y) > 10) tap = null; }
    });
    cvP.addEventListener("pointerup", function (e) {
      if (tap && e.pointerId === tap.id) place([tap.x, tap.y]);
      drag = tap = null;
    });
    cvP.addEventListener("pointercancel", function () { drag = tap = null; });
    cvP.tabIndex = 0; cvP.setAttribute("role", "application"); cvP.setAttribute("aria-label", T.plane + ". " + T.tip);
    cvP.addEventListener("keydown", function (e) {
      var d = { ArrowLeft: [-0.05, 0], ArrowRight: [0.05, 0], ArrowUp: [0, 0.2], ArrowDown: [0, -0.2] }[e.key];
      if (d) { e.preventDefault(); P.th = wrap(P.th + d[0]); P.w = clip(P.w + d[1], WMAX); roll(); }
    });
    var scrub = null;
    function setK(e) { P.k = Math.max(1, Math.round(clip((at(cvC, e)[0] - chartX.x) / chartX.w * 2 - 1, 1) * KMAX / 2 + KMAX / 2)); show.k(); stop(); ask(); }
    cvC.addEventListener("pointerdown", function (e) { if (e.button) return; scrub = { id: e.pointerId, k: P.k }; cvC.setPointerCapture(e.pointerId); if (e.pointerType === "mouse") setK(e); });
    cvC.addEventListener("pointermove", function (e) { if (scrub && e.pointerId === scrub.id) setK(e); });
    cvC.addEventListener("pointerup", function (e) { if (scrub) setK(e); scrub = null; });
    cvC.addEventListener("pointercancel", function () { if (scrub) { P.k = scrub.k; show.k(); ask(); } scrub = null; });

    // ---------- layout ----------
    function layout() {
      wide = root.clientWidth >= 620;
      box.style.gridTemplateColumns = wide ? "minmax(0,1.08fr) minmax(322px,1fr)" : "minmax(0,1fr)";
      box.style.gridTemplateAreas = (wide ? ["tip tip", "tabs bar", "plane card", "plane chart", "sl sl", "leg leg", "hint hint"] : ["tip", "tabs", "plane", "bar", "sl", "card", "chart", "leg", "hint"]).map(function (r) { return '"' + r + '"'; }).join(" ");
      sl.style.gridTemplateColumns = "minmax(0,1fr) minmax(0,1fr)" + (wide ? learned ? " minmax(0,1.8fr)" : " minmax(0,1fr)" : "");
      row.k.style.gridColumn = wide || learned ? "auto" : "1 / -1"; row.src.style.gridColumn = wide ? "auto" : "1 / -1";
      bar.style.justifyContent = wide ? "flex-end" : "flex-start";
    }
    for (q in DEF) P[q] = DEF[q];
    sync(); look(); mode(false);
    function resized() { var w = root.clientWidth; if (w !== lastW) { lastW = w; layout(); ask(); } }
    if (window.ResizeObserver) new ResizeObserver(resized).observe(root); else window.addEventListener("resize", resized);
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; if (visible) ask(); }).observe(root);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) ask(); });
  }

  function init() { document.querySelectorAll('[data-widget="' + NAME + '"]').forEach(setup); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
