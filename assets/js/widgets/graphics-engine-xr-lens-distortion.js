/* Lens distortion lab (graphics-engine post 07).
   Lengths on the display are measured from the lens axis in units of the focal length, directions by tan(theta), so an
   ideal lens would show the display point at radius r in the direction tan(theta) = r.
     Lens (fixed):       the point at radius r is seen at     D(r) = r (1 + k1 r^2 + k2 r^4),
                         red at (1 - c) D(r), blue at (1 + c) D(r): transverse chromatic aberration.
     Pre-warp (sliders): the display point at radius r shows the picture content of the direction
                         P(r) = r (1 + a1 r^2 + a2 r^4), red (1 - s) P(r), blue (1 + s) P(r).
   So the content that belongs to the direction g is drawn at r = P^-1(g / (1 -+ s)) and is seen at (1 -+ c) D(r). With
   a1 = k1, a2 = k2, s = c this is g again for all three colours. P^-1 is found with Newton's method (P is convex and
   increasing for a1, a2 >= 0, so starting at r = g it converges from above).
   Picture 1 is a straight grid on the display (no pre-warp) seen through the lens: pincushion.
   Picture 2 is the pre-warped grid on the display: barrel; the circle r = 1 is the part the lens shows.
   Picture 3 is picture 2 seen through the lens. The zoom shows the ringed grid point of picture 3; the dashed cross is
   where it should be. The chart follows that point: g -> P^-1 -> r -> D -> seen.
   Errors are angles atan(seen) - atan(wanted); the largest ones are taken over 0 <= r <= 1.
   The strong lens has the coefficients of the example lens in the post, with the colour shift exaggerated to 1 percent;
   the weak lens is made up. Neither is a product. */
