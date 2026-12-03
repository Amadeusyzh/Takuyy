"""Figures for world-models post 06 (world models in 2026: a year of top-venue research, and ten ideas).

    python3 bin/figures/world-models/world_models_06.py                  # all figures, a few minutes on a CPU
    python3 bin/figures/world-models/world_models_06.py fig_drift fig_year  # some figures (function names)

Needs numpy and matplotlib only. Writes assets/img/blog/world-models/06-*.svg.

Data figures. The counts are papers covered in the post (the survey records as of 2026-12-03: 204 world-model
papers; the 5 graphics papers kept as context are left out), not venue statistics.
  06-year-at-a-glance_{en,zh,ja}  venue x main direction, with totals per venue (by status) and per direction
  06-timeline_{en,zh,ja}          month of the first arXiv version (v1) of the 203 covered papers that have one:
                                  stacked by status, and direction x month
  06-landmarks_{en,zh,ja}         v1 date, direction and status of 18 landmark works (arXiv API, 2026-12-03)
  06-ideas-map_{en,zh,ja}         the ten ideas: impact x feasibility, novelty, papers cited, all four scores
Mechanism figures (real NumPy toy runs; numbers quoted in the post must be the values this script prints):
  06-drift                        teacher forcing vs noise augmentation: off-manifold and on-manifold drift
  06-memory-retrieval_{en,zh,ja}  which past frames four retrieval rules bring back on a revisit
  06-latent-vs-pixel              reconstruction (PCA) vs predictive (CCA, a linear JEPA) latents with a distractor
  06-action-influence             expert-only data vs a few exploratory episodes: controllability and I(a; s' | s)
"""
import sys

from wm_common import *  # noqa: F401,F403  (numpy as np, plt, C, LANGS, label, save, out, FancyBboxPatch, ...)
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle

# ============================================================ shared data
# Ten directions (one main direction per paper). primary = main direction, any = main or secondary.
DIRS = [  # key, EN, ZH, JA, colour, primary, any
    ("interactive", "interactive video", "交互式视频", "インタラクティブ動画", C["b"], 21, 32),
    ("memory", "memory & drift", "记忆与漂移", "記憶とドリフト", C["z"], 25, 40),
    ("explicit", "3D/4D worlds", "3D/4D 世界", "3D/4D 世界", C["y"], 30, 44),
    ("latent", "latent / JEPA / MBRL", "隐空间 / JEPA / MBRL", "潜在 / JEPA / MBRL", C["a"], 24, 33),
    ("robot", "robot learning", "机器人学习", "ロボット学習", C["x"], 42, 61),
    ("driving", "driving", "自动驾驶", "自動運転", "#8c564b", 10, 13),
    ("physics", "physics & causality", "物理与因果", "物理と因果", C["c"], 12, 27),
    ("eval", "evaluation", "评测", "評価", "#e377c2", 27, 34),
    ("efficiency", "efficiency & real time", "效率与实时", "効率とリアルタイム", "#bcbd22", 4, 15),
    ("theory", "theory", "理论", "理論", C["gray"], 9, 15),
]
DIR_COLOR = {d[0]: d[4] for d in DIRS}


def dir_name(key, lang):
    d = next(d for d in DIRS if d[0] == key)
    return label(lang, d[1], d[2], d[3])


VENUES = [  # label, family, published, accepted (the 204 world-model papers only)
    ("NeurIPS 2025", "ml", 16, 0), ("ICLR 2026", "ml", 18, 0), ("ICML 2026", "ml", 19, 0),
    ("NeurIPS 2026", "ml", 0, 21), ("TMLR 2026", "ml", 2, 0),
    ("AAAI 2026", "vision", 1, 0), ("WACV 2026", "vision", 1, 0), ("CVPR 2026", "vision", 21, 0),
    ("CVPR 2026 Findings", "vision", 1, 0), ("ECCV 2026", "vision", 12, 0),
    ("SIGGRAPH Asia 2025", "graphics", 5, 0), ("Eurographics 2026", "graphics", 2, 0),
    ("SIGGRAPH 2026", "graphics", 7, 0), ("SIGGRAPH Asia 2026", "graphics", 6, 7),   # Lyra 2.0 published 30 Nov 2026
    ("ICRA 2026", "robotics", 0, 2), ("RSS 2026", "robotics", 10, 0), ("IROS 2026", "robotics", 0, 2),
    ("CoRL 2026", "robotics", 0, 21), ("arXiv", "preprint", 0, 0),
]
FAMILY = {"ml": ("ML", "机器学习", "機械学習"), "vision": ("vision", "视觉", "ビジョン"),
          "graphics": ("graphics", "图形学", "グラフィックス"), "robotics": ("robotics", "机器人", "ロボティクス"),
          "preprint": ("preprint", "预印本", "プレプリント")}
