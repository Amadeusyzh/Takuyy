# 论文速递阅读清单（paper-digest）

每期速递的论文清单。所有条目均于编写当日在 arXiv 摘要页核对过标题、第一作者、首次提交日期和备注栏；
状态以编写日期为准（“预印本”= arXiv 备注未注明会议/期刊）。完整数据见
`bin/figures/paper-digest/data/NN-papers.json`。

## 第 01 期：2026 年 10 月 1 日 – 11 月 2 日（编写于 2026-11-02）

对应文章：`_posts/*/2026-11-02-paper-digest-01-2026-oct-nov.md`

### 1. 图形学

- Tabula Rasa: Monte Carlo estimation of unit-variance noise with controlled spatio-temporal correlation — SIGGRAPH Asia 2026 — 2026-10-08 — https://arxiv.org/abs/2610.11653 — 用 sketching 生成单位方差、时空相关可控的噪声
- DiffGIPC: Differentiable Mixed-Coordinate Contact Dynamics on GPU — 预印本 — 2026-10-13 — https://arxiv.org/abs/2610.19091 — 仿射体 + FEM 的可微 IPC
- Neuroll: Real-Time Neural Strand-Based Hair Simulation via Simulator-in-the-Loop Unrolling — 预印本 — 2026-10-03 — https://arxiv.org/abs/2610.04689 — 仿真器在环训练的神经头发积分器
- PhysSkin++: Real-Time and Generalizable Physics-Based Animation via Self-Supervised Neural Skinning — 预印本 — 2026-10-19 — https://arxiv.org/abs/2610.26067 — 前馈预测神经蒙皮子空间
- Total Deformation-based MPM for Perfectly Elastic Solid Simulation with Strong Deformations — 预印本 — 2026-10-27 — https://arxiv.org/abs/2610.36945 — 避免数值断裂的弹性 MPM
- Walk on Multiscale Media: Compiling Editable and Composable Transport Medium Prefabs for Monte Carlo PDE Solvers — 预印本 — 2026-10-24 — https://arxiv.org/abs/2610.35952 — WoS 的介质预制件
- Dynamic Skinning: Kinematics-Driven Cartoon Effects for Articulated Characters — IEEE TVCG 2026 — 2026-10-29 — https://arxiv.org/abs/2610.40976 — 运动学驱动的闭式次级运动

### 2. 图形引擎与实时

- Windfoil: Closed-Form Coverage for Real-Time and Differentiable Vector Graphics — 预印本 — 2026-10-01 — https://arxiv.org/abs/2610.02468 — WebGPU 闭式覆盖率
- SteadySplats: Resampling of Low-Variance Gaussians for High-Fidelity Stochastic Rendering — 预印本 — 2026-10-04 — https://arxiv.org/abs/2610.05576 — 无排序随机透明 3DGS
- Real-time Rendering of Pre-integrated Neural Emitters — 预印本 — 2026-10-05 — https://arxiv.org/abs/2610.06762 — 神经发光场（NEF）
- Masking Judder in Foveated Rendering with Phase-Shifted Noise — 预印本 — 2026-10-07 — https://arxiv.org/abs/2610.10811 — 相位偏移 Gabor 噪声掩盖抖动
- Neural Caching of Prefiltered Radiance for Specular Lighting — 预印本 — 2026-10-08 — https://arxiv.org/abs/2610.11702 — split-sum + NRC
- A Hybrid and Hierarchical Ray Tracing Method for Efficient 3D Gaussian Rendering — 预印本 — 2026-10-09 — https://arxiv.org/abs/2610.13498 — H2-Ray 软硬件协同设计
- Geometric Queries on Tessellation-Free Displaced Surfaces — 预印本 — 2026-10-15 — https://arxiv.org/abs/2610.21584 — 仿射高度平面层次结构

### 3. 神经渲染

