---
layout: post
title: "XR 渲染：立体视图、镜头畸变、重投影与注视点渲染"
date: 2026-10-27 13:07:00+0900
description: "截至 2026 年 12 月，引擎如何为头显渲染：OpenXR 与 WebXR 的帧循环、由四个视场角得到的离轴立体投影、透镜预畸变与色彩校正、时间扭曲、位置重投影与空间扭曲、注视点渲染，以及移动端分块 GPU 的帧预算。"
categories: graphics-engine
tags: [xr, vr, openxr, webxr, stereo-rendering, lens-distortion, timewarp, spacewarp, foveated-rendering, variable-rate-shading]
series: graphics-engine
series_order: 7
toc:
  sidebar: left
related_posts: false
---

## 为什么重要

[第 06 篇]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})把引擎带到了研究前沿。本篇回到经典引擎，来谈另一种显示设备：头戴显示器，简称头显（headset）。头显改变了渲染器必须交付的东西。它要求以固定的刷新率（Meta 的 Quest 头显为 72 到 120 Hz）每帧给出两个视图，每幅图像都会被透镜弯曲，而且在显示之前的一刻，还有一个系统进程按最新的头部位姿对每个已完成的帧重新采样。[三维视觉第 10 篇]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})讲过这个循环的跟踪一侧。本篇讲渲染一侧：引擎画什么、图像之后经历什么，以及 GPU 时间花在哪里。产品与 API 信息截至 2026 年 12 月。

## 前置知识

- 透视矩阵、裁剪空间（clip space）与 NDC（[图形学第 01 篇]({{ '/blog/2026/graphics-01-roadmap-and-math/' | relative_url }})、[图形学第 02 篇第 3 节]({{ '/blog/2026/graphics-02-rasterization/' | relative_url }})）。
- 帧循环与帧预算（[图形引擎第 01 篇第 2、3 节]({{ '/blog/2026/graphics-engine-01-anatomy-of-an-engine/' | relative_url }})）；在途帧（frames in flight）与渲染通道（render pass）（[图形引擎第 02 篇]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})）。
- 镜头畸变（[三维视觉第 01 篇第 3 节]({{ '/blog/2026/3d-vision-01-image-formation-and-camera-models/' | relative_url }})）；运动到光子（motion-to-photon）延迟与位姿预测（[三维视觉第 10 篇第 3 节]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})）。
- Python 与 NumPy。请在同一个会话中按顺序运行各个 Python 代码块，因为后面的代码块会复用前面的函数。每个代码块之后的文本块给出它的打印结果。

## 1. XR 渲染有何不同

显示器如果晚收到一帧，只是让旧图像多停留一会儿，很少有人察觉。在头显中，图像固定在头上，所以头一动，旧图像就是错的。由此产生三项约束。

**每秒像素数。** Meta 给出的 Quest 3 面板参数是每眼 2064 × 2208 像素、最高 120 Hz、每度 25 像素（pixels per degree，**PPD**）。应用把每只眼睛画到各自的图像中，即**眼缓冲**（eye buffer）。它的大小由**渲染比例**（render scale）决定，这是一个按单轴计的倍率：取 1.0 时，Quest 3 的缓冲为 1680 × 1760 像素，约 1.2 时与面板匹配（[Compare devices](https://developers.meta.com/vr/essentials/compare-devices/)、[Render scale](https://developers.meta.com/vr/essentials/render-scale/)，2026 年 10 月）。来数一数像素：

```python
cases = [("1080p, 60 Hz", 1920, 1080, 1, 60),
         ("4K, 60 Hz", 3840, 2160, 1, 60),
         ("Quest 3, render scale 1.0, 90 Hz", 1680, 1760, 2, 90),
         ("Quest 3, render scale 1.0, 120 Hz", 1680, 1760, 2, 120),
         ("Quest 3, panel resolution, 90 Hz", 2064, 2208, 2, 90)]
for name, w, h, views, hz in cases:
    rate = w * h * views * hz / 1e6                      # Mpx per second
    print(f"{name:34s} {rate:6.1f} Mpx/s, frame {1000 / hz:5.2f} ms, "
          f"{1000 / rate:4.2f} ns per pixel")
```

```text
1080p, 60 Hz                        124.4 Mpx/s, frame 16.67 ms, 8.04 ns per pixel
4K, 60 Hz                           497.7 Mpx/s, frame 16.67 ms, 2.01 ns per pixel
Quest 3, render scale 1.0, 90 Hz    532.2 Mpx/s, frame 11.11 ms, 1.88 ns per pixel
Quest 3, render scale 1.0, 120 Hz   709.6 Mpx/s, frame  8.33 ms, 1.41 ns per pixel
Quest 3, panel resolution, 90 Hz    820.3 Mpx/s, frame 11.11 ms, 1.22 ns per pixel
```

在默认分辨率和 90 Hz 下，一体式头显每秒着色的像素就已经多于 60 Hz 的 4K 游戏。如果整帧都是像素工作，每个像素只有 1.88 ns，是 60 Hz 1080p 游戏的 4.3 分之一。下图同时展示这两个限制。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-pixel-budget.svg" localized="true" caption="上：两种显示器目标（灰色）与 Quest 3 双眼（紫色）的像素速率；括号中是假设整帧只有像素工作时每个像素可用的时间。下：整帧时间从 60 Hz 的 16.7 ms 缩短到 120 Hz 的 8.3 ms。设备参数来自 Meta 文档（2026 年 10 月）。" %}

**功耗。** 据 Meta 介绍，移动端 GPU 的功耗为 3 到 6 W，桌面 GPU 约为 300 W，而且移动端 GPU 只有 1 到 5 MB 的片上存储器（[Tiled rendering](https://developers.meta.com/vr/documentation/native/android/gpu-tiled/)）。第 7 节说明这对一帧意味着什么。

**舒适度。** 丢帧表现为抖动（judder），即运动一顿一顿的。两幅图像之间的垂直偏移会使眼睛疲劳，错误的眼间距会让世界看起来过大或过小（[神经渲染第 06 篇第 6 节]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})）。因此渲染器必须守住刷新率，针对实际显示的时刻绘制，并原样使用系统给出的位姿和投影。还有一个任何渲染器都消除不了的冲突：双眼会聚在物体的虚拟距离上，对焦却停在显示器固定的光学距离上（**辐辏调节冲突**，vergence-accommodation conflict）。

## 2. XR 帧循环

### 2.1 等待、定位、绘制、提交

XR 应用从不直接画到显示屏上。它与**运行时**（runtime）对话，即 OpenXR API 背后的系统软件。应用画到**交换链**（swapchain）中，这是一小组归运行时所有的图像，画完再交还。运行时的**合成器**（compositor）独立于应用运行，把这些图像变成面板上显示的内容。一帧在 C++ 中大致如下（这是一段能在 OpenXR 头文件下编译的示意代码）。`simulate` 和 `draw_both_eyes` 代表你的引擎，`swap` 保存交换链及其图像尺寸，`room` 是固定在房间中的坐标系。会话初始化、事件处理和错误检查均省略。