# rows = DIRS order, columns = VENUES order; papers whose main direction is the row
COUNTS = np.array([
    [4, 1, 2, 2, 0, 0, 0, 2, 1, 1, 0, 0, 0, 2, 0, 0, 0, 0, 6],
    [4, 1, 3, 2, 0, 0, 0, 4, 0, 4, 1, 0, 1, 2, 0, 0, 0, 0, 3],
    [0, 2, 0, 2, 0, 1, 0, 4, 0, 2, 4, 2, 6, 6, 0, 0, 0, 0, 1],
    [1, 5, 6, 4, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 2, 3],
    [2, 2, 1, 5, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 9, 2, 15, 4],
    [1, 1, 0, 2, 0, 0, 0, 2, 0, 2, 0, 0, 0, 0, 0, 0, 0, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 6, 0, 0, 0, 0, 0, 2, 0, 0, 0, 1, 2],
    [1, 4, 3, 3, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 2, 9],
    [2, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
    [0, 2, 4, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
])

# Five venue labels are not stated on arXiv. The survey records (and COUNTS / V1_MONTHLY) count them at their venue.
# A check on 2026-12-03 confirmed them on the venues' own sites (NeurIPS 2026 poster pages and schedule; ICLR 2026
# virtual site and proceedings, seen through search results) and on a mirror of OpenReview, so the post now counts
# them at their venue: UNCONFIRMED_AS_PREPRINT = False. With True the figures would count them as preprints (the
# earlier setting; the post's counts in section 1 and tables 2.1 and 2.2 must then change with it).
# Entries: name, venue column, status in the records, main direction, v1 month index.
UNCONFIRMED_VENUE = [
    ("Code World Models for General Game Playing", "ICLR 2026", "published", "theory", 9),    # v1 2025-10
    ("Cambrian-S", "ICLR 2026", "published", "eval", 10),                                    # v1 2025-11
    ("Solaris", "NeurIPS 2026", "accepted", "interactive", 13),                              # v1 2026-02
    ("LeWorldModel", "NeurIPS 2026", "accepted", "latent", 14),                              # v1 2026-03
    ("Fast-WAM", "NeurIPS 2026", "accepted", "robot", 14),                                   # v1 2026-03
]
UNCONFIRMED_AS_PREPRINT = False


def venue_data():
    """COUNTS and VENUES, with the unconfirmed venue labels moved to the preprint column if requested."""
    counts, venues = COUNTS.copy(), [list(v) for v in VENUES]
    if UNCONFIRMED_AS_PREPRINT:
        names, keys = [v[0] for v in VENUES], [d[0] for d in DIRS]
        for _, ven, st, key, _ in UNCONFIRMED_VENUE:
            i, j = keys.index(key), names.index(ven)
            counts[i, j] -= 1
            counts[i, -1] += 1
            venues[j][2 if st == "published" else 3] -= 1
    return counts, [tuple(v) for v in venues]


STATUS_STYLE = {  # face colour, hatch, edge colour
    "published": ("#5a5a5a", None, "#5a5a5a"),
    "accepted": ("white", "////", "#5a5a5a"),
    "preprint": ("#d4d4d4", None, "#9a9a9a"),
}
HEAT = LinearSegmentedColormap.from_list("wm06", ["#ece4f6", "#b39ad6", C["a"], "#3b1d66"])


def status_name(s, lang, short=False):
    if s == "accepted" and not short:
        return label(lang, "accepted (not yet in proceedings)", "已接收（尚未进入论文集）", "採択（論文集に未収録）")
    return {"published": label(lang, "published", "已发表", "出版済み"),
            "accepted": label(lang, "accepted", "已接收", "採択"),
            "preprint": label(lang, "preprint", "预印本", "プレプリント")}[s]


def _lum(col):
    from matplotlib.colors import to_rgb
    c = np.array(to_rgb(col))
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ink_on(col):
    """Text colour (white or dark) with the higher WCAG contrast on a cell of colour `col`."""
    L = _lum(col)
    return "white" if (1.05 / (L + 0.05)) > ((L + 0.05) / (_lum(C["dark"]) + 0.05)) else C["dark"]


def text_w(fig, s, fs, **kw):
    """Width of a text in inches (measured with the figure's renderer)."""
    t = fig.text(0, 0, s, fontsize=fs, **kw)
    w = t.get_window_extent(renderer=fig.canvas.get_renderer()).width / fig.dpi
    t.remove()
    return w


# ============================================================ 1. the year at a glance
def fig_year(lang):
    """Venues (rows, grouped by community) x main direction (columns); totals per venue by status (right) and per
    direction (bottom). Drawn in inch coordinates so that the layout adapts to the label lengths of each language."""
    T_ = lambda en, zh, ja: label(lang, en, zh, ja)
    counts, venues = venue_data()
    M = counts.T                                    # venues x directions
    nv, nd = M.shape
    assert M.sum() == 204 and [d[5] for d in DIRS] == list(M.sum(0))
    assert all(M[i].sum() == p + a for i, (_, f, p, a) in enumerate(venues) if f != "preprint")
    fs, fs_cell = 13, 12.5
    cw, rh, gap = 0.45, 0.34, 0.14
    fig = plt.figure(figsize=(9, 11))
    vname = [T_("preprint (arXiv)", "预印本（arXiv）", "プレプリント（arXiv）") if f == "preprint" else v
             for v, f, _, _ in venues]
    Lx = 0.62 + max(text_w(fig, s, fs) for s in vname) + 0.16
    head = max(text_w(fig, dir_name(d[0], lang), fs) for d in DIRS) + 0.42
    fams = [v[1] for v in venues]
    ygap = np.cumsum([0] + [gap if fams[i] != fams[i - 1] else 0 for i in range(1, nv)])
    grid_h = nv * rh + ygap[-1]
    xr = Lx + nd * cw
    nmax = M.sum(1).max()
    sb = 1.05 / nmax                                # inches per paper in the venue bars
    W = xr + 0.25 + nmax * sb + 0.45
    H = 0.12 + head + grid_h + 0.16 + 2 * rh + 0.1
    fig.set_size_inches(W, H)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    y_top = H - 0.12 - head
    vmax = M.max()
    row_y = [y_top - (i + 1) * rh - ygap[i] for i in range(nv)]   # bottom edge of each venue row
    for i in range(nv):
        y0 = row_y[i]
        for j in range(nd):
            c = M[i, j]
            fc = "#f4f4f4" if c == 0 else HEAT((c - 1) / (vmax - 1))
            ax.add_patch(Rectangle((Lx + j * cw + 0.016, y0 + 0.016), cw - 0.032, rh - 0.032, fc=fc, ec="none"))
            if c:
                ax.text(Lx + (j + 0.5) * cw, y0 + rh / 2, str(c), ha="center", va="center", fontsize=fs_cell,
                        color=ink_on(fc))
        ax.text(Lx - 0.14, y0 + rh / 2, vname[i], ha="right", va="center", fontsize=fs)
        # papers per venue, stacked by status
        name, fam, pub, acc = venues[i]
        parts = [("preprint", M[i].sum())] if fam == "preprint" else [("published", pub), ("accepted", acc)]
        xx = xr + 0.25
        for st, n in parts:
            if n:
                fc, hatch, ec = STATUS_STYLE[st]
                ax.add_patch(Rectangle((xx, y0 + 0.07), n * sb, rh - 0.14, fc=fc, ec=ec, hatch=hatch, lw=0.8))
                xx += n * sb
        ax.text(xx + 0.06, y0 + rh / 2, str(M[i].sum()), ha="left", va="center", fontsize=12.5, color=C["dark"])
    # community brackets on the left
    for fam in ("ml", "vision", "graphics", "robotics"):
        ii = [i for i in range(nv) if fams[i] == fam]
        y1, y0 = row_y[ii[0]] + rh - 0.04, row_y[ii[-1]] + 0.04
        ax.plot([0.5, 0.42, 0.42, 0.5], [y1, y1, y0, y0], color=C["gray"], lw=1.3)
        ax.text(0.24, (y0 + y1) / 2, label(lang, *FAMILY[fam]), rotation=90, ha="center", va="center", fontsize=12.5,
                color=C["dark"])
    # direction headers: colour key and rotated name
    for j, d in enumerate(DIRS):
        xc = Lx + (j + 0.5) * cw
        ax.add_patch(Rectangle((xc - 0.07, y_top + 0.08), 0.14, 0.14, fc=d[4], ec="none"))
        ax.text(xc, y_top + 0.3, dir_name(d[0], lang), rotation=90, ha="center", va="bottom", fontsize=fs)
    # totals per direction
    yb = y_top - grid_h - 0.16
    ax.plot([Lx, xr], [yb + 0.06, yb + 0.06], color="#bbbbbb", lw=1.0)
    for k, (txt, idx, col, wt) in enumerate(((T_("main direction", "主方向", "主な方向"), 5, C["dark"], "bold"),
                                             (T_("main or secondary", "主方向或次方向", "主または副の方向"), 6,
                                              "#666666", "normal"))):
        y = yb - (k + 0.5) * rh
        ax.text(Lx - 0.14, y, txt, ha="right", va="center", fontsize=12.5, color=col)
        for j, d in enumerate(DIRS):
            ax.text(Lx + (j + 0.5) * cw, y, str(d[idx]), ha="center", va="center", fontsize=12.5, color=col,
                    fontweight=wt)
    # top-left: what is counted; top-right: status key for the venue bars
    note = T_("n = 204 papers covered\nin this post, each counted\nonce under its main\ndirection; not venue totals",
              "n = 204：本文覆盖的论文\n每篇只按主方向计一次\n不是会议的论文总数",
              "n = 204：本記事で扱う論文\n各論文を主な方向で\n一度だけ数える\n発表先全体の件数ではない")
    for k, line in enumerate(note.split("\n")):
        ax.text(0.12, H - 0.3 - k * 0.24, line, ha="left", va="center", fontsize=12, color="#555555")
    lx = xr + 0.25
    ax.text(lx, H - 0.3, T_("per venue", "每个会议", "発表先ごと"), ha="left", va="center", fontsize=12.5,
            color=C["dark"])
    for k, st in enumerate(("published", "accepted", "preprint")):
        fc, hatch, ec = STATUS_STYLE[st]
        y = H - 0.68 - k * 0.36
        ax.add_patch(Rectangle((lx, y - 0.1), 0.24, 0.2, fc=fc, ec=ec, hatch=hatch, lw=0.8))
        ax.text(lx + 0.32, y, status_name(st, lang, short=True), ha="left", va="center", fontsize=12.5)
    save(fig, out(f"06-year-at-a-glance_{lang}.svg"))


# ============================================================ 2a. month of the first arXiv version
# first arXiv version (v1) per month, Jan 2025 - Dec 2026, of the 203 covered papers that have an arXiv version
# (one paper has none). December 2026 is partial (data as of 2026-12-03).
V1_MONTHLY = {
    "published": [1, 2, 1, 4, 4, 10, 2, 0, 2, 13, 8, 16, 10, 16, 11, 6, 3, 3, 1, 2, 4, 1, 0, 0],
    "accepted": [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 0, 2, 5, 3, 7, 8, 4, 0, 6, 12, 1, 1],
    "preprint": [0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 2, 4, 1, 2, 1, 2, 1, 4, 2, 1, 0, 1, 5, 1],
}
V1_BY_DIR = {
    "interactive": [0, 0, 0, 0, 2, 3, 0, 0, 0, 0, 1, 4, 1, 3, 0, 1, 0, 0, 1, 0, 1, 2, 2, 0],
    "memory": [0, 0, 0, 2, 1, 2, 0, 0, 0, 1, 4, 3, 1, 3, 1, 0, 1, 2, 0, 1, 1, 1, 0, 1],
    "explicit": [0, 0, 0, 1, 0, 1, 1, 0, 2, 4, 1, 2, 3, 0, 3, 3, 5, 0, 0, 1, 0, 3, 0, 0],
    "latent": [1, 1, 0, 0, 0, 0, 0, 0, 1, 2, 2, 3, 2, 3, 4, 1, 2, 1, 0, 0, 0, 1, 0, 0],
    "robot": [0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 5, 2, 6, 7, 0, 0, 8, 1, 0, 2, 6, 1, 1],
    "driving": [0, 0, 0, 0, 0, 1, 0, 0, 0, 2, 1, 1, 0, 0, 0, 1, 0, 0, 2, 0, 1, 0, 1, 0],
    "physics": [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 2, 1, 1, 1, 0, 2, 1, 0, 2, 0, 0, 0],
    "eval": [1, 1, 2, 1, 0, 1, 0, 0, 0, 2, 1, 3, 0, 1, 0, 3, 2, 2, 1, 1, 2, 1, 2, 0],
    "efficiency": [0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0],
    "theory": [0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 3, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0],
}
TODAY = "2026-12-03"


def month_labels(lang, ticks):
    lab = []
    for t in ticks:
        y, m = 2025 + t // 12, t % 12 + 1
        if lang == "en":
            mn = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1]
            lab.append(f"{mn}\n{y}" if m == 1 else mn)
        else:
            lab.append(f"{m}月\n{y}" if m == 1 else f"{m}月")
    return lab


def v1_status():
    v = {k: list(x) for k, x in V1_MONTHLY.items()}
    if UNCONFIRMED_AS_PREPRINT:
        for _, _, st, _, mi in UNCONFIRMED_VENUE:
            v[st][mi] -= 1
            v["preprint"][mi] += 1
    return v


def fig_timeline(lang):
    T_ = lambda en, zh, ja: label(lang, en, zh, ja)
    v1 = v1_status()
    tot = np.sum([v1[s] for s in v1], 0)
    assert tot.sum() == 203 and (np.sum([V1_BY_DIR[k] for k in V1_BY_DIR], 0) == tot).all()
    fig = plt.figure(figsize=(10, 7.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.75], hspace=0.06)
    ah = fig.add_subplot(gs[0])
    am = fig.add_subplot(gs[1], sharex=ah)
    x = np.arange(24)
    bottom = np.zeros(24)
    for st in ("published", "accepted", "preprint"):
        fc, hatch, ec = STATUS_STYLE[st]
        v = np.array(v1[st])
        ah.bar(x, v, width=0.78, bottom=bottom, color=fc, hatch=hatch, edgecolor=ec, lw=0.8,
               label=status_name(st, lang))
        bottom += v
    ah.set_ylabel(T_("papers", "论文数", "論文数"), fontsize=14)
    ah.set_ylim(0, 27)
    ah.set_yticks([0, 10, 20])
    ah.legend(loc="upper left", frameon=False, fontsize=12.5, handlelength=1.2, borderaxespad=0.1,
              title="n = 203", title_fontsize=12.5, alignment="left")
    ah.grid(axis="x", visible=False)
    ah.tick_params(labelbottom=False)
    # direction x month
    keys = [d[0] for d in DIRS]
    vmax = max(max(v) for v in V1_BY_DIR.values())
    for i, k in enumerate(keys):
        for t in range(24):
            c = V1_BY_DIR[k][t]
            fc = "#f4f4f4" if c == 0 else HEAT((c - 1) / (vmax - 1))
            am.add_patch(Rectangle((t - 0.46, i - 0.44), 0.92, 0.88, fc=fc, ec="none"))
            if c:
                am.text(t, i, str(c), ha="center", va="center", fontsize=11.5, color=ink_on(fc))
        am.add_patch(Rectangle((-1.05, i - 0.2), 0.36, 0.4, fc=DIR_COLOR[k], ec="none", clip_on=False))
    am.set_yticks(range(len(keys)))
    am.set_yticklabels([dir_name(k, lang) for k in keys], fontsize=13)
    am.tick_params(axis="y", length=0, pad=22)
    am.set_ylim(len(keys) - 0.5, -0.5)
    am.set_xlim(-0.6, 23.6)
    am.grid(False)
    for sp in ("left", "bottom"):
        am.spines[sp].set_visible(False)
    ticks = list(range(0, 24, 3))
    am.set_xticks(ticks)
    am.set_xticklabels(month_labels(lang, ticks), fontsize=13)
    am.tick_params(axis="x", length=0)
    am.set_xlabel(T_("month of the first arXiv version (v1)", "arXiv 首版（v1）的月份", "arXiv 初版（v1）の月"),
                  fontsize=14)
    now = 22.5 + 3 / 31
    for a in (ah, am):
        a.axvline(11.5, color=C["gray"], ls=":", lw=1.3, zorder=0)
        a.axvline(now, color=C["x"], ls="--", lw=1.6, zorder=5)
    ah.text(now - 0.15, 26, TODAY, ha="right", va="top", fontsize=12, color=C["x"])
    save(fig, out(f"06-timeline_{lang}.svg"))


# ============================================================ 2b. landmark works
# Landmark works: name, arXiv id, v1 date (arXiv API), main direction, status on 2026-12-03, venue label.
# Status and venue follow the survey records; distinctions (oral, spotlight) only where the authors' arXiv comment
# states them (DreamDojo's spotlight is known only from an OpenReview mirror and is left out).
LANDMARKS = [
    ("WorldPlay", "2512.14614", "2025-12-16", "interactive", "published", "ICML 2026"),
    ("Matrix-Game 4.0", "2610.27999", "2026-10-20", "interactive", "preprint", ""),
    ("PERSIST", "2603.03482", "2026-03-03", "memory", "published", "ICML 2026"),
    ("ReMind", "2605.25333", "2026-05-25", "memory", "accepted", "NeurIPS 2026"),
    ("Lyra 2.0", "2604.13036", "2026-04-14", "explicit", "published", "SIGGRAPH Asia 2026"),   # ACM DL, 30 Nov 2026
    # LeWorldModel: NeurIPS 2026 acceptance is not stated on arXiv; it was confirmed on 2026-12-03 through its
    # neurips.cc poster page (seen in search results) and a mirror of OpenReview, so it is shown as accepted.
    ("LeWorldModel", "2603.19312", "2026-03-13", "latent", "accepted", "NeurIPS 2026"),
    ("HWM", "2604.03208", "2026-04-03", "latent", "accepted", "CoRL 2026"),
    ("mimic-video", "2512.15692", "2025-12-17", "robot", "published", "RSS 2026"),
    ("DreamDojo", "2602.06949", "2026-02-06", "robot", "published", "ICML 2026"),
    ("RISE", "2602.11075", "2026-02-11", "robot", "published", "RSS 2026"),
    ("Interactive World Simulator", "2603.08546", "2026-03-09", "robot", "published", "RSS 2026"),
    ("Cosmos 3", "2606.02800", "2026-06-01", "robot", "preprint", ""),
    ("AIM", "2610.27387", "2026-10-19", "robot", "accepted", "CoRL 2026"),
    ("SuperMimic", "2610.28480", "2026-10-20", "robot", "accepted", "CoRL 2026 · oral"),
    ("World-in-World", "2510.18135", "2025-10-20", "eval", "published", "ICLR 2026 · oral"),
    ("WorldLens", "2512.10958", "2025-12-11", "eval", "published", "CVPR 2026 · oral"),
    ("Veo World Simulator", "2512.10675", "2025-12-11", "eval", "preprint", ""),
    ("Self Forcing", "2506.08009", "2025-06-09", "efficiency", "published", "NeurIPS 2025 · spotlight"),
]
UNCONFIRMED = set()   # landmarks whose venue label is unconfirmed (none since 2026-12-03)


def decimal_date(s):
    import datetime as dt
    d = dt.date.fromisoformat(s)
    n = (dt.date(d.year + 1, 1, 1) - dt.date(d.year, 1, 1)).days
    return d.year + (d.timetuple().tm_yday - 0.5) / n


def venue_text(name, st, venue, lang):
    if st == "preprint":
        if name in UNCONFIRMED:
            return label(lang, f"preprint · {venue} unconfirmed", f"预印本 · {venue} 未证实",
                         f"プレプリント · {venue} は未確認")
        return status_name("preprint", lang)
    v = venue.replace("· oral", label(lang, "· oral", "· 口头报告", "· 口頭発表")).replace(
        "· spotlight", label(lang, "· spotlight", "· spotlight", "· スポットライト"))
    return v


def fig_landmarks(lang):
    T_ = lambda en, zh, ja: label(lang, en, zh, ja)
    order = [d[0] for d in DIRS]
    rows = sorted(LANDMARKS, key=lambda r: (order.index(r[3]), r[2]))
    ypos, heads, y, prev = [], [], 0.0, None
    for r in rows:
        if r[3] != prev:
            y += 0.0 if prev is None else 0.3
            heads.append((r[3], y))
            y += 0.9
            prev = r[3]
        ypos.append(y)
        y += 1.0
    fig, al = plt.subplots(figsize=(10, 9.2))
    xlo, xhi = 2025.25, 2027.0
    now = decimal_date(TODAY)
    for k, yh in heads:
        ys = [yy for r, yy in zip(rows, ypos) if r[3] == k]
        al.plot([xlo + 0.006] * 2, [yh - 0.35, max(ys) + 0.4], color=DIR_COLOR[k], lw=6, solid_capstyle="butt",
                zorder=2)
        al.text(xlo + 0.03, yh, dir_name(k, lang), ha="left", va="center", fontsize=13, color=C["dark"],
                fontweight="bold" if lang == "en" else "normal")      # the CJK font has no bold face
    for (name, aid, d, key, st, venue), yy in zip(rows, ypos):
        x = decimal_date(d)
        col = DIR_COLOR[key]
        al.plot([xlo + 0.03, xhi], [yy, yy], color="#eeeeee", lw=1.0, zorder=0)
        if st == "published":
            al.plot(x, yy, "o", ms=12, color=col, mec="white", mew=1.5, zorder=4)
        elif st == "accepted":
            al.plot(x, yy, "D", ms=10.5, color=col, mec="white", mew=1.5, zorder=4)
        else:
            al.plot(x, yy, "o", ms=11, mfc="white", mec=col, mew=2.4, zorder=4)
        left = x > 2026.55 or name in UNCONFIRMED   # the long "unconfirmed" label would run into the date line
        al.text(x + (-0.05 if left else 0.05), yy, venue_text(name, st, venue, lang), ha="right" if left else "left",
                va="center", fontsize=12.5, color="#444444", zorder=5)
    al.set_yticks(ypos)
    al.set_yticklabels([r[0] for r in rows], fontsize=13.5)
    al.tick_params(axis="y", length=0)
    al.set_ylim(max(ypos) + 0.7, -0.9)
    al.grid(False)
    al.spines["left"].set_visible(False)
    al.axvline(now, color=C["x"], ls="--", lw=1.6, zorder=1)
    al.axvline(2026.0, color=C["gray"], ls=":", lw=1.3, zorder=1)
    al.text(now - 0.012, -0.85, TODAY, ha="right", va="top", fontsize=12, color=C["x"])
    al.set_xlim(xlo, xhi)
    ticks = [2025.25, 2025.5, 2025.75, 2026.0, 2026.25, 2026.5, 2026.75]
    al.set_xticks(ticks)
    lab = month_labels(lang, [round((t - 2025) * 12) for t in ticks])
    lab[0] = lab[0] + ("\n2025" if "\n" not in lab[0] else "")
    al.set_xticklabels(lab, fontsize=13)
    al.set_xlabel(T_("date of the first arXiv version (v1)", "arXiv 首版（v1）日期", "arXiv 初版（v1）の日付"),
                  fontsize=14)
    handles = [Line2D([], [], ls="none", marker="o", ms=11, color=C["dark"], mec="white",
                      label=status_name("published", lang)),
               Line2D([], [], ls="none", marker="D", ms=9.5, color=C["dark"], mec="white",
                      label=status_name("accepted", lang)),
               Line2D([], [], ls="none", marker="o", ms=10, mfc="white", mec=C["dark"], mew=2.2,
                      label=status_name("preprint", lang))]
    al.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, -0.11), ncol=3, frameon=False,
              fontsize=12.5, handletextpad=0.3, columnspacing=1.2)
    save(fig, out(f"06-landmarks_{lang}.svg"))


