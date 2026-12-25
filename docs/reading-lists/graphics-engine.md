# 阅读清单：图形引擎：学习与开发（graphics-engine）

对应博客系列 `graphics-engine`（6 篇）。按篇目分节；每个条目给出出处、年份、链接和一句话说明。
链接均已核实（2026 年 11 月）；无法核实链接的条目只给出标题、作者、出处和年份。
各篇作者在自己的小节下追加条目。

## 01-02

对应第 01 篇（引擎解剖：主循环、面向数据设计、ECS、任务系统、资源管线）和第 02 篇（现代 GPU API、同步、渲染图、GPU 驱动渲染）。

### 书籍

| 书名 | 作者 | 出版 | 链接 | 说明 |
| --- | --- | --- | --- | --- |
| *Game Engine Architecture*, 3rd ed. | Jason Gregory | CRC Press, 2018 | [书籍网站](https://www.gameenginebook.com/) | 引擎架构的标准教材，按分层运行时组织；网站已预告两卷本第 4 版 |
| *Real-Time Rendering*, 4th ed. | Akenine-Möller, Haines, Hoffman, Pesce, Iwanicki, Hillaire | A K Peters/CRC Press, 2018 | [realtimerendering.com](https://www.realtimerendering.com/) | 实时渲染百科：管线、分块/分簇着色、加速结构 |
| *Game Programming Patterns* | Robert Nystrom | 2014（免费在线） | [gameprogrammingpatterns.com](https://gameprogrammingpatterns.com/) | Game Loop、Component、Data Locality、Dirty Flag、Spatial Partition 等模式 |
| *Data-Oriented Design* | Richard Fabian | 2018（免费在线） | [dataorienteddesign.com](https://www.dataorienteddesign.com/dodbook/) | 面向数据设计的系统性介绍 |
| *What Every Programmer Should Know About Memory* | Ulrich Drepper | Red Hat 技术报告, 2007 | [PDF](https://people.freebsd.org/~lstewart/articles/cpumemory.pdf) | 缓存、预取、内存布局；理解 AoS/SoA 的基础 |

### 课程

| 课程 | 讲授方 | 链接 | 说明 |
| --- | --- | --- | --- |
| GAMES104 现代游戏引擎：从入门到实践 | Booming Tech（课程主页未列出讲师姓名） | [课程主页](https://games104.boomingtech.com/) | 中文引擎课程，覆盖分层架构、渲染、动画、物理、工具链；配套 Piccolo 引擎 |
| WebGPU Fundamentals | 社区教程 | [webgpufundamentals.org](https://webgpufundamentals.org/) | 从零学习 WebGPU（第 02、03 篇的基础） |
| Learn Wgpu | 社区教程（Rust） | [sotrh.github.io/learn-wgpu](https://sotrh.github.io/learn-wgpu/) | 用 Rust 的 wgpu 学习同一套 API |
| Vulkan Guide | 社区教程（C++20、Vulkan 1.3） | [vkguide.dev](https://vkguide.dev/) | 从零写一个现代 Vulkan 引擎 |

### 开源引擎与库

| 项目 | 语言 / 协议 | 链接 | 说明 |
| --- | --- | --- | --- |
| Godot | C++ / MIT | [GitHub](https://github.com/godotengine/godot) | 完整可读的引擎与编辑器；从 `main/main.cpp` 的 `Main::iteration` 跟踪一帧 |
| Bevy | Rust / MIT 或 Apache-2.0 | [GitHub](https://github.com/bevyengine/bevy) | ECS 优先；`bevy_ecs` 默认用 Table（原型表）存储，可选 SparseSet |
| Piccolo | C++ / MIT | [GitHub](https://github.com/BoomingTech/Piccolo) | GAMES104 的教学引擎，分层清晰 |
| EnTT | C++ / MIT | [GitHub](https://github.com/skypjack/entt) | 基于稀疏集（sparse set）的 ECS 库 |
| flecs | C / MIT | [GitHub](https://github.com/SanderMertens/flecs) | 基于原型（archetype/SoA）存储的 ECS 库 |
| meshoptimizer | C++ / MIT | [GitHub](https://github.com/zeux/meshoptimizer) | 网格优化与 meshlet 构建 |
| niagara | C++ / MIT | [GitHub](https://github.com/zeux/niagara) | 直播中编写的小型 GPU 驱动 Vulkan 渲染器（meshlet、遮挡剔除） |

### 演讲与论文

| 标题 | 出处 | 年份 | 链接 | 说明 |
| --- | --- | --- | --- | --- |
| Goldsmith & Salmon, *Automatic Creation of Object Hierarchies for Ray Tracing* | IEEE CG&A 7(5) | 1987 | [DOI](https://doi.org/10.1109/MCG.1987.276983) | 自动构建 BVH；剔除与光线求交的基础 |
| Deering et al., *The Triangle Processor and Normal Vector Shader* | SIGGRAPH | 1988 | [DOI](https://doi.org/10.1145/54852.378468) | 早期硬件延迟着色 |
| Saito & Takahashi, *Comprehensible Rendering of 3-D Shapes* | SIGGRAPH | 1990 | [DOI](https://doi.org/10.1145/97880.97901) | 提出 G-buffer |
| Greene, Kass & Miller, *Hierarchical Z-Buffer Visibility* | SIGGRAPH | 1993 | [DOI](https://doi.org/10.1145/166117.166147) | 层次 Z 缓冲，HZB 遮挡剔除的源头 |
| Blumofe & Leiserson, *Scheduling Multithreaded Computations by Work Stealing* | J. ACM 46(5) | 1999 | [DOI](https://doi.org/10.1145/324133.324234) | 工作窃取调度的理论基础 |
| Fiedler, *Fix Your Timestep!* | Gaffer on Games（文章） | 2004 | [链接](https://gafferongames.com/post/fix_your_timestep/) | 累加器 + 插值的固定时间步长 |
| Harada, McKee & Yang, *Forward+: Bringing Deferred Lighting to the Next Level* | Eurographics 短论文 | 2012 | [DOI](https://doi.org/10.2312/conf/EG2012/short/005-008) | 分块光源列表 + 前向渲染 |
| Olsson, Billeter & Assarsson, *Clustered Deferred and Forward Shading* | HPG | 2012 | [DOI](https://doi.org/10.2312/EGGH/HPG12/087-096) | 三维分簇光源剔除 |
| Burns & Hunt, *The Visibility Buffer: A Cache-Friendly Approach to Deferred Shading* | JCGT 2(2) | 2013 | [JCGT](https://jcgt.org/published/0002/02/04/) | 可见性缓冲 |
| Acton, *Data-Oriented Design and C++* | CppCon 主题演讲 | 2014 | [isocpp](https://isocpp.org/blog/2015/01/cppcon-2014-data-oriented-design-and-c-mike-acton) | 面向数据设计在游戏业的代表性演讲 |
| Gyrling, *Parallelizing the Naughty Dog Engine Using Fibers* | GDC | 2015 | [GDC Vault](https://gdcvault.com/play/1022186) | 基于纤程的任务系统与帧重叠 |
| Haar & Aaltonen, *GPU-Driven Rendering Pipelines* | SIGGRAPH Advances in Real-Time Rendering | 2015 | [课程页面](https://advances.realtimerendering.com/s2015/index.html) | GPU 剔除 + 间接绘制 |
| Wihlidal, *Optimizing the Graphics Pipeline with Compute* | GDC | 2016 | [GDC Vault](https://gdcvault.com/play/1023109) | 计算着色器做簇/三角形剔除 |
| O'Donnell, *FrameGraph: Extensible Rendering Architecture in Frostbite* | GDC | 2017 | [GDC Vault](https://www.gdcvault.com/play/1024612) | 渲染图（帧图）设计的源头 |
| Ford, *Overwatch Gameplay Architecture and Netcode* | GDC | 2017 | [GDC Vault](https://gdcvault.com/play/1024001) | 已发售游戏中的 ECS |
| Arntzen, *Render graphs and Vulkan — a deep dive* | 博客 | 2017 | [themaister.net](https://themaister.net/blog/2017/08/15/render-graphs-and-vulkan-a-deep-dive/) | 渲染图、屏障与异步计算的实现细节 |
| Kubisch, *Introduction to Turing Mesh Shaders* | NVIDIA 技术博客 | 2018 | [链接](https://developer.nvidia.com/blog/introduction-turing-mesh-shaders) | 网格着色器入门 |
| Karis, Stubbe & Wihlidal, *Nanite: A Deep Dive* | SIGGRAPH Advances in Real-Time Rendering | 2021 | [课程页面](https://advances.realtimerendering.com/s2021/index.html) | 簇层次、可见性缓冲、软件光栅化 |

另：SIGGRAPH “Advances in Real-Time Rendering in Games” 课程的历年资料汇总在 [advances.realtimerendering.com](https://advances.realtimerendering.com/)，GDC 演讲在 [GDC Vault](https://gdcvault.com/)。

### API 与工具文档

| 名称 | 链接 | 说明 |
| --- | --- | --- |
| WebGPU 规范（W3C，候选推荐草案） | [w3.org/TR/webgpu](https://www.w3.org/TR/webgpu/) | WebGPU 的权威定义 |
| D3D12 Work Graphs 正式发布（2024 年 3 月） | [DirectX 开发者博客](https://devblogs.microsoft.com/directx/d3d12-work-graphs/) | 着色器启动着色器；mesh nodes 仍为预览（以官方状态为准） |
| VK_EXT_mesh_shader（2022 年 8 月） | [Khronos 公告](https://www.khronos.org/news/permalink/khronos-releases-vulkan-mesh-shader-pipeline-extension) | 跨厂商的 Vulkan 网格着色器 |
| Unreal Render Dependency Graph | [Epic 文档](https://dev.epicgames.com/documentation/en-us/unreal-engine/render-dependency-graph-in-unreal-engine) | UE 的渲染图 |
| Unity URP Render Graph | [Unity 文档](https://docs.unity.com/en-us/engine/6000.0/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph) | Unity 6 的渲染图系统 |
| RenderDoc / PIX / Nsight Graphics | [RenderDoc](https://renderdoc.org/) · [PIX](https://devblogs.microsoft.com/pix/) · [Nsight](https://developer.nvidia.com/nsight-graphics) | 帧捕获、计时与硬件计数器 |
## 03-04

对应文章：`graphics-engine-03-build-a-mini-engine`（动手实现迷你引擎）与 `graphics-engine-04-inside-production-engines`（走进生产级引擎）。版本信息截至 2026 年 11 月。

### 迷你引擎：WebGPU、glTF、PBR、阴影（03）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Williams, *Casting Curved Shadows on Curved Surfaces* | SIGGRAPH | 1978 | https://doi.org/10.1145/965139.807402 | 阴影贴图的起点 |
| Reeves, Salesin & Cook, *Rendering Antialiased Shadows with Depth Maps* | SIGGRAPH | 1987 | https://doi.org/10.1145/37402.37435 | PCF（百分比渐近过滤） |
| Cook & Torrance, *A Reflectance Model for Computer Graphics* | ACM TOG | 1982 | https://doi.org/10.1145/357290.357293 | 微表面镜面反射模型 |
| Walter et al., *Microfacet Models for Refraction through Rough Surfaces* | EGSR | 2007 | https://doi.org/10.2312/EGWR/EGSR07/195-206 | GGX 分布 |
| Karis, *Real Shading in Unreal Engine 4* | SIGGRAPH course | 2013 | https://blog.selfshadow.com/publications/s2013-shading-course/ | metallic-roughness 工作流（glTF 采用） |
| Donnelly & Lauritzen, *Variance Shadow Maps* | I3D | 2006 | https://doi.org/10.1145/1111411.1111440 | 可滤波阴影贴图 |
| Zhang et al., *Parallel-Split Shadow Maps for Large-scale Virtual Environments* | VRCIA | 2006 | https://doi.org/10.1145/1128923.1128975 | 级联阴影的思想来源 |
| Lauritzen, Salvi & Lefohn, *Sample Distribution Shadow Maps* | I3D | 2011 | https://doi.org/10.1145/1944745.1944761 | 按屏幕深度分布拟合级联 |
| O'Donnell, *FrameGraph: Extensible Rendering Architecture in Frostbite* | GDC | 2017 | https://www.gdcvault.com/play/1024612/FrameGraph-Extensible-Rendering-Architecture-in | 渲染图（render graph）设计 |

规范与工具：WebGPU https://www.w3.org/TR/webgpu/ ，WGSL https://www.w3.org/TR/WGSL/ ，glTF 2.0 https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html ，glTF 示例资产 https://github.com/KhronosGroup/glTF-Sample-Assets ，RenderDoc https://renderdoc.org/ ，Dawn 调试说明（RenderDoc 抓取 Chrome）https://dawn.googlesource.com/dawn/+/HEAD/docs/dawn/debugging.md ，WebGPU Inspector https://github.com/brendan-duncan/webgpu_inspector 。

教程与书：WebGPU Fundamentals https://webgpufundamentals.org/ ，Learn Wgpu https://sotrh.github.io/learn-wgpu/ ，Vulkan Tutorial https://vulkan-tutorial.com/ ，Filament PBR 文档 https://google.github.io/filament/Filament.md.html ，Fiedler《Fix Your Timestep!》https://gafferongames.com/post/fix_your_timestep/ ，Nystrom《Game Programming Patterns》https://gameprogrammingpatterns.com/ ，Gregory《Game Engine Architecture》第 3 版（CRC Press, 2018）。

### 生产级引擎：Nanite、Lumen、VSM、Unity、Godot、Bevy（04）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Hoppe, *Progressive Meshes* | SIGGRAPH | 1996 | https://doi.org/10.1145/237170.237216 | 连续 LOD |
| Garland & Heckbert, *Surface Simplification Using Quadric Error Metrics* | SIGGRAPH | 1997 | https://doi.org/10.1145/258734.258849 | QEM 简化误差 |
| Cignoni et al., *Batched Multi Triangulation* | IEEE Visualization | 2005 | https://doi.org/10.1109/VISUAL.2005.1532797 | 边界一致的 patch DAG，Nanite 的前身 |
| Burns & Hunt, *The Visibility Buffer* | JCGT | 2013 | https://jcgt.org/published/0002/02/04/paper.pdf | 可见性缓冲 |
| Karis, Stubbe & Wihlidal, *A Deep Dive into Nanite Virtualized Geometry* | SIGGRAPH Advances | 2021 | https://advances.realtimerendering.com/s2021/index.html | 簇 DAG、LOD 切割、软件光栅化 |
| Wright, Narkowicz & Kelly, *Lumen: Real-time Global Illumination in Unreal Engine 5* | SIGGRAPH Advances | 2022 | https://advances.realtimerendering.com/s2022/index.html | 表面缓存、距离场追踪、屏幕探针 |
| Hart, *Sphere Tracing* | The Visual Computer | 1996 | https://doi.org/10.1007/s003710050084 | SDF 光线步进 |
| Crassin et al., *Interactive Indirect Illumination Using Voxel Cone Tracing* | CGF | 2011 | https://doi.org/10.1111/j.1467-8659.2011.02063.x | 体素锥追踪（Godot VoxelGI 的思路） |
| Majercik et al., *Dynamic Diffuse Global Illumination with Ray-Traced Irradiance Fields* | JCGT | 2019 | http://jcgt.org/published/0008/02/01/ | DDGI 探针 |
| Fernando et al., *Adaptive Shadow Maps* | SIGGRAPH | 2001 | https://doi.org/10.1145/383259.383302 | 自适应阴影贴图，VSM 的祖先 |
| Lefohn, Sengupta & Owens, *Resolution-Matched Shadow Maps* | ACM TOG | 2007 | https://doi.org/10.1145/1289603.1289611 | 按需分配阴影页 |
| Karis, *High Quality Temporal Supersampling* | SIGGRAPH Advances | 2014 | https://advances.realtimerendering.com/s2014/index.html | TAA / TSR 的基础 |
| Bitterli et al., *Spatiotemporal Reservoir Resampling (ReSTIR)* | ACM TOG | 2020 | https://doi.org/10.1145/3386569.3392481 | 多光源重采样 |
| Lagarde & de Rousiers, *Moving Frostbite to Physically Based Rendering* | SIGGRAPH course | 2014 | https://blog.selfshadow.com/publications/s2014-shading-course/ | 生产环境中的 PBR |

官方文档：Nanite https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine ，Lumen 技术细节 https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine ，Virtual Shadow Maps https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine ，TSR https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine ，World Partition https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine ，UE 5.8 发布说明 https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes ；Unity URP Render Graph https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/introduction ，Unity 渲染管线 2026 战略 https://unity.com/topics/render-pipelines-strategy-for-2026 ；Godot 渲染器概览 https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html ，Godot GI https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html ；Bevy ExtractSchedule https://docs.rs/bevy_render/latest/bevy_render/struct.ExtractSchedule.html 。

源码：Godot https://github.com/godotengine/godot （`servers/rendering/renderer_rd/`），Bevy https://github.com/bevyengine/bevy （`crates/bevy_render`），O3DE https://github.com/o3de/o3de ，Filament https://github.com/google/filament ，Falcor https://github.com/NVIDIAGameWorks/Falcor ，RTX Remix https://github.com/NVIDIAGameWorks/rtx-remix ，meshoptimizer https://github.com/zeux/meshoptimizer 。
## 05-06

对应文章：`graphics-engine-05-physics-and-simulation-engines`（物理与仿真引擎）、`graphics-engine-06-ai-meets-graphics-engines`（AI 遇见图形引擎）。产品版本与状态均为截至 2026 年 11 月的情况。

### 阶段 1：碰撞检测与约束求解（第 05 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Gilbert, Johnson & Keerthi, A fast procedure for computing the distance between complex objects in three-dimensional space | IEEE J. Robotics and Automation | 1988 | https://doi.org/10.1109/56.2083 | GJK 算法原始论文 |
| van den Bergen, Proximity Queries and Penetration Depth Computation on 3D Game Objects | GDC | 2001 | （无可靠链接） | 提出 EPA 求穿透深度 |
| Catto, Iterative Dynamics | GDC | 2005 | https://box2d.org/files/ErinCatto_IterativeDynamics_GDC2005.pdf | 顺序冲量、累积截断与热启动 |
| Catto, Solver2D（博客） | box2d.org | 2024 | https://box2d.org/posts/2024/02/solver2d/ | 在同一组场景上比较 PGS、TGS、soft step、XPBD 等 8 种求解器 |
| Macklin et al., Small Steps in Physics Simulation | SCA | 2019 | https://doi.org/10.1145/3309486.3340247 | 子步优于迭代 |
| Macklin et al., Non-Smooth Newton Methods for Deformable Multi-Body Dynamics | ACM TOG | 2019 | https://arxiv.org/abs/1907.04587 | 接触、摩擦与可变形体的牛顿型求解 |
| Müller et al., Detailed Rigid Body Simulation with Extended Position Based Dynamics | CGF | 2020 | https://doi.org/10.1111/cgf.14105 | XPBD 用于刚体与关节 |
| Featherstone, Rigid Body Dynamics Algorithms | Springer | 2008 | https://doi.org/10.1007/978-1-4899-7560-7 | 降维坐标、ABA/CRBA/RNEA |

书籍：Ericson《Real-Time Collision Detection》；van den Bergen《Collision Detection in Interactive 3D Environments》；Millington《Game Physics Engine Development》。
代码：Box2D v3（MIT，C17）、Jolt Physics（MIT）、PhysX 5（BSD-3）、Rapier（Apache-2.0）。

### 阶段 2：作为机器人模拟器的引擎（第 05 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Todorov, Erez & Tassa, MuJoCo: A physics engine for model-based control | IROS | 2012 | https://doi.org/10.1109/IROS.2012.6386109 | 广义坐标 + 凸接触 |
| Dosovitskiy et al., CARLA: An Open Urban Driving Simulator | CoRL | 2017 | https://arxiv.org/abs/1711.03938 | 基于 Unreal 的驾驶模拟器（0.10 迁移到 UE 5.5） |
| Juliani et al., Unity: A General Platform for Intelligent Agents | arXiv | 2018 | https://arxiv.org/abs/1809.02627 | Unity ML-Agents |
| Puig et al., Habitat 3.0 | ICLR | 2024 | https://arxiv.org/abs/2310.13724 | 人形化身与人在回路 |
| Tao et al., ManiSkill3 | RSS 2025（演示） | 2025 | https://arxiv.org/abs/2410.00425 | GPU 并行仿真与渲染 |
| Zakka et al., MuJoCo Playground | arXiv | 2025 | https://arxiv.org/abs/2502.08844 | MJX 环境 + sim-to-real |
| Mittal et al., Isaac Lab | arXiv | 2025 | https://arxiv.org/abs/2511.04831 | Isaac Lab 设计 |
| Newton（Linux 基金会项目） | 公告 | 2025 | https://github.com/newton-physics/newton | NVIDIA + Google DeepMind + Disney Research，基于 Warp 与 OpenUSD |
| Genesis | 代码仓库 | 2024 | https://github.com/Genesis-Embodied-AI/Genesis | 多求解器 GPU 仿真平台（无论文） |

### 阶段 3：OpenUSD 与合成数据（第 05 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| OpenUSD 文档与术语表（LIVRPS / LIVERPS） | openusd.org | — | https://openusd.org/release/glossary.html | 组合弧强度顺序 |
| UsdPhysics 模式概览 | openusd.org | — | https://openusd.org/release/api/usd_physics_page_front.html | 刚体、碰撞体、关节、关节体 |
| AOUSD Core Specification 1.0 | Linux Foundation | 2025 | https://www.linuxfoundation.org/press/alliance-for-openusd-announces-core-specification-1.0-the-universal-language-for-building-3d-worlds | 首个规范性 USD 定义 |
| Tobin et al., Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World | IROS | 2017 | https://arxiv.org/abs/1703.06907 | 域随机化 |
| Tremblay et al., Training Deep Networks with Synthetic Data: Bridging the Reality Gap by Domain Randomization | CVPR Workshops | 2018 | https://arxiv.org/abs/1804.06516 | 检测任务的随机化合成数据 |

### 阶段 4：引擎中的神经渲染（第 06 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Müller et al., Real-time Neural Radiance Caching for Path Tracing | ACM TOG（SIGGRAPH） | 2021 | https://arxiv.org/abs/2106.12372 | 在线训练的神经辐射缓存 |
| Vaidyanathan et al., Random-Access Neural Compression of Material Textures | ACM TOG（SIGGRAPH） | 2023 | https://arxiv.org/abs/2305.17105 | 0.2-1.0 BPPC 神经纹理压缩 |
| Zeltner et al., Real-Time Neural Appearance Models | ACM TOG（SIGGRAPH） | 2024 | https://research.nvidia.com/labs/rtr/neural_appearance_models/ | 着色器内的神经分层材质 |
| DLSS 4.5 / FSR Redstone / XeSS 3 官方说明 | 厂商 | 2025-2026 | 见第 06 篇正文链接 | 超分与多帧生成现状 |
| Microsoft：Shader Model 6.9 与 cooperative vectors | DirectX 博客 | 2025 | https://devblogs.microsoft.com/directx/shader-model-6-9-and-the-future-of-cooperative-vector/ | cooperative vectors 改由 SM 6.10 LinAlg 取代 |
| KHR_gaussian_splatting | Khronos | 2026 | https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_gaussian_splatting/README.md | glTF 高斯泼溅扩展 |

### 阶段 5：生成式内容、智能体与神经游戏引擎（第 06 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Xiang et al., Structured 3D Latents for Scalable and Versatile 3D Generation (TRELLIS) | CVPR | 2025 | https://arxiv.org/abs/2412.01506 | 开放图像到 3D |
| TRELLIS.2 | arXiv | 2025 | https://arxiv.org/abs/2512.14692 | O-Voxel，4B 模型 |
| Hunyuan3D 2.0 / 2.1 | arXiv | 2025 | https://arxiv.org/abs/2501.12202 ; https://arxiv.org/abs/2506.15442 | 形状 + PBR 纹理 |
| SAM 3D | arXiv | 2025 | https://arxiv.org/abs/2511.16624 | 单图 3D 物体与人体 |
| Tevet et al., Human Motion Diffusion Model | ICLR | 2023 | https://arxiv.org/abs/2209.14916 | 文本到动作 |
| Model Context Protocol 规范 | Anthropic / MCP | 2024-2025 | https://modelcontextprotocol.io/specification/2025-11-25 | 编辑器智能体的工具协议 |
| Alonso et al., DIAMOND | NeurIPS | 2024 | https://arxiv.org/abs/2405.12399 | 扩散世界模型（Atari、CS:GO） |
| Valevski et al., Diffusion Models Are Real-Time Game Engines (GameNGen) | ICLR | 2025 | https://arxiv.org/abs/2408.14837 | 可玩 DOOM |
| Kanervisto et al., World and Human Action Models towards gameplay ideation (WHAM) | Nature | 2025 | https://doi.org/10.1038/s41586-025-08600-3 | Muse |
| Genie 3 / Genie 4 | DeepMind 博客 | 2025 / 2026 | https://deepmind.google/discover/blog/genie-3-a-new-frontier-for-world-models/ ; https://deepmind.google/blog/genie-4-a-new-generation-of-world-simulation/ | 720p/24 fps 可提示世界；Genie 4 研究预览 |
| Matrix-Game 2.0 / 3.0 | arXiv | 2025 / 2026 | https://arxiv.org/abs/2508.13009 ; https://arxiv.org/abs/2604.08995 | 开放实时交互世界模型 |
| Hunyuan-GameCraft / -2 | arXiv | 2025 | https://arxiv.org/abs/2506.17201 ; https://arxiv.org/abs/2511.23429 | 游戏视频训练的交互模型 |
| Yan | arXiv | 2025 | https://arxiv.org/abs/2508.08601 | 1080p / 60 fps |
| HY-World 1.5 (WorldPlay) | arXiv | 2025 | https://arxiv.org/abs/2512.14614 | 长时程记忆 |
| Hafner, Yan & Lillicrap, Training Agents Inside of Scalable World Models (Dreamer 4) | arXiv | 2025 | https://arxiv.org/abs/2509.24527 | 在世界模型中训练智能体 |
| Agarwal et al., Cosmos World Foundation Model Platform for Physical AI | arXiv | 2025 | https://arxiv.org/abs/2501.03575 | 物理 AI 世界基础模型 |
| Cosmos-Predict2.5 / Transfer2.5 | arXiv | 2025 | https://arxiv.org/abs/2511.00062 | sim2real 外观迁移 |
| Kim et al., Cosmos Policy | arXiv | 2026 | https://arxiv.org/abs/2601.16163 | 视频世界模型微调为机器人策略 |

## 07 XR 渲染：立体视图、透镜畸变、重投影与注视点渲染

对应文章：`graphics-engine-07-rendering-for-xr`（XR 渲染）。规范、产品与论文状态均为截至 2026 年 12 月的情况；预印本注明月份。

### 阶段 1：帧循环、立体投影与透镜预畸变（第 07 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| OpenXR 1.1 Specification（核心 + KHR 扩展） | Khronos | 2024 起 | https://registry.khronos.org/OpenXR/specs/1.1-khr/html/xrspec.html | `xrWaitFrame` / `xrBeginFrame` / `xrEndFrame`、`predictedDisplayTime`（显示区间的中点）、合成层与参考空间 |
| OpenXR SDK（hello_xr 示例与 `xr_linear.h`） | Khronos（GitHub） | 2026 | https://github.com/KhronosGroup/OpenXR-SDK-Source | 帧循环的参考实现；`XrMatrix4x4f_CreateProjectionFov` 由四个视场角构造离轴投影矩阵 |
| WebXR Device API | W3C（候选推荐草案） | 2026 | https://www.w3.org/TR/webxr/ | 浏览器中的同一套帧循环；`projectionMatrix` 应原样使用，动态分辨率见 `requestViewportScale` |
| Toth, Nilsson & Akenine-Möller, Comparison of Projection Methods for Rendering Virtual Reality | HPG | 2016 | https://doi.org/10.2312/hpg.20161202 | 大视场下单个平面投影在边缘过采样；多个优化的子投影可把渲染像素降到 36%（作者报告） |
| Pohl, Johnson & Bolkart, Improved Pre-Warping for Wide Angle, Head Mounted Displays | VRST | 2013 | https://doi.org/10.1145/2503713.2503752 | 预畸变中用双三次代替双线性查找，以很小代价提升画质 |
| Guan et al., Perceptual Requirements for Eye-Tracked Distortion Correction in VR | SIGGRAPH Conference Papers | 2022 | https://doi.org/10.1145/3528233.3530699 | 瞳孔移动时畸变随之变化（pupil swim），以及眼动追踪畸变校正的感知要求 |
| Tovar et al., Identifying Behavioral Correlates to Visual Discomfort | ACM TOG | 2024 | https://doi.org/10.1145/3687929 | 多次会话的被试内实验：眼动追踪动态畸变校正改善视觉舒适度 |
| Google Cardboard SDK | Google（GitHub） | — | https://github.com/googlevr/cardboard | 小而完整的畸变网格实现：tan 角单位、径向多项式、割线法求逆 |

### 阶段 2：时间扭曲、位置重投影与帧外推（第 07 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Regan & Pose, Priority Rendering with a Virtual Reality Address Recalculation Pipeline | SIGGRAPH | 1994 | （无可靠链接） | 渲染之后再按最新头部朝向重新寻址的早期显示控制器 |
| Mark, McMillan & Bishop, Post-Rendering 3D Warping | I3D | 1997 | https://doi.org/10.1145/253284.253292 ; https://cs.unc.edu/~ibr/projects/prw/prw.html | 利用深度把已渲染帧变换到新视点，位置重投影的基础 |
| van Waveren, The Asynchronous Time Warp for Virtual Reality on Consumer Hardware | VRST | 2016 | https://doi.org/10.1145/2993369.2993375 | 与应用帧率解耦的异步时间扭曲 |
| Guo et al., ExtraNet: Real-Time Extrapolated Rendering for Low-Latency Temporal Supersampling | ACM TOG（SIGGRAPH Asia） | 2021 | https://doi.org/10.1145/3478513.3480531 | 不等待下一帧的神经帧外推，并为去遮挡区域补上着色 |
| Wu et al., GFFE: G-buffer Free Frame Extrapolation for Low-latency Real-time Rendering | ACM TOG（SIGGRAPH Asia） | 2024 | https://doi.org/10.1145/3687923 ; https://arxiv.org/abs/2406.18551 | 不依赖 G-buffer 的帧外推 |
| Künzel et al., Amulet: Frame Extrapolation Through Sparse Layered Scene Representation and Adaptive Shading | arXiv（8 月） | 2026 | https://arxiv.org/abs/2608.10423 | 基于稀疏分层场景表示的帧外推 |
| Meta：Asynchronous Spacewarp 与 Application SpaceWarp 博客、App SpaceWarp 开发文档 | Meta | 2016-2026 | https://developers.meta.com/vr/blog/asynchronous-spacewarp/ ; https://developers.meta.com/vr/blog/introducing-application-spacewarp/ ; https://developers.meta.com/vr/documentation/native/android/os-app-spacewarp/ | 半帧率渲染 + 运动矢量与深度的帧外推 |
| Meta：The compositor、Compositor layers、FrameSync | Meta 开发者文档 | 2026 | https://developers.meta.com/vr/essentials/the-compositor/ ; https://developers.meta.com/vr/essentials/compositor-layers/ ; https://developers.meta.com/vr/essentials/framesync/ | 合成器的工作（时间扭曲、透镜校正、层合成）与帧时序调度 |

### 阶段 3：注视点渲染与移动 GPU 预算（第 07 篇）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Guenter et al., Foveated 3D Graphics | ACM TOG（SIGGRAPH Asia） | 2012 | https://doi.org/10.1145/2366145.2366183 | 线性视敏度模型与分层注视点渲染；在 1920×1080 桌面显示器上约 5-6 倍加速（作者报告） |
| Patney et al., Towards Foveated Rendering for Gaze-Tracked Virtual Reality | ACM TOG（SIGGRAPH Asia） | 2016 | https://doi.org/10.1145/2980179.2980246 | 保持对比度、时间稳定的周边滤波；着色次数最多减少 70%（作者报告） |
| Albert et al., Latency Requirements for Foveated Rendering in Virtual Reality | ACM TAP | 2017 | https://doi.org/10.1145/3127589 | 眼动追踪延迟的容忍度：系统总延迟 50-70 ms 或可接受 |
| Meng et al., Kernel Foveated Rendering | PACMCGIT（I3D） | 2018 | https://doi.org/10.1145/3203199 | 对数极坐标映射；3840×2160 下纹理网格提速 2.8 倍、光线投射提速 3.2 倍（作者报告） |
| Friston, Ritschel & Steed, Perceptual Rasterization for Head-Mounted Display Image Synthesis | ACM TOG（SIGGRAPH） | 2019 | https://doi.org/10.1145/3306346.3323033 | 一次光栅化直接得到带透镜畸变的注视点图像，每个像素各有显示时刻 |
| Tursun et al., Luminance-Contrast-Aware Foveated Rendering | ACM TOG（SIGGRAPH） | 2019 | https://doi.org/10.1145/3306346.3322985 | 按局部亮度对比度调整分辨率 |
| Kaplanyan et al., DeepFovea: Neural Reconstruction for Foveated Rendering and Video Compression Using Learned Statistics of Natural Videos | ACM TOG（SIGGRAPH Asia） | 2019 | https://doi.org/10.1145/3355089.3356557 | 用网络重建稀疏采样的周边 |
| Mantiuk et al., FovVideoVDP: A Visible Difference Predictor for Wide Field-of-View Video | ACM TOG（SIGGRAPH） | 2021 | https://doi.org/10.1145/3450626.3459831 | 考虑离心率的视频质量度量 |
| Krajancich, Kellnhofer & Wetzstein, Towards Attention-Aware Foveated Rendering | ACM TOG（SIGGRAPH） | 2023 | https://doi.org/10.1145/3592406 | 注意力负荷会改变对注视点渲染的容忍度 |
| Zhang, Gai & Li, Visual Acuity Consistent Foveated Rendering towards Retinal Resolution | IEEE TVCG | 2025 | https://arxiv.org/abs/2503.23410 | 由视敏度模型推出的对数极坐标映射，着色量不随显示分辨率增长 |
| Jabbireddy et al., Foveated Rendering: Motivation, Taxonomy, and Research Directions | arXiv（5 月） | 2022 | https://arxiv.org/abs/2205.04529 | 综述：视觉依据、分类与研究方向 |
| Wang, Shi & Liu, Foveated Rendering: A State-of-the-Art Survey | Computational Visual Media | 2023 | https://doi.org/10.1007/s41095-022-0306-4 | 综述：1990-2021 年的工作 |
| Meta：Foveated rendering 文档与眼动追踪注视点渲染博客 | Meta | 2023-2026 | https://developers.meta.com/vr/essentials/fixed-foveated-rendering/ ; https://developers.meta.com/vr/blog/save-gpu-with-eye-tracked-foveated-rendering/ | 固定注视点渲染的等级与限制；眼动追踪注视点渲染端到端延迟 46-57 ms |
| Meta：移动分块 GPU 指南 | Meta 开发者文档 | 2026 | https://developers.meta.com/vr/documentation/native/android/gpu-tiled/ ; https://developers.meta.com/vr/documentation/native/android/gpu-impaired-algorithms/ ; https://developers.meta.com/vr/documentation/native/android/gpu-improved-algorithms/ | 分块 GPU 的片上内存与带宽约束，以及应避免和应采用的做法 |

### 阶段 4：延伸阅读：头显上的高斯泼溅与立体加速（正文未展开）

| 论文 / 资料 | 发表 | 年份 | 链接 | 一句话说明 |
| --- | --- | --- | --- | --- |
| Wißmann et al., Accelerated Stereo Rendering with Hybrid Reprojection-Based Rasterization and Adaptive Ray-Tracing | IEEE VR | 2020 | https://cg.web.th-koeln.de/accelerated-stereo-rendering-with-hybrid-reprojection-based-rasterization-and-adaptive-ray-tracing/ | 左眼图像重投影到右眼，误差处用自适应光线追踪修复 |
| Tu et al., VRSplat: Fast and Robust Gaussian Splatting for Virtual Reality | PACMCGIT（I3D） | 2025 | https://arxiv.org/abs/2505.10144 | 面向 VR 帧率的立体、注视点泼溅光栅化 |
| Franke, Fink & Stamminger, VR-Splatting: Foveated Radiance Field Rendering via 3D Gaussian Splatting and Neural Points | PACMCGIT | 2025 | https://doi.org/10.1145/3728302 | 中央凹用神经点，周边用 3DGS |
| Xin, Wang & Zhang, A3FR: Agile 3D Gaussian Splatting with Incremental Gaze Tracked Foveated Rendering in Virtual Reality | ICS | 2025 | https://arxiv.org/abs/2507.04147 | 眼动估计与泼溅渲染并行，先粗后细地更新高分辨率区域 |
| Kleinbeck et al., Hybrid Foveated Path Tracing with Peripheral Gaussians for Immersive Anatomy | IEEE VR | 2026 | https://arxiv.org/abs/2601.22026 | 中央凹路径追踪 + 周边高斯泼溅 |
| Zhu et al., Nebula: Enable City-Scale 3D Gaussian Splatting in Virtual Reality via Collaborative Rendering and Accelerated Stereo Rasterization | arXiv（12 月） | 2025 | https://arxiv.org/abs/2512.20495 | 城市规模 3DGS 的协同渲染与立体光栅化加速 |
| Zhu et al., Atlas: Algorithm-Hardware Co-Design for On-Device City-Scale 3D Gaussian Splatting in VR | arXiv（9 月） | 2026 | https://arxiv.org/abs/2609.02352 | 设备端城市规模 3DGS 的算法-硬件协同设计 |
| Zhu & Zhou, From Mono to Stereo: Accelerating Binocular Gaussian Splatting via Reprojection and Selective Patching | arXiv（9 月） | 2026 | https://arxiv.org/abs/2609.30741 | 渲染一眼、重投影到另一眼并有选择地修补 |

### 课程、书籍与代码（第 07 篇）

| 资料 | 作者 / 出处 | 链接 | 一句话说明 |
| --- | --- | --- | --- |
| *Virtual Reality* 第 7 章 “Visual Rendering” | S. M. LaValle，Cambridge University Press，2023 | https://lavalle.pl/vr/ | VR 渲染的系统讲解；作者网站提供免费版本 |
| EE267 Virtual Reality | Stanford | https://web.stanford.edu/class/ee267/ | 头显光学、立体渲染与预畸变；学生自己搭一个简易头显 |
| OpenXR Tutorial | Khronos | https://openxr-tutorial.com/ | 分章节从零写一个 OpenXR 应用 |
| WebXR Samples | Immersive Web 工作组 | https://immersive-web.github.io/webxr-samples/ | 可直接在头显浏览器中运行的 WebXR 示例 |
| Monado | freedesktop.org | https://monado.freedesktop.org/ | 开源 OpenXR 运行时，自带合成器 |
