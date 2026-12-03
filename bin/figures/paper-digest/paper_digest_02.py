"""Figures for Paper Digest issue 02 (first versions 3 November - 2 December 2026).

    python3 bin/figures/paper-digest/paper_digest_02.py

Reads the curated, hand-verified entries in data/02-papers.json and writes
assets/img/blog/paper-digest/02-*.svg:

  02-overview_{en,zh,ja}.svg  entries per category, split by status (accepted / preprint) and open code
  02-timeline.svg             first-submission dates across the window, one lane per category
  02-cg-matrix.svg            papers x {representation, rendering, geometry, simulation, animation, interaction}
  02-corotated-kink.svg       entry 4: the kink and the removable 0/0 of 2D fixed corotated elasticity
  02-texture-footprint.svg    entry 11: pixel footprints on a ground plane and the three sampler values of AF-NTC
  02-olat-relighting.svg      entry 15: relighting a Lambertian sphere as a weighted sum of OLAT bases
  02-rank-calibration.svg     entry 27: rank histograms and the 2/(N+1) rule (toy Monte Carlo, not the paper's data)
  02-contact-gradients.svg    entry 34: exact but noisy per-sample gradients through stiff contact, and clipping
                              relative to the batch median (1-D toy of my own, not the paper's engine or data)

It also writes assets/js/widgets/paper-digest-explorer-02.js, the data of this issue's explorer (the shared
explorer code is assets/js/widgets/paper-digest-explorer.js; embed with widget name "paper-digest-explorer-02").

Everything in the deep-dive figures is computed with NumPy from the formulas in the post. The only number taken
from a paper is the 28-61% band in 02-rank-calibration, reported by the DriveOddsBench authors and labelled as such.
The contact-gradient toy takes about half a minute (it differentiates 15 batches of 65,536 rollouts of 1,200 steps).
"""
import datetime as dt
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from style import *  # noqa: E402,F401,F403

import matplotlib  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.gridspec import GridSpec  # noqa: E402
from matplotlib.patches import Circle, Ellipse  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "assets" / "img" / "blog" / "paper-digest"
WIDGET = ROOT / "assets" / "js" / "widgets" / "paper-digest-explorer-02.js"
DATA = json.loads((HERE / "data" / "02-papers.json").read_text(encoding="utf-8"))

CATS = DATA["categories"]  # list of dicts: key, color, en, zh, ja
PAPERS = DATA["papers"]
TAGS = ["representation", "rendering", "geometry", "simulation", "animation", "interaction"]
TAG_SHORT = ["repr.", "render", "geom.", "sim.", "anim.", "interact."]


def day(s):
    return dt.date.fromisoformat(s)


def panel_label(ax, text, x=-0.02, y=1.04):
    ax.text(x, y, text, transform=ax.transAxes, fontweight="bold", fontsize=16, ha="right", va="bottom")


# ---------------------------------------------------------------- 1. overview (localized)
def fig_overview():
    n = len(CATS)
    acc = np.zeros(n, int)
    pre = np.zeros(n, int)
    code = np.zeros(n, int)
    for p in PAPERS:
        (acc if p["status"] == "accepted" else pre)[p["cat"]] += 1
        code[p["cat"]] += 1 if p.get("code") else 0
    for lang in LANGS:
        fig, ax = plt.subplots(figsize=(9, 4.6))
        y = np.arange(n)[::-1]
        ax.barh(y, acc, color=C["a"], height=0.62, label=label(lang, "accepted / published", "已录用 / 已发表", "採択・出版済み"))
        ax.barh(y, pre, left=acc, color="#cdbfe3", height=0.62, label=label(lang, "preprint", "预印本", "プレプリント"))
        for yi, k, a, tot in zip(y, code, acc, acc + pre):
            ax.plot(np.arange(k) + 0.5, np.full(k, yi + 0.42), "v", color=C["dark"], ms=7)
            ax.text(tot + 0.15, yi, str(tot), va="center", fontsize=15)
            if a:
                ax.text(a - 0.12, yi, str(a), va="center", ha="right", fontsize=12, color="white", fontweight="bold")
        ax.plot([], [], "v", color=C["dark"], ms=7, label=label(lang, "open code (one mark each)", "开源代码（每个标记一篇）", "コード公開（1 本につき 1 個）"))
        ax.set_yticks(y)
        ax.set_yticklabels([c[lang] for c in CATS])
        ax.set_xlabel(label(lang, "entries in this issue", "本期条目数", "本号の掲載数"))
        ax.set_xlim(0, max(acc + pre) + 1.2)
        ax.grid(axis="y", visible=False)
        ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.02), ncol=3, fontsize=11, frameon=False)
        save(fig, OUT / f"02-overview_{lang}.svg")


# ---------------------------------------------------------------- 2. relation-to-CG matrix
def fig_matrix():
    rows = sorted(PAPERS, key=lambda p: (p["cat"], p["n"]))
    m = len(rows)
    fig, ax = plt.subplots(figsize=(8.6, 0.33 * m + 1.6))
    for i, p in enumerate(rows):
        yi = m - 1 - i
        col = CATS[p["cat"]]["color"]
        ax.axhspan(yi - 0.5, yi + 0.5, color=col, alpha=0.06 if p["cat"] % 2 else 0.12, lw=0)
        for j, t in enumerate(TAGS):
            if t in p["cg"]:
                ax.add_patch(Circle((j, yi), 0.3, color=col))
            else:
                ax.add_patch(Circle((j, yi), 0.06, color="#cccccc"))
    ax.set_xlim(-0.6, len(TAGS) - 0.4)
    ax.set_ylim(-0.6, m - 0.4)
    ax.set_aspect("equal")
    ax.set_xticks(range(len(TAGS)))
    ax.set_xticklabels(TAG_SHORT, fontsize=13, rotation=60, ha="left", rotation_mode="anchor")
    ax.xaxis.tick_top()
    ax.set_yticks([m - 1 - i for i in range(m)])
    ax.set_yticklabels([f"{p['n']:02d} {p['short']}" for p in rows], fontsize=11)
    for tl, p in zip(ax.get_yticklabels()[::-1], rows[::-1]):
        tl.set_color(CATS[p["cat"]]["color"])
    totals = [sum(t in p["cg"] for p in rows) for t in TAGS]
    for j, k in enumerate(totals):
        ax.text(j, -1.2, str(k), ha="center", va="center", fontsize=13, color=C["dark"])
    ax.set_ylim(-1.7, m - 0.4)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    save(fig, OUT / "02-cg-matrix.svg")
    print("   CG column totals:", dict(zip(TAGS, totals)))


