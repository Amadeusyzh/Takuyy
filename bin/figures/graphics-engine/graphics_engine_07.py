"""Figures for the post "Rendering for XR" (graphics-engine 07).

Every curve, image and number comes from the same functions as the code blocks of the post.
Run:  python3 bin/figures/graphics-engine/graphics_engine_07.py [figure names...]
"""
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from style import *  # noqa: E402,F401,F403
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[3] / "assets/img/blog/graphics-engine"


def out(name, lang=None):
    return OUT / (f"07-{name}_{lang}.svg" if lang else f"07-{name}.svg")


# matplotlib's math text has no CJK glyphs: in Chinese and Japanese labels write the symbols as plain Unicode
SYMBOLS = {"$p$": "p", "$s$": "s", "$e$": "e", "$G$": "G", "$\\delta$": "\u03b4", "$z_1$": "z\u2081", "$D^{-1}$": "D\u207b\u00b9"}


def words(lang, en, zh, ja):
    s = label(lang, en, zh, ja)
    if lang != "en":
        for k, v in SYMBOLS.items():
            s = s.replace(k, v)
        assert "$" not in s, s
    return s


# ------------------------------------------------------------------ functions shared with the post
FOV_L = (-50, 40, 45, -50)  # left eye: angleLeft, angleRight, angleUp, angleDown (degrees)
K1, K2 = 0.22, 0.24
W0, SLOPE = 1 / 48, 1.32 / 60  # degrees per cycle at the fovea, growth per degree
l, r, u, d = np.tan(np.radians(FOV_L))
PANEL_PPD = 25.0
F_PANEL = PANEL_PPD * 180 / np.pi  # panel pixels per unit of tangent at the centre
F_EYE = 1680 / (r - l)  # eye-buffer pixels per unit of tangent at render scale 1.0


def projection(fov_deg, near=0.1, far=100.0):
    l, r, u, d = np.tan(np.radians(fov_deg))
    return np.array([[2 / (r - l), 0, (r + l) / (r - l), 0],
                     [0, 2 / (u - d), (u + d) / (u - d), 0],
                     [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)],
                     [0, 0, -1, 0]])


def to_ndc(P, p):
    q = P @ np.append(p, 1.0)
    return q[:3] / q[3]


def lens(p, k1=K1, k2=K2):
    r2 = np.sum(p**2, axis=-1, keepdims=True)
    return p * (1 + k1 * r2 + k2 * r2**2)


def prewarp(v, k1=K1, k2=K2, steps=8):
    s = np.linalg.norm(v, axis=-1, keepdims=True)
    rad = s
    for _ in range(steps):
        rad = rad - (rad * (1 + k1 * rad**2 + k2 * rad**4) - s) / (1 + 3 * k1 * rad**2 + 5 * k2 * rad**4)
    return v * rad / np.maximum(s, 1e-12)


def rot_y(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def pixels_per_sample(x, y, ppd, margin=0.0, gaze=(0.0, 0.0), slope=SLOPE):
    """Eye-buffer pixels per sample that the eye can use at tangent position (x, y)."""
    g = np.array([*np.tan(np.radians(gaze)), 1.0])
    cos_gaze = (x * g[0] + y * g[1] + 1) / np.sqrt((x**2 + y**2 + 1) * (g @ g))
    e = np.maximum(np.degrees(np.arccos(np.clip(cos_gaze, -1, 1))) - margin, 0)
    return (ppd * (W0 + slope * e) / 2) ** 2 * (x**2 + y**2 + 1) ** 1.5


def rates(A, allowed=(1, 2, 4, 8, 16)):
    q = np.ones_like(A)
    for a in allowed:
        q = np.where(A >= a, a, q)
    return q


def tangent_grid(n=800):
    x = l + (np.arange(n) + 0.5) / n * (r - l)
    y = d + (np.arange(n) + 0.5) / n * (u - d)
    return np.meshgrid(x, y)


# ------------------------------------------------------------------ 1. pixel budget
def fig_pixel_budget():
    cases = [("1080p, 60 Hz", "1080p, 60 Hz", "1080p, 60 Hz", 1920 * 1080, 60, C["gray"]),
             ("4K, 60 Hz", "4K, 60 Hz", "4K, 60 Hz", 3840 * 2160, 60, C["gray"]),
             ("render scale 1.0, 90 Hz", "渲染比例 1.0，90 Hz", "レンダースケール 1.0、90 Hz", 2 * 1680 * 1760, 90, C["a"]),
             ("render scale 1.0, 120 Hz", "渲染比例 1.0，120 Hz", "レンダースケール 1.0、120 Hz", 2 * 1680 * 1760, 120, C["a"]),
             ("panel size, 90 Hz", "面板分辨率，90 Hz", "パネル解像度、90 Hz", 2 * 2064 * 2208, 90, C["a"])]
    for lang in LANGS:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 6.9), gridspec_kw=dict(height_ratios=[1.45, 1], hspace=0.62))
        for i, (en, zh, ja, n, hz, col) in enumerate(cases):
            rate = n * hz / 1e6
            a1.barh(i, rate, color=col, height=0.66)
            a1.text(rate + 12, i, f"{rate:.0f}  ({1000 / rate:.2f} ns)", va="center", fontsize=14)
        a1.set_yticks(range(len(cases)), [words(lang, *c[:3]) for c in cases])
        a1.invert_yaxis()
        a1.set_xlim(0, 1060)
        a1.set_xlabel(words(lang, "Mpx/s (time per pixel)", "Mpx/s（每像素时间）", "Mpx/s（1 画素あたりの時間）"))
        a1.set_title(words(lang, "Pixel rate: monitor (gray), Quest 3, both eyes (purple)",
                           "像素率：显示器（灰），Quest 3 双眼（紫）", "画素レート：モニタ（灰）、Quest 3 両眼（紫）"))
        a1.grid(axis="y", visible=False)
        for i, hz in enumerate((60, 72, 90, 120)):
            a2.barh(i, 1000 / hz, color=C["gray"] if hz == 60 else C["a"], height=0.62)
            a2.text(1000 / hz + 0.2, i, f"{1000 / hz:.1f} ms", va="center", fontsize=14)
        a2.set_yticks(range(4), ["60 Hz", "72 Hz", "90 Hz", "120 Hz"])
        a2.invert_yaxis()
        a2.set_xlim(0, 20)
        a2.set_title(words(lang, "Time for one whole frame", "一整帧的时间", "1 フレーム全体の時間"))
        a2.set_xlabel("ms")
        a2.grid(axis="y", visible=False)
        save(fig, out("pixel-budget", lang))