# ============================================================ 7. the ten ideas
# n, EN, ZH, JA short names; novelty, evidence, feasibility, impact (reviewer scores, 1-5); papers cited in the idea's
# evidence and closest-prior lists (distinct papers)
IDEAS = [
    (1, "Geometric floors", "几何下限", "幾何学的フロア", 4, 4, 4, 4, 9),
    (2, "Planted drift", "植入漂移", "仕込んだドリフト", 4, 4, 4, 4, 10),
    (3, "Cloth does not stretch", "布料不会拉伸", "布は伸びない", 4, 4, 4, 3, 10),
    (4, "Null evaluators", "零假设评估器", "ヌル評価器", 3, 5, 3, 5, 13),   # novelty 4 -> 3: arXiv 2611.41627 (30 Nov 2026)
    (5, "Action-influence audit", "动作影响审计", "行動影響の監査", 3, 4, 3, 4, 11),
    (6, "Memory capacity", "记忆容量", "記憶容量", 3, 4, 3, 4, 11),
    (7, "Seen or imagined?", "看见的还是想象的？", "見たのか、想像したのか", 3, 4, 3, 4, 9),
    (8, "Conditional calibration", "条件校准", "条件付き較正", 3, 4, 3, 4, 8),
    (9, "Baked light is stale light", "烘焙光照会过时", "焼き込み照明は古くなる", 4, 3, 3, 3, 7),
    (10, "Scene defects that hurt robots", "伤害机器人学习的场景缺陷", "ロボット学習を損なうシーン欠陥", 3, 4, 3, 4, 9),
]
NOV_COLOR = {4: C["a"], 3: "#cbb8e6"}


