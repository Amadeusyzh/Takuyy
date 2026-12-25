/* CEM planner: model-predictive control of a pendulum (world-models post 07).
   Pendulum with the constants of Gymnasium's Pendulum-v1: m = l = 1, g = 10, dt = 0.05 s, |u| <= 2 N m, |w| <= 8 rad/s.
   th is the angle from upright (positive to the right), w its velocity. One step:
     w' = clip(w + dt (15 sin th + 3 u)),   th' = th + dt w'        with 15 = 3 g / (2 l) and 3 = 3 / (m l^2).
   The motor holds the rod only where 15 |sin th| <= 6, within 23.6 degrees of hanging or upright, so it has to swing.
   At every real step the planner looks for a torque sequence u_1..u_H with the cross-entropy method:
     start with the plan of the last step shifted by one (last torque 0) as the mean and with standard deviation 1.5;
     repeat I times: draw N sequences from this Gaussian (clipped to +-2), roll each one out in the planner's model,
     sum the costs th^2 + 0.1 w^2 + 0.001 u^2 of the imagined states, keep the best tenth (the elites),
     set the mean and the standard deviation of every u_k to those of the elites.
   Only the first torque of the last mean is applied to the real rod; then the search starts again from the new state.
   The defaults (H = 25, N = 100, I = 4) are those of the function cem in bin/figures/world-models/tinywm.py.
   Planner's model: the same equations with the motor term multiplied by a factor f; f = 1 is the exact model.
     With f >= 2.5 the model could lift the rod slowly (6 f >= 15). With f > 1.81 it believes that one push from rest
     goes over the top: work 2 f a against potential energy 5 (1 - cos a) for the angle a from hanging, and
     2.5 max (1 - cos a) / a = 1.81. The real rod then only swings about 23.6 degrees, where gravity balances the motor.
   Pictures: in the round one an imagined state at time t ahead is drawn in the direction of the rod, at a distance from
   the tip circle that grows with t (one ring per 0.5 s). "Upright" means within 0.2 rad of the top for 0.5 s;
   the readout gives the moment when this began.
   sin is a polynomial (error below 1e-9) and the normal deviates come from a rounded table, so that the default run is
   the same in every browser. Played at half speed. */