# ------------------------------------------------------------------ 2. frame loop
def schedule(gpu_ms, period=1000 / 90, first_wait=1.5, cpu=6.5, gpu_after=4.5, first_vsync=20.0, lead=2.5):
    """A small frame scheduler: when each frame is recorded, rendered and shown.
    The compositor starts `lead` ms before each refresh and takes the newest finished frame."""
    frames, gpu_free = [], 0.0
    for i, g in enumerate(gpu_ms):
        wait = first_wait + i * period
        start = max(wait + gpu_after, gpu_free)
        gpu_free = start + g
        frames.append(dict(wait=wait, cpu=(wait, wait + cpu), gpu=(start, gpu_free)))
    shown = []
    for k in range(len(gpu_ms)):
        v = first_vsync + k * period
        done = [i for i, f in enumerate(frames) if f["gpu"][1] <= v - lead]
        shown.append(dict(vsync=v, comp=v - lead, frame=max(done)))
    return frames, shown, period


def fig_frame_loop():
    frames, shown, T = schedule([9.0, 14.0, 9.0])
    cols = [C["z"], C["b"], C["y"]]
    for lang in LANGS:
        fig, ax = plt.subplots(figsize=(10, 5.9))
        lanes = dict(cpu=3, gpu=2, comp=1, disp=0)
        for i, f in enumerate(frames):
            for lane in ("cpu", "gpu"):
                a, b = f[lane]
                ax.add_patch(Rectangle((a, lanes[lane] - 0.3), b - a, 0.6, color=cols[i], alpha=0.85, lw=0))
                ax.text((a + b) / 2, lanes[lane], str(i + 1), color="white", ha="center", va="center", fontsize=17, weight="bold")
            ax.plot([f["wait"] + 0.5], [lanes["cpu"] + 0.44], marker="o", color=C["dark"], ms=8)
        for k, s in enumerate(shown):
            i, v = s["frame"], s["vsync"]
            stale = k > 0 and shown[k - 1]["frame"] == i
            ax.add_patch(Rectangle((s["comp"], lanes["comp"] - 0.3), 2.0, 0.6, color=cols[i], alpha=0.85, lw=0))
            ax.add_patch(Rectangle((v + 0.12, lanes["disp"] - 0.3), T - 0.24, 0.6, facecolor=cols[i], alpha=0.85,
                                   hatch="//" if stale else None, edgecolor="white", lw=0))
            txt = str(i + 1) + (words(lang, " again", "（重复）", "（再表示）") if stale else "")
            ax.text(v + T / 2, lanes["disp"] - 0.02, txt, color="white", ha="center", va="center", fontsize=17, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.12", fc=cols[i], ec="none") if stale else None)
            ax.plot([s["comp"] + 0.15], [lanes["comp"] + 0.44], marker="o", color=C["x"], ms=8)
            ax.plot([v + T / 2], [lanes["disp"] - 0.52], marker="*", color=C["dark"], ms=14, clip_on=False)
            ax.axvline(v, color=C["gray"], lw=1, ls=":", zorder=0)
        # pose -> photon times of the first two refreshes
        mid = [s["vsync"] + T / 2 for s in shown]
        ax.annotate("", (mid[0], 3.62), (frames[0]["wait"] + 0.5, 3.62), arrowprops=dict(arrowstyle="<->", color=C["dark"], lw=1.6))
        ax.text((mid[0] + 2) / 2, 3.68, f"{mid[0] - frames[0]['wait'] - 0.5:.1f} ms", ha="center", va="bottom", fontsize=14)
        ax.annotate("", (mid[0], 0.5), (shown[0]["comp"], 0.5), arrowprops=dict(arrowstyle="<->", color=C["x"], lw=1.6))
        ax.plot([shown[0]["comp"]] * 2, [0.42, 0.7], color=C["x"], lw=1.2)
        ax.text(shown[0]["comp"] - 0.5, 0.5, f"{mid[0] - shown[0]['comp']:.1f} ms", ha="right", va="center", fontsize=14, color=C["x"])
        ax.plot([mid[0], mid[0]], [-0.4, 3.62], color=C["dark"], lw=0.9, ls="--", zorder=0)
        late = frames[1]["gpu"][1]
        ax.annotate(words(lang, "too late", "太迟", "間に合わない"), (late, 2.0), (late + 5.2, 2.42), color=C["b"], fontsize=15,
                    va="center", arrowprops=dict(arrowstyle="->", color=C["b"], lw=1.6))
        ax.set_yticks([3, 2, 1, 0], [words(lang, "App (CPU)", "应用（CPU）", "アプリ（CPU）"), words(lang, "App (GPU)", "应用（GPU）", "アプリ（GPU）"),
                                     words(lang, "Compositor", "合成器", "コンポジタ"), words(lang, "Display", "显示", "ディスプレイ")])
        ax.set_xlim(0, 54)
        ax.set_ylim(-0.75, 4.05)
        ax.set_xlabel(words(lang, "time (ms)", "时间（ms）", "時刻（ms）"))
        ax.grid(visible=False)
        save(fig, out("frame-loop", lang))
    a = mid[0] - frames[0]["wait"] - 0.5
    print(f"   frame loop: render pose {a:.1f} ms before the photons, late pose {mid[0] - shown[0]['comp']:.1f} ms; "
          f"refresh 2 shows frame {shown[1]['frame'] + 1} again, its render pose is {mid[1] - 2.0:.1f} ms old; "
          f"frame 2 done at {frames[1]['gpu'][1]:.1f} ms, compositor had started at {shown[1]['comp']:.1f} ms")


# ------------------------------------------------------------------ 3. stereo frusta
def fig_stereo():
    ipd = 0.063
    PL = projection(FOV_L)
    PR = projection((-40, 50, 45, -50))
    depths = (0.25, 0.5, 1.0, 2.0)
    for lang in LANGS:
        fig = plt.figure(figsize=(9, 9.2))
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.06], hspace=0.2, wspace=0.16)
        a1 = fig.add_subplot(gs[0, :])
        z, h = 0.2, 0.1  # frusta drawn to 20 cm, image planes at 10 cm
        for x0, (tl, tr), col, name in ((-ipd / 2, (l, r), C["x"], "L"), (ipd / 2, (-r, -l), C["z"], "R")):
            a1.add_patch(Polygon([[x0, 0], [x0 + tl * z, z], [x0 + tr * z, z]], closed=True, facecolor=col, alpha=0.16, edgecolor=col, lw=1.6))
            a1.plot([x0, x0], [0, z], color=col, ls="--", lw=1.6)
            a1.plot([x0 + tl * h, x0 + tr * h], [h, h], color=col, lw=5, solid_capstyle="butt")
            a1.plot([x0 + (tl + tr) / 2 * h], [h], marker="|", ms=20, mew=3.4, color=col)
            a1.plot([x0], [0], marker="o", ms=13, color=col)
            a1.text(x0 + np.sign(x0) * 0.017, -0.006, name, color=col, ha="center", va="center", fontsize=19, weight="bold")
        a1.annotate("", (-ipd / 2, -0.016), (ipd / 2, -0.016), arrowprops=dict(arrowstyle="<->", color=C["dark"], lw=1.5))
        a1.text(0, -0.021, "IPD 63 mm", ha="center", va="top", fontsize=15)
        a1.text(-ipd / 2 - 0.021, 0.036, "50°", color=C["x"], fontsize=16, ha="center", va="center")
        a1.text(-ipd / 2 + 0.0135, 0.036, "40°", color=C["x"], fontsize=16, ha="center", va="center")
        a1.set_xlim(-0.275, 0.275)
        a1.set_ylim(-0.045, 0.203)
        a1.set_aspect("equal")
        a1.axis("off")
        a1.set_title(words(lang, "Top view: the straight-ahead ray (dashed) misses the image centre (tick)",
                           "俯视图：正前方光线（虚线）不经过图像中心（短竖线）", "上面図：正面の光線（破線）は画像の中心（目盛）を通らない"), fontsize=15)
        for k, (P, x0, col, name) in enumerate(((PL, -ipd / 2, C["x"], "L"), (PR, ipd / 2, C["z"], "R"))):
            a2 = fig.add_subplot(gs[1, k])
            a2.add_patch(Rectangle((-1, -1), 2, 2, facecolor=col, alpha=0.06, lw=0))
            a2.add_patch(Rectangle((-1, -1), 2, 2, facecolor="none", edgecolor=col, lw=2))
            a2.plot(0, 0, marker="|", ms=20, mew=3.4, color=col)
            ahead = to_ndc(P, [0, 0, -1.0])
            a2.plot([ahead[0]] * 2, [-1, 1], color=col, lw=1.6, ls="--")
            a2.plot(ahead[0], ahead[1], "+", ms=20, mew=3.4, color=col)
            for i, Z in enumerate(depths):
                q = to_ndc(P, [-x0, (-0.35 - 0.2 * i) * Z, -Z])
                a2.plot(q[0], q[1], "o", ms=11, color=C["b"])
                side = 1 if k == 0 else -1
                a2.text(q[0] + 0.09 * side, q[1], f"{Z:g} m", fontsize=15, va="center", ha="left" if k == 0 else "right")
            a2.text(-0.93 if k == 0 else 0.93, -0.93, name, color=col, fontsize=19, weight="bold", ha="left" if k == 0 else "right", va="bottom")
            a2.set_xlim(-1.04, 1.04)
            a2.set_ylim(-1.04, 1.04)
            a2.set_aspect("equal")
            a2.set_xticks([-1, 0, 1])
            a2.set_yticks([-1, 0, 1] if k == 0 else [])
            a2.set_xlabel(r"$x_{ndc}$")
            if k == 0:
                a2.set_ylabel(r"$y_{ndc}$", labelpad=-8)
            a2.grid(visible=False)
        save(fig, out("stereo-frusta", lang))
    print("   stereo: straight ahead at NDC", np.round(to_ndc(PL, [0, 0, -1.0])[:2], 3), np.round(to_ndc(PR, [0, 0, -1.0])[:2], 3))


