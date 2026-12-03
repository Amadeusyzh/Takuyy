---
layout: post
title: "World models in 2026: a year of top-venue research, and ten ideas worth pushing"
date: 2026-10-27 15:06:00+0900
description: "A survey of about 200 world-model papers from NeurIPS 2025 to SIGGRAPH Asia 2026, sorted into ten directions with exact publication status, followed by eight trends, the open problems, and ten research ideas with their evidence, first experiments and risks."
categories: world-models
tags: [world-models, survey, research-ideas, evaluation, memory]
series: world-models
series_order: 6
toc:
  sidebar: left
related_posts: false
---

## Why this post

Posts 1-5 of this series built the subject from the ground up: model-based RL and Dreamer ([post 1]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }})), the generative toolkit ([post 2]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }})), video world simulators ([post 3]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }})), explicit 3D and 4D worlds ([post 4]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})), and JEPA, evaluation and open problems ([post 5]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})). Each ended with a "2025-2026 update" written from arXiv, when most of the work was still preprints. One conference cycle later, that work has been reviewed, published and, in several cases, contradicted. This post reads the year as a whole and asks two questions: **what did the top venues accept between December 2025 and December 2026, and what is still worth doing?** The second half proposes ten research ideas, each with the papers that motivate it and the closest work that could scoop it. Foundations are not repeated; where a concept was derived earlier, the text links to it.

## Prerequisites

- Posts 1-5 of this series, in particular the memory families of post 3, the explicit-versus-pixel trade-off of post 4, and the five evaluation questions and eight open problems of post 5.
- Basic statistics: correlation, confidence intervals, a control variate.
- For the graphics-facing ideas: 3D Gaussian Splatting ([neural-rendering post 4]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})) and position-based cloth ([graphics post 7]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})).

## 1. How the papers were chosen and verified

**Date stamp: as of 3 December 2026.** Everything below describes the literature as it stood on that day.

**Scope.** Six sweeps covered machine-learning venues (ICLR, ICML, NeurIPS, TMLR), vision venues (CVPR, ECCV, WACV, AAAI), graphics venues (SIGGRAPH, SIGGRAPH Asia, Eurographics, ACM TOG), robotics venues (RSS, CoRL, ICRA, IROS), and industry technical reports and influential preprints. Each kept about 35 papers, giving **209 records: 204 world-model papers and 5 graphics papers kept as context**. 3DV 2026 and Science Robotics were swept and gave nothing central; TPAMI and IJCV are not represented.

**The counts are not venue statistics.** They count the papers covered in this survey: a venue with 21 entries published at least that many which a collector judged important.

**Status labels.** Following the rules of this blog, every work carries one of three labels:

- *published (venue, year)*: the paper is in the proceedings or the venue's open-access library;
- *accepted (venue, year)*: the authors or the venue state acceptance, and the proceedings entry was not available on the date stamp;
- *preprint (arXiv id, month)*: everything else, including technical reports from companies.

Of the 209 records, 125 are published, 54 accepted and 30 preprints.

**How they were checked.** Titles, author lists and first-submission dates were read from the arXiv API. Venue labels come from the proceedings where they were reachable (PMLR volume 306 for ICML 2026, the NeurIPS 2025 proceedings, CVF open access for CVPR 2026 and WACV 2026, DOIs for ACM and RSS papers) and otherwise from the authors' arXiv comment field. Two kinds of check are weaker:

- ECCV 2026, CoRL 2026, ICRA 2026 and IROS 2026 labels rest on the authors' arXiv comments or camera-ready footers. ICLR 2026 labels were read from a mirror of OpenReview and from DBLP records, because openreview.net was not reachable. Several SIGGRAPH Asia 2026 papers have no registered DOI yet (labelled *accepted*).
- For LeWorldModel, Fast-WAM and Solaris (NeurIPS 2026) and for Cambrian-S and *Code World Models for General Game Playing* (ICLR 2026), acceptance is not stated on arXiv and rests on the mirror or on search results alone. These are marked "(unconfirmed)" below.

**Numbers.** Every number is what the authors report in their own setup. Numbers from different papers are not comparable unless the text says they come from one study.

## 2. The year at a glance

### 2.1 Ten directions

Each paper was given one primary direction. The table also splits the primary count by the kind of venue.

| Direction | Papers | ML | Vision | Graphics | Robotics | Preprint |
| --- | --- | --- | --- | --- | --- | --- |
| Interactive (playable) video world models and control signals | 21 | 9 | 4 | 2 | 0 | 6 |
| Memory, long-horizon consistency and drift | 25 | 10 | 8 | 4 | 0 | 3 |
| Explicit 3D/4D world generation | 30 | 4 | 7 | 18 | 0 | 1 |
| Latent and JEPA-style world models, model-based RL, planning | 24 | 17 | 1 | 0 | 3 | 3 |
| Robot learning: world action models, RL in imagination, data engines | 42 | 10 | 1 | 0 | 27 | 4 |
| Driving world models | 10 | 4 | 4 | 0 | 1 | 1 |
| Physics and causal faithfulness | 12 | 1 | 6 | 2 | 1 | 2 |
| Evaluation and benchmarks | 27 | 12 | 3 | 0 | 3 | 9 |
| Efficiency, distillation, tokenizers | 4 | 2 | 1 | 1 | 0 | 0 |
| Theory, interpretability, symbolic and code world models | 9 | 7 | 1 | 0 | 0 | 1 |

<!-- FIGURE PLACEHOLDER: expected file 06-map.svg (directions x venue family, stacked bars) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-map.svg" width="90%" caption="The 204 world-model papers of this survey by direction (rows) and venue family (colours). Look at how little the colours mix: graphics venues hold 18 of the 30 explicit-world papers and none of the latent or robot papers, robotics venues hold 27 of the 42 robot papers, and latent/JEPA work is almost all at ML venues. Memory is the one row shared by ML, vision and graphics. These are papers covered here, not venue statistics." %}

Three things stand out. First, **each community works on its own slice**, as the figure shows: a graphics researcher reading only SIGGRAPH sees world models as scene generation, a roboticist reading only CoRL sees policies and simulators. Second, **memory is the shared problem**, the only direction with substantial work at ML, vision and graphics venues at once. Third, **efficiency stopped being a headline**: 4 papers make it their main claim, 11 more report it as a side property. Evaluation has the largest share of preprints (9 of 27), so the measuring instruments are newer than the systems they measure.

### 2.2 Venues

| Venue | Papers covered | Venue | Papers covered |
| --- | --- | --- | --- |
| NeurIPS 2025 | 16 | SIGGRAPH Asia 2025 | 5 |
| ICLR 2026 | 18 | Eurographics 2026 | 2 |
| ICML 2026 | 19 | SIGGRAPH 2026 | 8 |
| NeurIPS 2026 | 21 | SIGGRAPH Asia 2026 (incl. ACM TOG) | 17 |
| TMLR 2026 | 2 | RSS 2026 | 10 |
| CVPR 2026 (incl. 1 Findings) | 22 | CoRL 2026 | 21 |
| ECCV 2026 | 12 | ICRA 2026, IROS 2026 | 2 + 2 |
| AAAI 2026, WACV 2026 | 1 + 1 | arXiv preprints and technical reports | 30 |

### 2.3 Timeline

The papers reached arXiv long before their venues. The histogram of first-submission months peaks in December 2025 (22 papers) and February-March 2026 (20 and 17), roughly the submission seasons of CVPR and of ICML, RSS and ECCV. Smaller peaks follow in June 2026 (15) and September-October 2026 (12 and 15), when CoRL, NeurIPS and SIGGRAPH Asia papers were posted.

<!-- FIGURE PLACEHOLDER: expected file 06-timeline.svg (arXiv first-submission month, stacked by direction) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-timeline.svg" width="95%" caption="Month of first arXiv submission for the surveyed papers, stacked by direction. Read it as a lag plot: a paper published at ICML 2026 was typically public by February. Notice that robot-learning papers (the largest block) arrive in bursts in February-March, June and October, matching the RSS and CoRL deadlines, while evaluation papers are spread evenly through the year." %}

### 2.4 Industry systems and preprints in context

Posts 3-5 listed company announcements up to early November 2026 (Genie 4, Cosmos 3, Atlas, GAIA-4, the Waymo World Model). Several industry systems now have technical reports, which describe the method but are not peer reviewed. All entries in this table are **preprints**.

