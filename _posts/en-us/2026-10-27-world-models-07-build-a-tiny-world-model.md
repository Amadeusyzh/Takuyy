---
layout: post
title: "Build a tiny world model: learn the dynamics, dream rollouts and plan with them"
date: 2026-10-27 15:07:00+0900
description: "A complete world model in about 300 lines of NumPy: five small networks learn a pendulum from random data, dream its future, plan a swing-up by cross-entropy search, improve in a loop, and then do it again from images."
categories: world-models
tags: [world-models, model-based-rl, planning, cem, ensembles, uncertainty, numpy]
series: world-models
series_order: 7
toc:
  sidebar: left
related_posts: false
---

## Why this matters

[Post 6]({{ '/blog/2026/world-models-06-2026-year-in-review-and-ten-ideas/' | relative_url }}) read about 200 papers on world models. This post builds one. It is tiny: five small networks in plain NumPy learn how a single pendulum moves, and the whole program runs in about one minute on one CPU core. But the full cycle is there. The program collects experience, learns to predict, dreams, plans inside its dreams, acts, and learns from the result.

The small size has an advantage: every prediction can be compared with the truth. Three facts that also shape the large systems of this series become visible in numbers:

- a model is reliable only where it has data;
- small errors grow when a model runs on its own predictions;
- a planner searches for the mistakes of the model as eagerly as for good plans.

| Step | Section | What you will see |
| --- | --- | --- |
| Collect 50 s of random torques | 2 | the rod never swings beyond 40 degrees |
| Fit five small networks | 3 | an error of about 5% per step |
| Dream | 4 | good near the bottom, useless near the top |
| Plan | 5 | a guided search beats a random one with 100 times its budget |
| Act, add the data, repeat | 6 | after one planned episode the learned model is almost as good as the exact equations |
| Do it again from images | 7 | the dream dissolves within about one second, and a simple repair |

## Prerequisites

- Model-based reinforcement learning as an idea: [post 1]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }}), section 2. The words state, action, policy and reward: [Reinforcement learning for robots]({{ '/blog/2026/embodied-ai-02-reinforcement-learning-for-robots/' | relative_url }}), section 1.
- Symplectic Euler steps: [Physically based simulation]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }}), section 2.
- NumPy broadcasting and the chain rule for matrices. No deep learning library is needed.