# ------------------------------------------------------------------ 4. why the lens distorts
F_LENS, RELIEF, THICK, N_D, ABBE = 49.0, 7.0, 10.0, 1.4918, 57.4  # mm; acrylic
CAUCHY_B = (N_D - 1) / ABBE / (1 / 0.4861**2 - 1 / 0.6563**2)
CAUCHY_A = N_D - CAUCHY_B / 0.5876**2


def index(lam):
    """Refractive index at a wavelength in micrometres (two-term Cauchy fit)."""
    return CAUCHY_A + CAUCHY_B / lam**2


def refract(dirs, normals, eta):
    c = -np.sum(dirs * normals, -1, keepdims=True)
    return eta * dirs + (eta * c - np.sqrt(1 - eta**2 * (1 - c**2))) * normals


def trace_lens(theta, n):
    """Rays (height, z) from the pupil centre at angles theta through a plano-convex lens (flat side to
    the eye) to a display in the focal plane of the green design. Snell's law at both surfaces."""
    R = (index(0.53) - 1) * F_LENS
    z_disp = RELIEF + THICK + F_LENS  # principal plane of this lens is at the curved vertex
    dirs = np.stack([np.sin(theta), np.cos(theta)], -1)
    p0 = np.zeros_like(dirs)
    p1 = p0 + (RELIEF / dirs[:, 1])[:, None] * dirs
    dirs = refract(dirs, np.tile([0.0, -1.0], (len(theta), 1)), 1 / n)
    centre = np.array([0.0, RELIEF + THICK - R])
    oc = p1 - centre
    b, q = np.sum(oc * dirs, -1), np.sum(oc * oc, -1) - R * R
    p2 = p1 + (-b + np.sqrt(b * b - q))[:, None] * dirs
    normals = -(p2 - centre) / R
    dirs = refract(dirs, normals, n)
    p3 = p2 + ((z_disp - p2[:, 1]) / dirs[:, 1])[:, None] * dirs
    return np.stack([p0, p1, p2, p3], 1), R, z_disp


def lens_curves():
    th = np.radians(np.linspace(0.05, 50, 400))
    curves = {k: trace_lens(th, index(lam))[0][:, 3, 0] / F_LENS for k, lam in (("R", 0.63), ("G", 0.53), ("B", 0.46))}
    uu, v = curves["G"], np.tan(th)
    A = np.stack([uu**3, uu**5], -1)
    k, *_ = np.linalg.lstsq(A, v - uu, rcond=None)
    return th, curves, k, np.abs(uu + A @ k - v).max()


