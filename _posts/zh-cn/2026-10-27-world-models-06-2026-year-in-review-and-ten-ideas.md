---
layout: post
title: "2026 年的世界模型：一年的顶会研究，以及十个值得推进的想法"
date: 2026-10-27 15:06:00+0900
description: "综述从 NeurIPS 2025 到 SIGGRAPH Asia 2026 的约 200 篇世界模型论文：按十个方向分类并标注确切的发表状态，随后总结八个趋势和开放问题，并提出十个研究想法，各附证据、第一个实验和风险。"
categories: world-models
tags: [world-models, survey, research-ideas, evaluation, memory]
series: world-models
series_order: 6
toc:
  sidebar: left
related_posts: false
---

## 为什么写这一篇

本系列第 1–5 篇从零搭建了这个主题：基于模型的强化学习与 Dreamer（[第 1 篇]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }})）、生成式工具箱（[第 2 篇]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }})）、视频世界模拟器（[第 3 篇]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }})）、显式的 3D 与 4D 世界（[第 4 篇]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})），以及 JEPA、评测与开放问题（[第 5 篇]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})）。每一篇末尾都有一节根据 arXiv 写成的“2025–2026 年进展”，那时大部分工作还是预印本。一个会议周期过去，这些工作已经经过评审、正式发表，其中有几项还遭到了反驳。本文把这一年作为一个整体来读，并提出两个问题：**2025 年 12 月到 2026 年 12 月之间，顶会接收了什么？还有什么值得做？** 后半部分提出十个研究想法，每个都附上启发它的论文，以及与它最接近、可能抢先发表的工作。基础内容不再重复；凡是前文推导过的概念，正文都会给出链接。

## 前置知识

- 本系列第 1–5 篇，尤其是第 3 篇中的几类记忆设计、第 4 篇中显式表示与像素之间的权衡，以及第 5 篇中评测的五个问题和八个开放问题。
- 基础统计：相关系数、置信区间、控制变量（control variate）。
- 对于面向图形学的想法：3D 高斯泼溅（3D Gaussian Splatting，[神经渲染第 4 篇]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})）和基于位置的布料模拟（position-based cloth，[图形学第 7 篇]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})）。

## 1. 论文如何挑选与核实

**时间戳：截至 2026 年 12 月 3 日。** 下文描述的都是这一天的文献状况。

**范围。** 六轮检索分别覆盖了机器学习方向的会议与期刊（两轮：ICLR、ICML、NeurIPS、TMLR）、视觉方向（CVPR、ECCV、WACV、AAAI）、图形学方向（SIGGRAPH、SIGGRAPH Asia、Eurographics、ACM TOG）、机器人方向（RSS、CoRL、ICRA、IROS），以及工业界技术报告和有影响力的预印本。每轮保留约 35 篇论文，共得到 **209 条记录：204 篇世界模型论文，以及作为背景保留的 5 篇图形学论文**。3DV 2026 和 Science Robotics 也检索过，但没有找到处于核心位置的论文；TPAMI 和 IJCV 没有论文入选。

**这些计数不是会议统计。** 它们统计的是本综述覆盖的论文：某个会议有 21 个条目，意味着该会议至少发表了 21 篇被收集者判断为重要的论文。

**状态标注。** 按照本博客的规则，每项工作都带有以下三种标注之一：

- *已发表（会议，年份）*：论文已收入论文集或该会议的开放获取库；
- *已接收（会议，年份）*：作者或会议方声明论文已被接收，但在上述时间戳当天还查不到论文集条目；
- *预印本（arXiv 编号，月份）*：其余所有工作，包括公司的技术报告。

209 条记录中，126 篇已发表，53 篇已接收，30 篇为预印本。

**如何核实。** 标题、作者列表和首次提交日期取自 arXiv API。会议标注在论文集可以访问时取自论文集（ICML 2026 用 PMLR 第 306 卷，NeurIPS 2025 用其论文集，CVPR 2026 和 WACV 2026 用 CVF 开放获取，ACM 和 RSS 论文用 DOI），否则取自作者在 arXiv 上填写的备注（comments）字段。口头报告（oral）和 spotlight 只在作者的 arXiv 备注写明时才提及。有两类核实较弱：

- ECCV 2026、CoRL 2026、ICRA 2026 和 IROS 2026 的标注依据的是作者的 arXiv 备注或终稿（camera-ready）的页脚；对于 ECCV 论文，若给出了 Springer 的 DOI，也以它为依据。ICLR 2026 的标注依据作者的 arXiv 备注、终稿页眉或代码仓库（只要其中写明了会议）；否则依据一个 OpenReview 镜像，并与 DBLP 或 Semantic Scholar 交叉核对；下文点名的每一篇 ICLR 2026 论文，也都出现在该会议的网站或论文集中（通过搜索结果看到）。OpenReview 链接来自作者本人的引用或该镜像，因为 openreview.net 无法访问。若干 SIGGRAPH Asia 2026 论文目前还找不到 DOI（标为*已接收*）。
- 对于 LeWorldModel、Fast-WAM 和 Solaris（NeurIPS 2026），arXiv 上没有写明接收信息；判断依据是 NeurIPS 2026 的会议网站（海报页面和日程，通过搜索结果看到）以及上述 OpenReview 镜像。

**数字。** 每个数字都是作者在其自身设定下报告的结果。除非正文说明它们来自同一项研究，否则不同论文的数字不可相互比较。

## 2. 一年概览

### 2.1 十个方向

每篇论文被归入一个主方向。表格还按会议类型拆分计数（下图给出具体会议）。

| 方向 | 论文数 | 机器学习 | 视觉 | 图形学 | 机器人 | 预印本 |
| --- | --- | --- | --- | --- | --- | --- |
| 交互式（可玩）视频世界模型与控制信号 | 21 | 9 | 4 | 2 | 0 | 6 |
| 记忆、长时程一致性与漂移 | 25 | 10 | 8 | 4 | 0 | 3 |
| 显式 3D/4D 世界生成 | 30 | 4 | 7 | 18 | 0 | 1 |
| 隐空间与 JEPA 式世界模型、基于模型的强化学习、规划 | 24 | 17 | 1 | 0 | 3 | 3 |
| 机器人学习：世界动作模型、想象中的强化学习、数据引擎 | 42 | 10 | 1 | 0 | 27 | 4 |
| 自动驾驶世界模型 | 10 | 4 | 4 | 0 | 1 | 1 |
| 物理与因果保真度 | 12 | 1 | 6 | 2 | 1 | 2 |
| 评测与基准 | 27 | 12 | 3 | 0 | 3 | 9 |
| 效率、蒸馏、tokenizer | 4 | 2 | 1 | 1 | 0 | 0 |
| 理论、可解释性、符号与代码世界模型 | 9 | 7 | 1 | 0 | 0 | 1 |

{% include blog_figure.liquid path="assets/img/blog/world-models/06-year-at-a-glance.svg" localized="true" width="100%" caption="本综述的 204 篇世界模型论文，按会议（行，按学术社区分组）和主方向（列）统计；每篇论文只计一次。右侧的条形把每个会议的论文拆成已发表、已接收（2026 年 12 月 3 日尚未进入论文集）和预印本三部分；最下面两行给出每个方向的总数，以及把以该方向为次方向的论文也计入后的总数。请看深色块：显式 3D/4D 世界集中在图形学会议（30 篇中的 18 篇），机器人学习集中在机器人会议（42 篇中的 27 篇，仅 CoRL 2026 就有 15 篇），隐空间与 JEPA 工作集中在机器学习会议（24 篇中的 17 篇），而评测的预印本最多（27 篇中的 9 篇）。物理只是 12 篇论文的主方向，却涉及 27 篇。作为背景保留的五篇图形学论文不计入。这些是本文覆盖的论文，不是会议统计。" %}

有三点很突出。第一，如图所示，**每个社区只研究自己的那一块**：只读 SIGGRAPH 的图形学研究者把世界模型看成场景生成，只读 CoRL 的机器人研究者看到的则是策略和模拟器。第二，**记忆是各社区共同的课题**：它是机器学习会议上 10 篇、视觉会议上 8 篇、图形学会议上 4 篇论文的主方向。交互式视频（9、4、2 篇）和显式世界（4、7、18 篇）也出现在这三类会议上，但各自偏向一方。第三，**效率不再是头条**：只有 4 篇论文把它作为主要贡献，另有 11 篇把它列为次方向。评测的预印本比例最高（27 篇中的 9 篇），可见测量工具比它们所测量的系统还要新。

### 2.2 会议分布

| 会议 | 覆盖论文数 | 会议 | 覆盖论文数 |
| --- | --- | --- | --- |
| NeurIPS 2025 | 16 | SIGGRAPH Asia 2025 | 5 |
| ICLR 2026 | 18 | Eurographics 2026 | 2 |
| ICML 2026 | 19 | SIGGRAPH 2026 | 7 |
| NeurIPS 2026 | 21 | SIGGRAPH Asia 2026（含 1 篇 Technical Communication） | 13 |
| TMLR 2026 | 2 | RSS 2026 | 10 |
| CVPR 2026（含 1 篇 Findings） | 22 | CoRL 2026 | 21 |
| ECCV 2026 | 12 | ICRA 2026、IROS 2026 | 2 + 2 |
| AAAI 2026、WACV 2026 | 1 + 1 | arXiv 预印本与技术报告 | 30 |

表格统计的是 204 篇世界模型论文。作为背景保留的五篇图形学论文是一篇 SIGGRAPH 2026 论文和四篇 SIGGRAPH Asia 2026 论文（五篇中有三篇发表在 ACM TOG 上）；其中 DAGS 和 S4R 两篇会在想法 9 和想法 10 中再次出现。

### 2.3 时间线

论文出现在 arXiv 上的时间远早于会议。按每篇论文 arXiv 首版的月份计数，论文最多的月份是 2025 年 12 月（22 篇）、2026 年 2 月和 3 月（20 篇和 17 篇）、2026 年 6 月（15 篇），以及 2025 年 10 月和 2026 年 10 月（各 14 篇）。图中按状态堆叠的部分显示了滞后：在 2025 年首次发布的 76 篇论文中，63 篇如今已发表；而 2026 年 4 月以来发布的 79 篇中，有 59 篇已接收但尚未进入论文集，或仍是预印本。只关注论文集的读者，要在其中许多工作出现几个月之后才能看到它们。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-timeline.svg" localized="true" width="100%" caption="本文覆盖的论文中有 arXiv 版本的 203 篇，按其 arXiv 首版（v1）的月份统计。上：按 2026 年 12 月 3 日的状态堆叠。下：同一批论文按主方向统计，格子颜色越深表示论文越多。可以把上半部分当作滞后图来读：2025 年首次发布的 76 篇论文中有 63 篇如今已发表，而 2026 年 4 月以来发布的 79 篇中有 59 篇已接收但尚未进入论文集，或仍是预印本。在下半部分中，机器人学习论文成批出现（2025 年 12 月 5 篇，2026 年 2 月和 3 月分别为 6 篇和 7 篇，6 月 8 篇，10 月 6 篇），而评测论文分散在整个时期。2026 年 12 月的数据不完整。" %}

第二张图挑出十八项标志性工作（都在 2.4 节和第 3 节中讨论），把每一项放在其 arXiv 首版的日期上，并标出它今天的状态。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-landmarks.svg" localized="true" width="100%" caption="这一年的十八项标志性工作，按主方向排列，放在其 arXiv 首版的日期上。标记表示 2026 年 12 月 3 日的状态，文字标注会议；口头报告和 spotlight 只在作者的 arXiv 备注写明时才标出。HWM 是 Hierarchical Planning with Latent World Models，AIM 是 Action Influence Maximization，Veo World Simulator 是 2.4 节中的 Gemini Robotics 报告。请注意日期与会议之间的滞后：ICML 和 RSS 2026 的论文最晚在 2026 年 3 月就已公开，而最新的标志性工作（2026 年 10 月）是 CoRL 接收论文或预印本。" %}

### 2.4 工业界系统与预印本的定位

第 3–5 篇列出了截至 2026 年 11 月初的公司公告（Genie 4、Cosmos 3、Atlas、GAIA-4、Waymo World Model）。如今若干工业界系统发布了技术报告，它们描述了方法，但没有经过同行评审。本表中的所有条目都是**预印本**。