# ---------------------------------------------------------------- 3. timeline
def fig_timeline():
    d0, d1 = day(DATA["window"][0]), day(DATA["window"][1])
    fig, ax = plt.subplots(figsize=(10, 4.8))
    groups = {}
    for p in sorted(PAPERS, key=lambda p: p["n"]):
        groups.setdefault((p["cat"], (day(p["date"]) - d0).days), []).append(p)
    for (cat, x), ps in groups.items():
        m = len(ps)
        for k, p in enumerate(ps):
            # papers on the same day in the same lane are stacked vertically, centred on the lane
            yi = len(CATS) - 1 - cat - (k - (m - 1) / 2) * 0.25
            ax.scatter(x, yi, s=120, color=CATS[cat]["color"], edgecolor="white", lw=1.2, zorder=3)
            if m == 1:
                ax.text(x, yi + 0.17, f"{p['n']:02d}", ha="center", va="bottom", fontsize=9, color=C["dark"])
            else:
                ax.text(x + 0.4, yi, f"{p['n']:02d}", ha="left", va="center", fontsize=9, color=C["dark"])
    ax.set_yticks(range(len(CATS)))
    ax.set_yticklabels([c["key"] for c in CATS][::-1])
    for tl, c in zip(ax.get_yticklabels(), CATS[::-1]):
        tl.set_color(c["color"])
        tl.set_fontweight("bold")
    ticks = [d0 + dt.timedelta(days=k) for k in range(0, (d1 - d0).days + 1, 7)]
    ax.set_xticks([(t - d0).days for t in ticks])
    ax.set_xticklabels([f"{t.month}/{t.day}" for t in ticks])
    ax.set_xlim(-1, (d1 - d0).days + 1)
    ax.set_ylim(-0.6, len(CATS) - 0.3)
    ax.grid(axis="y", visible=False)
    save(fig, OUT / "02-timeline.svg")


# ---------------------------------------------------------------- 4. corotated elasticity (entry 4)
def nearest_rotation_2d(F):
    """Polar rotation of a 2x2 matrix; undefined (atan2(0, 0)) when a + d = c - b = 0."""
    a, b, c, d = F.ravel()
    th = np.arctan2(c - b, a + d)
    return np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])


def psi_arap(F, mu=1.0):
    return mu * np.sum((F - nearest_rotation_2d(F)) ** 2)


def pair_quotients(s1, s2, mu=1.0, lam=1.0):
    """Flip (difference) and twist (sum) quotients of 2D fixed corotated, evaluated as written."""
    J = s1 * s2
    p1 = 2 * mu * (s1 - 1) + lam * (J - 1) * s2
    p2 = 2 * mu * (s2 - 1) + lam * (J - 1) * s1
    with np.errstate(divide="ignore", invalid="ignore"):
        return (p1 - p2) / (s1 - s2), (p1 + p2) / (s1 + s2)