**Running the code.** The code blocks form one program. Paste them into one file in order, or take the finished file, [tinywm.py](https://github.com/Amadeusyzh/Takuyy/blob/main/bin/figures/world-models/tinywm.py), and run it with `OMP_NUM_THREADS=1 python tinywm.py`. (The matrices are small, so more threads only slow it down.) The text below each block is its output. The random seeds are fixed, but another machine or NumPy version may give slightly different numbers. Results over several seeds come from the figure script in the same folder, `world_models_07.py`.

## 1. The task: swing up a weak pendulum

A rod of length $l$ and mass $m$ hangs from a hinge, and a motor in the hinge applies a torque $u$. The *state* $s = (\theta, \omega)$ consists of the angle $\theta$ from upright and its velocity $\omega = \dot\theta$. The goal is to bring the rod upright and to keep it there.

**The equation of motion.** For a rotation, moment of inertia times angular acceleration equals torque. The moment of inertia of a uniform rod about its end is $ml^2/3$. Gravity pulls at the middle of the rod, which lies $\frac l2 \sin\theta$ to the side of the hinge, so its torque is $\frac{mgl}{2}\sin\theta$, away from upright. Hence

$$
\begin{aligned}
\frac{ml^2}{3}\,\dot\omega &= \frac{mgl}{2}\sin\theta + u \\[4pt]
\dot\omega &= \frac{3g}{2l}\sin\theta + \frac{3}{ml^2}\,u \;=\; 15\sin\theta + 3u
\end{aligned}
$$

for $m = 1$ kg, $l = 1$ m and $g = 10$ m/s², the values of the Pendulum-v1 task in the Gymnasium library. One step of $\Delta t = 0.05$ s first updates the velocity and then moves the angle with the new velocity (symplectic Euler).

**Why the rod must swing.** The motor is limited to 2 N m, so its term $3u$ is at most 6, while gravity reaches 15. The motor can hold the rod only within 23.6° of hanging or upright, where $15 \sin 23.6° = 6$. Energy shows the way out. Multiply the equation of motion by $\omega$. Because the time derivative of $\cos\theta$ is $-\omega\sin\theta$, the result is

$$
\frac{d}{dt}\Bigl[\,\underbrace{\tfrac12\,\omega^2 + 15\,(\cos\theta - 1)}_{E}\,\Bigr] = 3u\,\omega .
$$

The bracket is the energy $E$ of the rod, divided by its moment of inertia. It is $-30$ for the hanging rod and 0 for the rod at rest upright. The right side says that the motor adds energy whenever it pushes along the motion, at most 6 units per radian. The rod needs 30 units, that is 5 radians of travel. The direct way up is only $\pi$ radians long and brings $6\pi = 18.8$. So the rod has to swing back and forth, like a child on a swing.

**How far does each swing go?** Let $\varphi$ be the angle from the bottom. The first swing ends where the work of the motor equals the height gained: $6\varphi = 15(1 - \cos\varphi)$, which gives $\varphi = 0.85$ rad $= 48.7°$. On the way back the motor pushes for another $0.85 + \varphi$ radians, and the second swing ends at $122.2°$ on the other side. The third one goes over the top. The simulation below and its figure turn back at 48.8° and 122.4°; the small difference comes from the finite time step.

**The cost** of a step is $c(s, u) = \theta^2 + 0.1\,\omega^2 + 0.001\,u^2$, with $\theta$ taken between $-\pi$ and $\pi$. It is zero for the resting upright rod and $\pi^2 = 9.87$ for the hanging one, so an episode of 200 steps (10 s) without any motion costs 1974. The planner will minimize the sum of these costs. (Pendulum-v1 uses the same formula, with a minus sign, as its reward.)

```python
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
```

```text
turning points, in degrees from the bottom: [48.8, -122.4]
at the top after 2.90 s with 6.2 rad/s
```

{% include blog_figure.liquid path="assets/img/blog/world-models/07-swing-up.svg" localized="true" width="620px" caption="Always pushing along the motion. Top: the three swings; the rod gets darker with time and the star marks the goal. Bottom: the same motion in the phase plane, whose axes are the angle and the velocity. On each grey line the energy is constant. Every push crosses these lines outwards. The dashed line is the energy of the upright rod: outside it the rod turns over. In the blue bands the motor is strong enough to hold the rod." %}

The function `step` accepts a random generator because the *real* pendulum of this post has a noisy motor: the torque is off by a normal random error with the standard deviation $0.05 + 0.15\,\vert u\vert$. The model will have to discover this, too.

## 2. Data from a random policy

At the beginning the agent knows nothing, so it applies random torques: five episodes of 10 s, each starting with the hanging rod. This gives 1000 *transitions* (state, torque, next state). Two decisions prepare them for a network:

- **Input: $(\cos\theta, \sin\theta, \omega, u)$.** The angles 179° and −179° are almost the same pose, but as numbers they are far apart. Cosine and sine remove the jump.
- **Target: the change $s\_{t+1} - s\_t$**, not the next state itself. In 0.05 s the state hardly moves, so a network that only copied its input would already look accurate. The change is the part that has to be learned.

```python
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
```

```text
1000 transitions, largest swing 40 degrees, highest energy -25.8
```

{% include blog_figure.liquid path="assets/img/blog/world-models/07-random-data.svg" localized="true" width="620px" caption="What random torques show to the model. Top: the 1000 states (orange) fill a small disc around the hanging rod, while a swing-up (purple) and the goal (star) lie far outside. Bottom: the energy of the five episodes creeps up by about 0.0155 per step on average; after 10 s a tenth of the climb is done." %}

The rod never gets beyond 40° (over 4000 such episodes the median of the largest swing is 37°), and the energy tells why. One step changes the velocity by $3u\,\Delta t = 0.15\,u$ and so the energy by $0.15\,u\,\omega + \frac12 (0.15\,u)^2$. The first term has a random sign and averages to zero. The second is always positive but tiny: the mean square of the noisy torque is 1.38, so the average gain is $\frac12 \cdot 0.15^2 \cdot 1.38 = 0.0155$ per step. After 200 steps that is 3 of the 30 units.

Keep this picture in mind. What goes wrong in sections 4 and 6 goes wrong outside the orange disc.

## 3. A network that predicts a distribution

### 3.1 Mean, variance and the Gaussian loss

Because the motor is noisy, the same state and torque do not always lead to the same next state. So for each output $y$ (the change of the angle or of the velocity) the network predicts two numbers, a mean $\mu$ and a variance $\sigma^2$. Training makes the observed changes likely under this normal distribution: it minimizes the *negative log-likelihood* (NLL), the negative logarithm of the normal density at $y$:

$$
\text{NLL} = \frac{(y-\mu)^2}{2\sigma^2} + \frac12 \log\sigma^2 + \text{const} .
$$

The first term is the squared miss, measured in units of the predicted spread. The second term is the price for claiming a large spread. The network outputs $v = \log\sigma^2$, because $v$ may be any number while $\sigma^2$ stays positive. The loss and its derivatives are then

$$
\begin{aligned}
\ell &= \tfrac12\bigl[(y-\mu)^2 e^{-v} + v\bigr], \\[4pt]
\frac{\partial \ell}{\partial \mu} &= (\mu - y)\,e^{-v}, \\[4pt]
\frac{\partial \ell}{\partial v} &= \tfrac12\bigl[1 - (y-\mu)^2 e^{-v}\bigr] .
\end{aligned}
$$

The last derivative vanishes at $\sigma^2 = (y-\mu)^2$: the best spread is the size of the typical miss. For a miss of 0.3, for example, $\sigma = 0.1$ costs 2.20, $\sigma = 0.3$ costs −0.70, and $\sigma = 1$ costs 0.045. Too much confidence is punished harder than too little (left half of the figure).

{% include blog_figure.liquid path="assets/img/blog/world-models/07-nll.svg" localized="true" caption="Left: the loss as a function of the predicted spread, for misses of 0.1, 0.3 and 1. Each minimum lies where the spread equals the miss, and the curve is much steeper on the overconfident side. Right: the spread that the five trained networks predict near the bottom, against the true noise of the motor. Nobody told them that the noise grows with the torque." %}

One precaution is needed. If the network can hit some points exactly, $\sigma$ shrinks towards zero and the loss runs to $-\infty$. The code therefore squeezes $v$ into the range from −8 to 1 with a sigmoid.

### 3.2 Backpropagation by hand

The network has two hidden layers. For a batch $x$ with one example per row,

$$
\begin{aligned}
h_1 &= \tanh(x W_1 + b_1), \\
h_2 &= \tanh(h_1 W_2 + b_2), \\
\text{out} &= h_2 W_3 + b_3 .
\end{aligned}
$$

One half of the output is $\mu$, the other half becomes $v$. Call $\delta\_i$ the derivative of the loss $L$ (the mean of $\ell$ over the batch and the outputs) with respect to $h\_{i-1} W\_i + b\_i$, the numbers of layer $i$ before its $\tanh$; here $h\_0 = x$. The last layer has no $\tanh$, so section 3.1 already gives $\delta\_3$, up to the derivative of the squeezing sigmoid. The chain rule carries it backwards, with $\tanh' = 1 - \tanh^2$ and $\odot$ for the elementwise product:

$$
\begin{aligned}
\delta_2 &= (\delta_3 W_3^\top) \odot (1 - h_2^2), \\
\delta_1 &= (\delta_2 W_2^\top) \odot (1 - h_1^2), \\[4pt]
\frac{\partial L}{\partial W_i} &= h_{i-1}^\top\, \delta_i , \qquad
\frac{\partial L}{\partial b_i} = \sum_{\text{rows}} \delta_i .
\end{aligned}
$$

The last line is easy to remember: a weight connects one input with one output, so its derivative is input times $\delta$, summed over the examples.

All arrays have one more axis in front, for the *members*: we train five separate networks at the same time. Hand-written gradients are easy to get wrong, so the block ends with the standard test. It moves each of the 148 weights and biases of a very small network by $\pm 10^{-5}$ and compares the slope of the loss with the formulas.

```python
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
```

```text
148 parameters, largest gradient 27.6, largest gap to the numeric slope 2e-09
```

The gap is only rounding error: the formulas are right.

### 3.3 Adam and the ensemble

The weights are trained with *Adam*. It keeps two running means for every weight: one of the gradient and one of its square. The step is the first divided by the root of the second, so weights with small and with large gradients move at a similar pace. The divisions by $1 - 0.9^t$ and $1 - 0.999^t$ correct the start, when both means still contain their initial zeros. The step size falls to zero during training so that the weights come to rest.

Why five networks? Each one starts from different random weights and sees its own *bootstrap sample*: 1000 draws with replacement, which contain about 63% of the transitions. Where the data are dense, the five are forced to agree. Where there are none, nothing forces them. Section 4.2 uses this.

The method `fit` first scales inputs and targets to mean 0 and spread 1. Each network has two layers of 64 units and takes 3000 steps with 64 transitions each. Training all five takes about a second.

```python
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
```

```text
typical change per step (rad, rad/s): [0.0492 0.2403]
typical error of a member:            [0.0011 0.0128]
noise at u = 0.0: learned 0.015, true 0.007 rad/s
noise at u = 1.0: learned 0.024, true 0.030 rad/s
noise at u = 2.0: learned 0.040, true 0.052 rad/s
```

A typical member misses the change of velocity by 0.013 of 0.24 rad/s, about 5%. The learned noise grows with the torque, as it should. It is not perfect: a smooth network rounds off the kink at $u = 0$, and it is too confident at full torque (right half of the figure in section 3.1).

## 4. How good is the model?

### 4.1 One step is easy, forty are not

To plan, the model must run on its own output: predict a state, feed it back in, predict the next one. Such a *rollout* is also called a dream, because no observation corrects it on the way. To measure how far a dream is from the truth we need one number for angle and velocity together: $d = \sqrt{\Delta\theta^2 + \Delta\omega^2/15}$, in radians. The factor 15 makes the two terms comparable: a small swing of amplitude $a$ about the bottom has the top speed $\sqrt{15}\,a$.

```python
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
```

```text
start near the bottom: {1: 0.004, 5: 0.013, 10: 0.024, 20: 0.039, 40: 0.074}
start near the top: {1: 0.058, 5: 0.276, 10: 0.577, 20: 2.175, 40: 2.193}
```

These are medians. Near the bottom the dream is still within 0.07 rad (4°) of the truth after 40 steps. Near the top it is wrong by 2.2 rad after 20 steps, so it says nothing any more. There are two reasons.

**Missing data.** Near the top the very first step is already 14 times worse. The model has never been there.

**Growth.** Let $e\_k$ be the error after $k$ steps and $\varepsilon$ the new error of each step. If one step stretches small differences at most by a factor $L$, then $e\_{k+1} \le L\,e\_k + \varepsilon$ ([post 6]({{ '/blog/2026/world-models-06-2026-year-in-review-and-ten-ideas/' | relative_url }}), section 4.2, derives this bound and applies it to video models). How large is $L$ for the pendulum? Near upright $\sin\theta \approx \theta$, and one step becomes a matrix:

$$
\begin{pmatrix} \theta' \\ \omega' \end{pmatrix} =
\begin{pmatrix} 1 + 15\,\Delta t^2 & \Delta t \\ 15\,\Delta t & 1 \end{pmatrix}
\begin{pmatrix} \theta \\ \omega \end{pmatrix} .
$$

Its determinant is 1 and its trace is 2.0375, so its eigenvalues are 1.213 and $1/1.213$. A small difference grows by 21% per step, or 48 times per second. This is not a fault of the network: with the exact equations, too, two nearly equal starting points separate at this rate. Around the bottom gravity has the opposite sign, both eigenvalues have absolute value 1, and errors only add up.

A worked example with $\varepsilon = 0.01$ and 20 steps: near the bottom the error is at most about $20 \cdot 0.01 = 0.2$. Near the top it can reach $0.01 \cdot (1.213^{20} - 1)/(1.213 - 1) = 2.2$.

{% include blog_figure.liquid path="assets/img/blog/world-models/07-compounding-error.svg" localized="true" width="620px" caption="Top: 20 steps of the real pendulum (black) and the dreams of the five members (purple) from the orange start; each dot is one step. Left, inside the data, they stay together. Right, near upright, the real rod falls to one side and the members go anywhere. Bottom: median error over many starts. Dotted: errors that only add up (∝ k) and errors that grow by 21% per step. The dashed curve looks ahead to section 6: a better model starts 50 times lower, but near the top its error climbs at the same rate." %}

The dashed curve carries the practical message. More data lower $\varepsilon$, but $L$ belongs to the physics. A good model buys some extra steps, not an unlimited horizon.

{% include widget.liquid name="world-models-compounding-error" height="480" caption="Try it: drag the orange start from hanging to upright and compare the error with the two grey curves (errors that only add up, and the worst case). Then set 'shared by all five' to 100%: the models are just as wrong, but their spread disappears (section 4.2). In the mode 'Learned from data', small networks are trained in your browser; change where the data come from." %}

### 4.2 Disagreement: does the model know what it does not know?

The predictions are uncertain for two different reasons. The motor is noisy, and no amount of data changes that (*aleatoric* uncertainty); $\sigma$ describes it. And in some places the model simply has no data (*epistemic* uncertainty). The spread of the five members is meant to measure the second kind. We test it at two states without torque: the hanging rod, in the middle of the data, and the horizontal rod, 50° outside.

```python
for name, s in (("hanging", HANGING), ("horizontal", np.array([np.pi / 2, 0.0]))):
    truth = (step(s, 0.0) - s)[1]
    mu, sigma = model(features(s[None], 0.0))
    guess = mu[:, 0, 1]
    print(f"{name}: true change {truth:.2f}, the members say {guess.round(3)}")
    print(f"   error of their mean {abs(guess.mean() - truth):.3f}, "
          f"disagreement {guess.std():.3f}, learned noise {np.median(sigma[:, 0, 1]):.3f}")
```

```text
hanging: true change 0.00, the members say [-0.002  0.002 -0.003  0.002 -0.001]
   error of their mean 0.000, disagreement 0.002, learned noise 0.012
horizontal: true change 0.75, the members say [ 0.19   0.417 -0.101  0.447  0.237]
   error of their mean 0.512, disagreement 0.196, learned noise 0.050
```

For the hanging rod the members agree to 0.002 rad/s, and they are right. For the horizontal rod they scatter: the disagreement is 0.196, a hundred times larger. That is a clear warning. The learned noise, 0.050, is a much weaker one, because without data $\sigma$ is as much a guess as $\mu$.

But the warning is too weak. The mean of the five members is wrong by 0.512, much more than their disagreement suggests. The reason is an identity. Let $f\_i$ be the prediction of member $i$, $\bar f$ the mean of the $M$ members and $y$ the truth. Write $f\_i - y = (f\_i - \bar f) + (\bar f - y)$, square it and average over the members. The mixed term vanishes, because deviations from a mean sum to zero:

$$
\begin{aligned}
\frac1M \sum_i (f_i - y)^2 = {} & (\bar f - y)^2 \\
& {} + \frac1M \sum_i (f_i - \bar f)^2 .
\end{aligned}
$$

On the left is the squared error of a member, on average. For the horizontal rod the right side is $0.512^2 + 0.196^2 = 0.262 + 0.038$. So only an eighth of the squared error is visible as disagreement. The rest is the error that all members *share*, and it cannot be seen from inside the ensemble. Our members share a lot: the data, the architecture, and the habit of flattening out where the data end (next figure). The second figure repeats the comparison on the whole phase plane.

{% include blog_figure.liquid path="assets/img/blog/world-models/07-ensemble-slices.svg" localized="true" caption="The change of velocity in one step without torque, for a rod at rest at every angle. Inside the data (orange band) the five members lie on the true curve. Outside they spread out, but all five underestimate gravity: at −90° the error of their mean (red) is 2.6 times their disagreement." %}

{% include blog_figure.liquid path="assets/img/blog/world-models/07-disagreement.svg" localized="true" width="620px" caption="The true error of the mean prediction (top) and the disagreement of the members (bottom), averaged over three torques, on one colour scale. Both are small at the data (orange) and grow away from them. But the lower map is much too pale: at the median point the error is 5 times the disagreement. At high speed, above and below the data, the members are wrong together." %}

So read disagreement in one direction only. Large disagreement means "do not trust this". Small disagreement proves nothing.

## 5. Planning inside the model

### 5.1 Model-predictive control

A model answers questions of the form "what happens if?". That is enough to act. From the current state $s$, imagine many sequences of torques $u\_0, \dots, u\_{H-1}$, and give each sequence the cost of its dream:

$$
\begin{aligned}
J(u_0, \dots, u_{H-1}) &= \sum_{k=0}^{H-1} c(\hat s_{k+1}, u_k), \\
\hat s_0 = s, \quad \hat s_{k+1} &= \text{model}(\hat s_k, u_k) .
\end{aligned}
$$

The *horizon* $H$ is 25 steps here, or 1.25 s. Take the sequence with the lowest $J$, apply only its first torque, look at the real state, and plan again. This is *model-predictive control* (MPC). Because every plan starts from a real observation, dream errors have 1.25 s to grow, not 10 s.

### 5.2 Random shooting and the cross-entropy method

The simplest search draws many random sequences and keeps the best one. It is called *random shooting*, and it has the weakness of section 2: independent random torques cancel each other. The sum of 25 torques drawn uniformly from $[-2, 2]$ has a standard deviation of $\sqrt{25} \cdot 1.155 = 5.8$, while a steady push has the sum 50. Swinging up needs steady pushes, and they are practically never drawn.

The *cross-entropy method* (CEM; [post 1]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }}), section 4.3, shows it on two numbers) learns where to look. It keeps a normal distribution for each of the 25 torques and repeats four times:

