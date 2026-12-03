---
layout: post
title: "论文速递｜2026 年 11–12 月：接受检验的世界模型、可编辑的光照与面向机器人的仿真器"
date: 2026-12-03 12:00:00+0900
description: "论文速递第 02 期：2026 年 11 月 3 日至 12 月 2 日首次发布于 arXiv 的 42 篇经过核实的论文，分六个类别，每篇说明它做什么、怎么做、新在哪里，以及与计算机图形学的联系；另有五个深入解析，配有用 NumPy 计算的图。"
categories: paper-digest
tags: [paper-digest, graphics, real-time-rendering, 3dgs, world-models, embodied-ai, xr]
series: paper-digest
series_order: 2
toc:
  sidebar: left
related_posts: false
---

## 关于本期

这是**论文速递**的第二期。它是一个按日期出刊的专栏，与本博客的学习系列并行。学习系列（[图形学]({{ '/blog/2026/graphics-01-roadmap-and-math/' | relative_url }})、[神经渲染]({{ '/blog/2026/neural-rendering-01-cameras-and-multiview-geometry/' | relative_url }})、[图形引擎]({{ '/blog/2026/graphics-engine-01-anatomy-of-an-engine/' | relative_url }})、[世界模型]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }})、[具身智能]({{ '/blog/2026/embodied-ai-01-robotics-foundations/' | relative_url }})）讲解基础，速递则展示研究者在过去一个月里用这些基础做了什么；[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }})覆盖的是 10 月 1 日至 11 月 2 日。

**时间窗口与日期标记。** 本期收录**首个版本**于 **2026 年 11 月 3 日至 12 月 2 日**之间发布在 arXiv 上的论文（按首个版本的 UTC 日期计）。入选论文中最早的一篇首次发布于 11 月 3 日（条目 8），最晚的发布于 12 月 2 日（条目 7 和 42）。本期编写于 **2026 年 12 月 3 日**，下文所有状态都以该日期为准。论文之后若被录用，这里的状态就会过时。第 01 期的论文不会再次出现：第 01 期所有论文的 arXiv 编号都以 2610 开头，本期的则都以 2611 或 2612 开头。

**选文方法。** 我通过 arXiv API 拉取了窗口内 cs.GR、cs.CV、cs.RO、cs.HC、cs.LG 和 cs.AI 的完整列表，外加 eess.IV、cs.MM 等较小的相邻类别：总计超过 15,000 篇论文，其中只有 176 篇属于 cs.GR。我又在所有类别上做了关键词检索，检索词包括高斯泼溅（Gaussian splatting）、辐射场（radiance field）、世界模型、JEPA、视觉-语言-动作（vision-language-action）、人形机器人、虚拟现实、触觉（haptics）、路径追踪、光传输等；随后给结果打分，阅读了每个类别中得分最高的论文的标题，以及其中注明了会议或期刊的论文的 arXiv 备注（SIGGRAPH Asia 2026、NeurIPS 2026、CoRL 2026、EGSR 2026、HPCA 2027、ACM TOG、IEEE TVCG、Science Robotics 等），并在摘要页上逐一核查了 108 篇候选论文，每个类别 18 篇。我保留了 **42 篇，每个类别 7 篇**，优先顺序为：

1. 重要性：带来新能力，或结果明显更强；
2. 被顶级会议或期刊录用；
3. 开源代码或数据；
4. 与图形学、三维视觉、AR/VR、人机交互、世界模型和具身智能的相关性。

**核实了什么。** 2026 年 12 月 3 日，我为每个条目打开了 arXiv 摘要页和 arXiv API 记录，核对了标题、完整作者列表、提交历史中首个版本的日期、后续版本、备注、期刊引用（journal reference）和 Related DOI 字段。七个 DOI 都能在 doi.org 上解析。九个代码仓库于同一天在 GitHub 上打开过；每个仓库或由 arXiv 记录给出链接，或在论文正文中写明。项目页大多托管在 github.io 上，这一次无法从我的构建环境中打开，因此所有项目页链接都取自 arXiv 记录或论文本身，没有打开过。本期不给出作者单位。数字一律以“作者报告……”的形式引用。各条目的概述由我撰写：它们根据论文摘要和正文写成，没有照抄；简短的概述不能代替阅读原文。

**状态标签。** “SIGGRAPH Asia 2026（已录用）”之类的标签来自 arXiv 备注、期刊引用或 Related DOI。“已发表”（条目 1 和 32）和“已在线发表”（条目 42）沿用 arXiv 备注的措辞。条目 9 的备注没有注明会议或期刊；它的标签“ACM Transactions on Graphics 第 45 卷”来自 Related DOI 和该论文的 Semantic Scholar 记录。“预印本”表示未注明会议或期刊，并不表示被拒稿。预印本尚未经过同行评审。

**如何阅读一个条目。** 每个条目分四部分：*它做什么*；*它怎么做*（关键思想，研究生水平）；*新在哪里*（与已有工作相比）；*与 CG 的联系*：它使用或改变了哪种表示、渲染、几何、仿真、动画或交互思想，并链接到本博客中讲解相关背景的章节。有五个条目（4、11、15、27 和 34）另附**深入解析**：一个算例、一张用 NumPy 计算的图和一小段可以运行的代码。五张图都是我自己的计算结果，不是论文的数据；条目 27 和 34 的图基于玩具模型（toy model）。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-overview.svg" localized="true" width="85%" caption="本期一览。每根条形统计一个类别的条目数。深色部分是已被会议或期刊录用或已经发表的论文（条形内的数字），依据 2026 年 12 月 3 日的 arXiv 记录；浅色部分是预印本。每个三角形画在所属类别的条形正上方，标记一篇在条目中链接了代码仓库的论文。神经渲染（七篇中五篇）和引擎（四篇）的录用最多；世界模型论文全部是预印本，却带来了九个代码仓库中的四个。" %}

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-timeline.svg" caption="窗口时间线。每个圆点是一篇论文，横坐标是它在 arXiv 首个版本的日期（UTC），每个类别一条泳道（GFX 图形学，ENG 引擎与实时，NR 神经渲染，WM 世界模型，EAI 具身智能，XR 人机交互/XR）。数字是本文使用的条目编号。请看月份的两端：前四天（11 月 3 日至 6 日）有九篇论文，其中六篇属于世界模型和具身智能；11 月 25 日至 29 日有十二篇，其中七篇属于图形学和神经渲染。" %}

### 浏览本期

下面的交互式浏览器包含全部 42 个条目。可以按类别或按与计算机图形学的联系筛选，沿时间线拖动，点击论文即可阅读摘要并打开链接。

{% include widget.liquid name="paper-digest-explorer-02" height="640" caption="交互式浏览器。点击类别标签只显示该类别（再点其他标签可以叠加类别，点“全部”复位）。点击 *渲染* 等 CG 关联标签，只保留涉及该方面的论文。点击或在圆点上拖动来选中论文；卡片会显示本页中的摘要，并给出论文、代码、项目页或 DOI 的链接，以及正文条目的链接。" %}

## 1. 图形学

渲染、几何、物理仿真、动画与成像。本月有几篇图形学论文在为**其他求解器和机器人搭建基础设施**：面向几何处理中稀疏线性系统的 GPU 多重网格（multigrid）框架（条目 2）、面向机器人推演（rollout）的批量接触仿真（6），以及认证三维资产可交互的物理测试（7）。体积肌肉被引入了学习型运动控制器（3），一篇单一作者的理论论文厘清了共旋（corotated）海森矩阵（Hessian）中的两处除法哪一处才是真正的奇点（4，下文有深入解析）。两篇论文让光变得可测量或可编辑：偏振环境贴图（1），以及重建出的半透明物体内部可编辑的散射介质（5）。背景知识见[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})、[几何处理]({{ '/blog/2026/graphics-08-geometry-processing/' | relative_url }})和[基于物理的渲染]({{ '/blog/2026/graphics-04-physically-based-rendering/' | relative_url }})。

### 1. [Real-world Polarimetric Environment Map Dataset](https://arxiv.org/abs/2611.21334) {#pd-01}

*Yonghee Oh 等（4 位作者，含 Seung-Hwan Baek）· SIGGRAPH Asia 2026 Conference Papers（已发表）· 首次提交 2026-11-16 · [DOI](https://doi.org/10.1145/3829340.3842262) · [项目页](https://yongheeoh.github.io/PolarimetricEnvironmentMap/)*

- **它做什么。** 它提供 100 张真实拍摄的全球面 HDR 环境贴图，每个像素存储入射光的 RGB 斯托克斯向量（Stokes vector），使渲染器可以用自然的*偏振*照明来照亮场景，而不只是用辐射亮度（radiance）。
- **它怎么做。** 作者使用的斯托克斯相机（Stokes camera）是一台带有定制微延迟器（micro-retarder）的 RGB 偏振传感器，能在每个像素上测量线偏振和圆偏振。它安装在电动偏航-俯仰云台上，绕自身的无视差点旋转；在每个角度上，一组包围曝光被合并成一张 HDR 斯托克斯图像。难点在于拼接。线偏振分量 $s\_1$ 和 $s\_2$ 是相对于垂直于每条光线的参考标架定义的，所以如果像颜色那样拼接它们而不对齐标架，测得的偏振角就会出现跳变。作者为每个像素指定一个标架，即由传感器法线到该像素光线的最短旋转所得到的标架，并在 S2L2（Yi 等，2025）中混合各个视图。S2L2 是一种不依赖标架、在所有方向上都连续的斯托克斯表示，因而避开了球面上任何标架场都会在其奇点处产生的伪影。一个定制的 Mitsuba 3 发光体（emitter）插件用这些贴图照亮场景；作者把渲染结果与真实照片进行比较，分析了不同时段和天气下的天空偏振，并在采集到的光照下测试了一种偏振恢复形状（shape-from-polarization）方法。
- **新在哪里。** 现有的环境贴图集只存储辐射亮度，而几乎所有偏振研究都假设照明是非偏振的或合成的。作者称这是首个公开发布的真实全球面 HDR RGB-斯托克斯环境贴图数据集，并报告渲染结果与真实观测高度一致。他们还观察到，在大多数场景中圆偏振可以忽略，因此线偏振相机往往就够用了。论文称数据集和代码发布在项目页上。
- **与 CG 的联系。** 它把基于图像的光照（image-based lighting，见[基于物理的渲染]({{ '/blog/2026/graphics-04-physically-based-rendering/' | relative_url }})第 7 节）从每个方向一个辐射亮度扩展为每个方向一个斯托克斯向量，用穆勒矩阵（Mueller matrix）代替标量 BRDF 值；像[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})（第 5.2 节）中那样的光照探针（light probe），每个颜色通道就得存储四个斯托克斯分量，而不是一个辐射亮度值。那些奇点正是毛球定理（hairy ball theorem）在起作用：球面上不存在处处连续的切标架场；这一约束同样迫使四边形网格划分（quad meshing）所用的[交叉场中出现锥奇点](https://arxiv.org/abs/2611.39518)。

### 2. [ParaBMG: A Parallel Block Multigrid Framework for Large-Scale Evolving Sparse Systems on Unstructured Meshes](https://arxiv.org/abs/2611.27396) {#pd-02}

*Kangbo Lyu 等（6 位作者，含 Minchen Li 和 Tao Du）· 预印本 · 首次提交 2026-11-20*

- **它做什么。** ParaBMG 是一个 GPU 预条件子（preconditioner），面向几何处理中大型、稀疏且*不断演化*的线性系统（在固定网格上、系数随每次求解而变化的泊松型系统），并附带一个包含超过 4 万个此类系统的基准。
- **它怎么做。** 它结合了两类快速 GPU 求解器。多重网格用粗网格校正消除光滑的、遍及整个网格的误差；多层加性 Schwarz（multilevel additive Schwarz，MAS）则通过在小块上的独立求解消除局部误差。在 ParaBMG 中，每一层的一个网格划分同时承担三项任务：它定义几何层次结构的下一个粗层、块 Jacobi 光滑器（smoother）的各个块（即 MAS 式的局部求解），以及矩阵的存储布局。层次结构和划分只在 GPU 上构建一次，并在系数变化时重复使用；粗层矩阵通过预先准备好的算子更新，块逆矩阵就地重新计算，光滑器的阻尼则在每次更新时用一步幂迭代来调整，这步幂迭代把谱估计从一个系统传递到下一个系统。基准来自四条管线的 CUDA 版本（局部网格变形、蒙皮权重、保特征网格滤波，以及通过对平均曲率流做逆向优化实现的网格膨胀）：在 20 个顶点数从 17.7 万到 660 万不等的网格上，共 40,987 次求解。
- **新在哪里。** MAS 是弹性仿真中最先进的 GPU 预条件子，弹性仿真的每个隐式步都类似于一个强屏蔽（strongly screened）系统；而几何处理产生的是弱屏蔽或无屏蔽、具有全网格耦合的系统，此时 MAS 廉价的局部校正已经不够，多重网格的粗网格校正才显出价值。作者报告，相对于强大的通用代数多重网格加速 3.7–7.7 倍，相对于作者自己移植到 GPU 上的领先 CPU 泊松方程多重网格求解器加速 6–105 倍，相对于 MAS 加速 6–96 倍；与 MAS 相比，粗网格校正使迭代次数减少了一个数量级。在三个交互式应用（网格编辑、纹理放置和蒙皮权重）中，他们报告相对于在 CPU 上运行的公开参考实现分别加速 15.15 倍、6.48 倍和 184.56 倍；在 RTX 5080 上，后端更新一次权重需要 162 毫秒。适用范围是标量的对称正定（symmetric positive definite，SPD）泊松系统；耦合的 3N x 3N 系统、多右端项和非 SPD 系统留待未来工作。
- **与 CG 的联系。** 这些正是[几何处理]({{ '/blog/2026/graphics-08-geometry-processing/' | relative_url }})中的线性系统：余切拉普拉斯算子（cotangent Laplacian，第 3 节）和通过稀疏求解实现的平滑（第 4 节），并推广为每个单元上带有扩散系数矩阵、外加一个可选的屏蔽项；屏蔽泊松重建（screened Poisson reconstruction）添加的正是这类项，用来让解贴近输入点（[三维重建：从经典到前馈]({{ '/blog/2026/3d-vision-09-3d-reconstruction-classic-to-feed-forward/' | relative_url }})第 4.2 节）。它所基于的 MAS 预条件子，就是条目 6 等 GPU IPC 求解器内部使用的那个。

### 3. [VolMusCo: Learning Full-Body Motion Control with Volumetric Muscles](https://arxiv.org/abs/2611.36883) {#pd-03}

*Wangyingqi Ding 等（5 位作者，含 Libin Liu）· 预印本 · 首次提交 2026-11-27 · [项目页](https://inckieultra.github.io/VolMusCo-Project-Page/)*

- **它做什么。** 它为一个角色学习全身动作跟踪，这个角色的骨骼由 284 块*体积*肌肉驱动，而不是线状执行器：每块肌肉都是一个四面体网格，收缩时会鼓起，并缠绕在骨骼上。
- **它怎么做。** 耦合是双向的。激活信号沿嵌入的纤维方向缩短每块肌肉；组织的准静态平衡与缠绕接触一起用投影动力学（projective dynamics）求解，附着点和缠绕面上的反作用力施加到骨骼上。新的骨骼姿态又会移动附着点和缠绕圆柱体，从而改变下一次的平衡。肌肉路径取自线肌肉模型 MASS284，并按解剖学体积转换成相应粗细的四面体管。为了把计算量压到强化学习能够承受的程度，运行时每块肌腹都是一个只有 10 个顶点、9 个四面体的粗网格（全身共 2,556 个四面体）。一个基于模型的强化学习循环从仿真器的状态转移中学习耦合动力学的可微世界模型，策略则通过短的预测推演来改进；变形本身始终来自求解器。
- **新在哪里。** 正如论文所指出的，肌肉驱动的角色通常依赖 Hill 型执行器，它们是一维且无质量的，既不能鼓起，也不能挤压相邻的肌肉；早期的体积方法只是从给定的骨骼单向地驱动组织变形，或者局限于上半身或特定任务。在 LaFAN1 动作跟踪上，作者报告训练 10 小时（总计 16 GPU 小时）后成功率为 97.9%，局部身体位置的平均误差为 5.52 cm。组织是准静态的，因此没有模拟肌腹的惯性和振荡。
- **与 CG 的联系。** 投影动力学是一种用于隐式时间步的局部-全局求解器，在思想上接近[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})（第 4 和第 5 节）中的基于位置的方法；皮肤下的肌肉层则属于[动画与角色]({{ '/blog/2026/graphics-09-animation-and-characters/' | relative_url }})的范畴。通过可微世界模型学习控制，是 SuperMimic（[第 01 期条目 31]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-31)）的思路。在同一时间窗口内，还有三篇论文为拥有 354 到 700 块肌肉的肌肉骨骼模型训练控制器：[Fast Muscle-Driven Whole-Body Motion Tracking with a Differentiable World Model](https://arxiv.org/abs/2611.33460)（作者中有两位也是 VolMusCo 的作者）和 [Myodyssey](https://arxiv.org/abs/2611.40448) 借助可微世界模型，[DiffNeuSim](https://arxiv.org/abs/2611.41579) 则借助可微仿真器。VolMusCo 的肌肉更少，但每一块都有体积。

### 4. [On the Singularities of Corotated Elasticity](https://arxiv.org/abs/2611.37613) {#pd-04}

*Floyd M. Chitalu（单一作者）· 预印本 · 首次提交 2026-11-27*

- **它做什么。** 固定共旋弹性（fixed corotated elasticity）是图形学中的标准材料模型。这篇论文解释了它的海森矩阵（Hessian）中的两处除法：一处是可去的 0/0，另一处标志着能量真正的折点（kink）。
- **它怎么做。** 用带符号的主伸长（signed principal stretches）表示时，每一对 $\sigma\_i,\sigma\_j$ 贡献两个海森矩阵特征值：一个除以二者之差，一个除以二者之和。两个多项式分别对应这两类分母，它们的系数都可以直接从变形梯度 $F$ 读出。第一个是带符号伸长张量的三次特征多项式，其根之间的间隔就是伸长之*差*。第二个是一个四次多项式，每个带符号伸长张量对应它的一个根（这样的张量共有四个，每个根是一个张量的迹）；被选中的根与其余三个根之间的间隔就是伸长之*和*。把应力看作多项式插值，就能看出以差为分母的项会相互抵消。在能量所选的分支上，伸长之和为零恰好发生在离 $F$ 最近的旋转不再唯一的地方；把能量写成对旋转取最大值的形式，可以证明能量在这些点上有折点。同样的根还给出了拉格朗日形式和牛顿形式的带符号奇异值分解。
- **新在哪里。** Smith 等（2019）给出了这类能量的解析特征系统，成熟的实现也早已对两种情况区别处理；这篇论文解释了其中的原因，并由这两个多项式构造出闭式解。它主要是一篇理论论文。在一个小规模的 C++ 计时研究中，作者报告：在远离奇点处，四次多项式路线计算极分解（polar decomposition）比 Eigen 的 Jacobi SVD 快 1.47–1.56 倍，而完整的带符号 SVD 与 Eigen 的速度大致相当（0.98–1.13 倍）。
- **与 CG 的联系。** 每个使用共旋材料的隐式求解器，从[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})（第 2 节）中的隐式积分器，到[2026 年研究前沿]({{ '/blog/2026/graphics-13-research-frontiers-2026/' | relative_url }})（第 6 节）中 IPC 的牛顿求解器，都需要这个海森矩阵，而且通常要把它的负特征值截断，使其半正定。固定共旋也是物质点法（MPM）中常用的弹性模型，而 MPM 正是 TD-MPM（[第 01 期条目 5]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-05)）所属的方法家族；最近旋转则是[几何处理]({{ '/blog/2026/graphics-08-geometry-processing/' | relative_url }})（第 7 节）中 ARAP 局部步背后的极分解步骤。下面的深入解析在二维中逐一演算这两种情况。

**深入解析：哪个零点是真的？** 对于用带符号主伸长表示的各向同性材料，每一对 $(\sigma\_i, \sigma\_j)$ 都为海森矩阵贡献一个带有两个特征值的 2x2 块。Smith 等（2019）把这两个模式称为*翻转*（flip）和*扭转*（twist）；这篇论文则称之为对称和反对称的成对模式（pair mode）：

$$
\begin{aligned}
\lambda_{\text{flip}} &= \frac{\partial_i\Psi-\partial_j\Psi}{\sigma_i-\sigma_j},\\
\lambda_{\text{twist}} &= \frac{\partial_i\Psi+\partial_j\Psi}{\sigma_i+\sigma_j}.
\end{aligned}
$$

对于二维固定共旋弹性，能量为

$$
\begin{aligned}
\Psi &= \mu\,\big((\sigma_1-1)^2+(\sigma_2-1)^2\big)\\
&\quad+\tfrac{\lambda}{2}(J-1)^2,\qquad J=\sigma_1\sigma_2,
\end{aligned}
$$

两个商都可以手工化简：

$$
\begin{aligned}
\lambda_{\text{flip}} &= 2\mu-\lambda\,(J-1),\\
\lambda_{\text{twist}} &= 2\mu-\frac{4\mu}{\sigma_1+\sigma_2}+\lambda\,(J-1).
\end{aligned}
$$

差已经被消去：在伸长相等时，翻转特征值是一个普通的数，静止时为 $2\mu$。和却没有被消去：扭转特征值在 $\sigma\_1+\sigma\_2=0$ 处有一个极点，这个极点来自能量本身，而不是来自公式。下图展示了这两种情况。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-corotated-kink.svg" caption="二维固定共旋弹性中两个趋于零的分母，由我自己用 NumPy 计算（不是论文的数据）。(a) 取 $\mu=1$ 时，畸变项 $\mu\lVert F-R(F)\rVert^2$ 沿 $F(t)=\mathrm{diag}(1+t,\,t-1)$ 的变化；沿这条路径，带符号伸长之和为 $\lvert 2t\rvert$，最近旋转从 $-I$ 跳到 $I$。能量在 $t=0$ 处有一个凹折点（值为 4，而 $t=\pm 0.1$ 处为 3.62），加上 $\lambda=1$ 的体积项 $\tfrac{\lambda}{2}(\det F-1)^2$（虚线）也无法消除它。(b) 取 $\mu=\lambda=1$ 时，翻转（差）特征值和扭转（和）特征值沿 $\sigma=(1,s)$ 的变化：翻转直线平滑地穿过伸长相等处（$s=1$ 处值为 2），而扭转曲线在伸长相反处（$s=-1$，点线）有一个极点。(c) 在伸长接近相等时，按原式以双精度计算的翻转商（圆点）会丢失有效数字：间隔为 $10^{-14}$ 时，它给出 1.289，而不是极限值 1.31（直线）。" %}

**算例。** 取 $\mu=1$、$\lambda=0$，沿 $F(t)=\mathrm{diag}(1+t,\,t-1)$ 前进。在 $t=0$ 处，$F=\mathrm{diag}(1,-1)$ 是一个反射，所有旋转与它的距离都相同：对任意角度 $\theta$，都有 $\lVert F-R(\theta)\rVert^2=4$。当 $t>0$ 时，最近旋转是恒等变换，$\Psi=2t^2-4t+4$；当 $t<0$ 时，最近旋转是转半圈的 $-I$，$\Psi=2t^2+4t+4$。因此 $\Psi(0)=4$，而 $\Psi(\pm 0.1)=3.62$：能量在两侧都更低，零点左侧紧邻处的斜率为 $+4$，右侧为 $-4$。这个凹折点处没有梯度。沿这条路径，带符号伸长之和为 $\lvert 2t\rvert$，所以扭转特征值 $2-4/\lvert 2t\rvert$ 在 $t=\pm 0.1$ 处为 $-18$，在 $t=\pm 0.01$ 处为 $-198$。任何重新表述都无法消除它；正如论文所强调的，求解器如何处理折点是一种建模选择：投影牛顿法（projected Newton）把负特征值截断为零，这消除了负曲率，却消除不了折点。伸长相等则是另一回事：极限存在，唯一的危险是舍入误差。在 $\sigma=(1.3,\,1.3-10^{-14})$、$\mu=\lambda=1$ 处按原式计算翻转商，得到 1.289，而不是精确值 1.31。这就是为什么各种实现在间隔小于某个小阈值时会改用极限公式，而论文正是通过多项式插值为这一步提供了依据。