def fig_lens_rays():
    th, curves, k, err = lens_curves()
    grid = np.linspace(0.0, 0.86, 200)
    seen = {c: np.interp(grid, np.r_[0, h], np.r_[0, np.tan(th)]) for c, h in curves.items()}
    for lang in LANGS:
        fig = plt.figure(figsize=(9.2, 9.6))
        gs = fig.add_gridspec(2, 2, height_ratios=[1.62, 1], hspace=0.26, wspace=0.36)
        ax = fig.add_subplot(gs[0, :])
        rays = np.radians(np.array([10.0, 20, 30, 40]))
        pts, R, z_disp = trace_lens(rays, index(0.53))
        yy = np.linspace(-3, 17.5, 100)
        face = RELIEF + THICK - R + np.sqrt(R * R - yy**2)
        ax.fill(np.r_[RELIEF, face, RELIEF], np.r_[yy[0], yy, yy[-1]], color=C["c"], alpha=0.25, lw=1.2, ec=C["c"])
        ax.plot([0, z_disp], [0, 0], color=C["gray"], lw=1.2, ls="-.")
        ax.plot([z_disp, z_disp], [-3, 45], color=C["dark"], lw=5, solid_capstyle="butt")
        for p, t in zip(pts, rays):
            deg = int(round(np.degrees(t)))
            ax.plot(p[:, 1], p[:, 0], color=C["a"], lw=2)
            ax.plot(z_disp, p[3, 0], "o", color=C["a"], ms=9, zorder=5)
            ideal = F_LENS * np.tan(t)
            ax.plot(z_disp + 3.4, ideal, marker="_", color=C["gray"], ms=15, mew=3.4)
            ax.text(z_disp + 6, ideal, f"{deg}°", color=C["dark"], ha="left", va="center", fontsize=15)
            if ideal - p[3, 0] > 1.5:
                ax.annotate("", (z_disp + 3.4, p[3, 0] - 0.4), (z_disp + 3.4, ideal), arrowprops=dict(arrowstyle="->", color=C["b"], lw=2))
        ax.plot([0], [0], "o", ms=14, color=C["dark"])
        ax.text(0, 3, words(lang, "pupil", "瞳孔", "瞳孔"), ha="center", va="bottom")
        ax.text(9, 19, words(lang, "lens", "透镜", "レンズ"), ha="center", va="bottom", color=C["c"])
        ax.text(z_disp - 1, 46, words(lang, "display", "显示屏", "ディスプレイ"), ha="center", va="bottom")
        ax.set_xlim(-4, 77)
        ax.set_xticks(range(0, 71, 10))
        ax.set_ylim(-3.2, 50)
        ax.set_aspect("equal")
        ax.set_xlabel("mm", labelpad=0)
        ax.set_ylabel("mm")
        ax.grid(visible=False)
        a1 = fig.add_subplot(gs[1, 0])
        a1.plot(grid, grid, color=C["gray"], ls="--", lw=1.6, label=r"$s=p$")
        a1.plot(grid, seen["G"], color=C["a"], label=words(lang, "traced lens", "光线追踪结果", "光線追跡結果"))
        q = grid[::14]
        a1.plot(q, q * (1 + K1 * q**2 + K2 * q**4), "o", color=C["b"], ms=6, label=r"$D(p)$")
        a1.set_xlabel(words(lang, "display position $p$", "显示屏上的位置 $p$", "ディスプレイ上の位置 $p$"))
        a1.set_ylabel(words(lang, "seen at tangent $s$", "看到的正切 $s$", "見える正接 $s$"))
        a1.legend(fontsize=13, frameon=False, loc="upper left")
        a1.set_xlim(0, 0.88)
        a1.set_ylim(0, 1.2)
        a2 = fig.add_subplot(gs[1, 1])
        ref = np.degrees(np.arctan(seen["G"]))
        for c, col in (("B", C["z"]), ("G", C["y"]), ("R", C["x"])):
            a2.plot(ref, 60 * (np.degrees(np.arctan(seen[c])) - ref), color=col)
        a2.text(3, 11.5, words(lang, "blue", "蓝", "青") + " 460 nm", color=C["z"], fontsize=14)
        a2.text(3, -13, words(lang, "red", "红", "赤") + " 630 nm", color=C["x"], fontsize=14)
        a2.set_xlabel(words(lang, "angle from the axis (°)", "与光轴的夹角（°）", "光軸からの角度（°）"))
        a2.set_ylabel(words(lang, "shift against green (′)", "相对绿光的偏移（′）", "緑に対するずれ（′）"))
        a2.set_xlim(0, 48)
        a2.set_ylim(-16, 16)
        save(fig, out("lens-rays", lang))
    i = np.argmin(np.abs(seen["G"] - 1.0))
    print(f"   lens: fit k1 {k[0]:.3f} k2 {k[1]:.3f}, max error {err:.4f}, R {R:.1f} mm; at 45 deg red {100 * (seen['R'][i] / seen['G'][i] - 1):+.2f} % "
          f"blue {100 * (seen['B'][i] / seen['G'][i] - 1):+.2f} %, split {60 * np.degrees(np.arctan(seen['B'][i]) - np.arctan(seen['R'][i])):.1f} arcmin; "
          f"40 deg lands at {pts[-1, 3, 0]:.1f} mm instead of {F_LENS * np.tan(rays[-1]):.1f} mm")