1. draw 100 sequences;
2. dream each one and add up its cost $J$;
3. keep the best 10, the *elites*;
4. set the mean and the standard deviation of every torque to those of the elites.

Step 4 is the fit of section 3.1 again: the mean and the variance of the elites minimize their average NLL. This average is also called a *cross-entropy*, hence the name. At the next time step the search starts from the old plan, shifted by one step, so good plans are refined over many decisions.

```python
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
```

```text
random shooting, 400 plans  cost of five episodes: [502, 611, 615, 630, 665]
random shooting, 4000 plans cost of five episodes: [360, 373, 498, 600, 604]
CEM, 4 rounds of 100 plans  cost of five episodes: [327, 338, 340, 346, 351]
```

Here the planner uses the exact equations (`replay`), so these costs are the standard for all learned models below. CEM needs about 340 of the 1974 points that hanging would cost. Random shooting with the same number of dreams needs almost twice as much, and ten times more dreams do not close the gap. The figure shows one search of CEM from the inside.

{% include blog_figure.liquid path="assets/img/blog/world-models/07-cem.svg" localized="true" width="620px" caption="One decision of CEM with the exact model, from the horizontal rod at rest (dot). Top: the dreams of four rounds in the phase plane: 100 samples (grey), the 10 elites (orange) and their mean (purple). From round to round the search moves towards the goal (star). The mean cost of the elites falls from 129 to 121, 117 and 116. The last plan stops about 22° before the top, inside the range where the motor can hold the rod. Bottom: the mean torques of the four rounds and the final spread (orange). The early torques, which matter most, change most." %}