def fig_corotated():
    mu, lam = 1.0, 1.0
    ts = np.linspace(-0.8, 0.8, 1601)
    arap = np.array([psi_arap(np.diag([1 + t, t - 1]), mu) for t in ts])
    assert np.max(np.abs(arap - (2 * ts ** 2 - 4 * np.abs(ts) + 4))) < 1e-12
    full = arap + 0.5 * lam * (ts ** 2 - 2) ** 2  # det F = t^2 - 1
    for t in (-0.1, 0.0, 0.1):
        print(f"   corotated: t={t:+.1f}  psi_arap={psi_arap(np.diag([1 + t, t - 1])):.4f}")

    fig = plt.figure(figsize=(10, 7.4))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.35, 1.0], hspace=0.55, wspace=0.3)
    # (a) the energy along F(t) = diag(1 + t, t - 1)
    a0 = fig.add_subplot(gs[0, 0])
    a0.plot(ts, arap, color=C["a"], lw=3, label=r"$\mu\|F-R(F)\|^2$")
    a0.plot(ts, full, color=C["b"], lw=2.4, ls="--", label=r"$+\,\frac{\lambda}{2}(\det F-1)^2$")
    for t in (-0.1, 0.1):
        a0.plot(t, 2 * t * t - 4 * abs(t) + 4, "o", color=C["a"], ms=7)
    a0.plot(0, 4, "o", color=C["x"], ms=9, zorder=5)
    a0.annotate("4", (0, 4), (0.0, 4.55), ha="center", fontsize=14, color=C["x"],
                arrowprops=dict(arrowstyle="-", color=C["x"], lw=1))
    a0.text(0.14, 3.68, "3.62", fontsize=13, color=C["a"])
    a0.text(-0.45, 1.86, r"$R=-I$", ha="center", fontsize=15, color=C["dark"])
    a0.text(0.45, 1.86, r"$R=I$", ha="center", fontsize=15, color=C["dark"])
    a0.text(0.0, 2.45, r"$\sigma_1+\sigma_2=|2t|$", ha="center", fontsize=13, color=C["gray"])
    a0.set_xlabel(r"$t,\quad F=\mathrm{diag}(1+t,\;t-1)$")
    a0.set_ylabel(r"$\Psi$")
    a0.set_xlim(-0.8, 0.8)
    a0.set_ylim(1.7, 6.6)
    a0.legend(loc="upper left", fontsize=12.5, frameon=False, handlelength=1.6)
    panel_label(a0, "(a)")
    # (b) the two pair eigenvalues along sigma = (1, s)
    a1 = fig.add_subplot(gs[0, 1])
    s = np.linspace(-2, 2, 4001)
    s = s[np.abs(s - 1) > 1e-9]  # as written, the flip quotient is 0/0 at s = 1
    flip, twist = pair_quotients(1.0, s, mu, lam)
    assert np.max(np.abs(flip - (2 * mu - lam * (s - 1)))) < 1e-6
    twist = np.where(np.abs(s + 1) < 0.01, np.nan, twist)
    a1.axhline(0, color="#bbbbbb", lw=1)
    a1.axvline(-1, color=C["gray"], ls=":", lw=1.8)
    a1.plot(s, twist, color=C["x"], lw=2.6)
    a1.plot(s, flip, color=C["z"], lw=2.6)
    a1.text(-0.45, 4.6, r"$\lambda_{\rm flip}$", fontsize=16, color=C["z"], ha="center")
    a1.text(1.45, -2.6, r"$\lambda_{\rm twist}$", fontsize=16, color=C["x"], ha="center")
    a1.plot(1, 2, "o", color=C["z"], ms=9, zorder=5)
    a1.annotate(r"$\sigma_1=\sigma_2$: 2", (1, 2), (0.55, 6.8), fontsize=13, color=C["z"],
                arrowprops=dict(arrowstyle="-", color=C["z"], lw=1))
    a1.text(-1.08, -9.3, r"$\sigma_1+\sigma_2=0$", ha="right", fontsize=13, color=C["gray"])
    a1.set_xlim(-2, 2)
    a1.set_ylim(-10, 10)
    a1.set_xlabel(r"$s,\quad \sigma=(1,s)$")
    panel_label(a1, "(b)")
    # (c) the flip quotient evaluated as written near equal stretches (float64)
    a2 = fig.add_subplot(gs[1, :])
    s1 = 1.3
    deltas = np.logspace(-15.3, -8, 220)
    s2 = s1 - deltas
    naive, _ = pair_quotients(s1, s2, mu, lam)
    exact = 2 * mu - lam * (s1 * s2 - 1)
    a2.plot(deltas, exact, color=C["z"], lw=2.6, label=r"$2\mu-\lambda(J-1)$")
    a2.plot(deltas, naive, "o", color=C["b"], ms=4, label=r"$(\Psi_1-\Psi_2)\,/\,(\sigma_1-\sigma_2)$")
    s2e = s1 - 1e-14
    nv, _ = pair_quotients(s1, s2e, mu, lam)
    print(f"   corotated: naive flip at sigma=(1.3, 1.3-1e-14): {nv:.4f}  exact {2 * mu - lam * (s1 * s2e - 1):.4f}")
    a2.plot(1e-14, nv, "o", color=C["x"], ms=9, zorder=5)
    a2.annotate(f"{nv:.3f}", (1e-14, nv), (3e-14, nv - 0.06), fontsize=13, color=C["x"],
                arrowprops=dict(arrowstyle="-", color=C["x"], lw=1))
    a2.text(3e-9, 1.31 + 0.02, "1.31", fontsize=13, color=C["z"], ha="center")
    a2.set_xscale("log")
    a2.set_xlim(10 ** -15.4, 10 ** -7.9)
    a2.set_ylim(1.13, 1.49)
    a2.set_xlabel(r"$\sigma_1-\sigma_2,\quad \sigma=(1.3,\;1.3-\delta)$")
    a2.set_ylabel(r"$\lambda_{\rm flip}$")
    a2.legend(loc="upper right", fontsize=12.5, frameon=False, ncol=2)
    panel_label(a2, "(c)", x=-0.01)
    save(fig, OUT / "02-corotated-kink.svg")


# ---------------------------------------------------------------- 5. texture footprints (entry 11)
FP_W, FP_H, FP_VFOV = 1920, 1080, np.radians(60.0)
FP_F = (FP_H / 2) / np.tan(FP_VFOV / 2)
FP_CAM_H, FP_PITCH, FP_TEXEL = 1.6, np.radians(10.0), 0.01  # metres; 1 texel = 1 cm


def ground_uv(px, py):
    """Texel coordinates where the ray through pixel (px, py) meets the ground (NaN above the horizon)."""
    px, py = np.broadcast_arrays(np.asarray(px, float), np.asarray(py, float))
    dx, dy, dz = (px - FP_W / 2) / FP_F, (py - FP_H / 2) / FP_F, np.ones_like(px)
    c, s = np.cos(FP_PITCH), np.sin(FP_PITCH)
    wy, wz = c * dy + s * dz, -s * dy + c * dz  # world: x right, y down, z forward
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(wy > 0, FP_CAM_H / wy, np.nan)
    return np.stack([t * dx, t * wz], -1) / FP_TEXEL


def footprint(px, py):
    """Jacobian of texel coordinates w.r.t. pixel coordinates (central differences) and its SVD."""
    Jx = ground_uv(px + 0.5, py) - ground_uv(px - 0.5, py)
    Jy = ground_uv(px, py + 0.5) - ground_uv(px, py - 0.5)
    J = np.stack([Jx, Jy], -1)  # (..., 2 texel axes, 2 pixel axes)
    U, S, _ = np.linalg.svd(J)
    smax, smin = S[..., 0], S[..., 1]
    theta = np.degrees(np.arctan2(U[..., 1, 0], U[..., 0, 0])) % 180.0  # major axis in (u, v), v = forward
    dist = np.linalg.norm(ground_uv(px, py), axis=-1) * FP_TEXEL
    return smax, smin, theta, dist


def lod_aniso(smax, smin, max_aniso=16):
    return np.log2(np.maximum(smin, smax / max_aniso))