(function () {
  "use strict";
  var NAME = "world-models-cem-planner";
  var TXT = {
    en: {
      tip: "Press Play: the planner swings the rod up. You can also drag the rod to another start position.",
      play: "Play", pause: "Pause", step: "Step", push: "Push", again: "Restart", reset: "defaults",
      hor: "horizon", horV: "{n} steps, {t} s", num: "plans per iteration", its: "iterations", mot: "motor in the model",
      work: "{H}\u00d7{N}\u00d7{I} = {n} model steps / real step",
      lSam: "sampled plans", lEli: "best 10% (elites)", lPlan: "plan: mean of the elites", lNow: "torque applied now", lFar: "beyond the horizon",
      lHold: "here the motor can hold the rod", lTrue: "the same torques on the real rod",
      height: "height of the tip (thin: earlier plans)", torque: "torque in N\u00b7m (orange: spread of the elites)", now: "now", goal: "goal",
      say0: "Each thin line is one imagined future. It starts at the tip of the rod and moves out one ring per 0.5 s.",
      sayW: "The model's motor is {f} times the real one. Compare the purple plan with the dashed line.",
      sayI: "Iteration {i} of {I}: {N} sampled plans (grey). The best {K} (orange) give the next mean and spread.",
      sayE: "Iteration {i} of {I}: the plan is ready. Only its first torque, {u} N\u00b7m, is applied for 0.05 s. Then the search starts again.",
      time: "time (half speed)", angle: "from upright", up: "upright after", no: "not yet", sec: " s", start: "start angle"
    },
    zh: {
      tip: "\u70b9\u51fb\u201c\u64ad\u653e\u201d\uff0c\u89c4\u5212\u5668\u4f1a\u628a\u6446\u6746\u7529\u5230\u76f4\u7acb\u3002\u4e5f\u53ef\u4ee5\u62d6\u52a8\u6446\u6746\uff0c\u6362\u4e00\u4e2a\u8d77\u59cb\u4f4d\u7f6e\u3002",
      play: "\u64ad\u653e", pause: "\u6682\u505c", step: "\u5355\u6b65", push: "\u63a8\u4e00\u4e0b", again: "\u91cd\u6765", reset: "\u9ed8\u8ba4\u503c",
      hor: "\u89c4\u5212\u89c6\u91ce", horV: "{n} \u6b65\uff0c{t} \u79d2", num: "\u6bcf\u8f6e\u5019\u9009\u8ba1\u5212", its: "\u8fed\u4ee3\u8f6e\u6570", mot: "\u6a21\u578b\u91cc\u7684\u7535\u673a",
      work: "\u6bcf\u4e2a\u771f\u5b9e\u6b65\u60f3\u8c61 {H}\u00d7{N}\u00d7{I} = {n} \u6b65",
      lSam: "\u91c7\u6837\u7684\u8ba1\u5212", lEli: "\u6700\u597d\u7684 10%\uff08\u7cbe\u82f1\uff09", lPlan: "\u8ba1\u5212\uff1a\u7cbe\u82f1\u7684\u5747\u503c", lNow: "\u5f53\u524d\u65bd\u52a0\u7684\u529b\u77e9", lFar: "\u89c4\u5212\u89c6\u91ce\u4e4b\u5916",
      lHold: "\u7535\u673a\u5728\u8fd9\u91cc\u6491\u5f97\u4f4f\u6446\u6746", lTrue: "\u540c\u6837\u7684\u529b\u77e9\u7528\u5728\u771f\u5b9e\u6446\u6746\u4e0a",
      height: "\u672b\u7aef\u9ad8\u5ea6\uff08\u7ec6\u7ebf\uff1a\u4e4b\u524d\u7684\u8ba1\u5212\u6240\u9884\u671f\u7684\uff09", torque: "\u529b\u77e9\uff0cN\u00b7m\uff08\u6a59\u8272\uff1a\u7cbe\u82f1\u7684\u79bb\u6563\u8303\u56f4\uff09", now: "\u73b0\u5728", goal: "\u76ee\u6807",
      say0: "\u6bcf\u6761\u7ec6\u7ebf\u662f\u4e00\u4e2a\u60f3\u8c61\u4e2d\u7684\u672a\u6765\uff1a\u4ece\u6446\u6746\u672b\u7aef\u51fa\u53d1\uff0c\u6bcf\u5411\u5916\u4e00\u5708\u8868\u793a\u518d\u8fc7 0.5 \u79d2\u3002",
      sayW: "\u6a21\u578b\u91cc\u7684\u7535\u673a\u529b\u77e9\u662f\u771f\u5b9e\u503c\u7684 {f} \u500d\u3002\u8bf7\u6bd4\u8f83\u7d2b\u8272\u8ba1\u5212\u548c\u9ed1\u8272\u865a\u7ebf\u3002",
      sayI: "\u7b2c {i}/{I} \u8f6e\uff1a\u7070\u8272\u662f\u91c7\u6837\u7684 {N} \u4e2a\u8ba1\u5212\uff0c\u6a59\u8272\u662f\u6700\u597d\u7684 {K} \u4e2a\uff0c\u7531\u5b83\u4eec\u7b97\u51fa\u4e0b\u4e00\u8f6e\u7684\u5747\u503c\u548c\u6807\u51c6\u5dee\u3002",
      sayE: "\u7b2c {i}/{I} \u8f6e\uff1a\u8ba1\u5212\u5df2\u5b9a\u3002\u53ea\u6267\u884c\u5b83\u7684\u7b2c\u4e00\u4e2a\u529b\u77e9 {u} N\u00b7m\uff0c\u6301\u7eed 0.05 \u79d2\uff0c\u7136\u540e\u91cd\u65b0\u641c\u7d22\u3002",
      time: "\u65f6\u95f4\uff08\u534a\u901f\uff09", angle: "\u4e0e\u76f4\u7acb\u7684\u5939\u89d2", up: "\u76f4\u7acb\u7528\u65f6", no: "\u5c1a\u672a\u76f4\u7acb", sec: " \u79d2", start: "\u8d77\u59cb\u89d2\u5ea6"
    },
    ja: {
      tip: "\u300c\u518d\u751f\u300d\u3092\u62bc\u3059\u3068\u3001\u30d7\u30e9\u30f3\u30ca\u30fc\u304c\u68d2\u3092\u632f\u308a\u4e0a\u3052\u307e\u3059\u3002\u68d2\u3092\u30c9\u30e9\u30c3\u30b0\u3059\u308b\u3068\u958b\u59cb\u4f4d\u7f6e\u3092\u5909\u3048\u3089\u308c\u307e\u3059\u3002",
      play: "\u518d\u751f", pause: "\u505c\u6b62", step: "\u30b3\u30de\u9001\u308a", push: "\u68d2\u3092\u62bc\u3059", again: "\u6700\u521d\u304b\u3089", reset: "\u65e2\u5b9a\u5024",
      hor: "\u30db\u30e9\u30a4\u30ba\u30f3", horV: "{n}\uff08{t} \u79d2\uff09", num: "1 \u53cd\u5fa9\u306e\u5019\u88dc\u6570", its: "\u53cd\u5fa9\u56de\u6570", mot: "\u30e2\u30c7\u30eb\u5185\u306e\u30e2\u30fc\u30bf\u30fc",
      work: "\u6bce\u56de {H}\u00d7{N}\u00d7{I} = {n} \u30b9\u30c6\u30c3\u30d7\u3092\u60f3\u50cf",
      lSam: "\u30b5\u30f3\u30d7\u30eb\u3057\u305f\u8a08\u753b", lEli: "\u4e0a\u4f4d 10%\uff08\u30a8\u30ea\u30fc\u30c8\uff09", lPlan: "\u8a08\u753b\uff1a\u30a8\u30ea\u30fc\u30c8\u306e\u5e73\u5747", lNow: "\u3044\u307e\u52a0\u3048\u308b\u30c8\u30eb\u30af", lFar: "\u30db\u30e9\u30a4\u30ba\u30f3\u306e\u5916",
      lHold: "\u30e2\u30fc\u30bf\u30fc\u3067\u68d2\u3092\u652f\u3048\u3089\u308c\u308b\u7bc4\u56f2", lTrue: "\u540c\u3058\u30c8\u30eb\u30af\u3092\u5b9f\u7269\u306e\u68d2\u306b\u52a0\u3048\u305f\u7d50\u679c",
      height: "\u5148\u7aef\u306e\u9ad8\u3055\uff08\u7d30\u3044\u7dda\uff1a\u4ee5\u524d\u306e\u8a08\u753b\u306e\u4e88\u60f3\uff09", torque: "\u30c8\u30eb\u30af\u3001N\u00b7m\uff08\u6a59\u8272\uff1a\u30a8\u30ea\u30fc\u30c8\u306e\u3070\u3089\u3064\u304d\uff09", now: "\u73fe\u5728", goal: "\u76ee\u6a19",
      say0: "\u7d30\u3044\u7dda\u306e 1 \u672c\u304c 1 \u3064\u306e\u60f3\u50cf\u4e0a\u306e\u672a\u6765\u3067\u3059\u3002\u68d2\u306e\u5148\u7aef\u304b\u3089\u59cb\u307e\u308a\u3001\u8f2a 1 \u3064\u5206\u5916\u3078\u9032\u3080\u3054\u3068\u306b 0.5 \u79d2\u5148\u306b\u306a\u308a\u307e\u3059\u3002",
      sayW: "\u30e2\u30c7\u30eb\u5185\u306e\u30e2\u30fc\u30bf\u30fc\u306f\u5b9f\u7269\u306e {f} \u500d\u3067\u3059\u3002\u7d2b\u306e\u8a08\u753b\u3068\u9ed2\u3044\u7834\u7dda\u3092\u898b\u6bd4\u3079\u3066\u304f\u3060\u3055\u3044\u3002",
      sayI: "\u53cd\u5fa9 {i}/{I}\uff1a\u7070\u8272\u306f\u30b5\u30f3\u30d7\u30eb\u3057\u305f {N} \u500b\u306e\u8a08\u753b\u3067\u3059\u3002\u6a59\u8272\u306e\u4e0a\u4f4d {K} \u500b\u304b\u3089\u3001\u6b21\u306e\u5e73\u5747\u3068\u6a19\u6e96\u504f\u5dee\u3092\u6c42\u3081\u307e\u3059\u3002",
      sayE: "\u53cd\u5fa9 {i}/{I}\uff1a\u8a08\u753b\u304c\u6c7a\u307e\u308a\u307e\u3057\u305f\u3002\u6700\u521d\u306e\u30c8\u30eb\u30af {u} N\u00b7m \u3060\u3051\u3092 0.05 \u79d2\u9593\u52a0\u3048\u3001\u307e\u305f\u63a2\u7d22\u3057\u76f4\u3057\u307e\u3059\u3002",
      time: "\u6642\u9593\uff081/2 \u500d\u901f\uff09", angle: "\u76f4\u7acb\u304b\u3089\u306e\u89d2\u5ea6", up: "\u76f4\u7acb\u307e\u3067", no: "\u307e\u3060", sec: " \u79d2", start: "\u958b\u59cb\u89d2\u5ea6"
    }
  };
  var PI = Math.PI, DT = 0.05, GRAV = 15, MOTOR = 3, UMAX = 2, WMAX = 8, SD0 = 1.5;
  var DEF = { H: 25, N: 100, I: 4, f: 1 }, SEED = 1, PACE = 0.5, PUSH = 4;
  var COL = { rod: "#222222", plan: "#8a56b8", elite: "#f07800", hold: "#8cc4e8", goal: "#1f7d33", now: "#1f77b4", grid: "#d9d9e2", far: "#ededf2", text: "#5b5b66" };

  // ---------- pendulum and random numbers ----------
  function wave(th) {                                        // sin(th) for -pi <= th <= pi
    var x = th > PI / 2 ? PI - th : th < -PI / 2 ? -PI - th : th, y = x * x;
    return x * (1 + y * (-1 / 6 + y * (1 / 120 + y * (-1 / 5040 + y * (1 / 362880 + y * (-1 / 39916800 + y / 6227020800))))));
  }
  function turn(th) { return th > PI ? th - 2 * PI : th < -PI ? th + 2 * PI : th; }
  function clip(x, m) { return x > m ? m : x < -m ? -m : x; }
  function next(th, w, u, f) { w = clip(w + DT * (GRAV * wave(th) + MOTOR * f * u), WMAX); return [turn(th + DT * w), w]; }
  function random(a) {                                       // mulberry32: the value for the counter a
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return (t ^ (t >>> 14)) >>> 0;
  }
  var TICK = 0x6D2B79F5, Z = new Float64Array(16384);       // normal deviates in pairs z, -z
  (function () {
    for (var i = 0, a = 7; i < Z.length; i += 2) {
      a = (a + TICK) | 0; var p = (random(a) + 0.5) / 4294967296;
      a = (a + TICK) | 0; var q = random(a) / 4294967296;
      Z[i] = Math.round(1e6 * Math.sqrt(-2 * Math.log(p)) * Math.cos(2 * PI * q)) / 1e6; Z[i + 1] = -Z[i];
    }
  })();

  // ---------- the planner ----------
  // S: {th, w, mean, rng} at the start of a decision; P: {H, N, I, f}. Everything needed for drawing goes to `out`.
  function search(S, P, out) {
    var H = P.H, N = P.N, K = N / 10, a = S.rng, it, n, k, e, q;
    var g = DT * GRAV, b = DT * MOTOR * P.f, mean = [], sd = [], act = out.act, cost = out.cost, order = [];
    for (k = 0; k < H; k++) { mean[k] = k < S.mean.length ? S.mean[k] : 0; sd[k] = SD0; }
    out.K = K; out.H = H; out.N = N; out.I = P.I;
    for (it = 0; it < P.I; it++) {
      var R = out.its[it] || (out.its[it] = {}), size = N * (H + 1);
      if (!R.path || R.path.length < size) R.path = new Float32Array(size);
      R.m0 = mean.slice(); R.s0 = sd.slice();
      var path = R.path, p = 0, x, y, t, u, th, w, c;
      for (n = 0, q = 0; n < N; n++) {
        th = S.th; w = S.w; c = 0; path[p++] = th;
        for (k = 0; k < H; k++) {
          a = (a + TICK) | 0;                                // random(a) and next(th, w, u, f), written out for speed
          t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
          u = mean[k] + sd[k] * Z[(t ^ (t >>> 14)) >>> 18];
          if (u > UMAX) u = UMAX; else if (u < -UMAX) u = -UMAX;
          act[q++] = u;
          x = th > PI / 2 ? PI - th : th < -PI / 2 ? -PI - th : th; y = x * x;
          w += g * (x * (1 + y * (-1 / 6 + y * (1 / 120 + y * (-1 / 5040 + y * (1 / 362880 + y * (-1 / 39916800 + y / 6227020800))))))) + b * u;
          if (w > WMAX) w = WMAX; else if (w < -WMAX) w = -WMAX;
          th += DT * w; if (th > PI) th -= 2 * PI; else if (th < -PI) th += 2 * PI;
          c += th * th + 0.1 * w * w + 0.001 * u * u;
          path[p++] = th;
        }
        cost[n] = c; order[n] = n;
      }
      order.sort(function (i, j) { return cost[i] - cost[j] || i - j; });
      for (k = 0; k < H; k++) {
        for (e = 0, x = 0; e < K; e++) x += act[order[e] * H + k];
        x /= K;
        for (e = 0, y = 0; e < K; e++) { t = act[order[e] * H + k] - x; y += t * t; }
        mean[k] = x; sd[k] = Math.sqrt(y / K);
      }
      R.order = order.slice(); R.m1 = mean.slice(); R.s1 = sd.slice();
    }
    out.u = mean[0]; out.rng = a;
    out.keep = mean.slice(1).concat(0);
  }
  function follow(th, w, us, f) {                            // angles that the torques us produce with motor factor f
    var r = [th], s = [th, w];
    for (var k = 0; k < us.length; k++) { s = next(s[0], s[1], us[k], f); r.push(s[0]); }
    return r;
  }

  function el(tag, css, parent, text) {
    var e = document.createElement(tag);
    e.style.cssText = "color:inherit;" + (css || "");          // the site gives div and span the colour of its theme
    if (text) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function fill(t, o) { return t.replace(/\{(\w+)\}/g, function (m, q) { return o[q]; }); }
  function signed(x, n) { var t = Math.abs(x).toFixed(n); return (parseFloat(t) === 0 || x > 0 ? "" : "\u2212") + t; }

  function setup(root) {
    if (root.dataset.ready) return;
    root.dataset.ready = "1";
    var T = TXT[root.dataset.lang] || TXT.en, P = {}, k;
    root.innerHTML = "";
    root.style.background = "#fbfbfd"; root.style.color = "#222"; root.style.colorScheme = "light";
    root.style.fontFamily = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"; root.style.fontSize = "13px"; root.style.fontWeight = 400; root.style.lineHeight = "1.4";
    var box = el("div", "display:grid;gap:7px 12px;padding:9px 9px 10px;font-variant-numeric:tabular-nums", root);
    function area(name, css) { return el("div", "grid-area:" + name + ";min-width:0;" + (css || ""), box); }
    el("div", "font-weight:600", area("tip"), T.tip);

    // ---------- controls ----------
    var bar = area("bar", "display:flex;flex-wrap:wrap;gap:6px");
    function button(text, fn, css) {
      var b = el("button", "font:inherit;margin:0;padding:6px 11px;border:1px solid #b9b9c4;border-radius:6px;background:#fff;color:#222;cursor:pointer;touch-action:manipulation;" + (css || ""), bar, text);
      b.type = "button"; b.addEventListener("click", fn);
      return b;
    }
    var bPlay = button(T.play, function () { if (playing) pause(); else start(); }, "min-width:5.6em;font-weight:600");
    button(T.step, stepOne); button(T.push, push); button(T.again, function () { restart(from, 0); start(); });
    var sl = area("sl", "display:grid;gap:4px 16px"), show = {};
    function slider(key, label, min, max, step, text) {
      var l = el("label", "display:block;min-width:0;margin:0;font-weight:400", sl), r = el("div", "display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;line-height:1.3", l);
      el("span", "", r, label);
      var o = el("b", "font-weight:600;white-space:nowrap", r);
      var i = el("input", "display:block;width:100%;height:26px;margin:0;padding:0;accent-color:" + COL.plan + ";touch-action:pan-y", l), saved = null;
      i.type = "range"; i.min = min; i.max = max; i.step = step;
      function set(v) { P[key] = v; o.textContent = text(v); changed(); }
      i.addEventListener("input", function () { set(parseFloat(i.value)); });
      // a page scroll that starts on the slider must not change it
      i.addEventListener("pointerdown", function () { saved = P[key]; });
      i.addEventListener("pointerup", function () { saved = null; });
      i.addEventListener("pointercancel", function () { if (saved !== null) { i.value = saved; set(saved); saved = null; } });
      show[key] = function () { i.value = P[key]; o.textContent = text(P[key]); };
    }
    slider("H", T.hor, 4, 40, 1, function (v) { return fill(T.horV, { n: v, t: (v * DT).toFixed(2) }); });
    slider("N", T.num, 20, 500, 10, String);
    slider("I", T.its, 1, 8, 1, String);
    slider("f", T.mot, 0.25, 3, 0.25, function (v) { return "\u00d7" + v; });
    var sum = area("sum", "display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 12px;margin-top:-4px;color:" + COL.text), work = el("span", "", sum);
    var bDef = el("button", "font:inherit;margin:0;padding:2px 0;border:0;background:none;color:" + COL.plan + ";text-decoration:underline;cursor:pointer;touch-action:manipulation", sum, T.reset);
    bDef.type = "button"; bDef.addEventListener("click", function () { for (var q in DEF) P[q] = DEF[q]; sync(); pause(); from = PI; restart(PI, 0); });
    function sync() { for (var q in show) show[q](); }

    // ---------- pictures, status line, numbers, legend ----------
    var aA = area("a", "position:relative"), aB = area("b", "display:flex;flex-direction:column;gap:6px"), D = {};
    function canvas(name, parent, label, css) {
      var c = el("canvas", "display:block;width:100%;background:#fff;border-radius:5px;touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;" + (css || ""), parent);
      c.setAttribute("role", "img"); c.setAttribute("aria-label", label);
      D[name] = { cv: c, g: c.getContext("2d"), w: 0, h: 0 };
      return c;
    }
    var cvA = canvas("a", aA, T.tip); canvas("b", aB, T.height); canvas("c", aB, T.torque);
    var say = area("say", "min-height:2.8em"), cell = {};
    [["time", "left:7px;top:4px"], ["angle", "right:7px;top:4px;text-align:right"], ["up", "left:7px;bottom:5px"]].forEach(function (q) {
      var d = el("div", "position:absolute;pointer-events:none;line-height:1.2;" + q[1], aA);
      el("span", "display:block;font-size:11.5px;color:" + COL.text, d, T[q[0]]);
      cell[q[0]] = el("b", "display:block;font-size:14px;font-weight:600", d);
    });
    var leg = area("leg", "display:flex;flex-wrap:wrap;gap:3px 14px;font-size:12px;line-height:1.3;color:#444"), lTrue;
    [["height:0;border-top:2px solid #b4b4c0", T.lSam], ["height:0;border-top:2.5px solid " + COL.elite, T.lEli], ["height:0;border-top:3.5px solid " + COL.plan, T.lPlan],
     ["height:0;border-top:3.5px solid " + COL.now, T.lNow], ["height:6px;background:" + COL.hold, T.lHold], ["height:11px;box-sizing:border-box;border:1px dashed #9a9aa8;background:" + COL.far, T.lFar],
     ["height:0;border-top:2.5px dashed #222", T.lTrue]].forEach(function (q) {
      lTrue = el("div", "display:flex;align-items:center", leg);
      el("span", "flex:none;width:20px;margin-right:5px;" + q[0], lTrue); el("span", "", lTrue, q[1]);
    });

    // ---------- state ----------
    var S, X, past, plans, out = { its: [], act: new Float64Array(500 * 40), cost: new Float64Array(500) };
    var playing = false, manual = false, it = 0, frac = 0, side = 1, from = PI, upFrom = -1, upCount = 0, drag = null;
    function restart(th, w) {
      S = { th: th, w: w, mean: [], rng: SEED }; past = { th: [th], u: [] }; plans = []; side = 1; upFrom = -1; upCount = 0; manual = false;
      decide(); ask();
    }
    function decide() {                                      // plan from the state S; X is the real state one step later
      search(S, P, out); frac = 0;
      out.plan = follow(S.th, S.w, out.its[P.I - 1].m1, P.f);
      out.real = P.f === 1 ? null : follow(S.th, S.w, out.its[P.I - 1].m1, 1);
      X = next(S.th, S.w, out.u, 1);
      it = Math.min(it, P.I - 1);
    }
    function advance() {                                     // apply the first torque, then plan again
      if ((past.u.length % 10) === 0) plans.push({ t: past.u.length, th: out.plan });
      past.u.push(out.u); past.th.push(X[0]);
      S = { th: X[0], w: X[1], mean: out.keep, rng: out.rng };
      if (Math.abs(S.th) < 0.2) { if (++upCount === 10 && upFrom < 0) upFrom = past.u.length - 9; } else { upCount = 0; if (Math.abs(S.th) > 0.6) upFrom = -1; }
      decide();
    }
    function changed() { if (S) { decide(); ask(); } }
    function start() { playing = true; manual = false; look(); ask(); }
    function pause() { playing = false; look(); ask(); }
    function look() { bPlay.textContent = playing ? T.pause : T.play; bPlay.style.background = playing ? "#fff" : COL.plan; bPlay.style.color = playing ? "#222" : "#fff"; bPlay.style.borderColor = COL.plan; }
    function stepOne() {
      if (playing) pause();
      if (!manual) { manual = true; it = 0; frac = 0; } else if (it < P.I - 1) it++; else { it = 0; advance(); }
      ask();
    }
    function push() {
      S.w = clip(S.w + side * PUSH, WMAX); side = -side; it = 0; decide();
      if (!playing) start(); else ask();
    }

    // ---------- drawing ----------
    function fit(o, w, h) {
      var dpr = Math.min(3, window.devicePixelRatio || 1), pw = Math.round(w * dpr), ph = Math.round(h * dpr);
      if (o.cv.width !== pw || o.cv.height !== ph) { o.cv.width = pw; o.cv.height = ph; o.cv.style.height = h + "px"; }
      o.w = w; o.h = h; o.g.setTransform(dpr, 0, 0, dpr, 0, 0); o.g.clearRect(0, 0, w, h);
      o.g.font = "12px system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"; o.g.lineJoin = o.g.lineCap = "round";
      return o.g;
    }
    function lerp(a, b, t) { var d = b - a; if (d > PI) d -= 2 * PI; else if (d < -PI) d += 2 * PI; return a + t * d; }
    function here() { return lerp(S.th, X[0], frac); }
    // calls line(get) for the chosen iteration's sampled plans (at most `most`) or elites
    function each(R, elites, most, line) {
      var n = elites ? out.K : out.N, jump = Math.max(1, Math.ceil(n / most)), q;
      for (q = 0; q < n; q += jump) line((elites ? R.order[q] : q) * (out.H + 1));
    }
    var geo = { cx: 0, cy: 0, L: 1, R: 2 };
    function drawRod() {
      var w = aA.clientWidth, h = wide ? Math.min(w, 330) : Math.min(w, 292), g = fit(D.a, w, h), i, a;
      var cx = w / 2, cy = h / 2, R = Math.min(w, h) / 2 - 7, L = 0.42 * R, v = (R - L) / 2, th = here(), H = out.H;
      geo = { cx: cx, cy: cy, L: L, R: R };
      function X2(a, r) { return cx + r * Math.sin(a); }
      function Y2(a, r) { return cy - r * Math.cos(a); }
      var rim = L + v * H * DT;
      g.fillStyle = COL.far; g.beginPath(); g.arc(cx, cy, R, 0, 2 * PI); g.fill();             // times the planner cannot see
      g.fillStyle = "#fff"; g.beginPath(); g.arc(cx, cy, rim, 0, 2 * PI); g.fill();
      g.strokeStyle = COL.grid; g.lineWidth = 1;
      for (i = 0; i <= 4; i++) { g.beginPath(); g.arc(cx, cy, L + v * i / 2, 0, 2 * PI); g.stroke(); }
      g.setLineDash([4, 4]); g.strokeStyle = "#9a9aa8"; g.beginPath(); g.arc(cx, cy, rim, 0, 2 * PI); g.stroke();
      g.strokeStyle = COL.goal; g.lineWidth = 2; g.beginPath(); g.moveTo(cx, cy - L); g.lineTo(cx, cy - R); g.stroke(); g.setLineDash([]);
      a = Math.asin(UMAX * MOTOR / GRAV); g.strokeStyle = COL.hold; g.lineWidth = 6; g.lineCap = "butt";
      [-PI / 2, PI / 2].forEach(function (c) { g.beginPath(); g.arc(cx, cy, L, c - a, c + a); g.stroke(); });
      g.lineCap = "round";
      function trace(at) {                                   // at(k): imagined angle k steps after the decision
        var a0 = lerp(at(0), at(1), frac), q;
        g.moveTo(X2(a0, L), Y2(a0, L));
        for (q = 1; q <= H; q++) g.lineTo(X2(at(q), L + v * (q - frac) * DT), Y2(at(q), L + v * (q - frac) * DT));
      }
      function pack(R, elites, most, col, lw) {
        g.strokeStyle = col; g.lineWidth = lw; g.beginPath();
        each(R, elites, most, function (o) { trace(function (q) { return R.path[o + q]; }); });
        g.stroke();
      }
      var last = manual ? it : P.I - 1, first = manual ? it : 0, m1 = out.its[last].m1;
      var plan = manual ? follow(S.th, S.w, m1, P.f) : out.plan, real = manual && P.f !== 1 ? follow(S.th, S.w, m1, 1) : out.real;
      pack(out.its[first], false, 120, "rgba(110,110,130,0.26)", 1);
      pack(out.its[last], true, 50, "rgba(240,120,0,0.55)", 1.2);
      if (real) { g.setLineDash([5, 4]); g.strokeStyle = COL.rod; g.lineWidth = 2; g.beginPath(); trace(function (q) { return real[q]; }); g.stroke(); g.setLineDash([]); }
      g.strokeStyle = COL.plan; g.lineWidth = 3; g.beginPath(); trace(function (q) { return plan[q]; }); g.stroke();
      a = L + v * (H - frac) * DT; g.fillStyle = COL.plan; g.beginPath(); g.arc(X2(plan[H], a), Y2(plan[H], a), 4, 0, 2 * PI); g.fill();
      // ring labels, goal, rod, torque arrow
      g.fillStyle = COL.text; g.textAlign = "center"; g.textBaseline = "middle";
      for (i = 2; i <= 4; i += 2) label(g, "+" + i / 2 + T.sec, X2(PI / 4, L + v * i / 2), Y2(PI / 4, L + v * i / 2), COL.text);
      g.strokeStyle = COL.rod; g.lineWidth = 7; g.beginPath(); g.moveTo(cx, cy); g.lineTo(X2(th, L), Y2(th, L)); g.stroke();
      g.fillStyle = "#fff"; g.strokeStyle = COL.rod; g.lineWidth = 3; g.beginPath(); g.arc(X2(th, L), Y2(th, L), 7, 0, 2 * PI); g.fill(); g.stroke();
      var u = manual ? m1[0] : out.u, s = u > 0 ? 1 : -1, len = Math.abs(u) / UMAX * 1.9, r = 0.42 * L;
      if (len > 0.08) {
        var b0 = th + PI - s * len / 2, b1 = th + PI + s * len / 2;                              // drawn on the far side of the pivot
        g.strokeStyle = COL.now; g.lineWidth = 3.5; g.beginPath(); g.arc(cx, cy, r, b0 - PI / 2, b1 - PI / 2, s < 0); g.stroke();
        var ax = X2(b1, r), ay = Y2(b1, r), tx = s * Math.cos(b1), ty = s * Math.sin(b1), nx = Math.sin(b1), ny = -Math.cos(b1);
        g.fillStyle = COL.now; g.beginPath(); g.moveTo(ax + 7 * tx, ay + 7 * ty); g.lineTo(ax + 5 * nx, ay + 5 * ny); g.lineTo(ax - 5 * nx, ay - 5 * ny); g.closePath(); g.fill();
      }
      g.fillStyle = COL.rod; g.beginPath(); g.arc(cx, cy, 5, 0, 2 * PI); g.fill();
      label(g, T.goal, cx, cy - R + 8, COL.goal);
    }
    function label(g, t, x, y, col) {
      g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 4; g.strokeStyle = "rgba(255,255,255,0.9)"; g.strokeText(t, x, y); g.fillStyle = col; g.fillText(t, x, y);
    }
    var PAST = 3, AHEAD = 2, PL = 26;
    function timeAxis(g, w, h, title) {
      function X1(t) { return PL + (t + PAST) / (PAST + AHEAD) * (w - PL - 6); }
      g.fillStyle = COL.far; g.fillRect(X1((out.H - frac) * DT), 0, w, h);
      g.strokeStyle = COL.grid; g.lineWidth = 1; g.fillStyle = COL.text; g.textAlign = "center"; g.textBaseline = "alphabetic";
      for (var t = -PAST + 1; t < AHEAD; t++) { g.beginPath(); g.moveTo(X1(t), 20); g.lineTo(X1(t), h - 17); g.stroke(); g.fillText(t === 0 ? T.now : (t > 0 ? "+" : "\u2212") + Math.abs(t) + T.sec, X1(t), h - 4); }
      g.textAlign = "left"; g.fillStyle = "#333"; g.fillText(title, 6, 13);
      return X1;
    }
    function drawHeight() {
      var w = aB.clientWidth, h = wide ? 186 : 122, g = fit(D.b, w, h), X1 = timeAxis(g, w, h, T.height), n = past.u.length, i, j, H = out.H;
      function Y1(th) { return 24 + (1 - Math.cos(th)) / 2 * (h - 24 - 24); }
      g.strokeStyle = COL.grid; g.beginPath(); g.moveTo(PL, Y1(PI)); g.lineTo(w - 6, Y1(PI)); g.stroke();
      g.setLineDash([4, 4]); g.strokeStyle = COL.goal; g.lineWidth = 2; g.beginPath(); g.moveTo(PL, Y1(0)); g.lineTo(w - 6, Y1(0)); g.stroke(); g.setLineDash([]);
      g.fillStyle = COL.goal; g.textAlign = "right"; g.fillText(T.goal, w - 7, Y1(0) - 5);
      g.save(); g.beginPath(); g.rect(PL, 0, w - PL - 6, h); g.clip();
      g.strokeStyle = "rgba(138,86,184,0.42)"; g.lineWidth = 1.4;
      plans.forEach(function (p) {
        if ((p.t + p.th.length - n) * DT < -PAST) return;
        g.beginPath();
        p.th.forEach(function (a, q) { g.lineTo(X1((p.t + q - n - frac) * DT), Y1(a)); });
        g.stroke();
      });
      function future(at) { g.moveTo(X1(0), Y1(lerp(at(0), at(1), frac))); for (var q = 1; q <= H; q++) g.lineTo(X1((q - frac) * DT), Y1(at(q))); }
      var last = manual ? it : P.I - 1, R = out.its[last], plan = manual ? follow(S.th, S.w, R.m1, P.f) : out.plan, real = manual && P.f !== 1 ? follow(S.th, S.w, R.m1, 1) : out.real;
      g.strokeStyle = "rgba(240,120,0,0.4)"; g.lineWidth = 1; g.beginPath(); each(R, true, 50, function (o) { future(function (q) { return R.path[o + q]; }); }); g.stroke();
      if (real) { g.setLineDash([5, 4]); g.strokeStyle = COL.rod; g.lineWidth = 2; g.beginPath(); future(function (q) { return real[q]; }); g.stroke(); g.setLineDash([]); }
      g.strokeStyle = COL.plan; g.lineWidth = 3; g.beginPath(); future(function (q) { return plan[q]; }); g.stroke();
      g.strokeStyle = COL.rod; g.lineWidth = 2.6; g.beginPath();
      for (i = Math.max(0, n - PAST / DT - 2), j = 0; i <= n; i++) g[j++ ? "lineTo" : "moveTo"](X1((i - n - frac) * DT), Y1(past.th[i]));
      g.lineTo(X1(0), Y1(here())); g.stroke();
      g.fillStyle = COL.rod; g.beginPath(); g.arc(X1(0), Y1(here()), 4.5, 0, 2 * PI); g.fill();
      g.restore();
    }
    function drawTorque() {
      var w = aB.clientWidth, h = wide ? 138 : 104, g = fit(D.c, w, h), X1 = timeAxis(g, w, h, T.torque), n = past.u.length, i, q, H = out.H;
      function Y1(u) { return 24 + (1 - Math.max(-1.08, Math.min(1.08, u / UMAX))) / 2 * (h - 24 - 24); }
      g.textAlign = "right"; g.textBaseline = "middle"; g.fillStyle = COL.text; g.strokeStyle = COL.grid; g.lineWidth = 1;
      [-2, 0, 2].forEach(function (u) { g.beginPath(); g.moveTo(PL, Y1(u)); g.lineTo(w - 6, Y1(u)); g.stroke(); g.fillText(u < 0 ? "\u22122" : u ? "+2" : "0", PL - 5, Y1(u)); });
      g.save(); g.beginPath(); g.rect(PL, 0, w - PL - 6, h); g.clip();
      function band(m, s, col) {                             // mean +- one standard deviation of each torque
        g.fillStyle = col; g.beginPath();
        for (q = 0; q < H; q++) { g.lineTo(X1((q - frac) * DT), Y1(m[q] + s[q])); g.lineTo(X1((q + 1 - frac) * DT), Y1(m[q] + s[q])); }
        for (q = H - 1; q >= 0; q--) { g.lineTo(X1((q + 1 - frac) * DT), Y1(m[q] - s[q])); g.lineTo(X1((q - frac) * DT), Y1(m[q] - s[q])); }
        g.closePath(); g.fill();
      }
      function stairs(from, to, at) { for (q = from; q < to; q++) { g.lineTo(X1((q - frac) * DT), Y1(at(q))); g.lineTo(X1((q + 1 - frac) * DT), Y1(at(q))); } }
      var last = manual ? it : P.I - 1, A = out.its[manual ? it : 0], R = out.its[last];
      band(A.m0, A.s0, "rgba(120,120,140,0.16)"); band(R.m1, R.s1, "rgba(240,120,0,0.36)");
      g.strokeStyle = COL.plan; g.lineWidth = 2.4; g.beginPath(); stairs(0, H, function (k) { return R.m1[k]; }); g.stroke();
      g.strokeStyle = COL.rod; g.lineWidth = 2.2; g.beginPath(); stairs(Math.max(-n, -PAST / DT - 2), 0, function (k) { return past.u[n + k]; });
      if (frac > 0) { g.lineTo(X1(-frac * DT), Y1(out.u)); g.lineTo(X1(0), Y1(out.u)); }
      g.stroke(); g.restore();
      g.fillStyle = COL.now; g.beginPath(); g.arc(X1(0), Y1(R.m1[0]), 4.5, 0, 2 * PI); g.fill();
    }
    function write() {
      var last = it === P.I - 1, o = { i: it + 1, I: P.I, N: out.N, K: out.K, f: P.f, u: signed(out.u, 2) };
      say.textContent = manual ? fill(last ? T.sayE : T.sayI, o) : P.f !== 1 ? fill(T.sayW, o) : T.say0;
      cell.time.textContent = (past.u.length * DT).toFixed(2) + T.sec;
      cvA.setAttribute("aria-valuenow", Math.round(from * 180 / PI));
      cell.angle.textContent = Math.round(Math.abs(S.th) * 180 / PI) + "\u00b0";
      cell.up.textContent = upFrom >= 0 ? (upFrom * DT).toFixed(2) + T.sec : T.no; cell.up.style.color = upFrom >= 0 ? COL.goal : "#222";
      work.textContent = fill(T.work, { H: out.H, N: out.N, I: out.I, n: String(out.H * out.N * out.I).replace(/(\d)(?=(\d{3})+$)/g, "$1,") });
      lTrue.style.display = P.f === 1 ? "none" : "flex";
    }

    // ---------- time ----------
    var raf = 0, lastTs = 0, dirty = false, visible = true, wide = true, lastW = 0;
    function ask() { dirty = true; if (!raf) raf = requestAnimationFrame(tick); }
    function tick(ts) {
      raf = 0;
      if (!visible || document.hidden || !root.clientWidth) { lastTs = 0; return; }
      if (playing && !drag) {
        frac += lastTs ? Math.min(0.1, (ts - lastTs) / 1000) * PACE / DT : 0; lastTs = ts;
        for (var n = 0; frac >= 1 && n < 2; n++) { var f = frac - 1; advance(); frac = f; }
        if (frac >= 1) frac = 0;
        dirty = true; raf = requestAnimationFrame(tick);
      } else lastTs = 0;
      if (!dirty) return;
      dirty = false; resized();                               // a pending frame can come before the ResizeObserver
      drawRod(); drawHeight(); drawTorque(); write();
    }

    // ---------- dragging the rod ----------
    function at(e) { var r = cvA.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    function near(p, slack) {                                // is p on the rod?
      var th = here(), dx = p[0] - geo.cx, dy = p[1] - geo.cy, c = Math.sin(th), s = -Math.cos(th);
      var t = Math.max(0, Math.min(geo.L, dx * c + dy * s));
      return Math.hypot(dx - t * c, dy - t * s) < slack;
    }
    function grab(p) { var dx = p[0] - geo.cx, dy = p[1] - geo.cy; if (dx * dx + dy * dy > 16) { from = Math.atan2(dx, -dy); restart(from, 0); } }
    cvA.addEventListener("touchstart", function (e) {        // a finger on the rod drags it, elsewhere it scrolls the page
      if (e.touches.length === 1 && near(at(e.touches[0]), 30)) e.preventDefault();
    }, { passive: false });
    cvA.addEventListener("pointerdown", function (e) {
      if (e.button || drag || !near(at(e), e.pointerType === "mouse" ? 16 : 30)) return;
      drag = { id: e.pointerId, on: playing }; cvA.setPointerCapture(e.pointerId); cvA.style.cursor = "grabbing";
    });
    cvA.addEventListener("pointermove", function (e) {
      if (drag && e.pointerId === drag.id) grab(at(e));
      else if (!drag && e.pointerType === "mouse") cvA.style.cursor = near(at(e), 16) ? "grab" : "default";
    });
    function drop(e) { if (drag && e.pointerId === drag.id) { drag = null; cvA.style.cursor = "grab"; ask(); } }
    cvA.addEventListener("pointerup", drop); cvA.addEventListener("pointercancel", drop);
    cvA.tabIndex = 0; cvA.setAttribute("role", "slider"); cvA.setAttribute("aria-label", T.start); cvA.setAttribute("aria-valuemin", -180); cvA.setAttribute("aria-valuemax", 180);
    cvA.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (d) { e.preventDefault(); from = turn(S.th + d * PI / 36); restart(from, 0); }
    });

    // ---------- layout ----------
    function layout() {
      wide = root.clientWidth >= 660;
      box.style.gridTemplateColumns = wide ? "330px minmax(0,1fr)" : "minmax(0,1fr)";
      sl.style.gridTemplateColumns = wide ? "1.2fr 1.1fr 0.7fr 1.1fr" : "minmax(0,1fr) minmax(0,1fr)";
      box.style.gridTemplateAreas = (wide ? ["tip tip", "bar bar", "a b", "say say", "sl sl", "sum sum", "leg leg"] : ["tip", "bar", "a", "say", "sl", "sum", "b", "leg"]).map(function (r) { return '"' + r + '"'; }).join(" ");
    }
    for (k in DEF) P[k] = DEF[k];
    sync(); look(); layout(); restart(PI, 0);
    function resized() { var w = root.clientWidth; if (w !== lastW) { lastW = w; layout(); ask(); } }
    if (window.ResizeObserver) new ResizeObserver(resized).observe(root); else window.addEventListener("resize", resized);
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; if (visible) ask(); }).observe(root);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) ask(); });
  }

  function init() { document.querySelectorAll('[data-widget="' + NAME + '"]').forEach(setup); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