### 5.3 Planning with a wrong model

What if the model is wrong? Take the exact equations, but let the model believe that its motor is $f$ times as strong as the real one. The lower half of the figure shows a striking asymmetry. A model that underestimates the motor does little harm: even with $f = 0.3$ the median cost only rises from 336 to 371, because the real rod does better than planned and the next plan uses that. A model that overestimates the motor is a disaster: with $f = 1.5$ three of eight episodes fail, and with $f = 2$ all of them do.

The reason is again the energy. In the model, one push from rest reaches the top if the work $6f\varphi$ covers the climb $15(1 - \cos\varphi)$ at every angle on the way, that is if

$$
f \;\ge\; \max_{0 < \varphi \le \pi} \frac{15\,(1-\cos\varphi)}{6\,\varphi} = 1.81 .
$$

Above this value the planner sees no need to swing. It pushes in one direction, the real rod rises to about 50° and falls back, and the next plan promises the top again. The planner never notices, because nothing in this loop learns. This is *model exploitation*: the search finds the plan that looks best, and nothing looks better than a mistake in our favour.

{% include blog_figure.liquid path="assets/img/blog/world-models/07-planners.svg" localized="true" width="620px" caption="Top: the cost of an episode against the number of dreamed plans per decision, with the exact model (median and range of 10 seeds). CEM with 40 plans beats random shooting with 4000. Bottom: CEM with a model whose motor is too weak (left of the dashed line) or too strong (right); dots are single episodes, the line is the median of 8. In the red region the model believes that one push reaches the top." %}