- X-Splat: Unified Gaussian Splatting for Joint RGB and X-ray 3D Reconstruction — SIGGRAPH Asia 2026 — 2026-10-16 — https://arxiv.org/abs/2610.23237
- SwitchSplat: Learning Discrete Object States from Casually Captured Scenes — SIGGRAPH Asia 2026 — 2026-10-17 — https://arxiv.org/abs/2610.24812
- Holo4D: Holistic 4D Reconstruction as Geometric Control for Video Diffusion — NeurIPS 2026 — 2026-10-18 — https://arxiv.org/abs/2610.25276
- RealMe: Immersive Volumetric Video from Minimal Captures — SIGGRAPH Asia 2026 — 2026-10-21 — https://arxiv.org/abs/2610.30023
- RADIANT: Object-Centric Feed-Forward Global Illumination — 预印本 — 2026-10-23 — https://arxiv.org/abs/2610.32075 — 形状因子注意力
- FL4N: Feed-forward Latent Model for 4D Novel View Synthesis — 预印本 — 2026-10-26 — https://arxiv.org/abs/2610.35854
- LucidLyra: Feed-Forward Generative 3D Scene Reconstruction and Joint Understanding via Multi-Task Distillation — 预印本 — 2026-10-29 — https://arxiv.org/abs/2610.40495

### 4. 世界模型

- Orbia: Do Generated Videos Form a Consistent 3D World? — 技术报告 — 2026-10-14 — https://arxiv.org/abs/2610.20693 — 3D 一致性基准
- Matrix-Game 4.0: Harnessing Video Models for Real-Time Playable Game Worlds — 预印本 — 2026-10-20 — https://arxiv.org/abs/2610.27999 — 引擎 + 视频渲染器
- Rethinking Video Autoencoders for Interactive World Models — 预印本 — 2026-10-21 — https://arxiv.org/abs/2610.30129 — CADRE
- World-in-Context: Interactive Video World Modeling with In-Context Conditioning — 预印本 — 2026-10-23 — https://arxiv.org/abs/2610.33169
- BoxWorld: Let World Engines Control and Video Generators Render — 预印本 — 2026-10-26 — https://arxiv.org/abs/2610.36371
- SWIM: Learning What Matters from Behaviors for JEPA World Models — 预印本 — 2026-10-27 — https://arxiv.org/abs/2610.36662
- L3G-World: Real-Time Infinite World Generation with Latent 3D Gaussian Memory — 预印本 — 2026-10-29 — https://arxiv.org/abs/2610.40614 — 潜特征高斯记忆

### 5. 具身智能

- Splat2Act: From Captured Scenes to Personalized VLA Manipulation — 预印本 — 2026-10-09 — https://arxiv.org/abs/2610.13945
- Learning Adaptable Dexterous Skills via Hybrid Dexterous Mimicking — 预印本 — 2026-10-20 — https://arxiv.org/abs/2610.28628 — AdaDex
- SuperMimic: Scaling Humanoid Whole-Body Control with One Differentiable World Model — CoRL 2026（口头报告）— 2026-10-20 — https://arxiv.org/abs/2610.28480
- HyperDrone: Simulation-to-Reality Transfer at Millions of Frames per Second — CoRL 2026 — 2026-10-20 — https://arxiv.org/abs/2610.28950
- Real2Sem2Real: 3D Semantic Augmentations for Robot Learning from a Single Human RGB Demonstration — 预印本 — 2026-10-20 — https://arxiv.org/abs/2610.28880
- Zero-HLM: Generalizable Humanoid Loco-Manipulation without Real Robot Data — 预印本 — 2026-10-26 — https://arxiv.org/abs/2610.35075
- TAPESTRY: A Single Backbone for Video Generation and Robot Control — CoRL 2026 — 2026-10-27 — https://arxiv.org/abs/2610.36823

### 6. HCI / XR