```python
import numpy as np

def nearest_rotation_2d(F):
    """Polar rotation of a 2x2 matrix. Undefined when a + d = c - b = 0."""
    a, b, c, d = F.ravel()
    th = np.arctan2(c - b, a + d)
    return np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])

def psi_arap(F, mu=1.0):
    """Distortion term mu * ||F - R(F)||^2 of fixed corotated elasticity."""
    return mu * np.sum((F - nearest_rotation_2d(F)) ** 2)

for t in [-0.1, 0.0, 0.1]:
    F = np.diag([1 + t, t - 1])              # signed stretches sum to |2t|
    print(f"t = {t:+.1f}: psi = {psi_arap(F):.2f}")   # 3.62, 4.00, 3.62

def pair_eigenvalues(s1, s2, mu=1.0, lam=1.0):
    """Flip (difference) and twist (sum) eigenvalues of 2D fixed corotated."""
    J = s1 * s2
    p1 = 2 * mu * (s1 - 1) + lam * (J - 1) * s2   # dPsi/ds1
    p2 = 2 * mu * (s2 - 1) + lam * (J - 1) * s1   # dPsi/ds2
    flip = 2 * mu - lam * (J - 1)                 # (p1 - p2) / (s1 - s2), cancelled by hand
    twist = (p1 + p2) / (s1 + s2)                 # pole where s1 + s2 = 0
    return flip, twist, p1, p2

flip, twist, _, _ = pair_eigenvalues(1.0, 1.0)
print(f"rest: flip {flip:.2f}, twist {twist:.2f}")            # 2.00, 0.00
flip, twist, _, _ = pair_eigenvalues(1.0, -0.9)
print(f"near the pole: flip {flip:.2f}, twist {twist:.2f}")   # 3.90, -39.90
s1, s2 = 1.3, 1.3 - 1e-14
flip, _, p1, p2 = pair_eigenvalues(s1, s2)
print(f"equal stretches: limit {flip:.4f}, as written {(p1 - p2) / (s1 - s2):.4f}")   # 1.3100, 1.2889
```

### 5. [JADE: Translucency Needs a Medium -- Editable Subsurface Scattering on Radiant Foam](https://arxiv.org/abs/2611.39801) {#pd-05}

*Guillermo Figueroa-Araneda 等（6 位作者，含 Andrea Tagliasacchi 和 Daniel Cremers）· 预印本 · 首次提交 2026-11-29 · [项目页](https://hectorandrade.xyz/jade/)*

- **它做什么。** JADE 从半透明物体的多视图、多光源照片中，重建出一个包裹着*可编辑*散射介质的反射表面，从而无需重新训练就能对物体进行重光照（relighting），并改变它的半透明程度。
- **它怎么做。** 其表示是辐射泡沫（Radiant Foam）：一种 Voronoi 图，通过其对偶 Delaunay 网格的邻接关系对各个单元做光线追踪。第一阶段拟合一个由单目线索监督的有符号距离场（signed distance field），把单元分成反射光的封闭外壁和容纳介质的内部单元。于是，离开物体的光由三部分组成：表面上的反射；内部的单次散射，使用 Henyey-Greenstein 相函数，并在外壁处使用 Schlick-Fresnel 透射率；以及多次散射，用注量（fluence）的扩散来近似。扩散在同一组单元上用有限体积法离散，每个光源得到一个稀疏的对称正定系统，用 Jacobi 预条件共轭梯度法求解，并通过伴随求解（adjoint solve）求导。介质在每个颜色通道上有一个消光系数，并且和生产级渲染器一样，基础颜色充当多次散射的反照率。只有在物理模型固定之后，才由一个残差网络学习物理模型无法解释的外观。
- **新在哪里。** SSS-GS 和 SSD-GS 等可重光照的高斯方法会学习次表面散射（subsurface scattering）的外观，但它们把外观存放在网络和逐高斯参数中，因此没有一个与光照和视角无关、可以编辑的内部。在十个真实采集的物体上，使用训练时未见过的光源评估，作者报告 PSNR 为 35.68 dB，SSD-GS 为 33.95，SSS-GS 为 33.79，并在 10 个物体中的 7 个上最好；而在他们的四个合成物体上，SSD-GS 平均领先（39.09 对 38.51 dB），并在四个中的三个上领先。编辑效果与参考渲染一致：把合成肥皂的消光系数降到四分之一后，其背光视图的亮度在参考渲染中平均提高到 1.7 倍，在 JADE 中提高到 1.4 倍，而缩放 SSD-GS 预测的散射参数反而会让它们变暗。一次编辑只需重新求解一次（每个光源 0.19–0.23 秒），但在一块 A100 上训练每个真实物体需要 4.7–6.1 小时，比基线更长，而且重建时忽略了折射。
- **与 CG 的联系。** 单次散射项和扩散项正是[体积与参与介质]({{ '/blog/2026/graphics-10-volumes-and-participating-media/' | relative_url }})中的参与介质模型：Henyey-Greenstein 相函数（第 4.2 节），以及偶极子（dipole）模型背后的扩散近似（第 10.1 节），只是这里在单元上数值求解，而不是使用闭式解。通过可微前向模型拟合光学常数，就是[逆向渲染]({{ '/blog/2026/graphics-12-differentiable-and-inverse-rendering/' | relative_url }})；它也为[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})（第 9 节）中的重光照提供了一个可以编辑的内部。

### 6. [Sharing Structure, Not Decisions: Batched Incremental Potential Contact for Robot Rollouts](https://arxiv.org/abs/2611.39802) {#pd-06}

*Zhaofeng Luo 等（7 位作者，含 Minchen Li）· 预印本（cs.RO）· 首次提交 2026-11-29*

- **它做什么。** B-IPC 在一块 GPU 上同时推进数千个相互独立的增量势接触（incremental potential contact，IPC）仿真，服务于操作可变形物体的机器人的强化学习、轨迹优化和策略评估。
- **它怎么做。** 它的原则是“共享结构，而不共享决策”。重复场景中在每次推演里都相同的部分（网格连接关系、块稀疏模式、碰撞树的链接和预条件子的层次结构）只保存一份，并且只读。所有会变化的量（位置、接触、海森矩阵的值、预条件子的因子、求解器标量、碰撞包围界和物理时钟）都按环境分别存储，并以环境索引为最内层交错排列，使相邻的 GPU 线程处理不同环境中的同一个结构项，并共享一次索引读取。每个环境自行决定其牛顿迭代、线搜索和共轭梯度求解何时停止，而每个求解阶段只为所有仍有工作的环境统一启动一次；完成一个时间步的环境会在下一轮牛顿迭代中开始下一个时间步，而不是空等到最慢的环境完成。接触在共享的、稀疏模式固定的海森矩阵上添加各环境私有的低秩项；接触缓冲区溢出的环境只重放它自己的那一步。机器人连杆被建模为仿射体（affine body），线性求解器与单场景 GPU IPC 中的相同，是 MAS 预条件共轭梯度法。
- **新在哪里。** 在严格的约定下（每个计入的时间步都已收敛且无相交），作者报告 B-IPC 在单块 H100 上峰值达到每秒 36,000 个环境步。这是 CGQIPC（libuipc 的 CUDA graph 版本）在其最快的多进程设置下吞吐量的 4.9–10.0 倍，是普通 libuipc 吞吐量的 7.3–8.2 倍。这来自两种效应的叠加：没有哪个环境会仅仅因为邻居尚未收敛而多做牛顿迭代或共轭梯度迭代；而在共享模板上运行一个宽批次，降低了剩下每次迭代的成本。仅靠分别停止并不能解释这一结果：一个允许每个环境分别停止的传统分块（tiled）求解器，只能缩小一小部分差距。根据作者的测量，在批次中运行对一个环境的轨迹和任务结果的改变，不超过把它单独再运行一遍所带来的改变。这种方法对环境推进速度参差不齐的小型可变形场景收益最大；一旦单个环境就占满整块 GPU，优势便消失；而且一个批次中的所有环境必须共享同一种网格拓扑。作者将发布该系统及其内核语言编译器、基准场景和测量脚本。
- **与 CG 的联系。** 障碍势（barrier potential）、连续碰撞检测和牛顿步正是[2026 年研究前沿]({{ '/blog/2026/graphics-13-research-frontiers-2026/' | relative_url }})（第 6 节）中的 IPC 机制，DiffGIPC（[第 01 期条目 2]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-02)）在 GPU 上让它变得可微。批量环境是物理引擎服务机器人学习的方式（[物理与仿真引擎]({{ '/blog/2026/graphics-engine-05-physics-and-simulation-engines/' | relative_url }})第 8 节；[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})）。与 ParaBMG（条目 2）一样，B-IPC 的优势来自重复利用在多次求解之间不变的结构。

### 7. [SimSure: Towards Behavior Guarantees for Interactive 3D Assets](https://arxiv.org/abs/2612.04156) {#pd-07}

*Snehal Jauhri 等（4 位作者，含 Matthias Nießner 和 Angela Dai）· 预印本 · 首次提交 2026-12-02 · [项目页](https://sjauhri.github.io/simsure/)*

- **它做什么。** SimSure 测试三维资产在物理仿真器中的行为是否合理，自动修复不合格的资产，并从八个公开数据集中构建出 SimSure-100K：一个包含 104,904 个经过验证的可交互资产的集合。
- **它怎么做。** 一份行为规范按资产的放置方式（立放、无固定姿态或固定安装）以及是否有活动部件为每个资产指定一个类别，并列出该类别必须通过的测试，例如资产能稳定放置，关节在无人触碰时保持闭合，而在施加合理的力时能够打开。测试在 MuJoCo 和 Newton 仿真器中运行，并根据数值轨迹判定结果。修复分两个阶段。首先，每个缺少碰撞体和材料的资产都会得到由凸分解（CoACD）生成的碰撞体，以及每个部件的材料类别；材料类别的密度给出质量，它也决定接触摩擦。然后，对每个剩余的失败做针对性修复，修复后再次测试：把抽屉与柜体卡住的碰撞体削去一部分，给在自重下自行摆开的盖子增加关节摩擦，给会倒下的资产指定一个稳定的静止姿态，并纠正方向错误或范围过大的关节。每个通过测试的资产除了关节、碰撞体、质量和材料之外，还附带一份*交互档案*（interaction profile），例如打开一扇门所需的力。
- **新在哪里。** “仿真就绪”（simulation-ready）从一个标签变成了一项经过测试的属性。作者报告，在 14.5 万个源资产中，按原样发布的版本只有 2% 能通过测试，添加碰撞体和质量后为 36%（铰接资产中为 7.5%），而修正之后提高到 80%（铰接资产为 74%），即便是以“仿真就绪”名义发布的数据集，通过率也有大幅提升。在 200 个人工标注的资产上，他们报告其判定的精确率为 88%，而其他基准为 48–51%。在该数据集上训练的图像到三维模型能在 19% 的物体上正确预测全部关节，最好的基线为 8%；按交互档案为生成的机器人任务挑选物体，平均可使 86% 的任务可行，而两种按类别挑选的方式分别为 32% 和 58%，训练出的策略成功率也大约翻了一倍。作者表示数据集将公开发布。
- **与 CG 的联系。** 碰撞体（通常是网格的凸分解）、质量和关节限位，是物理引擎在渲染网格之外还需要的东西（[物理与仿真引擎]({{ '/blog/2026/graphics-engine-05-physics-and-simulation-engines/' | relative_url }})第 3 和第 6 节），而机器人仿真器使用的正是这类资产（[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})）。

## 2. 图形引擎与实时

实时渲染、GPU 与引擎系统、引擎中的神经着色，以及工具。本月的主线是**让光传输变得可编辑或廉价**：神经渲染代理从存储的路径样本出发，对一个制作镜头进行重光照（条目 13）；LiveRelight 预先计算形状因子（form factor），使采集到的房间可以在一秒之内完成重光照（14）；一个网络从廉价的逐像素特征中推断云中多次散射的光（10）。AF-NTC 为神经纹理压缩（neural texture compression）提供了硬件各向异性采样器所用的三个数（11，下文有深入解析）。三篇系统论文改造了 GPU 一侧：面向携带特征的高斯的张量核心（Tensor Cores）累加（12）、面向边缘设备上四维高斯的存内计算（8），以及 NanoVDB 中可编辑的稀疏体积（9）。背景知识见[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})、[实时光线追踪]({{ '/blog/2026/graphics-06-real-time-ray-tracing/' | relative_url }})和[GPU API 与渲染图]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})。

### 8. [GSPIM: A Temporal-Locality-Aware 4D Gaussian Splatting Accelerator with Polymorphic PIM and Multi-Frame Rendering Dataflow](https://arxiv.org/abs/2611.04804) {#pd-08}

*Zirui Ma 等（6 位作者）· HPCA 2027（已录用）· 首次提交 2026-11-03（当前为 v5，11 月 20 日）· [代码](https://github.com/MAdrid1011/GSPIM)*

- **它做什么。** GSPIM 是一种硬件设计，用于在边缘设备上加速四维高斯泼溅（动态场景）；这些设备的 LPDDR5 内存能够在数据附近进行计算（存内计算，processing in memory，PIM）。
- **它怎么做。** 作者发现，无论 4DGS 方法建立在显式四维分布、关键帧插值还是锚点绑定之上，它们都有两个共同的数据搬运瓶颈。第一，GPU 先加载完整的高斯记录，再判断哪些高斯在当前时刻是活跃的，因此传输的数据中有很大一部分被浪费了。第二，每一帧都是孤立渲染的，尽管相邻帧共享大部分活跃高斯及其深度顺序。*多态 PIM*（polymorphic PIM）为每种表示的字段布局和选择过程配置同一条共享的近存数据通路，使活跃高斯在存储体（bank）和晶粒（die）层面就被挑选出来并紧凑排列，GPU 只接收这些高斯，并且是连续打包的。*多帧渲染数据流*（multi-frame rendering dataflow）把一个窗口内的相邻帧放在一起渲染，重复使用它们共享的活跃属性，而不是为每一帧重新加载；它保留这些帧稳定的深度顺序，只对深度变化显著的高斯逐帧排序；一个混合调度则让近存准备工作与 GPU 渲染重叠进行。
- **新在哪里。** 这是一项基于仿真的体系结构研究，而不是一块芯片：结果来自一个以 Jetson AGX Orin 64 GB 为基准校准的 GPU-PIM 性能模型，外加新增电路在 1z DRAM 工艺下的物理版图。作者测得，在三种方法中，有 73.3–86.8% 的 LPDDR5 传输数据没有被用到，并且连续五帧的活跃集合至少有 75.3% 的重叠（Jaccard 相似度）。在三种 4DGS 方法上（每种都在六个动态场景上运行），他们报告，与完全优化的逐帧 GPU 基线相比，几何平均加速 5.36 倍，能效提高到 4.99 倍，PSNR 差异不超过 0.006 dB；在 32 个 LPDDR5 晶粒上共增加 18.7172 平方毫米的面积。仿真器是开源的。
- **与 CG 的联系。** 被加速的管线是[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})（第 3 节）中基于分块（tile）的高斯光栅化器，应用于[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})（第 3 节）中的动态高斯。在相邻帧之间复用计算，就是[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})在软件中利用的时间相干性（第 6 节），这里被搬进了内存系统。可以对比 H2-Ray（[第 01 期条目 13]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-13)），它是面向光线追踪高斯的算法-硬件协同设计。

### 9. [Dynamic GPU Voxel Grids and Voxel-sequential Processing in NanoVDB](https://arxiv.org/abs/2611.08665) {#pd-09}

*Eftychios Sifakis 等（7 位作者，含 Ken Museth）· ACM Transactions on Graphics 第 45 卷（已录用）· 首次提交 2026-11-05 · [DOI](https://doi.org/10.1145/3842564) · [代码](https://github.com/AcademySoftwareFoundation/openvdb)*

- **它做什么。** 它让 NanoVDB（VDB 稀疏体积格式的 GPU 版本）变成*动态*的：活跃体素的集合现在可以在 GPU 上增长、收缩、合并和改变分辨率，模板（stencil）内核也能以接近峰值内存带宽的速度流式处理活跃体素。
- **它怎么做。** 拓扑变化以批量同步（bulk-synchronous）的阶段进行：算子不是逐个编辑节点，而是用位并行算法、并行前缀和以及一次整体分配，从位掩码重建树的层次结构。这些算子包括膨胀、合并、剪枝、粗化和细化；另有一个单独的 *inject* 算子，把数据载荷（“sidecar”）从一种拓扑带到下一种拓扑。在计算方面，新的 VoxelBlockManager 存储索引网格从体素坐标到活跃体素索引这一映射的逆映射。因此，内核可以把活跃体素当作一个扁平序列来遍历，并廉价地恢复每个体素所在的叶节点和坐标，而不必为每个 8x8x8 的叶节点启动一个线程块，并在不活跃的体素上空转。
- **新在哪里。** NanoVDB 此前的每个版本都假设拓扑是静态的：它的线性化布局在 GPU 上很快，但仿真和动态几何处理无从谈起。作者报告，可以在几毫秒内重建包含数亿个体素的体素网格，模板算子接近峰值内存带宽；在一个例子中，一个有 280 万个三角形的三角网格在 3.24 秒内被体素化为一个拥有 98.8 亿个活跃体素的稀疏网格。他们在流体仿真、三维重建和超大三角网格的体素化上进行了评估；论文称代码已在 OpenVDB 仓库中开源，新的 GPU 算子和 VoxelBlockManager 都可以在那里找到。
- **与 CG 的联系。** 稀疏 VDB 网格是[体积与参与介质]({{ '/blog/2026/graphics-10-volumes-and-participating-media/' | relative_url }})中的体积格式（第 8 节，OpenVDB 与 NanoVDB）；[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})在讲烟雾和火焰时提到的基于网格的流体求解器（第 10 节），就把它们的场存储在这样的网格上。可编辑的 GPU 网格是[物理与仿真引擎]({{ '/blog/2026/graphics-engine-05-physics-and-simulation-engines/' | relative_url }})中 GPU 求解器在数据结构方面的那一面；它们所基于的索引网格，最初是在 fVDB 中为稀疏的机器学习工作负载引入的。

### 10. [Real-Time Volumetric Light Transport Inference without a Path](https://arxiv.org/abs/2611.12103) {#pd-10}

*Ludwic Leonard、Ruediger Westermann · 预印本 · 首次提交 2026-11-09*

- **它做什么。** 它实时渲染由环境贴图和太阳照亮的云：从廉价的特征中*推断*每个像素经过完整多次散射的辐射亮度，而不追踪任何一条光路。
- **它怎么做。** 渲染器沿每条主光线计算一些廉价的传输量：光学深度、多个尺度上的交互深度、朝向光源的透射率、预期首次散射点处的环境光（由少量环境样本估计），以及局部介质属性。只有光源可见性特征是随机的。一个带局部窗口（“Halo”）自注意力的 U-Net 把这些特征图像映射为辐射亮度，作者称之为 HaloRT。由于光传输对照明是线性的，并且各颜色通道相互独立，解码器是一个单通道网络，对每个照明分量（环境光和太阳）和每个颜色通道各运行一次。作者把这种方法表述为两个可检验的假设：特征几乎*决定*了图像（充分性），而解码器可以忽略特征中残余的噪声（噪声不变性）。从这个角度看，蒙特卡洛降噪是一个特例：在其中充分性是平凡的，因为特征本身就是图像的含噪估计，全部困难都在噪声上。
- **新在哪里。** 体积降噪器仍然需要每像素若干个路径追踪样本，其成本随密度增长，其噪声也会渗入结果。HaloRT 在 22,000 张每像素 4096 个样本的云渲染图上训练；在与两个每像素接收 4 个路径样本的体积降噪器的比较中，它在除 PSNR 以外的所有报告指标上都最好。这两个降噪器分别是：一个处理含噪辐射亮度及其统计量的现有 CNN 降噪器，以及 DenoiserX，即用作者的确定性特征代替统计量的同一架构。作者报告，输出在不同随机实现之间的离散程度不到 DenoiserX 的四分之一、原降噪器的九分之一；运行时间几乎不依赖于密度；在 RTX 5090 上，2048x2048 分辨率下每次网络推理约需 10.5 毫秒。目前的适用范围还很窄：只针对来自一个数据集、处于远距离光照下的云，不含表面、局部光源或自发光。
- **与 CG 的联系。** 它用一个从一阶特征出发的学习映射，取代了含多次散射的辐射传输方程的求解（[体积与参与介质]({{ '/blog/2026/graphics-10-volumes-and-participating-media/' | relative_url }})第 3 和第 7 节，云见第 9.3 节），可以看作[实时光线追踪]({{ '/blog/2026/graphics-06-real-time-ray-tracing/' | relative_url }})（第 4 节）中降噪器在体积渲染上的近亲。可以对比[第 01 期条目 12]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-12)中的神经缓存：它在仍然追踪路径的同时在线学习；HaloRT 则离线训练，运行时不采样任何光路。

### 11. [Explicit LOD-Conditioned Anisotropic Filtering for Neural Texture Compression](https://arxiv.org/abs/2611.12650) {#pd-11}

*Shin Fujieda、Takahiro Harada · 预印本 · 首次提交 2026-11-09*

- **它做什么。** AF-NTC 为神经纹理压缩（neural texture compression，NTC）加入各向异性过滤（anisotropic filtering），使神经压缩的材质在靠近相机处保持清晰，在远处的掠射角下被正确地模糊。
- **它怎么做。** 在常见的特征金字塔形式的 NTC 中，材质被存储为多分辨率特征网格加一个小型 MLP 解码器。GPU 纹理单元无法过滤这种表示，所以解码器通常只能看到一个 UV 坐标。AF-NTC 把硬件采样器根据像素覆盖区域（footprint）计算出的三个值交给解码器：短轴尺度（即细节层次，level of detail，LOD）、长宽比和长轴方向。方向和长轴的绝对长度（短轴乘以长宽比）决定沿覆盖区域长轴排布的一列采样点（tap）；LOD 决定跨金字塔各层混合的权重，这种混合负责过滤短轴方向；MLP 也会收到 LOD。训练目标不是渲染出来的图像，而是对原始纹理做各向异性过滤后的查询结果，仿照硬件各向异性过滤计算：沿长轴排布一列三线性采样点。
- **新在哪里。** 特征金字塔 NTC 一直没有各向异性机制，只能依赖随机纹理过滤；而只以长宽比为条件的过滤器会失败，因为长宽比完全不反映覆盖区域的大小（见下文深入解析）。在 16.75 MB 的大小下（同样三张 4K 贴图做成完整的 BC7 mip 链需要 67 MB，这约为其 25%），作者报告，在他们测试的全部十个材质-场景组合上，AF-NTC 都优于不带各向异性过滤的三线性 BC7（+1.3 到 +7.6 dB），并且只比体积为其四倍的各向异性 BC7 低 0.0 到 3.4 dB。他们没有报告运行时间：过滤器是在 PyTorch 中模拟的，而不是在 GPU 采样器中实现的。
- **与 CG 的联系。** Mipmap 以及对像素覆盖区域的三线性和各向异性过滤，是[着色与纹理]({{ '/blog/2026/graphics-03-shading-and-textures/' | relative_url }})（第 5.2 到 5.4 节）的主题；以块压缩为基线的神经纹理压缩，在[AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})（第 2 节）中有介绍。AF-NTC 在学习型解码器内部重建了硬件采样器的逻辑。

**深入解析：为什么解码器需要三个数。** 在一阶近似下，像素在纹理中的覆盖区域，是该像素在纹素坐标关于屏幕坐标的 2x2 雅可比矩阵 $J$ 下的像。$J$ 的奇异值就是覆盖椭圆的长轴和短轴，以纹素为单位记为 $\sigma\_{\max}\ge\sigma\_{\min}$，它的第一个左奇异向量指向长轴方向。各向同性的 mipmap 根据较长的轴选择一个层级 $\log\_2\sigma\_{\max}$，因此短轴方向被模糊得和长轴方向一样多。硬件各向异性采样器则使用

$$
\begin{aligned}
\text{LOD} &= \log_2\max(\sigma_{\min},\,\sigma_{\max}/16),\\
\text{stretch} &= \min(\sigma_{\max}/\sigma_{\min},\,16),\\
\text{rot} &= \text{direction of the major axis},
\end{aligned}
$$

也就是说，层级由短轴决定，并沿长轴分布大约 stretch 个采样点，最多 16 个。AF-NTC 用同样的三个量作为解码器的条件，其中 LOD 取自短轴，stretch 限制在 1 到 16 之间。在未达到上限时，各向同性层级恰好粗了 $\log\_2(\text{stretch})$ 级。下图为一个带纹理的地平面计算了这些量。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-texture-footprint.svg" caption="地平面上的纹理覆盖区域，由我自己根据屏幕到纹理的雅可比矩阵用 NumPy 计算，不是论文的数据（1920x1080 相机，垂直视场角 60 度，位于平面上方 1.6 m，向下俯仰 10 度；1 纹素 = 1 cm；棋盘格每格 1 m）。左：图像的右半部分，在稀疏的像素网格上画出覆盖椭圆，按纹理空间中的形状和方向绘制（纹理 $u$ 向右，前向 $v$ 向上），并且都画成相同长度；颜色表示其大小 $\log\_2\sigma\_{\max}$。椭圆朝地平线方向拉长，并朝图像边缘方向转动。右：沿中心列（$x=960$）和一条边缘列（$x=1800$），以从相机正下方的点起沿地面量出的距离 $d$ 为横轴，画出各向同性层级 $\log\_2\sigma\_{\max}$（实线）和各向异性层级 $\log\_2\max(\sigma\_{\min},\sigma\_{\max}/16)$（虚线）、长宽比，以及纹理空间中的长轴方向 $\theta$。两个层级之间的差距（中心列用阴影标出）等于长宽比的 $\log\_2$：中心列在 9 m 处为 2.5 级、12 m 处为 2.9 级；边缘列分别为 2.9 级和 3.3 级，那里的长轴转到约 48 度。一旦长宽比超过 16（中心列超过 25.7 m，边缘列超过 19.2 m），差距就保持在 4 级。" %}

