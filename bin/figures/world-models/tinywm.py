"""A tiny world model in NumPy: all code of world-models post 07 in one file.

    OMP_NUM_THREADS=1 python3 bin/figures/world-models/tinywm.py

It learns the dynamics of a pendulum, dreams with the learned model, plans with it, and repeats the
exercise on small images. The run takes about one minute on one CPU core and prints the numbers
quoted in the post. (The matrices are small: more threads only slow it down.)
"""
import numpy as np

DT, U_MAX, W_MAX = 0.05, 2.0, 8.0        # time step (s), torque limit (N m), speed limit (rad/s)
HANGING = np.array([np.pi, 0.0])         # a state: angle from upright (rad), velocity (rad/s)

def wrap(angle):
    return (angle + np.pi) % (2 * np.pi) - np.pi

def step(s, u, rng=None):
    """One time step for states s of shape (..., 2) and torques u of shape (...)."""
    u = np.clip(u, -U_MAX, U_MAX)
    if rng is not None:                  # the real motor adds noise that grows with the command
        u = u + (0.05 + 0.15 * np.abs(u)) * rng.normal(size=np.shape(u))
    omega = s[..., 1] + DT * (15 * np.sin(s[..., 0]) + 3 * u)
    omega = np.clip(omega, -W_MAX, W_MAX)
    return np.stack([s[..., 0] + DT * omega, omega], axis=-1)

def cost(s, u):
    return wrap(s[..., 0]) ** 2 + 0.1 * s[..., 1] ** 2 + 0.001 * u ** 2

s, turns = HANGING, []
for t in range(200):
    new = step(s, 2.0 if s[1] >= 0 else -2.0)              # always push along the motion
    if new[1] * s[1] < 0:                                  # the rod turns back here
        turns.append(round(float(np.degrees(s[0] - np.pi)), 1))
    s = new
    if abs(wrap(s[0])) < 0.1:
        break
print("turning points, in degrees from the bottom:", turns)
print(f"at the top after {(t + 1) * DT:.2f} s with {s[1]:.1f} rad/s")

def run(policy, rng, steps=200):
    """One 10 s episode on the real pendulum, from rest. Returns states, torques and costs."""
    S, U = [HANGING], []
    for _ in range(steps):
        U.append(float(np.clip(policy(S[-1]), -U_MAX, U_MAX)))
        S.append(step(S[-1], U[-1], rng))
    S, U = np.array(S), np.array(U)
    return S, U, cost(S[1:], U)

def features(s, u):
    u = np.broadcast_to(u, s.shape[:-1])
    return np.stack([np.cos(s[..., 0]), np.sin(s[..., 0]), s[..., 1], u], axis=-1)

def dataset(episodes):
    """Inputs (cos, sin, velocity, torque) and targets (change of angle, change of velocity)."""
    S = np.concatenate([S[:-1] for S, U, c in episodes])
    change = np.concatenate([S[1:] - S[:-1] for S, U, c in episodes])
    return features(S, np.concatenate([U for S, U, c in episodes])), change

rng = np.random.default_rng(0)
random_policy = lambda s: rng.uniform(-U_MAX, U_MAX)
episodes = [run(random_policy, rng) for _ in range(5)]
X, Y = dataset(episodes)
S = np.concatenate([S for S, U, c in episodes])
swing = np.degrees(np.abs(S[:, 0] - np.pi)).max()
energy = 0.5 * S[:, 1] ** 2 + 15 * (np.cos(S[:, 0]) - 1)
print(f"{len(X)} transitions, largest swing {swing:.0f} degrees, highest energy {energy.max():.1f}")

LO, HI = -8.0, 1.0                       # range of the predicted log variance
T = lambda a: a.swapaxes(-1, -2)         # transpose the last two axes

def init(sizes, members, rng):
    """Weights and biases, layer by layer, with one copy per member along the first axis."""
    p = []
    for a, b in zip(sizes, sizes[1:]):
        p += [rng.normal(0, a ** -0.5, (members, a, b)), np.zeros((members, 1, b))]
    return p

def forward(p, x):
    """x: (members, batch, inputs). Returns mean, log variance and the two hidden layers."""
    h1 = np.tanh(x @ p[0] + p[1])
    h2 = np.tanh(h1 @ p[2] + p[3])
    out = h2 @ p[4] + p[5]
    d = out.shape[-1] // 2
    return out[..., :d], LO + (HI - LO) / (1 + np.exp(-out[..., d:])), h1, h2