# ------------------------------------------------------------------ 5. pre-warp
def fig_prewarp():
    ticks = np.linspace(-1, 1, 9)
    s = np.linspace(-1, 1, 200)
    lines = [np.stack([np.full_like(s, t), s], -1) for t in ticks] + [np.stack([s, np.full_like(s, t)], -1) for t in ticks]
    disp = 0.82  # half size of the drawn part of the display (tangent units)
    for lang in LANGS:
        fig, axs = plt.subplots(2, 2, figsize=(8.8, 8.7), gridspec_kw=dict(hspace=0.06, wspace=0.08))
        for row, image in enumerate((lambda q: q * 0.72, lambda q: prewarp(q))):
            for col in range(2):
                ax = axs[row, col]
                for i, q in enumerate(lines):
                    p = image(q)
                    p = p if col == 0 else lens(p)
                    edge = i % len(ticks) in (0, len(ticks) - 1)
                    ax.plot(p[:, 0], p[:, 1], color=C["a"] if edge else C["z"], lw=2.6 if edge else 1.5)
                lim = disp if col == 0 else 1.18
                ax.set_xlim(-lim, lim)
                ax.set_ylim(-lim, lim)
                ax.set_aspect("equal")
                ax.set_xticks([])
                ax.set_yticks([])
                ax.grid(visible=False)
                for sp in ax.spines.values():
                    sp.set_visible(True)
                    sp.set_color(C["gray"])
        axs[0, 0].set_title(words(lang, "On the display", "显示屏上的图像", "ディスプレイ上の画像"))
        axs[0, 1].set_title(words(lang, "Through the lens", "透过透镜看到", "レンズ越しの見え方"))
        axs[0, 0].set_ylabel(words(lang, "no correction", "不校正", "補正なし"), fontsize=16)
        axs[1, 0].set_ylabel(words(lang, "with pre-warp $D^{-1}$", "预畸变 $D^{-1}$ 之后", "事前補正 $D^{-1}$ あり"), fontsize=16)
        save(fig, out("lens-prewarp", lang))


# ------------------------------------------------------------------ 6. pixel density
def fig_density():
    e = np.linspace(0, 50, 201)
    v = np.tan(np.radians(e))
    sec2 = 1 + v * v
    uu = prewarp(np.stack([v, 0 * v], -1))[:, 0]
    slope = 1 + 3 * K1 * uu**2 + 5 * K2 * uu**4
    panel = F_PANEL / slope * sec2 * np.pi / 180
    buf = F_EYE * sec2 * np.pi / 180
    for lang in LANGS:
        fig, ax = plt.subplots(figsize=(9, 5.2))
        ax.plot(e, panel, color=C["dark"], label=words(lang, "display behind the lens", "透过透镜的显示屏", "レンズ越しのディスプレイ"))
        ax.plot(e, buf, color=C["a"], label=words(lang, "eye buffer, render scale 1.0", "眼缓冲，渲染比例 1.0", "アイバッファ、レンダースケール 1.0"))
        ax.plot(e, 1.2 * buf, color=C["a"], ls="--", label=words(lang, "eye buffer, render scale 1.2", "眼缓冲，渲染比例 1.2", "アイバッファ、レンダースケール 1.2"))
        ax.fill_between(e, buf, panel, where=buf < panel, color=C["b"], alpha=0.16, lw=0)
        ax.fill_between(e, buf, panel, where=buf > panel, color=C["z"], alpha=0.16, lw=0)
        ax.text(10, 20.3, words(lang, "too few pixels", "像素不足", "画素が足りない"), color=C["b"], ha="center", fontsize=15)
        ax.annotate(words(lang, "more than the display shows", "超过显示屏能显示的量", "ディスプレイの表示能力を超える"), (47.6, 28.6), (37.5, 38.5),
                    color=C["z"], ha="right", fontsize=15, va="center", arrowprops=dict(arrowstyle="->", color=C["z"], lw=1.5))
        ax.set_xlabel(words(lang, "angle from the axis (°)", "与光轴的夹角（°）", "光軸からの角度（°）"))
        ax.set_ylabel(words(lang, "pixels per degree", "每度像素数（PPD）", "1 度あたりの画素数（PPD）"))
        ax.set_xlim(0, 50)
        ax.set_ylim(0, 44)
        ax.legend(frameon=False, fontsize=14, loc="lower right")
        save(fig, out("pixel-density", lang))
    cross = [np.interp(0, (s * buf - panel), e) for s in (1.0, 1.2)]
    print(f"   density: centre {buf[0]:.1f} vs {panel[0]:.1f} PPD, 50 deg {buf[-1]:.1f} vs {panel[-1]:.1f}; buffer passes the panel at {cross[0]:.1f} deg "
          f"(scale 1.0), {cross[1]:.1f} deg (1.2); 1:1 centre needs scale {F_PANEL / F_EYE:.2f}")


# ------------------------------------------------------------------ 7. what reprojection cannot know
def warp_row(depth, b, px=F_PANEL):
    """Forward-warp one image row (depth per pixel) to an eye that moved b metres to the right."""
    n = len(depth)
    j = np.round(np.arange(n) - b / depth * px).astype(int)
    z = np.full(n, np.inf)
    for k, dep in zip(j, depth):
        if 0 <= k < n:
            z[k] = min(z[k], dep)
    return z


def count_hole(z1, z2, b, n=2400):
    x = (np.arange(n) + 0.5 - n / 2) / F_PANEL
    z = warp_row(np.where(np.abs(x) < 0.15, z1, z2), b)
    return np.isinf(z[150:-150]).sum()


