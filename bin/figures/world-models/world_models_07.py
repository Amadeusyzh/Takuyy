"""Figures for world-models post 07 (Build a tiny world model).

    OMP_NUM_THREADS=1 python3 bin/figures/world-models/world_models_07.py

Needs numpy and matplotlib. Importing tinywm runs the whole code of the post (about one minute) and
prints its numbers; the figures use the episodes and models of that run. The rest of the time goes to
repeated experiments: the learning loop with 8 seeds and the planner comparisons (about 5 minutes).
Writes assets/img/blog/world-models/07-*.svg, in three languages where a figure contains words, and
prints the additional numbers quoted in the post.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")  # small matrices: more threads only slow them down

import time

from wm_common import *  # noqa: F401,F403
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.lines import Line2D

BLUE, ORANGE, PURPLE, GREEN, RED, GRAY, DARK = (C["z"], C["b"], C["a"], C["y"], C["x"], C["gray"], C["dark"])
PURPLES = LinearSegmentedColormap.from_list("p", ["#ffffff", "#d9c8ee", "#9467bd", "#3f1d63"])
DEG = 180 / np.pi


# ------------------------------------------------------------------------------------ experiments
def energy(s):
    """Zero for the rod upright at rest, -30 for the rod hanging at rest."""
    return 0.5 * s[..., 1] ** 2 + 15 * (np.cos(s[..., 0]) - 1)


T0 = time.time()


def say(*a):
    print(f"[{time.time() - T0:4.0f} s]", *a, flush=True)


def single_runs(tw):
    """Everything that needs only the episodes and models of the tutorial run."""
    D = {}
    random_data = tw.episodes[:5]
    before = tw.Ensemble(4, 2, seed=0).fit(*tw.dataset(random_data))  # the model of sections 3 to 5
    after = tw.model                                                 # trained on 90 s of data
    rng = np.random.default_rng(7)

    # push along the motion
    s, path, torque = tw.HANGING, [tw.HANGING], []
    while abs(s[0] - np.pi) < np.pi:
        torque.append(2.0 if s[1] >= 0 else -2.0)
        s = tw.step(s, torque[-1])
        path.append(s)
    D["pump"], D["pump_u"] = np.array(path), np.array(torque)

    # random torques: energy of many episodes, and a swing-up planned with the true model
    many, E = np.tile(tw.HANGING, (4000, 1)), [-30.0]
    top = np.zeros(len(many))
    for _ in range(200):
        many = tw.step(many, rng.uniform(-2, 2, len(many)), rng)
        top = np.maximum(top, np.abs(many[:, 0] - np.pi))
        E.append(energy(many).mean())
    D["energy_mean"] = np.array(E)
    say(f"random torques: mean energy after 200 steps {E[-1]:.2f}, theory {-30 + 200 * 0.0155:.2f}; "
        f"largest swing of 4000 episodes, median {np.median(top) * DEG:.0f}, maximum {top.max() * DEG:.0f} degrees")
    D["random"] = np.stack([e[0] for e in random_data])
    D["swing_up"] = tw.run(tw.mpc(tw.replay, np.random.default_rng(1)), None)[0]

    # learned noise of the five members near the bottom
    near = np.concatenate([e[0][:-1] for e in tw.test])[::4]
    D["u"] = np.linspace(-2, 2, 41)
    D["noise"] = np.stack([np.median(before(tw.features(near, u))[1][..., 1], axis=1) for u in D["u"]], 1)

    # slices: change of velocity at rest and without torque, for every angle
    phi = np.linspace(-np.pi, np.pi, 181)
    line = np.stack([phi + np.pi, 0 * phi], -1)
    D["phi"], D["slice_true"] = phi, (tw.step(line, 0.0) - line)[:, 1]
    D["slice_before"] = before(tw.features(line, 0.0))[0][..., 1]
    D["slice_after"] = after(tw.features(line, 0.0))[0][..., 1]

    # dreams from two starts and the error after k steps
    H = 40
    starts = np.array([[np.pi + 0.5, 0.0], [0.08, 0.0]])
    U = np.repeat(rng.uniform(-1, 1, (2, H // 5)), 5, axis=1)
    D["dream_true"], D["dream_models"] = tw.replay(starts, U), tw.dream(before, starts, U)
    U = rng.uniform(-2, 2, (500, H))
    near_bottom, near_top = np.concatenate([e[0][:-1] for e in tw.test])[::2], rng.normal(0, 0.05, (500, 2))
    for name, m in (("before", before), ("after", after)):
        for where, s in (("bottom", near_bottom), ("top", near_top)):
            d = tw.distance(tw.dream(m, s, U), tw.replay(s, U))
            D[f"error_{name}_{where}"] = np.median(d, axis=(0, 1))
            say(f"{name}, start near the {where}: median error after 1, 5, 10, 20, 40 steps",
                D[f"error_{name}_{where}"][[1, 5, 10, 20, 40]].round(4))

    # Jacobians of one step in the metric of tw.distance
    scale = np.array([1.0, np.sqrt(15)])
    def largest(f, s, h=0.05):
        J = np.stack([(f(s + h * scale * e) - f(s - h * scale * e)) / scale / (2 * h) for e in np.eye(2)], -1)
        return np.abs(np.linalg.eigvals(J)).max(-1)
    for name, s in (("hanging", tw.HANGING), ("upright", np.zeros(2))):
        say(f"{name}: largest |eigenvalue| of the true step", largest(lambda s: tw.step(s, 0.0), s, 1e-4).round(4),
            *(f"{n} {largest(lambda s: s + m(tw.features(s[None], 0.0))[0][:, 0], s).round(3)}"
              for n, m in (("before", before), ("after", after))))

    # maps: error of the ensemble mean and disagreement, averaged over three torques
    phi, om = np.linspace(-np.pi, np.pi, 121), np.linspace(-8, 8, 81)
    G = np.stack(np.meshgrid(phi + np.pi, om), -1)
    D["map_phi"], D["map_om"] = phi, om
    for name, m in (("before", before), ("after", after)):
        err, dis = [], []
        for u in (-2.0, 0.0, 2.0):
            mu = m(tw.features(G.reshape(-1, 2), u))[0] / scale
            truth = (tw.step(G, u) - G).reshape(-1, 2) / scale
            err.append(np.linalg.norm(mu.mean(0) - truth, axis=-1))
            dis.append(np.sqrt(((mu - mu.mean(0)) ** 2).sum(-1).mean(0)))
        err, dis = np.mean(err, 0), np.mean(dis, 0)
        D[f"map_error_{name}"], D[f"map_spread_{name}"] = err.reshape(G.shape[:2]), dis.reshape(G.shape[:2])
        rank = lambda a: np.argsort(np.argsort(a))
        say(f"map {name}: median error {np.median(err):.4f}, median spread {np.median(dis):.4f}, "
            f"median ratio {np.median(err / dis):.2f}, share with error > 3 spreads {np.mean(err > 3 * dis):.2f}, "
            f"rank correlation {np.corrcoef(rank(err), rank(dis))[0, 1]:.2f}")

    # CEM with the exact model from the horizontal rod at rest, round by round
    side = np.array([np.pi / 2, 0.0])
    r, mean, std, n, rounds = np.random.default_rng(0), np.zeros(25), np.full(25, 1.5), 100, []
    for _ in range(4):
        U = np.clip(r.normal(mean, std, (n, 25)), -2, 2)
        paths = tw.replay(side, U)
        J = tw.cost(paths[:, 1:], U).sum(-1)
        best = np.argsort(J)[:10]
        mean, std = U[best].mean(0), U[best].std(0)
        rounds.append(dict(paths=paths, best=best, mean=mean, std=std, J=J,
                           plan=tw.replay(side, mean[None])[0]))
    D["cem"] = rounds
    say("CEM from the horizontal rod: mean cost of the elites per round", [round(float(q["J"][q["best"]].mean()), 1) for q in rounds],
        "| the last plan ends", bottom(rounds[-1]["plan"][-1, 0]).round(1), "degrees from the bottom with", rounds[-1]["plan"][-1, 1].round(2), "rad/s")
    D["rounds"] = np.stack([e[0] for e in tw.episodes])

    # PCA of the frames
    R = tw.R
    flat = tw.flat
    variance, W = np.linalg.eigh(flat.T @ flat)
    variance, W = variance[::-1], W[:, ::-1]
    D["R"], D["variance"], D["basis"] = R, variance / variance.sum(), W[:, :8].T.reshape(8, R, R)
    frame = tw.render(np.array(2.3))
    D["frame"] = frame.reshape(R, R)
    D["Ks"] = [2, 4, 8, 12]
    D["rebuilt"] = [(tw.mean + (frame - tw.mean) @ W[:, :k] @ W[:, :k].T).reshape(R, R) for k in D["Ks"]]
    turn = np.linspace(0, 2 * np.pi, 361)
    D["turn"], D["turn_z"] = turn, (tw.render(turn) - tw.mean) @ W[:, :8]
    D["mean_frame"] = tw.mean.reshape(R, R)
    say("share of the variance in components 1 to 12 (%)", (100 * D["variance"][:12]).round(1))

    # dreamed frames of one typical test episode, and the errors of all of them
    paths = {"plain": tw.dream_frames(tw.z0, tw.z1, tw.torques[:, 1:]),
             "snapped": tw.dream_frames(tw.z0, tw.z1, tw.torques[:, 1:], tw.codes)}
    true = tw.truth[:, 1:, 0]
    D["dream_err"], D["dream_off"], miss = {}, {}, {}
    for name, p in paths.items():
        j = tw.nearest(p, tw.rods)
        miss[name] = np.abs(tw.wrap(tw.angles[j] - true))
        D["dream_err"][name] = np.median(miss[name], axis=(0, 1))
        D["dream_off"][name] = np.median(np.linalg.norm(p - tw.rods[j], axis=-1), axis=(0, 1))
    D["dream_err"]["state"] = np.median(np.abs(tw.wrap(tw.dreamed["state model"] - true)), axis=(0, 1))
    radius = np.sqrt((tw.Z ** 2).sum(-1).mean())
    D["radius"] = radius
    say("typical distance of a latent from the mean", radius.round(2), "| distance from the nearest rod after 5, 10, 20, 40, 60 steps",
        {n: (v[[5, 10, 20, 40, 60]] / radius).round(3).tolist() for n, v in D["dream_off"].items()})
    typical = sum(np.abs(np.log(miss[n][0][:, k] + 1e-3) - np.log(np.median(miss[n][:, :, k]) + 1e-3))
                  for n in miss for k in (10, 20, 30))
    pick = int(np.argmin(typical))
    D["shown"] = [0, 5, 10, 15, 20, 25, 30, 40, 50, 60]
    D["strip"] = {"true": tw.render(true[pick])[D["shown"]].reshape(-1, R, R),
                  **{n: tw.decode(p[0, pick, D["shown"]]).reshape(-1, R, R) for n, p in paths.items()}}
    say(f"strip: test episode {pick}, angle errors of member 0",
        {n: miss[n][0, pick, D["shown"]].round(2).tolist() for n in miss})
    return D


def repeated_runs(tw):
    """Planner comparisons and the learning loop, each with several seeds."""
    D = {}

    # planners with the true model: cost against the number of plans per decision
    def costs(make, seeds):
        return np.array([tw.run(make(r), r)[2].sum() for r in map(np.random.default_rng, range(seeds))])
    D["n_shoot"] = np.array([100, 200, 400, 1000, 2000, 4000])
    D["shoot"] = np.stack([costs(lambda r: tw.mpc(tw.replay, r, search=tw.shooting, n=n), 10) for n in D["n_shoot"]])
    D["n_cem"] = np.array([20, 40, 100, 200, 400, 1000])       # in total; a quarter of them per round
    D["cem_cost"] = np.stack([costs(lambda r: tw.mpc(tw.replay, r, n=n // 4, k=max(2, n // 40)), 10) for n in D["n_cem"]])
    say("random shooting", dict(zip(D["n_shoot"].tolist(), np.median(D["shoot"], 1).round().astype(int).tolist())))
    say("CEM            ", dict(zip(D["n_cem"].tolist(), np.median(D["cem_cost"], 1).round().astype(int).tolist())))

    # planning with a motor that is f times as strong in the model
    def wrong(f):
        def rollout(s, U):
            path = [np.broadcast_to(s, (len(U), 2))]
            for u in U.T:
                q = path[-1]
                om = np.clip(q[..., 1] + tw.DT * (15 * np.sin(q[..., 0]) + 3 * f * u), -tw.W_MAX, tw.W_MAX)
                path.append(np.stack([q[..., 0] + tw.DT * om, om], -1))
            return np.stack(path, axis=1)
        return rollout
    D["f"] = np.array([0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.2, 2.5, 3.0])
    D["wrong"] = np.stack([costs(lambda r: tw.mpc(wrong(f), r), 8) for f in D["f"]])
    say("motor factor -> median cost", dict(zip(D["f"].tolist(), np.median(D["wrong"], 1).round().astype(int).tolist())))

    # the loop with 8 seeds; every plan is kept, so that it can also be executed blindly
    D["loop"], D["trust"] = np.zeros((8, 5)), np.zeros((8, 5, 3))
    for seed in range(8):
        r = np.random.default_rng(100 + seed)
        data = [tw.run(lambda s: r.uniform(-2, 2), r) for _ in range(5)]
        for i in range(5):
            m, plans = tw.Ensemble(4, 2, seed=i).fit(*tw.dataset(data)), []
            def keep(J, plan, r, **kw):
                plans.append(tw.cem(J, plan, r))
                return plans[-1]
            S, U, c = tw.run(tw.mpc(lambda s, U: tw.dream(m, s, U), r, search=keep), r)
            data.append((S, U, c))
            D["loop"][seed, i] = c.sum()
            P, s0 = np.array(plans[:176]), S[:176]
            D["trust"][seed, i] = (tw.cost(tw.dream(m, s0, P)[:, :, 1:], P).mean(),
                                   tw.cost(tw.replay(s0, P)[:, 1:], P).mean(),
                                   np.mean([c[t:t + 25].mean() for t in range(176)]))
        say("loop, seed", seed, D["loop"][seed].round().astype(int))
    say("median cost per round", np.median(D["loop"], 0).round().astype(int))
    say("cost per step over the next 25 steps: promised, executed blindly, with replanning (medians of 8 seeds)")
    print(np.median(D["trust"], 0).round(2))
    D["perfect"] = costs(lambda r: tw.mpc(tw.replay, r), 10)
    say("perfect model: median cost", np.median(D["perfect"]).round(), D["perfect"].round())
    return D


# ----------------------------------------------------------------------------------------- drawing
def L(lang, en, zh, ja):
    return label(lang, en, zh, ja)


def deg_axis(ax, lang, lim=200, name=True):
    ax.set_xlim(-lim, lim)
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_xticklabels(["−180", "−90", "0", "90", "180"])
    if name:
        ax.set_xlabel(L(lang, "angle from the bottom (degrees)", "与最低点的夹角（度）", "真下からの角度（度）"))


def om_label(ax, lang):
    ax.set_ylabel(L(lang, "velocity (rad/s)", "角速度（rad/s）", "角速度（rad/s）"))
    ax.set_ylim(-8.4, 8.4)
    ax.set_yticks([-8, -4, 0, 4, 8])


def energy_lines(ax, lim=200):
    x, y = np.meshgrid(np.linspace(-lim, lim, 241), np.linspace(-9, 9, 121))
    E = 0.5 * y ** 2 - 15 * (1 + np.cos(x / DEG))
    ax.contour(x, y, E, levels=[-25, -20, -15, -10, -5, 5, 10, 15], colors="#c9c9d3", linewidths=1.0, linestyles="-", zorder=0)
    ax.contour(x, y, E, levels=[0], colors="#77778a", linewidths=1.8, linestyles="--", zorder=1)
    ax.grid(False)


def bottom(theta):
    """Angle from the bottom in degrees, unwrapped along the path."""
    return (theta - np.pi) * DEG


def broken(x, y, jump=180):
    """Insert gaps where a wrapped angle jumps."""
    cut = np.flatnonzero(np.abs(np.diff(x)) > jump) + 1
    return np.insert(x.astype(float), cut, np.nan), np.insert(y.astype(float), cut, np.nan)


def fig_swing_up(D, lang):
    S, U = D["pump"], D["pump_u"]
    fig = plt.figure(figsize=(8.5, 7.8))
    grid = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.5], hspace=0.1, wspace=0.05)
    turns = [0] + [i for i in range(1, len(U)) if U[i] != U[i - 1]] + [len(S) - 1]
    names = [L(lang, "swing 1: to 49°", "第 1 摆：到 49°", "1 回目：49° まで"), L(lang, "swing 2: to 122°", "第 2 摆：到 122°", "2 回目：122° まで"),
             L(lang, "swing 3: over the top", "第 3 摆：越过最高点", "3 回目：頂上を越える")]
    for k in range(3):
        ax = fig.add_subplot(grid[0, k])
        ax.add_patch(Circle((0, 0), 1, fc="none", ec="#d5d5dd", lw=1.5))
        color = ORANGE if U[turns[k]] > 0 else BLUE
        part = S[turns[k]:turns[k + 1] + 1, 0]
        for i, th in enumerate(part[::2]):
            ax.plot([0, -np.sin(th)], [0, np.cos(th)], color=color, lw=3.2, alpha=0.15 + 0.75 * i / max(1, len(part[::2]) - 1), solid_capstyle="round")
        ax.plot(0, 0, "o", color=DARK, ms=7)
        ax.plot(0, 1, "*", color=GREEN, ms=15, zorder=5)
        ax.set_xlim(-1.15, 1.15); ax.set_ylim(-1.15, 1.2); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(names[k], fontsize=15, pad=2)
    ax = fig.add_subplot(grid[1, :])
    energy_lines(ax, 230)
    for lo, hi in ((-23.6, 23.6), (180 - 23.6, 180 + 23.6), (-180 - 23.6, -180 + 23.6)):
        ax.axvspan(lo, hi, color="#dceaf6", zorder=-1, lw=0)
    x = bottom(S[:, 0])
    for i in range(len(U)):
        ax.plot(x[i:i + 2], S[i:i + 2, 1], color=ORANGE if U[i] > 0 else BLUE, lw=3.4, solid_capstyle="round", zorder=3)
    ax.plot(x[0], 0, "o", color=DARK, ms=9, zorder=5)
    ax.plot([-180, 180], [0, 0], "*", color=GREEN, ms=17, zorder=5, ls="none")
    for text, k, color in (("49°", 1, ORANGE), ("−122°", 2, BLUE)):
        ax.annotate(text, (x[turns[k]], 0), xytext=(10, -6), textcoords="offset points", color=color, fontsize=16,
                    bbox=dict(fc="white", ec="none", pad=1.0))
    deg_axis(ax, lang, 215); om_label(ax, lang)
    ax.legend([Line2D([], [], color=ORANGE, lw=3.4), Line2D([], [], color=BLUE, lw=3.4), Line2D([], [], color="#77778a", lw=1.8, ls="--")],
              [L(lang, "torque +2", "力矩 +2", "トルク +2"), L(lang, "torque −2", "力矩 −2", "トルク −2"), L(lang, "energy 0", "能量 0", "エネルギー 0")],
              loc="lower right", fontsize=13, framealpha=0.95)
    save(fig, out(f"07-swing-up_{lang}.svg"))


def fig_random_data(D, lang):
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(8.5, 8.0), height_ratios=[1.25, 1], gridspec_kw=dict(hspace=0.36))
    energy_lines(ax)
    s = D["swing_up"]
    x = (s[:, 0] - np.pi + np.pi) % (2 * np.pi) - np.pi
    ax.plot(*broken(x * DEG, s[:, 1]), color=PURPLE, lw=2.6, zorder=2)
    r = D["random"].reshape(-1, 2)
    ax.plot(bottom(r[:, 0]), r[:, 1], ".", color=ORANGE, ms=6, alpha=0.45, zorder=3, rasterized=True)
    ax.plot([-180, 180], [0, 0], "*", color=GREEN, ms=17, zorder=5, ls="none")
    deg_axis(ax, lang); om_label(ax, lang)
    ax.legend([Line2D([], [], color=ORANGE, marker="o", ls="none"), Line2D([], [], color=PURPLE, lw=2.6), Line2D([], [], color=GREEN, marker="*", ms=14, ls="none")],
              [L(lang, "random torques, 50 s", "随机力矩，50 秒", "ランダムなトルク、50 秒"), L(lang, "a swing-up", "一次甩起", "振り上げの例"), L(lang, "goal", "目标", "目標")],
              loc="upper left", fontsize=13, framealpha=0.95)
    t = np.arange(201) * 0.05
    for q in D["random"]:
        bx.plot(t, energy(q), color=ORANGE, lw=1.3, alpha=0.75)
    bx.plot(t, D["energy_mean"], color=DARK, lw=3)
    bx.plot(t, -30 + 0.0155 * np.arange(201), color=RED, lw=2.2, ls=":")
    bx.axhline(0, color="#77778a", lw=1.8, ls="--")
    bx.set_ylim(-31, 2.5); bx.set_xlim(0, 10)
    bx.set_xlabel(L(lang, "time (s)", "时间（秒）", "時間（秒）")); bx.set_ylabel(L(lang, "energy", "能量", "エネルギー"))
    bx.text(0.15, -3.6, L(lang, "energy of the upright rod: 0", "直立时的能量：0", "直立した棒のエネルギー：0"), fontsize=14, color="#55556a")
    bx.legend([Line2D([], [], color=ORANGE, lw=1.5), Line2D([], [], color=DARK, lw=3), Line2D([], [], color=RED, lw=2.2, ls=":")],
              [L(lang, "the five episodes", "五个回合", "5 つのエピソード"), L(lang, "mean of 4000 episodes", "4000 个回合的平均", "4000 エピソードの平均"), L(lang, "0.0155 per step", "每步增加 0.0155", "1 ステップに 0.0155")],
              loc="center right", bbox_to_anchor=(1.0, 0.56), fontsize=13, framealpha=0.95)
    save(fig, out(f"07-random-data_{lang}.svg"))


def fig_nll(D, lang):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.2, 4.3), gridspec_kw=dict(wspace=0.3))
    sig = np.geomspace(0.03, 3, 300)
    for miss, col in ((0.1, BLUE), (0.3, PURPLE), (1.0, ORANGE)):
        ax.plot(sig, 0.5 * (miss ** 2 / sig ** 2 + np.log(sig ** 2)), color=col)
        ax.plot(miss, 0.5 * (1 + np.log(miss ** 2)), "o", color=col, ms=10)
        ax.annotate(f"{miss:g}", (miss, 0.5 * (1 + np.log(miss ** 2))), xytext=(0, 9), textcoords="offset points", ha="center", color=col, fontsize=15)
    ax.set_xscale("log"); ax.set_ylim(-2.6, 4); ax.set_xticks([0.03, 0.1, 0.3, 1, 3]); ax.set_xticklabels(["0.03", "0.1", "0.3", "1", "3"])
    ax.minorticks_off()
    ax.set_xlabel(L(lang, "predicted σ", "预测的 σ", "予測した σ")); ax.set_ylabel(L(lang, "loss", "损失", "損失"))
    ax.set_title(L(lang, "misses of 0.1, 0.3 and 1", "误差为 0.1、0.3、1", "誤差が 0.1、0.3、1"), fontsize=15)
    for row in D["noise"]:
        bx.plot(D["u"], row, color=PURPLE, lw=1.6, alpha=0.8)
    bx.plot(D["u"], 0.15 * (0.05 + 0.15 * np.abs(D["u"])), color=DARK, lw=3, ls="--")
    bx.set_ylim(0, 0.068); bx.set_xticks([-2, -1, 0, 1, 2])
    bx.set_xlabel(L(lang, "commanded torque u (N m)", "指令力矩 u（N·m）", "指令トルク u（N·m）"))
    bx.set_title(L(lang, "noise per step (rad/s)", "每步的噪声（rad/s）", "1 ステップの雑音（rad/s）"), fontsize=15)
    bx.legend([Line2D([], [], color=DARK, lw=3, ls="--"), Line2D([], [], color=PURPLE, lw=1.6)],
              [L(lang, "true", "真实", "真の値"), L(lang, "five members", "五个成员", "5 つのメンバー")], loc="upper center", fontsize=13, ncols=2, handlelength=1.6, columnspacing=1.0)
    save(fig, out(f"07-nll_{lang}.svg"))


def fig_slices(D, lang):
    fig, ax = plt.subplots(figsize=(8.5, 4.7))
    x = D["phi"] * DEG
    reach = np.abs(bottom(D["random"][..., 0])).max()
    ax.axvspan(-reach, reach, color="#fdebd3", lw=0, zorder=-1)
    ax.plot(x, D["slice_true"], color=DARK, lw=4)
    for row in D["slice_before"]:
        ax.plot(x, row, color=PURPLE, lw=1.8)
    ax.plot([-90, -90], [D["slice_before"][:, 45].mean(), D["slice_true"][45]], color=RED, lw=3, marker="_", ms=15, mew=3, zorder=4)
    ax.text(0, 0.86, L(lang, "data", "有数据", "データあり"), ha="center", color="#b06a10", fontsize=15)
    deg_axis(ax, lang, 180)
    ax.set_ylabel(L(lang, "change of velocity (rad/s)", "角速度的变化（rad/s）", "角速度の変化（rad/s）")); ax.set_ylim(-1.0, 1.0); ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.legend([Line2D([], [], color=DARK, lw=4), Line2D([], [], color=PURPLE, lw=1.8), Line2D([], [], color=RED, lw=2.5)],
              [L(lang, "true", "真实", "真の値"), L(lang, "five members", "五个成员", "5 つのメンバー"), L(lang, "error of their mean", "成员均值的误差", "平均の誤差")],
              loc="upper right", fontsize=13, framealpha=0.95)
    save(fig, out(f"07-ensemble-slices_{lang}.svg"))


def fig_compounding(D, lang):
    fig = plt.figure(figsize=(8.5, 9.0))
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=0.34, wspace=0.26)
    titles = [L(lang, "start near the bottom", "从最低点附近出发", "真下の近くから"), L(lang, "start near the top", "从最高点附近出发", "頂上の近くから")]
    for k in range(2):
        ax = fig.add_subplot(grid[0, k])
        shift = 0 if k == 0 else 180
        for path in D["dream_models"][:, k]:
            ax.plot(bottom(path[:21, 0]) + shift, path[:21, 1], color=PURPLE, lw=1.8, marker="o", ms=3.4, alpha=0.9)
        q = D["dream_true"][k][:21]
        ax.plot(bottom(q[:, 0]) + shift, q[:, 1], color=DARK, lw=3, marker="o", ms=4.5)
        ax.plot(bottom(q[0, 0]) + shift, q[0, 1], "o", color=ORANGE, ms=12, zorder=5)
        ax.set_title(titles[k], fontsize=15)
        ax.set_xlabel(L(lang, "from the bottom (°)", "与最低点的夹角（°）", "真下からの角度（°）") if k == 0 else L(lang, "from the top (°)", "与最高点的夹角（°）", "頂上からの角度（°）"))
        ax.locator_params(nbins=5)
        if k == 0:
            ax.set_ylabel(L(lang, "velocity (rad/s)", "角速度（rad/s）", "角速度（rad/s）"))
    ax = fig.add_subplot(grid[1, :])
    k = np.arange(1, 41)
    for name, col, ls, text in (("before_top", RED, "-", L(lang, "random data, near the top", "随机数据，最高点附近", "ランダムデータ、頂上付近")),
                                ("after_top", RED, "--", L(lang, "after the loop, near the top", "循环之后，最高点附近", "ループ後、頂上付近")),
                                ("before_bottom", BLUE, "-", L(lang, "random data, near the bottom", "随机数据，最低点附近", "ランダムデータ、真下付近"))):
        ax.plot(k, D[f"error_{name}"][1:], color=col, ls=ls, label=text, lw=2.8)
    e1 = D["error_after_top"][1]
    lam = 1.2133
    ax.plot(k[:22], e1 * (lam ** k[:22] - 1) / (lam - 1), color=GRAY, lw=1.8, ls=":")
    ax.plot(k, D["error_before_bottom"][1] * k, color=GRAY, lw=1.8, ls=":")
    ax.text(14.6, 0.11, "×1.21", color="#55555f", fontsize=16, ha="right")
    ax.text(36, 0.125, "∝ k", color="#55555f", fontsize=17)
    ax.set_yscale("log"); ax.set_ylim(4e-4, 6); ax.set_xlim(0, 41)
    ax.set_xlabel(L(lang, "number of dreamed steps k (0.05 s each)", "推演步数 k（每步 0.05 秒）", "想像したステップ数 k（1 ステップ 0.05 秒）"))
    ax.set_ylabel(L(lang, "median error (rad)", "误差中位数（rad）", "誤差の中央値（rad）"))
    ax.legend(loc="lower right", fontsize=13, framealpha=0.95)
    save(fig, out(f"07-compounding-error_{lang}.svg"))


def fig_disagreement(D, lang):
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 8.2), sharex=True, gridspec_kw=dict(hspace=0.2))
    x, y = D["map_phi"] * DEG, D["map_om"]
    top = 0.2
    r = D["random"].reshape(-1, 2)
    for ax, key, title in ((axes[0], "map_error_before", L(lang, "true error of the mean prediction", "平均预测的真实误差", "平均予測の実際の誤差")),
                           (axes[1], "map_spread_before", L(lang, "disagreement of the five members", "五个成员的分歧", "5 つのメンバーのばらつき"))):
        im = ax.pcolormesh(x, y, D[key], cmap=PURPLES, vmin=0, vmax=top, shading="gouraud", rasterized=True)
        cs = ax.contour(x, y, D[key], levels=[0.02, 0.05, 0.1, 0.15], colors=DARK, linewidths=1.0)
        ax.clabel(cs, fmt="%.2f", fontsize=12)
        ax.plot(bottom(r[:, 0]), r[:, 1], ".", color=ORANGE, ms=3, alpha=0.5, rasterized=True)
        ax.set_title(title, fontsize=16); om_label(ax, lang); ax.set_ylim(-8, 8); ax.grid(False)
        deg_axis(ax, lang, 180, name=ax is axes[1])
    bar = fig.colorbar(im, ax=axes, shrink=0.85, pad=0.02, extend="max", ticks=[0, 0.05, 0.1, 0.15, 0.2])
    bar.set_label("rad")
    save(fig, out(f"07-disagreement_{lang}.svg"))


def fig_cem(D, lang):
    fig = plt.figure(figsize=(8.5, 9.6))
    grid = fig.add_gridspec(3, 2, height_ratios=[1, 1, 0.85], hspace=0.42, wspace=0.14)
    for i, q in enumerate(D["cem"]):
        ax = fig.add_subplot(grid[i // 2, i % 2])
        best = set(q["best"].tolist())
        for j in range(len(q["paths"])):
            if j not in best:
                ax.plot(bottom(q["paths"][j, :, 0]), q["paths"][j, :, 1], color="#a9a9b5", lw=0.7, alpha=0.6, rasterized=True)
        for j in best:
            ax.plot(bottom(q["paths"][j, :, 0]), q["paths"][j, :, 1], color=ORANGE, lw=1.4, alpha=0.9)
        ax.plot(bottom(q["plan"][:, 0]), q["plan"][:, 1], color=PURPLE, lw=3.6)
        ax.plot(-90, 0, "o", color=DARK, ms=9, zorder=5)
        ax.plot(180, 0, "*", color=GREEN, ms=17, zorder=5)
        ax.set_xlim(-115, 205); ax.set_ylim(-6, 8.6); ax.set_xticks([-90, 0, 90, 180]); ax.set_yticks([-4, 0, 4, 8])
        ax.set_title(L(lang, f"round {i + 1}", f"第 {i + 1} 轮", f"反復 {i + 1}"), fontsize=16, pad=4)
        if i % 2 == 0:
            ax.set_ylabel(L(lang, "velocity (rad/s)", "角速度（rad/s）", "角速度（rad/s）"))
        if i > 1:
            ax.set_xlabel(L(lang, "angle from the bottom (°)", "与最低点的夹角（°）", "真下からの角度（°）"))
    ax = fig.add_subplot(grid[2, :])
    t = np.arange(25) * 0.05
    for i, q in enumerate(D["cem"]):
        ax.step(np.append(t, 1.25), np.append(q["mean"], q["mean"][-1]), where="post", color=plt.cm.Purples(0.35 + 0.2 * i), lw=1.6 + 0.6 * i, label=str(i + 1))
    q = D["cem"][-1]
    ax.fill_between(t, q["mean"] - q["std"], q["mean"] + q["std"], step="post", color=ORANGE, alpha=0.25, lw=0)
    ax.axhline(0, color=DARK, lw=1)
    ax.set_ylim(-2.3, 2.3); ax.set_xlim(0, 1.25); ax.set_yticks([-2, 0, 2])
    ax.set_xlabel(L(lang, "time ahead (s)", "未来时间（秒）", "先の時間（秒）")); ax.set_ylabel(L(lang, "torque (N m)", "力矩（N·m）", "トルク（N·m）"))
    ax.legend(title=L(lang, "round", "轮次", "反復"), ncols=4, loc="lower left", bbox_to_anchor=(0.1, 0.0), fontsize=13, title_fontsize=13, handlelength=1.4, columnspacing=0.9)
    save(fig, out(f"07-cem_{lang}.svg"))


def fig_planners(D, lang):
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(8.5, 8.4), gridspec_kw=dict(hspace=0.42))
    for n, c, col, text in ((D["n_shoot"], D["shoot"], GRAY, L(lang, "random shooting", "随机打靶", "ランダムシューティング")), (D["n_cem"], D["cem_cost"], PURPLE, L(lang, "CEM, four rounds", "CEM，四轮", "CEM（反復 4 回）"))):
        ax.fill_between(n, c.min(1), c.max(1), color=col, alpha=0.18, lw=0)
        ax.plot(n, np.median(c, 1), color=col, marker="o", ms=7, label=text)
    ax.set_xscale("log"); ax.set_xticks([20, 100, 400, 1000, 4000]); ax.set_xticklabels(["20", "100", "400", "1000", "4000"]); ax.minorticks_off()
    ax.set_xlabel(L(lang, "plans tried per decision", "每次决策尝试的计划数", "1 回の決定で試す計画の数")); ax.set_ylabel(L(lang, "cost of 10 s", "10 秒的代价", "10 秒間のコスト")); ax.set_ylim(250, 1080); ax.set_yticks([400, 600, 800, 1000])
    ax.legend(fontsize=14, loc="upper right")
    ax.set_title(L(lang, "exact model, two planners", "精确模型，两种规划器", "正確なモデル、2 つのプランナー"), fontsize=16)
    f, c = D["f"], D["wrong"]
    bx.axvspan(1.81, 3.1, color="#fbdcdc", lw=0, zorder=-1)
    for j in range(c.shape[1]):
        bx.plot(f, c[:, j], "o", color=PURPLE, ms=5, alpha=0.4, mec="none")
    bx.plot(f, np.median(c, 1), color=PURPLE)
    bx.axvline(1, color=DARK, lw=1.4, ls="--")
    bx.text(1.03, 1330, L(lang, "exact", "精确", "正確"), fontsize=14, color=DARK)
    bx.text(2.08, 620, L(lang, "the model believes in\none push to the top", "模型以为推一把\n就能到顶", "一押しで頂上に届くと\nモデルは信じている"), fontsize=14, color="#a02020")
    bx.set_xlim(0.2, 3.1); bx.set_ylim(200, 1750)
    bx.set_xlabel(L(lang, "motor strength in the model (true = 1)", "模型中的电机强度（真实值 = 1）", "モデル内のモーターの強さ（実物 = 1）")); bx.set_ylabel(L(lang, "cost of 10 s", "10 秒的代价", "10 秒間のコスト"))
    bx.set_title(L(lang, "CEM with a wrong model", "模型有误时的 CEM", "誤ったモデルでの CEM"), fontsize=16)
    save(fig, out(f"07-planners_{lang}.svg"))


def fig_loop(D, lang):
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(8.5, 8.8), height_ratios=[1, 1.15], gridspec_kw=dict(hspace=0.44))
    x = 50 + 10 * np.arange(5)
    for row in D["loop"]:
        ax.plot(x, row, color=PURPLE, lw=1.2, alpha=0.45, marker="o", ms=4)
    ax.plot(x, np.median(D["loop"], 0), color=PURPLE, lw=3.6, marker="o", ms=8, label=L(lang, "learned model, median of 8 runs", "学到的模型，8 次运行的中位数", "学習したモデル、8 回の中央値"))
    ax.axhline(np.median(D["perfect"]), color=DARK, lw=2, ls="--", label=L(lang, "exact model", "精确模型", "正確なモデル"))
    ax.set_ylim(200, 1300); ax.set_xticks(x)
    ax.set_xlabel(L(lang, "real experience before the episode (s)", "该回合之前的真实经验（秒）", "それまでの実経験（秒）")); ax.set_ylabel(L(lang, "cost of the episode", "该回合的代价", "エピソードのコスト"))
    ax.legend(fontsize=14)
    energy_lines(bx)
    cols = [BLUE, GREEN, PURPLE]
    r = D["rounds"][:5].reshape(-1, 2)
    wrapd = lambda s: ((s[:, 0] - np.pi + np.pi) % (2 * np.pi) - np.pi) * DEG
    bx.plot(wrapd(r), r[:, 1], ".", color=ORANGE, ms=5, alpha=0.5, rasterized=True)
    for i, col in zip((5, 6), cols):
        s = D["rounds"][i]
        bx.plot(wrapd(s), s[:, 1], ".", color=col, ms=8, alpha=0.8)
    bx.plot([-180, 180], [0, 0], "*", color="#f2b134", ms=18, mec=DARK, zorder=5, ls="none")
    deg_axis(bx, lang); om_label(bx, lang)
    bx.legend([Line2D([], [], color=c, marker="o", ls="none") for c in (ORANGE, BLUE, GREEN)],
              [L(lang, "random torques", "随机力矩", "ランダムなトルク"), L(lang, "planned, 1st episode", "规划，第 1 回合", "計画、1 回目"), L(lang, "planned, 2nd episode", "规划，第 2 回合", "計画、2 回目")],
              loc="lower center", bbox_to_anchor=(0.47, 0.99), ncols=3, fontsize=13, frameon=False, handletextpad=0.1, columnspacing=1.0)
    save(fig, out(f"07-loop_{lang}.svg"))


def picture(ax, img, vmin=0, vmax=1, cmap="gray_r", title=None, fs=14):
    ax.imshow(img, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#b9b9c4")
    if title:
        ax.set_title(title, fontsize=fs, pad=4)


def fig_pca(D, lang):
    fig = plt.figure(figsize=(8.5, 7.4))
    grid = fig.add_gridspec(3, 1, height_ratios=[1, 1, 2.0], hspace=0.38)
    top = grid[0].subgridspec(1, 6, wspace=0.12)
    tiles = [(D["frame"], L(lang, "frame", "原图", "元の画像")), (D["mean_frame"], L(lang, "mean", "均值", "平均"))] + [(img, f"K = {k}") for k, img in zip(D["Ks"], D["rebuilt"])]
    for i, (img, t) in enumerate(tiles):
        picture(fig.add_subplot(top[i]), img, title=t)
    mid = grid[1].subgridspec(1, 6, wspace=0.12)
    m = np.abs(D["basis"][:6]).max()
    for i in range(6):
        picture(fig.add_subplot(mid[i]), D["basis"][i], -m, m, "PuOr", title=f"v{i + 1}: {100 * D['variance'][i]:.0f}%")
    ax = fig.add_subplot(grid[2])
    for i, col in zip(range(4), (PURPLE, PURPLE, ORANGE, ORANGE)):
        ax.plot(D["turn"] * DEG, D["turn_z"][:, i], color=col, ls="-" if i % 2 == 0 else "--", label=f"$z_{i + 1}$")
    ax.set_xlim(0, 360); ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_xlabel(L(lang, "angle of the rod (degrees)", "摆杆的角度（度）", "棒の角度（度）")); ax.set_ylabel(L(lang, "coordinate", "坐标", "座標"))
    ax.legend(ncols=4, loc="upper center", bbox_to_anchor=(0.5, 1.22), fontsize=16, frameon=False)
    save(fig, out(f"07-pca_{lang}.svg"))


def fig_dreams(D, lang):
    n = len(D["shown"])
    fig = plt.figure(figsize=(8.8, 8.8))
    grid = fig.add_gridspec(2, 1, height_ratios=[1.0, 2.0], hspace=0.17)
    strip = grid[0].subgridspec(3, n, wspace=0.06, hspace=0.06)
    rows = [("true", L(lang, "real", "真实", "実物")), ("plain", L(lang, "dream", "推演", "想像")), ("snapped", L(lang, "snapped", "吸附", "吸着"))]
    for i, (key, text) in enumerate(rows):
        for j in range(n):
            ax = fig.add_subplot(strip[i, j])
            picture(ax, D["strip"][key][j], title=str(D["shown"][j]) if i == 0 else None)
            if j == 0:
                ax.set_ylabel(text, fontsize=14, rotation=0, ha="right", va="center", labelpad=6)
    low = grid[1].subgridspec(2, 1, hspace=0.12)
    ax, bx = fig.add_subplot(low[0]), fig.add_subplot(low[1])
    k = np.arange(61)
    for name, col, ls, text in (("plain", RED, "-", L(lang, "dream", "推演", "想像")), ("snapped", PURPLE, "-", L(lang, "snapped dream", "吸附后的推演", "吸着した想像")), ("state", DARK, "--", L(lang, "state model", "状态模型", "状態モデル"))):
        ax.plot(k[1:], D["dream_err"][name][1:], color=col, ls=ls, label=text)
        if name != "state":
            bx.plot(k[1:], D["dream_off"][name][1:] / D["radius"], color=col)
    ax.axhline(np.pi / 2, color=GRAY, lw=1.6, ls=":")
    ax.text(1, 1.9, L(lang, "random guess", "随机猜测", "ランダムな推測"), fontsize=13, color="#55555f")
    ax.set_yscale("log"); ax.set_ylim(1e-3, 5); ax.set_xlim(0, 60); ax.set_xticklabels([])
    ax.set_ylabel(L(lang, "angle error (rad)", "角度误差（rad）", "角度の誤差（rad）"))
    ax.legend(fontsize=14, loc="lower center", bbox_to_anchor=(0.5, 0.98), ncols=3, frameon=False)
    bx.set_xlim(0, 60); bx.set_ylim(0, 1.05)
    bx.set_ylabel(L(lang, "distance from\nreal frames", "与真实帧的\n距离", "実画像からの\n距離"))
    bx.set_xlabel(L(lang, "number of dreamed steps", "推演步数", "想像したステップ数"))
    save(fig, out(f"07-dreams_{lang}.svg"))


FIGURES = (fig_swing_up, fig_random_data, fig_nll, fig_slices, fig_compounding, fig_disagreement, fig_cem, fig_planners, fig_loop, fig_pca, fig_dreams)

if __name__ == "__main__":
    import tinywm

    data = {**single_runs(tinywm), **repeated_runs(tinywm)}
    for f in FIGURES:
        for lang in LANGS:
            f(data, lang)