**算例。** 取中心列中看到前方 12 m 处地面的那个像素。它的覆盖区域为 9.78 x 1.29 纹素，因此采样器的值为 stretch 7.56、LOD $\log\_2 1.29\approx 0.37$；而各向同性过滤会使用 $\log\_2 9.78\approx 3.29$，在短轴方向上模糊了将近三级。若纹素为 2 cm，同一个像素覆盖 4.89 x 0.65 纹素：LOD 下降一级，变为 $-0.63$（放大），但 stretch 仍为 7.56。这正是论文的要点：长宽比描述的是覆盖区域的形状，而不是大小。两个合成像素能让这一点更清楚。靠近相机的像素覆盖 8 x 1 纹素；更远处的像素沿同一方向覆盖 32 x 4 纹素。两者的 stretch 都是 8。前者需要第 0 级和一列长 8 纹素的采样点，后者需要第 2 级和一列长 32 纹素的采样点。长度等于 stretch 乘以一个固定常数的过滤器，也就是论文所诊断的只看长宽比的设计，必须对这两个像素一视同仁，因此至多对其中一个是正确的；在论文的第一张图中，这样一个朴素的解码器即使在靠近相机处也过于模糊。各向同性三线性过滤会使用第 3 级和第 5 级，在两种情况下都在短轴方向上模糊了三级。AF-NTC 把采样列的长度设为 $\sigma\_{\min}\cdot\text{stretch}=\sigma\_{\max}$，并让跨金字塔层级的混合以 LOD 为中心，因此对两个像素都能正确处理。在论文中，四个特征网格层级沿长轴各有固定的采样点预算（从细到粗依次为 16、8、4 和 2 个），混合则用关于 LOD 的高斯函数为各层加权。下面的代码复现了上述数字。

```python
import numpy as np

def sampler_values(J, max_aniso=16):
    """J: 2x2 Jacobian of texel coordinates with respect to pixel coordinates."""
    U, S, _ = np.linalg.svd(J)
    s_max, s_min = S                           # major and minor axis, in texels
    stretch = min(s_max / s_min, max_aniso)    # aspect ratio = taps along the major axis
    lod = np.log2(s_max / stretch)             # = log2(s_min) unless the aspect is clamped
    rot = np.degrees(np.arctan2(U[1, 0], U[0, 0])) % 180.0   # major-axis direction
    lod_iso = np.log2(s_max)                   # what isotropic trilinear filtering uses
    return lod, stretch, rot, lod_iso

def rot2(deg):
    a = np.radians(deg)
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])

near = rot2(30) @ np.diag([8.0, 1.0])     # 8 x 1 texels, major axis at 30 degrees
far = rot2(30) @ np.diag([32.0, 4.0])     # same shape, 4 times larger
for name, J in [("near", near), ("far", far)]:
    lod, stretch, rot, lod_iso = sampler_values(J)
    print(f"{name}: LOD {lod:.1f}, stretch {stretch:.0f}, rot {rot:.0f} deg, isotropic LOD {lod_iso:.1f}")
# near: LOD 0.0, stretch 8, rot 30 deg, isotropic LOD 3.0
# far: LOD 2.0, stretch 8, rot 30 deg, isotropic LOD 5.0

# the ground plane of the figure: 1920x1080, 60-degree vertical FOV, 1.6 m high, pitched 10 degrees down
H, PITCH, FOCAL = 1.6, np.radians(10.0), 540 / np.tan(np.radians(30.0))

def ground_texel(px, py, texel):
    """Texel coordinates of the point where the ray through pixel (px, py) meets the ground."""
    dx, dy = (px - 960) / FOCAL, (py - 540) / FOCAL
    down = np.cos(PITCH) * dy + np.sin(PITCH)
    ahead = -np.sin(PITCH) * dy + np.cos(PITCH)
    return np.array([dx, ahead]) * (H / down) / texel

def jacobian(px, py, texel):
    jx = ground_texel(px + 0.5, py, texel) - ground_texel(px - 0.5, py, texel)
    jy = ground_texel(px, py + 0.5, texel) - ground_texel(px, py - 0.5, texel)
    return np.stack([jx, jy], axis=1)

row = 540 + FOCAL * np.tan(np.arctan(H / 12.0) - PITCH)   # centre-column pixel that sees the ground 12 m ahead
for texel in (0.01, 0.02):
    lod, stretch, rot, lod_iso = sampler_values(jacobian(960, row, texel))
    print(f"{texel * 100:.0f} cm texels: LOD {lod:.2f}, stretch {stretch:.2f}, isotropic LOD {lod_iso:.2f}")
# 1 cm texels: LOD 0.37, stretch 7.56, isotropic LOD 3.29
# 2 cm texels: LOD -0.63, stretch 7.56, isotropic LOD 2.29
```

### 12. [MatrixSplat: Matrix-Parallel and Feature-Scalable 3D Gaussian Splatting Rendering on GPUs](https://arxiv.org/abs/2611.15153) {#pd-12}

*Yangming Zhang 等（8 位作者）· NeurIPS 2026（已录用）· 首次提交 2026-11-11*

- **它做什么。** MatrixSplat 在现代 GPU 的张量核心（矩阵乘法单元）上渲染三维高斯场景，尤其是携带语义或语言嵌入等高维特征的高斯，而不是使用标量运算。
- **它怎么做。** 在排序后的 alpha 合成中，每个高斯的权重取决于它前面所有高斯留下的透射率；这种逐像素的顺序依赖，把渲染限制在标量的融合乘加运算上。MatrixSplat 用一种与顺序无关的加权累加来代替它，就像加权混合的顺序无关透明（weighted blended order-independent transparency）和免排序高斯渲染中学习到的深度权重那样，于是一个像素的特征变成一个加权和，一个分块的特征则变成一个矩阵乘积。每个 16x16 的分块被划分为 4x8 的像素组，每组对应一个 warp。一个 warp 跳过对其 32 个像素都没有贡献的高斯，把其余高斯每 16 个一组打包成一条 FP16 矩阵乘累加指令的操作数；特征通道则以每 8 个为一片按需读取，使共享内存不会限制驻留 warp 的数量。
- **新在哪里。** 在 Mip-NeRF 360、LERF 和 3D-OVS 上，作者报告：在渲染质量和语义精度相当的情况下，相对 3DGS 和 TC-GS 分别最多加速 3.8 倍和 2 倍；对于高维特征，渲染内核耗时最多缩短到 1/36.7；相对免排序渲染加速 2.2–3.5 倍；当它只替换现有快速渲染器的混合内核时，还能再加速 1.69–2.84 倍（在 RTX 4090 上）。这种累加只是对按深度排序合成的近似，所以它对质量的影响取决于场景（在一个有大量半透明重叠的场景上低 0.23 dB，在另一个场景上高 0.73 dB）；训练的加速不如渲染，因为反向传播仍然使用原子更新；作者已宣布将发布 CUDA 代码。
- **与 CG 的联系。** 它改变了[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})（第 3.1 和 3.2 节）中分块光栅化器的混合阶段，并把它搬到了[AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})中讨论过的张量硬件上。携带特征的高斯，正是 LucidLyra（[第 01 期条目 21]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-21)）的表示和 L3G-World（[第 01 期条目 28]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-28)）的潜在高斯记忆。SteadySplats（[第 01 期条目 9]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-09)）则走了另一条绕开排序的路：随机透明。

### 13. [Neural Render Proxies for Interactive and Differentiable Lighting](https://arxiv.org/abs/2611.17185) {#pd-13}

*Sergio Sancho 等（8 位作者，含 Markus Gross 和 Marios Papas）· Computer Graphics Forum（Proc. EGSR 2026）（已录用）· 首次提交 2026-11-12*

- **它做什么。** 神经渲染代理（neural render proxy，NRP）让灯光师可以在一个固定的制作镜头中移动灯光、调整其大小和颜色，并以交互速率看到接近路径追踪的结果；它还能让优化器根据在图像空间中所做的编辑求解灯光参数。
- **它怎么做。** 制作中使用的“虚拟”灯光在光线击中它们时会添加自发光，但不会改变光线的走向。因此，路径追踪器的工作可以拆成两遍：追踪路径，这需要场景而不需要灯光；沿存储的路径段收集光照，这需要灯光而不需要场景。一次与灯光无关的渲染记录下每个像素的路径顶点和通量权重（throughput weight）。训练时再即时采样灯光配置，从存储的路径中收集它们的贡献（这是一个无偏但有噪声的蒙特卡洛估计，用作训练目标之前会先去噪），并为每种灯光类型拟合一个小网络（球形灯有四个参数，四边形灯有八个）：一个带哈希网格编码的 MLP，把一个像素、它的反照率、深度和法线，以及一盏灯的参数映射为这盏灯的贡献。图像是各盏灯按发光强度加权的和。
- **新在哪里。** 在制作中，每次调整灯光都要付出每帧几分钟到几小时的重新渲染代价，而且生产级渲染器是不可微的。作者报告：以约 30–60 Hz 进行交互式重光照，结果接近路径追踪的真值；训练耗时视场景复杂度从几十分钟到几小时不等（短到可以放进一个通宵的渲染周期）；训练好的代理的成本随分辨率、灯光数量及其参数增长，而不随场景和外观的复杂度增长；还能根据手绘编辑或生成的目标图像做基于梯度的逆向光照。
- **与 CG 的联系。** 这种拆分依赖于光传输对自发光的线性（[光线与路径追踪]({{ '/blog/2026/graphics-05-ray-and-path-tracing/' | relative_url }})），而网络是一个用于[逆向渲染]({{ '/blog/2026/graphics-12-differentiable-and-inverse-rendering/' | relative_url }})的可微代理渲染器。由于路径是在任何灯光存在之前追踪的，它们只使用基于材质的采样，没有[光线与路径追踪]({{ '/blog/2026/graphics-05-ray-and-path-tracing/' | relative_url }})（第 6 节）中的次事件估计（next-event estimation），因此像灯罩内部这样的区域会采样不足，作者也展示了这一点。他们还把带纹理的和任意形状的面光源留待未来工作，而且哪些灯光可以照亮哪些物体，在训练之后就无法更改。可以对比[第 01 期条目 10]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-10)中的预积分神经发光体：它们学习的是一个发光体发出的光；NRP 学习的则是场景如何传输这些光。

### 14. [LiveRelight: Sub-Second Global Illumination Editing for Gaussian Interiors](https://arxiv.org/abs/2611.34226) {#pd-14}

*Noah Rothenberger 等（4 位作者，含 Dor Verbin、Serge Belongie 和 Bernhard Kerbl）· 预印本 · 首次提交 2026-11-25（11 月 30 日发布 v2）· [项目页](https://liverelight.github.io/)*

- **它做什么。** 它让用户可以对一个重建出的房间进行重光照（改变灯的颜色和亮度、编辑表面反照率、变换或添加灯具），并在一秒之内看到直接光照和间接光照的更新，每次编辑都无需优化。
- **它怎么做。** 房间被重建为带反照率和自发光的二维高斯，光照则像经典的两遍渲染那样按性质拆分。自发光和第一次反射留在高斯上：直接光照用次事件估计和对单面高斯发光体的可见性感知采样来计算。其余的反射在一个粗糙的三角形代理上用辐射度（radiosity）方法求解，这个代理通过 TSDF 融合从重建结果中提取：形状因子 $F$ 用半立方体（hemicube）只计算一次，因此一次编辑只需针对新的自发光 $E$ 或反射率 $\rho$ 重新运行廉价的传播 $B=E+\rho\odot(FB)$。一个只拟合一次的稀疏投影，借助高斯渲染器自身的 alpha 合成，把代理上的辐射度传回高斯。移动或添加灯具时，只需重新注入它的光。
- **新在哪里。** 以往的重光照方法要么每次编辑都重新求解光传输，要么预先计算每盏灯的响应，而这会把灯光的位置固化进去；LiveRelight 预先计算的则是光交换的*几何*。在其合成测试集的八种重光照条件下，作者报告编辑耗时不到一秒，PSNR 平均比以往基于路径追踪的编辑方法高 5 dB，编辑延迟最多降低三个数量级；在真实采集数据上，一次编辑在 540x360 像素下 0.36–0.52 秒即可得到第一帧。预计算一个合成场景的形状因子需要 9–11 分钟，压缩后占用 3.4–4.1 GB 存储；提取代理并拟合投影还需要 26–31 分钟。该方法假设表面是朗伯（Lambertian）表面，而编辑接收光照的几何会使形状因子失效。作者已宣布将发布代码和数据。
- **与 CG 的联系。** 这里的形状因子就是[第 01 期条目 19]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-19)中 RADIANT 深入解析里计算的那个，直接光照使用的是[光线与路径追踪]({{ '/blog/2026/graphics-05-ray-and-path-tracing/' | relative_url }})（第 6 节）中的次事件估计。代理来自[三维重建：从经典到前馈]({{ '/blog/2026/3d-vision-09-3d-reconstruction-classic-to-feed-forward/' | relative_url }})（第 2 节）中的 TSDF 融合，高斯则来自[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})（第 2 和第 9 节）中的二维高斯和重光照。为人工制作的场景提供动态全局光照，是[生产引擎内部]({{ '/blog/2026/graphics-engine-04-inside-production-engines/' | relative_url }})（第 1.2 节）中 Lumen 所做的事；LiveRelight 则为采集到的房间带来可编辑的光照，例如[采集到 VR]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})中的那些房间。

## 3. 神经渲染

NeRF、三维高斯泼溅、重建、前馈三维与重光照。七篇论文中有五篇被 SIGGRAPH Asia 或 NeurIPS 录用（条目 15、16、18、19 和 21）。两篇研究**重光照**：DynOLAT 预测单光源逐次照明（one-light-at-a-time，OLAT）视频，并利用光的线性，用来自环境贴图的权重把它们混合起来（15，下文有深入解析）；VideoRNG 生成的资产带有学习得到的、对光照方向的响应，再由光线追踪器对其进行重光照（17）。两篇重新审视了**核函数及其积分**：Warp-2DGS 弯曲高斯核以消除边缘处的振铃（21），4EVER 为体积视频精确积分每个像素最近的、相互重叠的椭球（20）。前馈模型持续成熟：它们能应对随手拍摄的照片集（18），输出显式网格（19），并更快地渲染不依赖几何的新视图（16）。背景知识见[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})、[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})和[三维重建：从经典到前馈]({{ '/blog/2026/3d-vision-09-3d-reconstruction-classic-to-feed-forward/' | relative_url }})。

### 15. [DynOLAT: OLAT Video Prediction for Controllable Dynamic Full-Body Relighting](https://arxiv.org/abs/2611.11210) {#pd-15}

*Taoming Liu 等（10 位作者，含 Hujun Bao 和 Xiaowei Zhou）· SIGGRAPH Asia 2026，期刊轨道（已录用）· 首次提交 2026-11-08 · [DOI](https://doi.org/10.1145/3842500) · [项目页](https://zju3dv.github.io/DynOLAT)*

- **它做什么。** 它为一段穿着完整衣物、正在运动的人物视频，按任意目标环境贴图进行重光照，使阴影和高光在方向和相对强度上都跟随目标光照。
- **它怎么做。** 它并不直接生成重光照后的视频，而是用一个由 Wan 2.1（13 亿参数）改造而来的视频扩散模型预测 OLAT 视频：同一段表演，由来自某个选定方向的单个光源照亮。它从均匀照明（“平光”，flat-lit）输入视频的潜变量出发，通过潜空间桥匹配（latent bridge matching）把它们输运到 OLAT 潜变量；与从噪声出发相比，这样能更好地保留输入的细节。光照方向被旋转到视频的相机坐标系中，并用球谐函数编码，再通过每个 Transformer 块各自的 AdaLN 层对该块进行调制；一个循环上下文复用已生成的帧，使长序列保持连贯。重光照后的视频就是各 OLAT 视频的加权和，权重由环境贴图积分得到。训练使用一个新数据集，包含超过 2,400 万帧，涵盖 224 种身份与服装的组合；它在一个有 101 个灯光单元的光照舞台（light stage）上，通过在平光和单光源照明之间快速交替采集而成。
- **新在哪里。** 学习型重光照的结果看起来可能很合理，但阴影会偏离光照方向，亮度也不顾环境中各部分的相对强度，这使它更接近外观协调（appearance harmonization），而不是可控的重光照。有了 OLAT 基，方向在每个基中都是显式的，强度则是线性权重。作者报告，与测试的基线相比，他们的方法对目标光照的方向和相对强度的响应更加忠实。代价是计算量：为一段 1920x1088、57 帧的视频生成一个基需要 119.45 秒，在八块 A100 GPU 上生成完整的 201 个基需要 52.01 分钟。作者计划发布该数据集及处理工具，并称这是首个大规模的运动全身 OLAT 数据集。
- **与 CG 的联系。** 它用网络预测 Debevec 等（SIGGRAPH 2000）的光照舞台所测量的东西：通过叠加实现重光照，这与[基于物理的渲染]({{ '/blog/2026/graphics-04-physically-based-rendering/' | relative_url }})（第 7 节）中基于图像的光照所依赖的线性是同一回事。它绕开了[逆向渲染]({{ '/blog/2026/graphics-12-differentiable-and-inverse-rendering/' | relative_url }})为一个穿着衣服、正在运动的人估计几何、材质和光照时所面临的欠约束问题；可以对比[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})（第 9 节）中对重建结果的重光照。下面的深入解析说明，只要基是正确的，加权和就是精确的。

**深入解析：重光照就是加权和。** 光传输对发出的光是线性的。设 $T(x,\omega)$ 为拍摄对象在来自方向 $\omega$ 的单位光源照射下的图像，即它的反射场（reflectance field）。在环境贴图 $L\_{\text{env}}$ 下，图像是一个积分，而有限的 $K$ 个光源把它变成一个求和：

$$
\begin{aligned}
I(x) &= \int_{S^2}L_{\text{env}}(\omega)\,T(x,\omega)\,d\omega\\
&\approx \sum_{k=1}^{K}w_k\,\mathrm{OLAT}_k(x),\\
w_k &= \int_{\Omega_k}L_{\text{env}}(\omega)\,d\omega ,
\end{aligned}
$$

其中 $\mathrm{OLAT}\_k=T(\cdot,\omega\_k)$ 是只有光源 $k$ 时的图像，$\Omega\_k$ 是离 $\omega\_k$ 比离其他任何光源都近的方向集合。DynOLAT 正是这样组装输出的：它按最近的基方向划分 HDR 环境贴图，在每个区域内对辐射亮度积分，再在线性颜色空间中逐帧混合预测出的基视频。网络只需要把基预测对；权重以及随之而来的相对强度，直接来自环境贴图。换一个新的环境或旋转环境，只会改变权重，因此基只需生成一次即可重复使用。作者通常为每段视频预测 201 个基：保留其光照舞台（101 个灯光单元）的天顶方向，并在每个仰角上把方位角采样加倍；在不需要更细采样时则使用 101 个。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-olat-relighting.svg" caption="利用光的线性重光照，即 DynOLAT 所预测的分解，以白色朗伯球为例：由我自己用 NumPy 计算，不是论文的数据。(a) 经纬度形式的环境（天空渐变加一个锐利的太阳，对数刻度），标出 $K=16$ 个光源方向、离每个光源最近的方向所构成的单元，圆点大小表示每个单元的权重 $w\_k$；最亮的四个单元标有编号。(b) 随着 $K$ 增大，加权和相对于稠密积分的相对误差（双对数坐标）：$K=16$ 时为 14.3%，64 时为 3.0%，256 时为 0.44%（1024 时约为 0.1%）。(c) 最亮的四个单元的 OLAT 基，每个都是球在来自一个方向的单位光源下的图像，标题为其权重。(d) 用 16 个和 256 个光源重光照后的球 $\sum\_k w\_k\,\mathrm{OLAT}\_k$，旁边是稠密参考。基决定光和影落在哪里；环境只设定它们的权重。" %}

**算例。** 取白色朗伯表面上法线为 $n=(0,0,1)$ 的一点，以及两个光源 $\omega\_1=(0,0,1)$ 和 $\omega\_2=(0.6,0,0.8)$。它的两个基值为 $\max(0,n\cdot\omega\_k)/\pi$，即 $1/\pi\approx 0.318$ 和 $0.8/\pi\approx 0.255$。一个在第一个单元上权重为 0.7、在第二个单元上权重为 0.3 的环境，给出 $0.7\cdot 0.318+0.3\cdot 0.255\approx 0.299$；把环境加倍，结果也加倍，而无需再运行任何网络。唯一的近似是单元数量有限。在下图和下面的代码中（一个白球，处于带有锐利太阳的天空下，太阳占环境总功率的 41%），加权和相对于稠密积分的相对误差，从 16 个光源时的约 14% 降到 64 个时的 3% 和 256 个时的 0.4%（子图 b）；在同一个玩具模型中，101 个光源给出 1.5%，201 个给出 0.5%。锐利的光源需要很多单元。作者在补充材料中做了一个相关的观察：在静态光照下，201 个基与 101 个基质量相当，但在旋转的高频光照下，201 个基跟随得更平滑。对 DynOLAT 而言，第二个误差来源是网络对每个基的预测；而且它的 101 个灯光单元中，每一个都是一组有限面积的 LED，所以即使是采集到的基，响应的也是小面光源，而不是理想的方向。

```python
import numpy as np

def fibonacci_sphere(n):
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(phi), r * np.sin(phi), z], axis=1)

sun = np.array([0.5, 0.3, 0.81]) / np.linalg.norm([0.5, 0.3, 0.81])
def env(w):                                    # sky gradient plus a sharp sun lobe
    return 0.3 + 0.7 * np.clip(w[:, 2], 0, None) + 40 * np.exp(60 * (w @ sun - 1))

normals = fibonacci_sphere(400)                # surface points of a white Lambertian sphere
dirs = fibonacci_sphere(20000)                 # dense directions for the reference integral
L, dw = env(dirs), 4 * np.pi / len(dirs)
reference = np.clip(normals @ dirs.T, 0, None) @ L * dw / np.pi

for K in (16, 64, 256):
    lights = fibonacci_sphere(K)
    olat = np.clip(normals @ lights.T, 0, None) / np.pi     # basis k: unit light from l_k
    cell = np.argmax(dirs @ lights.T, axis=1)               # nearest light of each direction
    w = np.bincount(cell, weights=L, minlength=K) * dw      # radiance gathered by each cell
    relit = olat @ w                                        # the linear combination
    err = np.sqrt(np.mean((relit - reference) ** 2) / np.mean(reference ** 2))
    print(f"K = {K:4d}: relative RMSE = {100 * err:.1f}%")  # 14.3%, 3.0%, 0.4%
```

### 16. [TTB: Test-time Baking for Efficient Rendering of Decoder-only View Synthesis Models](https://arxiv.org/abs/2611.17331) {#pd-16}

*Chin-Yang Lin 等（9 位作者，含 Yu-Lun Liu 和 Cheng Sun）· NeurIPS 2026，spotlight（已录用）· 首次提交 2026-11-12 · [项目页](https://test-time-baking.github.io)*

- **它做什么。** 测试时烘焙（test-time baking，TTB）让仅解码器的大型视图合成模型（large view synthesis model，LVSM）渲染每个新视图的速度大大提高。LVSM 是一类 Transformer，它们不构建任何三维表示，直接从带位姿的图像渲染新视图。
- **它怎么做。** 在仅解码器的 LVSM 中，目标视图的每个 token 都要关注所有上下文视图的 token，通常借助键值（KV）缓存，所以每渲染一个视图的成本都随输入视图数量增长。测试时训练（test-time training，TTT）层通过在测试时拟合一个小型“快权重”（fast-weight）MLP 来避免这一点，但用这个 MLP 代替注意力会损失质量。TTB 在处理上下文时保留跨视图注意力，并把注意力的输出作为*目标*：快权重 MLP 被拟合成能复现注意力的输出，于是场景被烘焙进了 MLP。第二个改进是把每个上下文视图拆分成两类 token：只含相机信息的 token 作为 MLP 的输入，渲染新视图时 MLP 的输入也正是这类 token；携带图像内容的 token 则作为目标。这样，渲染时查询烘焙好的 MLP 所用的输入，与拟合它时所用的输入属于同一类。
- **新在哪里。** 它介于基于 KV 缓存的 LVSM（质量最好，但每个视图都慢）和 TTT 层（快，但质量较低）之间。在 DL3DV 上，使用 16 到 64 个 960p 的输入视图，作者报告渲染速度恒定为 23 FPS，比它所基于的仅解码器模型 DVSM 最多快 23 倍，比 TTT 模型 LaCT 快 2.3 倍，质量与 DVSM 相当，并始终高于 LaCT。局限在于容量和准备成本：随着视图数量增加，单个快权重 MLP 会饱和（用启发式方法制作它的局部副本可以缓解这一点）；烘焙的代价与视图数量成二次关系；预填充上下文也比 LaCT 更耗时。
- **与 CG 的联系。** 烘焙，即预先计算昂贵的部分，使渲染变得廉价，是光照贴图（light map，[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})第 5.1 节）和烘焙辐射场（[快速辐射场]({{ '/blog/2026/neural-rendering-03-fast-radiance-fields/' | relative_url }})第 6 节）背后的思想；这里被烘焙的是 Transformer 的注意力。烘焙后的 MLP 把只含相机信息的 token 映射为图像内容，因此它相当于场景的一个学习得到的潜在光场。LVSM 是[三维重建：从经典到前馈]({{ '/blog/2026/3d-vision-09-3d-reconstruction-classic-to-feed-forward/' | relative_url }})（第 7 节）所梳理的前馈趋势中完全不使用几何的那一端。