def fig_ideas(lang):
    T_ = lambda en, zh, ja: label(lang, en, zh, ja)
    W, H = 9.0, 9.9
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.11, 0.455, 0.56, 0.52])
    ax.set_xlim(2.5, 5.5); ax.set_ylim(2.5, 5.5)
    for f in (3, 4, 5):
        for i in (3, 4, 5):
            ax.add_patch(FancyBboxPatch((f - 0.46, i - 0.46), 0.92, 0.92, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc="#f3f3f3", ec="none", zorder=0))
    cells = {}
    for idea in IDEAS:
        cells.setdefault((idea[6], idea[7]), []).append(idea)
    k_area = 1150 / 13
    for (f, i), group in cells.items():
        n = len(group)
        if n == 1:
            offs = [(0, 0)]
        elif n == 2:
            offs = [(-0.2, 0), (0.2, 0)]
        else:
            ang = np.pi / 2 + 2 * np.pi * np.arange(n) / n
            offs = list(zip(0.27 * np.cos(ang), 0.27 * np.sin(ang)))
        for (dx, dy), idea in zip(offs, group):
            fc = NOV_COLOR[idea[4]]
            ax.scatter([f + dx], [i + dy], s=k_area * idea[8], color=fc, ec="white", lw=2, zorder=3)
            ax.text(f + dx, i + dy, str(idea[0]), ha="center", va="center", fontsize=14, fontweight="bold",
                    color=ink_on(fc), zorder=4)
    ax.set_xticks([3, 4, 5]); ax.set_yticks([3, 4, 5])
    ax.grid(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#bbbbbb")
    ax.set_xlabel(T_("feasibility (score 1-5)", "可行性（1-5 分）", "実現可能性（1〜5）"), fontsize=14)
    ax.set_ylabel(T_("impact (score 1-5)", "影响力（1-5 分）", "インパクト（1〜5）"), fontsize=14)
    # key on the right
    lx = fig.add_axes([0.72, 0.455, 0.27, 0.52]); lx.axis("off"); lx.set_xlim(0, 1); lx.set_ylim(0, 1)
    lx.text(0.0, 0.97, T_("papers cited", "引用论文数", "引用論文数"), fontsize=13, va="top")
    lx.text(0.0, 0.905, T_("(evidence + closest prior)", "（证据 + 最接近的已有工作）", "（根拠＋最も近い先行研究）"),
            fontsize=11.5, va="top", color="#555555")
    for k, nc in enumerate((7, 10, 13)):
        yy = 0.76 - 0.125 * k
        lx.scatter([0.15], [yy], s=k_area * nc, color="#dddddd", ec="white", lw=2)
        lx.text(0.34, yy, str(nc), va="center", fontsize=13)
    lx.text(0.0, 0.34, T_("novelty score", "新颖性评分", "新規性スコア"), fontsize=13, va="top")
    for k, nov in enumerate((4, 3)):
        yy = 0.22 - 0.11 * k
        lx.scatter([0.15], [yy], s=k_area * 9, color=NOV_COLOR[nov], ec="white", lw=2)
        lx.text(0.34, yy, str(nov), va="center", fontsize=13)
    # all four scores as a table
    tb = fig.add_axes([0.02, 0.0, 0.96, 0.375]); tb.axis("off")
    tw, th = 0.96 * W, 0.375 * H
    tb.set_xlim(0, tw); tb.set_ylim(0, th)
    cols = [T_("novelty", "新颖性", "新規性"), T_("evidence", "证据", "根拠"), T_("feasibility", "可行性", "実現可能性"),
            T_("impact", "影响力", "インパクト"), T_("papers", "论文数", "論文数")]
    name_w = max(text_w(fig, label(lang, *idea[1:4]), 13.5) for idea in IDEAS)
    col_w = max(max(text_w(fig, c, 12.5) for c in cols) + 0.18, 0.75)
    x_name = 0.55
    x0 = max(x_name + name_w + 0.25, tw - 5 * col_w - 0.05)
    rh = 0.3
    ytop = th - 0.25
    for c, txt in enumerate(cols):
        tb.text(x0 + (c + 0.5) * col_w, ytop, txt, ha="center", va="center", fontsize=12.5, color="#555555")
    tb.plot([0.05, x0 + 5 * col_w], [ytop - 0.2, ytop - 0.2], color="#bbbbbb", lw=1.0)
    for r, idea in enumerate(IDEAS):
        y = ytop - 0.2 - (r + 0.5) * rh
        if r % 2 == 1:
            tb.add_patch(Rectangle((0.05, y - rh / 2), x0 + 5 * col_w - 0.05, rh, fc="#f7f7f7", ec="none", zorder=0))
        fc = NOV_COLOR[idea[4]]
        tb.scatter([0.27], [y], s=330, color=fc, ec="none", zorder=2)
        tb.text(0.27, y, str(idea[0]), ha="center", va="center", fontsize=11.5, fontweight="bold", color=ink_on(fc),
                zorder=3)
        tb.text(x_name, y, label(lang, *idea[1:4]), ha="left", va="center", fontsize=13.5)
        for c, v in enumerate((idea[4], idea[5], idea[6], idea[7], idea[8])):
            tb.text(x0 + (c + 0.5) * col_w, y, str(v), ha="center", va="center", fontsize=13.5,
                    fontweight="bold" if (c < 4 and v >= 5) else "normal")
    save(fig, out(f"06-ideas-map_{lang}.svg"))


# ============================================================ 3. two kinds of drift (NumPy toy)
RING_N, RING_KAPPA = 48, 6.0
RING_PHI = 2 * np.pi * np.arange(RING_N) / RING_N


def ring_frame(theta):
    """Frames of a 1D ring 'video': a von Mises bump centred at angle theta on 48 pixels."""
    return np.exp(RING_KAPPA * (np.cos(RING_PHI[None, :] - np.atleast_1d(theta)[:, None]) - 1))


def ring_speed(theta):
    return 0.20 + 0.08 * np.sin(theta)       # the true dynamics: the bump moves faster on one side


def train_ring_model(sig, steps=4000, B=256, H=128, lr=2e-3, seed=0):
    """Residual MLP x_{t+1} = x_t + W2 tanh(W1 x_t + b1) + b2, trained with Adam on (context, next frame) pairs.
    sig = 0: teacher forcing (clean context). sig > 0: noise augmentation (context + sig * N(0, I), clean target)."""
    rng = np.random.default_rng(seed)
    N = RING_N
    P = [rng.normal(0, 1 / np.sqrt(N), (N, H)), np.zeros(H), rng.normal(0, 0.1 / np.sqrt(H), (H, N)), np.zeros(N)]
    m = [np.zeros_like(p) for p in P]
    v = [np.zeros_like(p) for p in P]
    for it in range(steps):
        th = rng.uniform(0, 2 * np.pi, B)
        x, y = ring_frame(th), ring_frame(th + ring_speed(th))
        xi = x + sig * rng.normal(size=x.shape)
        h = np.tanh(xi @ P[0] + P[1])
        g = 2 * (xi + h @ P[2] + P[3] - y) / B
        gh = g @ P[2].T * (1 - h ** 2)
        for k, gp in enumerate((xi.T @ gh, gh.sum(0), h.T @ g, g.sum(0))):
            m[k] = 0.9 * m[k] + 0.1 * gp
            v[k] = 0.999 * v[k] + 0.001 * gp ** 2
            P[k] -= lr * (m[k] / (1 - 0.9 ** (it + 1))) / (np.sqrt(v[k] / (1 - 0.999 ** (it + 1))) + 1e-8)
    return lambda x: x + np.tanh(x @ P[0] + P[1]) @ P[2] + P[3]


def ring_decode(X, grid=np.linspace(0, 2 * np.pi, 1440, endpoint=False)):
    """Nearest valid frame: its angle (the state the frame shows) and the distance to it (off-manifold error)."""
    G = ring_frame(grid)
    d2 = (X ** 2).sum(1)[:, None] - 2 * X @ G.T + (G ** 2).sum(1)[None]
    j = d2.argmin(1)
    return grid[j], np.sqrt(np.maximum(d2[np.arange(len(X)), j], 0))


def drift_toy(T=200, R=200, eta=0.02, sigmas=(0.0, 0.05, 0.2)):
    """Roll each trained model out for T steps from R true frames; every generated frame gets sampling noise eta."""
    rng0 = np.random.default_rng(1)
    th0 = rng0.uniform(0, 2 * np.pi, R)
    res = {}
    for sig in sigmas:
        f = train_ring_model(sig)
        rng = np.random.default_rng(2)
        x, th, X, TH = ring_frame(th0), th0.copy(), [], []
        for t in range(T + 1):
            X.append(x); TH.append(th.copy())
            x = f(x) + eta * rng.normal(size=x.shape)
            th = th + ring_speed(th)
        X, TH = np.array(X), np.array(TH)
        dperp, dth = [], []
        for t in range(T + 1):
            thh, dp = ring_decode(X[t])
            dperp.append(dp)
            dth.append((thh - TH[t] + np.pi) % (2 * np.pi) - np.pi)
        tv = np.random.default_rng(5).uniform(0, 2 * np.pi, 2000)
        one = np.sqrt(((f(ring_frame(tv)) - ring_frame(tv + ring_speed(tv))) ** 2).sum(1)).mean()
        res[sig] = dict(X=X, TH=TH, dperp=np.array(dperp), dth=np.array(dth), one=one)
        dp, de = res[sig]["dperp"], np.abs(res[sig]["dth"])
        print(f"drift toy sigma={sig}: one-step error {one:.4f}; median d_perp at t=10/30/60/200 "
              f"{np.median(dp[10]):.3f}/{np.median(dp[30]):.3f}/{np.median(dp[60]):.3f}/{np.median(dp[200]):.3f}; "
              f"mean |dtheta| [rad] at t=10/30/60/200 {de[10].mean():.3f}/{de[30].mean():.3f}/{de[60].mean():.3f}/"
              f"{de[200].mean():.3f}; mean signed dtheta at t=200 {res[sig]['dth'][200].mean():.3f}")
    print(f"drift toy: noise floor eta*sqrt(N) = {eta * np.sqrt(RING_N):.3f}")
    return res, th0, eta


def fig_drift():
    res, th0, eta = drift_toy()
    sigmas = list(res)
    cols = {0.0: C["z"], 0.05: C["y"], 0.2: C["a"]}
    names = {0.0: r"TF  $\sigma=0$", 0.05: r"NA  $\sigma=0.05$", 0.2: r"NA  $\sigma=0.2$"}
    fig = plt.figure(figsize=(10, 8.6))
    outer = fig.add_gridspec(2, 1, height_ratios=[1.15, 1], hspace=0.36)
    top = outer[0].subgridspec(1, 4, wspace=0.12)
    bot = outer[1].subgridspec(1, 2, wspace=0.3)
    i, Ts = 0, 120
    th_true = res[sigmas[0]]["TH"][:Ts + 1, i]
    gt = ring_frame(th_true)
    panels = [(gt, r"$x^\star$", C["dark"])] + [(res[s]["X"][:Ts + 1, i], names[s], cols[s]) for s in sigmas]
    for k, (img, ttl, col) in enumerate(panels):
        ax = fig.add_subplot(top[0, k])
        ax.imshow(np.clip(img, -0.3, 1.3), aspect="auto", cmap="magma", vmin=-0.3, vmax=1.3, interpolation="nearest",
                  extent=(-0.5, RING_N - 0.5, Ts + 0.5, -0.5))
        if k >= 1:                          # where the bump should be: dashed, wrapped around the ring
            c = (th_true % (2 * np.pi)) / (2 * np.pi) * RING_N
            c = np.where(c > RING_N - 0.5, c - RING_N, c)
            c[np.r_[False, np.abs(np.diff(c)) > RING_N / 2]] = np.nan
            ax.plot(c, np.arange(Ts + 1), color="white", ls=(0, (3, 3)), lw=1.3)
        ax.set_title(ttl, fontsize=14, color=C["dark"], pad=12)
        ax.plot([0, 1], [1.025, 1.025], transform=ax.transAxes, color=col, lw=5, clip_on=False,
                solid_capstyle="butt")
        ax.set_xticks([0, 24, 47]); ax.tick_params(labelsize=12)
        ax.grid(False)
        if k == 0:
            ax.set_ylabel(r"$t$")
        else:
            ax.set_yticklabels([])
        ax.set_xlabel(r"$i$", fontsize=13, labelpad=1)
    t = np.arange(len(res[sigmas[0]]["dperp"]))
    a1 = fig.add_subplot(bot[0, 0])
    a2 = fig.add_subplot(bot[0, 1])
    top_dth = 0.0
    for s in sigmas:
        dp = res[s]["dperp"]
        a1.fill_between(t, np.percentile(dp, 25, 1), np.percentile(dp, 75, 1), color=cols[s], alpha=0.18, lw=0)
        a1.plot(t, np.median(dp, 1), color=cols[s], lw=2.6, label=names[s])
        de = np.abs(res[s]["dth"]).mean(1)
        a2.plot(t, de, color=cols[s], lw=2.6, label=names[s])
        top_dth = max(top_dth, de.max())
    a1.axhline(eta * np.sqrt(RING_N), color=C["gray"], ls="--", lw=1.4)
    a1.text(196, eta * np.sqrt(RING_N) * 0.8, r"$\eta\sqrt{N}$", ha="right", va="top", fontsize=13, color="#555555")
    a1.set_yscale("log")
    a1.set_ylim(0.05, 300)
    a1.set_ylabel(r"$d_\perp(\hat x_t)$")
    a2.set_ylabel(r"$\vert\Delta\theta_t\vert$  [rad]")
    a2.set_ylim(0, top_dth * 1.08)
    for a in (a1, a2):
        a.set_xlabel(r"$t$")
        a.set_xlim(0, 200)
    a1.legend(loc="upper left", fontsize=12.5, frameon=False, borderaxespad=0.2)
    save(fig, out("06-drift.svg"))


# ============================================================ 4. memory retrieval geometry (NumPy toy)
def _rect(x0, y0, x1, y1):
    return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]