(function () {
  "use strict";
  var NAME = "graphics-engine-xr-lens-distortion";
  var TXT = {
    en: {
      tip: "Move the sliders until picture 3 is a straight grid without colour fringes.",
      t1: "1. Seen, no pre-warp", t2: "2. On the display", t3: "3. Seen with pre-warp", tz: "3, zoomed at the ring", tp: "Radial curves", want: "wanted", got: "seen",
      A: "Strong lens", B: "Weak lens", match: "Match", reset: "Reset",
      k1: "k\u2081", k2: "k\u2082", s: "colour scale", lens: "lens",
      ring: "Ring: wanted {a}\u00b0, seen {b}\u00b0", max: "Worst error: {e}\u00b0 = {p} px", fringe: "Worst red-blue fringe: {f}\u2032 = {q} px",
      pin: "still pincushion", bar: "over-corrected: barrel", col: "straight, but colour fringes", ok: "matched: straight, no fringes",
      cl: "lens", cp: "pre-warp", ax: "r on the display", ay: "tan \u03b8",
      hint: "Tap a picture to move the ring. The chart follows this grid point: wanted direction \u2192 radius r on the display \u2192 seen direction. Pixel numbers assume 25 pixels per degree."
    },
    zh: {
      tip: "\u79fb\u52a8\u6ed1\u5757\uff0c\u76f4\u5230\u56fe 3 \u7684\u7f51\u683c\u53d8\u76f4\u3001\u5f69\u8fb9\u6d88\u5931\u3002",
      t1: "1. \u770b\u5230\u7684\uff1a\u65e0\u9884\u7578\u53d8", t2: "2. \u663e\u793a\u5c4f\u4e0a\u7684\u56fe\u50cf", t3: "3. \u770b\u5230\u7684\uff1a\u6709\u9884\u7578\u53d8", tz: "\u56fe 3 \u5706\u5708\u5904\u653e\u5927", tp: "\u5f84\u5411\u66f2\u7ebf", want: "\u5e94\u5728", got: "\u770b\u5230",
      A: "\u5f3a\u7578\u53d8\u900f\u955c", B: "\u5f31\u7578\u53d8\u900f\u955c", match: "\u5339\u914d", reset: "\u91cd\u7f6e",
      k1: "k\u2081", k2: "k\u2082", s: "\u8272\u5dee\u7cfb\u6570", lens: "\u900f\u955c",
      ring: "\u5706\u5708\u5904\uff1a\u5e94\u5728 {a}\u00b0\uff0c\u770b\u5230\u5728 {b}\u00b0", max: "\u6700\u5927\u8bef\u5dee\uff1a{e}\u00b0 = {p} \u50cf\u7d20", fringe: "\u6700\u5927\u7ea2\u84dd\u5206\u79bb\uff1a{f}\u2032 = {q} \u50cf\u7d20",
      pin: "\u4ecd\u4e3a\u6795\u5f62", bar: "\u6821\u6b63\u8fc7\u5ea6\uff1a\u6876\u5f62", col: "\u7f51\u683c\u5df2\u76f4\uff0c\u4ecd\u6709\u5f69\u8fb9", ok: "\u5df2\u5339\u914d\uff1a\u7f51\u683c\u53d8\u76f4\uff0c\u65e0\u5f69\u8fb9",
      cl: "\u900f\u955c", cp: "\u9884\u7578\u53d8", ax: "\u663e\u793a\u5c4f\u4e0a\u7684 r", ay: "tan \u03b8",
      hint: "\u70b9\u6309\u4efb\u4e00\u56fe\u53ef\u79fb\u52a8\u5706\u5708\u3002\u66f2\u7ebf\u56fe\u663e\u793a\u8be5\u683c\u70b9\u7684\u8def\u5f84\uff1a\u5e94\u5728\u7684\u65b9\u5411 \u2192 \u663e\u793a\u5c4f\u4e0a\u7684\u534a\u5f84 r \u2192 \u770b\u5230\u7684\u65b9\u5411\u3002\u6309\u6bcf\u5ea6 25 \u50cf\u7d20\u6362\u7b97\u3002"
    },
    ja: {
      tip: "\u56f3 3 \u306e\u683c\u5b50\u304c\u307e\u3063\u3059\u3050\u306b\u306a\u308a\u3001\u8272\u305a\u308c\u304c\u6d88\u3048\u308b\u307e\u3067\u30b9\u30e9\u30a4\u30c0\u30fc\u3092\u52d5\u304b\u3057\u307e\u3059\u3002",
      t1: "1. \u898b\u3048\u65b9\uff1a\u88dc\u6b63\u306a\u3057", t2: "2. \u30c7\u30a3\u30b9\u30d7\u30ec\u30a4\u306e\u753b\u50cf", t3: "3. \u898b\u3048\u65b9\uff1a\u88dc\u6b63\u3042\u308a", tz: "\u56f3 3 \u306e\u4e38\u306e\u62e1\u5927", tp: "\u534a\u5f84\u65b9\u5411\u306e\u66f2\u7dda", want: "\u672c\u6765\u306e\u4f4d\u7f6e", got: "\u898b\u3048\u308b\u4f4d\u7f6e",
      A: "\u5f37\u3044\u6b6a\u307f", B: "\u5f31\u3044\u6b6a\u307f", match: "\u5408\u308f\u305b\u308b", reset: "\u30ea\u30bb\u30c3\u30c8",
      k1: "k\u2081", k2: "k\u2082", s: "\u8272\u306e\u500d\u7387", lens: "\u30ec\u30f3\u30ba",
      ring: "\u4e38\uff1a\u672c\u6765 {a}\u00b0\u3001\u898b\u3048\u308b\u4f4d\u7f6e {b}\u00b0", max: "\u6700\u5927\u8aa4\u5dee\uff1a{e}\u00b0 = {p} \u753b\u7d20", fringe: "\u8d64\u3068\u9752\u306e\u6700\u5927\u305a\u308c\uff1a{f}\u2032 = {q} \u753b\u7d20",
      pin: "\u307e\u3060\u7cf8\u5dfb\u304d\u578b", bar: "\u88dc\u6b63\u3057\u3059\u304e\uff1a\u6a3d\u578b", col: "\u76f4\u7dda\u3060\u304c\u8272\u305a\u308c\u3042\u308a", ok: "\u4e00\u81f4\uff1a\u76f4\u7dda\u3067\u8272\u305a\u308c\u306a\u3057",
      cl: "\u30ec\u30f3\u30ba", cp: "\u6b6a\u307f\u88dc\u6b63", ax: "\u30c7\u30a3\u30b9\u30d7\u30ec\u30a4\u4e0a\u306e r", ay: "tan \u03b8",
      hint: "\u56f3\u3092\u30bf\u30c3\u30d7\u3059\u308b\u3068\u4e38\u304c\u79fb\u308a\u307e\u3059\u3002\u30b0\u30e9\u30d5\u306f\u305d\u306e\u683c\u5b50\u70b9\u306e\u7d4c\u8def\u3092\u793a\u3057\u307e\u3059\uff1a\u672c\u6765\u306e\u65b9\u5411 \u2192 \u30c7\u30a3\u30b9\u30d7\u30ec\u30a4\u4e0a\u306e\u534a\u5f84 r \u2192 \u898b\u3048\u308b\u65b9\u5411\u3002\u753b\u7d20\u6570\u306f 1 \u5ea6\u3042\u305f\u308a 25 \u753b\u7d20\u3067\u8a08\u7b97\u3002"
    }
  };
  var LENS = { A: { k1: 0.22, k2: 0.24, c: 0.010 }, B: { k1: 0.10, k2: 0.06, c: 0.005 } };
  var DEF = { lens: "A", k1: 0.12, k2: 0.06, s: 0, g: [0.75, -0.5] };
  var STEP = 0.25, PPD = 25, DEG = 180 / Math.PI;
  var COL = { lens: "#1f77b4", pre: "#c46200", ring: "#ffb02e", head: "#7b4fb0", ok: "#2a8a3e" };
  var CH = [["#eb0000", "#170000", -1], ["#00e600", "#001d00", 0], ["#0a0aff", "#000032", 1]];   // line, cell, sign of the scale

  function poly(k1, k2, r) { var q = r * r; return r * (1 + k1 * q + k2 * q * q); }
  function inverse(k1, k2, v) {                               // r >= 0 with poly(r) = v
    var r = v, n, q, f;
    for (n = 0; n < 40; n++) {
      q = r * r; f = r * (1 + k1 * q + k2 * q * q) - v;
      r -= f / (1 + 3 * k1 * q + 5 * k2 * q * q);
      if (Math.abs(f) < 1e-12) break;
    }
    return r;
  }
  function el(tag, css, parent, text) {
    var e = document.createElement(tag);
    if (css) e.style.cssText = css;
    if (text) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }

  function setup(root) {
    var T = TXT[root.dataset.lang] || TXT.en, S = {}, L;
    root.innerHTML = "";
    root.style.background = "#fbfbfd"; root.style.color = "#222"; root.style.fontSize = "13px"; root.style.lineHeight = "1.4";
    root.style.fontFamily = "system-ui, -apple-system, Segoe UI, Roboto, sans-serif";
    var box = el("div", "padding:8px 8px 10px;font-variant-numeric:tabular-nums", root);
    el("div", "font-weight:600;margin:0 2px 6px", box, T.tip);

    // ---------- buttons ----------
    var bar = el("div", "display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px", box), lb = {};
    function button(text, fn) {
      var b = el("button", "font:inherit;padding:5px 9px;border:1px solid #b9b9c4;border-radius:6px;background:#fff;color:#222;cursor:pointer;touch-action:manipulation", bar, text);
      b.type = "button"; b.addEventListener("click", fn);
      return b;
    }
    ["A", "B"].forEach(function (q) { lb[q] = button(T[q], function () { stop(); S.lens = q; sync(); }); });
    button(T.match, function () { glide({ k1: LENS[S.lens].k1, k2: LENS[S.lens].k2, s: LENS[S.lens].c }); });
    button(T.reset, function () { stop(); start(); sync(); });

    // ---------- pictures, sliders, chart ----------
    var grid = el("div", "display:grid;gap:8px 10px", box), C = {};
    function tile(key, title, touch) {
      var d = el("div", "min-width:0", grid);
      el("div", "font-weight:600;font-size:12.5px;line-height:1.25;margin:0 0 3px 2px", d, title);
      var c = el("canvas", "display:block;width:100%;border-radius:4px;user-select:none;-webkit-user-select:none;touch-action:" + (touch ? "pan-y;cursor:pointer" : "auto"), d);
      c.setAttribute("role", "img"); c.setAttribute("aria-label", title);
      C[key] = { box: d, cv: c, g: c.getContext("2d"), w: 0, h: 0 };
      if (touch) pick(key, c);
    }
    tile("1", T.t1, true); tile("2", T.t2, true); tile("3", T.t3, true); tile("z", T.tz, false);
    var ctl = el("div", "min-width:0;display:flex;flex-direction:column;gap:2px", grid), inp = {};
    tile("p", T.tp, false);
    var leg = C.p.box.firstChild; leg.textContent = "";
    [[T.cl, "solid " + COL.lens], [T.cp, "dashed " + COL.pre]].forEach(function (e) {
      var q = el("span", "margin-right:14px;white-space:nowrap", leg);
      el("span", "display:inline-block;width:22px;height:0;border-top:3px " + e[1] + ";vertical-align:middle;margin-right:5px", q);
      q.appendChild(document.createTextNode(e[0]));
    });
    var stat = el("div", "font-weight:600;text-align:center;border-radius:6px;padding:4px 6px;margin-bottom:5px", ctl);
    function slider(key, max, step, unit, digits, ofLens) {
      var l = el("label", "display:block;margin:0", ctl), r = el("div", "display:flex;gap:6px;align-items:baseline;white-space:nowrap", l);
      el("span", "", r, T[key]);
      var v = el("b", "font-weight:600", r), o = el("span", "margin-left:auto;font-size:12px;color:" + COL.lens, r);
      var i = el("input", "display:block;width:100%;height:24px;margin:0;accent-color:" + COL.pre + ";touch-action:pan-y", l);
      i.type = "range"; i.min = 0; i.max = max * unit; i.step = step * unit;
      i.addEventListener("input", function () { stop(); S[key] = parseFloat(i.value) / unit; sync(); });
      var saved = null;                                       // a swipe on a slider that becomes a page scroll changes nothing
      i.addEventListener("pointerdown", function () { stop(); saved = S[key]; });
      i.addEventListener("pointerup", function () { saved = null; });
      i.addEventListener("pointercancel", function () { if (saved !== null) { S[key] = saved; saved = null; sync(); } });
      inp[key] = function () {
        i.value = S[key] * unit; v.textContent = (S[key] * unit).toFixed(digits) + (unit > 1 ? "%" : "");
        o.textContent = T.lens + " " + (L[ofLens] * unit).toFixed(digits) + (unit > 1 ? "%" : "");
      };
    }
    slider("k1", 0.4, 0.01, 1, 2, "k1"); slider("k2", 0.4, 0.01, 1, 2, "k2"); slider("s", 0.02, 0.001, 100, 1, "c");
    var i1 = el("div", "margin-top:4px", ctl), i2 = el("div", "", ctl), i3 = el("div", "", ctl);
    el("div", "margin:8px 2px 0;font-size:12px;color:#666", box, T.hint);

    // ---------- the radial maps; sg is -1, 0, 1 for red, green, blue ----------
    function lensMap(r, sg) { return (1 + sg * L.c) * poly(L.k1, L.k2, r); }                 // display radius -> seen tangent
    function toDisplay(v, sg) { return inverse(S.k1, S.k2, v / (1 + sg * S.s)); }            // content tangent -> display radius
    function seen(v, sg) { return lensMap(toDisplay(v, sg), sg); }
    var MAP = { "1": function (v, sg) { return lensMap(v, sg); }, "2": toDisplay, "3": seen };
    function measure() {                                      // largest errors over the part of the display that the lens shows
      var e = 0, f = 0, sgn = 0, n, r, v, d;
      for (n = 1; n <= 200; n++) {
        r = n / 200; v = poly(S.k1, S.k2, r);
        d = (Math.atan(lensMap(r, 0)) - Math.atan(v)) * DEG;
        if (Math.abs(d) > e) { e = Math.abs(d); sgn = d; }
        f = Math.max(f, Math.abs(Math.atan(seen(v, 1)) - Math.atan(seen(v, -1))) * DEG * 60);
      }
      return { err: e, sign: sgn, fringe: f };
    }

    // ---------- drawing ----------
    function fit(c, ratio) {
      var w = c.cv.clientWidth, dpr = Math.min(3, window.devicePixelRatio || 1), h = Math.round(w * ratio);
      var pw = Math.round(w * dpr), ph = Math.round(h * dpr);
      if (c.cv.width !== pw || c.cv.height !== ph) { c.cv.width = pw; c.cv.height = ph; c.cv.style.height = h + "px"; }
      c.w = w; c.h = h; c.g.setTransform(dpr, 0, 0, dpr, 0, 0); c.g.clearRect(0, 0, w, h);
      return w > 0;
    }
    function table(map, sg, last) {                           // map(r) / r at radius r, linear between 600 samples
      var n = 600, k = new Float64Array(n + 2), i;
      for (i = 1; i < n + 2; i++) k[i] = map(i * last / n, sg) * n / (i * last);
      k[0] = k[1];
      return function (r) { var t = r / last * n, i = t | 0; return k[i] + (t - i) * (k[i + 1] - k[i]); };
    }
    // the grid of the content plane out to `reach`, radially mapped by map(v, channel); X goes to canvas pixels.
    // Lines that start outside `rim` are left out: only a sliver of one colour would remain of them.
    function drawGrid(g, map, X, lw, reach, rim) {
      var N = 2 * Math.ceil(reach / STEP / 2), M = 6 * N, end = N * STEP, i, j, d, a, b, k;
      g.save(); g.globalCompositeOperation = "lighter"; g.lineJoin = "round";
      CH.forEach(function (ch) {
        var f = table(map, ch[2], end * 1.42);
        function to(d, a, b, first) { k = f(Math.hypot(a, b)); if (first) g.moveTo(X(k * (d ? b : a)), X(k * (d ? a : b))); else g.lineTo(X(k * (d ? b : a)), X(k * (d ? a : b))); }
        g.beginPath();                                        // every other column and row; the even-odd rule makes a checkerboard
        for (d = 0; d < 2; d++) for (i = -N; i < N; i += 2) {
          for (j = -M; j <= M; j++) to(d, i * STEP, j * end / M, j === -M);
          for (j = M; j >= -M; j--) to(d, (i + 1) * STEP, j * end / M, false);
          g.closePath();
        }
        g.fillStyle = ch[1]; g.fill("evenodd");
        g.beginPath();
        for (d = 0; d < 2; d++) for (i = -N; i <= N; i++) {
          if (map(Math.abs(i * STEP), 0) > rim - 0.02) continue;
          for (j = -M; j <= M; j++) to(d, i * STEP, j * end / M, j === -M);
        }
        g.strokeStyle = ch[0]; g.lineWidth = lw; g.stroke();
      });
      g.restore();
    }
    function scaled(m) { var r = Math.hypot(S.g[0], S.g[1]), k = r ? m(r) / r : 1; return [k * S.g[0], k * S.g[1]]; }
    function ring(g, x, y, r) {
      g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.strokeStyle = "rgba(0,0,0,0.55)"; g.lineWidth = 4; g.stroke();
      g.strokeStyle = COL.ring; g.lineWidth = 2; g.stroke();
    }
    function scaleOf(key) { return C[key].w / 2 / (key === "2" ? 1.03 : poly(L.k1, L.k2, 1) * 1.02); }   // canvas px per unit
    function drawPicture(key) {
      var c = C[key], g = c.g;
      if (!fit(c, 1)) return;
      var sc = scaleOf(key), m = c.w / 2, R = (key === "2" ? 1 : poly(L.k1, L.k2, 1)) * sc, r = Math.max(6, c.w * 0.035);
      function X(x) { return m + x * sc; }
      g.save();
      g.beginPath();
      if (key === "2") g.rect(m - sc, m - sc, 2 * sc, 2 * sc); else g.arc(m, m, R, 0, 2 * Math.PI);
      g.fillStyle = "#0d0f16"; g.fill(); g.clip();
      // content range: the display square (2), the part of the content inside the lens circle (1, 3)
      drawGrid(g, MAP[key], X, c.w < 200 ? 1.2 : 1.5, key === "1" ? 1 : key === "2" ? poly(S.k1, S.k2, 1.46) / 1.4 : 1.03 * poly(S.k1, S.k2, 1), key === "2" ? 9 : R / sc);
      if (key === "2") {                                      // outside the circle the lens shows nothing
        g.beginPath(); g.rect(0, 0, c.w, c.w); g.arc(m, m, R, 0, 2 * Math.PI); g.fillStyle = "rgba(251,251,253,0.74)"; g.fill("evenodd");
        g.beginPath(); g.arc(m, m, R - 0.5, 0, 2 * Math.PI); g.setLineDash([5, 4]); g.strokeStyle = "#c9ccd8"; g.lineWidth = 1; g.stroke(); g.setLineDash([]);
      }
      g.restore();
      var p = scaled(function (v) { return MAP[key](v, 0); });
      if (Math.hypot(p[0], p[1]) * sc <= R + 1) ring(g, X(p[0]), X(p[1]), r);
    }
    function drawZoom() {
      var c = C.z, g = c.g;
      if (!fit(c, 1)) return;
      var p = scaled(function (v) { return seen(v, 0); }), dx = p[0] - S.g[0], dy = p[1] - S.g[1];
      var h = Math.max(0.06, 1.35 * Math.max(Math.abs(dx), Math.abs(dy))), sc = c.w / 2 / h, m = c.w / 2;
      function X(x) { return m + (x - S.g[0]) * sc; }
      function Y(y) { return m + (y - S.g[1]) * sc; }
      g.save(); g.beginPath(); g.rect(0, 0, c.w, c.w); g.fillStyle = "#0d0f16"; g.fill(); g.clip();
      // the lines around the point; the seen picture shrinks the content at most 3 times, so 6 h reaches the window edge
      var far = Math.min(24, Math.ceil(6 * h / STEP));
      g.globalCompositeOperation = "lighter";
      CH.forEach(function (ch) {
        g.beginPath();
        for (var d = 0; d < 2; d++) for (var i = -far; i <= far; i++) for (var j = -60; j <= 60; j++) {
          var a = S.g[d] + i * STEP, b = S.g[1 - d] + j / 60 * 6 * h, x = d ? b : a, y = d ? a : b, r = Math.hypot(x, y);
          var k = r > 1e-9 ? seen(r, ch[2]) / r : 1;
          if (j === -60) g.moveTo(X(k * x), Y(k * y)); else g.lineTo(X(k * x), Y(k * y));
        }
        g.strokeStyle = ch[0]; g.lineWidth = 3; g.stroke();
      });
      g.globalCompositeOperation = "source-over";
      g.setLineDash([5, 5]); g.strokeStyle = "rgba(255,255,255,0.75)"; g.lineWidth = 1.2;
      g.beginPath(); g.moveTo(m, 0); g.lineTo(m, c.w); g.moveTo(0, m); g.lineTo(c.w, m); g.stroke(); g.setLineDash([]);
      var px = X(p[0]), py = Y(p[1]), len = Math.hypot(px - m, py - m);
      if (len > 14) {                                         // error arrow: from where it should be to where it is seen
        var ux = (px - m) / len, uy = (py - m) / len;
        g.strokeStyle = g.fillStyle = COL.ring; g.lineWidth = 2.5;
        g.beginPath(); g.moveTo(m, m); g.lineTo(px - 9 * ux, py - 9 * uy); g.stroke();
        g.beginPath(); g.moveTo(px, py); g.lineTo(px - 11 * ux + 5 * uy, py - 11 * uy - 5 * ux); g.lineTo(px - 11 * ux - 5 * uy, py - 11 * uy + 5 * ux); g.closePath(); g.fill();
      }
      g.font = "600 12px system-ui, sans-serif"; g.textBaseline = "bottom";
      var t = "\u00d7" + (sc / scaleOf("3")).toFixed(0), tw = g.measureText(t).width;
      g.fillStyle = "rgba(13,15,22,0.8)"; g.fillRect(4, c.w - 21, tw + 8, 17); g.fillStyle = "#fff"; g.fillText(t, 8, c.w - 5);
      g.restore();
    }
    function drawChart(ratio) {
      var c = C.p, g = c.g;
      if (!fit(c, ratio)) return;
      var x0 = 34, x1 = c.w - 8, y0 = c.h - 32, y1 = 8, top = 1.85, n, r;
      function X(v) { return x0 + v / 1.05 * (x1 - x0); }
      function Y(v) { return y0 - v / top * (y0 - y1); }
      g.fillStyle = "#fff"; g.fillRect(0, 0, c.w, c.h);
      g.font = "11px system-ui, sans-serif"; g.lineWidth = 1; g.strokeStyle = "#e6e6ec"; g.fillStyle = "#666";
      g.textAlign = "right"; g.textBaseline = "middle";
      [0, 0.5, 1, 1.5].forEach(function (v) { g.beginPath(); g.moveTo(x0, Y(v)); g.lineTo(x1, Y(v)); g.stroke(); g.fillText(v.toFixed(1), x0 - 4, Y(v)); });
      g.textAlign = "center"; g.textBaseline = "top";
      [0, 0.5, 1].forEach(function (v) { g.beginPath(); g.moveTo(X(v), y0); g.lineTo(X(v), y1); g.stroke(); g.fillText(v.toFixed(1), X(v), y0 + 3); });
      g.fillText(T.ax, (x0 + x1) / 2, y0 + 16);
      g.textAlign = "left"; g.fillText(T.ay, 5, 5);
      function curve(f, col, w, dash) {
        g.beginPath();
        for (n = 0; n <= 60; n++) { r = n / 60; if (n) g.lineTo(X(r), Y(f(r))); else g.moveTo(X(r), Y(f(r))); }
        g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash); g.stroke(); g.setLineDash([]);
      }
      g.save(); g.beginPath(); g.rect(x0, y1 - 4, x1 - x0, y0 - y1 + 4); g.clip();
      curve(function (r) { return r; }, "#b5b5bf", 1.3, [2, 3]);
      curve(function (r) { return lensMap(r, 0); }, COL.lens, 2.4, []);
      curve(function (r) { return poly(S.k1, S.k2, r); }, COL.pre, 2.4, [6, 4]);
      g.restore();
      // the ringed point: content direction -> pre-warp curve -> display radius -> lens curve -> seen direction
      var v = Math.hypot(S.g[0], S.g[1]), q = toDisplay(v, 0), w = lensMap(q, 0);
      g.lineWidth = 1.6; g.strokeStyle = COL.pre; g.beginPath(); g.moveTo(X(0), Y(v)); g.lineTo(X(q), Y(v)); g.stroke();
      g.strokeStyle = "#444"; g.beginPath(); g.moveTo(X(q), y0); g.lineTo(X(q), Y(Math.max(v, w))); g.stroke();
      g.strokeStyle = COL.lens; g.beginPath(); g.moveTo(X(q), Y(w)); g.lineTo(X(0), Y(w)); g.stroke();
      function dot(x, y, col) { g.beginPath(); g.arc(x, y, 4, 0, 2 * Math.PI); g.fillStyle = col; g.fill(); }
      dot(X(q), Y(v), COL.pre); dot(X(q), Y(w), COL.lens); dot(X(q), y0, "#444");
      g.fillStyle = COL.lens; g.beginPath(); g.moveTo(X(0), Y(w)); g.lineTo(X(0) + 8, Y(w) - 4); g.lineTo(X(0) + 8, Y(w) + 4); g.closePath(); g.fill();
      if (Math.min(v, w) > 0.4) {                             // names of the two levels, on the outer sides of the lines
        g.font = "600 12px system-ui, sans-serif"; g.textAlign = "left";
        [[T.want, v, w, COL.pre], [T.got, w, v, COL.lens]].forEach(function (e, i) {
          var up = e[1] === e[2] ? i : e[1] > e[2];
          g.textBaseline = up ? "bottom" : "top"; g.fillStyle = e[3]; g.fillText(e[0], X(0) + 12, Y(e[1]) + (up ? -2 : 4));
        });
      }
    }
    function fill(t, o) { return t.replace(/\{(\w)\}/g, function (m, q) { return o[q]; }); }

    var lastW = -1, wide = false, raf = 0;
    function draw() {
      raf = 0;
      var w = root.clientWidth;
      if (!w) return;
      if (w !== lastW) {
        lastW = w; wide = w >= 560;
        grid.style.gridTemplateColumns = wide ? "repeat(3,minmax(0,1fr))" : "repeat(2,minmax(0,1fr))";
        ctl.style.gridColumn = C.p.box.style.gridColumn = wide ? "auto" : "1 / span 2";
      }
      ["1", "2", "3"].forEach(drawPicture); drawZoom(); drawChart(wide ? 1 : 0.5);
      var m = measure(), v = Math.hypot(S.g[0], S.g[1]);
      i1.textContent = fill(T.ring, { a: (Math.atan(v) * DEG).toFixed(1), b: (Math.atan(seen(v, 0)) * DEG).toFixed(1) });
      i2.textContent = fill(T.max, { e: m.err.toFixed(1), p: Math.round(m.err * PPD) });
      i3.textContent = fill(T.fringe, { f: m.fringe.toFixed(0), q: (m.fringe / 60 * PPD).toFixed(0) });
      var good = m.err < 0.02, k = !good ? (m.sign > 0 ? "pin" : "bar") : m.fringe > 0.5 ? "col" : "ok";
      stat.textContent = T[k];
      stat.style.background = k === "ok" ? "#dcf2e0" : "#fdeccf"; stat.style.color = k === "ok" ? "#1d6b2e" : "#7a4a00";
    }
    function ask() { if (!raf) raf = requestAnimationFrame(draw); }
    function sync() {
      L = LENS[S.lens];
      for (var q in inp) inp[q]();
      ["A", "B"].forEach(function (n) { var on = S.lens === n; lb[n].style.background = on ? COL.lens : "#fff"; lb[n].style.color = on ? "#fff" : "#222"; lb[n].style.borderColor = on ? COL.lens : "#b9b9c4"; lb[n].setAttribute("aria-pressed", on); });
      ask();
    }

    // ---------- the matching glide ----------
    var anim = 0;
    function stop() { cancelAnimationFrame(anim); anim = 0; }
    function glide(to) {
      stop();
      var from = { k1: S.k1, k2: S.k2, s: S.s }, t0 = 0, still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      function step(ts) {
        if (!t0) t0 = ts;
        var u = still ? 1 : Math.min(1, (ts - t0) / 900), e = u * u * (3 - 2 * u);
        for (var q in to) S[q] = u < 1 ? from[q] + e * (to[q] - from[q]) : to[q];
        sync();
        anim = u < 1 ? requestAnimationFrame(step) : 0;
      }
      anim = requestAnimationFrame(step);
    }

    // ---------- choosing a grid point: tap, or drag sideways; vertical swipes scroll the page ----------
    function pick(key, c) {
      var down = null;
      function at(e) {
        var b = c.getBoundingClientRect(), sc = scaleOf(key), x = (e.clientX - b.left - b.width / 2) / sc, y = (e.clientY - b.top - b.height / 2) / sc;
        var r = Math.hypot(x, y), p = key === "2" ? r : inverse(L.k1, L.k2, r), v = key === "1" ? p : poly(S.k1, S.k2, p), k = r > 1e-9 ? v / r : 1;
        // nearest grid point that is still inside the round view
        var best = null, bd = 1e9, i, j, d;
        for (i = -9; i <= 9; i++) for (j = -9; j <= 9; j++) {
          d = Math.hypot(i * STEP - k * x, j * STEP - k * y);
          if (d < bd && (key === "1" ? Math.hypot(i, j) * STEP : toDisplay(Math.hypot(i, j) * STEP, 0)) <= 0.99) { bd = d; best = [i * STEP, j * STEP]; }
        }
        if (best) { S.g = best; ask(); }
      }
      c.addEventListener("pointerdown", function (e) { if (e.button) return; down = { id: e.pointerId, g: S.g }; c.setPointerCapture(e.pointerId); if (e.pointerType === "mouse") at(e); });
      c.addEventListener("pointermove", function (e) { if (down && e.pointerId === down.id) at(e); });
      c.addEventListener("pointerup", function (e) { if (down && e.pointerId === down.id) { at(e); down = null; } });
      c.addEventListener("pointercancel", function (e) { if (down && e.pointerId === down.id) { S.g = down.g; down = null; ask(); } });
    }

    function start() { S.lens = DEF.lens; S.k1 = DEF.k1; S.k2 = DEF.k2; S.s = DEF.s; S.g = DEF.g.slice(); }
    start(); sync();
    if (window.ResizeObserver) new ResizeObserver(function () { if (root.clientWidth !== lastW) ask(); }).observe(root); else window.addEventListener("resize", ask);
    draw();
  }

  function init() { document.querySelectorAll('[data-widget="' + NAME + '"]').forEach(setup); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