| 系统 | 机构 | arXiv（月份） | 报告描述的内容 |
| --- | --- | --- | --- |
| Cosmos 3 | NVIDIA | [2606.02800](https://arxiv.org/abs/2606.02800)（2026 年 6 月） | 双塔式的 Transformer 混合（mixture of transformers）：一个推理器（输入文本和视觉，输出文本），一个生成视觉、音频和动作的生成器。第 2、3 篇关于架构的内容也引用了这份报告。 |
| Interactive World Simulation with Cosmos | NVIDIA | [2611.06627](https://arxiv.org/abs/2611.06627)（2026 年 11 月） | 一套后训练配方（因果训练、少步蒸馏（few-step distillation）、有状态的流式生成），有两种模式：预测动作的结果，或者渲染由外部模拟器保存的状态。 |
| Evaluating Gemini Robotics Policies in a Veo World Simulator | Google DeepMind | [2512.10675](https://arxiv.org/abs/2512.10675)（2025 年 12 月） | 在机器人动作上后训练的 Veo，用于在常规、分布外和安全场景中评估策略。 |
| SIMA 2 | Google DeepMind | [2512.04797](https://arxiv.org/abs/2512.04797)（2025 年 12 月） | 一个玩游戏的智能体，还会在 Genie 3 生成的世界中训练。 |
| Matrix-Game 4.0 | Skywork AI | [2610.27999](https://arxiv.org/abs/2610.27999)（2026 年 10 月） | 游戏引擎保存状态；视频模型渲染引擎给出的低多边形代理（proxy）。 |
| LingBot-World 2.0 | Robbyant | [2607.07534](https://arxiv.org/abs/2607.07534)（2026 年 7 月） | 时程无上限的交互式世界，支持战斗动作、文本事件和多名玩家。 |
| HY-World 2.0 | 腾讯混元 | [2604.14268](https://arxiv.org/abs/2604.14268)（2026 年 4 月） | 一个“离线”世界模型：全景图、规划的轨迹、视角生成，然后前馈重建为 3D 高斯。 |
| PAN 2 | MBZUAI | [2611.38268](https://arxiv.org/abs/2611.38268)（2026 年 11 月） | 一个 LLM 以结构化文本的形式预测下一个状态；一个隐扩散模型预测与之对应的视频。 |
| Xiaomi Auto World Model 2.0 | 小米 | [2611.01677](https://arxiv.org/abs/2611.01677)（2026 年 11 月） | 流式多视角驾驶模型，把重建出的静态和动态高斯作为上下文回馈给模型。 |
| Dreamer 4、DreamZero | Google DeepMind；NVIDIA | [2509.24527](https://arxiv.org/abs/2509.24527)、[2602.15922](https://arxiv.org/abs/2602.15922) | 已在第 1 篇的进展部分介绍；两者仍是预印本。 |

## 3. 十个方向

每一小节说明 2026 年发生了什么变化，列出最重要的工作及其作者报告的结果，并把该方向与前面的文章以及图形学或 3D 视觉联系起来。

### 3.1 交互式视频世界模型

**发生了什么变化。** 第 3 篇把实时交互式生成描述为 2025 年预印本取得的成果。到 2026 年，它成了已发表的基线，研究转向*能控制什么*（多名玩家、由文本触发的事件），以及状态保存在哪里。

- **WorldPlay**（Sun et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/sun26az.html)、[arXiv:2512.14614](https://arxiv.org/abs/2512.14614)）从过去的帧中重建紧凑的上下文，并让几何上重要的旧帧始终可以访问。作者报告以 24 FPS 流式生成 720p 视频，并指出其局限：约 30 秒的视频，只支持导航动作。
- **ActionParty**（Pondaven et al.，已发表，ECCV 2026，[DOI](https://doi.org/10.1007/978-3-032-37271-0_5)、[arXiv:2604.02330](https://arxiv.org/abs/2604.02330)）着手解决的是*动作绑定*（action binding）问题：哪个动作属于哪个角色。据作者所述，每个主体都有持久的状态 token，使它能在 46 个 Melting Pot 环境中控制最多七名玩家。
- **Solaris**（Savva et al.，已接收，NeurIPS 2026，[arXiv:2602.22208](https://arxiv.org/abs/2602.22208)）在 1264 万帧同步画面上训练了一个多人 Minecraft 模型。作者指出，当玩家离开彼此的视野时，共享的上下文就会丢失。
- **Matrix-Game 4.0**（Zhang et al.，预印本，2026 年 10 月，[arXiv:2610.27999](https://arxiv.org/abs/2610.27999)）是架构上最明确的转折。一个轻量引擎执行规则并保存状态；视频模型只负责渲染。作者报告在一块 RTX 5090 上以 60 FPS 生成 480p 视频，从按键到显示的延迟为 112 ms。

**联系。** Matrix-Game 4.0 相当于一种延迟着色（deferred shading），只是着色 pass 换成了学习模型：引擎产生廉价的几何代理，网络填充外观（[图形引擎第 6 篇]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})）。在数据方面，**GameVerse**（He et al.，已接收，NeurIPS 2026，[arXiv:2610.37257](https://arxiv.org/abs/2610.37257)）认为，连贯性在大约一分钟后崩溃，是因为长的连续训练片段稀缺；它发布了 1,655 小时的游戏录像来检验这一说法。

### 3.2 记忆与长时程一致性

**发生了什么变化。** 第 3 篇中 2025 年的记忆*检索的是静态场景的过去帧*。2026 年的记忆则*存储结构*，第 3 篇的四类记忆设计也新增了学习得到的读出方式（read-out），以及蒸馏进固定数量 token 的几何。

这些方法回答的都是同一个检索问题。设记忆中保存了条目 $m\_1, \dots, m\_N$（帧、点、平面、token），下一个片段要在相机位姿 $P\_t$ 下生成。**手工设计的读出**（hand-written read-out）按几何重叠为每个条目打分，并保留得分最高的 $K$ 个：

$$
\mathrm{score}(i) = \frac{\lvert \mathrm{vis}(m_i) \cap \mathrm{frustum}(P_t) \rvert}{\lvert \mathrm{frustum}(P_t) \rvert},
\qquad
\mathcal{C}_t = \operatorname{top-}K_i \; \mathrm{score}(i).
$$

**学习得到的读出**（learned read-out）用注意力取代打分：查询 token $q$ 以权重 $\mathrm{softmax}\_i(q^\top k\_i / \sqrt{d})$ 关注记忆的键 $k\_i$，生成器只看到这些查询。**显式 3D 记忆**（explicit 3D memory）则完全去掉了检索：它从 $P\_t$ 渲染存储的几何，因此 $\mathcal{C}\_t$ 是一张带空洞的图像。三者可能出错的地方各不相同：糟糕的打分、糟糕的注意力模式，或者糟糕的几何。

即使是手工设计的打分，其影响也比看上去大。下图在一个玩具重访（revisit）场景中运行了四种检索规则：相机绕了一段路之后回到一个房间。按最近相机位姿选出的帧，平均只看到过记忆必须提供的表面点中的 19%；只根据位姿计算、忽略墙体的视锥（frustum）重叠是 57%；上面那种考虑遮挡的可见性打分是 80%；而一条联合挑选帧、使其覆盖所需表面的贪心规则，覆盖了全部。按单帧分数取前 $K$ 个，可能返回同一个好帧的若干近似重复（在图示的查询中是三个相邻帧），这正是 AnchorWeave（见下文）按覆盖度检索的原因。两条 3D 规则都假设存储的几何是正确的，而由生成帧构建的记忆恰恰会打破这个假设（想法 7）。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-memory-retrieval.svg" localized="true" width="100%" caption="记忆应该检索哪些过去的帧？一个 NumPy 玩具实验：相机在两个房间中走过 349 帧（点线轨迹），然后回到门口，看向左边的房间。带深色描边的黄色点是记忆必须提供的内容：现在可见、被更早的某一帧看到过，但没有被上下文中的 6 帧看到。每条规则检索 3 个更早的帧（图钉表示位置和视线方向）。最近相机位姿返回的是离相机近的帧，只根据位姿计算的视锥重叠返回的是视锥穿过了墙体的帧；使用考虑遮挡的可见性的两条规则，找到的才是真正看到过左边房间的帧。下：在全部 66 次重访中，检索到的帧看到过的所需点的比例，平均为 0.19、0.57、0.80 和 1.00。两条 3D 规则使用的是玩具场景的真实几何，因此它们是几何正确的 3D 记忆的上界。" %}

- **PERSIST**（Garcin et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/garcin26a.html)、[arXiv:2603.03482](https://arxiv.org/abs/2603.03482)）模拟一个隐空间中的 3D 场景，并从中渲染引导帧。它能跟踪智能体视野之外的动态，但需要真值（ground truth）3D 监督，而且只保存一个有限的区域。
- **Spatia**（Zhao et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Zhao_Spatia_Video_Generation_with_Updatable_Spatial_Memory_CVPR_2026_paper.html)、[arXiv:2512.15716](https://arxiv.org/abs/2512.15716)）保存一个静态点云，并通过在自己生成的帧上运行 SLAM 来更新它（[3D 视觉第 6 篇]({{ '/blog/2026/3d-vision-06-visual-slam/' | relative_url }})）。**OctWorld**（Lv et al.，已发表，ECCV 2026，[DOI](https://doi.org/10.1007/978-3-032-37595-7_16)、[arXiv:2609.03919](https://arxiv.org/abs/2609.03919)）把生成的 RGB-D 融合进稀疏的八叉树 TSDF；作者报告其重投影 PSNR 为 23.47 dB，而点云缓存为 19.89 dB。**Persistent Planar Memory**（He et al.，已接收，NeurIPS 2026，[arXiv:2610.23795](https://arxiv.org/abs/2610.23795)）存储有向平面，每个平面 7 个参数，据作者所述每个场景约 5 MB。
- **AnchorWeave**（Wang et al.，已发表，ECCV 2026，[arXiv:2602.14941](https://arxiv.org/abs/2602.14941)）持相反观点：把一切融合进一个全局重建会把错位固化进去，因此它保留许多局部记忆，并按覆盖度检索。作者补充说，残余误差仍会被写入记忆，并可能累积。
- **MemLearner**（Yu et al.，已发表，ECCV 2026，[arXiv:2606.31734](https://arxiv.org/abs/2606.31734)）在视频 Transformer 内部学习读出方式。**GIM-World**（Wei et al.，已接收，SIGGRAPH Asia 2026，[arXiv:2606.02436](https://arxiv.org/abs/2606.02436)）把历史压缩成固定数量的 token，并在训练中把几何蒸馏进去。
- **ReMind**（Xu et al.，已接收，NeurIPS 2026，[arXiv:2605.25333](https://arxiv.org/abs/2605.25333)）针对的是第 3 篇所说的持久的动态状态：在未被观察时仍在变化的事物。作者报告在短时遮挡和黑暗情形下有所提升，并说明他们对长间隔的扫描实验是一个负面结果。

**联系。** 按存储什么（帧、token 还是显式 3D）、记住什么（静态场景，还是看不见时也在变化的内容）、记忆从哪里来（真值还是模型自己的帧）给这些系统分类，就会发现缺了一种组合：没有一个系统同时是显式的、动态的和自建的。PERSIST 跟踪画面外的动态，但它的 3D 状态是用真值监督学到的；ReMind 在模型的缓存内部处理动态状态；Spatia、OctWorld 和 Persistent Planar Memory 用自己的帧构建显式记忆，但只保存静态场景，而 OctWorld 和 Persistent Planar Memory 的作者都把动态记忆列为下一步。其他作者也记录了同样的空白。**WorldCanvas**（Wang et al.，已接收，SIGGRAPH Asia 2026，[arXiv:2512.16924](https://arxiv.org/abs/2512.16924)）展示了一个正在被倒水的杯子：相机转回来时，水位并没有上升；LingBot-World 2.0 的报告称其世界“外观持久，但身份不持久”。

### 3.3 显式 3D 与 4D 世界生成

**发生了什么变化。** 第 4 篇在结尾指出，它所介绍的生成器都还没有公开检验过自己的世界是否有助于训练智能体。现在有了这样一项检验（已被 CoRL 2026 接收），而且“引擎就绪”（engine-ready）成了明确提出的目标。

- **Lyra 2.0**（Shen et al.，已发表，SIGGRAPH Asia 2026，[DOI](https://doi.org/10.1145/3829340.3842309)、[arXiv:2604.13036](https://arxiv.org/abs/2604.13036)）沿用户绘制的路径生成漫游视频，将其提升为 3D 高斯，并且*只用逐帧几何来传递信息*：检索过去的帧，并把它们与新视角做稠密匹配，外观则交给生成器。作者报告，基线在第 800 帧左右开始退化，而它能保持结构；他们把场景导出到 Isaac Sim，并指出两个局限：场景是静态的；从训练采集数据中继承的曝光变化可能在高斯中造成伪影。
- **WorldGen**（Wang et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_WorldGen_From_Text_to_Traversable_and_Interactive_3D_Worlds_CVPR_2026_paper.html)、[arXiv:2511.16825](https://arxiv.org/abs/2511.16825)）从文本生成可通行的网格世界。程序化的白模布局（blockout）给出导航网格（navigation mesh）；图像到 3D 的生成以它为条件，使可行走区域保持可行走。作者指出的局限：场景有边界，且只有单层。
- **REST3D**（Ma et al.，已接收，SIGGRAPH Asia 2026，[arXiv:2605.30338](https://arxiv.org/abs/2605.30338)）通过构建一棵支撑关系树并在物理约束下优化，把一张图像变成物理上稳定的场景；仅限刚体。
- **BulletTime**（Wang et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_BulletTime_Decoupled_Control_of_Time_and_Camera_Pose_for_Video_CVPR_2026_paper.html)、[arXiv:2512.05076](https://arxiv.org/abs/2512.05076)）把世界时间与相机位姿分离，因此可以在相机移动时冻结或重放动态。**AEON**（Zhang et al.，已接收，NeurIPS 2026，[arXiv:2610.28631](https://arxiv.org/abs/2610.28631)）把视频隐变量直接解码为 4D 高斯。
- **Scaling Sim-to-Real VLA Reinforcement Learning with Generative 3D Worlds**（Choi et al.，已接收，CoRL 2026，[arXiv:2603.18532](https://arxiv.org/abs/2603.18532)）就是那项有用性检验。一个策略在 100 个生成场景中用强化学习微调；作者报告真实世界成功率从 21.7% 提升到 75%，但只针对抓取与放置（pick-and-place）。

**联系。** 图形学知识在这里迁移得最直接：导航网格、碰撞代理、相互穿透的消除（interpenetration resolution）、PBR 材质。但这些场景是用渲染指标和稳定性指标来验证的，而不是看智能体在其中学到了什么（想法 10）。

### 3.4 隐空间与 JEPA 式世界模型

**发生了什么变化。** 第 5 篇把 JEPA 路线介绍为一种立场，外加少数几个系统。2026 年，这条路线有了稳定的训练方法、可辨识性（identifiability）理论和真实机器人上的分层规划，还有一组严谨的论文表明：**预测得好并不意味着规划得好**。

隐空间世界模型的训练目标短到可以写成一行。设编码器为 $E$，预测器为 $P$，防止坍缩的正则项为 $R$：

$$
\mathcal{L} = \sum_{k=1}^{H} \big\lVert P\big(\hat z_{t+k-1}, a_{t+k-1}\big) - E(x_{t+k}) \big\rVert^2 + \lambda\, R\big(E(x)\big),
\qquad \hat z_t = E(x_t).
$$

为什么要在隐空间中预测，而不是重建像素？下图用一个线性玩具实验展示其机制。每一帧里有一个平滑移动的智能体，旁边是一块每帧都重新抽取的噪声。重建目标（PCA，即最优的线性自编码器）把它的四个维度花在像素方差最大的东西上；预测目标（相邻帧之间的 CCA，即正则项 $R$ 对编码做白化的线性 JEPA 的最优解）保留可预测的部分。一旦噪声的像素方差超过智能体的约两倍，PCA 的编码就开始丢失智能体，到约六倍时已完全丢失；CCA 在每个噪声水平上都保留了智能体，代价是几乎解释不了任何像素。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-latent-vs-pixel.svg" width="100%" caption="重建，还是预测？一个线性 NumPy 玩具实验。每一帧显示一个智能体（位置为 $s\_t$、平滑移动的斑点），旁边是一块每帧重新抽取的噪声屏；第一行展示三种干扰强度（$\sigma\_d^2/\sigma\_s^2$ 是干扰的像素方差与智能体像素方差之比）。两个编码器都是 4 维：PCA 最小化重建误差，而相邻帧之间的 CCA 在白化约束下最大化可预测性，即线性 JEPA 的最优解。左下：最近邻探针从编码中恢复位置（实线）和位移（虚线）。干扰的方差低于智能体的约两倍时，PCA 保留了智能体；在 2.7–3.6 倍时有所退化（R² 为 0.89、0.84）；超过 6 倍时完全丢失（R² 约为 -0.1）；CCA 在每个水平上都保持 0.99。右下是代价：CCA 的编码对像素的解释越来越少（R² 从 0.50 降到 0.01）。这个玩具实验展示的是机制，而不是真实模型中效应的大小。" %}

然后，规划要搜索这样的动作：使预测的隐状态最终接近目标隐状态，即 $\min\_{a\_{1:H}} \lVert \hat z\_{t+H} - E(x\_g) \rVert$。损失只要求预测接近编码。规划器还额外假设**隐空间中的欧氏距离反映了两个状态之间相隔多少个动作**，而损失中没有任何一项保证这一点。

- **LeWorldModel**（Maes et al.，已接收，NeurIPS 2026，[arXiv:2603.19312](https://arxiv.org/abs/2603.19312)）取 $H = 1$，并用 SIGReg 作为 $R$（第 5 篇的进展部分）：两个损失项，没有 EMA 教师，约 1500 万参数。**When Does LeJEPA Learn a World Model?**（Klindt et al.，已接收，NeurIPS 2026，[arXiv:2605.26379](https://arxiv.org/abs/2605.26379)）证明：当隐变量服从平稳的加性噪声转移且呈高斯分布时，这一目标的最优解能在相差一个线性变换的意义下恢复它们，而且高斯分布是唯一能让这一保证成立的隐变量分布。
- **Hierarchical Planning with Latent World Models**（HWM；Zhang et al.，已接收，CoRL 2026，[arXiv:2604.03208](https://arxiv.org/abs/2604.03208)）在同一个隐空间中训练多个时间尺度的预测器；慢模型的预测成为快模型的子目标。作者报告，在只给一张目标图像的真实抓取与放置任务上，成功率为 70%，而单层规划为 0%。
- **RC-aux**（Li et al.，已接收，NeurIPS 2026，[arXiv:2605.07278](https://arxiv.org/abs/2605.07278)）在标题中点出了这个差距，即“可预测但不可规划”（predictive but not plannable），并加入了可达性监督。
- **DRILL**（Kang et al.，已接收，NeurIPS 2026，[arXiv:2610.30814](https://arxiv.org/abs/2610.30814)）改变的是目标本身：以在模型内部改进后的策略所获得的回报为目标来训练世界模型。作者报告，一个下一帧误差高 17% 的模型反而带来了更好的策略。
- **The Surprising Difficulty of Search in Model-Based RL**（Chang et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/chang26a.html)、[arXiv:2601.21306](https://arxiv.org/abs/2601.21306)）报告：即使模型和价值函数都是完美的，朴素的搜索也可能失败，因为搜索空间随时程指数增长；而在学习得到的模型已很准确时，搜索之所以有害，主要是因为它引发了价值高估。对一组价值函数取最小值，就能恢复搜索的好处。

**联系。** 这是第 1 篇中 Dreamer 与 MuZero 之对比（重建一切，还是只预测重要的部分）在更大模型上的重演：DRILL 按策略的访问频率和优势（advantage）为预测误差加权，这正是把 MuZero 的价值等价思想用在视频模型上。

### 3.5 机器人学习：世界动作模型、想象与数据引擎

**发生了什么变化。** 第 1 篇的进展部分只有两篇关于世界动作模型（world action model，WAM）的预印本。如今 ICLR、RSS、NeurIPS 和 CoRL 上已经有了一整个家族，还出现了一场争论：测试时究竟要生成多少视频。

- **Cosmos Policy**（Kim et al.，已发表，ICLR 2026，[OpenReview](https://openreview.net/forum?id=wPEIStHxYH)、[arXiv:2601.16163](https://arxiv.org/abs/2601.16163)）把动作、未来状态和价值编码为预训练视频模型的额外隐帧，并用 best-of-N 进行规划。作者报告，规划时每个动作块（action chunk）约需 5 秒。
- **mimic-video**（Pai et al.，已发表，RSS 2026，[RSS](https://www.roboticsproceedings.org/rss22/p077.html)、[arXiv:2512.15692](https://arxiv.org/abs/2512.15692)）只对视频做部分去噪，并从隐藏状态中解码出动作。
- **Fast-WAM**（Yuan et al.，已接收，NeurIPS 2026，[arXiv:2603.16666](https://arxiv.org/abs/2603.16666)）把视频保留为训练信号，测试时跳过生成；作者报告延迟为 190 ms，并且去掉视频联合训练造成的损害远大于去掉测试时想象。**TAPESTRY**（Collins et al.，已接收，CoRL 2026，[arXiv:2610.36823](https://arxiv.org/abs/2610.36823)）报告，只用单步去噪时每个动作块 84 ms。
- **RISE**（Yang et al.，已发表，RSS 2026，[RSS](https://www.roboticsproceedings.org/rss22/p012.html)、[arXiv:2602.11075](https://arxiv.org/abs/2602.11075)）完全在想象中为视觉-语言-动作（VLA）模型做同策略（on-policy）强化学习，使用一个动力学模型和一个单独的进度价值模型。
- **Interactive World Simulator**（Wang et al.，已发表，RSS 2026，[RSS](https://www.roboticsproceedings.org/rss22/p018.html)、[arXiv:2603.08546](https://arxiv.org/abs/2603.08546)）让人*在学到的模型内部*进行遥操作。作者报告，用这些数据训练的模仿学习策略与用同等数量真实数据训练的策略相当；每个任务一个模型，分辨率为 128x128。
- **SuperMimic**（Liao et al.，已接收，CoRL 2026 口头报告，[arXiv:2610.28480](https://arxiv.org/abs/2610.28480)）根据模拟器日志拟合一个可微的人形机器人动力学神经模型，并通过它训练跟踪策略；作者报告，在一块 GPU 上用 3 小时就能达到在 128 块 GPU 上训练 7 天的跟踪器的水平。
- **Action Influence Maximization**（AIM；Bateman et al.，已接收，CoRL 2026，[arXiv:2610.27387](https://arxiv.org/abs/2610.27387)）解释了为什么在演示数据上训练的视频模型会忽略动作：专家的动作可以由状态预测，因此数据无法教会模型其他动作会带来什么结果。它证明了，数据集的动作影响（action influence）是在其上训练的任何模型的动作影响的上界。

**联系。** 作者们报告的延迟跨越了一个数量级以上：先想象再行动的规划（Cosmos Policy，用 8 块 H100 GPU）每个动作块约 5 秒，而单步去噪（TAPESTRY）为 84 ms，测试时不生成视频（Fast-WAM）为 190 ms。这些数字来自不同的机器人、动作块长度和 GPU，因此只有数量级可以比较。这场争论正是第 1 篇中的那个权衡：在决策时想象（PlaNet、MuZero），还是只把模型用于训练（Dreamer）。**AVIC**（Yu et al.，已接收，NeurIPS 2026，[arXiv:2602.08236](https://arxiv.org/abs/2602.08236)）针对每个查询决定是否想象，并报告不加区分的想象可能降低准确率。关于策略本身，参见[具身智能第 5 篇]({{ '/blog/2026/embodied-ai-05-vision-language-action-models/' | relative_url }})。

### 3.6 自动驾驶

**发生了什么变化。** 驾驶模型先预测结构再预测像素，它们的基准也最成熟。

- **WorldLens**（Liang et al.，已发表，CVPR 2026 口头报告，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Liang_WorldLens_Full-Spectrum_Evaluations_of_Driving_World_Models_in_Real_World_CVPR_2026_paper.html)、[arXiv:2512.10958](https://arxiv.org/abs/2512.10958)）从五个方面为驾驶世界模型打分：生成、重建、动作遵循、下游任务和人类偏好。作者发现没有一个模型在所有方面都好。
- **GenieDrive**（Yang et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Yang_GenieDrive_Towards_Physics-Aware_Driving_World_Model_with_4D_Occupancy_Guided_CVPR_2026_paper.html)、[arXiv:2512.12751](https://arxiv.org/abs/2512.12751)）先在控制输入下预测 4D 占据（occupancy），再由它渲染视频。
- **DreamStream**（Leng et al.，已接收，CoRL 2026，[arXiv:2609.26792](https://arxiv.org/abs/2609.26792)）把交通模拟器与蒸馏后的视频模型配对，并提出 FD-$\pi$：一种在公开驾驶策略的场景特征上计算的 Fréchet 距离，理由是 FID 会给模拟器排错顺序。
- **UNIVERSE**（Liu et al.，已接收，NeurIPS 2026，[arXiv:2607.05133](https://arxiv.org/abs/2607.05133)）是 Fast-WAM 那个问题的驾驶版本：作者报告，只推断轨迹比视频-动作耦合推演（rollout）快 4.3 倍，而准确率相当。

**联系。** FD-$\pi$ 值得驾驶领域之外的人关注：它在策略据以做决策的特征上衡量模拟器，而这正是 3.8 节中任何评估器都该问的问题。本综述没有在操作（manipulation）领域找到这样的指标。

### 3.7 物理与因果保真度

**发生了什么变化。** 如今两种策略并存：把求解器放进回路，或者用第二个模型充当评判者（critic）。

- **Physical Simulator In-the-Loop Video Generation**（Foo et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Foo_Physical_Simulator_In-the-Loop_Video_Generation_CVPR_2026_paper.html)、[arXiv:2603.06408](https://arxiv.org/abs/2603.06408)）从一段草稿视频中重建场景，用物质点法（material point method）模拟它，再沿模拟出的轨迹重新生成视频。
- **WMReward**（Yuan et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Yuan_Inference-time_Physics_Alignment_of_Video_Generative_Models_with_Latent_World_CVPR_2026_paper.html)、[arXiv:2601.10553](https://arxiv.org/abs/2601.10553)）把 V-JEPA 2 的预测“惊讶”作为奖励，用于对一个不做修改的生成器进行 best-of-N 选择和引导。作者指出，这个评判者对重量和摩擦的理解有限。
- **PhysCoRe**（Yin et al.，已接收，CoRL 2026，[arXiv:2607.20653](https://arxiv.org/abs/2607.20653)）把可微的物质点法（MPM）模拟器与两个学习得到的模块结合起来：一个从视觉观测中推断每个粒子的弹性，另一个预测对模拟动力学的修正；适用于弹性和弹塑性物体。
- **Interpreting Physics in Video World Models**（Joseph et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/joseph26a.html)、[arXiv:2602.07050](https://arxiv.org/abs/2602.07050)）深入视频编码器内部，报告运动方向是一种高维的群体编码（population code），而不是一个紧凑的变量。

**联系。** 这些就是[图形学第 7 篇]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})中的模拟器，在这里被用作约束或裁判。测量是薄弱环节：**PhyProbe**（Ku et al.，已接收，NeurIPS 2026，[arXiv:2609.38377](https://arxiv.org/abs/2609.38377)）指出，据其作者所知，还没有一个带可靠人工标注的基准能在固定质量、场景、提示词和生成器的同时改变物理一致性（想法 3）。

### 3.8 评测

**发生了什么变化。** 第 5 篇把评测拆成五个问题，并指出有用性只有两个基准。2026 年，这个领域开始检验功能、世界状态和校准（calibration），而且**大多数发现都是负面的**。

- **World-in-World**（Zhang et al.，已发表，ICLR 2026 口头报告，[OpenReview](https://openreview.net/forum?id=yDmb7xAfeb)、[arXiv:2510.18135](https://arxiv.org/abs/2510.18135)）把世界模型放在统一的动作 API 之后，置于闭环之中。据作者所述，它有三个发现：视觉质量不能保证任务成功；更多的动作后训练数据比更好的视频主干更有帮助；更多的规划计算有帮助。
- **The Flip Test**（Luo et al.，预印本，2026 年 11 月，[arXiv:2611.19822](https://arxiv.org/abs/2611.19822)）给模型看两张几乎相同、但未来不同的帧，例如一个箱子恰好停在桌沿之前和恰好越过桌沿。据作者报告，11 个模型中最好的一个成对准确率只有 18.3%，低于随机猜测的 25%。
- **CaliBench**（Sadeghi et al.，已发表，TMLR 2026，[OpenReview](https://openreview.net/forum?id=rWE29rkvDz)、[arXiv:2608.16829](https://arxiv.org/abs/2608.16829)）在有闭式答案的场景（高尔顿板、骰子）中检验采样出的未来是否具有正确的*频率*。作者报告，大多数“场景-模型”组合都存在显著的校准偏差。
- **ICAT**（Lai et al.，已接收，NeurIPS 2026，[arXiv:2604.16405](https://arxiv.org/abs/2604.16405)）检验视频生成器能否呈现危险动作有据可查的后果；最强的系统在 best-of-8 下达到 23.5%。
- **Persistence Floors**（Surazhsky et al.，预印本，2026 年 11 月，[arXiv:2611.39709](https://arxiv.org/abs/2611.39709)）报告，对隐空间世界模型而言，在测试的 38 个（模型、环境、读出方式）单元中，有 28 个只需复制最后一帧就能越过 0.5 这一绝对阈值。

影响最大的争论关乎**世界模型作为策略评估器**。标准的证据是模型中的成功率与真实机器人上的成功率之间的相关性。

实验室内的研究报告了很高的一致性：**WorldGym**（Quevedo et al.，已发表，ICLR 2026，[OpenReview](https://openreview.net/forum?id=hidBHy1CAw)、[arXiv:2506.00613](https://arxiv.org/abs/2506.00613)）为 $r = 0.78$，**dWorldEval**（Li et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/li26hi.html)、[arXiv:2604.22152](https://arxiv.org/abs/2604.22152)）约为 0.9，**DreamDojo**（Gao et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/gao26q.html)、[arXiv:2602.06949](https://arxiv.org/abs/2602.06949)）为 0.995，后者的作者还补充说，模拟中的成功率往往高于真实成功率。两项独立研究得出了不同的结论。**PolaRiS**（Jain et al.，已发表，RSS 2026，[DOI](https://doi.org/10.15607/RSS.2026.XXII.062)、[arXiv:2512.16881](https://arxiv.org/abs/2512.16881)）在物理模拟器中使用高斯泼溅重建，达到 $r = 0.83$（RSS 版本；arXiv 版本报告的是 0.9），并报告一个开放的视频世界模型把同样的策略排错了顺序。**AnyRank**（Badithela et al.，已接收，CoRL 2026，[arXiv:2610.14603](https://arxiv.org/abs/2610.14603)）把推演当作序贯硬件测试的先验，并报告：一个排序相关系数为 $r = 0.89$ 的世界模型，只让所需的硬件试验次数略有变化（204 次对 195 次）。

$r = 0.89$ 的价值怎么会这么小？一个玩具计算展示了其中一种可能。假设成功取决于策略的能力和任务的难度，把一个世界模型与一个完全看不到策略的评估器放在一起比较。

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

```text
aggregate r: world model 0.90, action-blind null 0.78
lift over the null: 0.55
r within tasks (task means removed): world model 0.75
```

在这个玩具例子中，一个忽略策略的评估器就能达到 $r = 0.78$，因为 60 个单元之间的大部分方差来自任务难度。这个玩具例子并不针对任何一篇具体论文；它说明的是，总体相关系数旁边需要放一个零假设模型（null model）作为对照（想法 4）。

### 3.9 效率、蒸馏与 tokenizer

**发生了什么变化。** 本综述中至少有十个系统报告了实时生成，而这一方向的论文研究的是实时生成的副作用。

- **Self Forcing**（Huang et al.，已发表，NeurIPS 2025 spotlight，[NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f4823f831af67a3ef15e41a85434422a-Abstract-Conference.html)、[arXiv:2506.08009](https://arxiv.org/abs/2506.08009)）在第 2 篇中已有介绍，它是基础配方：用分布匹配损失，在因果少步模型自己的推演上训练它。
- **BAgger**（Po et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Po_BAgger_Backwards_Aggregation_for_Mitigating_Drift_in_Autoregressive_Video_Diffusion_CVPR_2026_paper.html)、[arXiv:2512.12080](https://arxiv.org/abs/2512.12080)）避开了蒸馏：它让模型推演，把发生漂移（drift）的推演*反转*过来，得到通往真实帧的轨迹，再在这些轨迹上训练。**Stable Video Infinity**（Li et al.，已发表，ICLR 2026，[OpenReview](https://openreview.net/forum?id=X96Ei9n34a)、[arXiv:2510.09212](https://arxiv.org/abs/2510.09212)）把模型自身的误差回收进它的输入。
- **Uncertainty DMD**（Duan et al.，已接收，SIGGRAPH Asia 2026，[arXiv:2609.11265](https://arxiv.org/abs/2609.11265)）诊断出一个代价：少步蒸馏把不同的噪声映射成几乎相同的第一个片段，而缓存会把这种坍缩传播下去。
- **DeltaTok**（Kerssies et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Kerssies_A_Frame_is_Worth_One_Token_Efficient_Generative_World_Modeling_CVPR_2026_paper.html)、[arXiv:2604.04913](https://arxiv.org/abs/2604.04913)）把相邻帧特征之间的*差*编码为一个 token；作者报告在 512x512 分辨率下 token 数量缩减到原来的 1/1,024。

**联系。** 在有风险的情形下用于规划的世界模型，必须给出*离散程度*正确的未来，而每个实时系统都在用的加速手段恰恰会缩小这种离散程度（想法 8）。

### 3.10 理论、可解释性与符号世界模型

**发生了什么变化。** 一小批论文在追问：一个预测得好的网络，是否包含一个关于世界的模型？答案大多是：不一定。

- **From Kepler to Newton**（Liu et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/liu26aj.html)、[arXiv:2602.06923](https://arxiv.org/abs/2602.06923)）在行星运动数据上训练 Transformer。只有当上下文被限制为两步时，才会涌现出基于力的模型；否则网络会以很高的精度去拟合椭圆。
- **Verification of the Implicit World Model in a Generative Model via Adversarial Sequences**（Balogh and Jelasity，已发表，ICLR 2026，[OpenReview](https://openreview.net/forum?id=BLOIB8CwBI)、[arXiv:2602.05903](https://arxiv.org/abs/2602.05903)）发现，它所测试的在国际象棋上训练的序列模型没有一个是可靠的（sound）：每一个都能被诱导走出非法着法。
- **Human-Level Accuracy, Non-Human Strategies**（Li et al.，已发表，ECCV 2026，[DOI](https://doi.org/10.1007/978-3-032-37132-4_5)、[arXiv:2609.22788](https://arxiv.org/abs/2609.22788)）报告，一个在物理预测上达到人类准确率（73.2% 对 74.2%）的视频编码器，在 26.4% 的题目上与人类的判断不一致，而人类彼此之间的不一致只有 4.8%。
- **Code World Models for General Game Playing**（Lehrach et al.，已发表，ICLR 2026，[OpenReview](https://openreview.net/forum?id=1UoB7IWiku)、[arXiv:2510.04542](https://arxiv.org/abs/2510.04542)）走的是另一条路：由 LLM 把世界模型写成一个 Python 程序，再交给经典规划器使用。

**联系。** 代码世界模型就是一个由语言模型编写的微型游戏引擎：它的状态按构造就是精确的，而这正是 3.2 节中的像素模型所缺乏的性质。

## 4. 跨方向的趋势

### 4.1 八个趋势，以及各自的反面证据

| 趋势 | 支持的工作 | 限制因素 |
| --- | --- | --- |
| T1. 记忆变得显式化，并以几何为基础 | PERSIST、Spatia、OctWorld、Persistent Planar Memory、GIM-World | 大多是静态内容；误差会被写回记忆（AnchorWeave） |
| T2. 通过在模型自身的推演上训练以及强化学习后训练来对抗漂移 | Self Forcing、BAgger、Stable Video Infinity、WorldCompass | 没有可信的漂移指标可用作奖励（WorldCompass） |
| T3. 状态从像素中移出 | Matrix-Game 4.0、Cosmos 交互式模拟、Lyra 2.0、GenieDrive、PAN 2 | 不含显式 3D 的像素记忆仍有竞争力（Infinite-World 无需位姿；WorldPlay 按位姿检索帧） |
| T4. 视频生成器变成了策略 | Cosmos Policy、mimic-video、DreamZero、TAPESTRY | 测试时想象可能不必要（Fast-WAM），甚至有害（AVIC） |
| T5. 世界模型作为评估器、强化学习环境和数据引擎 | RISE、Interactive World Simulator、DreamDojo、Veo 模拟器 | 在多样化场景上排序出错（PolaRiS、AnyRank） |
| T6. JEPA 路线走向成熟 | LeWorldModel、它的可辨识性理论、分层规划 | 可预测但不可规划（RC-aux、DRILL、关于搜索的那篇论文） |
| T7. 评测从外观转向功能、状态与校准 | World-in-World、Flip Test、CaliBench、ICAT | 排行榜成绩由各方自行报告，而且榜首靠的是 best-of-N 选择（[Physics-IQ](https://github.com/google-deepmind/physics-IQ-benchmark)，2026 年 12 月 3 日） |
| T8. 控制接口拓宽，可控性（controllability）被追溯到数据 | ActionParty、Solaris、WorldCanvas、Action Influence Maximization | 只有专家数据时，无论接口如何，可控性都有上限 |

表中有三项工作前文没有介绍：Infinite-World（Wu et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/wu26v.html)、[arXiv:2602.02393](https://arxiv.org/abs/2602.02393)），一种无位姿的压缩记忆；DreamZero（2.4 节）；以及 WorldCompass（4.2 节）。

### 4.2 为什么漂移是一个训练问题：推演误差界

T2 可以用一行推导来解释。设真实动力学为 $s\_{k+1} = f(s\_k)$，学到的模型为 $\hat s\_{k+1} = \hat f(\hat s\_k)$，两者从同一个状态出发。假设模型*在真实状态上*的一步误差至多为 $\varepsilon$，且是 $L$-Lipschitz 的。那么推演误差 $e\_k = \lVert \hat s\_k - s\_k \rVert$ 满足

$$
e_{k+1} = \big\lVert \hat f(\hat s_k) - \hat f(s_k) + \hat f(s_k) - f(s_k) \big\rVert \le L\, e_k + \varepsilon
\quad\Longrightarrow\quad
e_k \le \varepsilon\, \frac{L^k - 1}{L - 1}.
$$

教师强制（teacher forcing）只最小化 $\varepsilon$。它从不让模型看到自己的输出，所以没有任何东西约束 $L$；当 $L > 1$ 时，这个界随时程（horizon）指数增长。在模型自身的推演上训练（Self Forcing、BAgger、误差回收）做的是另一件事：它教 $\hat f$ 把略有偏差的状态映射回正确状态附近，这相当于在关键的那些状态上减小 $L$。当 $L < 1$ 时，误差会饱和在 $\varepsilon / (1 - L)$，而不是持续增长。

下图在一个玩具视频模型上演示这个论证：一个凸起（bump）沿着由 48 个像素组成的环移动，一个小网络预测下一帧，每个生成的帧都加上一点采样噪声。教师强制的一步误差最小（0.004，而两个在上下文中加噪训练的模型分别为 0.030 和 0.081），但它的推演在几步之内就离开了有效帧的集合：到最近有效帧的距离中位数在第 10 步为 0.54，在第 200 步为 84。噪声增强（noise augmentation）是训练时让模型看到不完美输入的最廉价的方法，它让帧保持在噪声底（noise floor）附近。但这并非没有代价：噪声较大时（$\sigma = 0.2$），帧保持干净，凸起却落在了后面，第 60 步落后 0.52 rad，第 200 步落后 1.78 rad。两种失败都是这个界意义上的推演误差，但一个只检查帧看起来是否有效的指标，只能看到前一种，看不到后一种。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-drift.svg" width="100%" caption="玩具视频模型（NumPy）中的两种漂移。每一帧是 48 像素环上的一个凸起，以依赖于状态的速度移动；一个残差 MLP 预测下一帧，推演 200 步，每个生成的帧都加入一点采样噪声。TF 在干净的上下文上训练（教师强制），NA 在上下文中加入尺度为 σ 的高斯噪声训练（噪声增强）。上：一次推演，虚线为凸起的真实位置。左下：到最近有效帧的距离（200 次推演的中位数与四分位数，对数坐标）。教师强制的一步误差最小（0.004，对比 0.030 和 0.081），却立即离开有效帧的集合（第 10 步中位数 0.54，第 200 步 84），而两个噪声增强模型都保持在噪声底。右下：帧所显示的状态的误差。σ = 0.2 时帧保持干净，但凸起落在后面（第 60 步 0.52 rad，第 200 步 1.78，几乎全部是系统性滞后）；σ = 0.05 时第 60 步只有 0.06 rad。噪声增强消除了流形外的漂移；噪声过多，就会把它换成流形上的漂移。" %}

第 2 篇的进展部分在一个类似的玩具实验中比较了教师强制与在模型自身推演上训练；这个界能同时解释两个玩具实验。它也说明了强化学习后训练带来了什么：作用在*整段*推演上的奖励可以直接惩罚 $e\_k$，但前提是存在衡量它的指标。**WorldCompass**（Wang et al.，已发表，ICML 2026，[PMLR](https://proceedings.mlr.press/v306/wang26iu.html)、[arXiv:2602.09022](https://arxiv.org/abs/2602.09022)）对 WorldPlay 做了强化学习后训练，并点明了障碍：不存在衡量视觉漂移和空间记忆保持的可靠指标，所以奖励无法惩罚它们（想法 2）。

### 4.3 状态存放在哪里

T3 是图形学读者最应密切关注的趋势。第 4 篇在像素模型与显式 3D 之间划了一条界线；到 2026 年，这条界线变成了一个连续的谱系。下表按世界状态存放的位置，从帧本身一直到引擎，对本综述中的系统进行排列。

| 状态存放的位置 | 本综述中的系统 | 得到什么，付出什么 |
| --- | --- | --- |
| 压缩的帧历史，没有几何 | Infinite-World（无位姿的分层记忆） | 可用于没有位姿的真实视频；没有任何机制保证几何一致性 |
| 过去的帧，按手工规则检索 | WorldPlay（重建的上下文）、AnchorWeave（局部记忆，按覆盖度检索）、Lyra 2.0（逐帧几何只用于检索和对应） | 能应对静态场景的重访；记住什么由规则决定 |
| 由学习的注意力读取的记忆 token | MemLearner、GIM-World（固定的 token 预算，几何在训练中蒸馏进去） | 没有手工规则；读取了什么难以检查，固定预算的容量也未经检验（想法 6） |
| 由模型自己的帧构建的显式 3D | Spatia（点云，SLAM）、OctWorld（八叉树 TSDF）、Persistent Planar Memory（平面） | 静态内容按构造就是持久的；生成误差会被写进去（想法 7） |
| 先于像素预测的结构化状态 | PERSIST（隐空间 3D 场景）、GenieDrive（4D 占据）、PAN 2（以结构化文本表示的状态） | 状态可以检查和编辑；需要监督或预先定义的模式（schema） |
| 引擎或模拟器；网络只负责渲染 | Matrix-Game 4.0、Interactive World Simulation with Cosmos 的第二种模式 | 规则和状态都是精确的；只有引擎或模拟器建模了的东西才能存在 |

在谱系的右端，视频模型是一个神经渲染器，难题都是引擎问题：发送什么样的代理、用什么细节层次（level of detail）、如何让外观在时间上保持稳定。在左端，模型必须保存它看不到的状态（3.2 节）。

## 5. 开放问题

第 5 篇列出了八个开放问题。下面是这一年里每个问题的变化。

| 第 5 篇中的问题 | 2026 年 12 月的状态 |
| --- | --- |
| 1. 记忆与持久性 | 问题更加清晰：静态重访有所改进；**画面外的动态状态**、**由生成帧构建的记忆**和**小时级的时程**仍未解决，并且作者们自己也记录了这些问题。 |
| 2. 物理落地（grounding） | 把求解器放进回路，对选定的材料有效。在整个综述中，无论是机器人学习、评测还是物理方向的论文，作者们都把接触、小物体和可变形物体列为局限。物理还没有与视觉质量分开来测量。 |
| 3. 共享的动作接口 | 现在有了一个来自数据的界：数据集中的动作影响决定了可控性的上限。 |
| 4. 不确定性 | 有了第一个基准（CaliBench），但还没有哪种方法被证明能在其上给出校准良好的结果分布。RISE（感知不确定性的想象）和 Schrödinger's Navigator（经过不确定性校准的想象；想法 7）都把它列为未来工作。 |
| 5. 预测目标 | 有了预测质量与规划质量相互分离的直接证据（RC-aux、DRILL）。还没有公认的面向决策的目标。 |
| 6. 能预测有用性的评测 | 从空白变成了分歧：实验室内的高相关，对比独立研究中的排序错误。 |
| 7. 效率 | 至少十个系统报告了实时流式生成（3.9 节）。尚未解决的是：闭环机器人控制的延迟（3.5 节），以及少步蒸馏造成的多样性损失（想法 8）。 |
| 8. 多智能体世界 | 出现了首批模型（ActionParty、Solaris、LingBot-World 2.0）。Solaris 和 LingBot-World 2.0 都把不完整的持久状态列为局限；ActionParty 只在共用一个视角的 2D 游戏中测试过。 |

有几项已发表的结果彼此直接矛盾，而每一处分歧都是一个研究机会：

1. **对评估器的信任。** 实验室内的高相关，对比多样化场景上的排序错误（3.8 节）。
2. **测试时想象。** 它有帮助（Cosmos Policy、World-in-World）、没有必要（Fast-WAM、TAPESTRY、UNIVERSE），或者有时有害（AVIC）。
3. **显式记忆还是隐式记忆。** OctWorld、Spatia 和 PERSIST 对阵 GIM-World、MemLearner 和 Infinite-World，AnchorWeave 和 Lyra 2.0 介于两者之间。
4. **长时程靠数据还是靠架构。** GameVerse 和 Action Influence Maximization 认为是数据；WorldPlay 和 Infinite-World 则构建机制。
5. **预测是否意味着世界模型？** 一边是在一定假设下可证明的恢复，另一边是开普勒式的捷径、不可靠的国际象棋模型，以及低于随机水平的状态判读。

## 6. 十个值得推进的想法

### 这些想法是如何选出的

这些想法从开放问题的图谱出发起草，对照 arXiv 审查了两轮，从 23 个候选削减到 10 个。三条规则决定了这份清单。每个想法必须**能由一名博士生用几块 GPU 启动**。每个想法必须给出一个**可能失败的假设**，其阈值在运行任何模型之前就已固定。每个想法必须指明**最接近的已有工作**；有几个候选因为某篇 2026 年的预印本已经做了核心实验而被放弃或重构，下文会提到这些情况。

关于新颖性的一点提醒：已有工作是在 arXiv 上（对截至 2026 年 12 月 2 日的投稿做关键词检索）并辅以少量网络搜索核查的。只出现在 OpenReview 上的投稿和 arXiv 之外的文献都没有检索，所以在投入其中任何一个想法之前，请先补上这部分检索。下文说“没有论文做过某事”，意思是在这次检索中没有找到。

这些想法有意偏向测量。第 5 节表明，这个领域的分歧在于数字意味着什么，而干净的测量，正是小团队能与大型实验室并肩做出的贡献。它们按评选时的排名排列：先是三个低成本的测量想法（1–3），然后是影响力最高的统计想法（4），接着是数据与记忆（5–6）、3D 状态与校准（7–8），最后是两项面向图形学的研究（9–10）。下图按可行性和影响力摆放这些想法。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-ideas-map.svg" localized="true" width="100%" caption="十个想法按评选时给出的可行性与影响力评分（1–5 分）摆放。颜色表示新颖性评分，圆的面积表示评选时作为证据或最接近的已有工作加以权衡的不同论文的数量（正文列出了其中主要的几篇）；下方表格列出全部四项评分。这些评分是评选过程中的判断，不是测量结果。按列和行来读：只有想法 1–3 的可行性为 4，只有想法 4 的影响力为 5，也只有它的证据评分为 5；有五个想法落在同一个格子里（可行性 3，影响力 4）。" %}

### 想法 1. 几何下限：相机可控模型的分数中，有多少只靠重投影最后一帧就能拿到？

**构想。** 对于静态场景，不用任何生成器就能产生新视角：估计一次深度，再沿指令给出的相机路径对最后一帧做变形（warp）。在与学习模型相同的测试用例上，运行一组由简到繁的此类免训练预测器，把每个基准指标都报告为*相对下限的提升*（lift over the floor），并按场景本身运动的多少分开报告。

**证据。** Persistence Floors（[arXiv:2611.39709](https://arxiv.org/abs/2611.39709)，预印本）表明，对隐空间世界模型而言，在测试的 38 个单元中有 28 个只需复制最后一帧就能越过 0.5 这一绝对阈值，并把提升定义为 (分数 - 下限) / (上限 - 下限)。WorldMark（[arXiv:2604.21686](https://arxiv.org/abs/2604.21686)，预印本；第 5 篇）衡量交互式模型的动作遵循，但它的表格中没有免训练方法这一行。World-in-World（ICLR 2026）发现视觉质量不能预测任务成功。CodecMem（Zhu et al.，预印本，2026 年 12 月，[arXiv:2612.04174](https://arxiv.org/abs/2612.04174)）在编码每个观测时，用估计出的光流对自己重建的上一帧做变形，只在变形失效的地方额外存储 tubelet；这种设计预设了变形能解释一帧中的大部分内容。

**空白与最接近的工作。** 本次检索没有找到把深度变形（depth warp）预测器列为一行的交互式世界模型基准。这一做法本身并不新：在动态新视角合成中，有好几种方法都建立在深度重投影之上（AnyView，预印本，2026 年 1 月，[arXiv:2601.16982](https://arxiv.org/abs/2601.16982)，在其 AnyViewBench 上标出了依赖由估计深度重投影得到的点云的基线）。在自动驾驶方面，*Driving World Models Move the Camera, Not the Scene*（Feng and Ao，预印本，2026 年 11 月，[arXiv:2611.15260](https://arxiv.org/abs/2611.15260)）报告，已发布的模型会按指令移动相机，但场景的响应最多只有真实视频的约三分之一，而且轨迹分数无法区分速度指令是被执行了还是被忽略了。*Prediction or Persistence?*（Maheshwari，CoRL 2026 workshop 论文，[arXiv:2611.15082](https://arxiv.org/abs/2611.15082)）为隐空间预测器配上了一个持续性（persistence）对照。WorldScore（ICCV 2025，[CVF](https://openaccess.thecvf.com/content/ICCV2025/html/Duan_WorldScore_A_Unified_Evaluation_Benchmark_for_World_Generation_ICCV_2025_paper.html)；第 5 篇）用同一套协议对 3D 生成器和视频模型排名，但没有零假设模型。R2M-Bench（[arXiv:2608.27328](https://arxiv.org/abs/2608.27328)，预印本）用来自同一次推演的对照来校正重访分数，而不是用外部的几何预测器。

**方法。** 下限：F0 复制；F1 仅含旋转的单应变换（homography）；F2 深度变形，空洞用拉伸的背景填充；F3 = F2 加一个冻结的修复（inpainting）模型，单独报告，因为它本身就是一个生成器。记 $s\_{\mathrm{floor}}$ 为所选下限的分数，$s\_{\mathrm{ref}}$ 为上限（参考视频的分数；没有参考视频时取该指标的最大值），则归一化分数为

$$
\mathrm{lift} = \frac{s - s_{\mathrm{floor}}}{s_{\mathrm{ref}} - s_{\mathrm{floor}}}.
$$

下面的玩具例子说明为什么下限的选择很重要。一个一维相机在一段纹理上平移；在动态情形下，还有一个斑点在自行移动。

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

```text
dynamic=False: copy 13.0 dB, warp 22.0 dB; a model at 22 dB has lift 0.41 over copy and -0.00 over warp
dynamic=True: copy 10.9 dB, warp 11.9 dB; a model at 22 dB has lift 0.46 over copy and 0.44 over warp
```

以复制下限为参照，一个假想的 22 dB 模型在两行中看起来同样好。以变形下限为参照，它在静态场景中什么也没学到，在动态场景中却学到了很多。

**第一个实验（6 周，只需推理）。** 在一个阶跃响应基准上实现这些下限，在相同用例上运行三到四个开放的交互式模型，然后在一个重访基准上重复。

**指标与假设。** 按指标、时程（1–10 秒）和动态程度（分为两半）分别计算提升，并给出 bootstrap 区间。预注册（pre-registered）的主张：在 5 秒以内的重访指标和基于参考视频的指标上，以复制下限归一化后，深度变形在低动态的一半用例中至少达到学习模型中位数分数的 70%，在高动态的一半中则低于 30%；动态程度的标签在给任何视频打分之前就已确定。如果它在低动态的一半中始终低于 40%，则该主张被证伪。只根据生成视频中的相机运动计算的指标（例如相机方向的准确率）照常报告，但不计入该主张：变形在构造上就会执行指令给出的相机运动，通过这些指标说明不了任何问题。

**风险。** 如果各个下限的分数处处都很低，结果就只是一篇简短的验证说明。基准作者也可能自己加上这样的行。**投稿目标：** NeurIPS 2027 Datasets and Benchmarks；可以先投 CVPR 或 ICCV 2027 的 workshop。

### 想法 2. 植入漂移：在不一致“剂量”已知的视频上检验漂移指标

**构想。** 在把漂移指标用作强化学习奖励之前，先像检验一种化验方法那样检验它。渲染精确重访的相机回环，在第一次访问与返回之间植入分级的不一致，然后对每个已发表的指标提问：分数是否随剂量（dose）上升？对合法的变化是否保持沉默？一段静止不动的视频能得多少分？

**证据。** WorldCompass（ICML 2026）指出不存在可靠的漂移指标，而且优化单一奖励会导致奖励投机（reward hacking）。WorldAlign（He et al.，预印本，2026 年 10 月，[arXiv:2610.12382](https://arxiv.org/abs/2610.12382)）加入了一个相机运动奖励，用来抑制其几何奖励下“近乎静止的解”（作者原文：discourages nearly static solutions）：这表明一致性奖励可以靠不动来满足。VGGRPO（An et al.，已发表，ECCV 2026，[DOI](https://doi.org/10.1007/978-3-032-37447-9_17)、[arXiv:2603.26599](https://arxiv.org/abs/2603.26599)）已经用几何奖励对视频模型做后训练。BIFE（Zhang et al.，已发表，SIGGRAPH Asia 2026 Technical Communications，[arXiv:2511.22973](https://arxiv.org/abs/2511.22973)）和 OmniRoam（Liu et al.，已发表，SIGGRAPH 2026，[arXiv:2603.30045](https://arxiv.org/abs/2603.30045)）各自引入了自己的一致性度量。

**空白与最接近的工作。** 本次检索没有找到在漂移剂量已知的输入上并排检验已发表的重访与漂移指标的研究。针对单个指标的验证是有的：DynSC-Eval（Zhang et al.，预印本，2026 年 10 月，[arXiv:2610.01052](https://arxiv.org/abs/2610.01052)）在合成视频中注入不一致事件，以表明它的主体一致性指标能对现有指标察觉不到的情况作出反应，随后又把这些指标用作后训练的奖励。冻结视频的失效也已有记录：GigaWorld-1（[arXiv:2607.02642](https://arxiv.org/abs/2607.02642)，预印本）发现，背景一致性和光度一致性分数与评估器质量呈负相关，因为一段完全静止的视频也能得高分。WorldMemBench（[arXiv:2610.19063](https://arxiv.org/abs/2610.19063)）、WanderBench（[arXiv:2611.12557](https://arxiv.org/abs/2611.12557)）、SceneMemBench（[arXiv:2611.31803](https://arxiv.org/abs/2611.31803)）和 Orbia（[arXiv:2610.20693](https://arxiv.org/abs/2610.20693)）都是 2026 年的预印本，它们给模型排名。R2M-Bench 已经相对一个时间基线做了归一化，必须作为竞争对手纳入比较。

**方法。** 五种漂移类型（缓慢的曝光或色彩偏移、重访时的几何变形、物体消失、身份互换、纹理被重新臆造），每种五个剂量；另加指标不应惩罚的*合法*变化，例如一个在未被观察时移动了的物体。然后做一个选择测试：在来自真实多视角采集、重访视图被留出（held out）的回环上，为每个片段生成八个候选，分别用每个指标挑选，再测量所选结果与真实视图之间的误差。

**第一个实验（6 周）。** 60 个渲染回环、三种漂移类型、四个已发表的指标；然后用一个开放模型在 100 个真实回环上做 best-of-8 选择。

**指标与假设。** 对每个指标：与剂量的秩相关（rank correlation）、最小可检出剂量、误报率，以及静止视频和缓慢变焦视频的得分。主张：对大多数指标而言，五种漂移类型中至少有两种给出平坦或非单调的剂量-反应关系，而按一个失效的指标做选择，得到的真实重访误差比随机选择更大。如果所有指标都是单调的，或者失效的指标仍然有帮助，则该主张被证伪。

**风险。** 植入的漂移可能与模型产生的漂移并不相像；用一个由人工评分的真实推演子集来把关。**投稿目标：** ICCV 2027 或 SIGGRAPH Asia 2027。

### 想法 3. 布料不会拉伸：不依赖学习评判模型、以单侧约束做物理测试

**构想。** 机织布可以自由弯曲，但沿纱线方向几乎不会伸长：位于同一条经线或纬线上的两个标记点，彼此的距离不会明显超过它们的静止距离。这个不等式只凭点轨迹就能检查。用合规的和故意做成可拉伸的模拟对照（两者*以完全相同的方式渲染*）构建测试，测量视频模型违反它的频率，再用同样的片段去审核学习得到的物理评判模型。

**证据。** PhyProbe（NeurIPS 2026）指出，据其作者所知，还没有带可靠人工标注的基准能在固定质量、场景、提示词和生成器的同时改变物理一致性。WMReward（CVPR 2026）提到它的评判者对材料属性的把握有限。PhysCoRe（CoRL 2026）和 RealSimLoop（Cen et al.，已发表，SIGGRAPH Asia 2026，[DOI](https://doi.org/10.1145/3829340.3842376)、[arXiv:2609.09828](https://arxiv.org/abs/2609.09828)）都需要一个显式的可微模拟器，才能把可变形物体处理对。PhysInOne（Zhou et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Zhou_PhysInOne_Visual_Physics_Learning_and_Reasoning_in_One_Suite_CVPR_2026_paper.html)、[arXiv:2604.09415](https://arxiv.org/abs/2604.09415)）借助模拟的真值揭示了 3D 动力学方面的差距。

**空白与最接近的工作。** PDI-Bench（[arXiv:2605.15185](https://arxiv.org/abs/2605.15185)，预印本）已经在计算基于跟踪的刚性残差，但针对的是刚性结构，也没有不合规的对照。PhysResponse（[arXiv:2611.24419](https://arxiv.org/abs/2611.24419)，预印本）通过模拟器反演，恢复生成的刚体运动中的重力和摩擦。两者都没有用质量匹配的不合规对照来检验单侧的材料约束。

**方法。** 场景中有一块布，上面画着与织纹对齐的网格标记，第 0 帧中其静止状态正对相机（fronto-parallel），因此以像素计的静止长度是已知的；点对只沿经线和纬线选取，因为机织布会发生剪切，对角方向的距离可以合理地变长。对于一对被跟踪的点 $(i, j)$，设静止长度为 $\ell\_{ij}$，图像距离为 $d\_{ij}(t)$，违反的定义为

$$
d_{ij}(t) > (1 + \tau)\, \kappa\, \ell_{ij},
$$

其中 $\kappa$ 是朝相机方向运动所导致的尺度变化的上界，$\tau$ 是一个余量，要设得比跟踪器在真实布料上的误差更大。这个测试只在一个方向上可靠：距离变短总是合法的（褶皱），沿纱线方向变长则不合法。可拉伸的对照是同一个场景以低拉伸刚度模拟的结果，对应的正是本站首页 XPBD 布料演示中的柔度（compliance）参数。

**第一个实验（6 周，一块 GPU）。** 60 个模拟场景，每个都有合规和可拉伸两个版本，外加 10 段真实视频；五到六个开放的图像到视频模型；然后用两到三个学习得到的评判模型给对照打分。

**指标与假设。** 对当前模型而言，3 秒内有超过 20% 的被跟踪点对超出静止长度 10% 以上，而真实视频中不到 2%；违反与视觉质量只有弱相关（$\lvert r \rvert < 0.3$）；学习得到的评判模型区分合规与可拉伸对照的 AUROC 低于 0.7。

**风险。** 跟踪器在生成的布料上失效，可能看起来就像拉伸，因此要报告跟踪器存活曲线。只测一种材料范围较窄；加入第二个约束（刚性点对的距离）可以拓宽它。**投稿目标：** ICCV 2027；若是以模拟为中心的版本，则投 SCA 2027。

### 想法 4. r = 0.9 意味着什么？策略评估中的零假设评估器与真实试验当量

**构想。** 定义一些看不到策略动作的评估器，测量它们能复现多少已发表的相关性；加上在匹配的初始状态上的回合级（episode-level）一致性；再把评估器的质量换算成*一次想象推演相当于多少次真实试验*。

**证据。** 3.8 节的数字：实验室中 $r$ 从 0.78 到 0.995（WorldGym、dWorldEval、DreamDojo），对比多样化场景上的排序错误和微乎其微的试验节省（PolaRiS、AnyRank）。Action Influence Maximization（CoRL 2026）表明，在演示数据上训练的模型无论给什么动作，都能渲染出一个类似专家的未来，而这正是零假设评估器所利用的。

**空白与最接近的工作。** 标题中的问题刚刚有人从理论角度提出过。*Ninety-Six Percent Correct*（Viola，预印本，2026 年 11 月，[arXiv:2611.41627](https://arxiv.org/abs/2611.41627)）推导了一个已报告的相关系数对决策遗憾（regret）能给出什么保证，发现十一篇机器人评测论文中印出的 51 个相关系数，没有一个能保证按任务选出的策略与最优策略相差在五个百分点以内（其中最高的 0.995 也无法排除 14.4 个百分点的损失），并指出相关性可以单凭任务难度得来。它重新分析的是已发表的表格，没有运行任何评估器。*World Models Need Not Be Right to Rank Policies Right*（[arXiv:2611.01139](https://arxiv.org/abs/2611.01139)，NeurIPS 2026 workshop 论文）在两个 DeepMind Control 任务上研究了学习得到的基于状态的模型：排序依然很强（Kendall $\tau$ 为 0.962 和 0.800），但在匹配的初始状态上做审核几乎不能降低方差。统计方法也是现成的：SureSim（Badithela et al.，预印本，2025 年 10 月，[arXiv:2510.04354](https://arxiv.org/abs/2510.04354)）为物理模拟器把真实试验和模拟试验结合起来。本次检索没有找到的，是针对*视频*评估器的实证对应物：在同一流程中运行的不看动作的基线、匹配起点上的回合级一致性，以及真实试验的换算率。

**方法。** 三个零假设评估器：根据第一帧和指令预测成功与否的预测器；喂入另一个回合动作的世界模型；喂入某个参考策略动作的世界模型。然后是统计。设 $y$ 为一个回合的真实结果，$f$ 为评估器从同一初始状态出发给出的结果。在有 $n$ 次成对的真实试验和 $N \gg n$ 次想象推演时，成功率的控制变量估计为

$$
\hat\theta = \bar y_n - c\,\big(\bar f_n - \bar f_N\big),
\qquad
\operatorname{Var}\big(\hat\theta\big) \approx \frac{\sigma_y^2\,(1 - \rho^2)}{n} \quad \text{for the best } c,
$$

其中 $\rho$ 是 $y$ 与 $f$ 之间*回合级*的相关系数。因此，有评估器辅助的 $n$ 次真实试验，最多相当于没有评估器时的 $n / (1 - \rho^2)$ 次。若额外推演的次数 $N$ 有限，在最优的 $c$ 下这个倍数是 $1 / (1 - \rho^2 N / (n + N))$：最初的几次想象推演，每次相当于 $\rho^2$ 次真实试验，之后的则更少。这个 $\rho^2$ 就是假设 (c) 中的换算率。一个回合级 $\rho = 0.3$ 的评估器最多只能多换来 10% 的有效试验，无论它在各任务之间的总体 $r$ 有多高。

**第一个实验（6 周，不需要机器人）。** 把模拟器当作“现实”：在 LIBERO 或 ManiSkill 的十个任务上使用六个质量分级的策略、一个开放的动作条件世界模型，以及三个零假设评估器。第 1 周先查明是否存在初始条件匹配的公开真实成对数据集；首选候选是 GigaWorld-1（想法 2）的 WMBench，其作者称它把世界模型推演与真实机器人执行配成对，并表示会公开发布。

**指标与假设。** (a) 在分布内的设定中，零假设评估器能复现超过一半的 $r^2$；(b) 在总体 $r$ 超过 0.8 的地方，匹配初始状态上的 Cohen's kappa 低于 0.4；(c) 在多样化场景上，换算率 $\rho^2$ 低于 0.3，即一次想象推演相当于不到 0.3 次真实试验。如果零假设评估器的得分接近零，而成对一致性很高，那就证明当前的做法没错，这同样值得发表。

**风险。** 没有公开的成对真实数据时，把模拟器当作现实的研究对硬件的结论说服力较弱。2026 年 10 月和 11 月的两篇论文已经在研究这个问题，一篇从理论出发，一篇使用基于状态的模型，所以被抢先的风险很高。**投稿目标：** CoRL 或 RSS 2027；TMLR。

### 想法 5. 数据中的动作有多重要？离线的动作影响审计

**构想。** Action Influence Maximization 通过在线采集新数据来解决可控性弱的问题，但大多数团队只能选择用什么数据来训练。构建一个廉价的离线估计器，估计每次转移（transition）的动作影响；在真值已知的情形下验证它；用它为公开的机器人数据集绘制图谱；再检验按影响挑选的子集能否训练出可控性更强的世界模型。

**证据。** 数据集上界，以及作者的报告：在模拟中，500 个主动采集的回合加 3000 条演示，在可控性上与 30 万个专家回合相当（CoRL 2026）。World-in-World（ICLR 2026）：在网络数据上预训练的生成器在未见过的环境中会忽略动作控制。CureWM（Xu et al.，预印本，2026 年 10 月，[arXiv:2610.09134](https://arxiv.org/abs/2610.09134)）：在 484 个留出的失败反事实（counterfactual）样例上，作者报告在官方数据上微调后有 80% 的情况过于乐观。OPIE（Zhou et al.，预印本，2026 年 11 月，[arXiv:2611.39268](https://arxiv.org/abs/2611.39268)）：世界动作模型会按指令移动机械臂，却可能呈现另一个动作所导致的物体结果。

**空白与最接近的工作。** 本次检索没有找到测量现有公开语料的动作影响、或用训练后模型的可控性来验证离线估计的论文。*Beyond Prediction Gain*（Zhou et al.，预印本，2026 年 11 月，[arXiv:2611.17775](https://arxiv.org/abs/2611.17775)）针对隐动作（latent action）提醒：对未来预测的提升可能来自当前状态、回合进度或任务身份，而不是动作本身；下面的估计量正是一种预测增益，需要同样的负对照。*Robot Data Curation with Mutual Information Estimators*（Hejna et al.，已发表，RSS 2025，[RSS](https://www.roboticsproceedings.org/rss21/p023.html)、[arXiv:2502.08623](https://arxiv.org/abs/2502.08623)）同样用互信息估计给数据打分（在那里是状态与动作之间的互信息），用来为策略而不是为世界模型筛选演示。DisCo（[arXiv:2606.07967](https://arxiv.org/abs/2606.07967)，预印本）把相机跟随差归因于相机表示的纠缠，这是一个需要加以控制的竞争性解释。

**方法。** 在冻结的视频编码器特征上，拟合两个小型的下一特征预测器，一个带动作，一个不带。一次转移的影响就是交叉拟合（cross-fitted）得到的误差之差：

$$
I(s_t, a_t) = \big\lVert g(s_t) - \phi(s_{t+1}) \big\rVert^2 - \big\lVert h(s_t, a_t) - \phi(s_{t+1}) \big\rVert^2 .
$$

下图用一个线性玩具例子说明为什么这个量能预测可控性。专家回合朝着目标前进，因此动作几乎是状态的函数。加入权重衰减（用来代替真实模型的隐式正则化）后，只用专家数据拟合的模型无论给什么动作，预测出的下一状态都几乎相同；十个随机回合可以修复这一点，但前提是它们在数据中占相当大的比例。图中的影响估计是上面那个差值的高斯形式（不带动作与带动作时留出集残差协方差之比的对数的一半，对线性高斯数据而言它等于 $I(a; s' \mid s)$），而且是在训练任何模型之前算出的。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-action-influence.svg" width="100%" caption="为什么可控性取决于数据（使用线性世界模型 s' = A s + B a 的 NumPy 玩具例子）。专家回合几乎确定性地朝目标 g 前进（灰色路径），因此动作几乎是状态的函数；随机回合则独立地改变动作。左：从黑色状态出发，八个指令动作分别通向各箭头的尖端。用权重衰减（$\lambda = 10^{-3}$）在 100 个专家回合上拟合的模型，无论动作如何都预测出几乎相同的下一状态（橙色）；加入 10 个随机回合即可修复（紫色圆环）。右上：反事实动作遵循误差随专家回合数 $N$ 的变化（10 次运行的中位数与四分位数）。没有权重衰减时，仅凭专家数据最终也能辨识出 B（10 个回合时 0.28，30 000 个时 0.005）；有权重衰减时，只用专家数据的模型在任何数据规模下都忽略动作（约 1.1），而同样的 10 个随机回合只有在占数据相当大比例时才有帮助（10 个专家回合时 0.02，30 000 个时 0.97）。右下：每个数据集的动作影响，即在给定当前状态时，动作所携带的关于下一状态的信息量的估计，在任何训练之前算出：专家数据为 0.24 nats；随着专家数据把随机回合稀释，它从 3.75 降到 0.31。加了正则化的误差曲线与它反向变化。" %}

在按已知比例混合的专家、带噪专家和随机操作数据的模拟数据上进行验证。然后按场景、任务阶段（接近、接触、搬运）和动作维度审计两个公开数据集，并在相同规模和训练步数下比较五个子集：全量、随机、状态匹配的随机、影响最高、仅专家。

**第一个实验（5 周，2–4 块 GPU）。** 先做模拟的混合数据；然后基于预先计算的特征审计两个数据集，并在其中一个上用一个小型隐空间世界模型做五个子集的比较，使五次训练（含多个随机种子）能放进预算。

**指标与假设。** 数据集级的影响与独立测量的可控性（恢复出的末端执行器位姿）之间的秩相关高于 0.7，并且影响最高的 20% 子集胜过状态匹配的随机子集。如果相关性接近零，则该假设被证伪。

**风险。** 这类估计器可能偏爱视觉上繁杂的转移；已知比例混合数据上的测试就是把关手段。原作者自己也提到了离线筛选，所以被抢先的风险很高。**投稿目标：** CoRL 或 RSS 2027。

### 想法 6. 它能记住多少个房间？世界模型记忆的容量曲线

**构想。** 记忆论文只在一种或少数几种固定的绕行长度上报告回忆准确率（recall）；本次检索没有找到哪篇论文系统地改变需要记住的信息量。用程序化方法生成信息量已知的多房间世界，把一次游览作为真值上下文输入模型，随着世界变大测量回忆准确率，并与一个从未见过这些房间的模型比较。这样，容量就可以用房间数来表述，也可以用每个记忆 token 的比特数来表述。

**证据。** GIM-World 把任意长度的历史压缩成固定数量的 token，并且只在一个合成基准上做了评测。据作者所述，MemLearner 的记忆随生成时长线性增长。OctWorld 和 Persistent Planar Memory 是在它们碰巧达到的规模上做比较的。在感知方面，Cambrian-S（Yang et al.，已发表，ICLR 2026，[OpenReview](https://openreview.net/forum?id=rBFDvZu6pb)、[arXiv:2511.04670](https://arxiv.org/abs/2511.04670)）报告，空间回忆准确率从 10 分钟视频上的 38.3% 降到 60 分钟视频上的 6.0%。

**空白与最接近的工作。** Echo-Memory（[arXiv:2606.09803](https://arxiv.org/abs/2606.09803)，预印本；第 3 篇）在同一个主干和同一个训练数据集上比较各种记忆*设计*（包括其容量），所以本想法改变的是另一个轴，即世界的大小；它发布的代码和检查点是天然的测试平台。WorldTrace（Wu et al.，已接收，NeurIPS 2026，[arXiv:2608.07408](https://arxiv.org/abs/2608.07408)）中的 LoopBench 让回环经过一到三个中间场景，这是现有工作中最接近“规模”这一轴的设置。MIST（[arXiv:2610.23542](https://arxiv.org/abs/2610.23542)，预印本）表明，许多看似记忆失败的情况其实是执行失败，这正是要把游览作为真值提供的原因。

**方法。** $K$ 个房间由走廊相连，每个房间有 $m$ 个可辨认的物体，从大小为 $V$ 的词表中抽取。游览先把每个房间访问一次，然后返回到被探查的房间。如果物体是独立抽取的，这个世界所含的信息量为

$$
B = K\, m \log_2 V \ \text{bits},
$$

而相对于只用先验的下限的回忆准确率，可以换算成保留下来的比特数。扫描 $K \in \\{2, 4, 8, 16, 32\\}$，并在模型允许时扫描记忆 token 的数量。在每个数据点旁边报告存储字节数和每步读取的 token 数。

**第一个实验（6 周）。** 世界生成器，每个 $K$ 生成 30 个世界；一种固定 token 数的记忆，取两种大小（第 1 周先确认两种大小的检查点或训练方案是否现成，否则训练它们就是主要成本）；外加一种帧检索记忆和一种显式 3D 记忆作为案例研究。

**指标与假设。** 一个预注册的主张：对于固定 token 数的记忆，回忆准确率在容量 $K^\star$ 以内一直接近其上限，之后向下限跌落，并且 $K^\star$ 随 token 数量增长。如果无论记忆大小如何，回忆准确率都从 $K = 2$ 起平滑下降，则该主张被证伪。

**风险。** 合成的室内世界对于在游戏数据上训练的模型来说属于分布外；每类记忆只测一个模型，会把记忆类型和主干的影响混在一起。**投稿目标：** ICCV 2027 或 SIGGRAPH Asia 2027。

### 想法 7. 看见的还是想象的？有没有哪种置信度信号能预测自建 3D 记忆的哪些部分是错的？

**构想。** 一个把自己生成的帧提升到 3D 存储中的世界模型，会把编造的几何与观测到的几何写在一起，然后同时以两者为条件。以扫描数据为参照，检验有没有哪种不确定性信号能把错误的元素排在最前面：一种昂贵的信号（采样补全之间的分歧），对比两种免费的信号（与观测视锥的距离、重建器自身的置信度）。

**证据。** AnchorWeave 的作者认为，像 Spatia 这样的融合重建会把错位固化进记忆，并说明残余误差仍可能被写入他们自己的局部记忆（3.2 节）。Lyra 2.0 保留逐帧几何，但只用它来路由信息，把外观交给生成先验。3.2 节玩具例子中的 3D 检索规则之所以有效，只是因为玩具的几何是精确的。*Schrödinger's Navigator*（He et al.，已接收，CoRL 2026，[arXiv:2512.21201](https://arxiv.org/abs/2512.21201)）在一组想象出的 3D 未来上做规划，并把校准的想象列为未来工作。CaliBench 表明，视频模型的样本多样性并不是一个校准良好的分布，所以样本之间的分歧必须经过检验，而不能想当然。

**空白与最接近的工作。** World-delta（[arXiv:2611.25802](https://arxiv.org/abs/2611.25802)，预印本，2026 年 11 月）在增量式 3D 场景生成中已经把有观测支持的内容与暂定假设区分开来，所以这种划分已经有人做了。它的摘要没有报告以扫描数据为参照的校准测试，而且它整合的是新的真实图像，而不是视频模型自己生成的帧。FoundationCov（[arXiv:2611.39478](https://arxiv.org/abs/2611.39478)，预印本）为前馈几何模型加入了协方差：这是一个候选的免费信号。C3（Mei et al.，预印本，2025 年 12 月，[arXiv:2512.05927](https://arxiv.org/abs/2512.05927)）训练视频模型为每个生成帧输出稠密且经过校准的置信度，在有代码可用时，这是一个可以加入比较的模型自带信号。

**方法。** 把每个记忆元素标记为观测的、生成的，或生成后得到确认的。在扫描过的室内场景上，给一条“先生成再提升”的管线提供少量真实视图，沿一条固定路径采样 $K = 8$ 个补全，用同一个前馈重建器提升它们，再与扫描数据比较。按每种信号对元素排序，画出**稀疏化曲线**（sparsification curves）：去掉最不确定的那一部分，画出剩余的误差。误差只在输入视图或后续视图能确定几何的地方计算，因此对从未见过的区域给出一个合理但不同的补全，不会被判为错误。

**第一个实验（6 周）。** 50 个扫描场景和三种信号；只有当某种信号胜出时，才在 100 个闭合回环上测试写入门控（write gate）。

**指标与假设。** 稀疏化曲线下的面积。主张：样本分歧加上重投影一致性得到的面积低于两种免费信号，且差值的场景级 bootstrap 区间不包含零。打平也是有用的结果，因为这样就可以省掉 $K$ 倍的计算。

**风险。** 打平的可能性相当大。显式记忆模型的开源代码可能不完整。**投稿目标：** ICCV 2027 或 3DV 2028。

### 想法 8. 场景变了，概率会跟着变吗？引导与选择下的条件校准

**构想。** 渲染一些参数化场景，其结果的概率是某个*可见*参数的已知函数（高尔顿板的倾角、小球在楔形顶上方释放时的偏移量）。测量模型给出的结果频率是否遵循这个函数，以及无分类器引导（classifier-free guidance）和 best-of-N 选择对这些频率有什么影响。

**证据。** CaliBench 以闭式参考分布为基准，检验了六个图像到视频系统的边缘结果频率，它的附录还对一个模型在一个场景上扫描了无分类器引导的强度。Uncertainty DMD 记录了少步学生模型中的多样性坍缩。DeltaTok 的作者指出，best-of-many 训练没有分布层面的目标。Physics-IQ Verified 排行榜的前四名都用 WMReward 做 best-of-N 选择（4.1 节）。Self Forcing 让人可以在开放权重上复现教师-学生阶梯。

**空白与最接近的工作。** *What One Sample Cannot See*（[arXiv:2611.25632](https://arxiv.org/abs/2611.25632)，预印本，2026 年 11 月）已经表明，更少的去噪步数会减小未来之间的差异，并可能提高物理分数。这抢先回答了步数的问题。条件化的问题也有确定性的先例：GeoFlip（Li et al.，预印本，2026 年 10 月，[arXiv:2610.42002](https://arxiv.org/abs/2610.42002)）检验首帧几何的改变是否会翻转结果，PhysResponse（[arXiv:2611.24419](https://arxiv.org/abs/2611.24419)，预印本）报告模型很少能复现一对临界转变两侧的两种结果。CaliBench 的作者把参考分布刻意偏斜的场景列为未来工作，而他们的引导强度扫描只涉及一个模型和一个场景。因此，本想法建立在本次检索没有找到的部分之上：结果的*概率曲线*如何随一个可见参数变化，以及在同一族开放权重上的引导和选择这两个环节。

**方法。** 对于参数 $\theta$，模拟器通过 $10^4$ 次运行给出参考结果概率 $p\_{\mathrm{ref}}(\theta)$；模型通过 100 到 200 个样本给出 $p\_{\mathrm{model}}(\theta)$。两个分数：

$$
\mathrm{TV}(\theta) = \tfrac12 \sum_{o} \big\lvert p_{\mathrm{model}}(o \mid \theta) - p_{\mathrm{ref}}(o \mid \theta) \big\rvert,
\qquad
\text{slope ratio} = \frac{\partial p_{\mathrm{model}} / \partial \theta}{\partial p_{\mathrm{ref}} / \partial \theta}.
$$

一个模型可能平均全变差（total variation）很小，而斜率比接近零：整体的结果比例是对的，但场景改变时它保持不变。无法判读的样本单独算作一类结果，因此管线中的某个环节不能靠渲染失败来显得校准良好。

**第一个实验（4 周，2–4 块 GPU）。** 四个场景，每个取三个参数值；一对开放的教师-学生模型；教师模型取三个引导强度（guidance scale）；第一轮每个单元 100 个样本，共约 5,000 段短视频，选择环节通过对样本重新分组来模拟。

**指标与假设。** 即使在边缘分布（marginals）看起来校准良好的地方，条件斜率也不到参考斜率的一半；全变差随引导强度增大，在由物理评判者做选择时还会再次增大。

**风险。** 模型可能根本无法渲染这些场景，这会把校准和能力混为一谈；一小组实拍的对照视频会有帮助。CaliBench 的作者已把偏斜参考分布的扩展列为未来工作，所以被抢先的风险很高。**投稿目标：** NeurIPS 2027 Datasets and Benchmarks 或 TMLR。

### 想法 9. 烘焙的光照会过时：对生成漫游视频中不一致性的辐射度分解

**构想。** 把生成的漫游视频提升到 3D 时，帧与帧之间的光度不一致会变成漂浮物（floaters）和接缝。在扫描几何上测量：每个表面点的颜色方差中，有多少可以由类相机效应（逐帧的增益和白平衡）、空间变化的色调和视角相关性来解释；并检验在提升之前去掉前两者，能否改善留出视图的质量。

**证据。** Lyra 2.0 的作者指出，视频模型可能复现其训练采集数据（DL3DV）中的曝光变化，而这类光度不一致可能在前馈高斯重建中造成伪影。WorldExplorer（Schneider et al.，已发表，SIGGRAPH Asia 2025，[DOI](https://doi.org/10.1145/3757377.3763946)、[arXiv:2506.01799](https://arxiv.org/abs/2506.01799)）报告闪烁会导致漂浮物。OmniX（Huang et al.，已发表，ECCV 2026，[DOI](https://doi.org/10.1007/978-3-032-37271-0_30)、[arXiv:2510.26800](https://arxiv.org/abs/2510.26800)）为全景场景预测 PBR 材质，但金属度的预测较弱。DAGS（已发表，SIGGRAPH Asia 2026 Technical Communications，[DOI](https://doi.org/10.1145/3829339.3847818)、[arXiv:2610.02567](https://arxiv.org/abs/2610.02567)）报告了生成式渲染中残留的高光闪烁。

**空白与最接近的工作。** WildAnySplat（Shaw et al.，已发表，SIGGRAPH Asia 2026，[DOI](https://doi.org/10.1145/3829340.3842323)、[arXiv:2611.31023](https://arxiv.org/abs/2611.31023)）在重建器内部让前馈泼溅对*真实*照片中的光照和 ISP 变化具有鲁棒性。校正模型是借来的：Lyra 2.0 的作者把 PPISP（Deutsch et al.，已发表，CVPR 2026，[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Deutsch_PPISP_Physically-Plausible_Compensation_and_Control_of_Photometric_Variations_in_Radiance_CVPR_2026_paper.html)、[arXiv:2601.18336](https://arxiv.org/abs/2601.18336)）列为一种补救办法，而用于辐射场的逐视角双边网格（bilateral grid）来自 *Bilateral Guided Radiance Field Processing*（Wang et al.，已发表，SIGGRAPH 2024 / ACM TOG 43(4)，[arXiv:2406.00448](https://arxiv.org/abs/2406.00448)）；两者都是为真实采集数据设计的。本次检索没有找到对*生成*视频的不一致性相对于真实采集有多大、其中哪一部分可以校正的测量。

**方法。** 以扫描场景中一张真实的第一帧为条件，让开放的相机可控模型沿一条录制好的路径生成视频，把各帧配准到扫描数据上，并按表面点 $p$ 和帧 $f$ 收集颜色样本 $c\_{p,f}$。拟合一个层级模型：

$$
c_{p,f} \approx G_f\, a_p \;\;\to\;\; G_f(u_{p,f})\, a_p \;\;\to\;\; G_f(u_{p,f})\, a_p(\omega_{p,f}),
$$

也就是先用逐帧的 $3 \times 3$ 增益与白平衡矩阵 $G\_f$，然后是随图像位置 $u$ 变化的版本（双边网格），再是随方向 $\omega$ 变化的视角相关外观。报告每一层所解释的方差和残差，并以曝光行为相匹配的真实采集作为对照。

**第一个实验（5 周，只需推理）。** 40 个扫描场景，两到三个开放模型；然后在一个前馈高斯重建器之前加入校正。

**指标与假设。** 配准点上的颜色方差至少是匹配的真实采集的两倍；逐帧校正能消除超出部分的一半以上；在提升之前校正，至少能使留出视图的 PSNR 提高 0.5 dB。

**风险。** 配准只在几何上稳定的推演上才能成功（幸存者偏差，需要报告）。鲁棒的重建器可能已经吸收了这些变化；即便如此，测量结果本身仍然成立。**投稿目标：** SIGGRAPH Asia 2027 或 Eurographics 2028。

### 想法 10. 生成的 3D 场景中，哪些缺陷会损害机器人学习？

**构想。** 生成的场景是按渲染质量和稳定性检查来评判的，但在具身智能中，它们的用途是训练策略。先测量开放生成器实际会产生哪些缺陷，再把这些缺陷按校准过的剂量注入干净的交互式场景，测量策略迁移的效果。

**证据。** 3.3 节中的 CoRL 2026 研究（真实成功率从 21.7% 到 75%，仅限抓取与放置）。REST3D 和 S4R（Dou et al.，已发表，ACM TOG 45(6)，[DOI](https://doi.org/10.1145/3842510)、[arXiv:2609.20524](https://arxiv.org/abs/2609.20524)）修复稳定性和相互穿透，并用物理有效性指标而不是策略结果来验证。PolaRiS 只用简单的系统辨识就达到 $r = 0.83$，说明有些缺陷是可以容忍的。WorldGen 的世界是静态的。

**空白与最接近的工作。** YUBI-Real2Sim（[arXiv:2610.17521](https://arxiv.org/abs/2610.17521)，预印本）测量泼溅伪影如何影响策略*评估*；其作者指出，这些结果还不能给出通用的场景验收准则。它涵盖的是重建的视觉伪影，而不是生成场景的物理缺陷，也不涉及训练价值。

**方法。** 第 1 步，统计：在一组固定的提示词上运行两到三个开放场景生成器，测量碰撞网格（collision mesh）误差、尺度误差、摩擦与质量相对于同类物体典型值的误差（生成的物体没有真值）、铰接（articulated）部件被融合成刚体的比例，以及纹理与光照误差。第 2 步，注入：把每种缺陷以覆盖实测范围的四个幅度，单独或成对地施加到干净的手工制作场景中。第 3 步：在有缺陷的副本中用标准的视觉随机化训练策略，并在干净场景以及使用不同物理引擎的第二个模拟器中评估（[具身智能第 3 篇]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})）。

**第一个实验（6 周）。** 在 50 个场景上统计缺陷；三种技能、五种缺陷、四个剂量，外加三组缺陷对：在 GPU 并行模拟器上进行约 70 次短训练。

**指标与假设。** 在实测的中位剂量下，至少有一种几何或物理缺陷使迁移成功率下降超过 10 个百分点，而外观缺陷造成的下降不到 3 个百分点；至少有一对缺陷的危害大于两者单独危害之和。六周之后的后续实验再检验：一个拟合出的缺陷分数，在按训练价值为 30 个留出的生成场景排序时，是否比渲染指标更准确。

**风险。** “在随机化下物理比外观更重要”几乎是仿真到现实（sim-to-real）领域的老生常谈，所以新颖性在于实测的剂量和缺陷之间的交互作用。仿真到仿真的迁移不一定能反映硬件上的情况。**投稿目标：** SIGGRAPH Asia 2027 或 CoRL 2027。

### 落选的想法

有十三个候选没有入选。其中有启发意义的几个是被别人抢先做了：在共享主干上比较各种记忆设计（Echo-Memory）、去噪步数对结果多样性的影响（*What One Sample Cannot See*），以及若干关于动态记忆写入策略的想法，这些方向都已被 2026 年的预印本占据。教训是：**一个只需推理的干净想法，半衰期只有几个月**。开始动手的那一周，请再查一遍 arXiv。

## 7. 如何开始

给读完第 1–5 篇的读者的**阅读顺序**：

1. *评测。* 先读 World-in-World，再读 Flip Test 和 CaliBench：了解“好”不意味着什么。
2. *记忆。* Spatia 或 OctWorld（显式）、MemLearner（学习得到的读出）、ReMind（动态），然后读 AnchorWeave 了解反方论点。
3. *JEPA 路线。* LeWorldModel、分层规划，然后读 RC-aux 和 DRILL，了解预测与规划之间的差距。
4. *机器人。* Cosmos Policy 与 Fast-WAM 对照着读；Action Influence Maximization；PolaRiS 与 AnyRank 对照着读。
5. *面向图形学。* Lyra 2.0、WorldGen、Matrix-Game 4.0，以及那篇用生成的 3D 世界做强化学习的 CoRL 2026 论文。

**资源。**

- 可以用关键词“world model”浏览的论文集：[ICML 2026（PMLR 306）](https://proceedings.mlr.press/v306/)、[CVPR 2026 开放获取](https://openaccess.thecvf.com/CVPR2026?day=all)、[NeurIPS 2025 论文集](https://proceedings.neurips.cc/paper_files/paper/2025)、[RSS 论文集](https://www.roboticsproceedings.org/)。
- arXiv API（[export.arxiv.org](https://export.arxiv.org/api/query?search_query=all:%22world+model%22&max_results=5)）会返回标题、作者，以及作者在其中声明接收信息的备注字段。本文的状态标注以它为起点；论文出现在上述论文集中时，又与论文集做了核对。
- 本博客为这个系列准备的阅读清单，即网站仓库中的 `docs/reading-lists/world-models.md`。

**动手试试。** 本站首页的 XPBD 布料演示（[交互实验室]({{ '/' | relative_url }}#lab)）就是想法 3 中合规与可拉伸的对照：刚度高的布料让沿网格线的距离保持在静止长度及以下，柔度高的布料则不然。旁边的 Gaussian World 演示，正是想法 9 要把漫游视频提升进去的那种小型显式世界。

## 代表性论文

| 论文 | 发表 | 年份 | 链接 | 为什么重要 |
| --- | --- | --- | --- | --- |
| World-in-World: World Models in a Closed-Loop World (Zhang et al.) | ICLR（口头报告） | 2026 | [arXiv:2510.18135](https://arxiv.org/abs/2510.18135)、[OpenReview](https://openreview.net/forum?id=yDmb7xAfeb) | 以任务成功率而非视觉质量作为分数 |
| Self Forcing: Bridging the Train-Test Gap in Autoregressive Video Diffusion (Huang et al.) | NeurIPS（spotlight） | 2025 | [arXiv:2506.08009](https://arxiv.org/abs/2506.08009)、[NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f4823f831af67a3ef15e41a85434422a-Abstract-Conference.html) | 实时因果视频模型的基础配方 |
| WorldPlay: Towards Long-Term Geometric Consistency for Real-Time Interactive World Modeling (Sun et al.) | ICML | 2026 | [arXiv:2512.14614](https://arxiv.org/abs/2512.14614)、[PMLR](https://proceedings.mlr.press/v306/sun26az.html) | 带重建式上下文记忆的实时交互式生成 |
| Beyond Pixel Histories: World Models with Persistent 3D State (Garcin et al.) | ICML | 2026 | [arXiv:2603.03482](https://arxiv.org/abs/2603.03482)、[PMLR](https://proceedings.mlr.press/v306/garcin26a.html) | 以隐空间 3D 场景作为世界模型的状态 |
| WorldCompass: Reinforcement Learning for Long-Horizon World Models (Wang et al.) | ICML | 2026 | [arXiv:2602.09022](https://arxiv.org/abs/2602.09022)、[PMLR](https://proceedings.mlr.press/v306/wang26iu.html) | 强化学习后训练；指出不存在漂移指标 |
| Spatia: Video Generation with Updatable Spatial Memory (Zhao et al.) | CVPR | 2026 | [arXiv:2512.15716](https://arxiv.org/abs/2512.15716)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Zhao_Spatia_Video_Generation_with_Updatable_Spatial_Memory_CVPR_2026_paper.html) | 在生成帧上用 SLAM 更新的点云记忆 |
| OctWorld: Long-Range World-Consistent Video Generation with Octree-Based 3D Mapping (Lv et al.) | ECCV | 2026 | [arXiv:2609.03919](https://arxiv.org/abs/2609.03919)、[DOI](https://doi.org/10.1007/978-3-032-37595-7_16) | 自适应八叉树 TSDF 记忆 |
| AnchorWeave: World-Consistent Video Generation with Retrieved Local Spatial Memories (Wang et al.) | ECCV | 2026 | [arXiv:2602.14941](https://arxiv.org/abs/2602.14941) | 用局部记忆取代单一的融合重建 |
| MemLearner: Learning to Query Context memory for Video World Models (Yu et al.) | ECCV | 2026 | [arXiv:2606.31734](https://arxiv.org/abs/2606.31734) | 学习得到的记忆读出 |
| Teaching Video Generators to Remember: Eliciting Dynamic Memory for Out-of-Sight State Evolution (ReMind, Xu et al.) | NeurIPS（已接收） | 2026 | [arXiv:2605.25333](https://arxiv.org/abs/2605.25333) | 在视野之外演化的动态状态 |
| Lyra 2.0: Explorable Generative 3D Worlds (Shen et al.) | SIGGRAPH Asia | 2026 | [arXiv:2604.13036](https://arxiv.org/abs/2604.13036)、[DOI](https://doi.org/10.1145/3829340.3842309) | 提升到 3D 的长漫游；几何只用于路由 |
| WorldGen: From Text to Traversable and Interactive 3D Worlds (Wang et al.) | CVPR | 2026 | [arXiv:2511.16825](https://arxiv.org/abs/2511.16825)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_WorldGen_From_Text_to_Traversable_and_Interactive_3D_Worlds_CVPR_2026_paper.html) | 以导航网格为条件、引擎就绪的场景生成 |
| Scaling Sim-to-Real VLA Reinforcement Learning with Generative 3D Worlds (Choi et al.) | CoRL（已接收） | 2026 | [arXiv:2603.18532](https://arxiv.org/abs/2603.18532) | 在 100 个生成场景中对 VLA 做仿真到现实的强化学习（真实成功率从 21.7% 升至 75%） |
| LeWorldModel: Stable End-to-End Joint-Embedding Predictive Architecture from Pixels (Maes et al.) | NeurIPS（已接收） | 2026 | [arXiv:2603.19312](https://arxiv.org/abs/2603.19312) | 只有两个损失项的 JEPA 世界模型 |
| Hierarchical Planning with Latent World Models (Zhang et al.) | CoRL（已接收） | 2026 | [arXiv:2604.03208](https://arxiv.org/abs/2604.03208) | 在真实机器人上的多尺度隐空间规划 |
| DRILL: Training World Models to Improve Policies, Not Predict Pixels (Kang et al.) | NeurIPS（已接收） | 2026 | [arXiv:2610.30814](https://arxiv.org/abs/2610.30814) | 面向决策的训练目标 |
| The Surprising Difficulty of Search in Model-Based Reinforcement Learning (Chang et al.) | ICML | 2026 | [arXiv:2601.21306](https://arxiv.org/abs/2601.21306)、[PMLR](https://proceedings.mlr.press/v306/chang26a.html) | 即使模型完美，搜索也可能有害 |
| Cosmos Policy: Fine-Tuning Video Models for Visuomotor Control and Planning (Kim et al.) | ICLR | 2026 | [arXiv:2601.16163](https://arxiv.org/abs/2601.16163)、[OpenReview](https://openreview.net/forum?id=wPEIStHxYH) | 视频模型同时充当策略、规划器和价值函数 |
| Fast-WAM: Do World Action Models Need Test-time Future Imagination? (Yuan et al.) | NeurIPS（已接收） | 2026 | [arXiv:2603.16666](https://arxiv.org/abs/2603.16666) | 视频只作为训练信号 |
| RISE: Self-Improving Robot Policy with Compositional World Model (Yang et al.) | RSS | 2026 | [arXiv:2602.11075](https://arxiv.org/abs/2602.11075)、[RSS](https://www.roboticsproceedings.org/rss22/p012.html) | 在想象中为 VLA 做同策略强化学习 |
| Interactive World Simulator for Robot Policy Training and Evaluation (Wang et al.) | RSS | 2026 | [arXiv:2603.08546](https://arxiv.org/abs/2603.08546)、[RSS](https://www.roboticsproceedings.org/rss22/p018.html) | 在学到的模型内部遥操作 |
| Training Controllable World Models via Action Influence Maximization (Bateman et al.) | CoRL（已接收） | 2026 | [arXiv:2610.27387](https://arxiv.org/abs/2610.27387) | 可控性的数据上界 |
| DreamDojo: A Generalist Robot World Model from Large-Scale Human Videos (Gao et al.) | ICML | 2026 | [arXiv:2602.06949](https://arxiv.org/abs/2602.06949)、[PMLR](https://proceedings.mlr.press/v306/gao26q.html) | 人类视频预训练；实验室内的策略评估 |
| PolaRiS: Scalable Real-to-Sim Evaluations for Generalist Robot Policies (Jain et al.) | RSS | 2026 | [arXiv:2512.16881](https://arxiv.org/abs/2512.16881)、[DOI](https://doi.org/10.15607/RSS.2026.XXII.062) | 在多样化场景上对评估器的独立检验 |
| AnyRank: Reliable Anytime Policy Ranking via Sequential Testing (Badithela et al.) | CoRL（已接收） | 2026 | [arXiv:2610.14603](https://arxiv.org/abs/2610.14603) | 推演作为先验，硬件试验作为最终裁决 |
| WorldLens: Full-Spectrum Evaluations of Driving World Models in Real World (Liang et al.) | CVPR（口头报告） | 2026 | [arXiv:2512.10958](https://arxiv.org/abs/2512.10958)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Liang_WorldLens_Full-Spectrum_Evaluations_of_Driving_World_Models_in_Real_World_CVPR_2026_paper.html) | 五个方面的驾驶基准；没有模型全面胜出 |
| Inference-time Physics Alignment of Video Generative Models with Latent World Models (WMReward, Yuan et al.) | CVPR | 2026 | [arXiv:2601.10553](https://arxiv.org/abs/2601.10553)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Yuan_Inference-time_Physics_Alignment_of_Video_Generative_Models_with_Latent_World_CVPR_2026_paper.html) | 用 JEPA 充当像素生成器的物理评判者 |
| CaliBench: Are the Stochastic Dynamics of Video World Models Physically Calibrated? (Sadeghi et al.) | TMLR | 2026 | [arXiv:2608.16829](https://arxiv.org/abs/2608.16829)、[OpenReview](https://openreview.net/forum?id=rWE29rkvDz) | 以闭式参考分布检验结果分布的校准 |
| The Flip Test: Video World Models Fail to Learn the World State (Luo et al.) | 预印本 | 2026 | [arXiv:2611.19822](https://arxiv.org/abs/2611.19822) | 针对世界状态的最小对比对 |
| From Kepler to Newton: Inductive Biases Guide Learned World Models in Transformers (Liu et al.) | ICML | 2026 | [arXiv:2602.06923](https://arxiv.org/abs/2602.06923)、[PMLR](https://proceedings.mlr.press/v306/liu26aj.html) | 预测是必要条件，而非充分条件 |
| Matrix-Game 4.0: Harnessing Video Models for Real-Time Playable Game Worlds (Zhang et al.) | 预印本 | 2026 | [arXiv:2610.27999](https://arxiv.org/abs/2610.27999) | 引擎保存状态，视频模型负责渲染 |
| Cosmos 3: Omnimodal World Models for Physical AI (NVIDIA) | 预印本 | 2026 | [arXiv:2606.02800](https://arxiv.org/abs/2606.02800) | 开放全模态模型的技术报告 |

## 练习

1. **推演误差界。** 用 4.2 节的误差界，取 $\varepsilon = 0.01$，分别对 $L = 1.05$、$L = 1$ 和 $L = 0.95$ 计算 $k = 100$ 时的 $e\_k$。要让 $L = 1.05$ 的模型在这个时程上与 $L = 0.95$ 的模型持平，$\varepsilon$ 必须缩小到原来的几分之一？
2. **零假设评估器。** 在 3.8 节的代码中，把任务难度的离散程度从 1.5 改为 0.3，再运行一次。零假设评估器的相关系数会怎样变化？为什么？然后设计一个基准，使不看动作的评估器无法超过 $r = 0.2$。
3. **真实试验当量。** 一个评估器与真实结果的回合级相关系数为 $\rho = 0.6$。你负担得起 50 次硬件试验。借助想法 4 中的控制变量和大量想象推演，这最多相当于多少次试验？$\rho$ 达到多少才能使有效样本量翻倍？
4. **容量。** 一个世界有 $K = 16$ 个房间，每个房间有 $m = 4$ 个物体，取自大小为 $V = 64$ 的词表。它包含多少比特？如果一个模型能正确回忆 70% 的物体，而只用先验的下限是 5%，请粗略估计保留下来的比特数，并说明你所做的假设。

<details markdown="1"><summary>提示</summary>

1：约为 26.1、1.0 和 0.199；缩小的倍数约为 131。3：$50 / (1 - 0.36) \approx 78$；要翻倍需要 $\rho \approx 0.71$。4：$B = 16 \cdot 4 \cdot 6 = 384$ 比特；把相对下限的提升 $(0.70 - 0.05)/(1 - 0.05) \approx 0.68$ 当作真正被存储的物体比例，得到约 263 比特。

</details>

**接下来：** 本文为 2026 年的世界模型系列收尾。3.5 节和 3.8 节中机器人方面的内容将在[具身智能]({{ '/blog/category/embodied-ai/' | relative_url }})系列中继续；每月的后续进展会刊登在[论文速递]({{ '/blog/category/paper-digest/' | relative_url }})中。