{% include widget.liquid name="world-models-cem-planner" height="570" caption="Try it: press Play. Each thin line is one imagined future of the tip of the rod. Then set the motor in the model to ×2 and restart: the purple plan promises a big swing, and the dashed line shows what the same torques do to the real rod. Finally go back to ×1 and try a horizon of 5 steps." %}

## 6. Close the loop

Now the learned ensemble replaces the exact equations, and the cost of a sequence is averaged over the five members. With random data alone this usually ends badly: the planner asks for predictions exactly where the model is guessing. But the failure is useful. The attempt visits new states, and its 200 transitions are real. So add them to the data, train again, and repeat.

```python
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
```

```text
50 s of data: cost 1007, largest swing 138 degrees, upright for 0.0 of 10 s
60 s of data: cost  338, largest swing 196 degrees, upright for 7.5 of 10 s
70 s of data: cost  354, largest swing 179 degrees, upright for 7.1 of 10 s
80 s of data: cost  352, largest swing 184 degrees, upright for 7.0 of 10 s
90 s of data: cost  345, largest swing 183 degrees, upright for 7.3 of 10 s
horizontal: true change 0.75, the members now say [0.723 0.796 0.773 0.811 0.79 ]
```

The first attempt reaches 138° and never stands. After this single episode the second model swings the rod up and holds it: 338 points, as good as the exact equations. The members now also agree about the horizontal rod, and this time they are almost right. The figure shows that eight other seeds behave in the same way.

{% include blog_figure.liquid path="assets/img/blog/world-models/07-loop.svg" localized="true" width="620px" caption="Top: the loop with eight other seeds. The median cost falls from 748 to 353 after one planned episode, close to the 338 of the exact model. One run fails twice, and one falls back once. Bottom: the states of the run above. Random torques cover the centre (orange), the failed first attempt opens up the plane (blue), and the second reaches the goal (green)." %}

Why is so little data enough? Because the planner goes where the model promises too much. If the promise is false, the next episode contains the proof. The loop does not make the model good everywhere. It makes it good along the paths that the planner likes, and those are the ones that count. The planner of section 5.3, whose model never changed, was fooled forever.