```cpp
while (running) {
    XrFrameState frame{XR_TYPE_FRAME_STATE};
    xrWaitFrame(session, nullptr, &frame);  // sleep until the next frame may start
    simulate(frame.predictedDisplayTime);   // move the world to the display time
    xrBeginFrame(session, nullptr);         // the GPU work of this frame starts

    XrViewLocateInfo where{XR_TYPE_VIEW_LOCATE_INFO};
    where.viewConfigurationType = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO;
    where.displayTime = frame.predictedDisplayTime;
    where.space = room;
    XrViewState state{XR_TYPE_VIEW_STATE};
    XrView views[2] = { {XR_TYPE_VIEW}, {XR_TYPE_VIEW} };
    uint32_t n = 0;
    // per eye: a pose and four FOV angles
    xrLocateViews(session, &where, &state, 2, &n, views);

    XrCompositionLayerProjectionView eyes[2];
    XrCompositionLayerProjection world{XR_TYPE_COMPOSITION_LAYER_PROJECTION};
    const XrCompositionLayerBaseHeader* layers[] = {
        (XrCompositionLayerBaseHeader*)&world};
    if (frame.shouldRender) {
        uint32_t image = 0;
        xrAcquireSwapchainImage(swap.handle, nullptr, &image);
        XrSwapchainImageWaitInfo wait{XR_TYPE_SWAPCHAIN_IMAGE_WAIT_INFO};
        wait.timeout = XR_INFINITE_DURATION;
        xrWaitSwapchainImage(swap.handle, &wait);
        draw_both_eyes(image, views);       // one pass for both (section 3.3)
        xrReleaseSwapchainImage(swap.handle, nullptr);
        for (uint32_t i = 0; i < 2; ++i) {
            eyes[i] = {XR_TYPE_COMPOSITION_LAYER_PROJECTION_VIEW};
            eyes[i].pose = views[i].pose;   // tell the compositor how it was drawn
            eyes[i].fov = views[i].fov;
            eyes[i].subImage = {swap.handle, { {0, 0}, {swap.w, swap.h} }, i};
        }
        world.space = room;
        world.viewCount = 2;
        world.views = eyes;
    }
    XrFrameEndInfo end{XR_TYPE_FRAME_END_INFO};
    end.displayTime = frame.predictedDisplayTime;
    end.environmentBlendMode = XR_ENVIRONMENT_BLEND_MODE_OPAQUE;
    end.layerCount = frame.shouldRender ? 1 : 0;
    end.layers = layers;
    xrEndFrame(session, &end);              // the compositor does the rest
}
```

整个思路由三个调用承载（[OpenXR 规范](https://registry.khronos.org/OpenXR/specs/1.1-khr/html/xrspec.html)）：

- `xrWaitFrame` 一直阻塞到该开始下一帧的时刻。它返回**预测显示时间**（predicted display time），即这一帧可见时段的中点。
- `xrLocateViews` 针对该时刻为每只眼睛返回一个**视图**（view）：一个位姿和四个视场（field of view，FOV）角。预测由运行时完成。
- `xrEndFrame` 提交**合成层**（composition layers）。主层携带绘制其图像时所用的位姿和 FOV，合成器之后校正图像时两者都需要（第 5 节）。

引擎以流水线方式运行这个循环：GPU 还在画第 1 帧时，CPU 已经在处理第 2 帧，如同[图形引擎第 02 篇第 2 节]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})所述。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-frame-loop.svg" localized="true" caption="一条模拟的 90 Hz 流水线，时序取自三维视觉第 10 篇。黑点：应用请求双眼位姿。红点：合成器再次测量位姿。星号：预测显示时间。第 1 帧绘制时使用的位姿取自它发光前 23.6 ms；合成器用发光前 8.1 ms 取得的位姿对它做校正。第 2 帧在合成器启动之后才完成，因此第 1 帧被再显示一次，第 2 帧晚一个刷新周期出现。" %}

### 2.2 迟到的帧

