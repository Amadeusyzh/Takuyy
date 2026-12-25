/* Timewarp lab (graphics-engine post 07).
   A small room is ray cast in JavaScript. The engine rendered a frame at the head pose (yaw psi_r, position c_r);
   when that frame is shown, the head is at (psi, c). Four pictures of the same moment, 90 x 73.7 degrees:
     truth          the room ray cast at the pose the head has now
     stale          the rendered frame F shown as it is
     rotation only  timewarp: display pixel p shows F(q) with q ~ K R_r^T R K^-1 p (no depth, exact for a pure rotation)
     with depth     positional reprojection: the scene point X = c + z R K^-1 p behind display pixel p is looked up at
                    q ~ K R_r^T (X - c_r). If a nearer surface hid X from c_r, F has no colour for it: a hole
                    (disocclusion, magenta).
   Pixels q outside the rendered image are black in both warps. The guard band g widens the rendered image by g degrees
   on every side at the same pixel density, so its size grows by tan(45 + g) tan(36.87 + g) / (1 * 0.75).
   The depth warp uses the exact scene depth. A real compositor has one depth sample per rendered pixel and moves pixels
   or a mesh; it gets the same picture with small cracks or stretched triangles at the depth edges.
   Axes: x right, y down, z forward, metres; R(psi) turns the camera to the right for psi > 0; the eye is at y = 0.
   "Off by" angles, for a point X (pole axis or picture centre):
     stale: angle between R_r^T (X - c_r) and R^T (X - c);  rotation only: angle between X - c_r and X - c (the parallax).
   The hole beside the pole is about t (1/z_pole - 1/z_wall) rad wide for a step t to the side.
   Live mode moves the head by itself and builds every picture from the pose of Delta ms ago, without pose prediction.
   The map is the horizontal slice of the room at eye height, that is, the middle row of the pictures. */