| System | Organization | arXiv (month) | What the report describes |
| --- | --- | --- | --- |
| Cosmos 3 | NVIDIA | [2606.02800](https://arxiv.org/abs/2606.02800) (Jun 2026) | Dual-tower mixture of transformers: a reasoner (text and vision in, text out) and a generator for vision, audio and actions. Post 3 said the internals were not public; they now are. |
| Interactive World Simulation with Cosmos | NVIDIA | [2611.06627](https://arxiv.org/abs/2611.06627) (Nov 2026) | A post-training recipe (causal training, few-step distillation, stateful streaming) with two modes: predict the result of actions, or render state kept by an external simulator. |
| Evaluating Gemini Robotics Policies in a Veo World Simulator | Google DeepMind | [2512.10675](https://arxiv.org/abs/2512.10675) (Dec 2025) | Veo post-trained on robot actions, used to evaluate policies in nominal, out-of-distribution and safety scenes. |
| SIMA 2 | Google DeepMind | [2512.04797](https://arxiv.org/abs/2512.04797) (Dec 2025) | A game-playing agent that also trains inside worlds generated by Genie 3. |
| Matrix-Game 4.0 | Skywork AI | [2610.27999](https://arxiv.org/abs/2610.27999) (Oct 2026) | A game engine keeps the state; a video model renders its low-poly proxies. |
| LingBot-World 2.0 | Robbyant | [2607.07534](https://arxiv.org/abs/2607.07534) (Jul 2026) | Unbounded-horizon interactive worlds with combat actions, text events and several players. |
| HY-World 2.0 | Tencent Hunyuan | [2604.14268](https://arxiv.org/abs/2604.14268) (Apr 2026) | An "offline" world model: panorama, planned trajectories, view generation, then feed-forward reconstruction into 3D Gaussians. |
| PAN 2 | MBZUAI | [2611.38268](https://arxiv.org/abs/2611.38268) (Nov 2026) | An LLM predicts the next state as structured text; a latent diffusion model predicts the matching video. |
| Xiaomi Auto World Model 2.0 | Xiaomi | [2611.01677](https://arxiv.org/abs/2611.01677) (Nov 2026) | Streaming multi-view driving model that feeds reconstructed static and dynamic Gaussians back as context. |
| Dreamer 4, DreamZero | Google DeepMind; NVIDIA | [2509.24527](https://arxiv.org/abs/2509.24527), [2602.15922](https://arxiv.org/abs/2602.15922) | Covered in post 1's update; both are still preprints. |

## 3. The ten directions

Each subsection says what changed in 2026, names the most important works with what the authors report, and links the direction to earlier posts and to graphics or 3D vision.

### 3.1 Interactive video world models

**What changed.** Post 3 described real-time interactive generation as a 2025 achievement of preprints. In 2026 it became a published baseline, and research moved to *what you can control* (several players, text-triggered events) and to where the state is kept.

- **WorldPlay** (Sun et al., published, ICML 2026, [arXiv:2512.14614](https://arxiv.org/abs/2512.14614)) rebuilds a compact context from past frames and keeps geometrically important old frames reachable. The authors report 720p streaming at 24 FPS and name its limits: about 30 s of video, navigation actions only.
- **ActionParty** (Pondaven et al., published, ECCV 2026, [arXiv:2604.02330](https://arxiv.org/abs/2604.02330)) attacks *action binding*: which action belongs to which character. Persistent per-subject state tokens let it control up to seven players in 46 Melting Pot environments, per the authors.
- **Solaris** (Savva et al., preprint, February 2026, [arXiv:2602.22208](https://arxiv.org/abs/2602.22208); NeurIPS 2026 unconfirmed) trains a multiplayer Minecraft model on 12.64 million synchronized frames. The authors state that when players leave each other's view the shared context is lost.
- **Matrix-Game 4.0** (Zhang et al., preprint, October 2026, [arXiv:2610.27999](https://arxiv.org/abs/2610.27999)) is the clearest architectural break. A lightweight engine executes the rules and holds the state; the video model only renders. The authors report 480p at 60 FPS on one RTX 5090 with 112 ms from key press to display.

**Connection.** Matrix-Game 4.0 is deferred shading with a learned shading pass: the engine produces a cheap geometric proxy, the network fills in appearance ([graphics-engine post 6]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})). On the data side, **GameVerse** (He et al., accepted, NeurIPS 2026, [arXiv:2610.37257](https://arxiv.org/abs/2610.37257)) argues that coherence breaks after about a minute because long continuous training clips are scarce, and releases 1,655 hours of gameplay to test the claim.

### 3.2 Memory and long-horizon consistency

**What changed.** The 2025 memories of post 3 *retrieved past frames* of a static scene. The 2026 memories *store structure*, and the four families of post 3 gained a learned read-out and geometry distilled into fixed tokens.

All of these answer one retrieval problem. Let the memory hold items $m\_1, \dots, m\_N$ (frames, points, planes, tokens), and let the next chunk be generated for camera pose $P\_t$. A **hand-written read-out** scores each item by geometric overlap and keeps the top $K$:

$$
\mathrm{score}(i) = \frac{\lvert \mathrm{vis}(m_i) \cap \mathrm{frustum}(P_t) \rvert}{\lvert \mathrm{frustum}(P_t) \rvert},
\qquad
\mathcal{C}_t = \operatorname{top-}K_i \; \mathrm{score}(i).
$$

A **learned read-out** replaces the score by attention: query tokens $q$ attend to memory keys $k\_i$ with weights $\mathrm{softmax}\_i(q^\top k\_i / \sqrt{d})$, and the generator sees only the queries. An **explicit 3D memory** removes retrieval altogether: it renders the stored geometry from $P\_t$, so $\mathcal{C}\_t$ is an image with holes. The three differ in what they can get wrong: a bad score, a bad attention pattern, or bad geometry.

- **PERSIST** (Garcin et al., published, ICML 2026, [arXiv:2603.03482](https://arxiv.org/abs/2603.03482)) simulates a latent 3D scene and renders guidance frames from it. It tracks dynamics outside the agent's view, but needs ground-truth 3D supervision and keeps a finite region.
- **Spatia** (Zhao et al., published, CVPR 2026, [arXiv:2512.15716](https://arxiv.org/abs/2512.15716)) keeps a static point cloud and updates it by running SLAM on its own generated frames ([3D-vision post 6]({{ '/blog/2026/3d-vision-06-visual-slam/' | relative_url }})). **OctWorld** (Lv et al., published, ECCV 2026, [arXiv:2609.03919](https://arxiv.org/abs/2609.03919)) fuses generated RGB-D into a sparse octree TSDF; the authors report 23.47 dB reprojection PSNR against 19.89 dB for a point-cloud cache. **Persistent Planar Memory** (He et al., accepted, NeurIPS 2026, [arXiv:2610.23795](https://arxiv.org/abs/2610.23795)) stores oriented planes with 7 parameters each, about 5 MB per scene according to the authors.
- **AnchorWeave** (Wang et al., published, ECCV 2026, [arXiv:2602.14941](https://arxiv.org/abs/2602.14941)) argues the opposite: fusing everything into one global reconstruction bakes in misalignment, so it keeps many local memories and retrieves by coverage. The authors add that residual errors are still written into memory and may accumulate.
- **MemLearner** (Yu et al., published, ECCV 2026, [arXiv:2606.31734](https://arxiv.org/abs/2606.31734)) learns the read-out inside the video transformer. **GIM-World** (Wei et al., accepted, SIGGRAPH Asia 2026, [arXiv:2606.02436](https://arxiv.org/abs/2606.02436)) compresses history into a fixed number of tokens and distills geometry into them during training.
- **ReMind** (Xu et al., accepted, NeurIPS 2026, [arXiv:2605.25333](https://arxiv.org/abs/2605.25333)) targets what post 3 called persistent dynamic state: things that keep changing while unobserved. The authors report gains for short occlusions and darkness, and state that their long-gap sweep is a negative result.

<!-- FIGURE PLACEHOLDER: expected file 06-memory-design-space.svg (memory systems: implicit->explicit vs static->dynamic) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-memory-design-space.svg" width="90%" caption="The memory systems of this survey placed by what they store (horizontal: from stored frames and tokens to explicit 3D structure) and by what they can remember (vertical: static scene only, or content that changes while unseen). Marker shape separates memories built from ground-truth or real views from memories built from the model's own frames. Look at the upper right: almost nothing is explicit, dynamic and self-built at the same time." %}

**Connection.** The empty corner of the figure is the open problem, and authors document it themselves. OctWorld and Spatia remember static content only; **WorldCanvas** (Wang et al., accepted, SIGGRAPH Asia 2026, [arXiv:2512.16924](https://arxiv.org/abs/2512.16924)) shows a cup being filled whose water level has not risen when the camera comes back; LingBot-World 2.0's report calls its world "persistent in appearance but not in identity".

### 3.3 Explicit 3D and 4D world generation

**What changed.** Post 4 ended with the remark that no generator had a published test of whether its worlds are useful for training agents. There is now one, and "engine-ready" became a stated goal.

- **Lyra 2.0** (Shen et al., accepted, SIGGRAPH Asia 2026, [arXiv:2604.13036](https://arxiv.org/abs/2604.13036)) generates walkthrough video along user-drawn paths, lifts it to 3D Gaussians, and uses per-frame geometry *only to decide which past frames to retrieve*. The authors report that baselines degrade around frame 800 while it keeps structure, export scenes to Isaac Sim, and name two limits: static scenes, and exposure variation inherited from the training captures that causes artifacts in the Gaussians.
- **WorldGen** (Wang et al., published, CVPR 2026, [arXiv:2511.16825](https://arxiv.org/abs/2511.16825)) goes from text to a traversable mesh world. A procedural blockout gives a navigation mesh; image-to-3D generation is conditioned on it so walkable regions stay walkable. Limits per the authors: bounded, single-story scenes.
- **REST3D** (Ma et al., accepted, SIGGRAPH Asia 2026, [arXiv:2605.30338](https://arxiv.org/abs/2605.30338)) turns one image into a physically stable scene by building a tree of support relations and optimizing under physics constraints; rigid objects only.
- **BulletTime** (Wang et al., published, CVPR 2026, [arXiv:2512.05076](https://arxiv.org/abs/2512.05076)) separates world time from camera pose, so dynamics can be frozen or replayed while the camera moves. **AEON** (Zhang et al., accepted, NeurIPS 2026, [arXiv:2610.28631](https://arxiv.org/abs/2610.28631)) decodes a video latent directly into 4D Gaussians.
- **Scaling Sim-to-Real VLA Reinforcement Learning with Generative 3D Worlds** (Choi et al., accepted, CoRL 2026, [arXiv:2603.18532](https://arxiv.org/abs/2603.18532)) is the usefulness test. A policy is fine-tuned with RL across 100 generated scenes; the authors report real-world success rising from 21.7% to 75%, for pick-and-place only.

**Connection.** Graphics knowledge transfers most directly here: navigation meshes, collision proxies, interpenetration resolution, PBR materials. But the scenes are validated by rendering and stability metrics, not by what an agent learns in them (idea 10).

### 3.4 Latent and JEPA-style world models

**What changed.** Post 5 presented the JEPA line as a position with a few systems. In 2026 it got stable training, identifiability theory and real-robot hierarchy, and a set of careful papers showing that **good prediction does not imply good planning**.

The training objective of a latent world model is short enough to write in one line. With encoder $E$, predictor $P$ and a regularizer $R$ that prevents collapse:

$$
\mathcal{L} = \sum_{k=1}^{H} \big\lVert P\big(\hat z_{t+k-1}, a_{t+k-1}\big) - E(x_{t+k}) \big\rVert^2 + \lambda\, R\big(E(x)\big),
\qquad \hat z_t = E(x_t).
$$

Planning then searches for actions whose predicted latent ends close to a goal latent, $\min\_{a\_{1:H}} \lVert \hat z\_{t+H} - E(x\_g) \rVert$. The loss asks only that predictions be close to encodings. The planner additionally assumes that **Euclidean distance in the latent space reflects how many actions separate two states**, and nothing in the loss enforces that.

- **LeWorldModel** (Maes et al., preprint, March 2026, [arXiv:2603.19312](https://arxiv.org/abs/2603.19312); NeurIPS 2026 unconfirmed) uses $H = 1$ and SIGReg for $R$ (post 5's update): two loss terms, no EMA teacher, about 15M parameters. **When Does LeJEPA Learn a World Model?** (Klindt et al., accepted, NeurIPS 2026, [arXiv:2605.26379](https://arxiv.org/abs/2605.26379)) proves that this objective linearly recovers the true latent variables under stationary additive-noise dynamics, at the population optimum.
- **Hierarchical Planning with Latent World Models** (Zhang et al., accepted, CoRL 2026, [arXiv:2604.03208](https://arxiv.org/abs/2604.03208)) trains predictors at several time scales in one latent space; the slow model's predictions become subgoals for the fast one. The authors report 70% success on real pick-and-place from one goal image against 0% for single-level planning.
- **RC-aux** (Li et al., accepted, NeurIPS 2026, [arXiv:2605.07278](https://arxiv.org/abs/2605.07278)) names the gap in its title, "predictive but not plannable", and adds reachability supervision.
- **DRILL** (Kang et al., accepted, NeurIPS 2026, [arXiv:2610.30814](https://arxiv.org/abs/2610.30814)) changes the target itself: train the world model for the return of the policy improved inside it. The authors report better policies from a model with 17% higher next-frame error.
- **The Surprising Difficulty of Search in Model-Based RL** (Chang et al., published, ICML 2026, [arXiv:2601.21306](https://arxiv.org/abs/2601.21306)) reports that search can hurt even with a perfect dynamics model, because value functions overestimate on states that search visits.

**Connection.** This is post 1's Dreamer-versus-MuZero contrast (reconstruct, or predict only what matters) replayed with larger models: DRILL weights prediction errors by policy visitation and advantage, which is MuZero's value-equivalence idea applied to a video model.

### 3.5 Robot learning: world action models, imagination, data engines

**What changed.** Post 1's update had two preprints on world action models (WAMs). There is now a family at ICLR, RSS, NeurIPS and CoRL, and a dispute about how much video to generate at test time.

- **Cosmos Policy** (Kim et al., published, ICLR 2026, [arXiv:2601.16163](https://arxiv.org/abs/2601.16163)) encodes actions, future states and values as extra latent frames of a pretrained video model and plans by best-of-N. The authors report about 5 s per action chunk when planning.
- **mimic-video** (Pai et al., published, RSS 2026, [arXiv:2512.15692](https://arxiv.org/abs/2512.15692)) denoises the video only part of the way and decodes actions from the hidden states.
- **Fast-WAM** (Yuan et al., preprint, March 2026, [arXiv:2603.16666](https://arxiv.org/abs/2603.16666); NeurIPS 2026 unconfirmed) keeps video as a training signal and skips generation at test time; the authors report 190 ms latency and that removing video co-training hurts far more than removing test-time imagination. **TAPESTRY** (Collins et al., accepted, CoRL 2026, [arXiv:2610.36823](https://arxiv.org/abs/2610.36823)) reports 84 ms per chunk with a single denoising step.
- **RISE** (Yang et al., published, RSS 2026, [arXiv:2602.11075](https://arxiv.org/abs/2602.11075)) does on-policy RL for a vision-language-action model entirely in imagination, with a dynamics model and a separate progress-value model.
- **Interactive World Simulator** (Wang et al., published, RSS 2026, [arXiv:2603.08546](https://arxiv.org/abs/2603.08546)) lets a person teleoperate *inside* the learned model. The authors report that imitation policies trained on this data match policies trained on the same amount of real data, with one model per task at 128x128.
- **SuperMimic** (Liao et al., accepted, CoRL 2026 oral, [arXiv:2610.28480](https://arxiv.org/abs/2610.28480)) fits one differentiable neural model of humanoid dynamics from simulator logs and trains the tracking policy through it; the authors report matching a tracker trained for 7 days on 128 GPUs in 3 hours on one GPU.
- **Action Influence Maximization** (Bateman et al., accepted, CoRL 2026, [arXiv:2610.27387](https://arxiv.org/abs/2610.27387)) explains why video models trained on demonstrations ignore actions: the expert's action is predictable from the state, so the data cannot teach what other actions would do. It proves that a dataset's action influence upper-bounds that of any model trained on it.

<!-- FIGURE PLACEHOLDER: expected file 06-wam-latency.svg (how much video is generated at test time vs reported latency) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-wam-latency.svg" width="85%" caption="World action models ordered by how much future video they generate at test time (none, latent subgoals, partial denoising, full video) against the latency each paper reports (log scale). The values come from different robots, chunk lengths and GPUs, so read only the order of magnitude: full imagine-then-act is in seconds, video-free inference is around 0.1-0.4 s." %}

**Connection.** The dispute in the figure is post 1's trade-off: imagine at decision time (PlaNet, MuZero) or use the model only for training (Dreamer). **AVIC** (Yu et al., accepted, NeurIPS 2026, [arXiv:2602.08236](https://arxiv.org/abs/2602.08236)) decides per query whether to imagine and reports that indiscriminate imagination can lower accuracy. For the policies themselves, see [embodied-AI post 5]({{ '/blog/2026/embodied-ai-05-vision-language-action-models/' | relative_url }}).

### 3.6 Driving

**What changed.** Driving models predict structure before pixels, and their benchmarks are the most mature.

- **WorldLens** (Liang et al., published, CVPR 2026 oral, [arXiv:2512.10958](https://arxiv.org/abs/2512.10958)) scores driving world models on generation, reconstruction, action following, downstream tasks and human preference (24 dimensions). The authors find that no model is good on all axes.
- **GenieDrive** (Yang et al., published, CVPR 2026, [arXiv:2512.12751](https://arxiv.org/abs/2512.12751)) forecasts 4D occupancy under the controls first and renders video from it.
- **DreamStream** (Leng et al., accepted, CoRL 2026, [arXiv:2609.26792](https://arxiv.org/abs/2609.26792)) pairs a traffic simulator with a distilled video model and proposes FD-$\pi$, a Fréchet distance over the scene features of public driving policies, because FID misranks simulators.
- **UNIVERSE** (Liu et al., accepted, NeurIPS 2026, [arXiv:2607.05133](https://arxiv.org/abs/2607.05133)) is the driving version of the Fast-WAM question: the authors report trajectory-only inference 4.3x faster than coupled video-action rollout at comparable accuracy.

**Connection.** FD-$\pi$ deserves attention outside driving: it measures a simulator in the features a policy decides on, the right question for any evaluator of section 3.8. No such metric exists yet for manipulation.

### 3.7 Physics and causal faithfulness

**What changed.** Two strategies now coexist: put a solver in the loop, or use a second model as a critic.

- **Physical Simulator In-the-Loop Video Generation** (Foo et al., published, CVPR 2026, [arXiv:2603.06408](https://arxiv.org/abs/2603.06408)) reconstructs the scene from a draft video, simulates it with the material point method, and regenerates the video along the simulated trajectories.
- **WMReward** (Yuan et al., published, CVPR 2026, [arXiv:2601.10553](https://arxiv.org/abs/2601.10553)) uses V-JEPA 2's prediction "surprise" as a reward for best-of-N selection and guidance of an unchanged generator. The authors note that the critic's understanding of weight and friction is limited.
- **PhysCoRe** (Yin et al., accepted, CoRL 2026, [arXiv:2607.20653](https://arxiv.org/abs/2607.20653)) uses a differentiable simulator as the backbone and learns only a residual, for elastic and elastoplastic objects.
- **Interpreting Physics in Video World Models** (Joseph et al., published, ICML 2026, [arXiv:2602.07050](https://arxiv.org/abs/2602.07050)) looks inside video encoders and reports that motion direction is a high-dimensional population code, not a compact variable.

**Connection.** These are the simulators of [graphics post 7]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }}) used as constraints or referees. Measurement is the weak side: **PhyProbe** (Ku et al., accepted, NeurIPS 2026, [arXiv:2609.38377](https://arxiv.org/abs/2609.38377)) states that no benchmark varies physical consistency while holding visual quality fixed (idea 3).

### 3.8 Evaluation

**What changed.** Post 5 split evaluation into five questions and noted that usefulness had two benchmarks. In 2026 the field tested function, world state and calibration, and **most findings are negative**.

- **World-in-World** (Zhang et al., published, ICLR 2026 oral, [arXiv:2510.18135](https://arxiv.org/abs/2510.18135)) puts world models behind one action API in a closed loop. Its three findings, per the authors: visual quality does not guarantee task success; more post-training data on actions helps more than a better video backbone; more planning compute helps.
- **The Flip Test** (Luo et al., preprint, November 2026, [arXiv:2611.19822](https://arxiv.org/abs/2611.19822)) shows a model two nearly identical frames whose futures differ, such as a box just before and just past a table edge. The best of 11 models scores 18.3% pair accuracy, below the 25% of guessing, according to the authors.
- **CaliBench** (Sadeghi et al., published, TMLR 2026, [arXiv:2608.16829](https://arxiv.org/abs/2608.16829)) asks whether sampled futures have the right *frequencies* in scenes with closed-form answers (Galton boards, dice). The authors report that most scene-model pairs are significantly miscalibrated.
- **ICAT** (Lai et al., accepted, NeurIPS 2026, [arXiv:2604.16405](https://arxiv.org/abs/2604.16405)) tests whether video generators show the documented consequences of risky actions; the strongest system reaches 23.5% under best-of-eight.
- **Persistence Floors** (Surazhsky et al., preprint, November 2026, [arXiv:2611.39709](https://arxiv.org/abs/2611.39709)) reports that copying the last frame clears a common threshold in 28 of 38 tested cells for latent world models.

The most consequential dispute is about **world models as policy evaluators**. The standard evidence is a correlation between success rates in the model and on the robot.

<!-- FIGURE PLACEHOLDER: expected file 06-evaluator-trust.svg (reported agreement of world-model policy evaluators, by setup) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-evaluator-trust.svg" width="88%" caption="Agreement between policy success in a simulator or world model and on the real robot, as each paper reports it. Filled markers are single-lab or single-platform studies run by the model's authors; hollow markers are independent studies on diverse scenes. The values use different policies, tasks and statistics and are not comparable point by point. The pattern to see: the high correlations are all in-lab, and the two independent studies report misranking or little statistical value." %}

In-lab studies report high agreement: $r = 0.78$ for **WorldGym** (Quevedo et al., published, ICLR 2026, [arXiv:2506.00613](https://arxiv.org/abs/2506.00613)), about 0.9 for **dWorldEval** (Li et al., published, ICML 2026, [arXiv:2604.22152](https://arxiv.org/abs/2604.22152)), 0.995 for **DreamDojo** (Gao et al., published, ICML 2026, [arXiv:2602.06949](https://arxiv.org/abs/2602.06949)), whose authors add that simulated success is often higher than real. Two independent studies disagree. **PolaRiS** (Jain et al., published, RSS 2026, [arXiv:2512.16881](https://arxiv.org/abs/2512.16881)) reaches $r = 0.83$ with Gaussian-splat reconstructions inside a physics simulator and reports that an open video world model misranks the same policies. **AnyRank** (Badithela et al., accepted, CoRL 2026, [arXiv:2610.14603](https://arxiv.org/abs/2610.14603)) treats rollouts as a prior for sequential hardware testing and reports that a world model whose ranking correlates at $r = 0.89$ changed the number of required hardware trials only slightly (204 against 195).

How can $r = 0.89$ be worth so little? A toy calculation shows one way. Suppose success depends on policy skill and task difficulty, and compare a world model with an evaluator that never sees the policy at all.

```python
import numpy as np

rng = np.random.default_rng(0)
P, T, N = 6, 10, 50                               # policies, tasks, episodes per cell
skill = np.linspace(-1.0, 1.0, P)[:, None]        # policy quality
diff = rng.normal(0.0, 1.5, size=(1, T))          # task difficulty
sigmoid = lambda x: 1 / (1 + np.exp(-x))
real = rng.binomial(N, sigmoid(skill - diff)) / N               # success rates on the "robot"

# evaluator A: a world model that reacts to the policy, but is optimistic and less sensitive
wm = rng.binomial(N, sigmoid(0.6 * skill - diff + 0.5)) / N
# evaluator 0: sees only the task (first frame + instruction), never the policy's actions
null = np.repeat(rng.binomial(N, sigmoid(-diff)) / N, P, axis=0)

def r(a, b):
    return np.corrcoef(a.ravel(), b.ravel())[0, 1]

def centre(a):                                    # remove the task effect: centre each column
    return a - a.mean(axis=0, keepdims=True)

r_wm, r_null = r(wm, real), r(null, real)
print(f"aggregate r: world model {r_wm:.2f}, action-blind null {r_null:.2f}")
print(f"lift over the null: {(r_wm - r_null) / (1 - r_null):.2f}")
print(f"r within tasks (task means removed): world model {r(centre(wm), centre(real)):.2f}")
```

```
aggregate r: world model 0.90, action-blind null 0.78
lift over the null: 0.55
r within tasks (task means removed): world model 0.75
```

In this toy, an evaluator that ignores the policy reaches $r = 0.78$, because most of the variance across the 60 cells is task difficulty. The toy says nothing about any particular paper; it says that an aggregate correlation needs a null model next to it (idea 4).

### 3.9 Efficiency, distillation and tokenizers

**What changed.** Real-time generation is now reported by at least ten systems in this survey, and the papers in this direction study its side effects.

- **Self Forcing** (Huang et al., published, NeurIPS 2025 spotlight, [arXiv:2506.08009](https://arxiv.org/abs/2506.08009)), which post 2 covered as a preprint, is the base recipe: train the causal few-step model on its own rollouts with a distribution-matching loss.
- **BAgger** (Po et al., published, CVPR 2026, [arXiv:2512.12080](https://arxiv.org/abs/2512.12080)) avoids distillation: it rolls the model out, *reverses* the drifted rollouts to get trajectories that lead back to real frames, and trains on those. **Stable Video Infinity** (Li et al., published, ICLR 2026 oral, [arXiv:2510.09212](https://arxiv.org/abs/2510.09212)) recycles the model's own errors into its inputs.
- **Uncertainty DMD** (Duan et al., accepted, SIGGRAPH Asia 2026, [arXiv:2609.11265](https://arxiv.org/abs/2609.11265)) diagnoses a cost: few-step distillation maps different noise to nearly the same first chunk, and the cache propagates that collapse.
- **DeltaTok** (Kerssies et al., published, CVPR 2026, [arXiv:2604.04913](https://arxiv.org/abs/2604.04913)) encodes the *difference* between consecutive frames' features as one token; the authors report a 1,024x token reduction at 512x512.

**Connection.** A world model used for planning under risk must produce the right *spread* of futures, and the speed-up used by every real-time system reduces it (idea 8).

### 3.10 Theory, interpretability and symbolic world models

**What changed.** A small group of papers asks whether a network that predicts well contains a model of the world. Mostly: not necessarily.

- **From Kepler to Newton** (Liu et al., published, ICML 2026, [arXiv:2602.06923](https://arxiv.org/abs/2602.06923)) trains transformers on planetary motion. A force-based model emerges only when the context is restricted to two steps; otherwise the network fits ellipses with high accuracy.
- **Verification of the Implicit World Model in a Generative Model via Adversarial Sequences** (Balogh and Jelasity, published, ICLR 2026, [arXiv:2602.05903](https://arxiv.org/abs/2602.05903)) finds that none of the chess-trained sequence models it tests is sound: each can be led to an illegal move.
- **Human-Level Accuracy, Non-Human Strategies** (Li et al., published, ECCV 2026, [arXiv:2609.22788](https://arxiv.org/abs/2609.22788)) reports that a video encoder matching human accuracy on physical prediction (73.2% against 74.2%) disagrees with humans on 26.4% of items, where humans disagree with each other on 4.8%.
- **Code World Models for General Game Playing** (Lehrach et al., preprint, October 2025, [arXiv:2510.04542](https://arxiv.org/abs/2510.04542); ICLR 2026 unconfirmed) takes the other route: an LLM writes the world model as a Python program, which classical planners then use.

**Connection.** A code world model is a tiny game engine written by a language model: its state is exact by construction, the property the pixel models of section 3.2 lack.

## 4. Cross-cutting trends

### 4.1 Eight trends, each with its counter-evidence

| Trend | Supporting work | What limits it |
| --- | --- | --- |
| T1. Memory became explicit and geometry-grounded | PERSIST, Spatia, OctWorld, Persistent Planar Memory, GIM-World | Mostly static content; errors are written back (AnchorWeave, Spatia) |
| T2. Drift is fought by training on the model's own rollouts and by RL post-training | Self Forcing, BAgger, Stable Video Infinity, WorldCompass | No trusted drift metric to use as reward (WorldCompass) |
| T3. State moves out of the pixels | Matrix-Game 4.0, Cosmos interactive, Lyra 2.0, GenieDrive, PAN 2 | Pose-free pixel memory still competes (Infinite-World, WorldPlay) |
| T4. Video generators became policies | Cosmos Policy, mimic-video, DreamZero, TAPESTRY | Test-time imagination may be unnecessary (Fast-WAM) or harmful (AVIC) |
| T5. World models as evaluators, RL environments and data engines | RISE, Interactive World Simulator, DreamDojo, Veo simulator | Misranking on diverse scenes (PolaRiS, AnyRank) |
| T6. The JEPA line matured | LeWorldModel, its identifiability theory, hierarchical planning | Predictive but not plannable (RC-aux, DRILL, search paper) |
| T7. Evaluation moved from appearance to function, state and calibration | World-in-World, Flip Test, CaliBench, ICAT | Leaderboards are self-reported and topped by best-of-N selection |
| T8. Control interfaces broadened, and controllability was traced to data | ActionParty, Solaris, WorldCanvas, Action Influence Maximization | Expert-only data caps controllability whatever the interface |

Two works in the table were not introduced above: Infinite-World (Wu et al., published, ICML 2026, [arXiv:2602.02393](https://arxiv.org/abs/2602.02393)), a pose-free compressed memory, and DreamZero (section 2.4).

### 4.2 Why drift is a training problem: the rollout error bound

T2 has a one-line explanation. Let the true dynamics be $s\_{k+1} = f(s\_k)$ and the learned model $\hat s\_{k+1} = \hat f(\hat s\_k)$, started from the same state. Assume the model has one-step error at most $\varepsilon$ *on true states* and is $L$-Lipschitz. Then the rollout error $e\_k = \lVert \hat s\_k - s\_k \rVert$ satisfies

$$
e_{k+1} = \big\lVert \hat f(\hat s_k) - \hat f(s_k) + \hat f(s_k) - f(s_k) \big\rVert \le L\, e_k + \varepsilon
\quad\Longrightarrow\quad
e_k \le \varepsilon\, \frac{L^k - 1}{L - 1}.
$$

Teacher forcing minimizes $\varepsilon$ only. It never shows the model its own outputs, so nothing constrains $L$, and for $L > 1$ the bound grows exponentially with the horizon. Training on the model's own rollouts (Self Forcing, BAgger, error recycling) does something different: it teaches $\hat f$ to map slightly wrong states back towards right ones, which is a reduction of $L$ on the states that matter. With $L < 1$ the error saturates at $\varepsilon / (1 - L)$ instead of growing.

<!-- FIGURE PLACEHOLDER: expected file 06-rollout-error.svg (e_k for several L and epsilon, bound and toy rollout) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-rollout-error.svg" width="85%" caption="Rollout error $e\_k$ against the number of autoregressive steps $k$ for the same one-step error $\varepsilon$ and three values of the Lipschitz constant $L$ (log vertical axis). For $L > 1$ the error grows exponentially; for $L = 1$ linearly; for $L < 1$ it levels off at $\varepsilon / (1 - L)$ (dashed). Halving $\varepsilon$ shifts a curve down by a constant; changing $L$ changes its shape. That is why the 2026 drift papers train on rollouts instead of only lowering the one-step loss." %}

Post 2's update ran this comparison as a toy; the bound explains its curves. It also shows what RL post-training adds: a reward on the *whole* rollout can penalize $e\_k$ directly, but only if a metric for it exists. **WorldCompass** (Wang et al., published, ICML 2026, [arXiv:2602.09022](https://arxiv.org/abs/2602.09022)) applies RL post-training to WorldPlay and states the obstacle: no reliable metric for visual drift and spatial-memory retention exists, so the reward cannot penalize them (idea 2).

### 4.3 Where the state lives

T3 is the trend a graphics reader should watch most closely. Post 4 drew a line between pixel models and explicit 3D; in 2026 the line became a spectrum.

<!-- FIGURE PLACEHOLDER: expected file 06-state-spectrum.svg (spectrum from pixels-only to engine/simulator-held state) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-state-spectrum.svg" width="95%" caption="Where the world state is kept, from left (only in the pixel context of a video model) to right (in an engine or simulator, with the network used as a renderer). In between: retrieved frames, learned memory tokens, 3D structure built from the model's own frames, and a generated 3D proxy. Each surveyed system is placed once. Moving right buys persistence and exact rules; moving left buys open-ended content that nobody modelled by hand." %}

At the right end, the video model is a neural renderer and the hard questions are engine questions: what proxy to send, at what level of detail, how to keep appearance temporally stable. At the left end, the model has to keep state it cannot see (section 3.2).

## 5. Open problems

Post 5 listed eight open problems. Here is what the year did to each.

| Post 5 problem | Status in December 2026 |
| --- | --- |
| 1. Memory and persistence | Sharper: static revisits improved; **dynamic off-screen state**, **memory built from generated frames**, and **hour-scale horizons** are open and documented by the authors themselves. |
| 2. Physical grounding | Solvers in the loop work for chosen materials. Contact, small objects and deformables are named as failures by at least a dozen robot papers. Physics is not yet measured separately from visual quality. |
| 3. Shared action interface | Now has a data bound: action influence in the dataset caps controllability. |
| 4. Uncertainty | First benchmark (CaliBench) and still no method. Requested as future work by RISE, AnyRank and others. |
| 5. Prediction target | Direct evidence that prediction quality and planning quality separate (RC-aux, DRILL). No agreed decision-aware objective. |
| 6. Evaluation that predicts usefulness | From a gap to a disagreement: in-lab correlations against independent misranking. |
| 7. Efficiency | Largely met for flat-screen streaming. Open for closed-loop robot control and for high-resolution, low-latency display. |
| 8. Multi-agent worlds | First models (ActionParty, Solaris, LingBot-World 2.0), all without shared persistent state. |

<!-- FIGURE PLACEHOLDER: expected file 06-open-problems.svg (open problem x direction matrix) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-open-problems.svg" width="92%" caption="How many surveyed papers name each open problem as a limitation (rows), split by the paper's direction (columns). Darker cells mean more papers. Look for rows that are dark across several columns: dynamic off-screen state and contact-rich physics are admitted by papers from four or more directions, which makes them shared problems and good targets." %}

Several published results disagree outright, and each disagreement is a research opportunity:

1. **Evaluator trust.** High correlation in the lab against misranking on diverse scenes (section 3.8).
2. **Test-time imagination.** It helps (Cosmos Policy, World-in-World), is unnecessary (Fast-WAM, TAPESTRY, UNIVERSE), or sometimes hurts (AVIC).
3. **Explicit or implicit memory.** OctWorld, Spatia and PERSIST against GIM-World, MemLearner and Infinite-World, with AnchorWeave and Lyra 2.0 in between.
4. **Data or architecture for long horizons.** GameVerse and Action Influence Maximization say data; WorldPlay and Infinite-World build mechanisms.
5. **Does prediction imply a world model?** Provable recovery under assumptions against Keplerian shortcuts, unsound chess models and below-chance state reading.

<!-- FIGURE PLACEHOLDER: expected file 06-negative-findings.svg (negative evaluation findings vs their reference levels) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-negative-findings.svg" width="88%" caption="Negative findings of 2026 benchmarks, each bar next to its own reference level (chance, human agreement, or the short-video score). The bars are in different units and from different papers; compare each bar only with its own reference mark. The Flip Test's best model is below chance, and ICAT's strongest system shows the documented consequence of a risky action in under a quarter of cases." %}

## 6. Ten ideas worth pushing

### How these were selected

The ideas were drafted from the open-problem map, reviewed twice against arXiv, and cut from 23 candidates to 10. Three rules shaped the list. Each idea must be **startable by one PhD student on a few GPUs**. Each must state a **hypothesis that can fail**, with thresholds fixed before any model is run. Each must name its **closest prior work**; several candidates were dropped or rebuilt because a 2026 preprint had already done the core experiment, and those cases are mentioned below.

A caveat on novelty: prior work was checked on arXiv only. OpenReview-only submissions and literature outside arXiv were not searched, so run that search before committing to any of these.

The ideas lean towards measurement, deliberately. Section 5 showed that the field's disagreements are about what the numbers mean, and a clean measurement is something a small group can contribute next to large labs. They are ordered from cheapest to most involved.

<!-- FIGURE PLACEHOLDER: expected file 06-ideas-map.svg (ten ideas vs open problems / directions, with novelty-evidence-feasibility-impact scores) -->
{% include blog_figure.liquid path="assets/img/blog/world-models/06-ideas-map.svg" width="95%" caption="The ten ideas (rows) against the open problems they address (columns), with each idea's self-assessed scores for novelty, evidence, feasibility and impact on a 1-5 scale at the right. The scores are the selection panel's judgement, not measurements. Look at the feasibility column: ideas 1-3 are inference-only and score highest; idea 4 has the highest impact and the hardest data requirement." %}

### Idea 1. Geometric floors: how much of a camera-controlled model's score does reprojecting the last frame earn?

**Pitch.** For a static scene, a new view can be produced without any generator: estimate depth once and warp the last frame along the commanded camera path. Run a ladder of such training-free predictors on the same test cases as the learned models and report every benchmark metric as *lift over the floor*, split by how much the scene itself moves.

**Evidence.** Persistence Floors ([arXiv:2611.39709](https://arxiv.org/abs/2611.39709), preprint) showed that copying the last frame clears common thresholds for latent world models, and defined lift as (score - floor) / (ceiling - floor). WorldMark ([arXiv:2604.21686](https://arxiv.org/abs/2604.21686), preprint; post 5) measures action following of interactive models with no training-free row in its table. World-in-World (ICLR 2026) found that visual quality does not predict task success. CodecMem (Zhu et al., preprint, December 2026, [arXiv:2612.04174](https://arxiv.org/abs/2612.04174)) builds a memory on the observation that a motion-compensated warp explains most of a frame.

**Gap and closest work.** No interactive-world-model benchmark lists a depth-warp predictor as a row. WorldScore (ICCV 2025; post 5) ranks 3D generators and video models on one protocol but has no null model. R2M-Bench ([arXiv:2608.27328](https://arxiv.org/abs/2608.27328), preprint) corrects revisit scores with a control from the same rollout, not an external geometric predictor.

**Method.** Floors: F0 copy; F1 rotation-only homography; F2 depth warp with holes left as stretched background; F3 = F2 plus a frozen inpainting model, reported separately because it is itself a generator. The normalized score is

$$
\mathrm{lift} = \frac{s - s_{\mathrm{floor}}}{s_{\mathrm{ref}} - s_{\mathrm{floor}}}.
$$

The toy below shows why the choice of floor matters. A 1D camera pans over a texture; in the dynamic case a blob also moves on its own.

```python
import numpy as np

rng = np.random.default_rng(0)
W, F, v, H = 4096, 64, 2, 8              # world width, frame width, pan (px/frame), horizon (frames)

def make_world(dynamic):
    """A 1D 'scene': smooth static texture plus, optionally, a blob that moves on its own."""
    tex = np.convolve(rng.normal(size=W), np.ones(9) / 9, mode="same")
    tex /= tex.std()
    def frame(t, x0=1000):
        f = tex[x0 + v * t: x0 + v * t + F].copy()
        if dynamic:                      # scene motion that the camera command does not explain
            centre = 20 + 3.0 * t - v * t
            f += 3.0 * np.exp(-0.5 * ((np.arange(F) - centre) / 4.0) ** 2)
        return f
    return frame

def psnr(a, b, peak=6.0):
    return 10 * np.log10(peak ** 2 / np.mean((a - b) ** 2))

def copy_floor(f0, t):                   # F0: repeat the last observed frame
    return f0

def warp_floor(f0, t):                   # F2: shift by the commanded camera motion, stretch into the hole
    out = np.full(F, f0[-1])
    out[: F - v * t] = f0[v * t:]
    return out

def lift(s, s_floor, s_ref):             # share of the floor-to-reference gap that a score closes
    return (s - s_floor) / (s_ref - s_floor)

for dynamic in (False, True):
    c, w = [], []
    for _ in range(200):
        frame = make_world(dynamic)
        f0, ref = frame(0), frame(H)
        c.append(psnr(copy_floor(f0, H), ref))
        w.append(psnr(warp_floor(f0, H), ref))
    c, w = np.mean(c), np.mean(w)
    print(f"dynamic={dynamic}: copy {c:.1f} dB, warp {w:.1f} dB; a model at 22 dB has lift "
          f"{lift(22, c, 35):.2f} over copy and {lift(22, w, 35):.2f} over warp")
```

```
dynamic=False: copy 13.0 dB, warp 22.0 dB; a model at 22 dB has lift 0.41 over copy and -0.00 over warp
dynamic=True: copy 10.9 dB, warp 11.9 dB; a model at 22 dB has lift 0.46 over copy and 0.44 over warp
```

Against the copy floor, a hypothetical model at 22 dB looks equally good in both rows. Against the warp floor it has learned nothing in the static scene and a lot in the dynamic one.

**First experiment (6 weeks, inference only).** Implement the floors on one step-response benchmark, run three or four open interactive models on the same cases, then repeat on one revisit benchmark.

**Metrics and hypothesis.** Lift per metric, horizon (1-10 s) and dynamics half, with bootstrap intervals. Pre-registered claim: on camera-following and revisit metrics up to 5 s, the depth warp reaches at least 70% of the median learned model's normalized score on the low-dynamics half of the cases and under 30% on the high-dynamics half. Falsified if it stays under 40% on the low-dynamics half.

**Risks.** If floors score low everywhere, the result is a short validation note. Benchmark authors may add such rows themselves. **Venue:** NeurIPS 2027 Datasets and Benchmarks; a CVPR or ICCV 2027 workshop first.

### Idea 2. Planted drift: test drift metrics on videos with a known dose of inconsistency

**Pitch.** Before a drift metric is used as an RL reward, test it like an assay. Render camera loops with exact revisits, plant graded inconsistencies between first visit and return, and ask of every published metric: does the score rise with the dose, does it stay quiet on legal changes, and what does a frozen video score?

**Evidence.** WorldCompass (ICML 2026) says no reliable drift metric exists and that optimizing a single reward leads to reward hacking. WorldAlign (He et al., preprint, October 2026, [arXiv:2610.12382](https://arxiv.org/abs/2610.12382)) adds a camera-motion reward that, in the authors' words, "discourages nearly static solutions" of its geometry reward: evidence that a consistency reward can be satisfied by not moving. VGGRPO (An et al., published, ECCV 2026, [arXiv:2603.26599](https://arxiv.org/abs/2603.26599)) already post-trains video models with a geometry reward. BIFE (Zhang et al., published, SIGGRAPH Asia 2026 Technical Communications, [arXiv:2511.22973](https://arxiv.org/abs/2511.22973)) and OmniRoam (Liu et al., published, SIGGRAPH 2026, [arXiv:2603.30045](https://arxiv.org/abs/2603.30045)) each introduce their own consistency measure.

**Gap and closest work.** Nobody has benchmarked the metrics themselves on inputs with known drift. WorldMemBench ([arXiv:2610.19063](https://arxiv.org/abs/2610.19063)), WanderBench ([arXiv:2611.12557](https://arxiv.org/abs/2611.12557)), SceneMemBench ([arXiv:2611.31803](https://arxiv.org/abs/2611.31803)) and Orbia ([arXiv:2610.20693](https://arxiv.org/abs/2610.20693)), all 2026 preprints, rank models. R2M-Bench already normalizes against a temporal baseline and must be included as a competitor.

**Method.** Five drift types (slow exposure or colour shift, geometry warp on revisit, object disappearance, identity swap, texture re-hallucination) at five doses, plus *legal* changes that a metric must not punish, such as an object that moved while unobserved. Then a selection test: generate eight candidates per segment on loops from real multi-view captures with held-out revisit views, pick by each metric, and measure error against the true view.

**First experiment (6 weeks).** 60 rendered loops, three drift types, four published metrics; then best-of-8 selection with one open model on 100 real loops.

**Metrics and hypothesis.** Per metric: rank correlation with dose, minimum detectable dose, false-alarm rate, and the score of frozen and slow-zoom videos. Claim: at least two of five drift types give a flat or non-monotonic dose-response for most metrics, and selecting by a failing metric gives a larger true revisit error than random selection. Falsified if all metrics are monotonic or failing metrics still help.

**Risks.** Planted drift may not look like model drift; a human-rated subset of real rollouts is the guard. **Venue:** CVPR 2027 or SIGGRAPH Asia 2027.

### Idea 3. Cloth does not stretch: one-sided constraints as physics tests without a learned judge

**Pitch.** Woven cloth bends freely, but two marked points on it can never be farther apart than their rest distance. That inequality can be checked from point tracks alone. Build the test with valid and deliberately stretchy simulated controls *rendered identically*, measure how often video models violate it, and then use the same clips to audit learned physics judges.

**Evidence.** PhyProbe (NeurIPS 2026) states that no benchmark varies physical consistency while holding visual quality fixed. WMReward (CVPR 2026) notes its critic's limited grasp of material properties. PhysCoRe (CoRL 2026) and RealSimLoop (Cen et al., published, SIGGRAPH Asia 2026, [arXiv:2609.09828](https://arxiv.org/abs/2609.09828)) both need an explicit differentiable simulator to get deformables right. PhysInOne (Zhou et al., published, CVPR 2026, [arXiv:2604.09415](https://arxiv.org/abs/2604.09415)) exposes gaps in 3D dynamics with simulated ground truth.

**Gap and closest work.** PDI-Bench ([arXiv:2605.15185](https://arxiv.org/abs/2605.15185), preprint) already computes tracking-based rigidity residuals, for rigid structure and without invalid controls. PhysResponse ([arXiv:2611.24419](https://arxiv.org/abs/2611.24419), preprint) recovers gravity and friction of generated rigid-body motion by simulator inversion. Neither tests a one-sided material constraint with quality-matched invalid controls.

**Method.** Scenes with a marked cloth, rest state fronto-parallel in frame 0 so rest lengths are known in pixels. For a tracked pair $(i, j)$ with rest length $\ell\_{ij}$ and image distance $d\_{ij}(t)$, a violation is

$$
d_{ij}(t) > (1 + \tau)\, \kappa\, \ell_{ij},
$$

where $\kappa$ bounds the scale change from motion towards the camera and $\tau$ is a margin set above the tracker's error on real cloth. The test is sound in one direction only: shorter distances are always legal (folds), longer ones never are. The stretchy control is the same scene simulated with a low stretch stiffness, exactly the compliance parameter of the XPBD cloth on this site's home page.

**First experiment (6 weeks, one GPU).** 60 simulated scenes in valid and stretchy variants plus 10 real clips; five or six open image-to-video models; then score the controls with two or three learned judges.

**Metrics and hypothesis.** More than 20% of tracked pairs exceed rest length by over 10% within 3 s for current models, against under 2% for real video; violation correlates weakly with visual quality ($\lvert r \rvert < 0.3$); learned judges separate valid from stretchy controls with AUROC below 0.7.

**Risks.** Tracker failure on generated cloth can mimic stretch, so report tracker-survival curves. One material is narrow; a second constraint (rigid-pair distance) widens it. **Venue:** CVPR 2027, or Eurographics / SCA 2027 for a simulation-centred version.

### Idea 4. What does r = 0.9 mean? Null evaluators and real-trial equivalents for policy evaluation

**Pitch.** Define evaluators that cannot see the policy's actions, measure how much of the published correlation they recover, add episode-level agreement on matched starts, and convert evaluator quality into *the number of real trials one imagined rollout is worth*.

**Evidence.** The numbers of section 3.8: $r$ from 0.78 to 0.995 in the lab (WorldGym, dWorldEval, DreamDojo) against misranking and marginal trial savings on diverse scenes (PolaRiS, AnyRank). Action Influence Maximization (CoRL 2026) shows that models trained on demonstrations can render an expert-like future whatever the action, which is exactly what a null evaluator exploits.

**Gap and closest work.** No paper reports an action-blind baseline, episode-level agreement or a real-trial equivalent for a *video* evaluator. The statistics exist: SureSim (Badithela et al., preprint, October 2025, [arXiv:2510.04354](https://arxiv.org/abs/2510.04354)) combines real and simulated trials for physics simulators. *World Models Need Not Be Right to Rank Policies Right* ([arXiv:2611.01139](https://arxiv.org/abs/2611.01139), NeurIPS 2026 workshop paper) studies ranking with state-based models.

**Method.** Three nulls: a success predictor from first frame and instruction; the world model fed another episode's actions; the world model fed a reference policy's actions. Then the statistics. Let $y$ be the real outcome of an episode and $f$ the evaluator's outcome from the same start. With $n$ paired real trials and $N \gg n$ imagined rollouts, the control-variate estimate of the success rate is

$$
\hat\theta = \bar y_n - c\,\big(\bar f_n - \bar f_N\big),
\qquad
\operatorname{Var}\big(\hat\theta\big) \approx \frac{\sigma_y^2\,(1 - \rho^2)}{n} \quad \text{for the best } c,
$$

where $\rho$ is the *episode-level* correlation between $y$ and $f$. So $n$ real trials with the evaluator are worth $n / (1 - \rho^2)$ without it. An evaluator with $\rho = 0.3$ per episode buys 10% more effective trials, whatever its aggregate $r$ across tasks.

**First experiment (6 weeks, no robot).** Use a simulator as "reality": six policies of graded quality on ten tasks in LIBERO or ManiSkill, one open action-conditioned world model, and the three nulls. In week 1, check whether a public real paired set with matched initial conditions exists.

**Metrics and hypothesis.** (a) Nulls recover more than half of $r^2$ in in-distribution setups; (b) Cohen's kappa on matched starts is below 0.4 where aggregate $r$ exceeds 0.8; (c) one rollout is worth under 0.3 real trials on diverse scenes. If nulls score near zero and paired agreement is high, current practice is vindicated, which is also worth publishing.

**Risks.** Without public paired real data, a simulator-as-reality study weakens the claim about hardware. **Venue:** CoRL or RSS 2027; TMLR.

### Idea 5. How much do actions matter in the data? An offline action-influence audit

**Pitch.** Action Influence Maximization fixed weak controllability by collecting new data online, but most groups can only choose what to train on. Build a cheap offline estimator of per-transition action influence, validate it where the truth is known, map public robot datasets with it, and test whether a subset chosen by influence trains a more controllable world model.

**Evidence.** The dataset bound and the authors' report that 500 actively collected episodes plus 3k demonstrations match 300k expert episodes on controllability in simulation (CoRL 2026). World-in-World (ICLR 2026): web-pretrained generators ignore action controls in unseen environments. CureWM (Xu et al., preprint, October 2026, [arXiv:2610.09134](https://arxiv.org/abs/2610.09134)): on 484 held-out failure counterfactuals, the authors report 80% optimism after fine-tuning on the official data. OPIE (Zhou et al., preprint, November 2026, [arXiv:2611.39268](https://arxiv.org/abs/2611.39268)): world action models move the arm as commanded yet can show the object outcome of a different action.

**Gap and closest work.** Nobody has measured the action influence of existing public corpora or validated an offline estimate against trained-model controllability. *Robot Data Curation with Mutual Information Estimators* (Hejna et al., published, RSS 2025, [arXiv:2502.08623](https://arxiv.org/abs/2502.08623)) uses the same family of estimator to curate data for policies, not world models. DisCo ([arXiv:2606.07967](https://arxiv.org/abs/2606.07967), preprint) attributes poor camera following to entangled camera representations, a competing explanation to control for.

**Method.** On frozen video-encoder features, fit two small next-feature predictors, with and without the action. The influence of a transition is the cross-fitted error gap:

$$
I(s_t, a_t) = \big\lVert g(s_t) - \phi(s_{t+1}) \big\rVert^2 - \big\lVert h(s_t, a_t) - \phi(s_{t+1}) \big\rVert^2 .
$$

Validate on simulated mixtures of expert, noisy-expert and random-play data in known proportions. Then audit two public datasets by scene, task phase (reach, contact, transport) and action dimension, and compare five subsets at equal size and steps: full, random, state-matched random, top-influence, expert-only.

**First experiment (5 weeks, 2-4 GPUs).** Simulated mixtures first; then the audit from precomputed features and the five-subset comparison with a small open model.

**Metrics and hypothesis.** Rank correlation above 0.7 between dataset-level influence and controllability measured independently (recovered end-effector pose), and a top-influence 20% subset that beats the state-matched random subset. Falsified if the correlation is near zero.

**Risks.** Such estimators can reward visually busy transitions; the known-mixture test is the guard. The original authors mention offline filtering themselves, so scoop risk is high. **Venue:** CoRL or RSS 2027.

### Idea 6. How many rooms can it hold? Capacity curves for world-model memory

**Pitch.** Every memory paper is evaluated on revisit sets of one size. Generate procedural multi-room worlds whose information content is known, feed a tour as ground-truth context, and measure recall as the world grows, against a model that never saw the rooms. Capacity can then be stated in rooms, and in bits per memory token.

**Evidence.** GIM-World compresses any history into a fixed number of tokens and is evaluated on one synthetic benchmark. MemLearner's memory grows linearly with generation time, per its authors. OctWorld and Persistent Planar Memory are compared at whatever size they reach. On the perception side, Cambrian-S (Yang et al., preprint, November 2025, [arXiv:2511.04670](https://arxiv.org/abs/2511.04670); ICLR 2026 unconfirmed) reports spatial recall falling from 38.3% on 10-minute videos to 6.0% on 60-minute videos.

**Gap and closest work.** Echo-Memory ([arXiv:2606.09803](https://arxiv.org/abs/2606.09803), preprint; post 3) compares memory *designs* on one backbone at a fixed scene scale, which is why this idea varies the other axis, world size; its released code is the natural test bed. MIST ([arXiv:2610.23542](https://arxiv.org/abs/2610.23542), preprint) shows that many apparent memory failures are execution failures, which motivates giving the tour as ground truth.

**Method.** $K$ rooms joined by corridors, $m$ identifiable objects per room drawn from a vocabulary of size $V$. The tour visits every room once, then returns to probe rooms. If objects are drawn independently, the world holds

$$
B = K\, m \log_2 V \ \text{bits},
$$

and recall accuracy against the prior-only floor converts to bits retained. Sweep $K \in \\{2, 4, 8, 16, 32\\}$ and, where the model allows, the number of memory tokens. Report storage bytes and read tokens per step next to each point.

**First experiment (6 weeks).** The generator with 30 worlds per $K$; one fixed-token memory at two sizes, plus one frame-retrieval and one explicit 3D memory as case studies.

**Metrics and hypothesis.** One pre-registered claim: for a fixed-token memory, recall stays near its ceiling up to a capacity $K^\star$ and then falls towards the floor, and $K^\star$ grows with the number of tokens. Falsified if recall degrades smoothly from $K = 2$ regardless of memory size.

**Risks.** Synthetic indoor worlds are out of distribution for models trained on games, and one model per family confounds family with backbone. **Venue:** CVPR 2027 or SIGGRAPH Asia 2027.

### Idea 7. Seen or imagined? Does any confidence signal predict which parts of a self-built 3D memory are wrong?

**Pitch.** A world model that lifts its own frames into a 3D store writes invented geometry next to observed geometry and then conditions on both. Test, against scans, whether any uncertainty signal ranks the wrong elements first: an expensive one (disagreement among sampled completions) against two free ones (distance from the observed frustum, the reconstructor's own confidence).

**Evidence.** AnchorWeave and Spatia (section 3.2) both describe errors being written into memory. Lyra 2.0 uses geometry for retrieval routing only because fused geometry is unreliable. *Schrödinger's Navigator* (He et al., accepted, CoRL 2026, [arXiv:2512.21201](https://arxiv.org/abs/2512.21201)) plans over an ensemble of imagined 3D futures and names calibrated imagination as future work. CaliBench shows that sample diversity of video models is not a calibrated distribution, so sample disagreement must be tested, not assumed.

**Gap and closest work.** World-delta ([arXiv:2611.25802](https://arxiv.org/abs/2611.25802), preprint, November 2026) already separates observation-supported content from provisional hypotheses in incremental 3D scene generation, so that split is taken. Its abstract reports no calibration test against scans, and it integrates new real images, not a video model's own frames. FoundationCov ([arXiv:2611.39478](https://arxiv.org/abs/2611.39478), preprint) adds covariances to feed-forward geometry models: a candidate free signal.

**Method.** Tag every memory element as observed, generated, or generated-and-confirmed. On scanned indoor scenes, give a generate-then-lift pipeline a few real views, sample $K = 8$ completions along a fixed path, lift them with one feed-forward reconstructor, and compare with the scan. Rank elements by each signal and draw **sparsification curves**: remove the most uncertain fraction and plot the remaining error. Error is counted only where the input views or later views determine the geometry, so a plausible but different completion of a never-seen region is not scored as wrong.

**First experiment (6 weeks).** 50 scanned scenes and the three signals; only if one wins, a write gate on 100 closed loops.

**Metrics and hypothesis.** Area under the sparsification curve. Claim: sample disagreement plus reprojection consistency beats both free signals. A tie is a useful result too, because it removes the $K$-fold compute.

**Risks.** The tie is fairly likely. Open code for explicit-memory models may be incomplete. **Venue:** 3DV 2028, CVPR or ICCV 2027.

### Idea 8. Do the odds move when the scene does? Conditional calibration under guidance and selection

**Pitch.** Render parametric scenes whose outcome probability is a known function of a *visible* parameter (the tilt of a Galton board, the position of a block near an edge). Measure whether a model's outcome frequencies follow that function, and what classifier-free guidance and best-of-N selection do to them.

**Evidence.** CaliBench tested marginal outcome frequencies of image-to-video systems. Uncertainty DMD documents diversity collapse in few-step students. DeltaTok's authors note that best-of-many training has no distributional objective. Best-of-N selection with WMReward is already standard in physics leaderboard entries. Self Forcing makes the teacher-student ladder reproducible on open weights.

**Gap and closest work.** *What One Sample Cannot See* ([arXiv:2611.25632](https://arxiv.org/abs/2611.25632), preprint, November 2026) already shows that fewer denoising steps reduce variation among futures and can raise physics scores. That pre-empts the step-count question, so this idea is built on what remains unmeasured: calibration *conditional* on a scene parameter, and the guidance and selection stages.

**Method.** For parameter $\theta$, the simulator gives a reference outcome probability $p\_{\mathrm{ref}}(\theta)$ from $10^4$ runs; the model gives $p\_{\mathrm{model}}(\theta)$ from 200 samples. Two scores:

$$
\mathrm{TV}(\theta) = \tfrac12 \sum_{o} \big\lvert p_{\mathrm{model}}(o \mid \theta) - p_{\mathrm{ref}}(o \mid \theta) \big\rvert,
\qquad
\text{slope ratio} = \frac{\partial p_{\mathrm{model}} / \partial \theta}{\partial p_{\mathrm{ref}} / \partial \theta}.
$$

A model can have small total variation on average and a slope ratio near zero: the right overall mix of outcomes, unchanged when the scene changes. Unreadable samples count as their own outcome class, so a pipeline stage cannot look calibrated by failing to render.

**First experiment (4 weeks, 2-4 GPUs).** Four scenes; one open teacher-student pair; three guidance scales; about 5,000 short clips.

**Metrics and hypothesis.** The conditional slope is under half the reference slope even where marginals look calibrated; total variation grows with guidance scale and again under selection by a physics critic.

**Risks.** Models may fail to render the scenes at all, which confounds calibration with competence; a small filmed control set helps. **Venue:** NeurIPS 2027 Datasets and Benchmarks or TMLR.

### Idea 9. Baked light is stale light: a radiometric decomposition of inconsistency in generated walkthroughs

**Pitch.** When a generated walkthrough is lifted to 3D, photometric inconsistency between frames becomes floaters and seams. Measure, on scanned geometry, how much of the per-surface-point colour variance is explained by camera-like effects (per-frame gain and white balance), by spatially varying tone and by view dependence, and test whether removing the first two before the lift improves held-out views.

**Evidence.** Lyra 2.0's authors state that the video model reproduces the exposure variation of its training captures and that this causes artifacts in the Gaussians. WorldExplorer (Schneider et al., published, SIGGRAPH Asia 2025, [arXiv:2506.01799](https://arxiv.org/abs/2506.01799)) reports flicker leading to floaters. OmniX (Huang et al., published, ECCV 2026, [arXiv:2510.26800](https://arxiv.org/abs/2510.26800)) predicts PBR materials for panoramic scenes, with weak metallic prediction. DAGS (published, SIGGRAPH Asia 2026 Technical Communications, [arXiv:2610.02567](https://arxiv.org/abs/2610.02567)) reports residual specular flicker in generative rendering.

**Gap and closest work.** WildAnySplat (Shaw et al., published, SIGGRAPH Asia 2026, [arXiv:2611.31023](https://arxiv.org/abs/2611.31023)) makes feed-forward splatting robust to illumination and ISP variation in *real* photos, inside the reconstructor. Nobody has measured how large the inconsistency of *generated* video is against real captures, or what part is correctable.

**Method.** Condition open camera-controlled models on a real first frame from a scanned scene, generate along a recorded path, register frames to the scan, and collect colour samples $c\_{p,f}$ per surface point $p$ and frame $f$. Fit a hierarchy:

$$
c_{p,f} \approx G_f\, a_p \;\;\to\;\; G_f(u_{p,f})\, a_p \;\;\to\;\; G_f(u_{p,f})\, a_p(\omega_{p,f}),
$$

that is, a per-frame $3 \times 3$ gain and white balance $G\_f$, then a spatially varying version over image position $u$ (a bilateral grid), then view-dependent appearance over direction $\omega$. Report the variance explained at each level and the residual, with a real-capture control at matched exposure behaviour.

**First experiment (5 weeks, inference only).** 40 scanned scenes, two or three open models; then the correction before one feed-forward Gaussian reconstructor.

**Metrics and hypothesis.** Colour variance at registered points is at least twice that of matched real captures; per-frame correction removes more than half of the excess; correcting before the lift gains at least 0.5 dB of held-out PSNR.

**Risks.** Registration succeeds only on geometrically stable rollouts (survivorship bias, to be reported). A robust reconstructor may already absorb the variation; the measurement would still stand. **Venue:** SIGGRAPH Asia 2027 or Eurographics 2028.

### Idea 10. Which defects of generated 3D scenes hurt robot learning?

**Pitch.** Generated scenes are judged by rendering quality and stability checks, but in embodied AI their purpose is to train policies. Measure what defects open generators actually produce, then inject those defects at calibrated doses into clean interactive scenes and measure policy transfer.

**Evidence.** The CoRL 2026 study of section 3.3 (21.7% to 75% real success, pick-and-place only). REST3D and S4R (Dou et al., published, ACM TOG 45(6), [arXiv:2609.20524](https://arxiv.org/abs/2609.20524)) repair stability and interpenetration and validate by physical-validity metrics, not by policy outcomes. PolaRiS reaches $r = 0.83$ with simple system identification, so some defects are tolerable. WorldGen's worlds are static.

**Gap and closest work.** YUBI-Real2Sim ([arXiv:2610.17521](https://arxiv.org/abs/2610.17521), preprint) measures how splat artifacts affect policy *evaluation*; its authors state that the results do not yet give a general scene-acceptance rule. It covers visual artifacts of reconstructions, not physics defects of generated scenes, and not training value.

**Method.** Step 1, statistics: run two or three open scene generators on a fixed prompt set and measure collision-mesh error, scale error, friction and mass error, the fraction of articulated parts fused rigid, and texture and lighting error. Step 2, injection: apply each defect at four magnitudes spanning the measured range to clean hand-authored scenes, singly and in pairs. Step 3: train policies in the defective copies with standard visual randomization and evaluate in the clean scenes and in a second simulator with a different physics engine ([embodied-AI post 3]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})).

**First experiment (6 weeks).** Defect statistics on 50 scenes; three skills, five defects, four doses plus three pairs: about 70 short training runs on a GPU-parallel simulator.

**Metrics and hypothesis.** At the measured median dose, at least one geometry or physics defect costs more than 10 points of transfer success while appearance defects cost under 3; at least one pair of defects is worse than the sum of its parts; a fitted defect score ranks 30 held-out generated scenes by training value better than rendering metrics.

**Risks.** "Physics matters more than appearance under randomization" is close to sim-to-real folklore, so the measured doses and interactions carry the novelty. Sim-to-sim transfer may not reflect hardware. **Venue:** SIGGRAPH Asia 2027 or CoRL 2027.

### What was left out

Thirteen candidates were not selected. The instructive ones were pre-empted: a shared-backbone comparison of memory designs (Echo-Memory), the effect of denoising steps on outcome diversity (*What One Sample Cannot See*), and several write-policy ideas for dynamic memory that 2026 preprints already occupy. The lesson: **a clean idea that needs only inference has a half-life of a few months**. Check arXiv the week you start.

## 7. How to start

**A reading order** for someone who has finished posts 1-5:

1. *Evaluation.* World-in-World, then the Flip Test and CaliBench: what "good" does not mean.
2. *Memory.* Spatia or OctWorld (explicit), MemLearner (learned read-out), ReMind (dynamic), then AnchorWeave for the counter-argument.
3. *The JEPA line.* LeWorldModel, hierarchical planning, then RC-aux and DRILL for the prediction-planning gap.
4. *Robots.* Cosmos Policy with Fast-WAM; Action Influence Maximization; PolaRiS with AnyRank.
5. *Graphics-facing.* Lyra 2.0, WorldGen, Matrix-Game 4.0, and the CoRL 2026 paper on generated 3D worlds for RL.

**Resources.**

- Proceedings to browse by keyword "world model": [ICML 2026 (PMLR 306)](https://proceedings.mlr.press/v306/), [CVPR 2026 open access](https://openaccess.thecvf.com/CVPR2026?day=all), [NeurIPS 2025 proceedings](https://proceedings.neurips.cc/paper_files/paper/2025), [RSS proceedings](https://www.roboticsproceedings.org/).
- The arXiv API ([export.arxiv.org](https://export.arxiv.org/api/query?search_query=all:%22world+model%22&max_results=5)) returns titles, authors and the comment field where authors state acceptance. The statuses in this post were built from it.
- This blog's reading list for the series, `docs/reading-lists/world-models.md` in the site repository.

**Try it.** The XPBD cloth demo on this site's home page ([Interactive Lab]({{ '/' | relative_url }}#lab)) is the valid-versus-stretchy control of idea 3: a stiff cloth keeps marked distances at or below their rest length, a compliant one does not. The Gaussian World demo next to it is a small explicit world of the kind idea 9 lifts walkthroughs into.

## Representative papers

| Paper | Venue | Year | Link | Why it matters |
| --- | --- | --- | --- | --- |
| World-in-World: World Models in a Closed-Loop World (Zhang et al.) | ICLR (oral) | 2026 | [arXiv:2510.18135](https://arxiv.org/abs/2510.18135) | Task success, not visual quality, as the score |
| Self Forcing: Bridging the Train-Test Gap in Autoregressive Video Diffusion (Huang et al.) | NeurIPS (spotlight) | 2025 | [arXiv:2506.08009](https://arxiv.org/abs/2506.08009) | The base recipe of real-time causal video models |
| WorldPlay: Towards Long-Term Geometric Consistency for Real-Time Interactive World Modeling (Sun et al.) | ICML | 2026 | [arXiv:2512.14614](https://arxiv.org/abs/2512.14614) | Real-time interactive generation with rebuilt context memory |
| Beyond Pixel Histories: World Models with Persistent 3D State (Garcin et al.) | ICML | 2026 | [arXiv:2603.03482](https://arxiv.org/abs/2603.03482) | Latent 3D scene as the state of the world model |
| WorldCompass: Reinforcement Learning for Long-Horizon World Models (Wang et al.) | ICML | 2026 | [arXiv:2602.09022](https://arxiv.org/abs/2602.09022) | RL post-training; states that no drift metric exists |
| Spatia: Video Generation with Updatable Spatial Memory (Zhao et al.) | CVPR | 2026 | [arXiv:2512.15716](https://arxiv.org/abs/2512.15716) | Point-cloud memory updated by SLAM on generated frames |
| OctWorld: Long-Range World-Consistent Video Generation with Octree-Based 3D Mapping (Lv et al.) | ECCV | 2026 | [arXiv:2609.03919](https://arxiv.org/abs/2609.03919) | Adaptive octree TSDF memory |
| AnchorWeave: World-Consistent Video Generation with Retrieved Local Spatial Memories (Wang et al.) | ECCV | 2026 | [arXiv:2602.14941](https://arxiv.org/abs/2602.14941) | Local memories instead of one fused reconstruction |
| MemLearner: Learning to Query Context memory for Video World Models (Yu et al.) | ECCV | 2026 | [arXiv:2606.31734](https://arxiv.org/abs/2606.31734) | Learned memory read-out |
| Teaching Video Generators to Remember (ReMind, Xu et al.) | NeurIPS (accepted) | 2026 | [arXiv:2605.25333](https://arxiv.org/abs/2605.25333) | Dynamic state that evolves out of sight |
| Lyra 2.0: Explorable Generative 3D Worlds (Shen et al.) | SIGGRAPH Asia (accepted) | 2026 | [arXiv:2604.13036](https://arxiv.org/abs/2604.13036) | Long walkthroughs lifted to 3D; geometry for routing only |
| WorldGen: From Text to Traversable and Interactive 3D Worlds (Wang et al.) | CVPR | 2026 | [arXiv:2511.16825](https://arxiv.org/abs/2511.16825) | Navmesh-conditioned, engine-ready scene generation |
| Scaling Sim-to-Real VLA Reinforcement Learning with Generative 3D Worlds (Choi et al.) | CoRL (accepted) | 2026 | [arXiv:2603.18532](https://arxiv.org/abs/2603.18532) | First measured training value of generated 3D worlds |
| LeWorldModel: Stable End-to-End Joint-Embedding Predictive Architecture from Pixels (Maes et al.) | preprint (NeurIPS 2026 unconfirmed) | 2026 | [arXiv:2603.19312](https://arxiv.org/abs/2603.19312) | Two-loss JEPA world model |
| Hierarchical Planning with Latent World Models (Zhang et al.) | CoRL (accepted) | 2026 | [arXiv:2604.03208](https://arxiv.org/abs/2604.03208) | Multi-scale latent planning on a real robot |
| DRILL: Training World Models to Improve Policies, Not Predict Pixels (Kang et al.) | NeurIPS (accepted) | 2026 | [arXiv:2610.30814](https://arxiv.org/abs/2610.30814) | Decision-aware training target |
| The Surprising Difficulty of Search in Model-Based Reinforcement Learning (Chang et al.) | ICML | 2026 | [arXiv:2601.21306](https://arxiv.org/abs/2601.21306) | Search can hurt even with a perfect model |
| Cosmos Policy: Fine-Tuning Video Models for Visuomotor Control and Planning (Kim et al.) | ICLR | 2026 | [arXiv:2601.16163](https://arxiv.org/abs/2601.16163) | A video model as policy, planner and value function |
| Fast-WAM: Do World Action Models Need Test-time Future Imagination? (Yuan et al.) | preprint (NeurIPS 2026 unconfirmed) | 2026 | [arXiv:2603.16666](https://arxiv.org/abs/2603.16666) | Video as training signal only |
| RISE: Self-Improving Robot Policy with Compositional World Model (Yang et al.) | RSS | 2026 | [arXiv:2602.11075](https://arxiv.org/abs/2602.11075) | On-policy RL for a VLA in imagination |
| Interactive World Simulator for Robot Policy Training and Evaluation (Wang et al.) | RSS | 2026 | [arXiv:2603.08546](https://arxiv.org/abs/2603.08546) | Teleoperation inside a learned model |
| Training Controllable World Models via Action Influence Maximization (Bateman et al.) | CoRL (accepted) | 2026 | [arXiv:2610.27387](https://arxiv.org/abs/2610.27387) | Data bound on controllability |
| DreamDojo: A Generalist Robot World Model from Large-Scale Human Videos (Gao et al.) | ICML (spotlight) | 2026 | [arXiv:2602.06949](https://arxiv.org/abs/2602.06949) | Human-video pretraining; in-lab policy evaluation |
| PolaRiS: Scalable Real-to-Sim Evaluations for Generalist Robot Policies (Jain et al.) | RSS | 2026 | [arXiv:2512.16881](https://arxiv.org/abs/2512.16881) | Independent test of evaluators on diverse scenes |
| AnyRank: Reliable Anytime Policy Ranking via Sequential Testing (Badithela et al.) | CoRL (accepted) | 2026 | [arXiv:2610.14603](https://arxiv.org/abs/2610.14603) | Rollouts as a prior, hardware trials as the verdict |
| WorldLens: Full-Spectrum Evaluations of Driving World Models in Real World (Liang et al.) | CVPR (oral) | 2026 | [arXiv:2512.10958](https://arxiv.org/abs/2512.10958) | 24-dimension driving benchmark |
| Inference-time Physics Alignment of Video Generative Models with Latent World Models (WMReward, Yuan et al.) | CVPR | 2026 | [arXiv:2601.10553](https://arxiv.org/abs/2601.10553) | A JEPA as physics critic for pixel generators |
| CaliBench: Are the Stochastic Dynamics of Video World Models Physically Calibrated? (Sadeghi et al.) | TMLR | 2026 | [arXiv:2608.16829](https://arxiv.org/abs/2608.16829) | First calibration test of outcome distributions |
| The Flip Test: Video World Models Fail to Learn the World State (Luo et al.) | preprint | 2026 | [arXiv:2611.19822](https://arxiv.org/abs/2611.19822) | Minimal pairs for world state |
| From Kepler to Newton: Inductive Biases Guide Learned World Models in Transformers (Liu et al.) | ICML | 2026 | [arXiv:2602.06923](https://arxiv.org/abs/2602.06923) | Prediction is necessary, not sufficient |
| Matrix-Game 4.0: Harnessing Video Models for Real-Time Playable Game Worlds (Zhang et al.) | preprint | 2026 | [arXiv:2610.27999](https://arxiv.org/abs/2610.27999) | Engine holds state, video model renders |
| Cosmos 3: Omnimodal World Models for Physical AI (NVIDIA) | preprint | 2026 | [arXiv:2606.02800](https://arxiv.org/abs/2606.02800) | Technical report of the open omnimodal model |

## Exercises

1. **Rollout bound.** Using the bound of section 4.2 with $\varepsilon = 0.01$, compute $e\_k$ at $k = 100$ for $L = 1.05$, $L = 1$ and $L = 0.95$. By what factor must $\varepsilon$ fall for the $L = 1.05$ model to match the $L = 0.95$ model at that horizon?
2. **Null evaluator.** In the code of section 3.8, set the task-difficulty spread to 0.3 instead of 1.5 and rerun. What happens to the null's correlation, and why? Then design a benchmark in which an action-blind evaluator cannot exceed $r = 0.2$.
3. **Real-trial equivalent.** An evaluator has episode-level correlation $\rho = 0.6$ with real outcomes. You can afford 50 hardware trials. How many trials is that worth with the control variate of idea 4? What $\rho$ would double your effective sample size?
4. **Capacity.** A world has $K = 16$ rooms with $m = 4$ objects each from a vocabulary of $V = 64$. How many bits does it hold? If a model recalls 70% of objects correctly and the prior-only floor is 5%, give a rough estimate of the bits retained, and state the assumption you made.

<details markdown="1"><summary>Hints</summary>

1: about 26.1, 1.0 and 0.199; the factor is about 131. 3: $50 / (1 - 0.36) \approx 78$; doubling needs $\rho \approx 0.71$. 4: $B = 16 \cdot 4 \cdot 6 = 384$ bits; treating the lift over the floor, $(0.70 - 0.05)/(1 - 0.05) \approx 0.68$, as the fraction of objects truly stored gives about 263 bits.

</details>

**Next:** this post closes the World Models series for 2026. The robot side of sections 3.5 and 3.8 continues in the [Embodied AI]({{ '/blog/category/embodied-ai/' | relative_url }}) series; monthly follow-ups appear in the [paper digest]({{ '/blog/category/paper-digest/' | relative_url }}).