def fig_footprint():
    y_hor = FP_H / 2 - FP_F * np.tan(FP_PITCH)
    cols = {960: C["z"], 1800: C["b"]}
    # numbers for the record: the pixel of each column that sees the ground 9 m and 12 m away, and where the
    # aspect ratio passes 16 (beyond it the gap between the two levels stays at log2(16) = 4)
    for px in cols:
        py = np.linspace(1079.5, y_hor + 4, 20000)
        M, m, th, d = footprint(np.full_like(py, px), py)
        for d0 in (9.0, 12.0):
            i = int(np.argmin(np.abs(d - d0)))
            print(f"   footprint: x={px} d={d[i]:5.2f} m  {M[i]:6.2f} x {m[i]:5.2f} texels  aspect {M[i] / m[i]:5.2f}"
                  f"  LOD iso {np.log2(M[i]):5.2f} aniso {lod_aniso(M[i], m[i]):5.2f}"
                  f"  gap {np.log2(M[i]) - lod_aniso(M[i], m[i]):4.2f}  theta {th[i]:5.1f}")
        i16 = int(np.argmax(M / m >= 16))
        print(f"   footprint: x={px} aspect passes 16 at d={d[i16]:5.2f} m (theta {th[i16]:5.1f})")

    fig = plt.figure(figsize=(10, 6.0))
    gs = GridSpec(3, 2, figure=fig, width_ratios=[1.3, 1.0], hspace=0.22, wspace=0.32)
    # left: the right half of the image, with footprint ellipses on a sparse pixel grid
    a0 = fig.add_subplot(gs[:, 0])
    x0, x1, y0, y1 = 900, 1920, 330, 1080
    gx, gy = np.meshgrid(np.arange(x0, x1, 2.0) + 1, np.arange(y0, y1, 2.0) + 1)
    uv = ground_uv(gx, gy) * FP_TEXEL  # metres
    check = (np.floor(uv[..., 0]) + np.floor(uv[..., 1])) % 2
    img = np.where(np.isnan(uv[..., 0]), 1.0, 0.93 - 0.07 * check)
    a0.imshow(img, extent=(x0, x1, y1, y0), cmap="gray", vmin=0, vmax=1, interpolation="nearest", zorder=0)
    sky = np.isnan(uv[..., 0])
    a0.imshow(np.where(sky[..., None], np.array([0.93, 0.96, 0.99]), np.nan), extent=(x0, x1, y1, y0), zorder=0)
    a0.axhline(y_hor, color=C["gray"], lw=1.2)
    cmap = matplotlib.colors.ListedColormap(plt.get_cmap("viridis")(np.linspace(0, 0.82, 256)))
    lod_lo, lod_hi = -2.0, 6.0
    rows = [1035, 945, 855, 765, 675, 585, 495, 425]
    xs = [960, 1128, 1296, 1464, 1632, 1800]
    L = 74.0  # drawn major-axis length in pixels (all ellipses normalized to the same length)
    for py in rows:
        for px in xs:
            M, m, th, d = footprint(px, py)
            col = cmap((np.clip(np.log2(M), lod_lo, lod_hi) - lod_lo) / (lod_hi - lod_lo))
            a0.add_patch(Ellipse((px, py), L, max(L * m / M, 3.0), angle=-th, fc=col, ec=col, lw=0.6, zorder=3))
    for px, col in cols.items():
        a0.axvline(px, color=col, ls="--", lw=2, zorder=2)
        a0.text(px + (8 if px == 960 else 0), y0 + 18, f"$x={px}$", color=col, fontsize=13,
                ha="left" if px == 960 else "center", va="top", zorder=4,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a0.set_xlim(x0, x1)
    a0.set_ylim(y1, y0)
    a0.set_aspect("equal")
    a0.set_xticks([960, 1440, 1920])
    a0.set_yticks([540, 1080])
    a0.tick_params(labelsize=12)
    a0.grid(False)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(lod_lo, lod_hi))
    cb = fig.colorbar(sm, ax=a0, orientation="horizontal", fraction=0.05, pad=0.09, aspect=30)
    cb.set_label(r"$\log_2\sigma_{\max}$", fontsize=14)
    cb.ax.tick_params(labelsize=12)
    # right: three quantities against distance along the two columns
    a1 = fig.add_subplot(gs[0, 1])
    a2 = fig.add_subplot(gs[1, 1], sharex=a1)
    a3 = fig.add_subplot(gs[2, 1], sharex=a1)
    for px, col in cols.items():
        py = np.linspace(1079.5, y_hor + 4, 1500)
        M, m, th, d = footprint(np.full_like(py, px), py)
        keep = d <= 64
        M, m, th, d = M[keep], m[keep], th[keep], d[keep]
        iso, ani = np.log2(M), lod_aniso(M, m)
        a1.plot(d, iso, color=col, lw=2.6)
        a1.plot(d, ani, color=col, lw=2.2, ls="--")
        if px == 960:
            a1.fill_between(d, ani, iso, color=col, alpha=0.12, lw=0)
        a2.plot(d, M / m, color=col, lw=2.6)
        a3.plot(d, th, color=col, lw=2.6)
    a1.text(4.2, 5.6, r"$\log_2\sigma_{\max}$", fontsize=13, ha="center")
    a1.text(62, -4.0, r"$\log_2\max(\sigma_{\min},\,\sigma_{\max}/16)$", fontsize=12, ha="right", va="bottom")
    a1.set_ylabel("LOD", fontsize=14)
    a1.set_ylim(-4.2, 9.5)
    a2.axhline(16, color=C["gray"], ls=":", lw=1.6)
    a2.text(2.05, 17.5, "16", fontsize=12, color=C["gray"], va="bottom")
    a2.set_yscale("log", base=2)
    a2.set_yticks([1, 4, 16, 64])
    a2.set_yticklabels(["1", "4", "16", "64"])
    a2.set_ylabel(r"$\sigma_{\max}/\sigma_{\min}$", fontsize=14)
    a3.set_ylim(20, 110)
    a3.set_yticks([30, 60, 90])
    a3.set_ylabel(r"$\theta$ (°)", fontsize=14)
    a3.set_xscale("log", base=2)
    a3.set_xticks([2, 4, 8, 16, 32, 64])
    a3.set_xticklabels(["2", "4", "8", "16", "32", "64"])
    a3.set_xlim(1.8, 66)
    a3.set_xlabel(r"$d$ (m)", fontsize=14)
    for a in (a1, a2):
        plt.setp(a.get_xticklabels(), visible=False)
    for a in (a1, a2, a3):
        a.tick_params(labelsize=13)
    save(fig, OUT / "02-texture-footprint.svg")


# ---------------------------------------------------------------- 6. OLAT relighting (entry 15)
def fibonacci_sphere(n):
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(phi), r * np.sin(phi), z], axis=1)


SUN = np.array([0.5, 0.3, 0.81]) / np.linalg.norm([0.5, 0.3, 0.81])


def env(w):
    """Sky gradient plus a sharp sun lobe (radiance), the environment of the post's snippet."""
    return 0.3 + 0.7 * np.clip(w[..., 2], 0, None) + 40 * np.exp(60 * (w @ SUN - 1))