(function () {
  "use strict";
  var NAME = "graphics-engine-xr-timewarp";
  var TXT = {
    en: {
      tip: "Drag a picture sideways to turn the head.",
      truth: "What you should see", stale: "Stale frame", rot: "Rotation-only warp", pos: "Warp with depth",
      sStale: "Stale", sRot: "Rotation only", sPos: "With depth",
      turn: "turn the head", step: "step sideways", lat: "latency \u0394", guard: "guard band",
      fresh: "New frame", live: "Live mode", freeze: "Freeze", reset: "Reset",
      since: "Since rendering: turned {a}\u00b0, moved {b} cm",
      age: "Frame {d} ms old: turned {a}\u00b0, moved {b} cm",
      size: "Frame size: {w} \u00d7 {h} px{c}", cost: " (+{p}%)",
      off: "off by", none: "no data", pole: "pole", pic: "picture", black: "black", hole: "hole",
      lBlack: "outside the rendered image", lHole: "hidden from the old pose (disocclusion)",
      lDash: "true place of the pole (0.7 m) and the picture (3 m)", lOld: "pose of the rendered frame", lNew: "head now",
      hint: "New frame renders at the current pose. In live mode the head moves by itself and all pictures use a frame that is \u0394 old, without pose prediction. The guard band renders this angle more than the display shows on every side.",
      map: "top view"
    },
    zh: {
      tip: "\u5de6\u53f3\u62d6\u52a8\u4efb\u4e00\u753b\u9762\u6765\u8f6c\u5934\u3002",
      truth: "\u5e94\u5f53\u770b\u5230\u7684\u753b\u9762", stale: "\u65e7\u5e27\u539f\u6837\u663e\u793a", rot: "\u4ec5\u65cb\u8f6c\u91cd\u6295\u5f71", pos: "\u5e26\u6df1\u5ea6\u7684\u91cd\u6295\u5f71",
      sStale: "\u65e7\u5e27", sRot: "\u4ec5\u65cb\u8f6c", sPos: "\u5e26\u6df1\u5ea6",
      turn: "\u8f6c\u5934", step: "\u4fa7\u5411\u79fb\u52a8", lat: "\u5ef6\u8fdf \u0394", guard: "\u4fdd\u62a4\u5e26",
      fresh: "\u6e32\u67d3\u65b0\u5e27", live: "\u5b9e\u65f6\u6a21\u5f0f", freeze: "\u5b9a\u683c", reset: "\u91cd\u7f6e",
      since: "\u8fd9\u4e00\u5e27\u6e32\u67d3\u4e4b\u540e\uff1a\u5934\u90e8\u8f6c\u4e86 {a}\u00b0\uff0c\u79fb\u52a8\u4e86 {b} cm",
      age: "\u5e27\u9f84 {d} ms\uff1a\u6b64\u95f4\u5934\u90e8\u8f6c\u4e86 {a}\u00b0\uff0c\u79fb\u52a8\u4e86 {b} cm",
      size: "\u6e32\u67d3\u5c3a\u5bf8\uff1a{w} \u00d7 {h} \u50cf\u7d20{c}", cost: "\uff08+{p}%\uff09",
      off: "\u4f4d\u7f6e\u504f\u5dee", none: "\u65e0\u6570\u636e", pole: "\u7acb\u67f1", pic: "\u6302\u753b", black: "\u9ed1\u8fb9", hole: "\u7a7a\u6d1e",
      lBlack: "\u5728\u6e32\u67d3\u56fe\u50cf\u4e4b\u5916", lHole: "\u5728\u65e7\u4f4d\u59ff\u5904\u88ab\u6321\u4f4f\uff08\u53bb\u906e\u6321\uff09",
      lDash: "\u7acb\u67f1\uff080.7 m\uff09\u548c\u6302\u753b\uff083 m\uff09\u7684\u6b63\u786e\u4f4d\u7f6e", lOld: "\u6e32\u67d3\u8be5\u5e27\u65f6\u7684\u4f4d\u59ff", lNew: "\u5f53\u524d\u5934\u90e8",
      hint: "\u201c\u6e32\u67d3\u65b0\u5e27\u201d\u5728\u5f53\u524d\u4f4d\u59ff\u91cd\u65b0\u6e32\u67d3\u3002\u5b9e\u65f6\u6a21\u5f0f\u4e2d\u5934\u90e8\u81ea\u52a8\u8fd0\u52a8\uff0c\u6240\u6709\u753b\u9762\u90fd\u7528 \u0394 \u4e4b\u524d\u7684\u90a3\u4e00\u5e27\uff0c\u4e0d\u505a\u4f4d\u59ff\u9884\u6d4b\u3002\u4fdd\u62a4\u5e26\u8ba9\u6e32\u67d3\u89c6\u91ce\u5728\u6bcf\u4e00\u4fa7\u6bd4\u663e\u793a\u89c6\u91ce\u591a\u51fa\u8fd9\u4e2a\u89d2\u5ea6\u3002",
      map: "\u4fef\u89c6\u56fe"
    },
    ja: {
      tip: "\u753b\u9762\u3092\u5de6\u53f3\u306b\u30c9\u30e9\u30c3\u30b0\u3059\u308b\u3068\u982d\u304c\u56de\u308a\u307e\u3059\u3002",
      truth: "\u672c\u6765\u898b\u3048\u308b\u3079\u304d\u753b\u9762", stale: "\u53e4\u3044\u30d5\u30ec\u30fc\u30e0\u306e\u307e\u307e", rot: "\u56de\u8ee2\u306e\u307f\u306e\u518d\u6295\u5f71", pos: "\u6df1\u5ea6\u3092\u4f7f\u3046\u518d\u6295\u5f71",
      sStale: "\u53e4\u3044\u307e\u307e", sRot: "\u56de\u8ee2\u306e\u307f", sPos: "\u6df1\u5ea6\u3042\u308a",
      turn: "\u982d\u306e\u56de\u8ee2", step: "\u6a2a\u3078\u306e\u79fb\u52d5", lat: "\u9045\u5ef6 \u0394", guard: "\u30ac\u30fc\u30c9\u30d0\u30f3\u30c9",
      fresh: "\u65b0\u3057\u3044\u30d5\u30ec\u30fc\u30e0", live: "\u30e9\u30a4\u30d6\u30e2\u30fc\u30c9", freeze: "\u9759\u6b62", reset: "\u30ea\u30bb\u30c3\u30c8",
      since: "\u63cf\u753b\u5f8c\u306e\u982d\u306e\u52d5\u304d\uff1a\u56de\u8ee2 {a}\u00b0\u3001\u79fb\u52d5 {b} cm",
      age: "{d} ms \u524d\u306e\u30d5\u30ec\u30fc\u30e0\uff1a\u305d\u306e\u5f8c\u306e\u56de\u8ee2 {a}\u00b0\u3001\u79fb\u52d5 {b} cm",
      size: "\u63cf\u753b\u30b5\u30a4\u30ba\uff1a{w} \u00d7 {h} \u753b\u7d20{c}", cost: "\uff08+{p}%\uff09",
      off: "\u4f4d\u7f6e\u306e\u305a\u308c", none: "\u30c7\u30fc\u30bf\u306a\u3057", pole: "\u67f1", pic: "\u7d75", black: "\u9ed2", hole: "\u7a74",
      lBlack: "\u63cf\u753b\u3057\u305f\u753b\u50cf\u306e\u5916", lHole: "\u5143\u306e\u59ff\u52e2\u3067\u306f\u96a0\u308c\u3066\u3044\u305f\u90e8\u5206\uff08\u30c7\u30a3\u30b9\u30aa\u30af\u30eb\u30fc\u30b8\u30e7\u30f3\uff09",
      lDash: "\u67f1\uff080.7 m\uff09\u3068\u7d75\uff083 m\uff09\u306e\u6b63\u3057\u3044\u4f4d\u7f6e", lOld: "\u63cf\u753b\u6642\u306e\u982d\u90e8\u59ff\u52e2", lNew: "\u73fe\u5728\u306e\u982d",
      hint: "\u300c\u65b0\u3057\u3044\u30d5\u30ec\u30fc\u30e0\u300d\u306f\u73fe\u5728\u306e\u59ff\u52e2\u3067\u63cf\u753b\u3057\u76f4\u3057\u307e\u3059\u3002\u30e9\u30a4\u30d6\u30e2\u30fc\u30c9\u3067\u306f\u982d\u304c\u81ea\u52d5\u3067\u52d5\u304d\u3001\u3069\u306e\u753b\u9762\u3082 \u0394 \u3060\u3051\u53e4\u3044\u30d5\u30ec\u30fc\u30e0\u304b\u3089\u4f5c\u3089\u308c\u307e\u3059\uff08\u59ff\u52e2\u4e88\u6e2c\u306a\u3057\uff09\u3002\u30ac\u30fc\u30c9\u30d0\u30f3\u30c9\u306f\u3001\u8868\u793a\u3088\u308a\u5404\u8fba\u3067\u3053\u306e\u89d2\u5ea6\u3060\u3051\u5e83\u304f\u63cf\u753b\u3059\u308b\u4f59\u767d\u3067\u3059\u3002",
      map: "\u4e0a\u304b\u3089\u898b\u305f\u56f3"
    }
  };
  var RAD = Math.PI / 180, FULL = 240, SMALL = 160;         // picture widths: normal, and while moving on a slow device
  var W = FULL, H = 180, F = 120;                           // display view in pixels: 90 degrees wide, 4:3, so F = W / 2
  var DEF = { psi: 8 * RAD, x: 0.12, psiR: 0, xR: 0, lat: 50, guard: 0 };
  var COL = { stale: "#7f7f7f", rot: "#e07b00", pos: "#1f77b4", truth: "#2a8a3e", head: "#7b4fb0", hole: "#e6007e", dashPole: "#b03a00", dashPic: "#1746a2" };

  // ---------- the room (metres; x right, y down, z forward; eye height is y = 0) ----------
  var HX = 1.8, HY = 1.2, ZB = 3.0;                          // side walls, floor and ceiling, back wall
  var POLE = { x: 0.10, z: 0.70, r: 0.06 };
  var BALL = { x: 0.95, z: 2.00, r: 0.20 };                   // its centre is at eye height
  var BOX = [[-1.15, -0.60, -0.30, HY, 1.70, 2.10],           // cabinet: x0, x1, y0, y1, z0, z1
             [0.82, 1.08, 0.20, HY, 1.87, 2.13]];             // stand under the ball
  var PIC = [-0.35, 1.05, -0.75, 0.25];                       // picture on the back wall: x0, x1, y0, y1
  // registers of the last ray: R = [ray parameter, red, green, blue]; hId changes at every edge of the drawing
  var R = new Float64Array(4), hObj = 0, hAxis = 0, hId = 0;

  // an eye position (x, 0, 0) with the range of slopes dx / dz under which it sees pole, ball, cabinet and stand:
  // a ray outside the range of an object cannot hit it
  function eyeAt(x) {
    var m = new Float64Array(8);
    [POLE, BALL].forEach(function (o, n) {
      var mid = Math.atan2(o.x - x, o.z), half = Math.asin(o.r / Math.hypot(o.x - x, o.z));
      m[2 * n] = Math.tan(mid - half); m[2 * n + 1] = Math.tan(mid + half);
    });
    BOX.forEach(function (B, n) {
      m[4 + 2 * n] = Math.min((B[0] - x) / B[4], (B[0] - x) / B[5]); m[5 + 2 * n] = Math.max((B[1] - x) / B[4], (B[1] - x) / B[5]);
    });
    return { x: x, m: m };
  }
  // nearest hit of the ray (E.x, 0, 0) + t (dx, dy, dz), dz > 0, with the four objects: true (and t in R[0]) if t < tmax
  function objects(E, dx, dy, dz, tmax) {
    var m = E.m, g = dx / dz, t = tmax, hit = false, a = dx * dx + dz * dz, e, k, q, b, n;
    if (g > m[0] && g < m[1]) {
      e = E.x - POLE.x; b = e * dx - POLE.z * dz;
      q = b * b - a * (e * e + POLE.z * POLE.z - POLE.r * POLE.r);
      if (q > 0) { k = (-b - Math.sqrt(q)) / a; if (k < t) { t = k; hObj = 6; hit = true; } }
    }
    if (g > m[2] && g < m[3]) {
      e = E.x - BALL.x; b = e * dx - BALL.z * dz; a += dy * dy;
      q = b * b - a * (e * e + BALL.z * BALL.z - BALL.r * BALL.r);
      if (q > 0) { k = (-b - Math.sqrt(q)) / a; if (k < t) { t = k; hObj = 9; hit = true; } }
    }
    for (n = 0; n < 2; n++) {
      if (g < m[4 + 2 * n] || g > m[5 + 2 * n]) continue;
      var B = BOX[n], t0 = 1e-6, t1 = t, ax = 0, u, v;        // slab test
      u = (B[0] - E.x) / dx; v = (B[1] - E.x) / dx; if (u > v) { k = u; u = v; v = k; }
      if (u > t0) { t0 = u; ax = 1; } if (v < t1) t1 = v;
      u = B[2] / dy; v = B[3] / dy; if (u > v) { k = u; u = v; v = k; }
      if (u > t0) { t0 = u; ax = 2; } if (v < t1) t1 = v;
      u = B[4] / dz; v = B[5] / dz;
      if (u > t0) { t0 = u; ax = 3; } if (v < t1) t1 = v;
      if (ax && t0 < t1) { t = t0; hObj = 7 + n; hAxis = ax; hit = true; }
    }
    R[0] = t;
    return hit;
  }
  function paint(r, g, b, m, id) { R[1] = r * m; R[2] = g * m; R[3] = b * m; hId = id; }
  function lambert(nx, ny, nz) { return 0.62 + 0.38 * Math.max(0, -0.42 * nx - 0.74 * ny - 0.52 * nz); }
  function smooth(d, w) { d = d <= 0 ? 0 : d >= w ? 1 : d / w; return d * d * (3 - 2 * d); }

  // first surface on the ray: ray parameter and colour (0-255) in R, object in hObj, edge id in hId
  function trace(E, dx, dy, dz) {
    var ox = E.x, tx = dx > 0 ? (HX - ox) / dx : dx < 0 ? (-HX - ox) / dx : 1e9;
    var ty = dy > 0 ? HY / dy : dy < 0 ? -HY / dy : 1e9, tz = ZB / dz;
    hObj = tx < ty ? (tx < tz ? (dx > 0 ? 4 : 3) : 2) : (ty < tz ? (dy > 0 ? 0 : 1) : 2);
    objects(E, dx, dy, dz, Math.min(tx, ty, tz));
    var t = R[0], X = ox + t * dx, Y = t * dy, Z = t * dz, m, u, v;
    if (hObj === 0) {                                         // floor: checker with soft contact shadows
      m = 0.72 + 0.28 * Math.min(smooth(Math.sqrt((X - POLE.x) * (X - POLE.x) + (Z - POLE.z) * (Z - POLE.z)) - POLE.r, 0.2),
        smooth(Math.max(Math.abs(X + 0.875) - 0.275, Math.abs(Z - 1.9) - 0.2), 0.25),
        smooth(Math.max(Math.abs(X - 0.95) - 0.13, Math.abs(Z - 2.0) - 0.13), 0.2));
      if ((Math.floor(X / 0.4) + Math.floor(Z / 0.4)) & 1) paint(196, 180, 156, m, 1); else paint(232, 222, 204, m, 2);
    } else if (hObj === 1) {                                  // ceiling with a lamp
      if (Math.abs(X) < 0.45 && Z > 1.35 && Z < 2.0) paint(255, 252, 236, 1, 3); else paint(226, 228, 234, 1, 4);
    } else if (hObj === 2) {                                  // back wall: stripes, skirting board, picture
      u = (X - PIC[0]) / (PIC[1] - PIC[0]); v = (Y - PIC[2]) / (PIC[3] - PIC[2]);
      if (u > 0 && u < 1 && v > 0 && v < 1) {
        if (u < 0.04 || u > 0.96 || v < 0.056 || v > 0.944) paint(92, 64, 44, 1, 5);
        else if (v > 0.62 + 0.14 * Math.sin(5.2 * u + 0.4)) paint(74, 146, 92, 1, 6);
        else if ((u - 0.74) * (u - 0.74) * 1.96 + (v - 0.3) * (v - 0.3) < 0.017) paint(255, 214, 70, 1, 7);
        else paint(126, 190, 232, 1, 8);
      } else if (Y > 1.09) paint(248, 248, 250, 1, 9);
      else if (Math.floor(X / 0.3) & 1) paint(212, 221, 233, 1, 10); else paint(226, 233, 242, 1, 11);
    } else if (hObj < 5) {                                    // side walls: stripes and skirting board
      if (Y > 1.09) paint(236, 236, 240, 1, 12);
      else if (Math.floor(Z / 0.3) & 1) paint(190, 200, 214, 1, 13); else paint(204, 213, 226, 1, 14);
    } else if (hObj === 6) {
      paint(244, 158, 46, lambert((X - POLE.x) / POLE.r, 0, (Z - POLE.z) / POLE.r), 15);
    } else if (hObj === 9) {
      paint(70, 118, 196, lambert((X - BALL.x) / BALL.r, Y / BALL.r, (Z - BALL.z) / BALL.r), 16);
    } else {
      m = lambert(hAxis === 1 ? (dx > 0 ? -1 : 1) : 0, hAxis === 2 ? (dy > 0 ? -1 : 1) : 0, hAxis === 3 ? -1 : 0);
      if (hObj === 8) paint(214, 214, 222, m, 16 + hAxis);
      else {
        v = (Y + 0.30) / 0.375;                               // four drawers on the front
        if (hAxis === 3 && (v - Math.floor(v) < 0.07 || X < -1.12 || X > -0.63)) paint(36, 98, 92, m, 20);
        else paint(64, 158, 146, m, 20 + hAxis);
      }
    }
  }

  function makeBuffer(w, h) {
    return { w: w, h: h, rgb: new Float32Array(3 * w * h), id: new Uint8Array(w * h), t: new Float32Array(w * h) };
  }
  // the view of eye E with yaw psi: colours, edge ids and depth; pixels at an edge are averaged over 4 more rays
  function render(psi, E, B) {
    var c = Math.cos(psi), s = Math.sin(psi), w = B.w, h = B.h, id = B.id, rgb = B.rgb, T = B.t, i, j, k = 0, a, b, n;
    for (j = 0; j < h; j++) {
      b = (j + 0.5 - h / 2) / F;
      for (i = 0; i < w; i++, k++) {
        a = (i + 0.5 - w / 2) / F;
        trace(E, c * a + s, b, c - s * a);                    // d = R(psi) (a, b, 1), so the ray parameter is the depth z
        T[k] = R[0]; id[k] = hId; rgb[3 * k] = R[1]; rgb[3 * k + 1] = R[2]; rgb[3 * k + 2] = R[3];
      }
    }
    for (j = 0, k = 0; j < h; j++) for (i = 0; i < w; i++, k++) {
      n = id[k];
      if ((i > 0 && id[k - 1] !== n) || (i < w - 1 && id[k + 1] !== n) || (j > 0 && id[k - w] !== n) || (j < h - 1 && id[k + w] !== n)) {
        var r = 0, g = 0, l = 0;
        for (n = 0; n < 4; n++) {
          a = (i + 0.5 + SUBX[n] - w / 2) / F; b = (j + 0.5 + SUBY[n] - h / 2) / F;
          trace(E, c * a + s, b, c - s * a);
          r += R[1]; g += R[2]; l += R[3];
        }
        rgb[3 * k] = r / 4; rgb[3 * k + 1] = g / 4; rgb[3 * k + 2] = l / 4;
      }
    }
  }
  var SUBX = [-0.125, 0.375, 0.125, -0.375], SUBY = [-0.375, -0.125, 0.375, 0.125];

  // bilinear sample of the frame G at image position (u, v) into pixel k of the byte image o
  function sample(G, u, v, o, k) {
    var w = G.w, x = Math.min(w - 1, Math.max(0, u - 0.5)), y = Math.min(G.h - 1, Math.max(0, v - 0.5)), C = G.rgb;
    var i = Math.min(w - 2, x | 0), j = Math.min(G.h - 2, y | 0), p = 3 * (j * w + i), q = p + 3 * w;
    x -= i; y -= j;
    var w0 = (1 - x) * (1 - y), w1 = x * (1 - y), w2 = (1 - x) * y, w3 = x * y;
    k *= 4;
    o[k] = w0 * C[p] + w1 * C[p + 3] + w2 * C[q] + w3 * C[q + 3];
    o[k + 1] = w0 * C[p + 1] + w1 * C[p + 4] + w2 * C[q + 1] + w3 * C[q + 4];
    o[k + 2] = w0 * C[p + 2] + w1 * C[p + 5] + w2 * C[q + 2] + w3 * C[q + 5];
  }
  function angle(ax, ay, az, bx, by, bz) {
    return Math.atan2(Math.hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx), ax * bx + ay * by + az * bz) / RAD;
  }

  function el(tag, css, parent, text) {
    var e = document.createElement(tag);
    if (css) e.style.cssText = css;
    if (text) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }

  function setup(root) {
    var T = TXT[root.dataset.lang] || TXT.en, S = {}, k;
    root.innerHTML = "";
    root.style.background = "#fbfbfd"; root.style.color = "#222"; root.style.fontSize = "13px"; root.style.lineHeight = "1.4";
    root.style.fontFamily = "system-ui, -apple-system, Segoe UI, Roboto, sans-serif";
    var box = el("div", "padding:8px 8px 10px;font-variant-numeric:tabular-nums", root);
    el("div", "font-weight:600;margin:0 2px 6px", box, T.tip);

    // ---------- controls ----------
    var bar = el("div", "display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px", box);
    function button(text, fn) {
      var b = el("button", "font:inherit;padding:5px 11px;border:1px solid #b9b9c4;border-radius:6px;background:#fff;color:#222;cursor:pointer;touch-action:manipulation", bar, text);
      b.type = "button"; b.addEventListener("click", fn);
      return b;
    }
    var bLive = button(T.live, function () { if (S.live) freeze(); else goLive(); });
    var bNew = button(T.fresh, function () { S.psiR = S.psi; S.xR = S.x; ask(); });
    button(T.reset, function () { freeze(); for (var q in DEF) S[q] = DEF[q]; sync(); ask(); });
    var sl = el("div", "display:flex;flex-wrap:wrap;gap:4px 14px;margin-bottom:6px", box), inp = {};
    function slider(key, label, min, max, step, show, set) {
      var l = el("label", "display:block;flex:1 1 145px;min-width:0;margin:0", sl), r = el("div", "display:flex;justify-content:space-between;gap:6px;white-space:nowrap", l);
      el("span", "", r, label);
      var o = el("b", "font-weight:600", r), i = el("input", "display:block;width:100%;height:24px;margin:0;accent-color:" + COL.head + ";touch-action:pan-y", l);
      i.type = "range"; i.min = min; i.max = max; i.step = step;
      i.addEventListener("input", function () { set(parseFloat(i.value)); o.textContent = show(); });
      // a swipe that starts on a slider and becomes a page scroll must not change anything
      var saved = null;
      i.addEventListener("pointerdown", function () { saved = {}; for (var q in S) saved[q] = S[q]; });
      i.addEventListener("pointerup", function () { saved = null; });
      i.addEventListener("pointercancel", function () {
        if (!saved) return;
        for (var q in saved) S[q] = saved[q];
        saved = null; if (S.live) goLive(); else look();
        sync(); ask();
      });
      inp[key] = function (v) { i.value = v; o.textContent = show(); };
    }
    function sign(v, n) { var t = Math.abs(v).toFixed(n); return (parseFloat(t) === 0 ? "" : v > 0 ? "+" : "\u2212") + t; }
    slider("psi", T.turn, -35, 35, 0.5, function () { return sign(S.psi / RAD, 1) + "\u00b0"; }, function (v) { if (S.live) freeze(); S.psi = v * RAD; ask(); });
    slider("x", T.step, -25, 25, 1, function () { return sign(S.x * 100, 0) + " cm"; }, function (v) { if (S.live) freeze(); S.x = v / 100; ask(); });
    slider("lat", T.lat, 0, 200, 5, function () { return S.lat + " ms"; }, function (v) { S.lat = v; if (!S.live) goLive(); });
    slider("guard", T.guard, 0, 10, 1, function () { return (S.guard ? "+" : "") + S.guard + "\u00b0"; }, function (v) { S.guard = v; ask(); });
    function sync() { inp.psi(S.psi / RAD); inp.x(Math.round(S.x * 100)); inp.lat(S.lat); inp.guard(S.guard); }

    // ---------- pictures, map, readout ----------
    var row = el("div", "display:flex;flex-wrap:wrap;gap:8px 12px", box);
    var grid = el("div", "flex:1 1 420px;min-width:0;display:grid;grid-template-columns:1fr 1fr;gap:6px 8px", row);
    var side = el("div", "flex:1 1 210px;min-width:0;display:flex;flex-wrap:wrap;gap:6px 10px;align-content:flex-start", row);
    var KEYS = ["truth", "stale", "rot", "pos"], P = {};
    KEYS.forEach(function (key) {
      var d = el("div", "min-width:0", grid);
      el("div", "font-weight:600;font-size:12.5px;padding-left:6px;margin-bottom:3px;line-height:1.25;border-left:4px solid " + COL[key], d, T[key]);
      var c = el("canvas", "display:block;width:100%;aspect-ratio:4/3;border-radius:4px;background:#ddd;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none", d);
      c.setAttribute("role", "img"); c.setAttribute("aria-label", T[key]);
      P[key] = { cv: c, g: c.getContext("2d") };
      grab(c);
    });
    var md = el("div", "flex:1.7 1 170px;min-width:0", side);
    var mc = el("canvas", "display:block;width:100%;border-radius:4px;background:#fff;touch-action:auto", md), mg = mc.getContext("2d");
    mc.setAttribute("role", "img"); mc.setAttribute("aria-label", T.map);
    var leg = el("div", "flex:1 1 104px;min-width:0;font-size:12px;line-height:1.3;color:#444", side);
    [["background:#121216", T.lBlack], ["background:repeating-linear-gradient(135deg,#ff2d9b 0 3px,#ffa6d6 3px 5px)", T.lHole],
     ["height:0;border-top:2.5px dashed " + COL.dashPole, T.lDash],
     ["border:2px solid #777;border-radius:50%;width:8px;height:8px;margin-right:9px", T.lOld],
     ["background:" + COL.head + ";border-radius:50%;width:12px;height:12px;margin-right:9px", T.lNew]].forEach(function (q) {
      var l = el("div", "display:flex;align-items:center;margin-bottom:5px", leg);
      el("span", "flex:none;width:16px;height:11px;margin-right:5px;box-sizing:content-box;" + q[0], l);
      el("span", "min-width:0", l, q[1]);
    });
    var low = el("div", "display:flex;flex-wrap:wrap;gap:6px 22px;margin:8px 2px 0;align-items:center", box), cell = {};
    var tab = el("div", "flex:1 1 320px;min-width:0;display:grid;grid-template-columns:max-content repeat(4,minmax(0,1fr));gap:2px 8px;align-items:end", low);
    el("span", "grid-row:span 2", tab);
    [T.off, T.none].forEach(function (h) { el("span", "grid-column:span 2;font-size:12px;line-height:1.3;color:#666;text-align:center;border-bottom:1px solid #d5d5dd", tab, h); });
    [T.pole, T.pic, T.black, T.hole].forEach(function (h) { el("span", "font-size:12px;line-height:1.3;color:#666;text-align:right", tab, h); });
    [["stale", T.sStale], ["rot", T.sRot], ["pos", T.sPos]].forEach(function (r) {
      var key = r[0];
      el("span", "padding-left:6px;line-height:1.25;border-left:4px solid " + COL[key], tab, r[1]);
      cell[key] = [0, 1, 2, 3].map(function () { return el("span", "text-align:right;font-weight:600", tab); });
    });
    var note = el("div", "flex:1 1 230px;min-width:0", low), info = el("div", "", note), info2 = el("div", "", note);
    el("div", "margin:4px 2px 0;font-size:12px;color:#666", box, T.hint);

    // ---------- buffers ----------
    var QS = {}, Q = null, G = null, gKey = "", eye = null, eyeR = null;    // buffers per resolution, rendered frame, the two eyes
    function quality(w) {
      W = w; H = w * 3 / 4; F = w / 2;
      if (!QS[w]) {
        var c = document.createElement("canvas"), g = c.getContext("2d"), img = {};
        c.width = W; c.height = H;
        KEYS.forEach(function (key) { img[key] = g.createImageData(W, H); });
        QS[w] = { off: c, og: g, img: img, D: makeBuffer(W, H), x: new Float32Array(W), z: new Float32Array(W), c: new Uint8Array(W), o: new Uint8Array(W) };
      }
      Q = QS[w];
    }
    var stat = { stale: [0, 0], rot: [0, 0], pos: [0, 0] };

    function frameSize(f) {                                   // rendered image for the focal length f (pixels)
      return [2 * Math.round(f * Math.tan((45 + S.guard) * RAD)), 2 * Math.round(f * Math.tan(Math.atan(0.75) + S.guard * RAD))];
    }
    // is the point (X, Y, Z) hidden from the head position of the rendered frame?
    function hidden(X, Y, Z) { return objects(eyeR, X - S.xR, Y, Z, 0.998); }

    function update() {
      var wh = frameSize(F), key = [S.psiR, S.xR, S.guard, W].join(), D = Q.D;
      if (!G || G.w !== wh[0] || G.h !== wh[1]) { G = makeBuffer(wh[0], wh[1]); gKey = ""; }
      eye = eyeAt(S.x); eyeR = eyeAt(S.xR);
      if (key !== gKey) { render(S.psiR, eyeR, G); gKey = key; }
      render(S.psi, eye, D);
      var c = Math.cos(S.psi), s = Math.sin(S.psi), co = Math.cos(S.psiR), so = Math.sin(S.psiR), gw = G.w, gh = G.h;
      var ix = (gw - W) / 2, iy = (gh - H) / 2, tr = Q.img.truth.data, st = Q.img.stale.data, ro = Q.img.rot.data, po = Q.img.pos.data;
      var nr = 0, np = 0, nh = 0, i, j, q = 0, a, b, dx, dz, qx, qz, u, v, X, Y, Z, m, t;
      for (j = 0; j < H; j++) {
        b = (j + 0.5 - H / 2) / F;
        for (i = 0; i < W; i++, q++) {
          m = 3 * ((j + iy) * gw + i + ix);
          tr[4 * q] = D.rgb[3 * q]; tr[4 * q + 1] = D.rgb[3 * q + 1]; tr[4 * q + 2] = D.rgb[3 * q + 2];
          st[4 * q] = G.rgb[m]; st[4 * q + 1] = G.rgb[m + 1]; st[4 * q + 2] = G.rgb[m + 2];
          tr[4 * q + 3] = st[4 * q + 3] = ro[4 * q + 3] = po[4 * q + 3] = 255;
          a = (i + 0.5 - W / 2) / F; dx = c * a + s; dz = c - s * a;           // world ray d = R K^-1 p
          // rotation only: q ~ K R_r^T d
          qx = co * dx - so * dz; qz = so * dx + co * dz;
          u = F * qx / qz + gw / 2; v = F * b / qz + gh / 2;
          if (qz > 0 && u >= 0 && u <= gw && v >= 0 && v <= gh) sample(G, u, v, ro, q);
          else { ro[4 * q] = ro[4 * q + 1] = 18; ro[4 * q + 2] = 22; nr++; }
          // with depth: q ~ K R_r^T (X - c_r)
          t = D.t[q]; X = S.x + t * dx; Y = t * b; Z = t * dz;
          qx = co * (X - S.xR) - so * Z; qz = so * (X - S.xR) + co * Z;
          u = F * qx / qz + gw / 2; v = F * Y / qz + gh / 2;
          if (!(qz > 0 && u >= 0 && u <= gw && v >= 0 && v <= gh)) { po[4 * q] = po[4 * q + 1] = 18; po[4 * q + 2] = 22; np++; }
          else if (hidden(X, Y, Z)) {
            m = ((i + j) & 7) < 3; po[4 * q] = 255; po[4 * q + 1] = m ? 166 : 45; po[4 * q + 2] = m ? 214 : 155; nh++;
          } else sample(G, u, v, po, q);
        }
      }
      stat.rot = [nr, 0]; stat.pos = [np, nh];
      // the same classification for the horizontal slice at eye height (the map)
      for (i = 0; i < W; i++) {
        a = (i + 0.5 - W / 2) / F; dx = c * a + s; dz = c - s * a;
        trace(eye, dx, 0, dz); t = R[0]; X = S.x + t * dx; Z = t * dz;
        Q.x[i] = X; Q.z[i] = Z; Q.o[i] = hObj;
        qx = co * (X - S.xR) - so * Z; qz = so * (X - S.xR) + co * Z;
        Q.c[i] = !(qz > 0 && Math.abs(F * qx / qz) <= gw / 2) ? 1 : hidden(X, 0, Z) ? 2 : 0;
      }
    }

    // ---------- drawing ----------
    function dashed(g, pts, close, col, lw) {
      g.beginPath();
      pts.forEach(function (p, n) { if (n) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); });
      if (close) g.closePath();
      g.setLineDash([]); g.strokeStyle = "rgba(255,255,255,0.75)"; g.lineWidth = 1.7 * lw; g.stroke();
      g.setLineDash([3 * lw, 2 * lw]); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); g.setLineDash([]);
    }
    function drawPictures() {
      var c = Math.cos(S.psi), s = Math.sin(S.psi);
      KEYS.forEach(function (key) {
        var p = P[key], g = p.g, w = p.cv.clientWidth, dpr = Math.min(3, window.devicePixelRatio || 1);
        if (!w) return;
        var pw = Math.round(w * dpr), ph = Math.round(pw * 0.75), z = w / W, lw = w < 200 ? 1.6 : 2;
        if (p.cv.width !== pw || p.cv.height !== ph) { p.cv.width = pw; p.cv.height = ph; }
        Q.og.putImageData(Q.img[key], 0, 0);
        g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high";
        g.drawImage(Q.off, 0, 0, pw, ph);
        g.setTransform(dpr, 0, 0, dpr, 0, 0);
        // true outline of the picture and of the pole at the current pose
        dashed(g, [[0, 2], [1, 2], [1, 3], [0, 3]].map(function (n) {
          var X = PIC[n[0]] - S.x, Y = PIC[n[1]], qz = s * X + c * ZB;
          return [z * (W / 2 + F * (c * X - s * ZB) / qz), z * (H / 2 + F * Y / qz)];
        }), true, COL.dashPic, lw);
        var ex = POLE.x - S.x, mid = Math.atan2(ex, POLE.z) - S.psi, half = Math.asin(POLE.r / Math.hypot(ex, POLE.z));
        [mid - half, mid + half].forEach(function (an) {
          if (Math.abs(an) > 46 * RAD) return;
          var u = z * (W / 2 + F * Math.tan(an));
          dashed(g, [[u, -4], [u, z * H + 4]], false, COL.dashPole, lw);
        });
      });
    }
    function drawMap() {
      var w = mc.clientWidth, dpr = Math.min(3, window.devicePixelRatio || 1);
      if (!w) return;
      var sc = w / 3.8, h = Math.round(sc * 3.5), pw = Math.round(w * dpr), ph = Math.round(h * dpr), g = mg, i, j, a;
      if (mc.width !== pw || mc.height !== ph) { mc.width = pw; mc.height = ph; mc.style.height = h + "px"; }
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      function X(x) { return w / 2 + x * sc; }
      function Y(z) { return h - 8 - (z + 0.28) * sc; }
      g.fillStyle = "#fff"; g.fillRect(0, 0, w, h);
      // what the rendered frame saw, as a fan of rays in this slice
      var half = Math.atan(G.w / 2 / F), n = 160;
      g.beginPath(); g.moveTo(X(S.xR), Y(0));
      for (i = 0; i <= n; i++) {
        a = S.psiR + half * (2 * i / n - 1);
        trace(eyeR, Math.sin(a), 0, Math.cos(a));
        g.lineTo(X(S.xR + R[0] * Math.sin(a)), Y(R[0] * Math.cos(a)));
      }
      g.closePath(); g.fillStyle = "#e7e8ee"; g.fill();
      // rays of the display that find no colour in the frame
      for (i = 0; i < W; i = j) {
        for (j = i + 1; j < W && Q.c[j] === Q.c[i] && Q.o[j] === Q.o[i]; j++);
        if (!Q.c[i]) continue;
        g.beginPath(); g.moveTo(X(S.x), Y(0));
        for (a = i; a < j; a++) g.lineTo(X(Q.x[a]), Y(Q.z[a]));
        g.closePath(); g.fillStyle = Q.c[i] === 2 ? "rgba(255,45,155,0.30)" : "rgba(18,18,22,0.28)"; g.fill();
        g.beginPath();
        for (a = i; a < j; a++) g.lineTo(X(Q.x[a]), Y(Q.z[a]));
        g.strokeStyle = Q.c[i] === 2 ? COL.hole : "#121216"; g.lineWidth = 6; g.stroke();
      }
      // walls and objects
      g.strokeStyle = "#8a8f9c"; g.lineWidth = 2;
      g.beginPath(); g.moveTo(X(-HX), h); g.lineTo(X(-HX), Y(ZB)); g.lineTo(X(HX), Y(ZB)); g.lineTo(X(HX), h); g.stroke();
      g.strokeStyle = COL.dashPic; g.lineWidth = 4;
      g.beginPath(); g.moveTo(X(PIC[0]), Y(ZB) - 1); g.lineTo(X(PIC[1]), Y(ZB) - 1); g.stroke();
      g.fillStyle = "#409e92"; g.fillRect(X(BOX[0][0]), Y(BOX[0][5]), (BOX[0][1] - BOX[0][0]) * sc, (BOX[0][5] - BOX[0][4]) * sc);
      function disc(x, z, r, col) { g.beginPath(); g.arc(X(x), Y(z), r, 0, 2 * Math.PI); g.fillStyle = col; g.fill(); }
      disc(BALL.x, BALL.z, BALL.r * sc, "#4676c4"); disc(POLE.x, POLE.z, POLE.r * sc, "#f0982c");
      // field of view of the display, then the two heads
      g.strokeStyle = COL.head; g.lineWidth = 1.5;
      [0, W - 1].forEach(function (q) { g.beginPath(); g.moveTo(X(S.x), Y(0)); g.lineTo(X(Q.x[q]), Y(Q.z[q])); g.stroke(); });
      function head(x, psi, col, fill) {
        var r = 0.095 * sc, px = X(x), py = Y(0), nx = Math.sin(psi), ny = -Math.cos(psi);
        g.beginPath(); g.moveTo(px + r * (0.75 * ny + 0.62 * nx), py + r * (-0.75 * nx + 0.62 * ny)); g.lineTo(px + 1.75 * r * nx, py + 1.75 * r * ny);
        g.lineTo(px + r * (-0.75 * ny + 0.62 * nx), py + r * (0.75 * nx + 0.62 * ny)); g.closePath();
        g.fillStyle = col; g.fill();
        g.beginPath(); g.arc(px, py, r, 0, 2 * Math.PI); g.fillStyle = fill; g.fill(); g.strokeStyle = col; g.lineWidth = 2; g.stroke();
      }
      head(S.xR, S.psiR, "#777", "#fff"); head(S.x, S.psi, COL.head, COL.head);
      g.fillStyle = "#777"; g.font = "11px system-ui, sans-serif"; g.textBaseline = "bottom"; g.fillText(T.map, X(-HX) + 6, h - 4);
    }
    function offBy(X, Y, Z) {
      var c = Math.cos(S.psi), s = Math.sin(S.psi), co = Math.cos(S.psiR), so = Math.sin(S.psiR), a = X - S.xR, b = X - S.x;
      return [angle(co * a - so * Z, Y, so * a + co * Z, c * b - s * Z, Y, s * b + c * Z), angle(a, Y, Z, b, Y, Z)];
    }
    function fill(t, o) { return t.replace(/\{(\w)\}/g, function (m, q) { return o[q]; }); }
    function writeText() {
      var p = offBy(POLE.x, 0, POLE.z), q = offBy((PIC[0] + PIC[1]) / 2, (PIC[2] + PIC[3]) / 2, ZB), n = W * H / 100;
      function put(key, a, b, bl, ho) {
        [a.toFixed(1) + "\u00b0", b.toFixed(1) + "\u00b0", (bl / n).toFixed(1) + "%", (ho / n).toFixed(1) + "%"].forEach(function (t, i) {
          cell[key][i].textContent = t;
          cell[key][i].style.color = parseFloat(t) ? (i === 3 ? COL.hole : "#222") : i < 2 ? COL.truth : "#9a9aa4";
        });
      }
      put("stale", p[0], q[0], 0, 0); put("rot", p[1], q[1], stat.rot[0], 0); put("pos", 0, 0, stat.pos[0], stat.pos[1]);
      var wh = frameSize(FULL / 2), more = Math.tan((45 + S.guard) * RAD) * Math.tan(Math.atan(0.75) + S.guard * RAD) / 0.75 - 1;
      info.textContent = fill(S.live ? T.age : T.since, { a: Math.abs((S.psi - S.psiR) / RAD).toFixed(1), b: Math.abs((S.x - S.xR) * 100).toFixed(1), d: S.lat });
      info2.textContent = fill(T.size, { w: wh[0], h: wh[1], c: S.guard ? fill(T.cost, { p: Math.round(100 * more) }) : "" });
      inp.psi(S.psi / RAD); inp.x(Math.round(S.x * 100));
    }

    // ---------- updates ----------
    var raf = 0, lastTs = 0, lastText = 0, clock = 0, phase = 0, visible = true, dirty = false, hist = [];
    var ms = -1, slow = false, moves = 0, timer = 0, lastDraw = 0;
    function ask() { dirty = true; if (!raf) raf = requestAnimationFrame(tick); }
    function show(w) {
      var t = performance.now();
      quality(w); update(); drawPictures(); drawMap();
      t = (performance.now() - t) * FULL * FULL / (w * w);      // estimated time of a full update
      ms = ms < 0 ? 0 : ms + (t - ms) * 0.25;                  // the first one includes compiling and does not count
      slow = ms > (slow ? 22 : 32);
    }
    function poseAt(t) {
      for (var n = hist.length - 1; n > 0 && hist[n - 1].t > t; n--);
      var b = hist[n], a = hist[Math.max(0, n - 1)], f = b.t > a.t ? Math.max(0, Math.min(1, (t - a.t) / (b.t - a.t))) : 1;
      return { psi: a.psi + f * (b.psi - a.psi), x: a.x + f * (b.x - a.x) };
    }
    function goLive() {
      S.live = true; hist = [{ t: clock, psi: S.psi, x: S.x }]; lastTs = 0;
      phase = Math.asin(Math.max(-1, Math.min(1, S.psi / (24 * RAD))));
      look(); ask();
    }
    function freeze() { S.live = false; look(); ask(); }
    function look() {
      bLive.textContent = S.live ? T.freeze : T.live;
      bLive.style.background = S.live ? COL.head : "#fff"; bLive.style.color = S.live ? "#fff" : "#222"; bLive.style.borderColor = S.live ? COL.head : "#b9b9c4";
      bNew.disabled = S.live; bNew.style.opacity = S.live ? 0.45 : 1;
    }
    function tick(ts) {
      raf = 0;
      if (!visible || document.hidden) { lastTs = 0; return; }
      if (S.live) {
        var dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 0.016;
        lastTs = ts; clock += dt;
        if (!drag) { phase += dt * 2 * Math.PI / 2.8; want = 24 * RAD * Math.sin(phase); }
        S.psi += (want - S.psi) * (1 - Math.exp(-dt / 0.05));
        S.x += (0.10 * Math.sin(clock * 2 * Math.PI / 3.9) - S.x) * (1 - Math.exp(-dt / 0.15));
        hist.push({ t: clock, psi: S.psi, x: S.x });
        while (hist.length > 2 && hist[1].t < clock - 0.25) hist.shift();
        var o = poseAt(clock - S.lat / 1000);
        S.psiR = o.psi; S.xR = o.x; dirty = true;
        raf = requestAnimationFrame(tick);
      }
      if (!dirty) return;
      dirty = false;
      // a slow device draws small pictures while things move, and the full ones as soon as they rest
      moves = ts - lastDraw < 120 ? moves + 1 : 0; lastDraw = ts;
      var small = slow && (S.live || moves > 1);
      show(small ? SMALL : FULL);
      clearTimeout(timer);
      if (small && !S.live) timer = setTimeout(function () { lastDraw = 0; ask(); }, 180);
      if (!S.live || ts - lastText > 160) { writeText(); lastText = ts; }
    }

    // ---------- pointer: horizontal drags turn the head, vertical swipes scroll the page ----------
    var drag = null, want = 0;
    function grab(c) {
      c.addEventListener("pointerdown", function (e) {
        if (e.button) return;
        drag = { id: e.pointerId, x: e.clientX, psi: S.psi, w: c.clientWidth }; want = S.psi;
        c.setPointerCapture(e.pointerId); c.style.cursor = "grabbing";
      });
      c.addEventListener("pointermove", function (e) {
        if (!drag || e.pointerId !== drag.id) return;
        want = Math.max(-35 * RAD, Math.min(35 * RAD, drag.psi - (e.clientX - drag.x) / drag.w * 60 * RAD));
        if (!S.live) { S.psi = want; ask(); }
      });
      function end(e) {
        if (!drag || e.pointerId !== drag.id) return;
        if (e.type === "pointercancel" && !S.live) { S.psi = drag.psi; ask(); }   // the browser took the swipe for scrolling
        drag = null; c.style.cursor = "grab";
        phase = Math.asin(Math.max(-1, Math.min(1, S.psi / (24 * RAD))));
      }
      c.addEventListener("pointerup", end); c.addEventListener("pointercancel", end);
      c.addEventListener("dragstart", function (e) { e.preventDefault(); });
    }

    for (k in DEF) S[k] = DEF[k];
    S.live = false; look(); sync();
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; if (visible) ask(); }).observe(root);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) ask(); });
    var lastW = -1;
    function resized() { var w = root.clientWidth; if (w !== lastW) { lastW = w; ask(); } }
    if (window.ResizeObserver) new ResizeObserver(resized).observe(root); else window.addEventListener("resize", resized);
    show(FULL); writeText();
  }

  function init() { document.querySelectorAll('[data-widget="' + NAME + '"]').forEach(setup); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
