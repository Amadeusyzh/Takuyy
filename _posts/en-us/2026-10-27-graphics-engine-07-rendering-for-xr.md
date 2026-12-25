---
layout: post
title: "Rendering for XR: stereo views, lens distortion, reprojection and foveated rendering"
date: 2026-10-27 13:07:00+0900
description: "How an engine renders for a headset, as of December 2026: the OpenXR and WebXR frame loop, off-axis stereo projection from four field-of-view angles, lens pre-warp and colour correction, timewarp, positional reprojection and spacewarp, foveated rendering, and the frame budget of a mobile tiled GPU."
categories: graphics-engine
tags: [xr, vr, openxr, webxr, stereo-rendering, lens-distortion, timewarp, spacewarp, foveated-rendering, variable-rate-shading]
series: graphics-engine
series_order: 7
toc:
  sidebar: left
related_posts: false
---

## Why this matters

[Post 06]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }}) took the engine to its research frontier. This post returns to the classical engine for one more display: the headset. A headset changes what a renderer has to deliver. It needs two views per frame at a fixed refresh rate (72 to 120 Hz on Meta's Quest headsets), a lens bends every image, and a system process re-samples each finished frame for the newest head pose just before it is shown. [3D vision 10]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }}) covered the tracking side of this loop. This post is the rendering side: what the engine draws, what happens to the image afterwards, and where the GPU time goes. Product and API facts are as of December 2026.

## Prerequisites

- The perspective matrix, clip space and NDC ([graphics 01]({{ '/blog/2026/graphics-01-roadmap-and-math/' | relative_url }}), [graphics 02, section 3]({{ '/blog/2026/graphics-02-rasterization/' | relative_url }})).
- The frame loop and the frame budget ([graphics-engine 01, sections 2 and 3]({{ '/blog/2026/graphics-engine-01-anatomy-of-an-engine/' | relative_url }})); frames in flight and render passes ([graphics-engine 02]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})).
- Lens distortion ([3D vision 01, section 3]({{ '/blog/2026/3d-vision-01-image-formation-and-camera-models/' | relative_url }})); motion-to-photon latency and pose prediction ([3D vision 10, section 3]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})).
- Python with NumPy. Run the Python blocks in order in one session, because later blocks reuse earlier functions. The text block after each one shows what it prints.

## 1. What makes XR rendering different

A monitor that gets a late image keeps the old one a little longer, and few people notice. In a headset the image is fixed to the head, so an old image is wrong as soon as the head moves. Three constraints follow.