def olat_weights(lights, dirs, L, dw):
    cell = np.argmax(dirs @ lights.T, axis=1)  # nearest light of each dense direction
    return np.bincount(cell, weights=L, minlength=len(lights)) * dw


def fig_olat():
    dirs = fibonacci_sphere(20000)
    L, dw = env(dirs), 4 * np.pi / len(dirs)
    # relative error over 400 surface normals, exactly as in the post's snippet
    normals = fibonacci_sphere(400)
    reference = np.clip(normals @ dirs.T, 0, None) @ L * dw / np.pi
    Ks = np.array([4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048])
    errs = []
    for K in Ks:
        lights = fibonacci_sphere(int(K))
        relit = np.clip(normals @ lights.T, 0, None) / np.pi @ olat_weights(lights, dirs, L, dw)
        errs.append(np.sqrt(np.mean((relit - reference) ** 2) / np.mean(reference ** 2)))
    errs = np.array(errs)
    print("   OLAT relative RMSE:", {int(k): f"{100 * e:.2f}%" for k, e in zip(Ks, errs)})
    # sphere images: orthographic view from +y (right = -x, up = +z)
    R = 121
    g = np.linspace(-1, 1, R)
    U, V = np.meshgrid(g, -g)
    inside = U ** 2 + V ** 2 < 1
    Nimg = np.stack([-U[inside], np.sqrt(1 - U[inside] ** 2 - V[inside] ** 2), V[inside]], 1)
    ref_img = np.concatenate([np.clip(Nimg[i:i + 2000] @ dirs.T, 0, None) @ L for i in range(0, len(Nimg), 2000)]) * dw / np.pi

    def to_img(vals):
        out = np.full((R, R), np.nan)
        out[inside] = vals
        return out

    def relit_img(K):
        lights = fibonacci_sphere(K)
        w = olat_weights(lights, dirs, L, dw)
        return np.clip(Nimg @ lights.T, 0, None) / np.pi @ w, lights, w

    expo = ref_img.max()
    tone = lambda v: np.clip(v / expo, 0, 1) ** (1 / 2.2)  # noqa: E731
    relit16, lights16, w16 = relit_img(16)
    relit256, _, _ = relit_img(256)
    order = np.argsort(-w16)[:4]

    fig = plt.figure(figsize=(10, 8.8))
    gs = GridSpec(3, 12, figure=fig, height_ratios=[1.25, 0.95, 1.05], hspace=0.62, wspace=0.6)
    # environment map in latitude-longitude form, with the 16 light directions and their cells
    a_env = fig.add_subplot(gs[0, 0:7])
    lon = np.linspace(-np.pi, np.pi, 361)
    lat = np.linspace(np.pi / 2, -np.pi / 2, 181)
    LO, LA = np.meshgrid(lon, lat)
    W = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1)
    a_env.imshow(np.log10(env(W)), extent=(-180, 180, -90, 90), cmap="magma", vmin=-0.7, vmax=1.75, aspect="auto")
    cell = np.argmax(W @ lights16.T, axis=-1)
    a_env.contour(np.degrees(LO), np.degrees(LA), cell, levels=np.arange(16) + 0.5, colors="white", linewidths=0.7, alpha=0.7)
    llon, llat = np.degrees(np.arctan2(lights16[:, 1], lights16[:, 0])), np.degrees(np.arcsin(lights16[:, 2]))
    a_env.scatter(llon, llat, s=25 + 60 * w16 / w16.max(), c="white", edgecolor=C["dark"], lw=0.8, zorder=3)
    for rank, k in enumerate(order):
        a_env.text(llon[k] + 6, llat[k] + 5, f"{rank + 1}", color="white", fontsize=13, fontweight="bold", zorder=4)
    a_env.set_xticks([-180, -90, 0, 90, 180])
    a_env.set_yticks([-90, 0, 90])
    a_env.tick_params(labelsize=11)
    a_env.set_title(r"$L_{\rm env}(\omega)$, $K=16$", fontsize=14)
    a_env.grid(False)
    panel_label(a_env, "(a)")
    # error against the number of lights
    a_err = fig.add_subplot(gs[0, 8:12])
    a_err.loglog(Ks, 100 * errs, "o-", color=C["a"], lw=2.4, ms=6)
    for K in (16, 64, 256):
        e = 100 * errs[list(Ks).index(K)]
        a_err.annotate(f"{e:.1f}%" if e >= 1 else f"{e:.2f}%", (K, e), (K * 1.25, e * 1.45), fontsize=12.5,
                       color=C["a"])
    a_err.set_xlabel("$K$")
    a_err.set_ylabel(r"$\|I_K-I\|\,/\,\|I\|$ (%)", fontsize=13)
    a_err.set_xticks([4, 16, 64, 256, 1024])
    a_err.set_xticklabels(["4", "16", "64", "256", "1024"])
    a_err.tick_params(labelsize=11)
    panel_label(a_err, "(b)")
    # four OLAT bases (the brightest cells), each with its weight
    for j, k in enumerate(order):
        ax = fig.add_subplot(gs[1, 3 * j:3 * j + 3])
        basis = np.clip(Nimg @ lights16[k], 0, None)  # max(0, n.l_k), shown relative to 1/pi
        ax.imshow(to_img(basis ** (1 / 2.2)), cmap="gray", vmin=0, vmax=1, extent=(-1, 1, -1, 1))
        ax.add_patch(Circle((0, 0), 1, fill=False, ec=C["gray"], lw=1))
        ax.set_title(rf"$\mathrm{{OLAT}}_{{{j + 1}}}$,  $w={w16[k]:.2f}$", fontsize=13)
        ax.axis("off")
        if j == 0:
            panel_label(ax, "(c)", x=-0.04, y=1.1)
    # relit with 16 and 256 lights, and the dense reference
    titles = [r"$\sum_k w_k\,\mathrm{OLAT}_k$, $K=16$", r"$K=256$", r"$\frac{1}{\pi}\int L\,\max(0,n\cdot\omega)\,d\omega$"]
    for j, (vals, title) in enumerate(zip([relit16, relit256, ref_img], titles)):
        ax = fig.add_subplot(gs[2, 4 * j:4 * j + 4])
        ax.imshow(to_img(tone(vals)), cmap="gray", vmin=0, vmax=1, extent=(-1, 1, -1, 1))
        ax.add_patch(Circle((0, 0), 1, fill=False, ec=C["gray"], lw=1))
        ax.set_title(title, fontsize=13)
        ax.axis("off")
        if j == 0:
            panel_label(ax, "(d)", x=-0.1, y=1.1)
    save(fig, OUT / "02-olat-relighting.svg")