def fig_reprojection():
    yaw = -5.0  # rot_y turns the view direction -z to the left for positive angles
    corners = np.array([[l, u, -1], [r, u, -1], [r, d, -1], [l, d, -1]])
    old_in_new = corners @ rot_y(yaw)  # directions of the rendered corners in the display-time eye frame
    old_in_new = old_in_new[:, :2] / -old_in_new[:, 2:]
    g = 5.0
    gl, gr, gu, gd = np.tan(np.radians(np.array(FOV_L) + np.array([-g, g, g, -g])))
    for lang in LANGS:
        fig = plt.figure(figsize=(9.8, 8.9))
        gs = fig.add_gridspec(2, 2, height_ratios=[1.08, 1], hspace=0.34, wspace=0.12)
        ax = fig.add_subplot(gs[0, 0])
        ax.add_patch(Rectangle((l, d), r - l, u - d, facecolor="black", lw=0))
        cover = Polygon(old_in_new, closed=True, facecolor=C["fill"], edgecolor=C["a"], lw=2)
        ax.add_patch(cover)
        ax.add_patch(Rectangle((l, d), r - l, u - d, facecolor="none", edgecolor=C["dark"], lw=2.6))
        ax.add_patch(Polygon([[gl, gd], [gr, gd], [gr, gu], [gl, gu]], closed=True, facecolor="none", edgecolor=C["gray"], lw=1.6, ls="--"))
        ax.text(-0.36, -0.1, words(lang, "rendered\nimage", "已渲染的\n图像", "描画済みの\n画像"), color=C["a"], ha="center", va="center")
        ax.annotate(words(lang, "black", "黑边", "黒"), (0.5 * (old_in_new[1, 0] + r), 0.62),
                    (0.2, 0.62), color=C["dark"], va="center", ha="center", arrowprops=dict(arrowstyle="->", lw=1.6, color=C["dark"]))
        ax.set_xlim(gl - 0.12, gr + 0.12)
        ax.set_ylim(gd - 0.1, gu + 0.1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(words(lang, "Rotation: 5° to the right", "旋转：向右 5°", "回転：右へ 5°"))
        a2 = fig.add_subplot(gs[0, 1])
        e0, e1, z1, z2, h = np.array([-0.35, 0.0]), np.array([0.35, 0.0]), 1.35, 3.0, 0.42  # not to scale
        wall = lambda eye, x: eye[0] + (x - eye[0]) * z2 / z1  # noqa: E731
        hole = (wall(e1, h), wall(e0, h))
        a2.plot([-2.2, 2.2], [z2, z2], color=C["dark"], lw=4, solid_capstyle="butt")
        a2.add_patch(Polygon([e1, [hole[0], z2], [hole[1], z2]], closed=True, facecolor=C["b"], alpha=0.22, lw=0))
        a2.plot(hole, [z2, z2], color=C["b"], lw=8, solid_capstyle="butt")
        a2.plot([-h, h], [z1, z1], color=C["y"], lw=7, solid_capstyle="butt")
        a2.plot([e0[0], hole[1]], [0, z2], color=C["a"], lw=1.8)
        a2.plot([e1[0], hole[0]], [0, z2], color=C["x"], lw=1.8)
        a2.plot([e1[0], hole[1]], [0, z2], color=C["x"], lw=1.8, ls="--")
        a2.plot(*e0, "o", ms=12, color=C["a"])
        a2.plot(*e1, "o", ms=12, color=C["x"])
        a2.text(e0[0] - 0.05, -0.2, words(lang, "render", "渲染时", "描画時"), color=C["a"], ha="right", va="top")
        a2.text(e1[0] + 0.05, -0.2, words(lang, "display", "显示时", "表示時"), color=C["x"], ha="left", va="top")
        a2.annotate("", (e1[0] - 0.12, 0), (e0[0] + 0.12, 0), arrowprops=dict(arrowstyle="->", lw=1.6, color=C["dark"]))
        a2.text(0, 0.08, "$b$", ha="center", va="bottom", fontsize=18)
        a2.text(np.mean(hole), z2 + 0.13, words(lang, "never rendered", "从未渲染", "未描画"), color=C["b"], ha="center", va="bottom")
        a2.annotate("$z_1$", (-1.15, z1), (-1.15, 0.28), ha="center", fontsize=18, arrowprops=dict(arrowstyle="->", color=C["gray"]))
        a2.annotate("$z_2$", (-1.85, z2), (-1.85, 0.28), ha="center", fontsize=18, arrowprops=dict(arrowstyle="->", color=C["gray"]))
        a2.set_xlim(-2.3, 2.3)
        a2.set_ylim(-0.75, 3.5)
        a2.set_aspect("equal")
        a2.axis("off")
        a2.set_title(words(lang, "Translation: a hole opens", "平移：出现空洞", "並進：穴が開く"))
        a3 = fig.add_subplot(gs[1, :])
        zz = np.linspace(0.35, 3.0, 200)
        dots = np.array([0.4, 0.5, 0.6, 0.8, 1.0, 1.5, 2.0])
        for b, col in ((0.02, C["x"]), (0.01, C["b"]), (0.005, C["y"])):
            a3.plot(zz, F_PANEL * b * (1 / zz - 1 / 3), color=col, label=f"$b$ = {b * 100:g} cm")
            a3.plot(dots, [count_hole(q, 3.0, b) for q in dots], "o", color=col, ms=6)
        a3.set_xlabel(words(lang, "distance of the near object $z_1$ (m), wall at 3 m", "近处物体的距离 $z_1$（m），墙在 3 m 处",
                            "手前の物体までの距離 $z_1$（m）、壁は 3 m"))
        a3.set_ylabel(words(lang, "hole width (px)", "空洞宽度（px）", "穴の幅（px）"))
        a3.set_xlim(0.35, 3.0)
        a3.set_ylim(0, 72)
        a3.legend(frameon=False, fontsize=15)
        save(fig, out("reprojection", lang))
    X, Y = tangent_grid(800)
    q = np.stack([X, Y, -np.ones_like(X)], -1) @ rot_y(yaw).T
    x, y = q[..., 0] / -q[..., 2], q[..., 1] / -q[..., 2]
    black = 1 - np.mean((x >= l) & (x <= r) & (y >= d) & (y <= u))
    print(f"   reprojection: black at {yaw:g} deg {100 * black:.1f} %, 5 deg margin costs x{(gr - gl) * (gu - gd) / ((r - l) * (u - d)):.2f} pixels; "
          f"hole b 1 cm, 0.6 m vs 3 m: {F_PANEL * 0.01 * (1 / 0.6 - 1 / 3):.1f} px, counted {count_hole(0.6, 3.0, 0.01)}")


# ------------------------------------------------------------------ 8. spacewarp
def spacewarp_errors(fps, amp=150.0, freq=1.0):
    """Largest position error (mm) of the in-between frame for a hand on a sine, app at fps frames per second."""
    T, t = 1 / fps, np.linspace(0, 1, 4001)
    x = lambda t: amp * np.sin(2 * np.pi * freq * t)  # noqa: E731
    hold = np.abs(x(t + T / 2) - x(t)).max()
    extra = np.abs(x(t + T / 2) - x(t) - (x(t) - x(t - T)) / 2).max()
    inter = np.abs(x(t - T / 2) - (x(t) + x(t - T)) / 2).max()
    return hold, extra, inter


def fig_spacewarp():
    amp, T = 150.0, 1 / 36  # mm, s between rendered frames
    x = lambda t: amp * np.sin(2 * np.pi * t)  # noqa: E731
    fps = np.linspace(24, 90, 60)
    E = np.array([spacewarp_errors(f) for f in fps])
    for lang in LANGS:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 8.2), gridspec_kw=dict(height_ratios=[1.1, 1], hspace=0.36))
        tt = np.linspace(0, 0.36, 400)
        a1.plot(1000 * tt, x(tt), color=C["gray"], lw=1.8, label=words(lang, "true position", "真实位置", "真の位置"))
        sel = np.arange(0, 13) * T
        mid = sel + T / 2
        a1.plot(1000 * sel, x(sel), "o", color=C["dark"], ms=9, label=words(lang, "rendered frame", "渲染帧", "描画したフレーム"))
        a1.plot(1000 * mid, x(sel), "s", color=C["x"], ms=8, label=words(lang, "in between: old frame repeated", "中间帧：重复旧帧", "中間：前のフレームを再表示"))
        a1.plot(1000 * mid, x(sel) + (x(sel) - x(sel - T)) / 2, "D", color=C["a"], ms=8, label=words(lang, "in between: extrapolated", "中间帧：外推", "中間：外挿"))
        a1.set_xlim(0, 360)
        a1.set_ylim(0, 172)
        a1.set_xlabel(words(lang, "time (ms)", "时间（ms）", "時刻（ms）"))
        a1.set_ylabel(words(lang, "hand position (mm)", "手的位置（mm）", "手の位置（mm）"))
        a1.legend(frameon=False, fontsize=14, loc="lower right")
        for i, (col, name) in enumerate(((C["x"], words(lang, "old frame repeated", "重复旧帧", "前のフレームを再表示")),
                                         (C["a"], words(lang, "extrapolated", "外推", "外挿")),
                                         (C["y"], words(lang, "interpolated, but shown later", "内插，但显示更晚", "内挿、ただし表示は遅れる")))):
            a2.plot(fps, E[:, i], color=col)
            a2.plot([36, 45, 60], [spacewarp_errors(f)[i] for f in (36, 45, 60)], "o", color=col, ms=8)
            xy = ((62, 9.0), (62, 0.7), (26, 0.105))[i]
            a2.text(*xy, name, color=col, fontsize=14, va="bottom", ha="left")
        px = 500 * np.tan(np.radians(1 / PANEL_PPD))
        a2.axhline(px, color=C["dark"], ls=":", lw=1.6)
        a2.text(24.5, px * 0.93, words(lang, "one display pixel at 0.5 m", "0.5 m 处的一个显示像素", "0.5 m での 1 表示画素"), fontsize=13, va="top")
        a2.set_yscale("log")
        a2.set_ylim(0.06, 34)
        a2.set_yticks([0.1, 1, 10], ["0.1", "1", "10"])
        a2.set_xlim(24, 90)
        a2.set_xticks([24, 36, 45, 60, 72, 90])
        a2.set_xlabel(words(lang, "frames per second rendered by the app", "应用每秒渲染的帧数", "アプリが 1 秒に描画するフレーム数"))
        a2.set_ylabel(words(lang, "largest error (mm)", "最大误差（mm）", "最大誤差（mm）"))
        save(fig, out("spacewarp", lang))
    acc = amp * (2 * np.pi) ** 2
    for f in (36, 45, 60):
        e = spacewarp_errors(f)
        print(f"   spacewarp {f} fps: hold {e[0]:.1f}, extrapolated {e[1]:.2f} (3aT^2/8 = {3 * acc / f**2 / 8:.2f}), interpolated {e[2]:.2f} mm "
              f"(aT^2/8 = {acc / f**2 / 8:.2f}); px at 0.5 m " + ", ".join(f"{np.degrees(np.arctan(q / 500)) * 25:.1f}" for q in e))
    print(f"   spacewarp: peak speed {amp * 2 * np.pi / 1000:.2f} m/s, acceleration {acc / 1000:.2f} m/s^2, one pixel {px:.2f} mm")