- HoOPOE: A Holography-Optimized Perceptual ObjectivE function — SIGGRAPH Asia 2026 — 2026-10-12 — https://arxiv.org/abs/2610.17474
- FlowAvatar: Real-Time Full-Body Avatars from Sparse Egocentric Inputs on Consumer XR Devices — IEEE ISMAR 2026 — 2026-10-12 — https://arxiv.org/abs/2610.16277
- SplatXR: A Toolkit for Multi-Layered Extended Reality via On-Headset 3D Gaussian Splatting — UIST 2026 — 2026-10-19 — https://arxiv.org/abs/2610.26338
- V-JEPA Hand: Simple, Accurate and Fast 3D Hand and Camera Trajectory Recovery from Egocentric Videos — 预印本 — 2026-10-19 — https://arxiv.org/abs/2610.26780
- Bringing physics-based controller policies to virtual reality — 预印本 — 2026-10-19 — https://arxiv.org/abs/2610.26278
- GenXR-Bench: Benchmarking Coding Agents for Interactive XR Development — 预印本 — 2026-10-21 — https://arxiv.org/abs/2610.29014
- DomeGS: Perceptually Consistent Background Completion for Unbounded 3D Gaussian Splatting in Virtual Reality — 预印本 — 2026-10-27 — https://arxiv.org/abs/2610.37172

### 已核实但未收录的候选（可供下期参考）

- CompMVR（SIGGRAPH Asia 2026）— https://arxiv.org/abs/2610.32800
- EgoACT（NeurIPS 2026）— https://arxiv.org/abs/2610.27946
- WMEval — https://arxiv.org/abs/2610.33894
- GameVerse（NeurIPS 2026）— https://arxiv.org/abs/2610.37257
- Hy-Nomas（技术报告）— https://arxiv.org/abs/2610.36729
- HumanoidNDM（CoRL 2026）— https://arxiv.org/abs/2610.34126
- RiCo（刚体神经仿真）— https://arxiv.org/abs/2610.12333
- GraftRay — https://arxiv.org/abs/2610.37036
- Budgeted-GS — https://arxiv.org/abs/2610.03162
- SemEllipsoid（语义感知的椭球形状抽象，2026-10-30）— https://arxiv.org/abs/2610.42145
- Altered Visual Hand Feedback in VR（特发性震颤探索性研究，2026-10-30）— https://arxiv.org/abs/2610.41496

（2026-11-02 复查：arXiv API 中 cs.GR 在 10 月 30 日至 11 月 2 日只有上面两篇新提交，均未达到收录标准，所以本期实际覆盖到 10 月 29 日。）

## 第 02 期：2026 年 11 月 3 日 – 12 月 2 日（编写于 2026-12-03）

对应文章：`_posts/*/2026-12-03-paper-digest-02-2026-nov-dec.md`

### 1. 图形学

- Real-world Polarimetric Environment Map Dataset — SIGGRAPH Asia 2026（会议论文，已发表）— 2026-11-16 — https://arxiv.org/abs/2611.21334 — 100 幅真实全景 HDR 环境贴图，每个像素存 RGB Stokes 向量
- ParaBMG: A Parallel Block Multigrid Framework for Large-Scale Evolving Sparse Systems on Unstructured Meshes — 预印本 — 2026-11-20 — https://arxiv.org/abs/2611.27396 — 几何处理中系数不断变化的稀疏系统的 GPU 块多重网格预条件器
- VolMusCo: Learning Full-Body Motion Control with Volumetric Muscles — 预印本 — 2026-11-27 — https://arxiv.org/abs/2611.36883 — 284 块四面体体积肌肉与骨骼双向耦合的全身运动跟踪
- On the Singularities of Corotated Elasticity — 预印本 — 2026-11-27 — https://arxiv.org/abs/2611.37613 — 固定共旋弹性 Hessian 的两个分母，哪一个是真正的奇点（深入解读）
- JADE: Translucency Needs a Medium -- Editable Subsurface Scattering on Radiant Foam — 预印本 — 2026-11-29 — https://arxiv.org/abs/2611.39801 — 在重建的半透明物体内部恢复可编辑的散射介质
- Sharing Structure, Not Decisions: Batched Incremental Potential Contact for Robot Rollouts — 预印本 — 2026-11-29 — https://arxiv.org/abs/2611.39802 — B-IPC：一块 GPU 上批量推进数千个 IPC 仿真
- SimSure: Towards Behavior Guarantees for Interactive 3D Assets — 预印本 — 2026-12-02 — https://arxiv.org/abs/2612.04156 — 在物理仿真中测试并自动修复 3D 资产（SimSure-100K）

### 2. 图形引擎与实时