MEM_WALLS = np.array([((0, 0), (20, 0)), ((20, 0), (20, 10)), ((20, 10), (0, 10)), ((0, 10), (0, 0)),
                      ((10, 0), (10, 4)), ((10, 6), (10, 10))] + _rect(3.5, 4, 5.5, 6) + _rect(14.5, 4, 15.5, 6), float)
MEM_FOV, MEM_RANGE = np.deg2rad(80), 12.0
MEM_RULES = ("pose", "frustum", "surface", "coverage")


def mem_surface(spacing=0.2):
    pts = []
    for a, b in MEM_WALLS:
        n = max(1, int(round(np.linalg.norm(b - a) / spacing)))
        pts += [a + (k + 0.5) / n * (b - a) for k in range(n)]
    return np.array(pts)


def mem_occluded(p, Q):
    """For each target point q in Q: does the segment p -> q cross a wall (other than at q itself)?"""
    e = MEM_WALLS[:, 1] - MEM_WALLS[:, 0]
    dq = Q - p
    ao = MEM_WALLS[:, 0][None] - p[None, None]
    den = dq[:, None, 0] * e[None, :, 1] - dq[:, None, 1] * e[None, :, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (ao[..., 0] * e[None, :, 1] - ao[..., 1] * e[None, :, 0]) / den
        u = (ao[..., 0] * dq[:, None, 1] - ao[..., 1] * dq[:, None, 0]) / den
    return ((np.abs(den) > 1e-12) & (t > 1e-6) & (t < 1 - 1e-3) & (u >= -1e-9) & (u <= 1 + 1e-9)).any(1)


def in_view(p, h, Q):
    d = Q - p
    ang = (np.arctan2(d[:, 1], d[:, 0]) - h + np.pi) % (2 * np.pi) - np.pi
    return (np.abs(ang) < MEM_FOV / 2) & (np.linalg.norm(d, axis=1) < MEM_RANGE)


def mem_path(step=0.3):
    wp = np.array([[1.5, 1.5], [8.5, 1.5], [8.5, 8.5], [1.5, 8.5], [1.5, 3], [6.5, 3], [7.5, 5], [13, 5], [18.5, 5],
                   [18.5, 8.5], [12, 8.5], [12, 1.5], [18.5, 1.5], [18.5, 3], [12.5, 4.8], [8.5, 5.2],
                   [8.5, 1.5], [1.5, 1.5], [1.5, 8.5], [8.5, 8.5], [8.5, 6]])
    P = []
    for a, b in zip(wp[:-1], wp[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        P += [a + (b - a) * k / n for k in range(n)]
    P = np.array(P)
    g = np.gradient(P, axis=0)
    Hd = np.unwrap(np.arctan2(g[:, 1], g[:, 0]))
    Hd = np.convolve(np.r_[[Hd[0]] * 3, Hd, [Hd[-1]] * 3], np.ones(7) / 7, "valid")
    return P, Hd


def memory_toy(W=6, K=3, beta=1.5):
    """Frames along a walk through two rooms. For each frame t, the surface points that are visible now, were seen by
    some frame older than the context window (the last W frames) and are not visible in the window are what memory
    must supply. Four rules pick K old frames:
      pose      nearest poses (position + beta * heading difference)
      frustum   overlap of the view sectors computed from the poses alone (floor cells, walls ignored)
      surface   overlap of the visible surface (occlusion-aware visibility, i.e. 3D geometry)
      coverage  greedy cover of the needed points (3D geometry; picks complementary frames)
    surface and coverage use the true geometry of the toy scene: upper bounds for a 3D memory that is correct."""
    Q = mem_surface()
    P, Hd = mem_path()
    T = len(P)
    V = np.zeros((T, len(Q)), bool)
    for t in range(T):
        idx = np.flatnonzero(in_view(P[t], Hd[t], Q))
        V[t, idx] = ~mem_occluded(P[t], Q[idx])
    gx, gy = np.meshgrid(np.arange(0.25, 20, 0.5), np.arange(0.25, 10, 0.5))
    cells = np.c_[gx.ravel(), gy.ravel()]
    SEC = np.array([in_view(P[t], Hd[t], cells) for t in range(T)])
    rec = {r: [] for r in MEM_RULES}
    picks, ts, needs = {}, [], {}
    for t in range(W + 1, T):
        old = np.arange(0, t - W)
        need = V[t] & V[old].any(0) & ~V[t - W:t].any(0)
        if need.sum() < 6:
            continue
        dpose = np.linalg.norm(P[old] - P[t], axis=1) + beta * np.abs((Hd[old] - Hd[t] + np.pi) % (2 * np.pi) - np.pi)
        sel = {"pose": old[np.argsort(dpose, kind="stable")[:K]],
               "frustum": old[np.argsort(-(SEC[old] & SEC[t]).sum(1), kind="stable")[:K]],
               "surface": old[np.argsort(-(V[old] & V[t]).sum(1), kind="stable")[:K]]}
        chosen, covered = [], np.zeros(len(Q), bool)
        for _ in range(K):
            gain = (V[old] & need & ~covered).sum(1)
            if gain.max() == 0:
                break
            j = old[np.argmax(gain)]
            chosen.append(j)
            covered |= V[j]
        sel["coverage"] = np.array(chosen, int)
        for r in MEM_RULES:
            rec[r].append((need & V[sel[r]].any(0)).sum() / need.sum())
        ts.append(t)
        picks[t] = sel
        needs[t] = need
    rec = {r: np.array(v) for r, v in rec.items()}
    print(f"memory toy: {T} frames, {len(Q)} surface points, {len(ts)} revisit queries (>= 6 points needed), "
          f"window W={W}, K={K}")
    for r in MEM_RULES:
        print(f"  {r:9s} mean recall {rec[r].mean():.2f}, median {np.median(rec[r]):.2f}, "
              f"queries with recall < 0.5: {(rec[r] < 0.5).mean():.2f}")
    return dict(Q=Q, P=P, H=Hd, V=V, ts=np.array(ts), rec=rec, picks=picks, needs=needs, W=W, K=K)


def view_fan(p, h, n=161):
    """Polygon of the region visible from pose (p, h): rays clipped at the first wall."""
    angs = h + np.linspace(-MEM_FOV / 2, MEM_FOV / 2, n)
    d = np.stack([np.cos(angs), np.sin(angs)], 1)
    e = MEM_WALLS[:, 1] - MEM_WALLS[:, 0]
    ao = MEM_WALLS[:, 0][None] - p[None, None]
    den = d[:, None, 0] * e[None, :, 1] - d[:, None, 1] * e[None, :, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (ao[..., 0] * e[None, :, 1] - ao[..., 1] * e[None, :, 0]) / den
        u = (ao[..., 0] * d[:, None, 1] - ao[..., 1] * d[:, None, 0]) / den
    t = np.where((np.abs(den) > 1e-12) & (t > 1e-6) & (u >= 0) & (u <= 1), t, np.inf).min(1)
    t = np.minimum(t, MEM_RANGE)
    return np.vstack([p, p + d * t[:, None]])


MEM_MARK = {"pose": "o", "frustum": "s", "surface": "D", "coverage": "^"}


def camera_pin(ax, p, h, color, L=0.85, ms=8, lw=2.2, z=6, marker="o"):
    """A camera seen from above: a marker at the position and a line in the viewing direction."""
    ax.plot([p[0], p[0] + L * np.cos(h)], [p[1], p[1] + L * np.sin(h)], color=color, lw=lw, zorder=z,
            solid_capstyle="round")
    ax.plot(p[0], p[1], marker, ms=ms, color=color, mec="white", mew=1.2, zorder=z + 0.5)


def mem_rule_names(lang):
    T_ = lambda en, zh, ja: label(lang, en, zh, ja)
    return [("pose", T_("nearest camera poses", "最近的相机位姿", "最も近いカメラ姿勢"), C["b"]),
            ("frustum", T_("frustum overlap from poses (walls ignored)", "由位姿计算的视锥重叠（忽略墙体）",
                           "姿勢から求めた視錐台の重なり（壁は無視）"), C["x"]),
            ("surface", T_("visible-surface overlap (3D, with occlusion)", "可见表面重叠（3D，考虑遮挡）",
                           "可視表面の重なり（3D、遮蔽を考慮）"), C["a"]),
            ("coverage", T_("greedy coverage of the surface seen now (3D)", "贪心覆盖当前可见的表面（3D）",
                            "いま見える表面の貪欲な被覆（3D）"), C["y"])]


def fig_memory(lang, d=None, t_query=None):
    T_ = lambda en, zh, ja: label(lang, en, zh, ja)
    d = d or memory_toy()
    rules = mem_rule_names(lang)
    rec = d["rec"]
    if t_query is None:                    # the clearest case: coverage finds it, both pose-only rules miss it
        score = rec["coverage"] - np.maximum(rec["pose"], rec["frustum"])
        cand = [k for k in range(len(d["ts"])) if score[k] >= 0.99]
        k = max(cand, key=lambda k: d["needs"][d["ts"][k]].sum()) if cand else int(np.argmax(score))
        t_query = int(d["ts"][k])
    P, Hd, Q, V = d["P"], d["H"], d["Q"], d["V"]
    kq = int(np.flatnonzero(d["ts"] == t_query)[0])
    if lang == "en":
        print(f"memory figure: query t={t_query} at {P[t_query].round(2)}, heading "
              f"{np.degrees(Hd[t_query]) % 360:.0f} deg, {d['needs'][t_query].sum()} points needed; recall "
              + ", ".join(f"{r} {rec[r][kq]:.2f}" for r in MEM_RULES) + "; picks "
              + ", ".join(f"{r}: {list(map(int, d['picks'][t_query][r]))}" for r in MEM_RULES))
    fig = plt.figure(figsize=(10, 10.6))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.45, 1], hspace=0.38)
    ax = fig.add_subplot(gs[0])
    T = len(P)
    ax.add_patch(Polygon(view_fan(P[t_query], Hd[t_query]), closed=True, fc="#fff2cc", ec="none", zorder=0))
    for a, b in MEM_WALLS:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=C["dark"], lw=3.2, solid_capstyle="round", zorder=2)
    ax.scatter(P[:, 0], P[:, 1], c=np.arange(T), cmap="Greys", vmin=-T * 0.6, vmax=T, s=7, zorder=1)
    win = np.arange(t_query - d["W"], t_query + 1)
    ax.plot(P[win, 0], P[win, 1], color=C["gray"], lw=7, alpha=0.55, solid_capstyle="round", zorder=3)
    need = d["needs"][t_query]
    seen_now = V[t_query] & ~need
    ax.scatter(Q[seen_now, 0], Q[seen_now, 1], s=10, color="#c9a227", zorder=4)
    ax.scatter(Q[need, 0], Q[need, 1], s=36, color=C["light"], ec=C["dark"], lw=0.8, zorder=5)
    offs = {"pose": (-0.25, 0.25), "frustum": (0.25, 0.25), "surface": (-0.25, -0.25), "coverage": (0.25, -0.25)}
    for r, name, col in rules:
        for j in d["picks"][t_query][r]:
            camera_pin(ax, P[j] + np.array(offs[r]), Hd[j], col, z=7, marker=MEM_MARK[r],
                       ms=9 if MEM_MARK[r] == "^" else 8)
    camera_pin(ax, P[t_query], Hd[t_query], C["dark"], L=1.3, ms=11, lw=3, z=8)
    ax.set_aspect("equal")
    ax.set_xlim(-0.3, 20.3); ax.set_ylim(-0.3, 10.3)
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    handles = [Line2D([], [], color=C["dark"], lw=3, marker="o", ms=9, mec="white",
                      label=T_("camera now and its view", "当前相机及其视野", "現在のカメラとその視野")),
               Line2D([], [], ls=(0, (1, 2.2)), lw=3, color="#666666",
                      label=T_("camera path (darker = later)", "相机轨迹（颜色越深越晚）", "カメラの軌跡（濃いほど新しい）")),
               Line2D([], [], color=C["gray"], lw=7, alpha=0.55,
                      label=T_(f"context window (last {d['W']} frames)", f"上下文窗口（最近 {d['W']} 帧）",
                               f"コンテキスト窓（直近 {d['W']} フレーム）")),
               Line2D([], [], ls="none", marker="o", ms=7, color=C["light"], mec=C["dark"],
                      label=T_("visible now, seen only before the window", "现在可见、只在窗口之前见过",
                               "いま見えていて、窓より前にだけ見えた点"))]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=1, frameon=False, fontsize=12.5,
              handletextpad=0.6, handlelength=2.2)
    # recall over all revisit queries
    a2 = fig.add_subplot(gs[1])
    rng = np.random.default_rng(0)
    n_r = len(rules)
    for k, (r, name, col) in enumerate(rules):
        v = rec[r]
        yy = n_r - 1 - k
        a2.scatter(v, yy + rng.uniform(-0.14, 0.14, len(v)), s=24, color=col, alpha=0.55, lw=0, zorder=3)
        a2.plot([v.mean()] * 2, [yy - 0.24, yy + 0.24], color=C["dark"], lw=3, zorder=4)
        a2.text(1.045, yy, f"{v.mean():.2f}", va="center", fontsize=13)
        a2.plot([-0.045, 0.0], [yy + 0.44] * 2, color=col, lw=2.2, solid_capstyle="round")
        a2.plot(-0.045, yy + 0.44, MEM_MARK[r], ms=8, color=col, mec="white", mew=1.0)
        a2.text(0.02, yy + 0.44, name, ha="left", va="center", fontsize=12.5)
    a2.set_yticks([])
    a2.spines["left"].set_visible(False)
    a2.set_xlim(-0.07, 1.12)
    a2.set_ylim(-0.4, n_r - 0.25)
    a2.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    a2.set_xlabel(T_(f"share of the needed points that the {d['K']} retrieved frames saw ({len(d['ts'])} revisits)",
                     f"{d['K']} 个检索帧见过的“所需点”的比例（{len(d['ts'])} 次重访）",
                     f"検索した {d['K']} フレームが見ていた「必要な点」の割合（再訪 {len(d['ts'])} 回）"), fontsize=13)
    a2.grid(axis="y", visible=False)
    a2.text(1.045, n_r - 0.4, T_("mean", "平均", "平均"), fontsize=12, color="#555555", va="bottom")
    save(fig, out(f"06-memory-retrieval_{lang}.svg"))
    return d, t_query