# ------------------------------------------------------------------ 9. acuity and shading rates
RATE_COL = {1: "#ffffff", 2: "#e3d7f2", 4: "#c3aae0", 8: "#9a79c6", 16: "#6b4a9b"}
RATE_NAME = {1: "1×1", 2: "2×1", 4: "2×2", 8: "4×2", 16: "4×4"}


def fig_acuity():
    from matplotlib.colors import ListedColormap
    X, Y = tangent_grid(700)
    maps = [rates(pixels_per_sample(X, Y, PANEL_PPD, 5.0, g)) for g in ((0, 0), (20, 10))]
    e = np.linspace(0, 40, 200)
    for lang in LANGS:
        fig = plt.figure(figsize=(9.6, 9.2))
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.12], hspace=0.34, wspace=0.1)
        ax = fig.add_subplot(gs[0, :])
        lo, hi = 2 / (W0 + 1.65 / 60 * e), 2 / (W0 + SLOPE * e)
        ax.fill_between(e, lo, hi, color=C["a"], alpha=0.25, lw=0)
        ax.plot(e, hi, color=C["a"], label=words(lang, "the eye can use", "眼睛能分辨的上限", "眼が利用できる上限"))
        for ppd, name in ((25, "Quest 3"), (37, "Meta VR Glasses")):
            ax.axhline(ppd, color=C["dark"], lw=1.5, ls="--")
            ax.text(39.6, ppd * 1.06, f"{name}: {ppd} PPD", ha="right", va="bottom", fontsize=14)
            es = (2 / ppd - W0) / SLOPE
            ax.plot([es], [ppd], "o", color=C["x"], ms=9, zorder=5)
            ax.text(es + 0.7, ppd * 1.05, f"{es:.1f}°", color=C["x"], fontsize=13.5, va="bottom")
        ax.set_yscale("log")
        ax.set_yticks([2, 5, 10, 20, 50, 100], ["2", "5", "10", "20", "50", "100"])
        ax.minorticks_off()
        ax.set_ylim(1.6, 120)
        ax.set_xlim(0, 40)
        ax.set_xlabel(words(lang, "eccentricity $e$ (°)", "离心率 $e$（°）", "偏心度 $e$（°）"))
        ax.set_ylabel(words(lang, "pixels per degree", "每度像素数（PPD）", "1 度あたりの画素数"))
        ax.legend(frameon=False, loc="lower left")
        cm = ListedColormap([RATE_COL[k] for k in (1, 2, 4, 8, 16)])
        for k, (m, gaze) in enumerate(zip(maps, ((0, 0), (20, 10)))):
            a = fig.add_subplot(gs[1, k])
            a.imshow(np.log2(m), origin="lower", extent=(l, r, d, u), cmap=cm, vmin=-0.5, vmax=4.5, interpolation="nearest", rasterized=True)
            a.plot(*np.tan(np.radians(gaze)), marker="+", ms=18, mew=3, color=C["x"])
            a.set_xticks([])
            a.set_yticks([])
            a.grid(visible=False)
            for sp in a.spines.values():
                sp.set_visible(True)
            a.set_title(words(lang, "gaze at the centre", "注视中心", "視線が中央") if k == 0
                        else words(lang, "gaze 20° right, 10° up", "注视右 20°、上 10°", "視線が右 20°、上 10°"))
        handles = [Rectangle((0, 0), 1, 1, facecolor=RATE_COL[k], edgecolor=C["gray"]) for k in (1, 2, 4, 8, 16)]
        fig.legend(handles, [RATE_NAME[k] for k in (1, 2, 4, 8, 16)], loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.51, 0.015),
                   fontsize=15, handlelength=1.4, columnspacing=1.6)
        save(fig, out("acuity", lang))
    share = [np.mean(maps[0] == k) for k in (1, 2, 4, 8, 16)]
    print("   acuity: share of the buffer per rate, gaze centre, 5 deg margin:", ", ".join(f"{RATE_NAME[k]} {100 * s:.1f} %" for k, s in zip((1, 2, 4, 8, 16), share)))