### 17. [VideoRNG: Relightable Neural Gaussians from Generative Video Models](https://arxiv.org/abs/2611.25338) {#pd-17}

*Bowen Xue 等（6 位作者，含 Ravi Ramamoorthi 和 Miloš Hašan）· 预印本 · 首次提交 2026-11-19*

- **它做什么。** VideoRNG 把一段文本提示或一张输入图像变成一个可以重光照的完整三维资产，包括那些难以用带解析材质的网格表示的物体，例如毛发、羽毛或蜘蛛网，并用光线追踪器在新的光照下渲染它。
- **它怎么做。** 分为两个阶段。首先，一个在约 2.2 万段转台视频上微调过的预训练视频扩散模型，生成一段 81 帧、1024x1024 的 RGBA 转台视频，其中姿态、相机和光照都预先固定。其次，一个同样由视频扩散主干初始化的前馈重建网络，读取部分帧的视频 VAE 潜变量，一次前向传播就输出数百万个各向异性高斯，每个前景像素一个，每个高斯带有一个 32 维的外观特征。一个共享的方向解码器把特征、光照方向和视线方向转换为辐射亮度。它对受光方向和自阴影方向各预测一个响应（即早期神经资产中的“阴影提示”，shadow hint），VideoRNG 再用随机高斯光线追踪器朝光源方向计算出的透射率把两者混合起来。训练时，深度锚定的外观学习把高斯放在真值深度处，并单独监督预测的深度，这样在学习几何的同时能保持高频外观的清晰。
- **新在哪里。** 当物体的外观来自精细几何或复杂的光传输时，“网格 + PBR”式生成器就力不从心；而高斯生成器通常会把输入的光照烘焙进颜色里。在消融实验中，作者报告使用深度锚定时为 29.22 dB，而联合深度监督时为 25.39 dB；一个包含七个他们的资产（六个由文本生成，一个由重建得到）的路径追踪场景，在 RTX A6000 上以 1280x720、每像素一个样本渲染，每帧约 50 毫秒，其中使用了从共享解码器蒸馏出的、每个资产各自的小型解码器。视频模型生成的帧不一致时可能造成重影，锐利的镜面效果也仍然困难。
- **与 CG 的联系。** 它沿用了[三维与四维世界生成]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})（第 3 节）中“先生成、再重建”的做法，但高斯是像[光线与路径追踪]({{ '/blog/2026/graphics-05-ray-and-path-tracing/' | relative_url }})（第 5 节）中那样，通过对光源做蒙特卡洛采样来进行光线追踪的，而不是像[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})中那样光栅化，因此自阴影是追踪出来的，而不是烘焙进去的。

### 18. [WildAnySplat: Feed-Forward 3D Gaussian Splatting in the Wild](https://arxiv.org/abs/2611.31023) {#pd-18}

*Richard Shaw 等（6 位作者，含 Eduardo Pérez-Pellitero）· SIGGRAPH Asia 2026 Conference Papers（已录用）· 首次提交 2026-11-23 · [DOI](https://doi.org/10.1145/3829340.3842323) · [项目页](https://wildanysplat.github.io/)*

- **它做什么。** 它从随手拍摄的“野外”（in-the-wild）照片集中，用一次前向传播预测出一个三维高斯场景；这类照片集中有路人和其他瞬态物体，光照不断变化，照片也经过了不同相机管线的处理。
- **它怎么做。** 它建立在 AnySplat 之上，这是一个无需位姿的前馈模型，其中带 DPT 头的 Transformer 预测相机位姿、深度和高斯。一个冻结的教师模型看到的是输入的干净版本，并为看到野外版本的学生模型提供位姿和深度目标。干净与野外的数据对来自真实的成对采集、合成的遮挡物和颜色变化，以及逐场景优化重建得到的伪干净渲染图。学生模型还为每个视图预测一个瞬态掩码，在光度损失和高斯融合中降低不可靠像素的权重；并为每个视图预测一个双边网格（bilateral grid）：一个由仿射颜色变换构成的低分辨率网格，把规范渲染结果映射为该照片的外观。
- **新在哪里。** NeRF in the Wild 和 WildGaussians 等逐场景方法能处理这些效应，但速度很慢；早期的前馈野外方法则各自只解决了问题的一部分；WildAnySplat 同时处理瞬态物体和外观变化。作者报告在 RealX3D 上提升最大：使用 9 个视图时 PSNR 达到 19.83 dB，比次优方法 WildSplatter 高约 2 dB；在 NeRF On-the-Go 上使用 12 个视图时，它把 AnySplat 主干的成绩从 14.14 dB 提高到 15.24 dB。他们列出了局限：存在大面积或持续运动区域的场景；超出双边网格低频颜色变换能力的外观变化；以及来自逐场景优化的教师监督，它需要额外的预处理，还可能把教师的偏差和伪影传递下去。
- **与 CG 的联系。** 逐图像外观和瞬态处理最初是为 NeRF in the Wild 引入的（[NeRF]({{ '/blog/2026/neural-rendering-02-nerf/' | relative_url }})第 8.3 节）；在这里，它们被搬进了一个前馈预测器（[三维重建：从经典到前馈]({{ '/blog/2026/3d-vision-09-3d-reconstruction-classic-to-feed-forward/' | relative_url }})第 7 节，以及[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})第 7 节中的前馈高斯）。双边网格是相机颜色处理的一个紧凑的、逐照片的替身。

### 19. [MeRM: Large Mesh Reconstruction Model via Neural Geometry Tokens](https://arxiv.org/abs/2611.35307) {#pd-19}

*Kai Ye 等（7 位作者，含 Wenzheng Chen 和 Baoquan Chen）· SIGGRAPH Asia 2026，ACM TOG 45(6)，文章编号 239（已录用）· 首次提交 2026-11-25 · [DOI](https://doi.org/10.1145/3842581) · [项目页](https://illusive-chase.github.io/MeRM-Homepage)*

- **它做什么。** MeRM 是一个大型前馈模型，从少量标定过的 RGB 图像重建出显式三角形网格，也就是一个表面，而不是点或高斯。
- **它怎么做。** 作者首先诊断了前馈网格回归为何会产生一团团模糊的表面。在常见的设计中，学习得到的三维查询 token 对图像 token 做交叉注意力并接收三维损失，但掌握信息的图像 token 只能间接地获得梯度；预测逐像素深度和法线的模型则没有这个问题。因此，MeRM 先在稠密的深度图、法线图和掩码图上预训练一个多视图 Transformer，并把它的中间 token 用作*神经几何 token*（neural geometry token），这些 token 已经在多个视图之间聚合了几何信息。第二个 Transformer 把这些 token 读成三维潜变量（稀疏体素或向量集），再由一个来自 TRELLIS2 或 3DShape2VecSet 的、冻结的预训练三维形状解码器把它们转换为网格。监督在该解码器的潜空间中进行。
- **新在哪里。** 前馈方法回归点和高斯的效果很好，回归表面却很差。作者报告：在 GSO 上达到最先进的前馈网格重建效果；用 8 个输入视图得到的几何超过了用 128 个视图做优化的结果；在 Stanford-ORB 的真实物体上结果稳健。细薄结构、严重的自遮挡、透明或反光表面，以及远离训练分布的相机布局仍然困难。
- **与 CG 的联系。** 网格与点和高斯之间的取舍，正是[三维表示]({{ '/blog/2026/3d-vision-08-3d-representations/' | relative_url }})（第 3、4 和 8 节）中讨论的表示权衡；前馈趋势则在[三维重建：从经典到前馈]({{ '/blog/2026/3d-vision-09-3d-reconstruction-classic-to-feed-forward/' | relative_url }})（第 7 节）中有梳理。与一团高斯不同，网格可以直接放进引擎、物理仿真器或建模工具。

### 20. [4EVER: Efficient and Exact Rendering for Volumetric Video with 4D Ellipsoids](https://arxiv.org/abs/2611.37956) {#pd-20}

*Florian Hahlbohm 等（5 位作者，含 Marcus Magnor）· 预印本 · 首次提交 2026-11-27 · [项目页](https://fhahlbohm.github.io/4ever)*

- **它做什么。** 它从多视图采集中重建体积视频，并以实时速率渲染，没有四维高斯泼溅中的突跳（popping）、走样和闪烁：每个像素最近的那些图元沿光线被*精确地*积分（包括它们之间的重叠），其余图元则按深度顺序混合。
- **它怎么做。** 每个图元是一个四维椭球；在时刻 $t$ 对它切片，得到一个以恒定速度运动的三维椭球，它在生命周期的两端缩小为零。其密度要么是常数，要么是柔和的 Epanechnikov 分布；无论哪种，单个图元沿光线的积分都有闭式解。分块光栅化器对每个像素最近的 16 个片元做精确积分（包括重叠部分），其余片元按每个分块的深度顺序合成，同时一个正则项把不透明度推向这些最近的片元。图元至少被加宽到像素覆盖区域的大小（空间抗锯齿），并且至少要存在两帧（时间抗锯齿，即帧率的奈奎斯特条件）。对于快速运动，运动内容用带速度的稠密图元初始化，每个图元有自己的优化器时钟，使存在时间很短的图元不会在两次被观测之间的帧中逐渐消失。
- **新在哪里。** 四维高斯从 3DGS 继承了三个近似：用投影代替沿光线的积分；每个视图做一次全局排序；不考虑像素覆盖区域和帧率。EVER 为静态场景去掉了前两个近似，但它需要光线追踪器，而且其图元的边缘是硬的。作者报告，在公认的基准上，无论是整帧还是运动区域，均方误差都比以往方法低 10% 以上；在 RTX 4090 上，Neural 3D Video 达到 252 FPS。他们的 WebGL 查看器在笔记本电脑上达到 39–112 FPS，在手机上达到 17–53 FPS，比 CUDA 光栅化器低 0.7–1.4 dB。
- **与 CG 的联系。** 它用光栅化的工具回答了[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})（第 3 节）中“精确积分还是泼溅”的问题：分块、逐分块排序，以及一个与 Mip-Splatting 思路相同的覆盖区域滤波器（[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})第 1 节）。两帧的最短生命周期，就是把[光栅化]({{ '/blog/2026/graphics-02-rasterization/' | relative_url }})（第 7 节）中的采样定理应用到时间轴上。可以对比 SteadySplats（[第 01 期条目 9]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-09)），它改用随机透明来避开排序；体积视频则是[采集到 VR]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})的内容。

### 21. [Warp-2DGS: Learnable Warped Kernels for 2D Gaussian Splatting](https://arxiv.org/abs/2611.40152) {#pd-21}

*Huibin Li、Chul Min Yeum · NeurIPS 2026，spotlight（已录用）· 首次提交 2026-11-29 · [项目页](https://matt-v50.github.io/Warp-2DGS/)*

- **它做什么。** 它通过扭曲每个高斯核的形状，而不是把高斯换成另一种核，让二维高斯泼溅（2DGS）中的平面高斯（面元，surfel）能够表示锐利的边缘和精细的结构。
- **它怎么做。** 每个面元的局部坐标都有一个可学习的单调重映射 $D$，每条切向轴一个，于是核变为 $\exp(-\tfrac12(D\_u(u)^2+D\_v(v)^2))$。每个重映射都是分段线性的，经过固定的端点 $(-1,-1)$ 和 $(1,1)$ 以及一个自由的内部节点：每条轴两个参数，每个图元四个参数（一个平滑变体改用单调三次 PCHIP 插值）。移动节点会使轮廓变得不对称，一侧陡峭，另一侧平缓；把节点放在对角线上则恢复普通的高斯。光栅化器的包围盒被放大以覆盖扭曲后的核，一切都留在可微的 2DGS 管线之内，只用渲染损失进行训练。
- **新在哪里。** 在一个用少量核拟合方波的一维测试中，作者发现，他们测试的每一种替代核都会出现吉布斯现象（Gibbs phenomenon），即在跳变处过冲和振铃，而单调扭曲可以避免这一点。他们报告：在 Mip-NeRF 360 和 Tanks and Temples 上取得基于 2DGS 的方法中最好的 PSNR；在每一种图元预算下都优于 2DGS；边界附近的 PSNR 更高；2DGS 的网格质量保持不变；代价是训练时间大约延长 35–45%。扭曲只有一个节点，因为使用多个节点时，相邻节点会漂移到一起，并且不再分开；又因为它沿两条切向轴是可分离的，它无法在其他角度的边缘上放置锐利的过渡，那里可能仍有一些振铃。
- **与 CG 的联系。** 不连续处的振铃是采样理论中的重建滤波器问题（[光栅化]({{ '/blog/2026/graphics-02-rasterization/' | relative_url }})第 7 节）：少数几个光滑、对称的核之和会在阶跃处过冲。2DGS 本身在[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})（第 2 节）中有介绍，高斯作为一种表示则见[三维表示]({{ '/blog/2026/3d-vision-08-3d-representations/' | relative_url }})（第 8 节）。可以对比 4EVER（条目 20），它保留简单的核，转而对其做精确积分。

## 4. 世界模型

面向游戏、机器人和自动驾驶的视频与交互式世界模型，以及 JEPA 和评测。上个月，有两个系统把世界状态从像素中移了出来：由引擎掌握状态，视频模型只负责渲染（第 01 期的 [Matrix-Game 4.0]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-23) 和 [BoxWorld]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-26)）。本月则带来了几项检验，说明了这一转变为何重要。The Flip Test（25）发现，视频世界模型并不跟踪决定未来的状态；DriveOddsBench（27）发现，采样出的驾驶未来远远过于自信（下文有深入解析）；反事实世界模型（Counterfactual World Models，26）则证明了只用事实数据训练的模型对“如果……会怎样”无法给出什么回答，以及物理如何填补这一空缺。构建型的论文都让状态保持显式。PlayGen2（23）学习一个三维世界状态，并用一个单独的网络渲染它；M2R（28）把生成的外观存储在网格表面上；GPWM（24）预测三维粒子的运动；Cosmos（22）把一族世界基础模型变成交互式仿真器，它们还能渲染外部仿真器的状态。截至 2026 年 12 月 3 日，这七篇都是预印本。背景知识见[视频世界模拟器]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }})、[JEPA、评测与开放问题]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})，引擎方面见[AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})。

### 22. [Interactive World Simulation with Cosmos for Physical AI](https://arxiv.org/abs/2611.06627) {#pd-22}

*NVIDIA（团体作者；88 位署名贡献者，按字母顺序排列）· 预印本 · 首次提交 2026-11-04 · [项目页](https://research.nvidia.com/labs/cosmos-lab/cosmos-simulation) · [代码](https://github.com/nvidia/cosmos)*

- **它做什么。** 这是一套通用的后训练方案，把 Cosmos 世界基础模型变成交互式仿真器。它们根据不断传入的动作或场景控制逐块（chunk）生成视频，使人或机器人策略可以留在回路中。三个已发布的示例都由 Cosmos3-Nano 初始化，分别涵盖机器人动作、从仿真器到视频的转换，以及多相机驾驶。
- **它怎么做。** Cosmos 3 是一个混合 Transformer（mixture-of-transformers）模型，有一个自回归的语言“推理器”（reasoner）塔和一个去噪的“生成器”（generator）塔。该方案让生成器的注意力在块与块之间具有时间因果性：一个块只能看到更早的块和已经到达的控制信号；在一个块内部，控制信号保持干净，帧则被去噪。训练分四个阶段。首先，一个双向阶段在完整的时间上下文中让基础模型适应目标领域及其控制信号；这个模型用来初始化因果模型，之后还在自强制（self forcing）中充当教师。接着，教师强制（teacher forcing）在记录的历史上训练因果模型。一致性蒸馏仍然在记录的历史上进行，把去噪步数削减到几步。然后，带分布匹配蒸馏的自强制让学生模型从它自己生成的块继续生成，最终每个块只需 4 次去噪计算。运行时，已完成块的键和值被缓存在一个有界的历史窗口内，编译后的去噪、CUDA graph 重放和一个轻量解码器则消除了额外开销。Cosmos3-Nano-Sim-Bimanual 预测相机导航和双臂机器人动作会产生什么结果。Cosmos3-Nano-Sim-Transfer 把仿真器的深度、分割、边缘或模糊视频转换为逼真的 RGB 视频，而物理状态仍由仿真器掌握。Cosmos3-Nano-Sim-Auto 生成同步的多相机驾驶视频以及激光雷达（LiDAR）数据。
- **新在哪里。** 它是一套可复用的方案，在导航、操作、视频转换和驾驶上都发布了代码和检查点，而不是单一领域的演示。作者报告，双臂模型在一块 GB300 GPU 上、640x352 像素下达到 48.1 FPS。在一项 Isaac Lab 研究中，仿真器的物理保持不变，只改变策略的相机输入：与原生 RTX 渲染相比，转换模型把人形机器人苹果抓放任务的完成次数从 32 次中的 22 次提高到 27 次，并在 4 种外观条件中的 3 种下表现更好。作者说明这些是校准集上的结果；在六个策略检查点上，差异从 -12.5 到 +15.6 个百分点不等。多相机驾驶尚未达到实时（七个相机的 RGB 视频在 32 块 GPU 上为 23.2 FPS，加上激光雷达后在 16 块 GPU 上为 16.7 FPS，都低于 30 FPS 的视频帧率），论文也强调，仿真器对训练策略是否有用，需要单独的闭环验证。
- **与 CG 的联系。** 转换模式就是 Matrix-Game 4.0 和 BoxWorld（[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-23)）中“引擎 + 生成器”的设计，只不过放进了一个开放的技术栈。外部仿真器是引擎，它的深度或分割视频扮演 G-buffer 的角色（[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})），生成器则为其“着色”，这正是[AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})中讨论的混合方案。流式运行时属于引擎工程：有界缓存是一个固定的内存预算；更长的块能摊薄开销，却会延迟对下一个控制信号的响应，这就是在途帧（frames in flight）所涉及的延迟与吞吐量的权衡（[GPU API 与渲染图]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})）。因果模型的各个训练阶段用的是[生成模型基础]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }})中讲解的教师强制和自强制，针对的是[视频世界模拟器]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }})中的推演漂移。

### 23. [PlayGen2: Learning Real-Time Playable Worlds with Explicit 3D State](https://arxiv.org/abs/2611.07867) {#pd-23}

*Jihai Zhang 等（6 位作者，含 Qi Dou 和 Yu Cheng）· 预印本 · 首次提交 2026-11-05 · [代码](https://github.com/MajorDavidZhang/PlayGen-2)*

- **它做什么。** 它是一个《毁灭战士》（Doom）的交互式世界模型，把游戏世界保存在一个显式的、持久的三维状态中，神经网络只用来渲染它。
- **它怎么做。** 世界记忆包含：静态几何的体积占据网格；一个掩码，标记哪些体素已经有了占据值（在开始时给定，或由更早的预测写入），这样未知的空间就不会被误认为空无一物；玩家的状态；以及一张按身份索引的实体表，每个实体有类别、位置、高度、半径和速度。一个世界状态模型用三维卷积编码器和一个共享的上下文 Transformer，读取玩家周围这部分记忆的局部裁剪。随后，一个发现 Transformer 补全几何并添加新看到的实体，一个转移 Transformer 预测玩家和其他实体在动作作用下如何运动。更新会写入持久记忆，游戏运行时不做任何碰撞校正：不穿墙的运动是学出来的。一个单独的渲染器（潜空间扩散 Transformer）根据从状态投影得到的深度图和语义图、最近的若干帧以及动作，绘制第一人称画面。生成的图像从不反馈到状态预测中。训练使用由一个基于规则的控制器在一张地图（Freedoom 2，MAP01）上录制的约 500 小时游戏数据。模型都很小：状态模型 4,120 万参数，渲染器 2,910 万参数，分辨率为 160x120 像素。
- **新在哪里。** 只把世界保存在生成帧中的世界模型，在长时间游玩后会丢失世界的结构。作者与 PlayGen（Yang 等，2024）进行了比较，这是一个在同一张地图上训练、基于帧的模型：它的视频到五分钟时已明显退化，而 PlayGen2 在一分钟、五分钟和十分钟时的 LPIPS 都保持在 0.41 到 0.44 之间。十分钟后，他们报告接触错误率为 5.2–6.8%（与障碍物接触或落地时出现严重穿透的情况），并且 82.1–85.6% 的动作可以从生成的画面中识别出来。该模型能零样本运行社区地图包中七个未见过的关卡，能把两个单人模型组合成一个多人游戏（在对手应当可见的时刻恰好显示对手，准确率为 96.3%，而 MultiGen 报告的是 75.4%），并且接受以状态编辑的形式加入生命值和死亡等规则。作者报告，在 M4 Pro MacBook Pro 上，后端延迟约为每帧 160 毫秒（4 步去噪时为 6.2 FPS）。
- **与 CG 的联系。** 渲染器相当于一个延迟着色（deferred shading）pass：由世界状态计算出的深度缓冲和语义缓冲就是它的 G-buffer（[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})）。持久性来自表示，即[三维表示]({{ '/blog/2026/3d-vision-08-3d-representations/' | relative_url }})中描述的那种占据网格，而不是来自长上下文窗口。[Matrix-Game 4.0]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-23) 和 [BoxWorld]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-26)（第 01 期）通过编程实现掌握状态的引擎；PlayGen2 则连同碰撞在内，学习状态更新本身。另见[AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})和[视频世界模拟器]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }})。

### 24. [GPWM: Modeling the World as 3D Particle Motion](https://arxiv.org/abs/2611.08338) {#pd-24}

*Robert Ren 等（8 位作者，含 Katerina Fragkiadaki；前两位作者贡献相同）· 预印本 · 首次提交 2026-11-05 · [项目页](https://robertren1122.github.io/gpwm/)*

- **它做什么。** GPWM 是一个生成式世界模型，它以粒子未来的三维运动来预测场景将如何运动，刚体则用刚体变换表示。一个模型就涵盖了刚体、弹性体、弹塑性体、颗粒和布料的动力学，包括与杆、夹爪和手的交互。
- **它怎么做。** 给定几帧观测到的、被跟踪的三维粒子，一个 U 形的多分辨率时空 Transformer 用流匹配（flow matching）对每个粒子的未来运动去噪。扩散强制（diffusion forcing）给每个未来帧分配各自的噪声水平，因此生成可以流式进行：近处的帧被确定下来，远处的帧仍可修改；长推演则把多个 16 帧窗口串联起来。训练语料 ParticleWorlds 包含来自六个物理领域的 2,550 万帧。若要从一张图像开始，先由 SAM 3 分割物体，SAM 3D 重建它们的网格，MoGe-2 把它们放置在度量尺度上；从网格表面采样的粒子被赋予物理属性，再由模型向前推进。在规划方面，作者通过梯度优化生成器的潜在噪声，或用交叉熵方法搜索它。
- **新在哪里。** 学习型三维仿真器通常是确定性的，只预测较短的时间跨度，并且专精于一种材料或一种交互。作者报告，在六个领域中，取其专用模型和统一模型中较好的一个，与每个领域最强的基线相比，预测误差平均降低 31%（各领域为 6–67%），例如自由落体从 53.0 mm 降到 40.0 mm，推动从 23.9 mm 降到 13.3 mm。推演能在超过 16 帧预测窗口 55 倍的长度内保持连贯（衣物折叠最多 898 帧）；在动作空间中搜索失败的拾取任务上，规划取得了成功。作者指出，模型需要完整的、被跟踪的三维状态，因此感知问题并没有解决；而且在某些设置下，统一模型落后于专用模型。
- **与 CG 的联系。** 它是基于粒子的仿真在学习与生成方面的对应物；粒子正是[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})中 PBD、SPH 和 MPM 背后的表示。它直接在三维物理空间中工作，而不是在像素中。通过去噪预测整条轨迹，是[生成模型基础]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }})中的扩散强制思想；另见[三维与四维世界生成]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})中的显式三维状态。

### 25. [The Flip Test: Video World Models Fail to Learn the World State](https://arxiv.org/abs/2611.19822) {#pd-25}