# ============================================================ 5. latent vs pixel prediction (NumPy toy)
LAT_N = 12
_yy, _xx = np.mgrid[0:LAT_N, 0:LAT_N]
LAT_SIGMAS = (0.03, 0.06, 0.1, 0.14, 0.18, 0.22, 0.26, 0.3, 0.4, 0.6, 1.0)


def lat_frames(S, rng, sig_d, w=1.2):
    """Frame = [arena | screen]: a Gaussian blob at the agent's position in a 12x12 arena, and next to it a 12x12 screen
    of smooth noise that is redrawn every frame (unpredictable, irrelevant, variance sig_d^2 per pixel)."""
    obj = np.exp(-((_xx[None] - S[:, 0, None, None]) ** 2 + (_yy[None] - S[:, 1, None, None]) ** 2) / (2 * w * w))
    z = rng.normal(size=(len(S), LAT_N, LAT_N))
    k3 = np.array([0.25, 0.5, 0.25])
    for ax_ in (1, 2):
        z = np.apply_along_axis(lambda v: np.convolve(v, k3, "same"), ax_, z)
    z /= z.std()
    return np.concatenate([obj, sig_d * z], axis=2).reshape(len(S), -1)


def lat_episodes(E, T, rng):
    out_ = []
    for _ in range(E):
        s, v, S = rng.uniform(3, LAT_N - 4, 2), np.zeros(2), []
        for _ in range(T):
            v = 0.85 * v + 0.35 * rng.normal(size=2)     # the agent's velocity: smooth, hence predictable
            s = s + v
            for k in range(2):
                if s[k] < 1.5:
                    s[k], v[k] = 3 - s[k], -v[k]
                if s[k] > LAT_N - 2.5:
                    s[k], v[k] = 2 * (LAT_N - 2.5) - s[k], -v[k]
            S.append(s.copy())
        out_.append(np.array(S))
    return np.concatenate(out_)