- GSPIM: A Temporal-Locality-Aware 4D Gaussian Splatting Accelerator with Polymorphic PIM and Multi-Frame Rendering Dataflow — HPCA 2027 — 2026-11-03 — https://arxiv.org/abs/2611.04804 — 面向存内计算（PIM）边缘设备的 4DGS 加速器，仿真架构研究
- Dynamic GPU Voxel Grids and Voxel-sequential Processing in NanoVDB — ACM TOG 第 45 卷 — 2026-11-05 — https://arxiv.org/abs/2611.08665 — 在 GPU 上增删、合并和改变分辨率的动态 NanoVDB
- Real-Time Volumetric Light Transport Inference without a Path — 预印本 — 2026-11-09 — https://arxiv.org/abs/2611.12103 — 不追踪光路，由廉价特征实时推断云的多重散射
- Explicit LOD-Conditioned Anisotropic Filtering for Neural Texture Compression — 预印本 — 2026-11-09 — https://arxiv.org/abs/2611.12650 — AF-NTC：神经纹理压缩的各向异性过滤（深入解读）
- MatrixSplat: Matrix-Parallel and Feature-Scalable 3D Gaussian Splatting Rendering on GPUs — NeurIPS 2026 — 2026-11-11 — https://arxiv.org/abs/2611.15153 — 在 Tensor Core 上混合携带高维特征的高斯
- Neural Render Proxies for Interactive and Differentiable Lighting — CGF（EGSR 2026）— 2026-11-12 — https://arxiv.org/abs/2611.17185 — 对固定镜头交互式、可微地编辑灯光
- LiveRelight: Sub-Second Global Illumination Editing for Gaussian Interiors — 预印本 — 2026-11-25 — https://arxiv.org/abs/2611.34226 — 预计算形状因子，一秒内完成重建室内的全局光照编辑

### 3. 神经渲染

- DynOLAT: OLAT Video Prediction for Controllable Dynamic Full-Body Relighting — SIGGRAPH Asia 2026（期刊轨道）— 2026-11-08 — https://arxiv.org/abs/2611.11210 — 预测运动人体的 OLAT 视频，按环境贴图加权求和重光照（深入解读）
- TTB: Test-time Baking for Efficient Rendering of Decoder-only View Synthesis Models — NeurIPS 2026（spotlight）— 2026-11-12 — https://arxiv.org/abs/2611.17331 — 测试时把解码器式视图合成模型烘焙进小型快速权重网络
- VideoRNG: Relightable Neural Gaussians from Generative Video Models — 预印本 — 2026-11-19 — https://arxiv.org/abs/2611.25338 — 视频生成 + 前馈重建得到可重光照的神经高斯资产
- WildAnySplat: Feed-Forward 3D Gaussian Splatting in the Wild — SIGGRAPH Asia 2026（会议论文）— 2026-11-23 — https://arxiv.org/abs/2611.31023 — 从野外照片集合前馈预测 3DGS
- MeRM: Large Mesh Reconstruction Model via Neural Geometry Tokens — SIGGRAPH Asia 2026（ACM TOG 45(6)）— 2026-11-25 — https://arxiv.org/abs/2611.35307 — 从少量标定图像前馈重建三角网格
- 4EVER: Efficient and Exact Rendering for Volumetric Video with 4D Ellipsoids — 预印本 — 2026-11-27 — https://arxiv.org/abs/2611.37956 — 用 4D 椭球体精确积分渲染体积视频
- Warp-2DGS: Learnable Warped Kernels for 2D Gaussian Splatting — NeurIPS 2026（spotlight）— 2026-11-29 — https://arxiv.org/abs/2611.40152 — 扭曲 2DGS 的高斯核以表示锐利边缘

### 4. 世界模型