*Mi Luo 等（13 位作者，含 Ming-Hsuan Yang 和 Ed H. Chi）· 预印本 · 首次提交 2026-11-15 · [项目页](https://flip-test.github.io/)*

- **它做什么。** 这是一个基准，检验视频世界模型是否跟踪世界的状态。一个离桌子边缘还差几毫米的盒子，和同一个超出边缘几毫米的盒子，会有不同的未来；因此，一个跟踪状态的模型必须为这两个几乎相同的起点预测出不同的视频。
- **它怎么做。** 每个任务都有一个裕量（margin），例如悬出量或间隙，其正负决定结果。第 1 级给出最小对（minimal pair）：位于边界两侧、几乎相同的两张首帧。只有两次推演都显示出正确结果，这一对才算答对，所以随机猜测的得分是 25%。第 2 级加入同样大小、但始终停留在边界同一侧的步长，检验预测是否只在未来真正改变的地方才改变。第 3 级在边界两侧扫描 30 个状态，以描绘一条响应曲线。两个视觉-语言评判模型从每段生成的视频中读出结果。总共有 1,680 张首帧，来自 10 个仿真（MuJoCo）任务和 15 个真实世界任务。
- **新在哪里。** 以往的物理基准评判的是视频看起来是否合理；这个基准则直接探查决策边界本身。作者报告，他们测试的 11 个视频世界模型无一通过：最强的模型平均成对准确率为 18.3%，低于随机猜测的 25%。对于不改变真实未来的控制步长和会改变真实未来的步长，这些模型的预测改变得一样频繁；在稠密扫描中，它们的响应曲线是平的。给定同样的首帧，一个视觉-语言模型在边界附近给出了近似 S 形的响应，而一个在图像中测量距离的编程智能体（coding agent）则落在真实边界附近，这表明做出判断所需的信息在画面中是可见的。当提示词说明了真实结果时，最好的视频模型从 18.3% 提高到 73.7%：主要的失败在于读取状态，而不在于画出未来；不过即便如此，最好的模型仍有超过四分之一的对答错。
- **与 CG 的联系。** 作者用 Wu 等（NeurIPS 2017）的视觉去动画（Visual De-animation）管线来分析这种失败：感知（即逆向图形学）恢复出状态，物理引擎推进状态，图形引擎渲染状态。视频模型把这三者折叠进同一个网络。测量距离的智能体把第一阶段显式化，从而恢复出边界，就像[可微渲染与逆向渲染]({{ '/blog/2026/graphics-12-differentiable-and-inverse-rendering/' | relative_url }})在进行任何仿真之前先恢复场景参数一样。物理引擎会把到边缘的距离当作一个变量来维护，这正是支持本节中显式状态设计的论据。它是[JEPA、评测与开放问题]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})意义上的一项评测结果，并与 Orbia（[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-22)）的回访测试互为补充。

### 26. [Counterfactual World Models: JEPAs That Reason About "What If"](https://arxiv.org/abs/2611.24778) {#pd-26}

*Randall Balestriero、Yann LeCun 和 Kerda Varaku · 预印本 · 首次提交 2026-11-18 · [代码](https://github.com/galilai-group/counterfactual-WM)*

- **它做什么。** 它让世界模型能够回答针对个体的“如果……会怎样”：在刚刚推动过这条船的那股看不见的水流中，如果船换一个航向，它会停在哪里？它不需要反事实数据，不需要额外参数，也不需要重新训练。
- **它怎么做。** 作者首先证明，只用事实转移训练的模型，无论拥有多少数据或多大容量，都无法单靠自己回答这个问题，因为不同的反事实世界可以产生完全相同的事实数据。物理提供了缺失的结构。当动作和隐藏的扰动作为两个独立的力进入系统时，它们的相互作用是步长 $h$ 的二阶量，因此在一阶近似下，扰动会使每个动作的结果偏移相同的量。于是，反事实结果就等于观测到的结果加上模型预测的两个动作之间的差：$\hat z\_{t+1}(a^\prime) = z\_{t+1} + \mu(z\_t, a^\prime) - \mu(z\_t, a\_t)$，其中 $\mu$ 是一个普通的事实预测器。他们证明这一估计相对于扰动方差的误差以 $O(h^2)$ 为界，并为从不成对的事实数据中学习证明了一个与之匹配的极小极大下界；他们还描述了这一估计失效的情形：在接触等不连续处、在坐标折叠处，以及对按比例缩放指令的扰动。
- **新在哪里。** 残差修正在控制领域（扰动观测器）和加性噪声因果模型中早已为人熟知。这篇论文说明了它们在何时对学习得到的世界模型成立，并且在冻结的像素编码器下依然有效。使用建立在冻结的 DINOv2 和 MAE 特征上的 JEPA 世界模型，作者报告：在四个渲染仿真器上，反事实 $R^2$ 从 38–46% 提高到 86–96%；在一个水下航行器上，使用十六倍的事实数据时达到 90–94%；换用另外四个冻结编码器时达到 81–95%。在事后规划（hindsight planning，即事后追问哪个动作本可以达到目标）中，该方法在 35–69% 的事件中找到了这个动作；一个拥有仿真器但看不到结果的预言机（oracle）规划器只在 14–23% 的事件中找到。
- **与 CG 的联系。** 这个论证用的正是[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})中分析时间积分器精度阶数的那套推算。在一个很短的步长内，每个力使状态改变 $O(h)$，而一个力只能通过这一改变来影响另一个力的作用，因此它们的相互作用是 $O(h^2)$。同样的推理也解释了为什么在一个时间步内分几个子更新分别施加各个力，具有一阶精度。实验把物理仿真器渲染成像素，再用冻结的编码器读取，这正是[JEPA、评测与开放问题]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})中的 JEPA 设定。

### 27. [DriveOddsBench: Are Driving Video World Models Aligned with Real-World Odds?](https://arxiv.org/abs/2611.29275) {#pd-27}

*Jiaxi Liu 等（4 位作者）· 预印本 · 首次提交 2026-11-22，最新版本为 2026-11-28 的 v2 · [项目页](https://hhjj233.github.io/DriveOddsBench-page/) · [代码](https://github.com/hhjj233/DriveOddsBench)*

- **它做什么。** 这是一个预注册（pre-registered）的基准，它不仅检验驾驶视频世界模型的每个样本看起来是否真实，还检验模型采样出的各种未来，其出现频率是否与现实中一样。
- **它怎么做。** 200 段留出的 Argoverse 2 历史（2 秒的前视相机视频）各自只有一个记录下来的未来，因此真实概率是未知的。于是这个基准使用秩（rank）。如果模型采样的 16 个未来与真实未来来自同一分布，那么在每段历史中，真实结果在排序列表中的 17 个可能位置都是等可能的，因此无需任何概率标签，就可以把不同历史的秩汇总起来（下文有深入解析）。一套经过验证的测量工具由跟踪器和视觉里程计组成，从生成的未来和真实的未来中读出相同的量，例如 4 秒后与前车的距离，或自车前进的距离。真实未来要先经过模型自己的自编码器，这样两者都带有相同的解码器伪影。验证性分析在测量任何一段测试视频之前就已事先确定。
- **新在哪里。** 现有的评测只评价每个样本看起来有多真实。作者在五类场景、35,200 个采样未来上评估了 11 个世界模型，既有通用模型，也有驾驶专用模型。他们报告，没有一个模型是对齐的，而且所有模型都过于自信：在 28–61% 的情况下，真实结果低于或高于全部 16 个样本（从 Orbis 2 的 28.0% 到 DriveLaW-Video 的 61.2%），而一个校准良好的模型只会在 11.8%（2/17）的情况下让真实结果落在样本范围之外。条目 22 中各示例所基于的模型 Cosmos3-Nano 为 29.5%。五个模型在与前车的距离上存在显著偏差，有的把前车放得太远，有的太近；而误差最大的是自车运动：三个模型让自车移动得太远，四个移动得太少。九个模型胜过气候态预报（climatology，一种忽略场景、从其场景类别的全部结果中抽样的预报），但并不对齐。模型类型和规模都不能预测哪个模型最接近：10 亿参数的 Orbis 2 胜过 160 亿参数的 Cosmos3-Nano 和 220 亿参数的 LTX-2.5。这些历史最长只有 2 秒，并且只来自美国城市。
- **与 CG 的联系。** 被用作仿真器的世界模型就是一个采样器，而采样器必须用它声称所抽样的分布来检验。渲染器的测试套件本着同样的精神检验[光线与路径追踪]({{ '/blog/2026/graphics-05-ray-and-path-tracing/' | relative_url }})中的重要性采样器：用卡方检验，把采样方向的直方图与采样器应当遵循的密度进行比较。在这里，密度是未知的，每段历史也只有一次真实抽样，这就是该基准使用秩的原因。评测见[JEPA、评测与开放问题]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})，采样见[生成模型基础]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }})。

**深入解析：用秩代替概率。** 对同一段历史，从模型中取 $N$ 个样本，再取一个真实结果。如果它们都来自同一个分布，那么这 $N+1$ 个值是可交换的：每种排列都同样可能，因此真实结果落在 $N+1$ 个秩位置中任何一个的可能性都相同。其中有两个位置位于样本之外，即低于所有样本或高于所有样本，所以

$$
\begin{aligned}
&\Pr\big(\text{real outcome outside all } N \text{ samples}\big)\\
&\qquad= \frac{2}{N+1} = \frac{2}{17} \approx 11.8\% \quad (N = 16).
\end{aligned}
$$

无论场景如何，这在每段历史中都成立，这就是不同历史的秩可以汇总成一张直方图的原因。校准良好的模型给出平坦的秩直方图（rank histogram）。样本过窄的模型会过于频繁地让真实结果落在样本之外，因此直方图呈 U 形。样本有偏移的模型会让真实结果偏向一侧，因此直方图是倾斜的。下图在玩具高斯数据上演示了这一点。它还能让人对报告中的 28–61% 有个直观的感受：在这个样本只是过窄的玩具模型中，样本离散程度约为真实离散程度的 0.65 时就已经给出 28%，约为 0.3 时给出 61%。偏移同样会提高这一比例；论文发现，十一个模型中有六个主要是因为样本有偏移才错过真实结果，所以真实模型未必有这么窄。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-rank-calibration.svg" caption="玩具蒙特卡洛实验中的秩校准（不是论文的数据）。每段历史有一个从 $\mathcal{N}(0,1)$ 抽取的真实结果，以及 16 个从 $\mathcal{N}(b,s^2)$ 抽取的模型样本。(a) 在 100,000 段历史上，真实结果在 16 个样本中的秩（17 个区间）：校准良好的模型（s = 1）平坦地位于 1/17；过度自信的模型（s = 0.5）呈 U 形，两端的区间各约 0.20，中间约 0.03；有偏差的模型（b = 0.5）则是倾斜的。(b) 随着离散因子 s 缩小，真实结果落在全部 16 个样本之外的概率。虚线是校准值 2/17 = 11.8%；色带是作者对十一个模型报告的 28–61%，在这个样本只是过窄的玩具模型中，对应 s 约在 0.65 到 0.3 之间。" %}

**算例。** 当 $N = 16$ 时，校准良好的模型让真实结果高于其全部样本的概率为 $1/17 \approx 5.9\%$，低于全部样本的概率也相同。如果样本的离散程度只有真实离散程度的一半（$s = 0.5$），这个玩具模型给出约 39%：真实结果逃出样本范围的频率是应有频率的三倍多。一个把 16 个样本的范围当作可能未来集合的规划器，就会以这样的频率感到意外。下面的代码复现了子图 (b)：

```python
import numpy as np

rng = np.random.default_rng(0)
N, M = 16, 200_000                        # samples per history, histories
y = rng.standard_normal(M)                # one real outcome per history
for s in [1.0, 0.65, 0.5, 0.3]:           # spread of the model's samples
    x = s * rng.standard_normal((M, N))   # N model samples per history
    rank = (x < y[:, None]).sum(axis=1)   # rank of the real outcome, 0..N
    outside = np.mean((rank == 0) | (rank == N))
    print(f"s = {s:.2f}: real outcome outside all samples in {outside:.1%}")
# s = 1.00: 11.7%   s = 0.65: 27.8%   s = 0.50: 39.5%   s = 0.30: 60.2%
```

**秩看不到什么。** 汇总后的直方图平坦是必要条件，但不是充分条件。忽略场景的气候态预报同样能通过汇总的秩检验：对于随机抽取的一段历史，它的抽样和真实结果来自同一个总体，尽管对于每一段含有信息的历史，它都与该历史的真实分布不同（论文的命题 2）。因此，该基准另外加入了一个适当评分（proper score），即连续分级概率评分（continuous ranked probability score，CRPS），并报告模型相对于气候态预报的技巧（skill）。作者证明，在对历史取平均后，

$$
\begin{aligned}
\mathrm{CRPSS}_Q &= 1 - \frac{U + D_Q}{U + I}\\
&= \frac{I - D_Q}{U + I} \le \frac{I}{U + I},
\end{aligned}
$$

其中 $U$ 是给定历史后结果仍然具有的不确定性，$I$ 是历史所携带的信息量，$D\_Q$ 是模型 $Q$ 与真实条件分布之间的距离。气候态预报的得分为 0；只有当模型与现实的距离小于历史中的信息量（$D\_Q \lt I$）时，它的得分才大于 0；而只有真实的条件分布才能达到上界。作者报告，Orbis 2 消除的误差最多，达到气候态预报误差的 56%，但它仍然没有对齐：技巧和校准回答的是不同的问题，一个基准两者都需要。

### 28. [A Mesh to Remember: Persistent Appearance for Interactive Video Worlds](https://arxiv.org/abs/2611.32445) {#pd-28}

*Joonghyuk Shin 等（10 位作者，含 Laura Leal-Taixé 和 Haithem Turki）· 预印本 · 首次提交 2026-11-24 · [项目页](https://research.nvidia.com/labs/sil/projects/m2r/)*

- **它做什么。** M2R（Mesh to Remember）让交互式视频世界记住地点、物体和智能体的样子。回访的房间或被移动过的物体会以不变的样貌重新出现，两个观察同一场景的智能体看到的也是同样的东西。
- **它怎么做。** 渲染器是一个少步数的因果视频扩散模型，以一段代理视频为条件：场景的网格和智能体的包围盒，从每个智能体的相机出发、用平面着色（flat shading）光栅化而成。它为每个智能体保留一个 8 帧的短时间缓存，以及一个所有智能体共享的表面记忆。表面记忆以每个网格表面上的单元为索引，存储渲染器自身注意力的键和值；单元用物体自身的坐标系表示，因此记住的外观会随物体一起移动。每个单元保存两次观测：第一次（永不替换）和最近一次。当表面重新进入视野时，光栅化网格就能告诉渲染器应该读取哪些单元。智能体由其包围盒生成，并以同样的方式被记住。若不压缩，存储的特征在 30 FPS 的 720p 视频中每分钟约占 54 GiB；一个只在渲染器自身推演上拟合一次、以 8 位存储的主成分投影，使它们缩小到 1/18。模型只在用虚幻引擎（Unreal Engine）渲染的合成多智能体片段上微调，并在来回往返的回文式相机路径上学会写入和读取自己的记忆。
- **新在哪里。** 以往的方法要么把生成的颜色绘制回几何上，这是一种有损的拷贝，每一步都必须重新渲染、重新编码；要么关注过去的每一帧，其内存随推演增长。作者报告，M2R 的物体恒存性（object permanence）是最佳基线的两倍以上（例如 91.5 对 34.7），跨智能体一致性也接近翻倍（两个智能体时为 80.0 对 42.6）。它以 40 FPS 渲染 720p 视频，把 8,000 帧的推演控制在 45 GiB 显存之内；尽管只在合成数据上训练，它仍能零样本地用于真实的室内扫描，以及由编程智能体构建的世界。
- **与 CG 的联系。** 这是面向生成式渲染器的纹理空间缓存。外观以物体的坐标系存在于表面上，就像光照贴图把烘焙的光照保存在第二套 UV 布局中一样（[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})；UV 见[着色与纹理]({{ '/blog/2026/graphics-03-shading-and-textures/' | relative_url }})），而光栅化变成了记忆查找。由于记忆附着在几何上，每个观察者都共享它，这正是多智能体测试和回访测试所要求的。它是 L3G-World（[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-28)）潜在高斯记忆的一个基于网格的近亲；另见[三维表示]({{ '/blog/2026/3d-vision-08-3d-representations/' | relative_url }})中的网格，以及[三维与四维世界生成]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})中把显式三维当作记忆的做法。

## 5. 具身智能

人形机器人、操作智能体、足式导航、策略优化与世界-动作模型（world-action model）。这个类别中贯穿着两条主线。第一，图形学仿真正在成为机器人的基础设施：HALO（29）完全在仿真中、在程序化生成且光照已烘焙的住宅里训练人形机器人的自主能力；STRING（33）给智能体一个可以在其中预演的多物理场引擎；NablaPO（34）则借助 GPU 物理引擎精确的接触导数来训练控制器（下文有深入解析）。第二，智能体通过显式的中间层来行动，而不是把像素直接映射为电机指令。AMP1（31）让通用模型通过一个几何工具框架（harness）指挥机械臂；ROAM（32）把视觉-语言判断变成高程图中的图层；GSWAM（35）在一个共享的三维高斯空间中预测动作和未来场景；Social Humanoid（30）则用同一套共享词表来表示人和机器人的运动。截至 2026 年 12 月 3 日，七篇中有三篇已被录用或已发表：Social Humanoid 和 GSWAM 被 CoRL 2026 录用，ROAM 发表于 Science Robotics。背景知识见[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})、[视觉-语言-动作模型]({{ '/blog/2026/embodied-ai-05-vision-language-action-models/' | relative_url }})和[物理与仿真引擎]({{ '/blog/2026/graphics-engine-05-physics-and-simulation-engines/' | relative_url }})。

### 29. [Perceptive Humanoid Motion from Simulation](https://arxiv.org/abs/2611.06908) {#pd-29}

*Siyuan Hu 等（8 位作者，含 Matthias Müller 和 Vladlen Koltun）· 预印本 · 首次提交 2026-11-04 · [项目页](https://apple-aiml-research.github.io/ml-halo/)*

- **它做什么。** HALO 是一个人形机器人自主系统，把第一人称相机图像和自由形式的语言映射为全身运动。它完全在仿真中训练，所用的视觉-语言-运动数据是在大约一千个程序化生成的住宅中合成的（运动跟踪器还会从重定向的人体动作捕捉片段中学习），运行时则全部在 Unitree G1 上机载完成。
- **它怎么做。** 每个训练片段都是在仿真中组装出来的，而不是通过遥操作采集的。一个程序化生成器（Infinigen）构建房间。一个运动学运动扩散模型根据文本片段、路径点和关键帧姿态合成全身轨迹，正向运动学校验器则就脚步滑动、穿透地面、腾空阶段和关节限位为多条候选轨迹打分，并保留得分最高的一条。运动在房间中回放，渲染出机器人头戴鱼眼相机会看到的画面，并对色温、曝光、模糊和传感器噪声做大幅随机化。部署的系统有三层。一个视觉-语言模型大约每两秒把请求拆分成子任务。一个运动生成器（由冻结的 20 亿参数视觉-语言编码器和扩散 Transformer 解码器组成）以 3 Hz 把当前图像和子任务转换为 5 秒的全身计划。一个 50 Hz 的跟踪器根据深度和本体感觉执行计划；它由每项技能的 PPO 专家蒸馏成一个学生模型，再用强化学习微调而成。这些技能包括坐到椅子上、走到请求中提到的物体跟前、侧身穿过半开的门、从桌子下面爬过，以及推箱子。
- **新在哪里。** 遥操作和可穿戴采集每获得一小时数据，至少要花费一个人一小时；在这里，语料规模则随算力扩展。训练中没有见过任何真实住宅，也没有扫描测试场地，作者报告在六个未建图的真实环境中零样本迁移，360 次试验的成功率为 91%。
- **与 CG 的联系。** 数据引擎就是一条图形管线：程序化内容生成、运动学约束下的运动合成，以及渲染。对全部 3,200 万帧训练数据做路径追踪，每帧要花 13.2 秒，而在 Isaac Sim 中做实时光线追踪每帧只需 56–87 毫秒；因此作者把每个房间的直接光照和间接光照一次性烘焙进每个物体的纹理，这正是[实时渲染技术]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})中光照贴图的思想。他们报告，在烘焙从未使用过的视角上，中位误差为 3.8 个灰度级（满量程 255）；烘焙后的房间在 MuJoCo 和 Isaac Sim 中渲染的结果，与 Blender 的差别分别在 1.5 和 2.0 个灰度级以内。校验器检查运动合成和全身逆运动学（IK）所关心的脚部接触和关节限位（[动画与角色]({{ '/blog/2026/graphics-09-animation-and-characters/' | relative_url }})）；另见[物理与仿真引擎]({{ '/blog/2026/graphics-engine-05-physics-and-simulation-engines/' | relative_url }})中的域随机化，以及[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})中的仿真到现实。

### 30. [Social Humanoid: Socially Responsive Human-Humanoid Interaction](https://arxiv.org/abs/2611.08407) {#pd-30}