def pca_encoder(X, k):
    U, s, Vt = np.linalg.svd(X - X.mean(0), full_matrices=False)
    return Vt[:k].T


def cca_encoder(X, t, k, reg=1e-3):
    """Top-k canonical directions between x_t and x_{t+1}. This is the optimum of a linear JEPA: maximize the
    predictability of the next embedding from the current one under a whitening (anti-collapse) constraint."""
    m = t < t.max()
    X0, X1 = X[m], X[np.r_[False, m[:-1]]]
    X0, X1 = X0 - X0.mean(0), X1 - X1.mean(0)

    def isqrt(Cm):
        w, Vv = np.linalg.eigh(Cm + reg * np.trace(Cm) / len(Cm) * np.eye(len(Cm)))
        return Vv @ np.diag(w ** -0.5) @ Vv.T
    A = isqrt(X0.T @ X0 / len(X0))
    Bm = isqrt(X1.T @ X1 / len(X1))
    U, s, Vt = np.linalg.svd(A @ (X0.T @ X1 / len(X0)) @ Bm)
    return A @ U[:, :k]


def knn_r2(Ztr, Ytr, Zte, Yte, kk=10):
    mu, sd = Ztr.mean(0), Ztr.std(0) + 1e-9
    Ztr, Zte = (Ztr - mu) / sd, (Zte - mu) / sd
    d2 = ((Zte[:, None, :] - Ztr[None]) ** 2).sum(-1)
    pred = Ytr[np.argsort(d2, 1)[:, :kk]].mean(1)
    return 1 - ((pred - Yte) ** 2).sum() / ((Yte - Yte.mean(0)) ** 2).sum()


def latent_toy(sigmas=LAT_SIGMAS, k=4, E=60, T=60, seeds=(0, 1)):
    """Encoders with k = 4 dimensions fitted on 60 episodes of 60 frames; probes on 20 held-out episodes.
    s: k-NN R^2 of the position from z_t. ds: k-NN R^2 of the displacement s_{t+1} - s_t from (z_t, z_{t+1}).
    x: R^2 of the best linear reconstruction of the frame from z_t."""
    res = {m: {q: [] for q in ("s", "ds", "x")} for m in ("pca", "cca")}
    ratio = []
    for sd in sigmas:
        acc = {m: {q: [] for q in ("s", "ds", "x")} for m in ("pca", "cca")}
        rr = []
        for seed in seeds:
            rng = np.random.default_rng(seed)
            S = lat_episodes(E, T, rng); X = lat_frames(S, rng, sd)
            St = lat_episodes(20, T, rng); Xt = lat_frames(St, rng, sd)
            t, tt = np.tile(np.arange(T), E), np.tile(np.arange(T), 20)
            obj_var = lat_frames(S, rng, 0.0).var(0).sum()
            rr.append((X.var(0).sum() - obj_var) / obj_var)
            for m in ("pca", "cca"):
                D = pca_encoder(X, k) if m == "pca" else cca_encoder(X, t, k)
                mu = X.mean(0)
                Z, Zt = (X - mu) @ D, (Xt - mu) @ D
                acc[m]["s"].append(knn_r2(Z[:3000], S[:3000], Zt[:1000], St[:1000]))
                ok, okt = (t < T - 1)[:-1], (tt < T - 1)[:-1]
                Ztr2, Ytr2 = np.c_[Z[:-1], Z[1:]][ok], (S[1:] - S[:-1])[ok]
                Zte2, Yte2 = np.c_[Zt[:-1], Zt[1:]][okt], (St[1:] - St[:-1])[okt]
                acc[m]["ds"].append(knn_r2(Ztr2[:3000], Ytr2[:3000], Zte2[:1000], Yte2[:1000]))
                Dec = np.linalg.lstsq(np.c_[Z, np.ones(len(Z))], X, rcond=None)[0]
                Xh = np.c_[Zt, np.ones(len(Zt))] @ Dec
                acc[m]["x"].append(1 - ((Xh - Xt) ** 2).sum() / ((Xt - Xt.mean(0)) ** 2).sum())
        ratio.append(np.mean(rr))
        for m in acc:
            for q in acc[m]:
                res[m][q].append(np.mean(acc[m][q]))
        print(f"latent toy sigma_d={sd:.2f} (distractor/object variance {ratio[-1]:.2f}): "
              + "; ".join(f"{m} R2 s {res[m]['s'][-1]:.2f} ds {res[m]['ds'][-1]:.2f} x {res[m]['x'][-1]:.2f}"
                          for m in ("pca", "cca")))
    return np.array(ratio), {m: {q: np.array(v) for q, v in d.items()} for m, d in res.items()}


def fig_latent():
    ratio, res = latent_toy()
    fig = plt.figure(figsize=(10, 6.6))
    outer = fig.add_gridspec(2, 1, height_ratios=[0.5, 1.25], hspace=0.3)
    top = outer[0].subgridspec(1, 3, wspace=0.12)
    bot = outer[1].subgridspec(1, 2, wspace=0.3)
    rng = np.random.default_rng(3)
    S = lat_episodes(1, 5, rng)[-1:]
    for k, sd in enumerate((0.0, 0.18, 0.6)):
        ax = fig.add_subplot(top[0, k])
        img = lat_frames(S, rng, sd).reshape(LAT_N, 2 * LAT_N)
        ax.imshow(img, cmap="viridis", vmin=-1.2, vmax=1.2, interpolation="nearest")
        ax.axvline(LAT_N - 0.5, color="white", lw=2.5)
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        r = 0.0 if sd == 0 else float(np.interp(sd, LAT_SIGMAS, ratio))
        ax.set_title(rf"$\sigma_d^2/\sigma_s^2 \approx {r:.1f}$", fontsize=14)
        if k == 0:
            ax.text(S[0, 0], S[0, 1] + 3.2, r"$s_t$", ha="center", va="center", fontsize=14, color="white")
    cols = {"pca": C["b"], "cca": C["a"]}
    names = {"pca": r"PCA: $\min\,\Vert x_t-\hat x_t\Vert^2$", "cca": r"CCA: $\max\,\rho(z_t, z_{t+1})$"}
    a1 = fig.add_subplot(bot[0, 0])
    a2 = fig.add_subplot(bot[0, 1])
    for m in ("pca", "cca"):
        a1.plot(ratio, res[m]["s"], "-o", color=cols[m], lw=2.6, ms=5)
        a1.plot(ratio, res[m]["ds"], "--", color=cols[m], lw=2.0)
        a2.plot(ratio, res[m]["x"], "-o", color=cols[m], lw=2.6, ms=5, label=names[m])
    for a in (a1, a2):
        a.set_xscale("log")
        a.set_xlabel(r"$\sigma_d^2/\sigma_s^2$")
        a.axvline(1.0, color=C["gray"], ls=":", lw=1.2)
        a.set_ylabel(r"$R^2$")
    a1.set_ylim(-0.15, 1.08)
    a2.set_ylim(-0.03, 0.62)
    a1.set_title(r"$z_t \to s_t$ (—),   $(z_t, z_{t+1}) \to s_{t+1}-s_t$ (- -)", fontsize=13)
    a2.set_title(r"$z_t \to x_t$", fontsize=14)
    a2.legend(loc="upper right", fontsize=12, frameon=False)   # the left panel's dashed PCA line crosses its lower left
    save(fig, out("06-latent-vs-pixel.svg"))


# ============================================================ 6. action influence and controllability (NumPy toy)
ACT_A = np.array([[0.97, 0.0], [0.0, 0.97]])
ACT_B = np.array([[0.8, 0.25], [-0.15, 0.9]])
ACT_GOAL = np.array([1.0, 0.5])


def act_collect(n_ep, kind, rng, L=20, sig_a=0.03, sig_x=0.5, sig_w=0.05):
    """Episodes of L steps from s_0 ~ N(0, I). Expert: a = 0.5 (goal - s) + sig_a * noise (narrow, state-determined).
    Exploratory: a ~ N(0, sig_x^2 I), independent of the state. Dynamics s' = A s + B a + sig_w * noise."""
    S, Ac, S2 = [], [], []
    s = rng.normal(0, 1.0, (n_ep, 2))                 # all episodes are simulated in parallel
    for _ in range(L):
        if kind == "expert":
            a = 0.5 * (ACT_GOAL - s) + sig_a * rng.normal(size=(n_ep, 2))
        else:
            a = sig_x * rng.normal(size=(n_ep, 2))
        s2 = s @ ACT_A.T + a @ ACT_B.T + sig_w * rng.normal(size=(n_ep, 2))
        S.append(s); Ac.append(a); S2.append(s2)
        s = s2
    return np.concatenate(S), np.concatenate(Ac), np.concatenate(S2)