图中第 2 帧在 31.1 ms 时就绪，而合成器在 28.6 ms 就启动了。它再次取第 1 帧，并用最新的头部位姿校正。Meta 把这称为陈旧帧（stale frame）。绘制第 1 帧所用的位姿此时已经过去 34.7 ms，但校正仍使用仅 8.1 ms 前的位姿，所以转头时世界仍保持在原处。停顿一个刷新周期的，是场景*内部*所有在运动的东西。连续多个陈旧帧会被看成抖动。帧过早就绪也并非没有代价：它要等待，延迟随之增加。运行时在决定 `xrWaitFrame` 何时返回时权衡这两者（[Meta 的 FrameSync 页面](https://developers.meta.com/vr/essentials/framesync/)）。

### 2.3 浏览器中的同一个循环

[WebXR](https://www.w3.org/TR/webxr/) 具有相同的结构。以下是浏览器代码；`makeRenderer` 代表你自己的 WebGL 2 代码：

```js
async function enterVR(canvas) {              // call it from a button click
  const session = await navigator.xr.requestSession('immersive-vr');
  const gl = canvas.getContext('webgl2');
  await gl.makeXRCompatible();                // use the GPU that drives the headset
  const { simulate, drawView } = makeRenderer(gl);
  session.updateRenderState({ baseLayer: new XRWebGLLayer(session, gl) });
  const room = await session.requestReferenceSpace('local');

  function onFrame(time, frame) {
    session.requestAnimationFrame(onFrame);
    const pose = frame.getViewerPose(room);   // for the predicted display time
    if (!pose) return;                        // tracking is lost
    simulate(frame.predictedDisplayTime ?? time);
    const layer = session.renderState.baseLayer;
    gl.bindFramebuffer(gl.FRAMEBUFFER, layer.framebuffer);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    for (const view of pose.views) {          // two views on a headset
      const vp = layer.getViewport(view);
      gl.viewport(vp.x, vp.y, vp.width, vp.height);
      drawView(view.projectionMatrix, view.transform.inverse.matrix);
    }
  }
  session.requestAnimationFrame(onFrame);
}
```

回调开头起 `xrWaitFrame` 的作用，结尾起 `xrEndFrame` 的作用。规范强烈建议原样使用 `projectionMatrix`，不做任何改动。

### 2.4 文字与视频的合成层

三维场景中的文字面板会被采样两次：一次是画进眼缓冲时，另一次是合成器对眼缓冲重采样时。每一步都使它变模糊。**四边形层**（quad layer）把面板纹理连同位姿和尺寸直接交给合成器。它只被采样一次，并且在应用丢帧时仍保持完整刷新率（[Compositor layers](https://developers.meta.com/vr/essentials/compositor-layers/)）。菜单、字幕和视频应使用它。

## 3. 两个视图

### 3.1 并排的两台相机

运行时为每只眼睛给出一个位姿：房间中的旋转 $R$ 和位置 $\mathbf c$。视图矩阵把房间中的点 $\mathbf x$ 变换到该眼睛的坐标系 $R^\top(\mathbf x - \mathbf c)$，在这个坐标系里眼睛沿 $-Z$ 看，$X$ 向右、$Y$ 向上。两眼相距一个**瞳距**（interpupillary distance，IPD，平均约 63 mm）。于是正前方 1 m 处的一个点在两眼中的视线方向相差 3.6°，这个差异就是深度线索。

不要为了让两台相机“注视”某个物体而让它们相向内转。那样两个像平面不再平行，靠近角落的点在两眼之间会出现垂直偏移。如果头显的显示屏是倾斜安装的，运行时返回的位姿本身就已带旋转。返回什么就用什么。

### 3.2 由四个角得到投影矩阵

每只眼睛朝自己一侧看得比朝鼻子一侧更远，所以它的视锥体（frustum）不对称。运行时用四个从正前方量起的带符号角来描述它；向左和向下为负。记它们的正切为 $l, r, u, d$（左、右、上、下）。$Z<0$ 的点 $(X, Y, Z)$ 出现在**正切位置**（tangent position）$x = X/(-Z)$、$y = Y/(-Z)$。图像覆盖 $l \le x \le r$，而 NDC 在其上必须从 −1 到 1，因此

$$
x_{\text{ndc}} = \frac{2x-(r+l)}{r-l}.
$$

检验：$x=l$ 得 −1，$x=r$ 得 1。现在代入 $x = X/(-Z)$ 并乘以 $-Z$，即裁剪坐标 $w$：

$$
x_{\text{clip}} = (-Z)\,x_{\text{ndc}} = \frac{2}{r-l}\,X + \frac{r+l}{r-l}\,Z .
$$

这就是矩阵第一行的元素。第二行形式相同，只是换成 $u$ 和 $d$；深度行就是图形学第 02 篇中的那一行，近平面距离为 $n$，远平面距离为 $f$：

$$
P = \begin{bmatrix}
\frac{2}{r-l} & 0 & \frac{r+l}{r-l} & 0\\
0 & \frac{2}{u-d} & \frac{u+d}{u-d} & 0\\
0 & 0 & -\frac{f+n}{f-n} & -\frac{2fn}{f-n}\\
0 & 0 & -1 & 0
\end{bmatrix}.
$$

这是 OpenGL 和 WebGL 的形式，NDC 深度从 −1 到 1。对于 Vulkan，要把第二行中的 $u$ 和 $d$ 互换，因为它的 $y$ 轴向下；第三行使用 $-f/(f-n)$ 和 $-fn/(f-n)$，对应 0 到 1 的深度范围。

```python
import numpy as np

def projection(fov_deg, near=0.1, far=100.0):
    """4x4 matrix from signed angles (left, right, up, down); view along -z."""
    l, r, u, d = np.tan(np.radians(fov_deg))
    a, b = -(far + near) / (far - near), -2 * far * near / (far - near)
    return np.array([[2 / (r - l), 0, (r + l) / (r - l), 0],
                     [0, 2 / (u - d), (u + d) / (u - d), 0],
                     [0, 0, a, b],
                     [0, 0, -1, 0]])

def to_ndc(P, p):
    q = P @ np.append(p, 1.0)
    return q[:3] / q[3]

FOV_L = (-50, 40, 45, -50)              # left eye in degrees (illustrative values)
l, r, u, d = np.tan(np.radians(FOV_L))
P = projection(FOV_L)
for name, p in (("upper left corner, 3 m", 3 * np.array([l, u, -1])),
                ("lower right corner, 3 m", 3 * np.array([r, d, -1])),
                ("straight ahead, near", [0, 0, -0.1]),
                ("straight ahead, far", [0, 0, -100.0])):
    print(f"{name:24s} NDC", np.round(to_ndc(P, p), 3) + 0.0)
```

```text
upper left corner, 3 m   NDC [-1.     1.     0.935]
lower right corner, 3 m  NDC [ 1.    -1.     0.935]
straight ahead, near     NDC [ 0.174  0.087 -1.   ]
straight ahead, far      NDC [0.174 0.087 1.   ]
```

各个角点落在应落的位置。而正前方的光线并不落在图像中央，而是落在 (0.174, 0.087)；下图显示两眼都是如此。一个常见错误是用总视场角构造对称矩阵。以上面的数值，这样做会把左眼图像向一侧移动 146 像素即 10°，把右眼图像向另一侧移动同样的量，双眼无法将两者融合。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-stereo-frusta.svg" localized="true" caption="上：从上方看左眼（红）和右眼（蓝）的视锥体，外侧角 50°，内侧角 40°。虚线表示的正前方光线并不穿过各像平面的中心，而是从旁边穿过。下：NDC 中的两幅图像，用代码中的矩阵计算。正前方方向（+）朝相反的两侧偏离中心。位于两眼之间轴线上的橙色点，随距离从 0.25 m 增大到 2 m 而逐渐靠近正前方线。" %}

### 3.3 为两只眼睛只画一次：多视图

两只眼睛使像素翻倍，但其余开销不必翻倍。简单做法是把每个绘制调用（draw call）录制两遍，每眼一遍。使用**多视图**（multiview）时，渲染通道写入两个数组层。每个绘制调用只录制一次，由 GPU 为两个视图各执行一遍。顶点着色器用视图索引选取自己的矩阵：

```glsl
#version 450
#extension GL_EXT_multiview : require
layout(set = 0, binding = 0) uniform Eyes { mat4 viewProj[2]; };
layout(push_constant) uniform Object { mat4 model; };
layout(location = 0) in vec3 position;
void main() { gl_Position = viewProj[gl_ViewIndex] * model * vec4(position, 1.0); }
```

多视图从 1.1 版起就是 Vulkan 的一部分，OpenGL ES 则以扩展形式提供。它节省的是 CPU 时间：命令录制、状态切换和剔除都只做一次，剔除使用一个同时包含两只眼睛的视锥体。如果录制每个视图需要 3 ms，两个通道在 11.1 ms 的帧里要花 6 ms，多视图只花 3 ms。它不节省任何像素着色，因为两幅图像仍要完整着色。

## 4. 透镜

### 4.1 图像为什么会弯

显示屏离眼睛只有几厘米，太近而无法对焦。透镜把它变成远处的一个虚像。如果显示屏位于焦距为 $f_L$ 的理想透镜的焦平面上，高度为 $h$ 的显示点看起来位于正切 $h/f_L$ 处。我们就用这个比值作为显示屏的坐标，即 $\mathbf p$ 是显示屏上的位置除以 $f_L$。真实透镜会偏离理想情况。下图用斯涅尔定律（Snell's law）对一个简单的亚克力透镜做光线追踪。以 40° 离开眼睛的光线本应打到距中心 41.1 mm 处的显示屏上，实际却到达 35.0 mm 处。反过来说，35.0 mm 处的显示点看起来比应有的位置更靠外，而且这个误差随到中心的距离增大。正方形网格于是看起来像枕形。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-lens-rays.svg" localized="true" caption="一个经过光线追踪的透镜（平面朝向眼睛，焦距 49 mm，厚 10 mm，距瞳孔 7 mm）。上：10° 到 40° 的光线及其到达显示屏的位置；灰色刻度标出理想透镜会把它们送到哪里，箭头表示两者之差。左下：看到的正切比显示位置增长得快；多项式 $D$（点）与追踪所得曲线吻合。右下：与绿光相比，蓝光看起来更靠外，红光更靠内。" %}

常用模型是带两个系数 $k\_1$ 和 $k\_2$ 的径向多项式。显示点 $\mathbf p$ 出现在正切位置

$$
\mathbf s = D(\mathbf p) = \mathbf p\,\bigl(1 + k_1\lVert\mathbf p\rVert^2 + k_2\lVert\mathbf p\rVert^4\bigr).
$$

对上述追踪的透镜，取 $k\_1=0.22$、$k\_2=0.24$，在 50° 以内拟合误差低于 0.006。例如：$\lVert\mathbf p\rVert = 0.8$ 时得 $0.8\,(1 + 0.22\cdot0.64 + 0.24\cdot0.41) = 0.99$。画在 38.7° 处的点，看起来位于 44.7°。

### 4.2 预畸变：朝反方向弯

要让某个东西出现在 $\mathbf s$ 处，就把它画在 $D^{-1}(\mathbf s)$ 处。这种**预畸变**（pre-warp）把图像挤压成桶形，透镜再把它拉直，如下图所示。$D^{-1}$ 没有简单的公式，但改变的只是半径，所以对一个数做几步牛顿法就能求出。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-lens-prewarp.svg" localized="true" caption="左：显示屏上的内容。右：眼睛透过 $k\_1=0.22$、$k\_2=0.24$ 的透镜看到的内容。不做校正时（上），正方形网格变成枕形。加上预畸变后（下），显示屏上的桶形网格看起来是方正的。" %}

这一步不由应用完成。应用画的是普通的透视图像，由合成器把它弯曲，做法有两种。一种是对每个显示像素 $\mathbf p$，在 $D(\mathbf p)$ 处读取眼缓冲。另一种是绘制**畸变网格**（distortion mesh），即顶点上存有 $D$ 的三角形网格，中间部分由 GPU 插值。这个网格需要多细？

```python
K1, K2 = 0.22, 0.24

def lens(p):
    """Display position -> tangent position at which the eye sees it."""
    r2 = np.sum(p**2, axis=-1, keepdims=True)
    return p * (1 + K1 * r2 + K2 * r2**2)

def prewarp(s, steps=8):
    """Inverse of lens(): Newton's method on the radius."""
    goal = np.linalg.norm(s, axis=-1, keepdims=True)
    a = goal
    for _ in range(steps):
        error = a * (1 + K1 * a**2 + K2 * a**4) - goal
        a = a - error / (1 + 3 * K1 * a**2 + 5 * K2 * a**4)
    return s * a / np.maximum(goal, 1e-12)

def mesh_lookup(p, n, lo, hi):
    """lens() from an n x n vertex grid, interpolated in triangles as on a GPU."""
    cell = (hi - lo) / (n - 1)
    q = (p - lo) / cell
    i = np.clip(np.floor(q).astype(int), 0, n - 2)
    a, b = np.moveaxis(q - i, -1, 0)[..., None]
    v = lambda di, dj: lens(lo + (i + [di, dj]) * cell)  # exact value at a vertex
    lower = v(0, 0) + a * (v(1, 0) - v(0, 0)) + b * (v(0, 1) - v(0, 0))
    upper = v(1, 1) + (1 - a) * (v(0, 1) - v(1, 1)) + (1 - b) * (v(1, 0) - v(1, 1))
    return np.where(a + b < 1, lower, upper)

def angle_deg(a, b):
    """Angle between the directions of two tangent positions."""
    a, b = (np.concatenate([q, np.ones_like(q[..., :1])], axis=-1) for q in (a, b))
    c = np.sum(a * b, -1) / np.linalg.norm(a, axis=-1) / np.linalg.norm(b, axis=-1)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))

s = np.stack(np.meshgrid(np.linspace(l, r, 41), np.linspace(d, u, 41)), axis=-1)
print("lens(prewarp(s)) equals s:", np.allclose(lens(prewarp(s)), s, atol=1e-12))
lo = prewarp(np.array([[l, 0], [0, d]])).sum(axis=0)     # display area: lower left
hi = prewarp(np.array([[r, 0], [0, u]])).sum(axis=0)     # and upper right corner
p = lo + (hi - lo) * np.stack(np.meshgrid(*[np.linspace(0, 1, 500)] * 2), axis=-1)
for n in (9, 17, 33, 65):
    err = angle_deg(mesh_lookup(p, n, lo, hi), lens(p)).max()
    print(f"{n:2d} x {n:2d} vertices: largest error {err * 25:5.2f} "
          "display pixels at 25 PPD")
```

```text
lens(prewarp(s)) equals s: True
 9 x  9 vertices: largest error 29.70 display pixels at 25 PPD
17 x 17 vertices: largest error  7.46 display pixels at 25 PPD
33 x 33 vertices: largest error  1.86 display pixels at 25 PPD
65 x 65 vertices: largest error  0.47 display pixels at 25 PPD
```

网格单元边长减半，误差降为四分之一，这正是对光滑函数做线性插值时应有的表现。开源的 [Cardboard SDK](https://github.com/googlevr/cardboard) 使用 40 × 40 个顶点。真实透镜还带来一个问题：瞳孔移动时畸变会改变。有了眼动追踪，校正就可以跟随瞳孔（[Guan et al., 2022](https://doi.org/10.1145/3528233.3530699)；[Tovar et al., 2024](https://doi.org/10.1145/3687929)）。

### 4.3 每种颜色一套预畸变

折射率依赖于波长，所以透镜对蓝光的弯折比红光更大。在追踪的透镜中，45° 处看到的红色比绿色向中心靠近 0.6%，蓝色比绿色向外偏 0.7%。两者间距为 23 角分，在 25 PPD 下是 9.5 个显示像素：这是清晰可见的彩边。校正方法是每个颜色通道用一个函数 $D\_c(\mathbf p) = \gamma\_c D(\mathbf p)$，这里红色取 $\gamma=0.994$，绿色取 1，蓝色取 1.007。于是每个显示像素在眼缓冲中三个略有不同的位置分别读取红、绿、蓝值。在下面的小部件中，你可以手动匹配这两种校正；它的强畸变透镜把色偏夸大到 1%。

{% include widget.liquid name="graphics-engine-xr-lens-distortion" height="620" caption="选一个透镜，用滑块设定它的预畸变。图 1：透过透镜看到的直网格。图 2：显示屏上经预畸变的网格。图 3：透过透镜看图 2。只有当 $k\_1$ 和 $k\_2$ 与透镜匹配时，图 3 的线条才是直的。只有当色差系数（红、蓝两色的 $\gamma$ 与 1 之差）也匹配时，彩边才会消失。" %}

### 4.4 眼缓冲应该有多少像素？

眼缓冲中每单位正切对应的像素数处处相同：宽度为 $W$ 像素时，$f\_e = W/(r-l)$。在与光轴成 $e$ 角处，向外转一度覆盖 $(\pi/180)/\cos^2 e$ 个正切单位，因此缓冲在该方向上的密度为

$$
\mathrm{PPD}(e) = \frac{\pi}{180}\,\frac{f_e}{\cos^2 e}.
$$

取 $W=1680$ 和本例的 FOV，中心为 14.4 PPD，50° 处为 34.9 PPD。面板在中心是 25 PPD，而且透过这个透镜看，几乎处处如此，因为透镜拉伸了外围像素。下图比较两者。缓冲在用户看得最多的地方最稀疏，在边缘却超出了面板所能显示的量。要在中心与面板匹配，渲染比例需取 1.73，像素数变为三倍。第 6 节给出更好的办法。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-pixel-density.svg" localized="true" caption="示例透镜与 FOV 下，从光轴到边缘的每度像素数，面板为 25 PPD。在正切空间中均匀的眼缓冲（紫色）在中心像素太少（橙色区域），在 42° 以外则超过显示屏所能呈现的量（蓝色区域）。渲染比例 1.2（虚线）使曲线上移，但不改变它的形状。" %}

## 5. 延迟与重投影

### 5.1 尽可能晚地使用最新位姿

三维视觉第 10 篇讲了运行时如何预测头部位姿，以及误差随预测时长增长得有多快。这个时长可以在两处缩短。

**延迟锁存**（late latching）。CPU 录制绘制调用，但着色器从一个缓冲区读取视图矩阵，CPU 在 GPU 开始工作之前的一刻用更新的位姿覆写该缓冲区。这样最多可去掉一帧的延迟（[Meta 的 Unity 指南](https://developers.meta.com/vr/documentation/unity/enable-late-latching/)）。此时绘制用的位姿与模拟用的不同，所以剔除时要用略宽一点的视锥体。

**时间扭曲**（timewarp）。帧画完之后，合成器按照显示更新前一刻测得的位姿对它重新采样。

### 5.2 时间扭曲旋转的是查找方向

设 $R\_{\text{render}}$ 和 $R\_{\text{display}}$ 是这两个时刻的眼睛朝向；两者都把方向从眼坐标系映射到房间坐标系。显示像素 $\mathbf p$ 在当前眼坐标系中沿方向 $\mathbf d = (D(\mathbf p), -1)$ 被看到。它在房间中是 $R\_{\text{display}}\,\mathbf d$，在已完成图像的眼坐标系中是

$$
\mathbf d' = R_{\text{render}}^\top R_{\text{display}}\,\mathbf d .
$$

因此该像素必须显示已完成图像在正切位置 $(d'\_x,\, d'\_y)/(-d'\_z)$ 处的内容。如果眼睛只做旋转，这在任何深度上都是精确的，因为眼睛接收到的仍是同一批光线。透镜校正与时间扭曲合在一起，每个像素、每种颜色只需一次纹理查找。以正切为单位时，这个变换就是旋转矩阵本身；以像素为单位时，它是[三维视觉第 10 篇第 3.4 节]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})中的单应 $K R K^{-1}$，其中 $K$ 把正切换算成像素；这里它是从新图像指回旧图像。下面的代码对一个远处图案的测试图像做扭曲，不含透镜：

```python
def rot_y(deg):                         # positive angles turn the view to the left
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def rays(w, h):
    """Directions (x, y, -1) of the pixel centres of the left eye, row 0 on top."""
    x = l + (np.arange(w) + 0.5) / w * (r - l)
    y = u + (np.arange(h) + 0.5) / h * (d - u)
    x, y = np.meshgrid(x, y)
    return np.stack([x, y, -np.ones_like(x)], axis=-1)

def sky(q):
    """Brightness of a distant pattern; depends on the direction only."""
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    return 0.5 + 0.25 * np.sin(25 * q[..., 0]) + 0.25 * np.sin(25 * q[..., 1])

def timewarp(img, R_render, R_display):
    h, w = img.shape
    # directions in the old eye frame, then pixel positions in the old image
    q = rays(w, h) @ (R_render.T @ R_display).T
    x = (q[..., 0] / -q[..., 2] - l) / (r - l) * w - 0.5
    y = (q[..., 1] / -q[..., 2] - u) / (d - u) * h - 0.5
    inside = (x > -0.5) & (x < w - 0.5) & (y > -0.5) & (y < h - 0.5)
    # bilinear filter
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    a, b = x - i, y - j
    top = (1 - a) * img[j, i] + a * img[j, i + 1]
    bottom = (1 - a) * img[j + 1, i] + a * img[j + 1, i + 1]
    return np.where(inside, (1 - b) * top + b * bottom, 0.0), inside

W, H = 420, 440                         # a quarter of the eye buffer per axis
old = sky(rays(W, H))                   # drawn with R_render = identity
for right in (0.2, 1, 5):
    R = rot_y(-right)
    truth = sky(rays(W, H) @ R.T)
    new, inside = timewarp(old, np.eye(3), R)
    stale, warped = np.abs(old - truth).mean(), np.abs(new - truth)[inside].mean()
    print(f"{right:3g} deg to the right: mean error {stale:.4f} without warp, "
          f"{warped:.4f} with warp, {100 * (1 - inside.mean()):.1f}% black")
```

```text
0.2 deg to the right: mean error 0.0107 without warp, 0.0001 with warp, 0.3% black
  1 deg to the right: mean error 0.0535 without warp, 0.0001 with warp, 1.7% black
  5 deg to the right: mean error 0.2367 without warp, 0.0001 with warp, 8.1% black
```

扭曲把误差消除到只剩插值噪声，但新视图还需要一些从未画过的方向。它们在边缘处保持黑色（下图左上）。典型的校正量很小：0.2° 的预测误差是 5 个显示像素，在 100°/s 的转头中 90 Hz 下丢一帧是 1.1°。应用可以画更宽的 FOV 作为余量（**保护带**，guard band），但每一侧多 5° 要多花 43% 的像素。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-reprojection.svg" localized="true" caption="重投影无法知道的东西。左上：向右转 5° 之后，已画好的图像（紫色）不再覆盖整个视图（深色边框）；未覆盖的条带是黑色的。虚线框是每一侧 5° 的余量。右上：眼睛移动 $b$ 后，墙上原先被近处物体挡住的一部分露了出来。下：这个空洞的宽度，以 25 PPD 下的显示像素计；线来自公式，点是对一行像素按其深度做扭曲后数出来的。" %}

### 5.3 平移需要深度

纯旋转很少见：脖子位于眼睛后方，所以每次转头也会带动眼睛移动。如果一只眼睛横向移动 $b$，深度 $z$ 处的点偏移 $b/z$ 个正切单位，任何旋转都无法复现这一点。$b=1$ cm（头以 0.5 m/s 移动 20 ms）、$z=0.6$ m 时，误差为 24 个显示像素。**位置重投影**（positional reprojection）读取深度缓冲，让每个像素按各自的量移动。在 OpenXR 中，应用把深度缓冲附加到主层上（`XR_KHR_composition_layer_depth`），运行时可以使用它。

深度并不能解决一切。在位于深度 $z\_2$ 的墙前、深度 $z\_1$ 处物体的边缘，物体偏移 $b/z\_1$，墙偏移 $b/z\_2$。两者之间会张开一个空洞，宽度为

$$
g = b\left(\frac{1}{z_1}-\frac{1}{z_2}\right)
$$

其中什么都没有画过（**去遮挡**，disocclusion）。取 $z\_1=0.6$ m、$z\_2=3$ m、$b=1$ cm，得 $g = 0.0133$，即 19 个显示像素（上图右上和下部）。常用的补救办法是把背景拉伸或模糊到空洞里。玻璃、烟雾和反射把多个深度混在一个像素中，没有哪个单一偏移量对它们是正确的。

{% include widget.liquid name="graphics-engine-xr-timewarp" height="640" caption="拖动画面来转头，用滑块向侧面移动。比较原样显示的帧、仅旋转的扭曲和带深度的扭曲：黑色表示从未画过的方向，品红色表示空洞。实时模式中头部自动运动，延迟滑块设定帧龄；不做位姿预测。" %}

### 5.4 空间扭曲：隔帧由外推生成

时间扭曲校正头部的运动，但不校正物体的运动。**空间扭曲**（spacewarp），也叫运动平滑（motion smoothing），补上了后者。应用以刷新率的一半绘制。每一帧它还写出深度和逐像素的**运动矢量**（motion vector），即相对上一个绘制帧的位移；两者用低分辨率就够了。合成器用它们把像素向前推，得到中间那一帧。设 $T$ 是相邻绘制帧的时间间隔，$x(t)$ 是某点的位置。中间帧需要 $x(t+T/2)$，外推公式为

$$
x\bigl(t+\tfrac T2\bigr) \approx x(t) + \tfrac12\bigl[x(t)-x(t-T)\bigr].
$$

用速度 $v$、加速度 $a$ 做泰勒展开即可得到误差。真实位置是 $x + vT/2 + aT^2/8$。上一帧位于 $x - vT + aT^2/2$，所以估计值为 $x + vT/2 - aT^2/4$。两者之差为

$$
\tfrac18 aT^2 + \tfrac14 aT^2 = \tfrac38\,aT^2 .
$$

在两个绘制帧之间做插值，误差只有它的三分之一，即 $aT^2/8$，但必须等较晚的那一帧，因而至少增加 $T/2$ 的延迟。PC 上的帧生成接受这一点（[图形引擎第 06 篇第 2 节]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})）；头显则不能。

例：一只手以每秒一次的频率做 ±15 cm 的摆动，速度可达 0.94 m/s，加速度可达 5.9 m/s²。在 72 Hz 显示屏上每秒绘制 36 帧时，$T=27.8$ ms。在中间时刻，重复旧帧显示的手最多偏差 13.1 mm，外推最多偏差 1.7 mm。从 0.5 m 处看，分别是 37 和 5 个显示像素。下图展示运动轨迹与误差。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-spacewarp.svg" localized="true" caption="上：一只运动的手，以每秒 36 帧绘制（黑色）。在中间的刷新时刻，显示屏呈现旧位置（红色）或外推位置（紫色），后者紧贴真实曲线。下：中间帧的最大误差。外推或插值时，它随帧率的平方下降；重复旧帧时只随帧率线性下降。" %}

在[首批测试](https://developers.meta.com/vr/blog/introducing-application-spacewarp/)中，Meta 的 Application SpaceWarp 为应用多留出了最多 70% 的计算时间。OpenXR 自 2025 年 2 月起提供跨厂商扩展 `XR_EXT_frame_synthesis`，Meta 较早的 `XR_FB_space_warp` 已于 2026 年 3 月被标记为弃用（[SDK 更新日志](https://github.com/KhronosGroup/OpenXR-SDK-Source/blob/main/CHANGELOG.SDK.md)）。这种方法带来两个弱点：运动物体身后会张开空洞；透明表面需要两个运动矢量，而一个像素只存一个（[Meta 指南](https://developers.meta.com/vr/documentation/native/android/os-app-spacewarp/)）。Meta 面向 PC 的第一版拿不到应用提供的矢量，只能从图像本身估计运动，因此重复图案和亮度突变也会误导它（[博客](https://developers.meta.com/vr/blog/asynchronous-spacewarp/)）。[ExtraNet](https://doi.org/10.1145/3478513.3480531) 和 [GFFE](https://doi.org/10.1145/3687923) 等学习式外推方法则着力处理空洞和着色。

## 6. 注视点渲染

### 6.1 眼睛能用上多少像素

我们只在**中央凹**（fovea）内看得清晰，即注视方向周围几度的范围。注视方向与被观察方向之间的夹角是**偏心率**（eccentricity）$e$。眼睛能分辨的最小图案用它的周期来描述，即一条亮线加一条暗线的宽度，单位为度。线性模型与实验吻合良好：

$$
\omega(e) = \omega_0 + m\,e .
$$

典型取值为：中央凹处 $\omega\_0 = (1/48)^\circ$（[Krajancich et al., 2023](https://doi.org/10.1145/3592406)），$m$ 在 0.022 到 0.0275 之间（[Guenter et al., 2012](https://doi.org/10.1145/2366145.2366183)）。一个周期需要两个像素，所以眼睛最多能用上每度 $2/\omega(e)$ 个像素。在 $e=20^\circ$ 处周期为 $\omega=0.46^\circ$，4.3 PPD 就够了。密度为 $\rho$（单位 PPD）的显示屏只有在以下范围内才是瓶颈：

$$
e^* = \frac{2/\rho - \omega_0}{m},
$$

对 $\rho=25$ 的 Quest 3，它是 2.7°；对 37 PPD 的 Meta VR Glasses，它是 1.5°（[Compare devices](https://developers.meta.com/vr/essentials/compare-devices/)；下图上部）。更靠外的所有地方，像素都多于眼睛能用的量。这条直线偏保守：约 8° 以外，实际视锐度下降得更快（[Jabbireddy et al., 2022](https://arxiv.org/abs/2205.04529)）。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-acuity.svg" localized="true" caption="上：眼睛能用上的每度像素数，$m$ 从 0.022（线）到 0.0275（色带下缘），以及两款头显的密度。下：一个 25 PPD 眼缓冲各部分选用的着色率，注视点（红十字）周围留 5° 余量。图像 93% 的区域中，一个 4×4 像素的单元共用一次着色器调用。" %}

### 6.2 节省量积分

有多少眼缓冲像素可以共用一个样本？设 $\rho$ 是缓冲中心处的密度，注视方向指向正前方。缓冲在每单位正切上有 $180\rho/\pi$ 个像素。正切平面上角度 $e$ 处的小面积 $dx\,dy$ 覆盖的立体角为 $\cos^3 e\;dx\,dy$：它的距离增大为 $1/\cos e$ 倍（按平方计入），并且倾斜了 $e$ 角。眼睛在每个边长为 $\omega/2$ 的正方形内需要一个样本。因此每个样本对应的像素数是

$$
A(e) = \Bigl(\frac{\rho\,\omega(e)}{2}\Bigr)^2\frac{1}{\cos^3 e}.
$$

对 $e=20^\circ$、$\rho=25$ 做检验：每个样本 $(25\cdot0.461/2)^2/0.83 = 40$ 个像素。当 $A<1$ 时缓冲太粗，每个像素都要着色。着色工作量按如下因子下降：

$$
G = \frac{\iint dx\,dy}{\iint dx\,dy\,/\max(1, A)} .
$$

两项修正让它更贴近实际。硬件只提供少数几种着色率，这里是每次着色器调用覆盖 1、2、4、8 或 16 个像素。另外，注视方向永远无法精确知道，所以我们在余量 $\delta$ 范围内保持全质量，做法是把 $e$ 换成 $\max(0, e-\delta)$。

```python
W0, SLOPE = 1 / 48, 1.32 / 60           # degrees per period, and growth per degree

def pixels_per_sample(x, y, rho, margin):
    c = 1 / np.sqrt(1 + x**2 + y**2)    # cos(e)
    e = np.maximum(np.degrees(np.arccos(c)) - margin, 0)
    return (rho * (W0 + SLOPE * e) / 2) ** 2 / c**3

n = 1000
t = (np.arange(n) + 0.5) / n
x, y = np.meshgrid(l + t * (r - l), d + t * (u - d))
for rho in (14.4, 25):
    full = (rho * 180 / np.pi) ** 2 * (r - l) * (u - d) / 1e6    # Mpx per eye
    for margin in (0, 10, 20):
        A = pixels_per_sample(x, y, rho, margin)
        ideal = 1 / np.mean(1 / np.maximum(A, 1))
        rate = 2 ** np.clip(np.floor(np.log2(A)), 0, 4)          # 1, 2, 4, 8 or 16
        G = 1 / np.mean(1 / rate)
        print(f"{rho:4.1f} PPD, margin {margin:2d} deg: ideal {ideal:4.1f}x, "
              f"with hardware rates {G:4.1f}x, {full:.2f} -> {full / G:.2f} Mpx")
```

```text
14.4 PPD, margin  0 deg: ideal 26.0x, with hardware rates 11.1x, 3.03 -> 0.27 Mpx
14.4 PPD, margin 10 deg: ideal  9.7x, with hardware rates  6.5x, 3.03 -> 0.47 Mpx
14.4 PPD, margin 20 deg: ideal  4.5x, with hardware rates  3.7x, 3.03 -> 0.81 Mpx
25.0 PPD, margin  0 deg: ideal 67.8x, with hardware rates 14.1x, 9.13 -> 0.65 Mpx
25.0 PPD, margin 10 deg: ideal 16.3x, with hardware rates  8.6x, 9.13 -> 1.06 Mpx
25.0 PPD, margin 20 deg: ideal  6.3x, with hardware rates  4.8x, 9.13 -> 1.91 Mpx
```

两点启示。第一，余量决定收益。**眼动追踪**注视点渲染只需很小的余量；**固定**注视点渲染不知道用户看哪里，必须考虑到用户不转头而向旁边看 20° 的情况。第二，注视点渲染换来的可以是画质而不只是时间：一个在中心与面板匹配（25 PPD）、留 10° 余量的缓冲，每眼只需 1.06 Mpx 的着色。不做注视点渲染的 Quest 3 默认缓冲约需 3 Mpx，而中心只有 14.4 PPD。

这些因子只计着色器调用次数。如果像素着色占 GPU 时间的比例为 $\phi$，整帧的加速比是 $1/(1-\phi+\phi/G)$。取 $\phi=0.6$、$G=8.6$ 时为 2.1，且永远不会超过 2.5（下图右）。Meta 报告说，在像素开销大的应用中，它的固定注视点渲染最多能让帧率提高 25%（[Foveated rendering](https://developers.meta.com/vr/essentials/fixed-foveated-rendering/)）。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-foveation-savings.svg" localized="true" caption="左：两种中心密度下，着色器调用的缩减倍数 $G$ 随注视点周围余量的增大而迅速下降。右：像素着色占比 $\phi$ 不同时整个 GPU 帧的加速比。当像素工作占 60% 时，缩减倍数超过约 8 之后几乎不再带来收益。" %}

### 6.3 硬件支持

- **可变速率着色**（variable-rate shading，`VK_KHR_fragment_shading_rate`）：一次着色器调用覆盖 1×1 到 4×4 个像素，可按绘制调用、按图元或按屏幕区域选择。边缘保持锐利，因为覆盖和深度仍逐像素计算。
- **片元密度图**（fragment density map，`VK_EXT_fragment_density_map`）：用一张小图给出每个区域所需的密度，分块 GPU 以较低分辨率绘制整个图块。这样还能节省内存流量。
- **四视图**（quad views）：应用绘制四幅图像，每只眼睛一幅宽而粗的图和一幅小而清晰的内嵌图。OpenXR 规范以 Varjo Aero 为例：每眼 3.5 Mpx，而非 14.75 Mpx。代价是几何要处理四个视图，而不是两个。

粗着色需要仔细滤波。周边视觉看不清多少细节，却能察觉闪烁和对比度损失（[Patney et al., 2016](https://doi.org/10.1145/2980179.2980246)）。

### 6.4 注视数据必须新鲜

眼睛以快速的**扫视**（saccade）从一点跳到另一点。如果清晰区域到得晚，用户会在新的注视点看到模糊。在 [Albert et al. (2017)](https://doi.org/10.1145/3127589) 的研究中，额外增加 20-40 ms 眼动追踪延迟几乎无害，而 80-150 ms 则明显降低了可接受的注视点渲染强度；作者认为总延迟 50-70 ms 是可以容忍的。Meta 在 Quest Pro 的一个测试应用中测得端到端延迟为 46-57 ms（[博客](https://developers.meta.com/vr/blog/save-gpu-with-eye-tracked-foveated-rendering/)）。它的[产品表](https://developers.meta.com/vr/essentials/compare-devices/)显示 Meta VR Glasses 有眼动追踪，而 Quest 3 和 3S 没有，所以后两者的注视点渲染只能是固定式的。[主页上的注视点渲染演示]({{ '/' | relative_url }}#lab)以光标充当注视点来展示这一原理。

## 7. 移动端分块 GPU 的帧预算

### 7.1 数一数字节

**分块式**（tiled）GPU 先运行顶点着色器，把三角形分拣到屏幕图块中（**分箱**，binning）。然后在片上存储器中逐块绘制，并把每个完成的图块写到主存。读主存比读图块存储器慢约十倍（[Meta 指南](https://developers.meta.com/vr/documentation/native/android/gpu-impaired-algorithms/)），而且每次传输都耗电。因此要盯住的预算是每个像素跨越芯片边界的字节数。两只眼睛共有 $2\cdot1680\cdot1760 = 5.91$ Mpx。下面是四种渲染器，下图也画出了它们：

- **带 4×MSAA 的前向渲染**（forward rendering；MSAA 即多重采样抗锯齿，每像素四个颜色和深度样本）。样本留在片上，只写出平均后的颜色（4 字节）：每帧 23.7 MB，90 Hz 下为 2.1 GB/s。
- **其上再加一个 HDR 后处理通道。** 写出 8 字节的高动态范围（HDR）颜色，再读回来，写出 4 字节结果：流量是五倍。
- **MSAA 样本存出后在后续通道中求平均。** 写出四个 4 字节样本，再读回来，写出 4 字节结果：流量是九倍。
- **带后处理通道的延迟着色**（deferred shading，[图形学第 11 篇第 1 节]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})）。20 字节的 G-buffer 和 8 字节的 HDR 图像各写一次、读一次，外加 4 字节结果：每帧 355 MB，即 32 GB/s。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-tiled-budget.svg" localized="true" caption="渲染器为 Quest 3 两个眼缓冲（渲染比例 1.0）产生的主存流量，共四种渲染器。差异仅来自哪些数据离开图块存储器又被读回；着色量未计入。" %}

### 7.2 应避免什么

- **全屏后处理通道**，如泛光（bloom）、景深或屏幕空间反射。它们消耗带宽，而且在 Quest 上，注视点渲染和 MSAA 只有在应用直接画到交换链图像时才起作用（同一指南）。色调映射应放在材质着色器末尾，或放在留在图块内的子通道（subpass）中完成。
- **时间性抗锯齿。** 它增加一个后处理通道和每眼一张历史图像。它的模糊和重影（[图形学第 11 篇第 6 节]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})）会被透镜放大，而且头部从不静止。[Meta 推荐](https://developers.meta.com/vr/documentation/native/android/gpu-improved-algorithms/) 4×MSAA，它在分块 GPU 上很便宜。
- **过度绘制**（overdraw）。每一层透明物体都要把像素再着色一遍。不透明物体按从前到后绘制，烟雾和植被要控制得小一些。
- **顶点过多。** 顶点着色器每帧至少运行两次：分箱时一次，之后三角形触及的每个图块还要再运行一次。

### 7.3 动态分辨率

负载随场景变化，刷新率却不变。所以要调整渲染比例 $\sigma$。设 $t\_{\text{gpu}}$ 为实测 GPU 时间，$t\_{\text{fix}}$ 为其中与分辨率无关的部分，$B$ 为预算。像素工作量按 $\sigma^2$ 增长，因此

$$
\sigma_{\text{new}} = \sigma\,\sqrt{\frac{B - t_{\text{fix}}}{t_{\text{gpu}} - t_{\text{fix}}}} .
$$

例：在 11.1 ms 中留 2 ms 给合成器，则 $B=9.1$ ms。$\sigma=1$ 时 GPU 需要 10.4 ms，其中 3.2 ms 是固定的。于是 $\sigma\_{\text{new}} = \sqrt{5.9/7.2} = 0.905$，缓冲约为 1520 × 1590，像素减少 18%。要限制每帧的变化幅度，因为测量值已经滞后了几帧。无需重新分配任何资源：应用只画到交换链图像的一部分，并提交这个矩形（第 2.1 节中的 `subImage`）。WebXR 通过 `recommendedViewportScale` 给出建议值。

## 8. 混合现实：透视与遮挡

在视频透视（passthrough）模式下，运行时在应用的层后面显示房间的相机图像。OpenXR 为此提供混合模式 `XR_ENVIRONMENT_BLEND_MODE_ALPHA_BLEND`，若运行时支持，就用它替换第 2.1 节循环中的 `OPAQUE`。应用在应当露出房间的地方保留不透明度 $\alpha=0$，合成器以权重 $1-\alpha$ 叠加相机图像。应用还必须让虚拟物体被真实物体遮挡。它把每个片元的深度 $z$ 与传感器测得的深度 $z\_{\text{room}}$ 比较，并把颜色和不透明度乘以 $\operatorname{clamp}\bigl((z\_{\text{room}} - z)/\varepsilon + \tfrac12,\,0,\,1\bigr)$。几厘米的过渡宽度 $\varepsilon$ 能掩盖粗糙房间深度的噪声。这个深度从哪里来、它的误差为何看得见，是[三维视觉第 10 篇第 5 节]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})的主题。

## 动手试试

1. 在透镜小部件中，找出使图 3 变直的预畸变。然后只改色差系数，观察放大显示的网格点。
2. 在时间扭曲小部件中，先只转头，再只向侧面移动。哪种扭曲在哪种情况下失效，空洞出现在哪里？
3. 在头显上打开 [WebXR 示例](https://immersive-web.github.io/webxr-samples/)，打印 `view.projectionMatrix` 的四个元素 $P\_{00}, P\_{02}, P\_{11}, P\_{12}$，并据此算出每只眼睛的各个 FOV 角。该数组按列存储，所以它们是第 0、8、5、9 号元素。

## 代表性论文

| 论文 | 发表于 | 年份 | 链接 | 意义 |
| --- | --- | --- | --- | --- |
| Mark, McMillan & Bishop, Post-Rendering 3D Warping | I3D | 1997 | [doi](https://doi.org/10.1145/253284.253292) | 用深度对已完成的帧做扭曲，并研究如何填补空洞 |
| van Waveren, The Asynchronous Time Warp for Virtual Reality on Consumer Hardware | VRST | 2016 | [doi](https://doi.org/10.1145/2993369.2993375) | 合成器如何独立于应用、在每次刷新时做扭曲 |
| Pohl, Johnson & Bolkart, Improved Pre-Warping for Wide Angle, Head Mounted Displays | VRST | 2013 | [doi](https://doi.org/10.1145/2503713.2503752) | 改进预畸变中的滤波，使图像更清晰 |
| Toth, Nilsson & Akenine-Möller, Comparison of Projection Methods for Rendering Virtual Reality | HPG | 2016 | [doi](https://doi.org/10.2312/hpg.20161202) | 用若干个小投影避免第 4.4 节中浪费的像素 |
| Guan et al., Perceptual Requirements for Eye-Tracked Distortion Correction in VR | SIGGRAPH Conference Papers | 2022 | [doi](https://doi.org/10.1145/3528233.3530699) | 用户研究：依赖注视方向的镜头校正需要做到多好 |
| Guenter et al., Foveated 3D Graphics | ACM TOG (SIGGRAPH Asia) | 2012 | [doi](https://doi.org/10.1145/2366145.2366183) | 线性视锐度模型；在桌面显示器上快 5 到 6 倍（作者的结果） |
| Patney et al., Towards Foveated Rendering for Gaze-Tracked Virtual Reality | ACM TOG (SIGGRAPH Asia) | 2016 | [doi](https://doi.org/10.1145/2980179.2980246) | 周边区域稳定且保持对比度的滤波 |
| Albert et al., Latency Requirements for Foveated Rendering in Virtual Reality | ACM TAP | 2017 | [doi](https://doi.org/10.1145/3127589) | 用户能容忍多大的眼动追踪延迟 |
| Friston, Ritschel & Steed, Perceptual Rasterization for Head-Mounted Display Image Synthesis | ACM TOG (SIGGRAPH) | 2019 | [doi](https://doi.org/10.1145/3306346.3323033) | 一个光栅化通道画出带注视点、含镜头畸变、每个像素有各自显示时间的图像 |
| Kaplanyan et al., DeepFovea: Neural Reconstruction for Foveated Rendering and Video Compression Using Learned Statistics of Natural Videos | ACM TOG (SIGGRAPH Asia) | 2019 | [doi](https://doi.org/10.1145/3355089.3356557) | 用网络从少量样本重建周边区域 |
| Guo et al., ExtraNet: Real-Time Extrapolated Rendering for Low-Latency Temporal Supersampling | ACM TOG (SIGGRAPH Asia) | 2021 | [doi](https://doi.org/10.1145/3478513.3480531) | 学习式帧外推，并在空洞中生成新的着色 |
| Wu et al., GFFE: G-buffer Free Frame Extrapolation for Low-latency Real-time Rendering | ACM TOG (SIGGRAPH Asia) | 2024 | [doi](https://doi.org/10.1145/3687923), [arXiv](https://arxiv.org/abs/2406.18551) | 不需要新帧 G-buffer 的外推 |

## 学习资源

- S. M. LaValle 的 [*Virtual Reality*](https://lavalle.pl/vr/) 第 7 章，讲视觉渲染（有免费在线版）。
- 斯坦福大学 [EE267: Virtual Reality](https://web.stanford.edu/class/ee267/)：光学、立体显示与预畸变，学生还要自己组装一台头显。
- Khronos [OpenXR Tutorial](https://openxr-tutorial.com/)：从零开始逐章编写一个 OpenXR 应用。
- [WebXR 示例](https://immersive-web.github.io/webxr-samples/)：可在头显浏览器中运行的小页面。
- [Monado](https://monado.freedesktop.org/)：开源的 OpenXR 运行时；读完本文后可以去读它的合成器。

## 练习

1. 针对向下的 $y$ 轴和 0 到 1 的深度范围编写 `projection_vulkan`。左上角、近平面和远平面分别得到什么 NDC 位置？

   <details markdown="1"><summary>提示</summary>

   互换第二行中的 $u$ 和 $d$，并使用第 3.2 节给出的深度行。左上角应映射到 $(-1,-1)$，近平面映射到深度 0，远平面映射到深度 1。

   </details>

2. 头以 200°/s 转动，应用在 72 Hz 下丢了一帧。校正量有多大？视图中有多少会变黑？用余量把它藏起来要多花多少像素？

   <details markdown="1"><summary>提示</summary>

   角度是 $200/72 = 2.8^\circ$。用 `timewarp` 计算可知，向右转后左眼图像约 5% 变黑，向左转后约 7% 变黑，因为左眼视野向左侧伸得更远。至于代价，把四个角都加宽 2.8°，再比较 $(r-l)(u-d)$：像素约多 22%。

   </details>

3. 把 `lens`、第 4.3 节的颜色缩放系数和 `timewarp` 合并成一个计算最终显示图像的函数。每个显示像素需要几次纹理读取？

   <details markdown="1"><summary>提示</summary>

   对每个通道，从显示位置 $\mathbf p$ 出发，取 $\gamma\_c D(\mathbf p)$ 作为方向的前两个分量、−1 作为第三个分量，旋转后做除法。即每种颜色读一次，共三次。

   </details>

4. 用过去三帧拟合抛物线来改进第 5.4 节的外推。对摆动的手，误差有多大？运行时为什么可能仍偏好简单版本？

   <details markdown="1"><summary>提示</summary>

   $x(t)$、$x(t-T)$、$x(t-2T)$ 的权重是 $15/8$、$-10/8$ 和 $3/8$。最大误差从 1.71 mm 降到 0.25 mm。但位置中的独立噪声会被放大 2.3 倍而不是 1.6 倍，突然停止时过冲更大，而且空洞必须用更旧的帧来填补。

   </details>

本文是图形引擎系列目前的最后一篇。想了解头显循环的另一半，请继续阅读[三维视觉第 10 篇]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})。