**Pixels per second.** Meta lists the Quest 3 panel at 2064 × 2208 pixels per eye, up to 120 Hz and 25 pixels per degree (**PPD**). The app draws each eye into its own image, the **eye buffer**. Its size is set by the **render scale**, a multiplier per axis: at 1.0 the Quest 3 buffer has 1680 × 1760 pixels, and about 1.2 matches the panel ([Compare devices](https://developers.meta.com/vr/essentials/compare-devices/), [Render scale](https://developers.meta.com/vr/essentials/render-scale/), October 2026). Count the pixels:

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

Already at its default resolution and 90 Hz, a standalone headset shades more pixels per second than a 4K game at 60 Hz. If the whole frame were pixel work, each pixel would have 1.88 ns, 4.3 times less than in a 1080p game at 60 Hz. The next figure shows both limits.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-pixel-budget.svg" localized="true" caption="Top: pixel rate of two monitor targets (gray) and of Quest 3 with both eyes (purple); in parentheses the time per pixel if the frame were pixel work only. Bottom: the time for a whole frame shrinks from 16.7 ms at 60 Hz to 8.3 ms at 120 Hz. Device numbers from Meta's documentation (October 2026)." %}

**Power.** According to Meta, mobile GPUs run at 3 to 6 W and desktop GPUs at around 300 W, and a mobile GPU has only 1 to 5 MB of on-chip memory ([Tiled rendering](https://developers.meta.com/vr/documentation/native/android/gpu-tiled/)). Section 7 shows what this means for a frame.

**Comfort.** Missed frames are seen as judder, a jerky motion. A vertical offset between the two images strains the eyes, and a wrong eye separation makes the world look too large or too small ([neural rendering 06, section 6]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})). So the renderer must hold the refresh rate, draw for the moment of display, and use the poses and projections of the system unchanged. One conflict remains that no renderer can remove: the eyes converge on the virtual distance of an object but focus at the fixed optical distance of the display (the **vergence-accommodation conflict**).

## 2. The XR frame loop

### 2.1 Wait, locate, draw, submit

An XR app never draws to the display. It talks to the **runtime**, the system software behind the OpenXR API. The app draws into a **swapchain**, a small set of images that the runtime owns, and hands them back. The **compositor** of the runtime, which runs independently of the app, turns them into what the panel shows. One frame looks like this in C++ (a sketch that compiles against the OpenXR headers). `simulate` and `draw_both_eyes` stand for your engine, `swap` holds the swapchain and its image size, and `room` is a coordinate system fixed in the room. Session setup, events and error checks are left out.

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

Three calls carry the idea ([OpenXR specification](https://registry.khronos.org/OpenXR/specs/1.1-khr/html/xrspec.html)):

- `xrWaitFrame` blocks until it is time to start a frame. It returns the **predicted display time**, the middle of the interval in which this frame will be visible.
- `xrLocateViews` returns one **view** per eye for that time: a pose and four field-of-view (FOV) angles. The runtime does the prediction.
- `xrEndFrame` submits **composition layers**. The main layer carries the pose and the FOV with which its images were drawn, and the compositor needs both to correct the images later (section 5).

Engines run this loop as a pipeline: the CPU already works on frame 2 while the GPU still draws frame 1, as in [graphics-engine 02, section 2]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }}).

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-frame-loop.svg" localized="true" caption="A simulated 90 Hz pipeline with the timing of 3D vision 10. Black dots: the app asks for the eye poses. Red dots: the compositor measures the pose again. Stars: the predicted display times. Frame 1 is drawn with a pose taken 23.6 ms before its light; the compositor corrects it with a pose taken 8.1 ms before. Frame 2 finishes after the compositor has started, so frame 1 is shown again and frame 2 comes one refresh later." %}

### 2.2 A late frame

In the figure, frame 2 is ready at 31.1 ms, but the compositor started at 28.6 ms. It takes frame 1 again and corrects it with the newest head pose. Meta calls this a stale frame. Frame 1 was drawn with a pose that is now 34.7 ms old, but the correction still uses a pose only 8.1 ms old, so the world stays in place when the head turns. What stops for one refresh is everything that moves *in* the scene. Several stale frames in a row are seen as judder. A frame that is ready too early is not free either: it waits, and its latency grows. The runtime balances both when it decides when `xrWaitFrame` returns ([Meta's FrameSync page](https://developers.meta.com/vr/essentials/framesync/)).

### 2.3 The same loop in a browser

[WebXR](https://www.w3.org/TR/webxr/) has the same structure. This is browser code; `makeRenderer` stands for your own WebGL 2 code:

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

The start of the callback plays the role of `xrWaitFrame`, and its end the role of `xrEndFrame`. The specification strongly recommends that you use `projectionMatrix` without changes.

### 2.4 Layers for text and video

A text panel inside the 3D scene is sampled twice: when it is drawn into the eye buffer, and when the compositor re-samples the eye buffer. Each step blurs it. A **quad layer** hands the texture of the panel directly to the compositor, with a pose and a size. It is sampled once, and it keeps the full refresh rate when the app misses frames ([Compositor layers](https://developers.meta.com/vr/essentials/compositor-layers/)). Use it for menus, subtitles and video.

## 3. Two views

### 3.1 Two cameras side by side

The runtime gives each eye a pose: a rotation $R$ and a position $\mathbf c$ in the room. The view matrix maps a room point $\mathbf x$ to the frame of this eye, $R^\top(\mathbf x - \mathbf c)$, in which the eye looks along $-Z$ with $X$ to the right and $Y$ up. The two eyes are one **interpupillary distance** (IPD, about 63 mm on average) apart. A point 1 m ahead is then seen in directions that differ by 3.6°, and this difference is the depth cue.

Do not turn the two cameras toward each other to make them "look at" an object. Their image planes would no longer be parallel, and points near the corners would get a vertical offset between the eyes. If the displays of a headset are tilted, the runtime already returns rotated poses. Use what it returns.

### 3.2 The projection matrix from four angles

Each eye sees further toward its own side than toward the nose, so its view frustum is not symmetric. The runtime describes it with four signed angles from the forward direction; left and down are negative. Call their tangents $l, r, u, d$ (left, right, up, down). A point $(X, Y, Z)$ with $Z<0$ is seen at the **tangent position** $x = X/(-Z)$, $y = Y/(-Z)$. The image covers $l \le x \le r$, and NDC must run from −1 to 1 over it, so

$$
x_{\text{ndc}} = \frac{2x-(r+l)}{r-l}.
$$

Check: $x=l$ gives −1 and $x=r$ gives 1. Now insert $x = X/(-Z)$ and multiply by $-Z$, which is the clip coordinate $w$:

$$
x_{\text{clip}} = (-Z)\,x_{\text{ndc}} = \frac{2}{r-l}\,X + \frac{r+l}{r-l}\,Z .
$$

These are the entries of the first matrix row. The second row has the same form with $u$ and $d$, and the depth row is the one of graphics 02 with near distance $n$ and far distance $f$:

$$
P = \begin{bmatrix}
\frac{2}{r-l} & 0 & \frac{r+l}{r-l} & 0\\
0 & \frac{2}{u-d} & \frac{u+d}{u-d} & 0\\
0 & 0 & -\frac{f+n}{f-n} & -\frac{2fn}{f-n}\\
0 & 0 & -1 & 0
\end{bmatrix}.
$$

This is the OpenGL and WebGL form, with NDC depth from −1 to 1. For Vulkan, exchange $u$ and $d$ in the second row, because its $y$ axis points down, and use $-f/(f-n)$ and $-fn/(f-n)$ in the third row for a depth range from 0 to 1.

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

The corners land where they should. The forward ray does not land in the middle of the image but at (0.174, 0.087); the figure shows the same in both eyes. A common bug is to build a symmetric matrix from the total angle. With these numbers it moves the left image by 146 pixels, or 10°, to one side and the right image by as much to the other side, and the eyes cannot fuse the two.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-stereo-frusta.svg" localized="true" caption="Top: the frusta of the left (red) and right eye (blue) from above, with outer angles of 50° and inner angles of 40°. The dashed forward ray crosses each image plane beside its centre. Bottom: the two images in NDC, computed with the matrix of the code. The forward direction (+) is off centre in opposite directions. Orange points on the axis between the eyes approach the forward line as their distance grows from 0.25 m to 2 m." %}

### 3.3 Draw once for two eyes: multiview

Two eyes double the pixels, but they need not double the rest. The simple way records every draw call twice, once per eye. With **multiview**, the render pass writes to two array layers. Each draw call is recorded once and the GPU runs it for both views. The vertex shader picks its matrix with the view index:

```glsl
#version 450
#extension GL_EXT_multiview : require
layout(set = 0, binding = 0) uniform Eyes { mat4 viewProj[2]; };
layout(push_constant) uniform Object { mat4 model; };
layout(location = 0) in vec3 position;
void main() { gl_Position = viewProj[gl_ViewIndex] * model * vec4(position, 1.0); }
```

Multiview has been part of Vulkan since version 1.1, and OpenGL ES has it as an extension. It saves CPU time: recording, state changes and culling happen once, with one frustum that contains both eyes. If recording takes 3 ms per view, two passes use 6 ms of an 11.1 ms frame, and multiview uses 3 ms. It saves no pixel shading, because both images are still shaded in full.

## 4. Lenses

### 4.1 Why the image bends

The display is a few centimetres from the eye, too close to focus on. A lens turns it into a virtual image far away. If the display is in the focal plane of an ideal lens with focal length $f_L$, a display point at height $h$ is seen at tangent $h/f_L$. Let us use this ratio as the coordinate of the display, so that $\mathbf p$ is the position on the display divided by $f_L$. A real lens deviates. The next figure traces rays through a simple acrylic lens with Snell's law. The ray that leaves the eye at 40° should reach the display 41.1 mm from the centre but arrives at 35.0 mm. Read the other way round, the display point at 35.0 mm is seen further out than it should be, and this error grows with the distance from the centre. A square grid then looks like a pincushion.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-lens-rays.svg" localized="true" caption="A traced lens (flat side to the eye, focal length 49 mm, 10 mm thick, 7 mm from the pupil). Top: rays at 10° to 40° and where they reach the display; the gray ticks mark where an ideal lens would send them, and the arrows show the difference. Bottom left: the seen tangent grows faster than the display position; the polynomial $D$ (dots) fits the traced curve. Bottom right: blue light is seen further out and red light further in than green." %}

The usual model is a radial polynomial with two coefficients $k\_1$ and $k\_2$. The display point $\mathbf p$ appears at the tangent position

$$
\mathbf s = D(\mathbf p) = \mathbf p\,\bigl(1 + k_1\lVert\mathbf p\rVert^2 + k_2\lVert\mathbf p\rVert^4\bigr).
$$

For the traced lens, $k\_1=0.22$ and $k\_2=0.24$ fit with an error below 0.006 up to 50°. Example: $\lVert\mathbf p\rVert = 0.8$ gives $0.8\,(1 + 0.22\cdot0.64 + 0.24\cdot0.41) = 0.99$. A point drawn at 38.7° is seen at 44.7°.

### 4.2 Pre-warp: bend it the other way

To make something appear at $\mathbf s$, draw it at $D^{-1}(\mathbf s)$. This **pre-warp** squeezes the image into a barrel, and the lens straightens it again, as the next figure shows. $D^{-1}$ has no simple formula, but only the radius changes, so Newton's method on one number finds it in a few steps.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-lens-prewarp.svg" localized="true" caption="Left: what is on the display. Right: what the eye sees through the lens with $k\_1=0.22$, $k\_2=0.24$. Without correction (top) a square grid turns into a pincushion. With the pre-warp (bottom) a barrel-shaped grid on the display looks square." %}

The app does not do this. It draws ordinary perspective images, and the compositor bends them, in one of two ways. For every display pixel $\mathbf p$ it can read the eye buffer at $D(\mathbf p)$. Or it draws a **distortion mesh**, a grid of triangles whose vertices store $D$; the GPU interpolates in between. How fine must this mesh be?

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

Halving the cell size divides the error by four, as expected for linear interpolation of a smooth function. The open-source [Cardboard SDK](https://github.com/googlevr/cardboard) uses 40 × 40 vertices. Real lenses add one more problem: the distortion changes when the pupil moves. With eye tracking the correction can follow the pupil ([Guan et al., 2022](https://doi.org/10.1145/3528233.3530699); [Tovar et al., 2024](https://doi.org/10.1145/3687929)).

### 4.3 One pre-warp per colour

The refractive index depends on the wavelength, so a lens bends blue light more than red. In the traced lens, at 45°, red is seen 0.6% closer to the centre than green and blue 0.7% further out. The gap between them is 23 arcminutes, 9.5 display pixels at 25 PPD: a clearly visible colour fringe. The correction uses one function per channel, $D\_c(\mathbf p) = \gamma\_c D(\mathbf p)$, here with $\gamma=0.994$ for red, 1 for green and 1.007 for blue. Each display pixel then reads its red, green and blue values at three slightly different places of the eye buffer. In the widget you can match both corrections by hand; its strong lens exaggerates the colour shift to 1%.

{% include widget.liquid name="graphics-engine-xr-lens-distortion" height="620" caption="Choose a lens and set its pre-warp with the sliders. Picture 1: a straight grid seen through the lens. Picture 2: the pre-warped grid on the display. Picture 3: picture 2 seen through the lens. Its lines are straight only when $k\_1$ and $k\_2$ match the lens. The colour fringes vanish only when the colour scale, the difference of $\gamma$ from 1 for red and blue, matches as well." %}

### 4.4 How many pixels should the eye buffer have?

The eye buffer has the same number of pixels for every unit of tangent: $f\_e = W/(r-l)$ for a width of $W$ pixels. At an angle $e$ from the axis, one degree outwards covers $(\pi/180)/\cos^2 e$ units of tangent, so in this direction the density of the buffer is

$$
\mathrm{PPD}(e) = \frac{\pi}{180}\,\frac{f_e}{\cos^2 e}.
$$

With $W=1680$ and the FOV of our example this is 14.4 PPD in the centre and 34.9 PPD at 50°. The panel has 25 PPD in the centre and, behind this lens, nearly the same everywhere, because the lens stretches the outer pixels. The next figure compares the two. The buffer is poorest where the user looks most and spends more than the panel can show at the edge. Matching the panel in the centre would need render scale 1.73, three times the pixels. Section 6 has a better answer.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-pixel-density.svg" localized="true" caption="Pixels per degree from the axis to the edge, for the example lens and FOV with a panel of 25 PPD. An eye buffer that is uniform in tangent space (purple) has too few pixels in the centre (orange area) and more than the display can show beyond 42° (blue area). Render scale 1.2 (dashed) moves the curve up but does not change its shape." %}

## 5. Latency and reprojection

### 5.1 Use the newest pose as late as possible

3D vision 10 shows how the runtime predicts the head pose and how fast the error grows with the prediction time. This time can be shortened in two places.

**Late latching.** The CPU records the draw calls, but the shaders read the view matrices from a buffer, and the CPU overwrites this buffer with a newer pose just before the GPU starts. This removes up to one frame of latency ([Meta's Unity guide](https://developers.meta.com/vr/documentation/unity/enable-late-latching/)). The drawn pose now differs from the simulated one, so cull with a slightly wider frustum.

**Timewarp.** After the frame is drawn, the compositor re-samples it for the pose that it measures just before the display is updated.

### 5.2 Timewarp rotates the lookup

Let $R\_{\text{render}}$ and $R\_{\text{display}}$ be the eye orientations at the two times; each maps directions from the eye frame to the room. The display pixel $\mathbf p$ is seen along the direction $\mathbf d = (D(\mathbf p), -1)$ of the current eye frame. In the room this is $R\_{\text{display}}\,\mathbf d$, and in the eye frame of the finished image it is

$$
\mathbf d' = R_{\text{render}}^\top R_{\text{display}}\,\mathbf d .
$$

So the pixel must show the finished image at the tangent position $(d'\_x,\, d'\_y)/(-d'\_z)$. If the eye only rotates, this is exact at every depth, because the eye still receives the same rays. Lens correction and timewarp together are one texture lookup per pixel and colour. In tangent units the warp is simply the rotation matrix; in pixel units it is the homography $K R K^{-1}$ of [3D vision 10, section 3.4]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }}), where $K$ converts tangents to pixels; here it leads from the new image back to the old one. The code warps a test image of a distant pattern, without the lens:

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

The warp removes the error up to interpolation noise, but the new view also needs directions that were never drawn. They stay black at the edge (the figure below, top left). Typical corrections are small: 0.2° of prediction error is 5 display pixels, and one missed frame at 90 Hz in a head turn of 100°/s is 1.1°. An app can draw a wider FOV as a margin (a **guard band**), but 5° on every side costs 43% more pixels.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-reprojection.svg" localized="true" caption="What reprojection cannot know. Top left: after a 5° turn to the right, the drawn image (purple) no longer covers the view (dark frame); the uncovered strip is black. The dashed frame is a margin of 5° on every side. Top right: the eye moves by $b$, and a part of the wall appears that the near object had hidden. Bottom: width of this hole in display pixels at 25 PPD; lines from the formula, dots counted after warping a row of pixels with its depth." %}

### 5.3 Translation needs depth

A pure rotation is rare: the neck is behind the eyes, so every head turn also moves them. If an eye moves sideways by $b$, a point at depth $z$ shifts by $b/z$ units of tangent, and no rotation can reproduce this. For $b=1$ cm (a head at 0.5 m/s for 20 ms) and $z=0.6$ m the error is 24 display pixels. **Positional reprojection** reads the depth buffer and moves every pixel by its own amount. In OpenXR the app attaches its depth buffer to the main layer (`XR_KHR_composition_layer_depth`), and the runtime may use it.

Depth does not solve everything. At the edge of an object at depth $z\_1$ in front of a wall at depth $z\_2$, the object shifts by $b/z\_1$ and the wall by $b/z\_2$. Between them opens a hole of width

$$
g = b\left(\frac{1}{z_1}-\frac{1}{z_2}\right)
$$

in which nothing was drawn (a **disocclusion**). With $z\_1=0.6$ m, $z\_2=3$ m and $b=1$ cm, $g = 0.0133$, or 19 display pixels (top right and bottom of the figure above). The usual fix stretches or blurs the background into the hole. Glass, smoke and reflections mix several depths in one pixel, and no single shift is right for them.

{% include widget.liquid name="graphics-engine-xr-timewarp" height="640" caption="Drag a picture to turn the head and use the slider to step sideways. Compare the frame shown as it is, the rotation-only warp and the warp with depth: black marks directions that were never drawn, magenta the holes. In live mode the head moves by itself and the latency slider sets the age of the frame; there is no pose prediction." %}

### 5.4 Spacewarp: every second frame from extrapolation

Timewarp corrects the motion of the head, not the motion of objects. **Spacewarp**, also called motion smoothing, adds the latter. The app draws at half the refresh rate. With every frame it also writes the depth and a **motion vector** per pixel, the displacement since the previous drawn frame; a low resolution is enough for both. The compositor uses them to push the pixels forward for the frame in between. Let $T$ be the time between drawn frames and $x(t)$ the position of a point. The in-between frame needs $x(t+T/2)$, and the extrapolation is

$$
x\bigl(t+\tfrac T2\bigr) \approx x(t) + \tfrac12\bigl[x(t)-x(t-T)\bigr].
$$

A Taylor expansion with velocity $v$ and acceleration $a$ gives the error. The true position is $x + vT/2 + aT^2/8$. The previous frame was at $x - vT + aT^2/2$, so the estimate is $x + vT/2 - aT^2/4$. The difference is

$$
\tfrac18 aT^2 + \tfrac14 aT^2 = \tfrac38\,aT^2 .
$$

Interpolating between two drawn frames has only a third of this error, $aT^2/8$, but it must wait for the later frame and so adds at least $T/2$ of latency. PC frame generation accepts that ([graphics-engine 06, section 2]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})); a headset does not.

Example: a hand swings ±15 cm once per second, so it reaches 0.94 m/s and 5.9 m/s². With 36 drawn frames per second on a 72 Hz display, $T=27.8$ ms. In between, a repeated frame shows the hand up to 13.1 mm off, and extrapolation up to 1.7 mm. Seen from 0.5 m, that is 37 and 5 display pixels. The next figure shows the motion and the errors.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-spacewarp.svg" localized="true" caption="Top: a moving hand, drawn at 36 frames per second (black). For the refreshes in between, the display shows the old position (red) or an extrapolated one (purple), which stays close to the true curve. Bottom: the largest error of the in-between frame. It falls with the square of the frame rate when it is extrapolated or interpolated, but only linearly when the old frame is repeated." %}

Meta's Application SpaceWarp left up to 70% more compute time to the app in its [first tests](https://developers.meta.com/vr/blog/introducing-application-spacewarp/). OpenXR has offered the cross-vendor extension `XR_EXT_frame_synthesis` since February 2025, and Meta's older `XR_FB_space_warp` was marked deprecated in March 2026 ([SDK changelog](https://github.com/KhronosGroup/OpenXR-SDK-Source/blob/main/CHANGELOG.SDK.md)). Two weak points follow from the method: holes open behind moving objects, and a transparent surface needs two motions where a pixel stores only one ([Meta's guide](https://developers.meta.com/vr/documentation/native/android/os-app-spacewarp/)). Meta's first version, for PCs, got no vectors from the app and had to find the motion in the images itself, so repeated patterns and sudden brightness changes misled it as well ([blog](https://developers.meta.com/vr/blog/asynchronous-spacewarp/)). Learned extrapolation such as [ExtraNet](https://doi.org/10.1145/3478513.3480531) and [GFFE](https://doi.org/10.1145/3687923) works on the holes and the shading.

## 6. Foveated rendering

### 6.1 How many pixels the eye can use

We see sharply only in the **fovea**, a few degrees around the gaze. The angle between the gaze and a viewed direction is the **eccentricity** $e$. The smallest pattern that the eye resolves is described by its period, the width of one bright and one dark line, in degrees. A linear model fits experiments well:

$$
\omega(e) = \omega_0 + m\,e .
$$

Typical values are $\omega\_0 = (1/48)^\circ$ in the fovea ([Krajancich et al., 2023](https://doi.org/10.1145/3592406)) and $m$ between 0.022 and 0.0275 ([Guenter et al., 2012](https://doi.org/10.1145/2366145.2366183)). One period needs two pixels, so the eye can use at most $2/\omega(e)$ pixels per degree. At $e=20^\circ$ the period is $\omega=0.46^\circ$, and 4.3 PPD are enough. A display with density $\rho$ (in PPD) is the limit only inside

$$
e^* = \frac{2/\rho - \omega_0}{m},
$$

which is 2.7° for Quest 3 with $\rho=25$ and 1.5° for the 37 PPD of Meta VR Glasses ([Compare devices](https://developers.meta.com/vr/essentials/compare-devices/); figure below, top). Everything further out has more pixels than the eye can use. The line is cautious: beyond about 8° the real acuity falls even faster ([Jabbireddy et al., 2022](https://arxiv.org/abs/2205.04529)).

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-acuity.svg" localized="true" caption="Top: pixels per degree that the eye can use, for $m$ from 0.022 (line) to 0.0275 (lower edge of the band), and the density of two headsets. Bottom: the shading rate chosen for each part of a 25 PPD eye buffer with a margin of 5° around the gaze (red cross). A cell of 4×4 pixels shares one shader call in 93% of the image." %}

### 6.2 The savings integral

How many eye-buffer pixels can share one sample? Let $\rho$ be the density of the buffer in its centre and let the gaze point straight ahead. The buffer has $180\rho/\pi$ pixels per unit of tangent. A small area $dx\,dy$ of the tangent plane at angle $e$ covers the solid angle $\cos^3 e\;dx\,dy$: its distance is larger by $1/\cos e$, which counts squared, and it is tilted by $e$. The eye needs one sample per square with side $\omega/2$. So the number of pixels per sample is

$$
A(e) = \Bigl(\frac{\rho\,\omega(e)}{2}\Bigr)^2\frac{1}{\cos^3 e}.
$$

Check for $e=20^\circ$ and $\rho=25$: $(25\cdot0.461/2)^2/0.83 = 40$ pixels per sample. Where $A<1$ the buffer is too coarse and every pixel is shaded. The shading work falls by the factor

$$
G = \frac{\iint dx\,dy}{\iint dx\,dy\,/\max(1, A)} .
$$

Two corrections make this realistic. Hardware offers only a few rates, here 1, 2, 4, 8 or 16 pixels per shader call. And the gaze is never known exactly, so we keep full quality up to a margin $\delta$ by replacing $e$ with $\max(0, e-\delta)$.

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

Two lessons. The margin decides the gain. **Eye-tracked** foveation needs a small one; **fixed** foveation does not know the gaze and must allow for a user who looks 20° aside without turning the head. And foveation can buy quality instead of time: a buffer that matches the panel in the centre (25 PPD) with a 10° margin costs 1.06 Mpx of shading per eye. The default Quest 3 buffer without foveation costs about 3 Mpx and has only 14.4 PPD there.

These factors count shader calls only. If pixel shading takes the share $\phi$ of the GPU time, the whole frame gets faster by $1/(1-\phi+\phi/G)$. With $\phi=0.6$ and $G=8.6$ that is 2.1, and never more than 2.5 (next figure, right). Meta reports up to 25% more frames per second for its fixed foveation in pixel-heavy apps ([Foveated rendering](https://developers.meta.com/vr/essentials/fixed-foveated-rendering/)).

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-foveation-savings.svg" localized="true" caption="Left: the reduction of shader calls $G$ falls quickly with the margin around the gaze, for two centre densities. Right: the speed-up of the whole GPU frame for different shares $\phi$ of pixel shading. With 60% pixel work, a reduction beyond about 8 brings almost nothing." %}

### 6.3 Hardware support

- **Variable-rate shading** (`VK_KHR_fragment_shading_rate`): one shader call covers 1×1 to 4×4 pixels, chosen per draw call, per primitive or per screen region. Edges stay sharp, because coverage and depth are still computed for every pixel.
- **Fragment density maps** (`VK_EXT_fragment_density_map`): a small image states the wanted density for each region, and a tiled GPU draws whole tiles at a lower resolution. This saves memory traffic too.
- **Quad views**: the app draws four images, a wide coarse one and a small sharp inset per eye. The OpenXR specification gives the Varjo Aero as an example: 3.5 instead of 14.75 Mpx per eye. The price is four views of geometry instead of two.

Coarse shading needs careful filtering. The periphery sees little detail but notices flicker and loss of contrast ([Patney et al., 2016](https://doi.org/10.1145/2980179.2980246)).

### 6.4 The gaze must be fresh

The eye jumps from point to point in fast **saccades**. If the sharp region arrives late, the user sees blur at the new point. In the study of [Albert et al. (2017)](https://doi.org/10.1145/3127589), 20-40 ms of extra eye-tracking latency did little harm, while 80-150 ms clearly reduced how much foveation was acceptable; the authors suggest that a total of 50-70 ms is tolerable. Meta measured 46-57 ms from end to end in a test app on Quest Pro ([blog](https://developers.meta.com/vr/blog/save-gpu-with-eye-tracked-foveated-rendering/)). Its [product table](https://developers.meta.com/vr/essentials/compare-devices/) lists eye tracking for Meta VR Glasses but not for Quest 3 and 3S, so there foveation stays fixed. The [foveated rendering demo on the home page]({{ '/' | relative_url }}#lab) shows the principle with the cursor as the gaze.

## 7. The frame budget of a mobile tiled GPU

### 7.1 Count the bytes

A **tiled** GPU first runs the vertex shaders and sorts the triangles into screen tiles (**binning**). Then it draws tile by tile in on-chip memory and writes each finished tile to main memory. Reading main memory is about ten times slower than reading tile memory ([Meta's guide](https://developers.meta.com/vr/documentation/native/android/gpu-impaired-algorithms/)), and every transfer costs power. So the budget to watch is the number of bytes per pixel that cross the chip border. The two eyes have $2\cdot1680\cdot1760 = 5.91$ Mpx. Four renderers, also drawn in the next figure:

- **Forward rendering with 4×MSAA** (multisample antialiasing: four colour and depth samples per pixel). The samples stay on the chip, and only the averaged colour, 4 bytes, is written: 23.7 MB per frame, or 2.1 GB/s at 90 Hz.
- **One HDR post pass on top.** Write 8 bytes of colour with a high dynamic range (HDR), read them again, write the 4-byte result: five times the traffic.
- **MSAA samples stored and averaged in a later pass.** Write four samples of 4 bytes, read them again, write the 4-byte result: nine times the traffic.
- **Deferred shading with a post pass** ([graphics 11, section 1]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})). A 20-byte G-buffer and an 8-byte HDR image, each written and read, plus the 4-byte result: 355 MB per frame, or 32 GB/s.

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-tiled-budget.svg" localized="true" caption="Main-memory traffic of four renderers for both Quest 3 eye buffers at render scale 1.0. The differences come only from what leaves the tile memory and is read back; the amount of shading is not counted." %}

### 7.2 What to avoid

- **Full-screen post passes** such as bloom, depth of field or screen-space reflections. They cost traffic, and on Quest, foveation and MSAA only work while the app draws directly into the swapchain image (same guide). Do the tone mapping at the end of the material shader or in a subpass that stays in the tile.
- **Temporal antialiasing.** It adds a post pass and one history image per eye. Its blur and ghosting ([graphics 11, section 6]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})) are magnified by the lens, and the head is never still. [Meta recommends](https://developers.meta.com/vr/documentation/native/android/gpu-improved-algorithms/) 4×MSAA, which is cheap on a tiled GPU.
- **Overdraw.** Every transparent layer shades its pixels again. Draw opaque objects front to back, and keep smoke and foliage small.
- **Too many vertices.** Vertex shaders run at least twice per frame: once for binning and again for each tile that a triangle touches.

### 7.3 Dynamic resolution

The load changes with the scene, the refresh rate does not. So adapt the render scale $\sigma$. Let $t\_{\text{gpu}}$ be the measured GPU time, $t\_{\text{fix}}$ the part that does not depend on the resolution, and $B$ the budget. Pixel work grows with $\sigma^2$, hence

$$
\sigma_{\text{new}} = \sigma\,\sqrt{\frac{B - t_{\text{fix}}}{t_{\text{gpu}} - t_{\text{fix}}}} .
$$

Example: of 11.1 ms, keep 2 ms for the compositor, so $B=9.1$ ms. At $\sigma=1$ the GPU needs 10.4 ms, of which 3.2 ms are fixed. Then $\sigma\_{\text{new}} = \sqrt{5.9/7.2} = 0.905$, a buffer of about 1520 × 1590 with 18% fewer pixels. Limit the change per frame, because the measurement is a few frames old. Nothing has to be reallocated: the app draws into a part of the swapchain image and submits this rectangle (`subImage` in section 2.1). WebXR suggests a value with `recommendedViewportScale`.

## 8. Mixed reality: passthrough and occlusion

In passthrough mode the runtime shows camera images of the room behind the layer of the app. OpenXR has the blend mode `XR_ENVIRONMENT_BLEND_MODE_ALPHA_BLEND` for this, which replaces `OPAQUE` in the loop of section 2.1 if the runtime supports it. The app leaves the opacity $\alpha=0$ where the room should stay visible, and the compositor adds the camera image with weight $1-\alpha$. The app must also hide virtual objects behind real ones. It compares the depth $z$ of each fragment with the sensed depth $z\_{\text{room}}$ and multiplies colour and opacity by $\operatorname{clamp}\bigl((z\_{\text{room}} - z)/\varepsilon + \tfrac12,\,0,\,1\bigr)$. The transition width $\varepsilon$ of a few centimetres hides the noise of the coarse room depth. Where this depth comes from, and why its errors are visible, is the topic of [3D vision 10, section 5]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }}).

## Try it

1. In the lens widget, find the pre-warp that makes picture 3 straight. Then change only the colour scale and watch the zoomed grid point.
2. In the timewarp widget, first only turn the head, then only step sideways. Which warp fails in which case, and where are the holes?
3. Open the [WebXR samples](https://immersive-web.github.io/webxr-samples/) on a headset, print the four entries $P\_{00}, P\_{02}, P\_{11}, P\_{12}$ of `view.projectionMatrix`, and compute the FOV angles of each eye from them. The array is stored column by column, so these are the elements 0, 8, 5 and 9.

## Representative papers

| Paper | Venue | Year | Link | Why it matters |
| --- | --- | --- | --- | --- |
| Mark, McMillan & Bishop, Post-Rendering 3D Warping | I3D | 1997 | [doi](https://doi.org/10.1145/253284.253292) | Warps finished frames with their depth and studies how to fill the holes |
| van Waveren, The Asynchronous Time Warp for Virtual Reality on Consumer Hardware | VRST | 2016 | [doi](https://doi.org/10.1145/2993369.2993375) | How a compositor warps every refresh, independent of the app |
| Pohl, Johnson & Bolkart, Improved Pre-Warping for Wide Angle, Head Mounted Displays | VRST | 2013 | [doi](https://doi.org/10.1145/2503713.2503752) | Better filtering in the pre-warp for a sharper image |
| Toth, Nilsson & Akenine-Möller, Comparison of Projection Methods for Rendering Virtual Reality | HPG | 2016 | [doi](https://doi.org/10.2312/hpg.20161202) | Several small projections avoid the wasted pixels of section 4.4 |
| Guan et al., Perceptual Requirements for Eye-Tracked Distortion Correction in VR | SIGGRAPH Conference Papers | 2022 | [doi](https://doi.org/10.1145/3528233.3530699) | User study: how good a gaze-dependent lens correction must be |
| Guenter et al., Foveated 3D Graphics | ACM TOG (SIGGRAPH Asia) | 2012 | [doi](https://doi.org/10.1145/2366145.2366183) | The linear acuity model; 5 to 6 times faster on a desktop display (authors' result) |
| Patney et al., Towards Foveated Rendering for Gaze-Tracked Virtual Reality | ACM TOG (SIGGRAPH Asia) | 2016 | [doi](https://doi.org/10.1145/2980179.2980246) | Stable, contrast-preserving filtering in the periphery |
| Albert et al., Latency Requirements for Foveated Rendering in Virtual Reality | ACM TAP | 2017 | [doi](https://doi.org/10.1145/3127589) | How much eye-tracking latency users tolerate |
| Friston, Ritschel & Steed, Perceptual Rasterization for Head-Mounted Display Image Synthesis | ACM TOG (SIGGRAPH) | 2019 | [doi](https://doi.org/10.1145/3306346.3323033) | One raster pass draws a foveated, lens-distorted image in which every pixel has its own display time |
| Kaplanyan et al., DeepFovea: Neural Reconstruction for Foveated Rendering and Video Compression Using Learned Statistics of Natural Videos | ACM TOG (SIGGRAPH Asia) | 2019 | [doi](https://doi.org/10.1145/3355089.3356557) | A network reconstructs the periphery from few samples |
| Guo et al., ExtraNet: Real-Time Extrapolated Rendering for Low-Latency Temporal Supersampling | ACM TOG (SIGGRAPH Asia) | 2021 | [doi](https://doi.org/10.1145/3478513.3480531) | Learned frame extrapolation with new shading in the holes |
| Wu et al., GFFE: G-buffer Free Frame Extrapolation for Low-latency Real-time Rendering | ACM TOG (SIGGRAPH Asia) | 2024 | [doi](https://doi.org/10.1145/3687923), [arXiv](https://arxiv.org/abs/2406.18551) | Extrapolation without G-buffers of the new frame |

## Learning resources

- S. M. LaValle, [*Virtual Reality*](https://lavalle.pl/vr/), chapter 7 on visual rendering (free online version).
- Stanford [EE267: Virtual Reality](https://web.stanford.edu/class/ee267/): optics, stereo and pre-warp, with a headset that students build themselves.
- Khronos [OpenXR Tutorial](https://openxr-tutorial.com/): an OpenXR app from zero, chapter by chapter.
- [WebXR samples](https://immersive-web.github.io/webxr-samples/): small pages that run in a headset browser.
- [Monado](https://monado.freedesktop.org/): an open-source OpenXR runtime; read its compositor after this post.

## Exercises

1. Write `projection_vulkan` for a $y$ axis that points down and a depth range from 0 to 1. Which NDC position do the upper left corner, the near plane and the far plane get?

   <details markdown="1"><summary>Hint</summary>

   Exchange $u$ and $d$ in the second row and use the depth row of section 3.2. The upper left corner must map to $(-1,-1)$, the near plane to depth 0 and the far plane to depth 1.

   </details>

2. A head turns at 200°/s and the app misses one frame at 72 Hz. How large is the correction, how much of the view turns black, and what does a margin that hides it cost in pixels?

   <details markdown="1"><summary>Hint</summary>

   The angle is $200/72 = 2.8^\circ$. With `timewarp`, about 5% of the left image turns black after a turn to the right and 7% after a turn to the left, where its view reaches further out. For the cost, widen all four angles by 2.8° and compare $(r-l)(u-d)$: about 22% more pixels.

   </details>

3. Join `lens`, the colour scales of section 4.3 and `timewarp` into one function that computes the final display image. How many texture reads does a display pixel need?

   <details markdown="1"><summary>Hint</summary>

   For each channel, start from the display position $\mathbf p$, take $\gamma\_c D(\mathbf p)$ as the first two components of the direction and −1 as the third, rotate it, and divide. That is one read per colour, three in total.

   </details>

4. Improve the extrapolation of section 5.4 with a parabola through three past frames. How large is the error for the swinging hand, and why might a runtime still prefer the simple version?

   <details markdown="1"><summary>Hint</summary>

   The weights for $x(t)$, $x(t-T)$, $x(t-2T)$ are $15/8$, $-10/8$ and $3/8$. The largest error falls from 1.71 mm to 0.25 mm. But independent noise in the positions is amplified 2.3 times instead of 1.6 times, sudden stops overshoot more, and a hole must be filled from even older frames.

   </details>

This is the last post of the graphics-engine series for now. To see the other half of the headset loop, continue with [3D vision 10]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }}).