def loss_and_grads(p, x, y):
    mu, v, h1, h2 = forward(p, x)
    g_mu = (mu - y) * np.exp(-v)
    g_v = 0.5 * (1 - (mu - y) * g_mu)
    loss = 0.5 * ((mu - y) * g_mu + v).mean(axis=(1, 2))   # one value per member
    g_raw = g_v * (v - LO) * (HI - v) / (HI - LO)          # back through the sigmoid
    d3 = np.concatenate([g_mu, g_raw], axis=-1) / (y.shape[1] * y.shape[2])
    d2 = (d3 @ T(p[4])) * (1 - h2 ** 2)                    # back one layer
    d1 = (d2 @ T(p[2])) * (1 - h1 ** 2)                    # and one more
    grads = []
    for h, d in ((x, d1), (h1, d2), (h2, d3)):
        grads += [T(h) @ d, d.sum(axis=1, keepdims=True)]
    return loss, grads

def numeric(p, x, y, w, i, h=1e-5):
    """Slope of the loss in entry i of the array w (one of p), from two evaluations."""
    old, loss = w[i], []
    for value in (old + h, old - h):
        w[i] = value
        loss.append(loss_and_grads(p, x, y)[0][0])
    w[i] = old
    return (loss[0] - loss[1]) / (2 * h)

check = np.random.default_rng(1)
p = init([4, 8, 8, 4], 1, check)
x, y = check.normal(size=(1, 16, 4)), check.normal(size=(1, 16, 2))
grads = loss_and_grads(p, x, y)[1]
gap = max(abs(numeric(p, x, y, w, i) - g[i]) for w, g in zip(p, grads) for i in np.ndindex(w.shape))
print(f"{sum(w.size for w in p)} parameters, largest gradient {max(abs(g).max() for g in grads):.1f}, "
      f"largest gap to the numeric slope {gap:.0e}")

class Ensemble:
    def __init__(self, n_in, n_out, members=5, hidden=64, seed=0):
        self.members, self.rng = members, np.random.default_rng(seed)
        p = init([n_in, hidden, hidden, 2 * n_out], members, self.rng)
        self.p = [w.astype(np.float32) for w in p]

    def fit(self, X, Y, steps=3000, batch=64, lr=3e-3):
        self.mx, self.sx = X.mean(0), X.std(0) + 1e-6
        self.my, self.sy = Y.mean(0), Y.std(0) + 1e-6
        X = ((X - self.mx) / self.sx).astype(np.float32)
        Y = ((Y - self.my) / self.sy).astype(np.float32)
        own = self.rng.integers(len(X), size=(self.members, len(X)))    # bootstrap samples
        m1, m2 = [0.0 * w for w in self.p], [0.0 * w for w in self.p]
        for t in range(1, steps + 1):
            i = own[:, self.rng.integers(len(X), size=batch)]
            _, grads = loss_and_grads(self.p, X[i], Y[i])
            rate = lr * (1 - (t - 1) / steps)                           # falls to zero
            for w, g, a, b in zip(self.p, grads, m1, m2):               # Adam
                a += 0.1 * (g - a)                                      # running mean of g
                b += 0.001 * (g * g - b)                                # and of its square
                w -= rate * (a / (1 - 0.9 ** t)) / (np.sqrt(b / (1 - 0.999 ** t)) + 1e-8)
        return self

    def __call__(self, X):
        """Mean and standard deviation from every member: two (members, batch, outputs) arrays."""
        mu, v, _, _ = forward(self.p, ((X - self.mx) / self.sx).astype(np.float32))
        return mu * self.sy + self.my, np.exp(0.5 * v) * self.sy

model = Ensemble(4, 2).fit(X, Y)
test = [run(random_policy, rng) for _ in range(5)]
S = np.concatenate([S[:-1] for S, U, c in test])
U = np.concatenate([U for S, U, c in test])
change = step(S, U) - S                  # the true change, without motor noise
error = model(features(S, U))[0] - change
typical = lambda a: np.median(np.abs(a.reshape(-1, 2)), axis=0).round(4)
print("typical change per step (rad, rad/s):", typical(change))
print("typical error of a member:           ", typical(error))
for u in (0.0, 1.0, 2.0):
    learned = np.median(model(features(S, u))[1][..., 1])
    print(f"noise at u = {u}: learned {learned:.3f}, true {0.15 * (0.05 + 0.15 * u):.3f} rad/s")