# ---------------------------------------------------------------- 7. rank calibration (entry 27, toy)
def norm_cdf(x):
    return 0.5 * (1 + np.vectorize(math.erf)(np.asarray(x) / math.sqrt(2)))


def p_outside(s, N=16):
    """P(real outcome outside all N samples), real ~ N(0, 1), samples ~ N(0, s^2): 2 * E[Phi(y/s)^N]."""
    y = np.linspace(-9, 9, 6001)
    phi = np.exp(-0.5 * y * y) / math.sqrt(2 * math.pi)
    return 2 * np.trapezoid(phi * norm_cdf(y / s) ** N, y)


def fig_rank():
    N, M = 16, 100_000
    rng = np.random.default_rng(0)
    y = rng.standard_normal(M)
    models = [(r"$s=1$", 0.0, 1.0, C["y"], "o"), (r"$s=0.5$", 0.0, 0.5, C["x"], "s"), (r"$b=0.5$", 0.5, 1.0, C["z"], "^")]
    fig, (a0, a1) = plt.subplots(1, 2, figsize=(10, 4.3), gridspec_kw=dict(width_ratios=[1.05, 1.0], wspace=0.32))
    for name, b, s, col, mk in models:
        x = b + s * rng.standard_normal((M, N))
        rank = (x < y[:, None]).sum(1)
        hist = np.bincount(rank, minlength=N + 1) / M
        a0.plot(np.arange(N + 1), hist, marker=mk, color=col, lw=2, ms=6, label=name)
        print(f"   rank: {name:10s} end bins {hist[0]:.3f} / {hist[N]:.3f}, middle {hist[N // 2]:.3f}")
    a0.axhline(1 / (N + 1), color=C["gray"], ls="--", lw=1.6)
    a0.text(10, 1 / (N + 1) + 0.006, "1/17", fontsize=13, color=C["gray"], ha="center")
    a0.set_xticks([0, 4, 8, 12, 16])
    a0.set_xlabel(r"$r$")
    a0.set_ylabel(r"$P(r)$")
    a0.set_ylim(0, 0.255)
    a0.legend(loc="upper center", fontsize=13, frameon=False, ncol=3, handlelength=1.4, columnspacing=1.0)
    panel_label(a0, "(a)")
    ss = np.linspace(0.12, 1.25, 120)
    exact = np.array([p_outside(s, N) for s in ss])
    assert abs(p_outside(1.0, N) - 2 / (N + 1)) < 1e-6
    s_mc = np.array([1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.2])
    mc = []
    for s in s_mc:
        x = s * rng.standard_normal((M, N))
        rank = (x < y[:, None]).sum(1)
        mc.append(np.mean((rank == 0) | (rank == N)))
    print("   rank: P(outside) MC", dict(zip(s_mc.tolist(), np.round(100 * np.array(mc), 1).tolist())))
    lo, hi = 0.28, 0.61
    s_lo = np.interp(lo, exact[::-1], ss[::-1])
    s_hi = np.interp(hi, exact[::-1], ss[::-1])
    print(f"   rank: exact curve crosses 28% at s={s_lo:.3f} and 61% at s={s_hi:.3f}")
    a1.axhspan(100 * lo, 100 * hi, color=C["x"], alpha=0.1, lw=0)
    a1.text(1.22, 100 * (lo + hi) / 2, "28–61%", color=C["x"], fontsize=14, ha="right", va="center")
    a1.axhline(100 * 2 / (N + 1), color=C["gray"], ls="--", lw=1.6)
    a1.text(0.985, 100 * 2 / (N + 1) - 1.5, "2/17 = 11.8%", color=C["gray"], fontsize=13, ha="right", va="top")
    a1.plot(ss, 100 * exact, color=C["a"], lw=2.6)
    a1.plot(s_mc, 100 * np.array(mc), "o", color=C["dark"], ms=6, zorder=4)
    for sv, pv in [(s_lo, lo), (s_hi, hi)]:
        a1.plot([sv, sv], [0, 100 * pv], color=C["x"], ls=":", lw=1.6)
        a1.text(sv, 1.5, f"{sv:.2f}", color=C["x"], fontsize=12.5, ha="center", va="bottom",
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"))
    a1.set_xlim(0.12, 1.25)
    a1.set_ylim(0, 90)
    a1.set_xlabel(r"$s$")
    a1.set_ylabel(r"$P(r\in\{0,16\})$ (%)")
    panel_label(a1, "(b)")
    save(fig, OUT / "02-rank-calibration.svg")


# ---------------------------------------------------------------- 8. contact gradients (entry 34, toy)
# A 1-D toy of my own, not NablaPO's engine, tasks or data: a ball of mass 1 starts at height h0 ~ U(0.3, 1.5) m
# with launch speed v0 = a + b*h0, a two-parameter "policy" theta = (a, b). The ground is a Hunt-Crossley contact,
# f = max(0, k*d*(1 - 0.1*v)) with penetration d = -y, continuous at contact onset. Semi-implicit Euler with
# dt = 1 ms over T = 1.2 s; the loss of one sample is (y_T - 0.8)^2. Per-sample gradients come from forward-mode
# sensitivities through all 1,200 steps, so they are the exact gradients of the discrete simulator.
CG_G, CG_DT, CG_ALPHA, CG_T, CG_YSTAR = 9.81, 1e-3, 0.1, 1.2, 0.8
CG_THETA = np.array([1.0, 0.5])
CG_KS = (1e3, 1e4, 1e5)  # ground stiffness, N/m
CG_COL = {1e3: C["y"], 1e4: C["b"], 1e5: C["x"]}
CG_BATCH = (16, 64, 256, 1024)


def ball_rollout(h0, v0, k, dt=CG_DT):
    """Final height y_T and its exact derivative dy_T/dv0 (forward-mode sensitivities through every step)."""
    y, v = np.array(h0, float), np.array(v0, float)
    dy, dv = np.zeros_like(y), np.ones_like(y)
    for _ in range(int(round(CG_T / dt))):
        d = -y
        c = k * (1 - CG_ALPHA * v)
        raw = c * d
        on = (d > 0) & (raw > 0)
        f = np.where(on, raw, 0.0) - CG_G
        df = np.where(on, -c * dy - (k * CG_ALPHA) * d * dv, 0.0)  # d(raw) = c*dd - k*alpha*d*dv, dd = -dy
        v = v + dt * f
        dv = dv + dt * df
        y = y + dt * v
        dy = dy + dt * dv
    return y, dy


def per_sample_grads(theta, h0, k):
    """Exact per-sample gradients of (y_T - 0.8)^2 with respect to theta = (a, b), and the losses."""
    yT, dyT = ball_rollout(h0, theta[0] + theta[1] * h0, k)
    r = yT - CG_YSTAR
    gv = 2 * r * dyT
    return np.stack([gv, gv * h0], 1), r ** 2


def clip_to_median(g, kappa):
    """Scale every per-sample gradient whose norm exceeds kappa times the batch median down to that norm."""
    nrm = np.linalg.norm(g, axis=1)
    return g * np.minimum(1.0, kappa * np.median(nrm) / np.maximum(nrm, 1e-12))[:, None]


def mean_loss(theta, h0, k):
    return np.mean((ball_rollout(h0, theta[0] + theta[1] * h0, k)[0] - CG_YSTAR) ** 2)


def fd_reference(theta, h0, k, h=1e-2):
    """Central finite differences of the mean loss over all heights (common random numbers)."""
    g = []
    for i in range(2):
        e = np.zeros(2)
        e[i] = h
        g.append((mean_loss(theta + e, h0, k) - mean_loss(theta - e, h0, k)) / (2 * h))
    return np.array(g)


def angle_deg(u, v):
    c = u @ v / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-300)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))))