*Vongani H. Maluleke 等（10 位作者，含 Jitendra Malik、Trevor Darrell 和 Angjoo Kanazawa）· CoRL 2026（已录用）· 首次提交 2026-11-05 · [项目页](https://von31.github.io/social-humanoid/)*

- **它做什么。** 它让一台 29 自由度的 Unitree G1 人形机器人对人类搭档做出回应：根据搭档的运动生成并执行协调的全身运动，并在搭档被遮挡时预判其运动。
- **它怎么做。** 人和机器人的运动由一个共享码本的 VQ-VAE 进行 token 化，因此单个序列模型可以在同一套离散词表中同时推理两个身体。一个扩散强制 Transformer（Diffusion Forcing Transformer）以 30 步 DDIM 采样，根据搭档的运动自回归地生成机器人的下一批 token 以及搭档的预期运动；搭档的运动是在重力对齐的坐标系中由 RGB-D 重建出来的。一个现有的全身跟踪控制器（SONIC）以 50 Hz 执行生成结果。训练数据来自对五个动作捕捉数据集（Chi3D、Hi4D、Harmony4D、Inter-X 和 Embody3D）的两遍重定向，建立在交互网格（interaction mesh）表述和 OmniRetarget 的优化器之上。第一遍用接触自适应的权重把一个人重定向到机器人上。第二遍按接触程度加以门控，改变搭档的姿态而不是其尺度，使接触和够及范围仍能与更矮的机器人对齐。
- **新在哪里。** 人形机器人通常被当作孤立的智能体来训练，而把每个搭档各自独立地重定向，会破坏交互中的接触和空间结构。重定向后的数据构成了一个新的、时长 260 小时的人-人形机器人交互（Human-Humanoid Interaction）基准。与 OmniRetarget 相比，作者报告手腕误差更低（在 CHI3D 上为 0.50 cm 对 1.38 cm），下游跟踪策略在 Harmony4D 上的成功率更高（97% 对 81%）。他们报告在仿真和真实机器人上都实现了协调的、与人对齐的行为，从相机帧到指令的中位延迟为 308 毫秒。共享词表还使实时的影子遥操作（shadow teleoperation）成为可能，而无需基于优化的重定向。
- **与 CG 的联系。** 双角色重定向是一个角色动画问题。Ho、Komura 和 Tai（SIGGRAPH 2010）的交互网格能在两个身体的比例改变时保持它们之间的空间关系；重定向和 IK 见[动画与角色]({{ '/blog/2026/graphics-09-animation-and-characters/' | relative_url }})。根据一个角色的运动生成另一个角色的运动，就是反应式运动生成，在这里通过机器人控制器形成闭环（[具身智能与 XR 和人机交互]({{ '/blog/2026/embodied-ai-06-embodied-ai-meets-xr-and-hci/' | relative_url }})）。

### 31. [On Agentic Manipulation Policies](https://arxiv.org/abs/2611.09892) {#pd-31}

*Omid Bagherieh 等（13 位作者，含 Matthias Müller 和 Vladlen Koltun）· 预印本 · 首次提交 2026-11-06，最新版本为 2026-11-24 的 v4 · [项目页](https://apple-aiml-research.github.io/ml-amp/)*

- **它做什么。** 它探讨一个直接、逐步指挥机械臂的通用 AI 模型，能否胜过专用的操作策略。它提出了 AMP1，这是此类智能体式操作策略（agentic manipulation policy，AMP）的一个参考工具框架，无需修改即可在单臂、双臂和移动操作机器人上运行。
- **它怎么做。** 模型在一个持久的 Python 解释器中工作。它通过 SDK 读取相机图像、深度、标定和机器人状态，以及一个由分割出的物体构成的场景模型：融合点云中的体素簇，每个簇的顶面被挤出成一个封闭网格。它发出带时间的末端执行器路径点和夹爪动作。工具框架对路径点做插值：位置线性插值，姿态沿旋转测地线插值，并采用最小加加速度（minimum-jerk）的时间安排；然后求解逆运动学，拒绝无法到达或速度过快的轨迹，并返回原因。碰撞检查交给模型自己负责，它可以调用一个检查机械臂与物体网格是否碰撞的函数。基础工具框架没有内置的抓取、推动或放置技能，所以模型在每个片段中都要自己编写几何代码；它还可以从虚拟视点渲染点云，并在执行前预览一个动作。增强版工具框架加入了一个跨片段保留的记忆。
- **新在哪里。** 以往使用通用模型的方式，要么是编排固定的技能，要么是在执行前写好一个程序；在这里，模型始终留在回路中，拥有完全的控制权。作者报告：在 RoboLab-120 上零样本成功率为 85.6%（领先的 VLA 策略和世界-动作模型策略分别为 49.2% 和 42.9%）；在 CaP-Gym 上取得最先进的结果；在三台机器人、十二项任务的真实世界试验中，108 次有 104 次成功，失败率分别只有强大的 VLA 基线和世界-动作模型基线的 1/20 和 1/15。加入记忆后，RoboDojo 双臂任务的失败率降低到原来的 1/4.6。他们也说明，AMP 目前还不实用，因为机器人在每个片段中有大量时间都在等待模型推理。
- **与 CG 的联系。** 这个工具框架就是一个小型的图形与几何工具包：带内参和位姿的相机投影（[相机与多视图几何]({{ '/blog/2026/neural-rendering-01-cameras-and-multiview-geometry/' | relative_url }})）、点云融合与体素分割、沿 SO(3) 测地线的旋转插值（即 slerp）以及最小加加速度的时间安排和逆运动学（[动画与角色]({{ '/blog/2026/graphics-09-animation-and-characters/' | relative_url }})），还有从虚拟相机渲染，让模型能够查看自己的计划。它用[AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})中“智能体 + 工具”的模式，挑战了[视觉-语言-动作模型]({{ '/blog/2026/embodied-ai-05-vision-language-action-models/' | relative_url }})的范式。

### 32. [Bridging vision-language reasoning and learned control for legged navigation in the wild](https://arxiv.org/abs/2611.25215) {#pd-32}

*Takahiro Miki 等（9 位作者，含 Marco Hutter）· Science Robotics（2026），已发表；arXiv 上的版本是作者版本 · 首次提交 2026-11-18 · [DOI](https://doi.org/10.1126/scirobotics.aee1549) · [项目页](https://roam-hiking.github.io) · [代码](https://github.com/leggedrobotics/roam)*

- **它做什么。** ROAM（Robust Open-world Autonomous Mobility）把视觉-语言模型（VLM）与在仿真中学到的行走和导航策略结合起来，使足式机器人能在高山和城市地形中徒步走完公里级的路线。
- **它怎么做。** VLM 每十秒查看一次相机图像，返回一组语义标签，每个标签带有三个值：风险、“可落脚”（steppable）和偏好区域。例如，碎石小路风险低且受偏好。一个以 6 Hz 持续运行的开放词表分割网络把这些标签转换为逐像素概率，每个像素的值是各标签值按概率加权的平均。这些值图像被投影到机器人高程图的图层中，与高度层并列；高程图由激光雷达和深度数据构建。导航策略读取风险层和偏好层，行走策略读取可落脚层来决定脚的落点。两种策略都是在仿真中用强化学习、基于高度扫描和随机可落脚掩码等抽象输入训练的，因此仿真器从来不需要做到照片级真实。由于 VLM 很慢，一个单独的标志检测器会让机器人暂停，并把标志发送给 VLM。
- **新在哪里。** ROAM 不向 VLM 索要坐标或电机指令，因为那需要 VLM 所欠缺的空间推理能力；它只要标签和值，把几何交给地图和策略。作者报告：在阿尔卑斯山完成了一段 10.1 km、海拔变化 1,220 m 的徒步，96.7% 的时间是自主的，在施工区有两次人工干预；走完了一条 2.38 km 的湖畔步道；在一条 1.2 km 的测试路线上，ROAM 避开了躺在路上的人体模型，并遵守了道路施工标志，而仅基于几何的基线和 ViNT 导航模型都没有做到。他们说明，VLM 的可靠性和空间推理仍是开放问题。
- **与 CG 的联系。** 这个接口是高度场上的一叠纹理图层。语义值作为额外的图层被投影到 2.5D 高程图中，不受偏好的地形被编码为一个虚拟的高度增量，因此导航策略会把它当作一段宁可不爬的斜坡。训练中使用的可落脚掩码是经过阈值化的 Perlin 噪声，也就是[体积与参与介质]({{ '/blog/2026/graphics-10-volumes-and-participating-media/' | relative_url }})中生成云的那种程序化噪声。行走策略建立在[面向机器人的强化学习]({{ '/blog/2026/embodied-ai-02-reinforcement-learning-for-robots/' | relative_url }})中介绍的、使用高度图的教师-学生训练之上。

### 33. [STRING: A Schema-Thinking Robot Agent That Learns from Embodied Experience in a Multiphysics World](https://arxiv.org/abs/2611.39251) {#pd-33}

*Zhi Cao 等（11 位作者，含 Yin Yang、Chenfanfu Jiang、Li Fei-Fei 和 Jiajun Wu）· 预印本 · 首次提交 2026-11-29*

- **它做什么。** 一个机器人智能体从一次人类示范中学习涉及可变形物体、接触丰富的双手任务，方法是在 STRING World 中预演它们；STRING World 是作者从零构建的多物理场引擎。之后，它在一台配有灵巧手的真实双臂机器人上执行这些任务，既不需要遥操作数据，也不需要策略网络。
- **它怎么做。** 在 STRING World 中，每一类材料都有专门的求解器，所有求解器都在同一个共享时钟上推进。有限元处理弹性固体和薄壳（布料、卡片，以及能保持折痕的纸）。物质点法处理颗粒、液体和断裂物质。一个以细小步长推进的琴弦模型驱动一块向麦克风辐射声音的音板，一个空气求解器则在一个能量一致的步骤中与薄壳耦合。机器人作为移动边界进入每个求解器。引擎把各求解器计算出的量作为可观测量返回给智能体：接触反力、滑移、空气冲量、应变、损伤，甚至求解器的迭代次数。智能体从三台标定相机录下的一次示范出发，在仿真中预演任务，拟合材料参数，并抽象出物理图式（schema）：用这些可观测量上的谓词写成的角色、关系、阶段和力的范围。例如，“张紧”在两个锚点承受方向相反的反力且没有滑移时成立。在机器人上，它按子目标逐一跟随预演出的轨迹，并在实时三维重建上重新求解，每个谓词都被编译成一项相机能够执行的检查。
- **新在哪里。** 基于语言模型构建的机器人智能体通常积累的是特定于任务的技能或程序，而灵巧操作策略需要遥操作数据。STRING 保存的是图式，它们凭借关系结构进行迁移：绳子与鞋带相匹配，而不是与杆子相匹配。在十项真实任务上（从给绳子打结，到用吹风机把纸飞机吹得飞起来），作者报告平均成功率为 50.0%，而使用同样的示范和同样的仿真器，最强的通用智能体只达到 2.5%。在最难的四项任务上，STRING 达到 43.8%，最好的微调策略为 27.5%。目前还没有任何 STRING World 场景能实时运行：作者报告，每仿真一秒所需的计算时间，从竖琴琴弦的约 19 秒到纸飞机的约 13 分钟不等。
- **与 CG 的联系。** STRING World 是一套为智能体打包的图形学仿真栈：写成增量势最小化形式的隐式欧拉法、带膜能量和铰链能量的薄壳、MPM，以及一个空气求解器。隐式欧拉法和布料在[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})中有介绍，生产级引擎则见[物理与仿真引擎]({{ '/blog/2026/graphics-engine-05-physics-and-simulation-engines/' | relative_url }})。不寻常的是它的输出。除了渲染的画面，引擎还把内部量作为智能体的感官暴露出来，这比[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})中的传感器模型更进了一步。一次录制的人类示范加上仿真中的预演，取代了[模仿学习]({{ '/blog/2026/embodied-ai-04-imitation-learning/' | relative_url }})中的策略所需要的大量遥操作示范。

### 34. [NablaPO: Ultra-Efficient Policy Optimization Through Environment Gradients](https://arxiv.org/abs/2611.39503) {#pd-34}

*Weyl Lu 等（5 位作者，含 Yubei Chen）· 预印本 · 首次提交 2026-11-29 · [项目页](https://sailab.ai/nablapo/) · [NablaEngine 代码](https://github.com/sailab-ai/NablaEngine)*

- **它做什么。** NablaPO（在 arXiv 标题中用 nabla 符号书写）是一个一阶策略优化器，它用物理仿真器的精确梯度训练机器人控制器，在一块 GPU 上把数小时的强化学习缩短到几分钟。
- **它怎么做。** 策略在批量的短仿真窗口上训练（人形机器人为 64 步，基准任务为 8 步），这些窗口从回放缓冲区中的状态开始，窗口之外的价值由一个 TD($\lambda$) 评论家（critic）给出。三个组件让梯度变得可用（下文有深入解析）。每个样本的动作梯度都相对于批次中位数进行裁剪。裁剪后的梯度经其 RMS 归一化，变成固定的目标动作，策略在几个小批量步骤中向这些目标回归，这就在动作空间中形成了一个自动的信赖域（trust region）。作者的 GPU 引擎 NablaEngine 计算 MuJoCo 接触动力学的精确伴随（adjoint）；他们报告，伴随计算比 MuJoCo Warp 快 8–12 倍，前向步进快 5 倍。
- **新在哪里。** PPO 等零阶强化学习只对仿真器采样，从不查看其内部；而早期的一阶方法在接触丰富的任务上会发散。在全部 40 段 LAFAN1 动作片段上训练一个策略时，作者报告：NablaPO 用 1.5 分钟就达到了一次耗时 6 小时的 PPO 训练的平台水平，用 5.3 分钟达到了 SuperMimic 报告的 3 小时后的得分，用 17 分钟达到了 InstantTrack 在 2.6 小时后的平台水平。它的最终回报也更高（0.929 对 0.890），没有摔倒，在 200 秒的时间跨度上，根节点漂移只有对比方法的 1/2.1 到 1/7.6；跟踪器从仿真直接部署到实体 Unitree G1 上运行，没有用真实数据微调。在 16 个 DeepMind Control 和 Brax 任务中，它在 14 个任务上比 PPO 更快达到峰值回报的 80%，在 13 个任务上取得最高的最终回报，并在运行过 SHAC 和 AHAC 这两种早期一阶方法的每个任务上都胜过它们。使用同一个学习器，人形机器人 3 分钟学会速度跟踪，10 分钟学会搬起 2 kg 的箱子，20 分钟学会在十种地形上行走。
- **与 CG 的联系。** NablaEngine 用隐函数定理（implicit function theorem）对 MuJoCo 的接触求解求导：它不展开牛顿迭代，而是在收敛解处对最优性条件求导，这正是 DiffGIPC 对 IPC 接触所采用的方法（[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-02)）。它为每个 MuJoCo 模型生成 CUDA 内核，在一个融合内核中计算整个控制步的伴随，并使用固定顺序的归约，使梯度能够逐位复现。SuperMimic 学习的是仿真器的可微代理（[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-31)）；NablaPO 则直接对仿真器本身求导。反向传播是一种伴随方法，与[可微渲染与逆向渲染]({{ '/blog/2026/graphics-12-differentiable-and-inverse-rendering/' | relative_url }})中伴随光传输的思想相同。这一结果挑战了[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})中的结论，即对于接触丰富的行走任务，基于采样的强化学习通常仍然胜过可微仿真。

**深入解析：梯度精确，样本嘈杂。** NablaPO 在仿真器 $s\_{t+1}=f(s\_t,a\_t)$ 的短窗口上优化策略，奖励为 $r\_t$。一个 $H$ 步窗口的目标是折扣奖励加上学习到的评论家在窗口末端给出的价值，

$$
J=\sum_{t=0}^{H-1}\gamma^{t}\,r(s_t,a_t)+\gamma^{H}\,V_\phi(s_H),
$$

反向传播则运行最优控制中的伴随递推（与论文一样，这里省略了折扣）：

$$
\begin{aligned}
\frac{\partial J}{\partial a_t} &= \frac{\partial r_t}{\partial a_t}+\lambda_{t+1}^{\top}\frac{\partial f}{\partial a_t},\\
\lambda_t &= \frac{\partial r_t}{\partial s_t}+\lambda_{t+1}^{\top}\frac{\partial f}{\partial s_t}.
\end{aligned}
$$

协态（costate）$\lambda\_t$ 是窗口剩余部分关于状态的梯度；它从末端评论家的梯度出发，每次向后传递一步，而 NablaEngine 精确地提供 $f$ 的雅可比矩阵，包括接触在内。随后，每个样本的动作梯度 $g\_i$ 相对于批次中位数进行裁剪，并转换为目标 $y\_t$；策略在几个小批量步骤中最小化 $\mathcal{L}(\theta)$，向这些目标回归：

$$
\begin{aligned}
\tilde g_i &= g_i\,\min\Big(1,\ \frac{\kappa\,\mathrm{median}_j\,\lVert g_j\rVert}{\lVert g_i\rVert}\Big),\\
y_t &= a_t + \delta\,\frac{\tilde g_t}{\mathrm{RMS}(\tilde g)},\\
\mathcal{L}(\theta) &= \sum_t \big\lVert \pi_\theta(o_t) - y_t \big\rVert^2 .
\end{aligned}
$$

前两行为每次更新设定了上界。至少有一半样本的范数不小于中位数 $m$，而当 $\kappa\ge 1$ 时，裁剪后这些范数仍不小于 $m$，因此对于 $d$ 个关节，整个批次上的 RMS 不会低于 $m/\sqrt{2d}$；同时，任何裁剪后的梯度都不超过 $\kappa m$。因此，无论原始梯度的尺度如何，每个目标在 RMS 意义上让每个关节至多移动 $\sqrt{2}\,\kappa\,\delta$：在 G1 上取论文中的 $\kappa=3$ 和 $\delta=0.03$ rad 时，约为 0.127 rad。作者指出，如果不裁剪，一个离群样本会把它的目标移动约 15 rad，并让其余样本冻结不动。

为什么要裁剪精确的梯度？作者发现，精确的接触梯度不是有偏的，而是重尾的。个别样本的范数可达批次中位数范数的 $10^9$ 到 $10^{10}$ 倍，而批次中 99.9% 的样本尺度都正常。在 SHAC 那样的全局范数裁剪下，一个这样的样本就会主导整个批次的范数，把其他所有样本缩小到几乎为零；三个人形机器人跟踪的随机种子全部在五分钟内触发了梯度爆炸保护。下图用我自己的一个玩具模型展示了一个相关的效应，但它并不是论文中的机制。论文把离群值追溯到掠射撞击和几何过渡，其尾部随反向传播的步数增长；而玩具模型中的噪声来自刚硬接触落在时间网格上的位置，它影响许多样本（17% 的样本超过中位范数的三倍），而不只是少数几个。一个质量为 1 的球从 0.3 到 1.5 m 之间的高度 $h\_0$ 出发，以速度 $v\_0=a+b\,h\_0$ 向上抛出，这是一个双参数策略 $\theta=(a,b)$。地面是一个刚硬的 Hunt-Crossley 接触，即一个刚度为 $k$、带有速度相关阻尼的弹簧，其力在触地瞬间从零开始。积分器是步长 1 毫秒的半隐式欧拉法（semi-implicit Euler），损失为 $(y\_T-0.8)^2$，即在 $T$ = 1.2 秒时与 0.8 m 目标高度之差的平方。每个样本的梯度都沿全部 1,200 步向前传播，因此它是离散仿真器的精确梯度。参考值是平均损失在 65,536 个高度上的中心有限差分。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-contact-gradients.svg" caption="精确却嘈杂的接触梯度，取自我自己用 NumPy 计算的一维玩具模型（不是论文的引擎、任务或数据）。一个从高度 $h\_0$ 以速度 $v\_0$ 向上抛出的球，落在刚度为 $k$ 的 Hunt-Crossley 地面上（半隐式欧拉法，步长 1 毫秒）；损失为 $T$ = 1.2 秒时的 $(y\_T-0.8)^2$。(a) $h\_0$ = 1 m 时，$k=10^3$ 和 $10^5$ N/m 下每个样本的损失随 $v\_0$ 的变化，各自附有二次趋势线。在 $10^5$ 时，曲线随撞击落在时间网格上的位置而起伏（残差最大 0.016，而 $10^3$ 时为 0.00007），因此在这个窗口内精确斜率改变了 54 次符号，而趋势斜率为 -0.26。(b) $k=10^3$、$10^4$ 和 $10^5$ 时每个样本的梯度范数（高于各个值的样本比例，双对数坐标），并标出中位数 1 倍和 3 倍处的裁剪阈值；中位数从 0.23 增长到 7.0，第 99 百分位数从 1.06 增长到 124。(c) 在 1,000 个随机批次上，批次梯度与参考值之间夹角的中位数随批次大小的变化。在 $k=10^5$ 时（标注为 $10^5$ 的曲线），普通均值（实线）在样本数达到 256 之前一直停留在 96–99 度，到 1,024 时仍为 47 度；而按中位数的 1 倍或 3 倍裁剪（虚线、点线）给出约 9–12 度或 15–24 度。标注为 $10^3$ 的曲线是软地面的对照：在那里，普通均值从 16 个样本时的 6 度改善到 1,024 个样本时的 1 度，而按中位数 1 倍裁剪则一直停留在 5 度左右。裁剪并非没有代价，因为它会使估计产生偏差：在 $k=10^5$ 时对全部 65,536 个样本，$\kappa$ = 3 的裁剪均值范数是参考值的 7.7 倍，方向偏离 15.5 度；$\kappa$ = 10 时，它的方向偏离 158 度。" %}

**算例。** 起伏从何而来？从 $h\_0$ = 1 m、$v\_0$ = 1.5 m/s 出发，球在 $t=(v\_0+\sqrt{v\_0^2+2gh\_0})/g\approx 0.630$ 秒后落地，且落地时间每 m/s 变化 $dt/dv\_0=(1+v\_0/\sqrt{v\_0^2+2gh\_0})/g\approx 0.135$ 秒。因此，要把撞击时刻移动一个 1 毫秒的步长，$v\_0$ 只需改变约 0.0074 m/s。撞击每跨过一次步长边界，离散的接触序列以及随之而来的反弹就会发生一点变化。子图 (a) 中 0.2 m/s 的窗口包含 27 个这样的周期，而精确斜率在每个周期中改变两次符号：共 54 次符号变化。刚度决定起伏的大小。一次接触大约持续 $\pi\sqrt{m/k}$：在 $k=10^5$ N/m 时约 10 毫秒，只有十步；而在 $k=10^3$ N/m 时约 100 毫秒，有一百步，那里的起伏不到前者的 1/200。把步长缩小到十分之一能让起伏变小（到约 $1.5\times10^{-4}$），但不能消除它们。导数是精确的，它忠实地对这些起伏求导，而起伏的斜率（中位数幅值 6.1）远远超过趋势的斜率（0.26）。对高度取平均只能缓慢地抵消它们：在 $k=10^5$ 时，每个样本的信噪比为 0.0047，因此一个批次需要约 46,000 个样本才能使信噪比达到 1，而在 $k=10^3$ 时只需约 8 个。相对于中位数的裁剪以偏差为代价去除了离群值。在 $k=10^3$ 时，普通均值本已准确（16 个样本时偏离约 6 度，1,024 个时偏离 1 度），而 $\kappa=1$ 的裁剪无论批次多大都偏离约 5 度。裁剪均值在 $k=10^5$ 时方向良好，这只是这一特定设置下的性质，并不普遍：裁剪削去了起伏中陡峭的一侧，所以裁剪均值跟随的是平缓的一侧，而在这里平缓的一侧恰好与趋势同向。取 $T$ = 0.9 秒、目标高度 0.3 m 时，平缓的一侧方向相反，同一个玩具模型中，对全部样本求得的裁剪均值（$\kappa=1$）与参考方向相差约 177 度，而普通均值的偏差只有几度（随随机种子而变）。这个玩具模型无法说明 NablaPO 的另外两大支柱（信赖域和快速的精确引擎），也无法说明一阶和零阶方法如何随策略规模扩展。下面的代码复现了子图 (a) 和子图 (c) 中的一个点，批次大小为 64（具体角度取决于随机批次）：

```python
import numpy as np

def rollout(h0, v0, k, dt=1e-3, T=1.2, g=9.81, alpha=0.1):
    """Ball on stiff ground (Hunt-Crossley); returns y_T and dy_T/dv0."""
    y, v = h0.copy(), v0.copy()
    dy, dv = np.zeros_like(y), np.ones_like(y)   # forward-mode sensitivities
    for _ in range(int(round(T / dt))):
        d = -y                                    # penetration depth
        on = (d > 0) & (1 - alpha * v > 0)
        f = np.where(on, k * d * (1 - alpha * v), 0.0) - g
        df = np.where(on, -k * (1 - alpha * v) * dy - k * d * alpha * dv, 0.0)
        v, dv = v + dt * f, dv + dt * df          # semi-implicit Euler
        y, dy = y + dt * v, dy + dt * dv
    return y, dy

# (a) one height, launch speed swept across a narrow window
v0 = np.linspace(1.40, 1.60, 4001)
for k in [1e3, 1e5]:
    yT, dy = rollout(np.ones_like(v0), v0, k)
    slope = 2 * (yT - 0.8) * dy                   # exact dL/dv0, loss (y_T - 0.8)^2
    print(f"k = {k:.0e}: median |dL/dv0| = {np.median(np.abs(slope)):.3g}, "
          f"sign changes = {np.sum(np.diff(np.sign(slope)) != 0)}")

# (c) policy v0 = a + b*h0: per-sample gradients, then batches of 64
rng, k, theta = np.random.default_rng(0), 1e5, np.array([1.0, 0.5])
h0 = rng.uniform(0.3, 1.5, 65536)
yT, dy = rollout(h0, theta[0] + theta[1] * h0, k)
g = (2 * (yT - 0.8) * dy)[:, None] * np.stack([np.ones_like(h0), h0], 1)
def loss(th):
    return np.mean((rollout(h0, th[0] + th[1] * h0, k)[0] - 0.8) ** 2)
e = np.eye(2) * 1e-2                              # reference: finite differences
ref = np.array([(loss(theta + e[i]) - loss(theta - e[i])) / 2e-2 for i in range(2)])

def clip(gb, kappa):                              # per-sample, relative to the median
    n = np.linalg.norm(gb, axis=1)
    return gb * np.minimum(1, kappa * np.median(n) / n)[:, None]

def angle(u):                                     # degrees between u and the reference
    c = u @ ref / np.linalg.norm(u) / np.linalg.norm(ref)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))

batches = [g[rng.integers(0, len(g), 64)] for _ in range(1000)]
for name, est in [("plain mean", lambda b: b.mean(0)),
                  ("clipped, kappa = 1", lambda b: clip(b, 1).mean(0)),
                  ("clipped, kappa = 3", lambda b: clip(b, 3).mean(0))]:
    print(f"{name:18s}: median angle to the reference "
          f"{np.median([angle(est(b)) for b in batches]):5.1f} deg")
# k = 1e+03: median |dL/dv0| = 0.147, sign changes = 0
# k = 1e+05: median |dL/dv0| = 6.11, sign changes = 54
# plain mean 93.5 deg, clipped (kappa = 1) 10.9 deg, clipped (kappa = 3) 20.5 deg
```

### 35. [GSWAM: A Unified Gaussian World Action Model for Robotic Manipulation](https://arxiv.org/abs/2612.01342) {#pd-35}

*Chengzhi Zhao 等（7 位作者，含 Yanjie Li）· CoRL 2026（已录用）· 首次提交 2026-12-01，最新版本为 2026-12-02 的 v2 · [项目页](https://xyz1206.github.io/GSWAM/)*

- **它做什么。** 它是一个世界-动作模型，在三维高斯泼溅空间而不是二维图像中，联合生成机器人动作并预测未来场景。
- **它怎么做。** 一个前馈重建器（Splatt3R，与相机的深度和标定对齐）把每个视图转换为一个像素对齐的高斯网格，每个像素一个由 14 个数（中心、尺度、旋转、不透明度和颜色）描述的高斯。由于这个网格看起来像一张图像，一个由图像 VAE 初始化的 VAE 就可以压缩它。这个 GSVAE 对几何和外观分别设有分支，并用跨视图一致性损失和新视图上的渲染损失训练。每个潜在图块（patch）有一个三维锚点，即其前景高斯的中心；每个动作 token 则带有末端执行器的三维位置，因此场景 token 和动作 token 处于同一个三维空间中。一个注意力取决于锚点之间相对位移的扩散 Transformer 同时为两者建模，并用流匹配训练。场景和动作各自有独立的流时间步，使同一个模型既可以同时生成动作和未来场景，也可以预测给定动作将产生的场景。
- **新在哪里。** 大多数世界-动作模型预测的是二维视频，这使跨视图一致性以及像素与末端执行器动作之间的对齐都难以学习。作者报告：在 LIBERO 上平均成功率为 85.4%（WorldVLA 为 79.1%，UWM 为 77.3%）；在单视图 RLBench 上为 65.7%，分别比基于高斯的 ManiGaussian 和 DP4 高 20.9 和 14.1 个百分点，多视图时为 74.3%；在五项真实机器人任务上为 61.6%，分别比 Diffusion Policy 和 UWM 高 24.4 和 10.8 个百分点。在 RLBench 上，它预测的场景也优于 ManiGaussian（PSNR 22.86 dB 对 16.24 dB，深度误差 3.82 cm 对 7.09 cm）。去掉三维锚点位置编码和相对注意力后，LIBERO 成功率降到 69.2%。在 LIBERO 上一次推理约需 634 毫秒；使用多视图 RGB-D 输入时需要标定相机，若只用一台 RGB 相机，LIBERO 成功率降到 79.8%。
- **与 CG 的联系。** 高斯成了机器人世界模型的状态，比只用于渲染的泼溅数字孪生更进了一步，例如第 01 期的 [Splat2Act]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-29) 和 [Zero-HLM]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-34)。像素对齐网格是一个技巧，它让一组三维高斯在 VAE 看来像一张图像，而渲染出的视图则监督训练；见[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})和[三维与四维世界生成]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})。把 token 锚定在三维位置上，是在世界空间而不是屏幕空间中的位置编码。