How much does replanning contribute? We can take each plan of the loop, execute all its 25 torques blindly in the exact simulator, and compare three costs per step: what the model promised, what the blind plan really costs, and what the replanning agent paid during the same 25 steps.

| Real data | Promised | Executed blindly | With replanning |
| --- | --- | --- | --- |
| 50 s (random only) | 3.92 | 5.20 | 3.44 |
| 60 s | 1.57 | 2.10 | 1.44 |
| 90 s | 1.34 | 1.34 | 1.41 |

The numbers are medians over the eight runs. The first models promise too much; planning again from the real state at every step makes up for it. The last model keeps its promise for 1.25 s, even blindly.

## 7. From states to pixels

### 7.1 A camera and a linear encoder

So far the model received the state for free. A robot, or a video model, gets images. The usual recipe has three parts: an *encoder* turns an image into a short vector $z$, the *latent*; a dynamics model predicts the next latent; a *decoder* turns latents back into images. [Post 1]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }}), sections 3 and 4, does this with neural networks. Our images are simple enough for a linear encoder.

The function `render` draws the rod into $32 \times 32$ pixels, slightly blurred, so that a small turn changes the pixels a little. Let $x$ be such an image as a row of 1024 numbers, and $\bar x$ the mean image. *Principal component analysis* (PCA) finds $K$ orthonormal directions, the columns of a matrix $V$, that keep as much variance as possible. Let $C$ be the covariance matrix of the pixels. The variance along a unit vector $a$ is $a^\top C a$, and it is largest for the eigenvector of $C$ with the largest eigenvalue. So the columns of $V$ are the first $K$ eigenvectors, and encoding and decoding are

$$
z = (x - \bar x)\,V, \qquad \hat x = \bar x + z\,V^\top .
$$

The training images come from 200 short episodes with random starting states. They cover the whole phase plane, so missing data are not the problem in this section.

```python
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
```

```text
12 of 1024 numbers per image keep 93.2% of the variance
```

{% include blog_figure.liquid path="assets/img/blog/world-models/07-pca.svg" localized="true" width="620px" caption="Top: one frame (dark = 1), the mean image, and the frame rebuilt from K components. Middle: the first six components with their share of the variance. They come in pairs of the same pattern, turned: one pair of lobes, then two, then three. Bottom: the first four coordinates while the rod makes a full turn. All of them return to their start, so the real images form a closed loop in the latent space." %}

The pairs of patterns have a simple reason. When the rod turns, every pixel becomes a periodic signal of the angle, a sum of waves $\cos j\theta$ and $\sin j\theta$ with $j = 1, 2, 3, \dots$, and each $j$ needs two coordinates. One turn of the rod is therefore one closed loop in the 12-dimensional latent space, and *all real images lie on this loop*.

### 7.2 Dreaming in latent space

A single image shows the angle but not the velocity. Two images show both. So the model gets the last two latents and the torque and predicts the change of the latent, with the same `Ensemble` class as before. To check a dream we read the angle of each dreamed frame: the angle of the rendered rod whose latent is nearest. For comparison, a state model learns from the same 200 episodes.

```python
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
```

```text
state model      {5: 0.003, 10: 0.007, 20: 0.015, 40: 0.033, 60: 0.059}
pixels           {5: 0.02, 10: 0.101, 20: 0.482, 40: 1.36, 60: 1.407}
pixels, snapped  {5: 0.012, 10: 0.031, 20: 0.049, 40: 0.086, 60: 0.144}
```

The numbers are median angle errors in radians after 5 to 60 dreamed steps. The state model is excellent: 0.06 rad after 60 steps. The pixel dream is 14 times worse after 10 steps, and after 40 steps it is hardly better than a random guess, whose median error is $\pi/2 = 1.57$.

{% include blog_figure.liquid path="assets/img/blog/world-models/07-dreams.svg" localized="true" width="620px" caption="One test episode: the real frames, the dream from the first two frames, and the dream with snapping (section 7.3), with the number of dreamed steps on top. After 20 steps the dreamed rod splits into several rods, an image that no camera could take. Below: the angle error (median of 200 episodes), and the distance of the dreamed latents from the nearest real rod, as a fraction of the typical size of a latent." %}

Why? Every one-step error has two parts. The part *along* the loop is a slightly wrong angle. That is harmless: the picture still shows a rod. The part *away from* the loop is a picture of something that does not exist. The model has never seen such a latent in training, so its next answer is arbitrary and usually leads further away. The lowest curve of the figure shows it: the distance to the nearest real rod is 10% of the size of a typical latent after 10 steps and 37% after 20.

The long videos of [post 3]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }}), section 6, drift for the same reason. The remedies there change the training: noise on the context, or training on the model's own dreams.

### 7.3 Snap back to what is real

Here is a remedy that changes only the dream. After every step, replace the dreamed latent by the nearest latent of a real training frame. A list of allowed vectors is called a *codebook*, and the replacement is *vector quantization* ([post 2]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }}), section 3). Now the dream cannot leave the loop. The error after 20 steps falls from 0.48 to 0.05 rad, and after 60 steps it is 0.14 rad. World models that predict discrete codes or tokens, such as those in sections 5.2 and 7 of post 1, share this property: every code that they can predict is one that the decoder knows. The price is a rounding error, which exercise 5 measures.

## 8. What was left out