def fig_contact_gradients():
    # (a) per-sample loss against v0 for h0 = 1 m, with a quadratic fit
    v0 = np.linspace(1.40, 1.60, 4001)
    ripple = {}
    for k in (1e3, 1e5):
        yT, dy = ball_rollout(np.full_like(v0, 1.0), v0, k)
        loss, slope = (yT - CG_YSTAR) ** 2, 2 * (yT - CG_YSTAR) * dy
        fit = np.polyfit(v0, loss, 2)
        ripple[k] = (loss, np.polyval(fit, v0))
        print(f"   contact (a) k={k:.0e}: residual max {np.abs(loss - ripple[k][1]).max():.2e}, exact slope median "
              f"|.| {np.median(np.abs(slope)):.3g}, sign changes {int(np.sum(np.diff(np.sign(slope)) != 0))}, "
              f"fit slope at 1.5 {np.polyval(np.polyder(fit), 1.5):.3g}")
    # (b), (c): 65,536 heights per stiffness; the random stream follows the prototype the post quotes
    rng = np.random.default_rng(0)
    norms, angles = {}, {}
    for k in CG_KS:
        h0 = rng.uniform(0.3, 1.5, 65536)
        g, _ = per_sample_grads(CG_THETA, h0, k)
        ref = fd_reference(CG_THETA, h0, k)
        nrm = np.linalg.norm(g, axis=1)
        norms[k] = nrm
        snr = np.linalg.norm(ref) / np.sqrt(np.trace(np.cov(g.T)))
        print(f"   contact (b) k={k:.0e}: |g| median {np.median(nrm):.3g} p99 {np.quantile(nrm, 0.99):.3g}, "
              f"P(|g| > 3 med) {np.mean(nrm > 3 * np.median(nrm)):.3f}, SNR {snr:.4f} (B for SNR 1: {1 / snr ** 2:.0f}), "
              f"pathwise mean vs FD reference {angle_deg(g.mean(0), ref):.2f} deg")
        for kappa in (1.0, 3.0, 10.0):
            gc = clip_to_median(g, kappa).mean(0)
            print(f"      clipped mean of all samples, kappa={kappa:g}: {angle_deg(gc, ref):6.1f} deg from the reference,"
                  f" {np.linalg.norm(gc) / np.linalg.norm(ref):.2f} x its norm")
        res = {}
        for B in CG_BATCH:
            am, a1, a3 = [], [], []
            for _ in range(1000):
                gb = g[rng.integers(0, len(h0), B)]
                am.append(angle_deg(gb.mean(0), ref))
                a1.append(angle_deg(clip_to_median(gb, 1.0).mean(0), ref))
                a3.append(angle_deg(clip_to_median(gb, 3.0).mean(0), ref))
            res[B] = (np.median(am), np.median(a1), np.median(a3))
        angles[k] = res
        print("      median angle mean / kappa=1 / kappa=3 by B:",
              {B: tuple(round(float(x), 1) for x in r) for B, r in res.items()})

    fig = plt.figure(figsize=(10, 8.4))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.25], hspace=0.42, wspace=0.34)
    a0 = fig.add_subplot(gs[0, :])
    for k in (1e3, 1e5):
        loss, trend = ripple[k]
        a0.plot(v0, loss, color=CG_COL[k], lw=1.8, label=rf"$k=10^{{{int(np.log10(k))}}}$")
        a0.plot(v0, trend, color=C["dark"], lw=1.6, ls="--")
    a0.plot([], [], color=C["dark"], lw=1.6, ls="--", label=r"$p_2(v_0)$")
    a0.set_xlim(1.40, 1.60)
    a0.set_xticks([1.40, 1.45, 1.50, 1.55, 1.60])
    a0.set_xlabel(r"$v_0$ (m/s),   $h_0=1$ m")
    a0.set_ylabel(r"$\ell=(y_T-0.8)^2$")
    a0.legend(loc="upper right", fontsize=13, frameon=False, ncol=3, handlelength=1.6, columnspacing=1.2)
    a0.set_ylim(0.06, 0.2)
    panel_label(a0, "(a)", x=-0.01)
    # (b) complementary CDF of the per-sample gradient norms, with the clipping thresholds
    a1 = fig.add_subplot(gs[1, 0])
    for k in CG_KS:
        x = np.sort(norms[k])
        ccdf = 1.0 - np.arange(len(x)) / len(x)
        a1.loglog(x, ccdf, color=CG_COL[k], lw=2.4, label=rf"$k=10^{{{int(np.log10(k))}}}$")
        med = np.median(x)
        for kappa, mk in ((1, "o"), (3, "^")):
            a1.plot(kappa * med, np.mean(x > kappa * med), mk, color=CG_COL[k], ms=9, mec="white", mew=1.2, zorder=4)
    a1.plot([], [], "o", color=C["gray"], ms=8, label=r"$\kappa=1$")
    a1.plot([], [], "^", color=C["gray"], ms=8, label=r"$\kappa=3$")
    a1.set_xlim(1e-3, 1e3)
    a1.set_ylim(1e-5, 1.5)
    a1.set_xticks([1e-2, 1e0, 1e2])
    a1.set_xlabel(r"$\| g_i \|$")
    a1.set_ylabel(r"$P(\| g \| > x)$")
    a1.legend(loc="lower left", fontsize=12, frameon=False, handlelength=1.2, labelspacing=0.3)
    panel_label(a1, "(b)")
    # (c) median angle between a batch gradient and the reference, against batch size
    a2 = fig.add_subplot(gs[1, 1])
    Bs = np.array(CG_BATCH)
    styles = [("-", "o"), ("--", "s"), (":", "^")]
    for k, which in ((1e5, (0, 1, 2)), (1e3, (0, 1))):
        for j in which:
            ls, mk = styles[j]
            a2.plot(Bs, [angles[k][B][j] for B in CG_BATCH], ls=ls, marker=mk, color=CG_COL[k], lw=2.2, ms=7)
    for j, lab in enumerate((r"$\bar g$", r"$\bar g_{\kappa=1}$", r"$\bar g_{\kappa=3}$")):
        ls, mk = styles[j]
        a2.plot([], [], ls=ls, marker=mk, color=C["dark"], lw=2.0, ms=7, label=lab)
    a2.text(1024 * 1.12, angles[1e5][1024][0], r"$10^5$", color=CG_COL[1e5], fontsize=13, va="center")
    a2.text(1024 * 1.12, (angles[1e3][1024][0] + angles[1e3][1024][1]) / 2, r"$10^3$", color=CG_COL[1e3], fontsize=13,
            va="center")
    a2.set_xscale("log", base=2)
    a2.set_xticks(list(CG_BATCH))
    a2.set_xticklabels([str(B) for B in CG_BATCH])
    a2.set_xlim(12, 1700)
    a2.set_ylim(-5, 112)
    a2.set_yticks([0, 30, 60, 90])
    a2.set_xlabel("$B$")
    a2.set_ylabel(r"$\angle(\hat g_B,\,\nabla_\theta\,\mathbb{E}\,\ell)$ (°)")
    a2.legend(loc="upper right", fontsize=12, frameon=False, ncol=3, handlelength=2.0, columnspacing=0.8,
              bbox_to_anchor=(1.0, 1.02))
    panel_label(a2, "(c)")
    save(fig, OUT / "02-contact-gradients.svg")