- Interactive World Simulation with Cosmos for Physical AI — 预印本 — 2026-11-04 — https://arxiv.org/abs/2611.06627 — 把 Cosmos 世界基础模型后训练成交互式仿真器
- PlayGen2: Learning Real-Time Playable Worlds with Explicit 3D State — 预印本 — 2026-11-05 — https://arxiv.org/abs/2611.07867 — Doom 世界模型：显式持久 3D 状态 + 独立的神经渲染器
- GPWM: Modeling the World as 3D Particle Motion — 预印本 — 2026-11-05 — https://arxiv.org/abs/2611.08338 — 以 3D 粒子运动表示场景未来的生成式世界模型
- The Flip Test: Video World Models Fail to Learn the World State — 预印本 — 2026-11-15 — https://arxiv.org/abs/2611.19822 — 用反事实最小对检验视频世界模型是否跟踪世界状态
- Counterfactual World Models: JEPAs That Reason About "What If" — 预印本 — 2026-11-18 — https://arxiv.org/abs/2611.24778 — 利用力的一阶可加性回答个体反事实问题
- DriveOddsBench: Are Driving Video World Models Aligned with Real-World Odds? — 预印本 — 2026-11-22 — https://arxiv.org/abs/2611.29275 — 预注册的秩检验基准（深入解读）
- A Mesh to Remember: Persistent Appearance for Interactive Video Worlds — 预印本 — 2026-11-24 — https://arxiv.org/abs/2611.32445 — M2R：把生成的外观存到网格表面上

### 5. 具身智能

- Perceptive Humanoid Motion from Simulation — 预印本 — 2026-11-04 — https://arxiv.org/abs/2611.06908 — HALO：只用程序化生成住宅里的合成数据训练人形机器人
- Social Humanoid: Socially Responsive Human-Humanoid Interaction — CoRL 2026 — 2026-11-05 — https://arxiv.org/abs/2611.08407 — 人与机器人动作共用一套离散词表的社交互动
- On Agentic Manipulation Policies — 预印本 — 2026-11-06 — https://arxiv.org/abs/2611.09892 — AMP1：通用 AI 模型直接控制机械臂的参考框架
- Bridging vision-language reasoning and learned control for legged navigation in the wild — Science Robotics（2026，已发表）— 2026-11-18 — https://arxiv.org/abs/2611.25215 — ROAM：VLM 只给语义标签和数值，写入高程图图层
- STRING: A Schema-Thinking Robot Agent That Learns from Embodied Experience in a Multiphysics World — 预印本 — 2026-11-29 — https://arxiv.org/abs/2611.39251 — 在自建多物理引擎中排练并抽象物理图式
- ∇PO: Ultra-Efficient Policy Optimization Through Environment Gradients — 预印本 — 2026-11-29 — https://arxiv.org/abs/2611.39503 — NablaPO：用精确接触梯度做一阶策略优化（深入解读）
- GSWAM: A Unified Gaussian World Action Model for Robotic Manipulation — CoRL 2026 — 2026-12-01 — https://arxiv.org/abs/2612.01342 — 在 3D 高斯空间中联合预测动作和未来场景

### 6. HCI / XR

- A wearable input/output interface learns personalized models of haptic perception — 预印本 — 2026-11-06 — https://arxiv.org/abs/2611.09708 — 前臂刺激与感知一体的可穿戴设备，学习个人触觉模型
- AdaptType: Accessible and Customizable Multimodal Text Entry in Virtual Reality for People with Upper-Body Motor Impairments — 预印本 — 2026-11-14 — https://arxiv.org/abs/2611.19096 — 上肢运动障碍用户自行组合输入方式的 VR 文本输入
- EyeDiT: Anatomy-Grounded Multi-Modal Eye Generation and Simulation — 预印本 — 2026-11-18 — https://arxiv.org/abs/2611.23670 — 以 OCT 解剖结构为基础的眼睛生成，为眼动追踪合成数据
- MidasTUI: Instant Tangible User Interfaces for Wearable Displays using Everyday Objects — 预印本 — 2026-11-25 — https://arxiv.org/abs/2611.34945 — 演示一次即把日常物品变成头显的实体输入设备
- Vibe Coding Reality: Rapid Prototyping of Spatially Aware Augmented Reality Applications — 预印本 — 2026-11-27 — https://arxiv.org/abs/2611.37505 — 编码代理查询房间的语义场景图来生成 AR 应用
- Splatialize: Lifting Monocular Video to Real-Time Spatial Video in Minutes — 预印本 — 2026-12-01 — https://arxiv.org/abs/2612.01512 — 单目视频几分钟内转成带运动视差的立体 4D 高斯视频
- Large, Protruding 3D Image Presentation Using Multiple Non-Aligned Monitors With Perceptual Transparency Yielding Mixed Reality Presence — IEEE TVCG 2026（在线发表）— 2026-12-02 — https://arxiv.org/abs/2612.02976 — BrickDisplay：利用知觉透明跨多台未对齐显示器显示突出屏幕的 3D 图像