## 6. 人机交互 / XR / AR / VR

触觉（haptics）、无障碍文本输入、眼睛合成、实体输入（tangible input）、AR 内容创作、空间视频（spatial video）与显示。贯穿其中的主线是为每一位观察者量身定制的 XR。触觉输入/输出接口（36）学习每位佩戴者实际在哪里感受到刺激，AdaptType（37）根据每位用户的能力组合出 VR 文本输入方式，EyeDiT（38）合成有解剖学依据的眼睛，用来训练头显所依赖的眼动追踪器（eye tracker），MidasTUI（39）把手边的任何物体变成控制器，BrickDisplay（42）则依靠视觉系统补全轮廓的方式。有两篇论文把用户自己的世界带进头显：Vibe Coding Reality（40）让编程智能体掌握房间的模型，Splatialize（41）把普通的单目视频片段变成空间视频。截至 2026 年 12 月 3 日，只有 BrickDisplay 已经发表（IEEE TVCG），其余六篇都是预印本。背景知识见[具身智能与 XR 和人机交互]({{ '/blog/2026/embodied-ai-06-embodied-ai-meets-xr-and-hci/' | relative_url }})、[面向 AR/VR 的三维视觉]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})和[采集到 VR]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})。

### 36. [A wearable input/output interface learns personalized models of haptic perception](https://arxiv.org/abs/2611.09708) {#pd-36}

*Wen Li 等（8 位作者，含 Bozhi Tian 和 Pedro Lopes）· 预印本 · 首次提交 2026-11-06 · [硬件、代码与数据](https://github.com/humancomputerintegration/electrotactile-thermal-illusion)*

- **它做什么。** 它是一种可穿戴设备，既刺激前臂的皮肤，又感知佩戴者在哪里感受到了刺激，并利用这个闭环为每位用户学习一个个人化的触觉感知模型。
- **它怎么做。** 一个由 36 个电触觉（electrotactile）电极组成的 6x6 阵列与电容式触摸层集成在一起，因此刺激位置与用户通过触摸来报告感觉的位置共享同一个以身体为参照的坐标系；作者报告，前臂上触摸定位的平均误差为 1.90 mm。一个珀耳帖元件（Peltier element）负责加热，而电触觉刺激会改变温热被感受到的位置，这种效应称为热牵涉（thermal referral）。作者根据 24 名参与者的知觉图（percept map）建立前向模型，预测某种刺激模式会在哪里被感受到：触觉用的是一个经逐用户偏移修正的群体平均模型，牵涉的温热感用的是一个贝叶斯模型，后者还可以借助用户的触觉图来引导。每个模型只需每位用户五次试验即可完成标定。反演前向模型（作者称之为逆向渲染，inverse rendering）就是选出预测知觉最接近期望知觉的那一对电极。
- **新在哪里。** 感知到的位置与执行器所在的位置不同，而且因人而异，差别很大：作者报告，两名参与者的知觉图之间的平均距离为 19.3 至 44.8 mm，而前臂的两点辨别阈（two-point discrimination threshold）约为 17.5 mm。对于触觉，群体平均模型（不加和加上个人偏移校正）把逆向渲染的误差从 27.8 mm（按电极对的中点选择）分别降到 20.0 mm 和 18.4 mm。对于温热感，单用热模型时误差与中点法相比没有显著差别（25.3 mm 对 27.7 mm），但加入触觉引导后误差降到 19.2 mm；对于触觉图与热感图吻合良好的参与者，则降到 8.7 mm。在一项有 12 名新参与者的测试中，与经过电极中点的重建相比，参与者更常认为由触觉引导的热模型对热动画（thermal animation）的重建与自己的感觉相符。作者展示了 VR 中的个性化触觉渲染、人际触觉交流、视觉到触觉的感觉替代（sensory substitution）以及机器人遥操作。
- **与 CG 的联系。** 它把[可微渲染与逆向渲染]({{ '/blog/2026/graphics-12-differentiable-and-inverse-rendering/' | relative_url }})中“前向模型加反演”的逻辑用到了触觉上：人的感知就是需要标定的“渲染器”，就像驱动显示器之前要先测量它的响应一样。面向遥操作的触觉与多感官反馈，是[具身智能与 XR 和人机交互]({{ '/blog/2026/embodied-ai-06-embodied-ai-meets-xr-and-hci/' | relative_url }})列出的研究机会之一。

### 37. [AdaptType: Accessible and Customizable Multimodal Text Entry in Virtual Reality for People with Upper-Body Motor Impairments](https://arxiv.org/abs/2611.19096) {#pd-37}

*Junhan Kong 等（4 位作者，含 Jacob O. Wobbrock）· 预印本 · 首次提交 2026-11-14*

- **它做什么。** 它是一个面向上半身运动障碍者的 VR 文本输入系统，每位用户都可以组合出与自身能力相匹配的输入技术。
- **它怎么做。** 文本输入被拆分为几项相互独立的选择：输入模态（注视、手或手臂、手指、头部或语音）；模态为语音时使用的辅助指针；选择的触发方式，可以是捏合、自定义的手指或手部手势，或驻留（dwell）；虚拟键盘的大小和位置；以及按字符、单词还是句子输入。由于选项很多，一个语言模型（gpt-4o-mini）会根据用户对运动能力筛查问卷（QuickDASH 加上几道附加问题）的回答推荐若干输入组合，系统再据此生成三个预设，简单的规则则隐藏用户报告自己无法完成的选项。随后，用户在一个也接受语音命令的设置界面中微调结果。这一设计来自与三位运动障碍者进行的协同设计（co-design）会话；研究共有 10 名参与者，使用 Meta Quest Pro。
- **新在哪里。** 大多数现有的 VR 文本输入技术既需要精细运动控制，也需要粗大运动控制，而用户的运动能力差异很大。作者报告，定制的多模态技术与语音大致一样快（转录任务中每分钟 35.03 词对 33.43 词），并且远快于只用注视或只用手的输入（每分钟 6.54 和 6.82 词）。在编辑时，它们的失败率远低于单独使用语音（尝试中的 2.0% 对 15.1%）。在用户调整好配置之后，完成这一阶段的六名参与者达到每分钟 36.26 词、未更正错误率 0.36%，参与者对任务负荷的评价低、对可用性的评价高。样本量很小，作者也把这项研究定位为探索性研究。
- **与 CG 的联系。** 每一项选择都是三维指点（pointing）管线中的一环（由什么来指点，由什么来选择），而键盘的范围以视角来规定：它保持在视野中心 ±35 度以内，按键宽度至少 5 度，以便注视能够命中。注视也是驱动注视点渲染（foveated rendering）的信号，[交互实验室]({{ '/' | relative_url }}#lab)中有它的演示；眼动与手部追踪见[面向 AR/VR 的三维视觉]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})。

### 38. [EyeDiT: Anatomy-Grounded Multi-Modal Eye Generation and Simulation](https://arxiv.org/abs/2611.23670) {#pd-38}

*Yonghan Lee 等（8 位作者，含 Dinesh Manocha 和 Yatong An）· 预印本 · 首次提交 2026-11-18 · [项目页](https://lyhan12.github.io/eyedit)*

- **它做什么。** 它是一个人眼的生成模型：每个样本都包含相互匹配的近眼图像、一个眼前节（anterior segment）OCT 体数据和一个眼部解剖结构的点云，由注视、瞳孔和身份控制，并且可以从新的视点渲染眼睛。这样，眼动追踪器就可以用带有精确标签的合成数据来训练。
- **它怎么做。** 一个多模态解剖 VAE 把所有输入编码进同一个三维潜在网格：OCT 体数据经过三维卷积，分割后的解剖点云经过按标签区分的编码器，近眼图像则与其相机的光线嵌入一起编码，各路编码由一个注意力层融合。它既解码出二维输出，也解码出可从新视图渲染的三维高斯。随后，一个眼睛潜在扩散 Transformer 在四个控制条件下采样潜变量：光轴、瞳孔位置、瞳孔半径和受试者身份。训练数据来自把近眼相机与 OCT 组合在一起、并让受试者注视目标的采集装置：OCT-Cam-2V（78 名受试者，7,931 个 OCT 体数据）和 OCT-Cam-4V（50 名受试者，8,265 个 OCT 体数据），另有一个不含 OCT 的多相机数据集（LightDome）。
- **新在哪里。** 以往的眼睛生成器只从图像中学习，因此无法表示透明的角膜及其后的虹膜，也无法读出瞳孔位置和光轴等解剖信息。作者报告：单视图输入的新视图合成达到 24.9 dB PSNR，以往的眼睛生成器为 21.8 dB；重建达到 26.3 dB，对比方法最高为 18.6 dB；Fréchet 距离为 79.1，对比方法至少为 250。一个公开的眼动追踪网络用他们的合成眼睛训练后，迁移到真实数据上的效果好于用其他生成器的输出训练的同一网络（注视误差 3.5 度对 8.4 度）。该模型是准静态的，也还不能把眼球与周围的眼周区域分开。
- **与 CG 的联系。** 眼动追踪驱动着头显中的注视点渲染和注视输入；在这里则由渲染为追踪器生成训练数据，精确的标签直接从生成的解剖结构中读出。相机光线以普吕克坐标（Plücker coordinates）的形式进入图像编码器，即用六个数（方向和矩）描述一条三维直线；光线与相机模型见[相机与多视图几何]({{ '/blog/2026/neural-rendering-01-cameras-and-multiview-geometry/' | relative_url }})，高斯解码器所用的渲染器见[三维高斯泼溅]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})。眼动追踪本身在[面向 AR/VR 的三维视觉]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})中讨论，[交互实验室]({{ '/' | relative_url }}#lab)则展示了注视点渲染如何利用注视。

### 39. [MidasTUI: Instant Tangible User Interfaces for Wearable Displays using Everyday Objects](https://arxiv.org/abs/2611.34945) {#pd-39}

*Wen Ying 等（4 位作者）· 预印本 · 首次提交 2026-11-25 · [项目页](https://midastui.github.io/)*

- **它做什么。** 它把日常物体即时变成混合现实头显的实体控制器：用户演示如何移动一个物体，系统就判断它应当充当滑块、旋钮、鼠标、小键盘还是其他输入设备。
- **它怎么做。** 这条管线分为四个阶段。“Move Together”从头显的透视（passthrough）相机画面中检测手何时抓住并移动附近的物体，使用 FastViT-T8 图像骨干网络和一个跨 8 帧的 Transformer。“Summon”把一段简短的演示（26 个手部关节的轨迹及其速度和加速度）分类为十种输入类型之一（滑块、旋钮、开关、鼠标、触控板、笔、摇杆、方向键、小键盘和指针）。交互管理器跟踪物体的状态，推断出的输入则依据其维度、运动基元（直线或旋转）、流（连续或离散）和映射（绝对或相对）绑定到某个应用功能上。系统运行在一台 Meta Quest 3 加一块笔记本电脑 GPU 上。
- **新在哪里。** 以往的机会式（opportunistic）实体界面需要预定义的映射或显式配置；在这里，演示本身就是配置。作者报告，在 20 个物体上，检测手是否在操作物体（engagement detection）的 F1 分数为 0.92，在工作站 GPU 上每次推理不到 6 毫秒，部署配置下为 42 FPS。在 16 名参与者的留一参与者（leave-one-participant-out）测试中，通用模型达到 80.9% 的 top-1 准确率和 90.8% 的 top-3 准确率；个性化模型在每类 2–3 次演示后达到 97.5%。在一项有 10 名参与者的照片拼贴研究中，使用 MidasTUI 完成任务的时间比空中（mid-air）输入更长（作者推测，这可能是因为需要找到、拿起和放下物体），但 MidasTUI 在可用性和控制感上的评价更高，体力负荷也更低。
- **与 CG 的联系。** 这是机会式的被动触觉（passive haptics）：物理世界提供了渲染无法提供的触感，而输入层是第一视角的手-物体追踪，[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-39)在介绍 V-JEPA Hand 时讨论过这一点。透视与手部追踪见[面向 AR/VR 的三维视觉]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})。

### 40. [Vibe Coding Reality: Rapid Prototyping of Spatially Aware Augmented Reality Applications](https://arxiv.org/abs/2611.37505) {#pd-40}

*Jan Kolberg 等（4 位作者，含 Shohei Mori 和 Dieter Schmalstieg）· 预印本 · 首次提交 2026-11-27*

- **它做什么。** 它让人们通过向一个了解房间的编程智能体发出提示，来构建具备空间感知的 AR 应用：智能体可以查询物理环境的语义场景图（semantic scene graph），其中包括哪些物体是物联网（Internet of Things，IoT）设备，以及如何控制它们。
- **它怎么做。** 智能体编写 WebXR 应用（three.js 加 XR Blocks 库）。这些应用是纯文本，LLM 生成它们比生成带二进制资产的引擎项目更容易。语义场景图存放在一个数据库服务中，编写代码时的智能体和运行时的成品应用都可以通过 HTTP 查询它。它的工具可以返回房间摘要、对物体和关系的图查询结果（如“monitor on top of desk”）、带包围盒的完整物体记录、26 种 IoT 设备的接口以及示例代码。生成的应用不会硬编码位置或设备地址：它在运行时查询实时场景图，而场景图借助 ArUco 标记与头显的追踪配准。在结束之前，智能体会在无头浏览器中加载项目，读取控制台错误和实时的 three.js 场景图，并据此核对每个所要求的物体、交互和设备动作。
- **新在哪里。** 此前，编程智能体对 AR 应用将要运行的房间一无所知，因此用氛围编程（vibe coding）做出的 AR 应用一直是“空间盲”的。作者在 120 个提示上评估了四个 LLM，并用其中最好的一个重新实现了 16 个已发表的 AR 应用。在一项专家研究中，10 名参与者在 Samsung Galaxy XR 头显上构建了 40 个带 IoT 设备、与空间配准的应用；作者报告，87.5% 的应用被判定为成功，通常只需两次提示（中位数），系统的平均 SUS 得分为 85。参与者也指出了局限：包围盒无法表示桌子下方的空余空间，而且每次会话都必须重新扫描标记。
- **与 CG 的联系。** 这里有两种场景图相遇：房间的语义场景图（物体和关系，一种来自机器人学的结构），以及 three.js 的渲染场景图（节点、变换、材质）；场景图见[游戏引擎解剖]({{ '/blog/2026/graphics-engine-01-anatomy-of-an-engine/' | relative_url }})。检查运行中的场景图是一种图形学原生的测试判据（test oracle），而“智能体 + 工具”的模式正是 [AI 与图形引擎]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})中的那种。把虚拟内容配准到房间，是[面向 AR/VR 的三维视觉]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})要解决的问题，而这篇论文针对的正是 GenXR-Bench 发现的那类物理落地（physical grounding）失败（[第 01 期]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-41)）。

### 41. [Splatialize: Lifting Monocular Video to Real-Time Spatial Video in Minutes](https://arxiv.org/abs/2612.01512) {#pd-41}

*Jiahao Liu 等（4 位作者，含 Lu Qi）· 预印本 · 首次提交 2026-12-01*

- **它做什么。** 它在几分钟内把一段普通的单目视频（针孔或 360 度，任意长度）变成一个四维高斯场景。头显佩戴者随后可以以头显分辨率实时观看立体画面，头部小幅移动时还有运动视差（motion parallax），即受限的 6 自由度，也称 3DoF+。
- **它怎么做。** 它无需训练，也不需要相机位姿。一个单图像高斯预测器（SHARP，每张图像约 120 万个高斯，分布在两个深度层中）只在关键帧上运行；全景图被拆分为 18 个切平面视图（tangent view）。随后，每个高斯沿一条轨迹移动；这条轨迹由关键帧之间逐帧串联的稠密光流构成，断开的链由一个点追踪器补上。一个关键帧的所有轨迹经 SVD 压缩成少数几条共享的基轨迹，因此每个高斯只需存储系数，并能在任意时刻以闭式方式移动。由于每个关键帧的深度都是一次独立的单目猜测，被两次预测看到的同一表面，从偏移后的眼睛位置看去会出现两次，或者在回放切换关键帧时视差发生跳变。因此，一个深度一致性校正把每个高斯沿其视线移动，移动量由一个全局尺度加上一个平滑、有界的对数深度场给出；这个场在关键帧之间拟合，对 360 度视频还在相互重叠的视图之间拟合。回放时在相邻关键帧之间交叉淡入淡出，并共享静态背景。Synth360 是一个带有邻近视点真值视图的合成 360 度数据集，使定量评估成为可能。
- **新在哪里。** 二维转立体的转换没有视差，逐场景的四维重建需要位姿和数小时的优化，前馈四维模型则分辨率低，头部移动时还会留下空洞。作者报告，在针孔和全景基准上，其视觉质量都高于现有方法。一段 2704x2028 的 10 秒视频需要 2.6 分钟和 12.9 GB GPU 显存，一段 8192x4096 的 8 秒 360 度视频需要 24 分钟，而逐场景方法需要数小时，其中两种几乎占满 96 GB 的 GPU 显存。按他们的开销表，每只眼 2913x2913 像素的立体回放，针孔视频为 71 FPS，360 度视频为 72 FPS，其中包含每个高斯的运动；摘要中给出的数字是 80 FPS 以上。该方法只适用于小幅的头部移动，远离拍摄位置时会出现空洞。
- **与 CG 的联系。** 用低秩基来移动高斯，就是混合形状（blendshape）背后的技巧，即少数基形状的线性组合（[动画与角色]({{ '/blog/2026/graphics-09-animation-and-characters/' | relative_url }})），只是这里用在了轨迹上。沿每条视线校正深度，可以让每个高斯留在它的源像素上，因此记录下来的视图保持不变，视差却变得一致；为什么每张单目深度图只能确定到它自己的尺度和偏移，见[深度估计与多视图立体]({{ '/blog/2026/3d-vision-07-depth-estimation-and-multi-view-stereo/' | relative_url }})中的解释。立体与视差属于[两视图几何]({{ '/blog/2026/3d-vision-04-two-view-geometry/' | relative_url }})，而这条管线是从随手拍摄的视频到 VR 内容的一条快速路径（[采集到 VR]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})、[3DGS 前沿]({{ '/blog/2026/neural-rendering-05-3dgs-frontiers/' | relative_url }})）。

### 42. [Large, Protruding 3D Image Presentation Using Multiple Non-Aligned Monitors With Perceptual Transparency Yielding Mixed Reality Presence](https://arxiv.org/abs/2612.02976) {#pd-42}

*Yuri Mikawa、Taiki Fukiage · IEEE TVCG 2026（已在线发表）· 首次提交 2026-12-02 · [DOI](https://doi.org/10.1109/TVCG.2026.3757257)*

- **它做什么。** BrickDisplay 在多台类型各异、彼此没有对齐且之间留有缝隙的显示器上显示一幅大尺寸的立体三维图像。观看者看到图像悬浮在显示器前方，而不是被边框切断。
- **它怎么做。** 每台显示器的位姿通过向一台相机显示 ChArUco 图案来标定，颜色则用色度计匹配到同一个目标（6500 K 白点、gamma 2.2、120 cd/m²）。对每台显示器和每只眼睛，渲染器都构建一个从眼睛指向该显示器矩形的离轴透视视锥（off-axis perspective frustum），使立体图像在各个屏幕之间保持几何一致，并合成红/青互补色立体（anaglyph）图像，供轻便的眼镜观看。感知上的诀窍是知觉透明（perceptual transparency）：当目标的明度介于缝隙和背景的明度之间时，视觉系统会把目标解读为缝隙前方的一个半透明层，并跨过缝隙补全它的轮廓。几种强度缩放方法用来保证这一亮度条件，从选择白色或黑色背景，到只调整显示器边缘附近的强度。
- **新在哪里。** 拼接式三维显示以往需要同一类型且相互对齐的显示器，而边框会充当遮挡线索，使三维图像只能待在屏幕平面之后。在有 19 名参与者的用户研究中，作者发现最重要的是显示器背景相对于物理缝隙的亮度，而精确满足透明条件的复杂强度校正在实践中往往并不必要。在有利条件下（较厚的目标、出屏方向的视差、较窄的缝隙），悬浮图像能带来强烈的混合现实物体存在感（object presence）；这一点用问卷测量，并以 HoloLens 2 作为参照设备。
- **与 CG 的联系。** 其渲染就是 CAVE 和头部追踪的“鱼缸式”VR（fish-tank VR）所用的离轴投影：每个屏幕、每只眼睛各有一个非对称视锥，它是[光栅化]({{ '/blog/2026/graphics-02-rasterization/' | relative_url }})中推导的透视矩阵的推广，多出的 $(r+l)/(r-l)$ 和 $(t+b)/(t-b)$ 两项使视锥发生平移。立体视差属于[两视图几何]({{ '/blog/2026/3d-vision-04-two-view-geometry/' | relative_url }})，ChArUco 标定板则来自[相机标定]({{ '/blog/2026/3d-vision-02-camera-calibration/' | relative_url }})。感知这一面延续了第 01 期 [HoOPOE]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-36) 和[抖动掩盖]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-11)的思路：围绕视觉系统推断出的内容，而不是光学实际给出的内容来设计显示器。

## 本月趋势

下面的矩阵给出每个条目使用或改变了计算机图形学的哪些部分。请按列阅读：和上个月一样，**渲染**（42 篇中 23 篇）和**表示**（21 篇）领先，其后是仿真（16 篇）、几何（14 篇）和交互（13 篇）；动画只出现了四次。块状结构和合计数字一样说明问题：七篇神经渲染论文全都涉及表示，七篇世界模型论文中有六篇涉及仿真，七篇 XR 论文中有六篇涉及交互，七篇图形学论文中有五篇与仿真有关。

{% include blog_figure.liquid path="assets/img/blog/paper-digest/02-cg-matrix.svg" width="80%" caption="与计算机图形学的关系。行是 42 个条目，按类别着色，并标注条目编号和英文简称。列依次为表示、渲染、几何、仿真、动画和交互（图中分别标为 repr.、render、geom.、sim.、anim. 和 interact.）。大圆点表示该论文使用或改变了 CG 的这一部分；底部数字是每列合计。注意其中的块状结构：神经渲染论文（蓝色）集中在表示和渲染两列，世界模型论文（绿色）在仿真列，XR 论文（青色）在交互列，图形学论文（紫色）则主要在仿真列。" %}