| Missing here | When you need it | Where to read |
| --- | --- | --- |
| Learned encoder and decoder | when images are not linear in a few numbers | [post 2]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }}), sections 2 and 3 |
| Recurrent memory, stochastic latents (RSSM) | when two frames do not show the state, or several futures are possible | [post 1]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }}), section 4 |
| Learned reward | when the cost cannot be computed from the prediction | post 1, sections 4 and 6 |
| Policy trained in imagination (Dreamer) | when 10,000 model steps per decision are too slow | post 1, section 5 |
| Value function | when the goal lies beyond the horizon | [Reinforcement learning for robots]({{ '/blog/2026/embodied-ai-02-reinforcement-learning-for-robots/' | relative_url }}), section 1; post 1, sections 5 and 6 |
| Evaluation without a known truth | always, outside of toy problems | [post 5]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }}), section 5 |

## Try it

Change one line at a time and predict the result before you run it:

- **The horizon.** With the exact model, `mpc(replay, rng, horizon=H)` costs 1079 for $H = 5$, 411 for $H = 8$, 336 for $H = 25$ and 466 for $H = 60$ (medians of eight episodes). A short horizon does not see that swinging back pays off. A long one has too many torques for 400 samples.
- **The members.** With `members=1` the loop of section 6 runs in half the time but learns more slowly: the second planned episode still fails in six of eight runs; with five members it fails in one. Why is a false promise less dangerous when it has to convince five models?
- **The target.** Train on the next state instead of the change. Relative to the spread of the target the error is only half as large, but the dreams near the bottom are twice as far off. Which of the two numbers matters?

## Representative papers

As of December 2026. Preprints and proceedings are linked where they are freely available.