def dream(model, s, U):
    """Feed every member its own predictions. s: (batch, 2) or (2,), U: (batch, steps)."""
    path = [np.broadcast_to(s, (model.members, len(U), 2))]
    for u in U.T:
        path.append(path[-1] + model(features(path[-1], u))[0])
    return np.stack(path, axis=2)        # (members, batch, steps + 1, 2)

def replay(s, U):
    """The same torques on the true pendulum, without noise: (batch, steps + 1, 2)."""
    path = [np.broadcast_to(s, (len(U), 2))]
    for u in U.T:
        path.append(step(path[-1], u))
    return np.stack(path, axis=1)

def distance(a, b):
    return np.hypot(wrap(a[..., 0] - b[..., 0]), (a[..., 1] - b[..., 1]) / np.sqrt(15))

U = rng.uniform(-U_MAX, U_MAX, (200, 40))
for name, start in (("bottom", S[::5]), ("top", rng.normal(0, 0.05, (200, 2)))):
    d = np.median(distance(dream(model, start, U), replay(start, U)), axis=(0, 1))
    print(f"start near the {name}:", {k: round(float(d[k]), 3) for k in (1, 5, 10, 20, 40)})

for name, s in (("hanging", HANGING), ("horizontal", np.array([np.pi / 2, 0.0]))):
    truth = (step(s, 0.0) - s)[1]
    mu, sigma = model(features(s[None], 0.0))
    guess = mu[:, 0, 1]
    print(f"{name}: true change {truth:.2f}, the members say {guess.round(3)}")
    print(f"   error of their mean {abs(guess.mean() - truth):.3f}, "
          f"disagreement {guess.std():.3f}, learned noise {np.median(sigma[:, 0, 1]):.3f}")

def cem(J, plan, rng, n=100, k=10, iters=4):
    """Look for the torque sequence with the lowest J, starting from the sequence plan."""
    mean, std = plan, np.full(len(plan), 1.5)
    for _ in range(iters):
        U = np.clip(rng.normal(mean, std, (n, len(plan))), -U_MAX, U_MAX)
        elite = U[np.argsort(J(U))[:k]]
        mean, std = elite.mean(0), elite.std(0)
    return mean

def shooting(J, plan, rng, n=400):
    U = rng.uniform(-U_MAX, U_MAX, (n, len(plan)))
    return U[np.argmin(J(U))]

def mpc(rollout, rng, horizon=25, search=cem, **options):
    """A policy that plans at every step. rollout(s, U): states (..., batch, steps + 1, 2)."""
    plan = np.zeros(horizon)
    def policy(s):
        nonlocal plan
        def J(U):
            total = cost(rollout(s, U)[..., 1:, :], U).sum(-1)
            return total if total.ndim == 1 else total.mean(0)          # average over the members
        plan = search(J, plan, rng, **options)
        u, plan = plan[0], np.append(plan[1:], 0.0)                     # shift for the next step
        return u
    return policy

for name, options in (("random shooting, 400 plans ", dict(search=shooting)),
                      ("random shooting, 4000 plans", dict(search=shooting, n=4000)),
                      ("CEM, 4 rounds of 100 plans ", dict(search=cem))):
    runs = [run(mpc(replay, rng, **options), rng) for _ in range(5)]
    print(name, "cost of five episodes:", sorted(round(float(c.sum())) for S, U, c in runs))

for i in range(5):
    model = Ensemble(4, 2, seed=i).fit(*dataset(episodes))
    S, U, c = run(mpc(lambda s, U: dream(model, s, U), rng), rng)
    swing = np.degrees(np.abs(S[:, 0] - np.pi)).max()
    upright = 10 * np.mean(np.abs(wrap(S[:, 0])) < 0.3)
    print(f"{10 * len(episodes)} s of data: cost {c.sum():4.0f}, largest swing {swing:3.0f} degrees, "
          f"upright for {upright:.1f} of 10 s")
    episodes.append((S, U, c))
guess = model(features(np.array([[np.pi / 2, 0.0]]), 0.0))[0][:, 0, 1]
print("horizontal: true change 0.75, the members now say", guess.round(3))