### 已核实但未收录的候选（可供下期参考）

- Seeing Beyond the Next Step（NeurIPS 2026，世界模型引导的多智能体导航）— https://arxiv.org/abs/2611.07730
- Plan4D（NeurIPS 2026，可规划的生成式 4D 世界）— https://arxiv.org/abs/2611.26516
- GameWM（技术报告）— https://arxiv.org/abs/2611.19247
- Non-penetrating World Models（NoPeWorld）— https://arxiv.org/abs/2611.27963
- UltraTex（ACM TOG / SIGGRAPH Asia 2026，PBR 纹理生成）— https://arxiv.org/abs/2611.24941
- Direct3D-V3（ACM TOG / SIGGRAPH Asia 2026，原生体素域扩散）— https://arxiv.org/abs/2611.26511
- AnyStitch（ACM TOG，SIGGRAPH Asia 2026 期刊轨道，大视差图像拼接）— https://arxiv.org/abs/2611.37898
- EDGAR（ACM TOG 已接收，高斯头像细化）— https://arxiv.org/abs/2611.07909
- Pose-based Neural Clothing for Animated Characters（SCA 2026，将刊于 CGF）— https://arxiv.org/abs/2611.18253
- A Lightweight Differentiable Method for Real-Time Skin Rendering and Digitization（Computers and Graphics 已接收）— https://arxiv.org/abs/2611.14451
- Segmenting Geometric Textures of 3D Meshes（Pacific Graphics 2026）— https://arxiv.org/abs/2611.08897
- ATS: Anti-Aliased Triangle Splatting with Exact Per-Primitive Integrals — https://arxiv.org/abs/2611.22512
- TESLA（NeurIPS 2026，原生 4DGS 生成）— https://arxiv.org/abs/2611.37387
- InstantHand（NeurIPS 2026，单图前馈的可驱动手部高斯头像）— https://arxiv.org/abs/2611.08330
- Splatting the Invisible（NeurIPS 2026，稀疏视角下的场景补全）— https://arxiv.org/abs/2612.00753
- Towards Self-Supervised, Generalizable and Decomposable 4D Driving Scene Reconstruction（NeurIPS 2026）— https://arxiv.org/abs/2612.02742
- Same Physics, Different Gradients（可微物理仿真的综述报告）— https://arxiv.org/abs/2611.12162
- Lodos-v2（精确摩擦接触问题的原始形式）— https://arxiv.org/abs/2611.08868
- HLO-AMP（CoRL 2026）— https://arxiv.org/abs/2611.05113
- FreeAct（NeurIPS 2026）— https://arxiv.org/abs/2611.40406
- Inclusive Hand Pose Estimation via Topology-Aware Distillation and Progressive Kinematic Reasoning（IEEE TVCG）— https://arxiv.org/abs/2611.29163
- 第 1 条和第 3 条正文引用的同期论文：Direction-Guided Integer Cone Optimization via Hodge Decomposition — https://arxiv.org/abs/2611.39518 ；Fast Muscle-Driven Whole-Body Motion Tracking with a Differentiable World Model — https://arxiv.org/abs/2611.33460 ；Myodyssey — https://arxiv.org/abs/2611.40448 ；DiffNeuSim — https://arxiv.org/abs/2611.41579

（2026-12-03 编写：窗口内 arXiv API 中 cs.GR 共有 176 篇新提交；所列 42 篇的首版日期均在 11 月 3 日至 12 月 2 日之间，最早的是第 8 条（11 月 3 日），最晚的是第 7、42 条（12 月 2 日）。9 个代码仓库已在 GitHub 上打开核实；项目主页本次无法从编写环境打开，项目链接均取自 arXiv 记录或论文本身。）