| Paper | Venue | Year | Link | Why it matters |
| --- | --- | --- | --- | --- |
| Nix, Weigend: Estimating the mean and variance of the target probability distribution | IEEE ICNN | 1994 | [doi:10.1109/ICNN.1994.374138](https://doi.org/10.1109/ICNN.1994.374138) | trains a network on the Gaussian likelihood to predict its own error bars (section 3.1) |
| Krogh, Vedelsby: Neural Network Ensembles, Cross Validation, and Active Learning | NIPS | 1994 | [proceedings](https://proceedings.neurips.cc/paper/1994/hash/b8c37e33defde51cf91e1e03e51657da-Abstract.html) | splits the error of an ensemble into member error and disagreement (section 4.2) |
| De Boer et al.: A Tutorial on the Cross-Entropy Method | Annals of Operations Research | 2005 | [doi:10.1007/s10479-005-5724-z](https://doi.org/10.1007/s10479-005-5724-z) | explains CEM from rare-event simulation to optimization |
| Ross, Bagnell: Agnostic System Identification for Model-Based Reinforcement Learning | ICML | 2012 | [arXiv:1203.1007](https://arxiv.org/abs/1203.1007) | theory of the loop in section 6: why data must come from the planner itself |
| Venkatraman et al.: Improving Multi-Step Prediction of Learned Time Series Models | AAAI | 2015 | [doi:10.1609/aaai.v29i1.9590](https://doi.org/10.1609/aaai.v29i1.9590) | trains one-step models on their own rollouts to stop compounding errors |
| Deisenroth et al.: Gaussian Processes for Data-Efficient Learning in Robotics and Control (PILCO) | IEEE TPAMI | 2015 | [arXiv:1502.02860](https://arxiv.org/abs/1502.02860) | carries model uncertainty through long predictions and learns on real robots from little data |
| Watter et al.: Embed to Control | NIPS | 2015 | [arXiv:1506.07365](https://arxiv.org/abs/1506.07365) | learns latent dynamics from raw images and controls in the latent space |
| Lakshminarayanan et al.: Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles | NIPS | 2017 | [arXiv:1612.01474](https://arxiv.org/abs/1612.01474) | the ensemble of probabilistic networks used here |
| Nagabandi et al.: Neural Network Dynamics for Model-Based Deep RL with Model-Free Fine-Tuning | ICRA | 2018 | [arXiv:1708.02596](https://arxiv.org/abs/1708.02596) | a network that predicts state changes, plus MPC, on simulated walking robots |
| Chua et al.: Deep RL in a Handful of Trials using Probabilistic Dynamics Models (PETS) | NeurIPS | 2018 | [arXiv:1805.12114](https://arxiv.org/abs/1805.12114) | the closest large relative of this post: probabilistic ensembles and CEM |
| Hafner et al.: Learning Latent Dynamics for Planning from Pixels (PlaNet) | ICML | 2019 | [arXiv:1811.04551](https://arxiv.org/abs/1811.04551) | section 7 at full size: recurrent latent dynamics and CEM |
| Janner et al.: When to Trust Your Model (MBPO) | NeurIPS | 2019 | [arXiv:1906.08253](https://arxiv.org/abs/1906.08253) | keeps dreams short and starts them from real states |
| Lambert et al.: Objective Mismatch in Model-based RL | L4DC | 2020 | [arXiv:2002.04523](https://arxiv.org/abs/2002.04523) | shows that a better one-step likelihood does not always give better control |
| Pinneri et al.: Sample-efficient Cross-Entropy Method for Real-time Planning | CoRL | 2020 | [arXiv:2008.06389](https://arxiv.org/abs/2008.06389) | smooth torques and memory make CEM much cheaper (exercise 3) |
| Hansen et al.: TD-MPC2 | ICLR | 2024 | [arXiv:2310.16828](https://arxiv.org/abs/2310.16828) | plans in a latent space and adds a learned value at the end of the horizon |
| Hafner et al.: Mastering diverse control tasks through world models (DreamerV3) | Nature | 2025 | [doi:10.1038/s41586-025-08744-2](https://doi.org/10.1038/s41586-025-08744-2) | replaces the search by a policy trained in imagination |
| Chang et al.: The Surprising Difficulty of Search in Model-Based RL | ICML | 2026 | [arXiv:2601.21306](https://arxiv.org/abs/2601.21306) | search can hurt even with an accurate model, when the learned values it relies on are too optimistic |

## Learning resources

- **Gymnasium**, [source of Pendulum-v1](https://github.com/Farama-Foundation/Gymnasium/blob/main/gymnasium/envs/classic_control/pendulum.py): the environment behind section 1, in one short file.
- **Underactuated Robotics** (R. Tedrake, MIT), [chapter 2, The Simple Pendulum](https://underactuated.mit.edu/pend.html): phase portraits and energy-based swing-up without learning.
- **CS 285, UC Berkeley**, [homework 4 of fall 2020](https://github.com/berkeleydeeprlcourse/homework_fall2020/tree/master/hw4): the same steps (dynamics network, ensemble, MPC, loop) in PyTorch on simulated robots.
- **MBRL-Lib** ([code](https://github.com/facebookresearch/mbrl-lib), [paper](https://arxiv.org/abs/2104.10159)): a PyTorch library with tested versions of the building blocks of this post; the original PETS code is [here](https://github.com/kchua/handful-of-trials).
- **Model-based Reinforcement Learning: A Survey** (Moerland et al., Foundations and Trends in Machine Learning, 2023, [arXiv:2006.16712](https://arxiv.org/abs/2006.16712)): the wider map.

## Exercises

1. **A stronger motor.** Use the energy argument of section 1. What is the smallest torque limit with which the rod reaches the top after turning back only once? With which limit does it not have to turn back at all? Check both with the loop at the end of the first code block.

   <details markdown="1"><summary>Hint</summary>

   Without turning back, the work $3u\varphi$ must cover $15(1 - \cos\varphi)$ at every $\varphi$ up to $\pi$: $u \ge 3.62$ N m. (This is $2 \cdot 1.81$, the threshold of section 5.3.) With one turning point at $\varphi\_1$, the way back starts with $2\varphi\_1$ radians of extra travel, so the condition is $3u(2\varphi\_1 + \varphi) \ge 15(1 - \cos\varphi)$. Solving it numerically gives $u \ge 2.11$ N m. Our motor misses it by a little.

   </details>

2. **Know your features.** Below the speed limit, the true step is *linear* in the inputs $(\cos\theta, \sin\theta, \omega, u)$. Fit it to the same 1000 random transitions with `np.linalg.lstsq` and plan with the result. How good is this model near the top, and what does the comparison with the network teach?

   <details markdown="1"><summary>Hint</summary>

   The fit finds $\Delta\omega \approx 0.749 \sin\theta + 0.150\,u$, against the true $0.75$ and $0.15$. Its largest error on the whole phase plane is 0.003 rad/s (below the speed limit); the ensemble mean is off by up to 0.8. The planner succeeds at the first attempt with the cost of the exact model, about 335. The random data did contain enough information about the top, but only for a model with the right structure. This is why physical knowledge is worth so much, and why it is hard to get for images.

   </details>

3. **Steady pushes.** Change `shooting` so that every random torque is held for $h$ steps. Which $h$ is best, and why?

   <details markdown="1"><summary>Hint</summary>

   With $h$ equal neighbours the sum of the 25 torques has a standard deviation of about $5.8\sqrt h$. The median cost over eight episodes is 607 for $h = 1$, 516 for $h = 2$, 456 for $h = 5$ and 500 for $h = 12$: longer pushes help, but very long ones are too coarse near the top. Pinneri et al. (table above) use random torques with smooth correlations for the same reason.

   </details>

4. **Too careful.** Add a penalty for disagreement to the cost of a plan: 20 times the spread of the dreamed states, measured like $d$ in section 4.1, at every step. What happens to the loop of section 6? When would such a penalty be the right choice?

   <details markdown="1"><summary>Hint</summary>

   In four runs of three planned episodes each, no episode succeeds: the costs lie between 988 and 1567. Without the penalty all four runs succeed in the second episode. The careful planner avoids every state that it does not know, so it hardly collects the data that would remove the disagreement. The penalty is right when no new data can be collected and mistakes are expensive, as in *offline* learning (MOPO, Yu et al., NeurIPS 2020, [arXiv:2005.13239](https://arxiv.org/abs/2005.13239)). With the opposite sign, disagreement becomes a bonus that drives exploration (Plan2Explore, Sekar et al., ICML 2020, [arXiv:2005.05960](https://arxiv.org/abs/2005.05960)).

   </details>

5. **A small codebook.** Use only $n$ random training frames as the codebook of section 7.3. How does the error after 20 steps depend on $n$? Why is $n = 100$ far too small, although 100 rods around the circle look dense?

   <details markdown="1"><summary>Hint</summary>

   The error after 20 steps is 0.049 rad for $n = 5100$, 0.079 for 1000, 0.15 for 500, 0.35 for 200 and 0.72 for 100. With 100 frames the angles are about $2\pi/100 = 0.063$ rad apart. The model reads the velocity from the difference of two frames, so it can only see speeds in steps of $0.063/0.05 = 1.26$ rad/s: a slow rod stops, and a faster one runs at the wrong speed.

   </details>

**Next:** this is the last post of the World Models series for now. The robots that use such models continue in the [Embodied AI]({{ '/blog/category/embodied-ai/' | relative_url }}) series, and new papers appear in the [paper digest]({{ '/blog/category/paper-digest/' | relative_url }}).