**1. 世界模型接受检验，而检验结果偏向显式状态。** 两个基准用世界本身来检验视频世界模型，而不是看它们的画面有多逼真。在 The Flip Test（25）中，两个几乎相同、但真实未来不同的首帧必须引出不同的预测视频；作者报告，受测的 11 个模型无一通过，最好的模型成对准确率为 18.3%，低于随机猜测的 25%。DriveOddsBench（27）检验采样出的驾驶未来是否以与现实相同的频率出现：作者报告，在 28–61% 的情况下，真实结果落在 16 个样本所覆盖的范围之外，而校准良好的模型只有 11.8%（深入解析见条目 27）；条目 22 中各示例所基于的模型 Cosmos3-Nano 为 29.5%。反事实世界模型（26）说明了 JEPA 世界模型在什么条件下，可以在同一股未被观测到的扰动下回答针对个体的“如果……会怎样”，而无需反事实数据。构建型的论文则让状态保持显式：PlayGen2（23）把游戏世界保存在持久的三维状态中，只用网络来渲染它；M2R（28）把地点和物体的外观存储在网格表面上；GPWM（24）预测粒子未来的三维运动；Cosmos（22）则把世界基础模型变成人或策略可以留在回路中的仿真器。这延续了第 01 期“引擎 + 生成器”的主线（[Matrix-Game 4.0]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-23) 和 [BoxWorld]({{ '/blog/2026/paper-digest-01-2026-oct-nov/' | relative_url }}#pd-26)）。

**2. 光传输成为可编辑的线性算子。** 光传输对发出的光是线性的，有几篇论文把这种线性，或者预先计算好的一部分传输，变成了可编辑的光照。DynOLAT（15）预测运动中人物的单光源逐次照明（OLAT）视频，并用目标环境贴图对它们加权来实现重光照（深入解析见条目 15）。神经渲染代理（13）让灯光师在一个固定的制作镜头中移动灯光、调整灯光大小并重新给灯光着色；作者报告以约 30–60 Hz 进行交互式重光照，结果接近路径追踪的真值。LiveRelight（14）预计算粗糙代理网格的形状因子，因此编辑自发光或反照率时只需重新运行辐射度传播，作者报告编辑可在一秒内完成。JADE（5）在半透明物体内部重建可编辑的散射介质，VideoRNG（17）生成可由光线追踪器渲染的可重光照资产，HaloRT（10）推断云中的多次散射光而不是追踪路径，偏振环境贴图（1）则把基于图像的光照从辐射亮度扩展到斯托克斯向量。

**3. 采样与滤波理论回到泼溅和神经纹理中，系统工作则为帧预算争取空间。** Warp-2DGS（21）把替代核产生的振铃追溯到吉布斯现象，并对 2DGS 核进行扭曲而不是替换它。4EVER（20）在光栅化器中对每个像素最近的、相互重叠的四维椭球做精确积分，其余部分按深度顺序混合，避免了四维高斯泼溅中的突跳、走样和闪烁；作者报告在 RTX 4090 上处理 Neural 3D Video 数据集时达到 252 FPS。AF-NTC（11）为神经纹理提供硬件各向异性采样器的三个输入：细节层次、长宽比和方向（深入解析见条目 11）。TTB（16）在测试时把仅解码器视图合成模型的注意力烘焙进一个小型快权重网络。在系统方面，MatrixSplat（12）把高斯混合搬到张量核心上，GSPIM（8）把四维高斯泼溅的一部分搬进存内计算 DRAM，NanoVDB（9）则让稀疏体素网格可以在 GPU 上增长、收缩并改变分辨率。

**4. 图形学仿真与资产成为机器人的基础设施。** B-IPC（6）在一块 GPU 上同时推进数千个 IPC 接触仿真，用于机器人推演；作者报告，仅用一块 H100，峰值即达到每秒 36,000 个环境步。NablaPO（34）用物理仿真器的精确梯度训练机器人控制器，STRING（33）则在一个为此专门构建的多物理场引擎中预演示范过的任务。HALO（29）完全在仿真中训练人形机器人，所用数据是在约一千个程序化生成的住宅中合成的；作者报告，在六个未建图的真实环境中进行的 360 次试验里，成功率为 91%。SimSure（7）把“仿真就绪”变成一种经过测试的属性：作者报告，在 14.5 万个公开资产中，按发布时的原样只有 2% 通过，经过他们的修正后为 80%。在更底层，VolMusCo（3）把角色动画中的体积肌肉带进学习式控制，ParaBMG（2）加速几何处理中的稀疏求解，条目 4 则解释了一种标准弹性材料的奇异性（深入解析见条目 4）。

**5. 机器人智能体通过显式的中间层行动。** AMP1（31）通过一个由相机、深度、物体网格和逆运动学构成的工具框架，让通用模型留在控制回路中；作者报告在 RoboLab-120 上零样本成功率为 85.6%，而领先的 VLA 策略和世界-动作模型策略分别为 49.2% 和 42.9%。ROAM（32）只向视觉-语言模型索取标签和数值，并把它们写入机器人高程图的图层，供学习到的策略读取；作者报告了一次 10.1 km 的高山徒步，96.7% 的时间处于自主状态。STRING（33）把一次人类示范变成按关系结构迁移的图式，GSWAM（35）在同一个三维高斯空间中预测动作和未来场景，Social Humanoid（30）则根据人类搭档的运动生成人形机器人的全身运动。每一次，模型与世界之间的接口都是一种图形学或几何结构：网格与运动学、高度场上的一个图层、仿真器的状态、一组高斯，或者一个经过重定向的身体。

**6. 为每一位观察者量身定制的 XR。** 触觉接口（36）感知每位佩戴者在哪里感受到刺激，并学习其感知的个人模型。AdaptType（37）让每位上半身运动障碍用户根据自身能力组合出一种文本输入技术；作者报告速度约为每分钟 35 词，与语音一样快。EyeDiT（38）生成带有精确标签、有解剖学依据的眼睛，用于训练眼动追踪器。MidasTUI（39）把对日常物体的一次演示动作变成一个实体控制器。BrickDisplay（42）依靠知觉透明而不是物理对齐，在互不匹配的显示器上显示一幅凸出屏幕的三维图像。Vibe Coding Reality（40）让编程智能体掌握用户自己房间的语义场景图，Splatialize（41）则把普通的单目视频变成带运动视差的立体视频。

**接下来值得关注：**

- 已宣布的发布：SimSure-100K 数据集（7）、LiveRelight 的代码和数据（14）以及 DynOLAT 的 OLAT 数据集（15）；HALO（29）和 AMP1（31）指向项目页上的代码，但这次我没能打开这些项目页。
- 第 4 节中的检验是否会成为常规：新的世界模型论文是否会在常用的视频指标旁边报告 Flip Test 或 DriveOddsBench 分数。
- 研究代码之外的精确、抗锯齿泼溅：4EVER（20）已经报告了一个 WebGL 查看器。
- 梯度穿过接触的一阶策略学习：精确的仿真器梯度（34）是否会开始在接触丰富的机器人任务上取代数小时的 PPO，以及批量 IPC（6）能否让这类接触便宜到足以用于训练。
- 本期中的 SIGGRAPH Asia 2026 论文（1、15、18 和 19），以及大会的完整日程。

## 全部条目一览

| # | 类别 | 论文 | 状态 | 首次提交 | 链接 |
| --- | --- | --- | --- | --- | --- |
| 1 | <span class="text-nowrap">图形学</span> | 偏振环境贴图 | SIGGRAPH Asia 2026 | <span class="text-nowrap">2026-11-16</span> | [arXiv](https://arxiv.org/abs/2611.21334) |
| 2 | <span class="text-nowrap">图形学</span> | ParaBMG | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-20</span> | [arXiv](https://arxiv.org/abs/2611.27396) |
| 3 | <span class="text-nowrap">图形学</span> | VolMusCo | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-27</span> | [arXiv](https://arxiv.org/abs/2611.36883) |
| 4 | <span class="text-nowrap">图形学</span> | 共旋弹性的奇异性 | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-27</span> | [arXiv](https://arxiv.org/abs/2611.37613) |
| 5 | <span class="text-nowrap">图形学</span> | JADE | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-29</span> | [arXiv](https://arxiv.org/abs/2611.39801) |
| 6 | <span class="text-nowrap">图形学</span> | B-IPC（批量 IPC） | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-29</span> | [arXiv](https://arxiv.org/abs/2611.39802) |
| 7 | <span class="text-nowrap">图形学</span> | SimSure | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-12-02</span> | [arXiv](https://arxiv.org/abs/2612.04156) |
| 8 | <span class="text-nowrap">引擎</span> | GSPIM | HPCA 2027 | <span class="text-nowrap">2026-11-03</span> | [arXiv](https://arxiv.org/abs/2611.04804) |
| 9 | <span class="text-nowrap">引擎</span> | 动态 NanoVDB | ACM TOG 45 | <span class="text-nowrap">2026-11-05</span> | [arXiv](https://arxiv.org/abs/2611.08665) |
| 10 | <span class="text-nowrap">引擎</span> | HaloRT（体积光传输推断） | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-09</span> | [arXiv](https://arxiv.org/abs/2611.12103) |
| 11 | <span class="text-nowrap">引擎</span> | AF-NTC | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-09</span> | [arXiv](https://arxiv.org/abs/2611.12650) |
| 12 | <span class="text-nowrap">引擎</span> | MatrixSplat | NeurIPS 2026 | <span class="text-nowrap">2026-11-11</span> | [arXiv](https://arxiv.org/abs/2611.15153) |
| 13 | <span class="text-nowrap">引擎</span> | Neural Render Proxies | CGF（EGSR 2026） | <span class="text-nowrap">2026-11-12</span> | [arXiv](https://arxiv.org/abs/2611.17185) |
| 14 | <span class="text-nowrap">引擎</span> | LiveRelight | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-25</span> | [arXiv](https://arxiv.org/abs/2611.34226) |
| 15 | <span class="text-nowrap">神经渲染</span> | DynOLAT | SIGGRAPH Asia 2026（期刊轨道） | <span class="text-nowrap">2026-11-08</span> | [arXiv](https://arxiv.org/abs/2611.11210) |
| 16 | <span class="text-nowrap">神经渲染</span> | TTB（测试时烘焙） | NeurIPS 2026（spotlight） | <span class="text-nowrap">2026-11-12</span> | [arXiv](https://arxiv.org/abs/2611.17331) |
| 17 | <span class="text-nowrap">神经渲染</span> | VideoRNG | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-19</span> | [arXiv](https://arxiv.org/abs/2611.25338) |
| 18 | <span class="text-nowrap">神经渲染</span> | WildAnySplat | SIGGRAPH Asia 2026 | <span class="text-nowrap">2026-11-23</span> | [arXiv](https://arxiv.org/abs/2611.31023) |
| 19 | <span class="text-nowrap">神经渲染</span> | MeRM | SIGGRAPH Asia 2026（TOG 45(6)） | <span class="text-nowrap">2026-11-25</span> | [arXiv](https://arxiv.org/abs/2611.35307) |
| 20 | <span class="text-nowrap">神经渲染</span> | 4EVER | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-27</span> | [arXiv](https://arxiv.org/abs/2611.37956) |
| 21 | <span class="text-nowrap">神经渲染</span> | Warp-2DGS | NeurIPS 2026（spotlight） | <span class="text-nowrap">2026-11-29</span> | [arXiv](https://arxiv.org/abs/2611.40152) |
| 22 | <span class="text-nowrap">世界模型</span> | 基于 Cosmos 的交互式世界仿真 | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-04</span> | [arXiv](https://arxiv.org/abs/2611.06627) |
| 23 | <span class="text-nowrap">世界模型</span> | PlayGen2 | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-05</span> | [arXiv](https://arxiv.org/abs/2611.07867) |
| 24 | <span class="text-nowrap">世界模型</span> | GPWM | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-05</span> | [arXiv](https://arxiv.org/abs/2611.08338) |
| 25 | <span class="text-nowrap">世界模型</span> | The Flip Test | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-15</span> | [arXiv](https://arxiv.org/abs/2611.19822) |
| 26 | <span class="text-nowrap">世界模型</span> | 反事实世界模型 | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-18</span> | [arXiv](https://arxiv.org/abs/2611.24778) |
| 27 | <span class="text-nowrap">世界模型</span> | DriveOddsBench | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-22</span> | [arXiv](https://arxiv.org/abs/2611.29275) |
| 28 | <span class="text-nowrap">世界模型</span> | M2R（Mesh to Remember） | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-24</span> | [arXiv](https://arxiv.org/abs/2611.32445) |
| 29 | <span class="text-nowrap">具身智能</span> | HALO | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-04</span> | [arXiv](https://arxiv.org/abs/2611.06908) |
| 30 | <span class="text-nowrap">具身智能</span> | Social Humanoid | CoRL 2026 | <span class="text-nowrap">2026-11-05</span> | [arXiv](https://arxiv.org/abs/2611.08407) |
| 31 | <span class="text-nowrap">具身智能</span> | AMP1（智能体式操作策略） | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-06</span> | [arXiv](https://arxiv.org/abs/2611.09892) |
| 32 | <span class="text-nowrap">具身智能</span> | ROAM | Science Robotics 2026 | <span class="text-nowrap">2026-11-18</span> | [arXiv](https://arxiv.org/abs/2611.25215) |
| 33 | <span class="text-nowrap">具身智能</span> | STRING | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-29</span> | [arXiv](https://arxiv.org/abs/2611.39251) |
| 34 | <span class="text-nowrap">具身智能</span> | NablaPO | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-29</span> | [arXiv](https://arxiv.org/abs/2611.39503) |
| 35 | <span class="text-nowrap">具身智能</span> | GSWAM | CoRL 2026 | <span class="text-nowrap">2026-12-01</span> | [arXiv](https://arxiv.org/abs/2612.01342) |
| 36 | <span class="text-nowrap">HCI / XR</span> | 可穿戴触觉输入/输出接口 | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-06</span> | [arXiv](https://arxiv.org/abs/2611.09708) |
| 37 | <span class="text-nowrap">HCI / XR</span> | AdaptType | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-14</span> | [arXiv](https://arxiv.org/abs/2611.19096) |
| 38 | <span class="text-nowrap">HCI / XR</span> | EyeDiT | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-18</span> | [arXiv](https://arxiv.org/abs/2611.23670) |
| 39 | <span class="text-nowrap">HCI / XR</span> | MidasTUI | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-25</span> | [arXiv](https://arxiv.org/abs/2611.34945) |
| 40 | <span class="text-nowrap">HCI / XR</span> | Vibe Coding Reality | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-11-27</span> | [arXiv](https://arxiv.org/abs/2611.37505) |
| 41 | <span class="text-nowrap">HCI / XR</span> | Splatialize | <span class="text-nowrap">预印本</span> | <span class="text-nowrap">2026-12-01</span> | [arXiv](https://arxiv.org/abs/2612.01512) |
| 42 | <span class="text-nowrap">HCI / XR</span> | BrickDisplay | IEEE TVCG 2026 | <span class="text-nowrap">2026-12-02</span> | [arXiv](https://arxiv.org/abs/2612.02976) |

## 代表性论文

本期条目建立在少数几篇早期工作之上。如果只读几篇背景论文，请读下面这些。会议/期刊一栏中的“arXiv”表示 arXiv 记录没有注明会议或期刊；“（无已核实链接）”表示我在编写本期时无法打开该论文的稳定页面。

| 论文 | 会议/期刊 | 年份 | 链接 | 为什么重要 |
| --- | --- | --- | --- | --- |
| Acquiring the Reflectance Field of a Human Face（Debevec 等） | SIGGRAPH | 2000 | （无已核实链接） | 用光照舞台单光源逐次采集，再通过叠加实现重光照；DynOLAT（15）用视频模型预测这样的采集结果 |
| Interpretation of Rank Histograms for Verifying Ensemble Forecasts（Hamill） | Monthly Weather Review 129(3) | 2001 | [DOI](https://doi.org/10.1175/1520-0493%282001%29129%3C0550%3AIORHFV%3E2.0.CO%3B2) | 如何解读平坦、U 形和倾斜的秩直方图，DriveOddsBench（27）把这一检验用到了驾驶世界模型上 |
| Precomputed Radiance Transfer for Real-Time Rendering in Dynamic, Low-Frequency Lighting Environments（Sloan、Kautz 和 Snyder） | SIGGRAPH / ACM TOG 21(3) | 2002 | （无已核实链接） | 预计算场景如何传递光，然后交互式地进行重光照：神经渲染代理（13）和 LiveRelight（14）在制作镜头和采集的房间中重新运用了这一思想 |
| Analytic Eigensystems for Isotropic Distortion Energies（Smith、De Goes 和 Kim） | ACM TOG 38(1) | 2019 | [DOI](https://doi.org/10.1145/3241041) | 各向同性能量的翻转与扭转特征值的闭式解；条目 4 解释了其中两个分母在何处为零 |
| Incremental Potential Contact（Li 等） | SIGGRAPH / ACM TOG 39(4) | 2020 | [DOI](https://doi.org/10.1145/3386569.3392425) | 基于障碍势、无相交的接触模型，B-IPC（6）把它批量化以用于机器人推演 |
| Accelerated Policy Learning with Parallel Differentiable Simulation（Xu 等） | ICLR | 2022 | [arXiv](https://arxiv.org/abs/2204.07137) | SHAC，NablaPO（34）与之比较的一阶策略学习方法；NablaPO 把它的全局范数裁剪换成了相对于批次中位数的裁剪 |
| Random-Access Neural Compression of Material Textures（Vaidyanathan 等） | SIGGRAPH / ACM TOG 42(4) | 2023 | [DOI](https://doi.org/10.1145/3592407) | 使用特征网格和小型解码器的神经纹理压缩，AF-NTC（11）为它加上了各向异性过滤 |
| 3D Gaussian Splatting for Real-Time Radiance Field Rendering（Kerbl 等） | SIGGRAPH / ACM TOG 42(4) | 2023 | [arXiv](https://arxiv.org/abs/2308.04079) | GSPIM（8）、MatrixSplat（12）、LiveRelight（14）、WildAnySplat（18）、GSWAM（35）和 Splatialize（41）背后的表示 |
| Mip-Splatting: Alias-free 3D Gaussian Splatting（Yu 等） | CVPR | 2024 | [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Yu_Mip-Splatting_Alias-free_3D_Gaussian_Splatting_CVPR_2024_paper.html) | 按像素覆盖区域对泼溅进行滤波；4EVER（20）使用了这种思路的覆盖区域滤波器 |
| 2D Gaussian Splatting for Geometrically Accurate Radiance Fields（Huang 等） | SIGGRAPH 2024 Conference Papers | 2024 | [DOI](https://doi.org/10.1145/3641519.3657428) | Warp-2DGS（21）对其核进行扭曲的面元图元 |
| EVER: Exact Volumetric Ellipsoid Rendering for Real-time View Synthesis（Mai 等） | ICCV | 2025 | [CVF](https://openaccess.thecvf.com/content/ICCV2025/html/Mai_EVER_Exact_Volumetric_Ellipsoid_Rendering_for_Real-time_View_Synthesis_ICCV_2025_paper.html) | 对椭球体积进行精确的光线追踪渲染，4EVER（20）把它扩展到四维并带到光栅化中 |
| LVSM: A Large View Synthesis Model with Minimal 3D Inductive Bias（Jin 等） | ICLR（口头报告） | 2025 | [OpenReview](https://openreview.net/forum?id=QQBPWtvtcn) | TTB（16）让其渲染得更快的仅解码器视图合成模型 |
| Cosmos World Foundation Model Platform for Physical AI（NVIDIA） | arXiv | 2025 | [arXiv](https://arxiv.org/abs/2501.03575) | Cosmos 世界基础模型的首次发布；条目 22 把后来的 Cosmos 3 模型变成了交互式仿真器 |

## 学习资源

- **自己找论文。** arXiv 的 [cs.GR](https://arxiv.org/list/cs.GR/new)、[cs.CV](https://arxiv.org/list/cs.CV/new)、[cs.RO](https://arxiv.org/list/cs.RO/new) 和 [cs.HC](https://arxiv.org/list/cs.HC/new) 新论文列表；用于按日期检索的 [arXiv API](https://info.arxiv.org/help/api/index.html)，本期的时间窗口正是这样检索的（最后一道练习会用到它）；Ke-Sen Huang 整理的 SIGGRAPH、SIGGRAPH Asia、EG、HPG 和 EGSR [会议论文列表](https://kesen.realtimerendering.com/)。
- **与本期配套阅读的代码。** [OpenVDB](https://github.com/AcademySoftwareFoundation/openvdb)：据条目 9 的论文介绍，新的动态 NanoVDB 算子和 VoxelBlockManager 就在其中；[NablaEngine](https://github.com/sailab-ai/NablaEngine)：NablaPO（34）背后的 GPU 引擎，提供 MuJoCo 接触动力学的精确伴随，可以与其深入解析中的玩具模型对照阅读；[DriveOddsBench](https://github.com/hhjj233/DriveOddsBench)（27）、[反事实世界模型](https://github.com/galilai-group/counterfactual-WM)（26）和 [PlayGen-2](https://github.com/MajorDavidZhang/PlayGen-2)（23）的代码仓库，这是本期中三篇附带代码的世界模型论文。
- **快速读一篇论文。** 先读摘要，再看首图（teaser），然后看方法总览图，最后读局限性。本速递“做什么 / 怎么做 / 新在哪里 / 联系”的结构，也可以当作你自己论文笔记的模板。
- **本博客的背景章节。** 像素覆盖区域的 mipmap 与各向异性过滤见[着色与纹理]({{ '/blog/2026/graphics-03-shading-and-textures/' | relative_url }})（第 5 节）；基于图像的光照与渲染方程见[基于物理的渲染]({{ '/blog/2026/graphics-04-physically-based-rendering/' | relative_url }})；弹性、接触与隐式积分见[基于物理的仿真]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})；可微仿真器见[仿真平台]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})；世界模型如何评测见[JEPA、评测与开放问题]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})（第 5 节）。本期的图表脚本（`bin/figures/paper-digest/paper_digest_02.py`）和数据文件 `data/02-papers.json` 都在网站仓库中。

## 练习

1. **过滤预算。** 某个像素的覆盖区域的两个轴为 $\sigma\_{\max} = 40$ 和 $\sigma\_{\min} = 2$ 个纹素。各向同性的三线性过滤使用哪个 mip 层级？一个最多支持 16 倍各向异性的采样器使用哪个层级、取多少个采样点？与理想层级 $\log\_2\sigma\_{\min} = 1$ 相比，两者在短轴方向上各模糊了多少个层级？
   <details markdown="1"><summary>提示</summary>
   三线性过滤使用 $\log\_2 40 \approx 5.32$，在短轴方向上约模糊了 4.3 个层级。长宽比为 20，超过了 16 的上限，所以采样器取 16 个采样点，并使用层级 $\log\_2(40/16) \approx 1.32$：这一截断的代价约为三分之一个层级。条目 11 中的函数 `sampler_values` 在以 `J = np.diag([40.0, 2.0])` 调用时返回同样的数字。
   </details>
2. **扭转特征值何时为负？** 只看畸变项（$\lambda = 0$）时，二维固定共旋弹性的翻转特征值为 $2\mu$，扭转特征值为 $2\mu - 4\mu/(\sigma\_1+\sigma\_2)$。在哪些伸长下扭转特征值为负？投影牛顿法求解器在那里会怎么做？为什么这并不能消除沿 $F(t)=\mathrm{diag}(1+t,\,t-1)$ 在 $t = 0$ 处的折点？
   <details markdown="1"><summary>提示</summary>
   只要 $0 < \sigma\_1+\sigma\_2 < 2$，也就是单元平均处于压缩状态，它就为负；当这个和趋近 0 时，它会无界地下降：条目 4 中的 `pair_eigenvalues(1.0, 0.5, lam=0.0)` 给出的扭转特征值为 $-0.67$。投影牛顿法会截断负特征值，因此每一步牛顿迭代都是良定义的，但这只改变求解器的二次模型，而不改变能量本身。在 $\sigma\_1+\sigma\_2 = 0$ 处，最近的旋转从 $-I$ 跳到 $I$，沿这条路径，能量的斜率从 $+4\mu$ 跳到 $-4\mu$：这是一个凹折点（条目 4）。
   </details>
3. **样本很少时的秩。** 一个模型为每段历史抽取 $N = 4$ 个未来。如果它是校准良好的，真实结果落在其样本范围之外的频率是多少？现在假设这个模型总是返回四个完全相同的均值预测副本。它的秩直方图是什么样子？
   <details markdown="1"><summary>提示</summary>
   $2/(N+1) = 2/5 = 40\%$；条目 27 中的代码片段在 `N = 4`、`s = 1` 时给出约 40%。样本很少时，结果落在样本范围之外很常见，这本身并不说明过度自信；只有与 $2/(N+1)$ 比较才能说明问题。对于完全相同的副本，真实结果几乎必然高于或低于全部四个样本，因此只有两端的两个区间有计数：这是最极端的 U 形，结果每次都落在范围之外。
   </details>
4. **数起伏。** 对于 $h\_0 = 1$ m，条目 34 的算例解释了在 $1.40 \le v\_0 \le 1.60$ m/s 窗口内精确斜率的 54 次符号变化。预测 $h\_0 = 1.5$ m 时的次数，以及 $h\_0 = 1$ m 而时间步减半（0.5 毫秒）时的次数。然后用代码片段检验这两个预测。
   <details markdown="1"><summary>提示</summary>
   对于 $h\_0 = 1.5$ m，球在 $(v\_0+\sqrt{v\_0^2+2gh\_0})/g \approx 0.727$ 秒后落地，落地时间每 m/s 变化 $(1+v\_0/\sqrt{v\_0^2+2gh\_0})/g \approx 0.129$ 秒，所以每隔 0.0077 m/s 撞击就跨过一个时间步边界：窗口内有 25.8 个周期，约 52 次符号变化。时间步减半会使周期减半，所以 $h\_0 = 1$ m 时约为 108 次。把 `np.ones_like(v0)` 换成 `np.full_like(v0, 1.5)` 时代码片段打印 52，使用 `dt=5e-4` 时打印 108。起伏变得更频繁但更小：在 0.5 毫秒时，与二次趋势的最大偏差从 0.016 降到 0.0035，斜率幅值的中位数从 6.1 降到 2.3。
   </details>
5. **写一个你自己的速递条目。** 用 arXiv API，例如 `https://export.arxiv.org/api/query?search_query=cat:cs.GR+AND+submittedDate:[202612030000+TO+202612312359]`，找一篇在 2026 年 12 月首次发布的论文，并用不超过 300 字写出四个部分（做什么、怎么做、新在哪里、与 CG 的联系）。然后像本速递一样，对照摘要页逐一核对你写下的每个事实。

下一期将覆盖 2026 年 12 月至 2027 年 1 月初。