R = 32                                   # images of 32 x 32 pixels

def render(theta):
    """One image of a white rod on black per angle: shape theta.shape + (1024,)."""
    theta = np.asarray(theta)[..., None, None]
    g = (np.arange(R) + 0.5) / R * 2 - 1                   # pixel centres from -1 to 1
    x, y = np.meshgrid(g, -g)
    tip_x, tip_y = -0.8 * np.sin(theta), 0.8 * np.cos(theta)
    t = np.clip((x * tip_x + y * tip_y) / 0.64, 0, 1)      # nearest point of the rod, 0 to 1
    d = np.hypot(x - t * tip_x, y - t * tip_y) * R / 2     # distance to it, in pixels
    return np.exp(-0.5 * (d / 2) ** 2).reshape(theta.shape[:-2] + (R * R,))

def wander(n, steps, rng):
    """n episodes at once, with random starts and torques: states (n, steps + 1, 2), torques."""
    start = np.stack([rng.uniform(-np.pi, np.pi, n), rng.uniform(-5, 5, n)], axis=-1)
    U, path = rng.uniform(-U_MAX, U_MAX, (n, steps)), [start]
    for u in U.T:
        path.append(step(path[-1], u, rng))
    return np.stack(path, axis=1), U

S, U = wander(200, 50, rng)
frames = render(S[..., 0])                                 # (200, 51, 1024)
mean = frames.mean(axis=(0, 1))
flat = (frames - mean).reshape(-1, R * R)
variance, V = np.linalg.eigh(flat.T @ flat)                # sorted from small to large
K = 12
V = V[:, ::-1][:, :K]
encode = lambda f: (f - mean) @ V
decode = lambda z: z @ V.T + mean
Z = encode(frames)
share = variance[-K:].sum() / variance.sum()
print(f"{K} of {R * R} numbers per image keep {100 * share:.1f}% of the variance")

def join(z, old, u):
    u = np.broadcast_to(u, z.shape[:-1])
    return np.concatenate([z, old, u[..., None]], axis=-1)

latent = Ensemble(2 * K + 1, K, hidden=128)
latent.fit(join(Z[:, 1:-1], Z[:, :-2], U[:, 1:]).reshape(-1, 2 * K + 1),
           (Z[:, 2:] - Z[:, 1:-1]).reshape(-1, K), steps=6000)

def nearest(z, table):
    """For every vector of z, the index of the closest row of table."""
    flat = z.reshape(-1, z.shape[-1])
    d = (flat ** 2).sum(1)[:, None] - 2 * flat @ table.T + (table ** 2).sum(1)
    return d.argmin(1).reshape(z.shape[:-1])

def dream_frames(z0, z1, U, codes=None):
    """Dream from two real frames. With codes, every new latent snaps to the nearest code."""
    path = [np.broadcast_to(z, (latent.members,) + z.shape) for z in (z0, z1)]
    for u in U.T:
        z = path[-1] + latent(join(path[-1], path[-2], u))[0]
        path.append(z if codes is None else codes[nearest(z, codes)])
    return np.stack(path[1:], axis=2)    # (members, batch, dreamed steps + 1, K)

angles = np.linspace(-np.pi, np.pi, 720, endpoint=False)
rods = encode(render(angles))            # to read the angle of a dreamed frame
start, torques = wander(200, 61, rng)
truth = replay(start[:, 0], torques)     # 200 test episodes without noise
z0, z1 = encode(render(truth[:, 0, 0])), encode(render(truth[:, 1, 0]))
state = Ensemble(4, 2).fit(features(S[:, :-1], U).reshape(-1, 4),
                           (S[:, 1:] - S[:, :-1]).reshape(-1, 2))
codes = Z.reshape(-1, K)[::2]            # the latents of 5100 training frames
dreamed = {"state model": dream(state, truth[:, 1], torques[:, 1:])[..., 0],
           "pixels": angles[nearest(dream_frames(z0, z1, torques[:, 1:]), rods)],
           "pixels, snapped": angles[nearest(dream_frames(z0, z1, torques[:, 1:], codes), rods)]}
for name, angle in dreamed.items():
    miss = np.median(np.abs(wrap(angle - truth[:, 1:, 0])), axis=(0, 1))
    print(f"{name:16s}", {k: round(float(miss[k]), 3) for k in (5, 10, 20, 40, 60)})