# ------------------------------------------------------------------ 10. foveation savings
def fig_savings():
    X, Y = tangent_grid(700)
    margins = np.linspace(0, 25, 26)
    gains = {ppd: np.array([1 / np.mean(1 / rates(pixels_per_sample(X, Y, ppd, m))) for m in margins]) for ppd in (F_EYE * np.pi / 180, PANEL_PPD)}
    G = np.linspace(1, 16, 200)
    for lang in LANGS:
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 5.0), gridspec_kw=dict(wspace=0.3))
        for (ppd, g), col in zip(gains.items(), (C["b"], C["a"])):
            a1.plot(margins, g, color=col, label=f"{ppd:.1f} PPD" if ppd < 20 else f"{ppd:.0f} PPD")
        a1.set_xlabel(words(lang, "margin around the gaze $\\delta$ (°)", "注视点余量 $\\delta$（°）", "視線まわりのマージン $\\delta$（°）"))
        a1.set_ylabel(words(lang, "shading reduction $G$", "着色量减少倍数 $G$", "シェーディング削減倍率 $G$"))
        a1.set_ylim(0, 16)
        a1.set_xlim(0, 25)
        a1.legend(frameon=False, title=words(lang, "buffer centre", "缓冲区中心", "バッファ中央"), title_fontsize=14, fontsize=14)
        for p, col in ((0.9, C["y"]), (0.6, C["a"]), (0.4, C["b"])):
            a2.plot(G, 1 / (1 - p + p / G), color=col)
            a2.text(15.8, 1 / (1 - p + p / 16) + 0.12, f"$\\phi$ = {p:g}", color=col, ha="right", va="bottom", fontsize=15)
        a2.set_xlabel(words(lang, "shading reduction $G$", "着色量减少倍数 $G$", "シェーディング削減倍率 $G$"))
        a2.set_ylabel(words(lang, "GPU speed-up", "GPU 总加速比", "GPU 全体の高速化率"))
        a2.set_xlim(1, 16)
        a2.set_ylim(1, 7)
        save(fig, out("foveation-savings", lang))
    for ppd, g in gains.items():
        print(f"   savings {ppd:.1f} PPD:", ", ".join(f"margin {m:.0f}: x{q:.2f}" for m, q in zip(margins, g) if m in (0, 5, 10, 20)))


# ------------------------------------------------------------------ 11. memory traffic of a tiled GPU
N_PX = 2 * 1680 * 1760
TRAFFIC = [  # (name en, zh, ja, bytes per pixel written, bytes per pixel read)
    ("forward, MSAA in the tile", "前向，MSAA 留在 tile 内", "フォワード、MSAA はタイル内", 4, 0),
    ("+ one HDR post pass", "+ 一个 HDR 后处理 pass", "+ HDR ポストプロセス", 8 + 4, 8),
    ("MSAA samples stored", "MSAA 样本写回内存", "MSAA サンプルをメモリへ", 16 + 4, 16),
    ("deferred + post", "延迟着色 + 后处理", "ディファード + ポストプロセス", 20 + 8 + 4, 20 + 8),
]


def fig_tiled():
    for lang in LANGS:
        fig, ax = plt.subplots(figsize=(9.4, 4.7))
        for i, (en, zh, ja, w, rd) in enumerate(TRAFFIC):
            mw, mr = w * N_PX / 1e6, rd * N_PX / 1e6
            ax.barh(i, mw, color=C["b"], height=0.62, label=words(lang, "written", "写入", "書き込み") if i == 0 else None)
            ax.barh(i, mr, left=mw, color=C["z"], height=0.62, label=words(lang, "read back", "读回", "読み戻し") if i == 1 else None)
            ax.text(mw + mr + 5, i, f"{mw + mr:.0f} MB, {(mw + mr) * 90 / 1000:.1f} GB/s", va="center", fontsize=14)
        ax.set_yticks(range(len(TRAFFIC)), [words(lang, *t[:3]) for t in TRAFFIC])
        ax.invert_yaxis()
        ax.set_xlim(0, 520)
        ax.set_xlabel(words(lang, "main-memory traffic per frame (MB); GB/s at 90 Hz", "每帧主存流量（MB）；GB/s 按 90 Hz 计",
                            "1 フレームのメインメモリ転送量（MB）、GB/s は 90 Hz 時"))
        ax.grid(axis="y", visible=False)
        ax.legend(frameon=False, loc="upper right", fontsize=14)
        save(fig, out("tiled-budget", lang))
    for t in TRAFFIC:
        tot = (t[3] + t[4]) * N_PX
        print(f"   tiled: {t[0]:28s} {t[3] + t[4]:3d} B/px {tot / 1e6:6.1f} MB {tot * 90 / 1e9:5.2f} GB/s")


FIGS = dict(budget=fig_pixel_budget, loop=fig_frame_loop, stereo=fig_stereo, rays=fig_lens_rays, prewarp=fig_prewarp, density=fig_density,
            reprojection=fig_reprojection, spacewarp=fig_spacewarp, acuity=fig_acuity, savings=fig_savings, tiled=fig_tiled)

if __name__ == "__main__":
    for name in sys.argv[1:] or FIGS:
        FIGS[name]()