# ---------------------------------------------------------------- 9. explorer data (assets/js/widgets)
def write_explorer_data():
    code = {"representation": "R", "rendering": "N", "geometry": "G", "simulation": "S", "animation": "A", "interaction": "I"}
    q = lambda s: json.dumps(s, ensure_ascii=True)  # noqa: E731  (ASCII only: non-ASCII becomes \uXXXX)
    rows = []
    for p in sorted(PAPERS, key=lambda p: p["n"]):
        tags = {code[t] for t in p["cg"]}
        f = [f"n: {p['n']}", f"c: {p['cat']}", f"t: {q(p['title'])}", f"a: {q(p['authors'])}", f"v: {q(p['venue'])}",
             f"d: {q(p['date'])}", f"g: {q(''.join(k for k in 'RNGSAI' if k in tags))}", f"u: AX + {q(p['arxiv'])}"]
        for key, js in (("code", "code"), ("project", "proj"), ("doi", "doi")):
            if p.get(key):
                f.append(f"{js}: {q(p[key])}")
        rows.append("      { " + ", ".join(f) + ",\n        s: " + q(p["summary"]) + " }")
    text = f"""// Paper Digest explorer, issue {DATA['issue']:02d} (first versions {DATA['window'][0]} to {DATA['window'][1]}): this issue's data.
// Generated by bin/figures/paper-digest/paper_digest_{DATA['issue']:02d}.py from data/{DATA['issue']:02d}-papers.json; edit the JSON and
// rerun the script instead of editing this file. Embed with widget.liquid, name="paper-digest-explorer-{DATA['issue']:02d}".
// This file registers the data in window.PaperDigestExplorer and loads the shared explorer,
// paper-digest-explorer.js, from the same folder (unless it is already on the page).
(function () {{
  "use strict";
  var NAME = "paper-digest-explorer-{DATA['issue']:02d}";
  var AX = "https://arxiv.org/abs/";
  var R = window.PaperDigestExplorer = window.PaperDigestExplorer || {{}};
  R.data = R.data || {{}};
  R.data[NAME] = {{
    issue: {DATA['issue']}, start: {q(DATA['window'][0])}, end: {q(DATA['window'][1])},
    // g: connection to CG. R representation, N rendering, G geometry, S simulation, A animation, I interaction.
    papers: [
{(',' + chr(10)).join(rows)}
    ]
  }};
  if (typeof R.mountAll === "function") {{ R.mountAll(); return; }}
  if (R.loading) return;
  var me = document.currentScript;
  if (!me || !me.src) return;
  R.loading = true;
  var s = document.createElement("script");
  s.src = me.src.replace(/[^\\/?#]*([?#].*)?$/, "paper-digest-explorer.js");
  document.head.appendChild(s);
}})();
"""
    text.encode("ascii")  # fails loudly if anything non-ASCII slipped through
    WIDGET.write_text(text, encoding="ascii")
    print("wrote", WIDGET)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig_overview()
    fig_matrix()
    fig_timeline()
    fig_corotated()
    fig_footprint()
    fig_olat()
    fig_rank()
    fig_contact_gradients()
    write_explorer_data()