def act_fit(S, Ac, S2, lam):
    """Linear world model s' = [s, a, 1] W, least squares with weight decay lam on the mean squared error."""
    F = np.c_[S, Ac, np.ones(len(S))]
    return np.linalg.solve(F.T @ F + lam * len(S) * np.eye(5), F.T @ S2)


def act_follow_error(W, rng, m=4000):
    """Counterfactual action following: random states and random commanded actions, error relative to |B a|."""
    s, a = rng.normal(0, 1.0, (m, 2)), 0.5 * rng.normal(size=(m, 2))
    pred, true = np.c_[s, a, np.ones(m)] @ W, s @ ACT_A.T + a @ ACT_B.T
    return np.sqrt(((pred - true) ** 2).sum(1).mean() / ((a @ ACT_B.T) ** 2).sum(1).mean())


def act_influence(S, Ac, S2, rng):
    """Offline action influence: cross-fitted Gaussian estimate of I(a; s' | s) in nats, i.e. how much better s' is
    predicted when the action is given (residual covariances of the two linear predictors on held-out halves)."""
    idx = rng.permutation(len(S))
    h = len(S) // 2
    out_ = []
    for tr, te in ((idx[:h], idx[h:]), (idx[h:], idx[:h])):
        F0, F1 = np.c_[S, np.ones(len(S))], np.c_[S, Ac, np.ones(len(S))]
        R0 = S2[te] - F0[te] @ np.linalg.lstsq(F0[tr], S2[tr], rcond=None)[0]
        R1 = S2[te] - F1[te] @ np.linalg.lstsq(F1[tr], S2[tr], rcond=None)[0]
        out_.append(0.5 * np.log(np.linalg.det(np.cov(R0.T)) / np.linalg.det(np.cov(R1.T))))
    return float(np.mean(out_))


def action_toy(Ns=(10, 30, 100, 300, 1000, 3000, 10000, 30000), n_explore=10, reps=10, lams=(0.0, 1e-3)):
    rng = np.random.default_rng(0)
    res = {}
    for lam in lams:
        for mix in (0, n_explore):
            errs, infl = [], []
            for N in Ns:
                e_, i_ = [], []
                for _ in range(reps):
                    S, Ac, S2 = act_collect(N, "expert", rng)
                    if mix:
                        S_, A_, S2_ = act_collect(mix, "explore", rng)
                        S, Ac, S2 = np.r_[S, S_], np.r_[Ac, A_], np.r_[S2, S2_]
                    e_.append(act_follow_error(act_fit(S, Ac, S2, lam), rng))
                    if lam == lams[0]:
                        i_.append(act_influence(S, Ac, S2, rng))
                errs.append(np.percentile(e_, [25, 50, 75]))
                infl.append(np.percentile(i_, [25, 50, 75]) if i_ else [np.nan] * 3)
            res[(lam, mix)] = dict(err=np.array(errs), infl=np.array(infl))
            print(f"action toy lambda={lam:g}, +{mix} exploratory episodes: median error "
                  + ", ".join(f"N={N}: {e[1]:.3f}" for N, e in zip(Ns, errs))
                  + ("" if lam != lams[0] else "; median influence [nats] " + ", ".join(f"{v[1]:.2f}" for v in infl)))
    return np.array(Ns), res


def fig_action():
    Ns, res = action_toy()
    lam_fan, N_fan = 1e-3, 100
    rng = np.random.default_rng(11)
    S, Ac, S2 = act_collect(N_fan, "expert", rng)
    W_exp = act_fit(S, Ac, S2, lam_fan)
    S_, A_, S2_ = act_collect(10, "explore", rng)
    W_mix = act_fit(np.r_[S, S_], np.r_[Ac, A_], np.r_[S2, S2_], lam_fan)
    print("action toy, left panel (lambda = {:g}, N = {}): |B_hat|/|B| expert only {:.2f}, with 10 exploratory episodes "
          "{:.2f}".format(lam_fan, N_fan, np.linalg.norm(W_exp[2:4]) / np.linalg.norm(ACT_B),
                          np.linalg.norm(W_mix[2:4]) / np.linalg.norm(ACT_B)))
    fig = plt.figure(figsize=(10, 7.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.12], height_ratios=[1, 1], wspace=0.34, hspace=0.12)
    ax = fig.add_subplot(gs[:, 0])
    # a few expert episodes: the actions are a function of the state, all runs head to the goal
    rng_t = np.random.default_rng(4)
    for _ in range(7):
        s = rng_t.normal(0, 1.0, 2)
        tr = [s]
        for _ in range(20):
            s = ACT_A @ s + ACT_B @ (0.5 * (ACT_GOAL - s)) + 0.05 * rng_t.normal(size=2)
            tr.append(s)
        tr = np.array(tr)
        ax.plot(tr[:, 0], tr[:, 1], color="#c8c8c8", lw=1.4, zorder=1)
    s0 = np.array([-1.0, -0.9])
    ang = np.arange(8) * np.pi / 4
    acts = 0.6 * np.stack([np.cos(ang), np.sin(ang)], 1)
    true = s0 @ ACT_A.T + acts @ ACT_B.T
    pe = np.c_[np.tile(s0, (8, 1)), acts, np.ones(8)] @ W_exp
    pm = np.c_[np.tile(s0, (8, 1)), acts, np.ones(8)] @ W_mix
    for k in range(8):
        ax.annotate("", xy=true[k], xytext=s0, arrowprops=dict(arrowstyle="-|>", color=C["dark"], lw=2.2,
                                                               mutation_scale=14), zorder=3)
    ax.scatter(pm[:, 0], pm[:, 1], s=80, facecolor="white", edgecolor=C["a"], lw=2.4, zorder=5)
    ax.scatter(pe[:, 0], pe[:, 1], s=60, color=C["b"], zorder=4)
    ax.plot(*s0, "o", color=C["dark"], ms=9, zorder=6)
    ax.plot(*ACT_GOAL, "*", color=C["y"], ms=18, mec="white", zorder=6)
    ax.text(ACT_GOAL[0], ACT_GOAL[1] + 0.16, r"$g$", fontsize=15, ha="center", va="bottom")
    ax.set_aspect("equal")
    ax.set_xlim(-1.85, 1.35); ax.set_ylim(-1.75, 0.95)
    ax.set_xlabel(r"$s_1$"); ax.set_ylabel(r"$s_2$")
    handles = [Line2D([], [], color=C["dark"], lw=2.2, marker=">", ms=7, label=r"$s' = A s + B a$"),
               Line2D([], [], ls="none", marker="o", ms=8, color=C["b"], label=r"$\hat s'$: $\mathcal{D}_{\rm exp}$"),
               Line2D([], [], ls="none", marker="o", ms=8, mfc="white", mec=C["a"], mew=2.2,
                      label=r"$\hat s'$: $\mathcal{D}_{\rm exp} + \mathcal{D}_{\rm rand}$"),
               Line2D([], [], color="#c8c8c8", lw=1.6, label=r"$\mathcal{D}_{\rm exp}$: $a = \pi^\star(s)$")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(-0.02, 1.0), fontsize=12, frameon=False, ncol=1)
    a2 = fig.add_subplot(gs[0, 1])
    a3 = fig.add_subplot(gs[1, 1], sharex=a2)
    for (lam, mix), r in res.items():
        col = C["a"] if mix else C["b"]
        ls = "-" if lam == 0 else "--"
        e = r["err"]
        a2.fill_between(Ns, e[:, 0], e[:, 2], color=col, alpha=0.15, lw=0)
        a2.plot(Ns, e[:, 1], ls, color=col, lw=2.6, marker="o", ms=4.5)
        if lam == 0:
            q = r["infl"]
            a3.fill_between(Ns, q[:, 0], q[:, 2], color=col, alpha=0.15, lw=0)
            a3.plot(Ns, q[:, 1], "-", color=col, lw=2.6, marker="o", ms=4.5)
    a2.set_xscale("log"); a2.set_yscale("log")
    a2.set_ylabel(r"$\Vert \hat s' - s'\Vert \,/\, \Vert B a\Vert$")
    a2.tick_params(labelbottom=False)
    a3.set_xlabel(r"$N = \vert\mathcal{D}_{\rm exp}\vert$")
    a3.set_ylabel(r"$\hat I(a;\, s' \mid s)$  [nats]")
    a3.set_ylim(0, None)
    handles = [Line2D([], [], color=C["b"], lw=2.6, label=r"$\mathcal{D}_{\rm exp}$"),
               Line2D([], [], color=C["a"], lw=2.6, label=r"$\mathcal{D}_{\rm exp}$ + 10 $\mathcal{D}_{\rm rand}$"),
               Line2D([], [], color=C["gray"], lw=2.2, ls="-", label=r"$\lambda = 0$"),
               Line2D([], [], color=C["gray"], lw=2.2, ls="--", label=r"$\lambda = 10^{-3}$")]
    a2.legend(handles=handles, loc="lower left", bbox_to_anchor=(-0.02, 1.0), fontsize=12, frameon=False, ncol=2,
              columnspacing=1.0)
    save(fig, out("06-action-influence.svg"))


if __name__ == "__main__":
    PER_LANG = ("fig_year", "fig_timeline", "fig_landmarks", "fig_ideas", "fig_memory")
    names = sys.argv[1:] or list(PER_LANG) + ["fig_drift", "fig_latent", "fig_action"]
    for name in names:                       # e.g.  python3 world_models_06.py fig_drift fig_memory
        fn = globals()[name]
        if name == "fig_memory":
            d = memory_toy()
            for lang in LANGS:
                fn(lang, d)
        elif name in PER_LANG:
            for lang in LANGS:
                fn(lang)
        else:
            fn()
