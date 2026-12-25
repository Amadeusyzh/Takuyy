---
layout: post
title: "XR のレンダリング：ステレオビュー、レンズ歪み、リプロジェクション、中心窩レンダリング"
date: 2026-10-27 13:07:00+0900
description: "2026 年 12 月時点で、エンジンがヘッドセット向けにどう描画するかを扱います。OpenXR と WebXR のフレームループ、4 つの視野角から作るオフアクシス（軸外し）ステレオ投影、レンズの事前歪み補正と色収差補正、タイムワープ、ポジショナルリプロジェクション、スペースワープ、中心窩レンダリング、そしてモバイルのタイルベース GPU のフレーム予算です。"
categories: graphics-engine
tags: [xr, vr, openxr, webxr, stereo-rendering, lens-distortion, timewarp, spacewarp, foveated-rendering, variable-rate-shading]
series: graphics-engine
series_order: 7
toc:
  sidebar: left
related_posts: false
---

## なぜ重要か

[第 06 回]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})では、エンジンを研究の最前線まで追いました。今回は従来型のエンジンに戻り、もう一つのディスプレイであるヘッドセット（headset）を扱います。ヘッドセットでは、レンダラが届けるべきものが変わります。固定のリフレッシュレート（Meta の Quest シリーズでは 72〜120 Hz）で 1 フレームにつき 2 つのビューが必要で、レンズはすべての画像を歪ませ、完成した各フレームは表示の直前にシステムのプロセスが最新の頭部姿勢に合わせて再サンプリングします。[3D ビジョン第 10 回]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})では、このループのトラッキング側を扱いました。本記事はレンダリング側です。エンジンが何を描画し、その画像がその後どう処理され、GPU 時間がどこに使われるのかを見ていきます。製品と API に関する記述は 2026 年 12 月時点のものです。

## 前提知識

- 透視投影行列、クリップ空間、NDC（正規化デバイス座標）（[グラフィックス第 01 回]({{ '/blog/2026/graphics-01-roadmap-and-math/' | relative_url }})、[グラフィックス第 02 回の第 3 節]({{ '/blog/2026/graphics-02-rasterization/' | relative_url }})）。
- フレームループとフレーム予算（[グラフィックスエンジン第 01 回の第 2 節と第 3 節]({{ '/blog/2026/graphics-engine-01-anatomy-of-an-engine/' | relative_url }})）、フレーム・イン・フライト（frames in flight）とレンダーパス（[グラフィックスエンジン第 02 回]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})）。
- レンズ歪み（[3D ビジョン第 01 回の第 3 節]({{ '/blog/2026/3d-vision-01-image-formation-and-camera-models/' | relative_url }})）。モーション・トゥ・フォトン（motion-to-photon）遅延と姿勢予測（[3D ビジョン第 10 回の第 3 節]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})）。
- Python と NumPy。Python のコードブロックは、後のブロックが前の関数を再利用するので、1 つのセッションで順番に実行してください。各ブロックの後のテキストブロックは、その出力です。

## 1. XR レンダリングは何が違うのか

モニタでは画像が遅れて届いても前の画像が少し長く表示されるだけで、気づく人はほとんどいません。ヘッドセットでは画像が頭に固定されているので、頭が動いた瞬間に古い画像は誤った画像になります。ここから 3 つの制約が生まれます。

**1 秒あたりの画素数。** Meta の資料では、Quest 3 のパネルは片眼 2064 × 2208 画素、最大 120 Hz、1 度あたり 25 画素（pixels per degree、**PPD**）です。アプリは片眼ごとに専用の画像、すなわち**アイバッファ**（eye buffer）に描画します。その大きさは軸ごとの倍率である**レンダースケール**（render scale）で決まります。1.0 では Quest 3 のバッファは 1680 × 1760 画素で、約 1.2 でパネルと同等になります（[Compare devices](https://developers.meta.com/vr/essentials/compare-devices/)、[Render scale](https://developers.meta.com/vr/essentials/render-scale/)、2026 年 10 月）。画素数を数えてみましょう。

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

既定の解像度と 90 Hz の時点ですでに、スタンドアロン型ヘッドセットは 60 Hz の 4K ゲームよりも多くの画素を毎秒シェーディングします。仮にフレーム全体が画素の処理だけだとすると、1 画素に使える時間は 1.88 ns で、60 Hz の 1080p ゲームの 4.3 分の 1 です。次の図は両方の限界を示しています。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-pixel-budget.svg" localized="true" caption="上：モニタ向けの 2 つの目標（灰色）と Quest 3 の両眼（紫）の画素レート。括弧内は、フレームが画素の処理だけだと仮定した場合の 1 画素あたりの時間です。下：1 フレーム全体の時間は、60 Hz の 16.7 ms から 120 Hz の 8.3 ms まで短くなります。デバイスの数値は Meta のドキュメントによります（2026 年 10 月）。" %}

**電力。** Meta によると、モバイル GPU は 3〜6 W、デスクトップ GPU は約 300 W で動作し、モバイル GPU のオンチップメモリはわずか 1〜5 MB です（[Tiled rendering](https://developers.meta.com/vr/documentation/native/android/gpu-tiled/)）。これがフレームに何を意味するかは第 7 節で示します。

**快適さ。** フレーム落ちは**ジャダー**（judder）、つまりカクついた動きとして見えます。2 つの画像の間の垂直方向のずれは目を疲れさせ、両眼の間隔を誤ると世界が大きすぎたり小さすぎたりして見えます（[ニューラルレンダリング第 06 回の第 6 節]({{ '/blog/2026/neural-rendering-06-capture-to-vr-tutorial/' | relative_url }})）。したがってレンダラは、リフレッシュレートを保ち、表示される瞬間に合わせて描画し、システムが返す姿勢と投影をそのまま使わなければなりません。それでも、どんなレンダラにも解消できない矛盾が 1 つ残ります。両眼は物体の仮想的な距離に向けて輻輳しますが、ピントはディスプレイの固定された光学距離に合わせることになります（**輻輳調節矛盾**、vergence-accommodation conflict）。

## 2. XR のフレームループ

### 2.1 待つ、位置を取得する、描画する、提出する

XR アプリはディスプレイに直接描画することはありません。相手は**ランタイム**（runtime）、すなわち OpenXR API の背後にあるシステムソフトウェアです。アプリは、ランタイムが所有する少数の画像の組である**スワップチェーン**（swapchain）に描画し、画像を返します。ランタイムの**コンポジタ**（compositor）はアプリとは独立に動き、返された画像をパネルに表示するものへと変換します。C++ では 1 フレームは次のようになります（OpenXR のヘッダに対してコンパイルできるスケッチです）。`simulate` と `draw_both_eyes` はあなたのエンジンを表し、`swap` はスワップチェーンとその画像サイズを保持し、`room` は部屋に固定された座標系です。セッションの初期化、イベント処理、エラーチェックは省略しています。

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

要点は 3 つの呼び出しにあります（[OpenXR 仕様](https://registry.khronos.org/OpenXR/specs/1.1-khr/html/xrspec.html)）。

- `xrWaitFrame` は、フレームを開始すべき時刻までブロックします。戻り値の**予測表示時刻**（predicted display time）は、このフレームが見えている区間の中央の時刻です。
- `xrLocateViews` は、その時刻における片眼ごとの**ビュー**（view）、すなわち姿勢と 4 つの視野角（field of view、FOV）を返します。予測はランタイムが行います。
- `xrEndFrame` は**コンポジションレイヤー**（composition layers）を提出します。メインのレイヤーは、その画像を描画したときの姿勢と FOV を持ちます。コンポジタは後で画像を補正するために両方を必要とします（第 5 節）。

エンジンはこのループをパイプラインとして実行します。[グラフィックスエンジン第 02 回の第 2 節]({{ '/blog/2026/graphics-engine-02-gpu-apis-and-render-graphs/' | relative_url }})と同じように、GPU がまだフレーム 1 を描画している間に、CPU はすでにフレーム 2 の処理を始めています。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-frame-loop.svg" localized="true" caption="3D ビジョン第 10 回のタイミングを使った 90 Hz パイプラインのシミュレーション。黒い点：アプリが目の姿勢を問い合わせる時刻。赤い点：コンポジタが姿勢を測り直す時刻。星：予測表示時刻。フレーム 1 は、その光が出る 23.6 ms 前に取得した姿勢で描画され、コンポジタは 8.1 ms 前に取得した姿勢で補正します。フレーム 2 はコンポジタの開始後に完成するので、フレーム 1 がもう一度表示され、フレーム 2 は 1 リフレッシュ遅れて表示されます。" %}

### 2.2 遅れたフレーム

図では、フレーム 2 の完成は 31.1 ms ですが、コンポジタは 28.6 ms に開始しています。コンポジタはフレーム 1 をもう一度取り出し、最新の頭部姿勢で補正します。Meta はこれをステイルフレーム（stale frame、古いフレーム）と呼びます。フレーム 1 の描画に使った姿勢はもう 34.7 ms 前のものですが、補正には 8.1 ms しか経っていない姿勢を使うので、頭を回しても世界はその場に留まります。1 リフレッシュの間止まるのは、シーン*の中で*動くものすべてです。ステイルフレームが何回も続くとジャダーとして見えます。早く完成しすぎたフレームにも代償があります。待たされる分だけ遅延が増えるのです。ランタイムは `xrWaitFrame` をいつ返すかを決めるときに、この両者のバランスを取ります（[Meta の FrameSync のページ](https://developers.meta.com/vr/essentials/framesync/)）。

### 2.3 ブラウザでの同じループ

[WebXR](https://www.w3.org/TR/webxr/) も同じ構造を持っています。以下はブラウザ側のコードで、`makeRenderer` はあなた自身の WebGL 2 のコードを表します。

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

コールバックの先頭が `xrWaitFrame`、末尾が `xrEndFrame` の役割を果たします。仕様は、`projectionMatrix` を変更せずに使うことを強く推奨しています。

### 2.4 テキストと動画のためのレイヤー

3D シーンの中に置いたテキストパネルは 2 回サンプリングされます。アイバッファに描画するときと、コンポジタがアイバッファを再サンプリングするときです。どちらの段階でもぼけます。**クアッドレイヤー**（quad layer）は、パネルのテクスチャを姿勢と大きさとともにコンポジタへ直接渡します。サンプリングは 1 回だけで、アプリがフレームを落としても完全なリフレッシュレートが保たれます（[Compositor layers](https://developers.meta.com/vr/essentials/compositor-layers/)）。メニュー、字幕、動画に使いましょう。

## 3. 2 つのビュー

### 3.1 横に並んだ 2 台のカメラ

ランタイムは片眼ごとに姿勢、すなわち部屋の中の回転 $R$ と位置 $\mathbf c$ を与えます。ビュー行列は部屋の点 $\mathbf x$ をその目の座標系 $R^\top(\mathbf x - \mathbf c)$ に写します。この座標系では、目は $-Z$ の方向を見ていて、$X$ は右、$Y$ は上です。両眼は**瞳孔間距離**（interpupillary distance、IPD。平均約 63 mm）だけ離れています。このとき正面 1 m の点は両眼から 3.6° 異なる方向に見え、この差が奥行きの手がかりになります。

物体を「注視」させようとして、2 台のカメラを互いに内側へ向けてはいけません。画像平面が平行でなくなり、隅の近くの点で両眼の間に垂直方向のずれが生じます。ヘッドセットのディスプレイが傾いている場合は、ランタイムがすでに回転した姿勢を返します。返されたものをそのまま使ってください。

### 3.2 4 つの角度から作る投影行列

それぞれの目は鼻側よりも自分の側（外側）のほうが広く見えるので、視錐台は対称ではありません。ランタイムは、正面方向から測った 4 つの符号付きの角度でこれを表します。左と下は負です。それらの正接を $l, r, u, d$（左、右、上、下）と呼びます。$Z<0$ の点 $(X, Y, Z)$ は、**正接位置**（tangent position）$x = X/(-Z)$、$y = Y/(-Z)$ に見えます。画像は $l \le x \le r$ を覆い、その範囲で NDC は −1 から 1 まで変化しなければならないので、

$$
x_{\text{ndc}} = \frac{2x-(r+l)}{r-l}.
$$

確認すると、$x=l$ で −1、$x=r$ で 1 になります。ここで $x = X/(-Z)$ を代入し、クリップ座標の $w$ である $-Z$ を掛けると、

$$
x_{\text{clip}} = (-Z)\,x_{\text{ndc}} = \frac{2}{r-l}\,X + \frac{r+l}{r-l}\,Z .
$$

これが行列の 1 行目の成分です。2 行目は $u$ と $d$ を使って同じ形になり、深度の行は、近クリップ距離 $n$ と遠クリップ距離 $f$ を使うグラフィックス第 02 回のものと同じです。

$$
P = \begin{bmatrix}
\frac{2}{r-l} & 0 & \frac{r+l}{r-l} & 0\\
0 & \frac{2}{u-d} & \frac{u+d}{u-d} & 0\\
0 & 0 & -\frac{f+n}{f-n} & -\frac{2fn}{f-n}\\
0 & 0 & -1 & 0
\end{bmatrix}.
$$

これは NDC の深度が −1 から 1 の OpenGL と WebGL の形式です。Vulkan では $y$ 軸が下向きなので 2 行目の $u$ と $d$ を入れ替え、深度範囲を 0 から 1 にするため 3 行目に $-f/(f-n)$ と $-fn/(f-n)$ を使います。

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

隅は期待どおりの位置に来ます。正面の光線は画像の中央ではなく (0.174, 0.087) に来ます。図でも両眼で同じことが見られます。よくあるバグは、全体の角度から対称な行列を作ってしまうことです。この数値では、左の画像が一方の側へ 146 画素（10°）ずれ、右の画像は反対側へ同じだけずれるので、両眼は 2 つの像を融合できません。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-stereo-frusta.svg" localized="true" caption="上：左目（赤）と右目（青）の視錐台を上から見た図。外側の角度は 50°、内側の角度は 40° です。破線の正面光線は、各画像平面の中心から外れた位置を横切ります。下：コードの行列で計算した NDC 上の 2 つの画像。正面方向（+）は互いに逆向きに中心からずれています。両眼の中間の軸上にある橙色の点は、距離が 0.25 m から 2 m へと離れるにつれて、正面の線に近づきます。" %}

### 3.3 一度の描画で両眼へ：マルチビュー

両眼で画素数は 2 倍になりますが、他の処理まで 2 倍にする必要はありません。単純な方法では、すべての描画呼び出し（draw call）を片眼ごとに 2 回記録します。**マルチビュー**（multiview）では、レンダーパスが 2 枚の配列レイヤーに書き込みます。各描画呼び出しは 1 回だけ記録され、GPU が両方のビューに対して実行します。頂点シェーダはビューのインデックスで行列を選びます。

```glsl
#version 450
#extension GL_EXT_multiview : require
layout(set = 0, binding = 0) uniform Eyes { mat4 viewProj[2]; };
layout(push_constant) uniform Object { mat4 model; };
layout(location = 0) in vec3 position;
void main() { gl_Position = viewProj[gl_ViewIndex] * model * vec4(position, 1.0); }
```

マルチビューはバージョン 1.1 以降の Vulkan に含まれていて、OpenGL ES では拡張機能として提供されています。節約できるのは CPU 時間です。コマンドの記録、状態変更、カリングが、両眼を含む 1 つの視錐台で 1 回だけ行われます。記録にビューあたり 3 ms かかる場合、2 パスでは 11.1 ms のフレームのうち 6 ms を使いますが、マルチビューなら 3 ms です。画素シェーディングは節約されません。2 つの画像はどちらも全画素がシェーディングされます。

## 4. レンズ

### 4.1 画像が歪む理由

ディスプレイは目から数センチメートルの距離にあり、近すぎてピントが合いません。レンズはそれを遠くの虚像にします。焦点距離 $f_L$ の理想レンズの焦点面にディスプレイがあるとすると、高さ $h$ の表示点は正接 $h/f_L$ の方向に見えます。この比をディスプレイの座標として使い、$\mathbf p$ はディスプレイ上の位置を $f_L$ で割ったものとします。実際のレンズはここからずれます。次の図は、単純なアクリルレンズを通る光線をスネルの法則で追跡したものです。目から 40° で出る光線は、中心から 41.1 mm の位置でディスプレイに届くはずですが、実際には 35.0 mm の位置に届きます。逆向きに読むと、35.0 mm の表示点は本来より外側に見えることになり、この誤差は中心から離れるほど大きくなります。そのため正方格子は糸巻き型（pincushion）に見えます。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-lens-rays.svg" localized="true" caption="光線追跡したレンズ（目の側が平面、焦点距離 49 mm、厚さ 10 mm、瞳から 7 mm）。上：10° から 40° の光線と、それがディスプレイに届く位置。灰色の目盛りは理想レンズが送る位置、矢印はその差を示します。左下：見える正接は表示位置より速く増加します。多項式 $D$（点）は追跡で得た曲線によく合っています。右下：青い光は緑より外側に、赤い光は内側に見えます。" %}

通常のモデルは、2 つの係数 $k\_1$ と $k\_2$ を持つ半径方向の多項式です。表示点 $\mathbf p$ は、次の正接位置に見えます。

$$
\mathbf s = D(\mathbf p) = \mathbf p\,\bigl(1 + k_1\lVert\mathbf p\rVert^2 + k_2\lVert\mathbf p\rVert^4\bigr).
$$

追跡したレンズでは、$k\_1=0.22$、$k\_2=0.24$ とすると、50° までの誤差が 0.006 未満で一致します。例として、$\lVert\mathbf p\rVert = 0.8$ では $0.8\,(1 + 0.22\cdot0.64 + 0.24\cdot0.41) = 0.99$ です。38.7° の位置に描いた点が、44.7° の方向に見えます。

### 4.2 事前歪み補正：逆向きに曲げる

何かを $\mathbf s$ の位置に見せるには、$D^{-1}(\mathbf s)$ に描けばよいことになります。この**事前歪み補正**（pre-warp）は画像を樽型（barrel）に押し縮め、次の図のように、レンズがそれを再びまっすぐにします。$D^{-1}$ には簡単な公式がありませんが、変化するのは半径だけなので、1 つの数に対するニュートン法で数ステップのうちに求まります。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-lens-prewarp.svg" localized="true" caption="左：ディスプレイに表示されているもの。右：$k\_1=0.22$、$k\_2=0.24$ のレンズを通して目に見えるもの。補正なし（上）では正方格子が糸巻き型になります。事前歪み補正（下）を行うと、ディスプレイ上の樽型の格子が正方格子に見えます。" %}

これを行うのはアプリではありません。アプリは通常の透視投影の画像を描き、コンポジタが 2 つの方法のどちらかで曲げます。すべての表示画素 $\mathbf p$ について、アイバッファを $D(\mathbf p)$ の位置で読む方法があります。あるいは、**歪みメッシュ**（distortion mesh）、すなわち頂点に $D$ の値を持つ三角形の格子を描き、間は GPU に補間させます。このメッシュはどれくらい細かくする必要があるでしょうか。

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

セルの大きさを半分にすると誤差は 4 分の 1 になります。滑らかな関数の線形補間として期待されるとおりです。オープンソースの [Cardboard SDK](https://github.com/googlevr/cardboard) は 40 × 40 の頂点を使っています。実際のレンズにはもう一つ問題があります。瞳孔が動くと歪みが変化するのです。アイトラッキングがあれば、補正を瞳孔に追従させることができます（[Guan et al., 2022](https://doi.org/10.1145/3528233.3530699)、[Tovar et al., 2024](https://doi.org/10.1145/3687929)）。

### 4.3 色ごとの事前歪み補正

屈折率は波長に依存するので、レンズは青い光を赤い光よりも強く曲げます。追跡したレンズでは 45° の位置で、赤は緑より 0.6% 中心寄りに、青は 0.7% 外側に見えます。両者の間隔は 23 分角、25 PPD で 9.5 表示画素になり、はっきり見える色の縁取りになります。補正にはチャンネルごとに 1 つの関数 $D\_c(\mathbf p) = \gamma\_c D(\mathbf p)$ を使います。ここでは赤が $\gamma=0.994$、緑が 1、青が 1.007 です。こうして各表示画素は、赤、緑、青の値をアイバッファのわずかに異なる 3 か所から読みます。ウィジェットでは両方の補正を手で合わせられます。ウィジェットの強いレンズでは、色のずれを 1% に誇張しています。

{% include widget.liquid name="graphics-engine-xr-lens-distortion" height="620" caption="レンズを選び、スライダーで事前歪み補正を設定します。図 1：レンズを通して見たまっすぐな格子。図 2：ディスプレイ上の事前歪み補正した格子。図 3：図 2 をレンズを通して見たもの。図 3 の線がまっすぐになるのは、$k\_1$ と $k\_2$ がレンズに一致するときだけです。色の縁取りが消えるのは、色の倍率（赤と青の $\gamma$ の 1 からの差）も一致するときだけです。" %}

### 4.4 アイバッファには何画素必要か

アイバッファは、正接の単位あたりの画素数がどこでも同じです。幅が $W$ 画素なら $f\_e = W/(r-l)$ です。軸から角度 $e$ の位置では、外向きの 1 度が正接で $(\pi/180)/\cos^2 e$ の長さにあたるので、この方向のバッファの密度は

$$
\mathrm{PPD}(e) = \frac{\pi}{180}\,\frac{f_e}{\cos^2 e}.
$$

$W=1680$ と例の FOV では、中心で 14.4 PPD、50° で 34.9 PPD になります。パネルは中心で 25 PPD で、このレンズの背後では、レンズが外側の画素を引き伸ばすため、どこでもほぼ同じ値になります。次の図は両者を比較したものです。バッファは、ユーザーが最もよく見る場所で最も粗く、端ではパネルが表示できる以上の画素を使っています。中心でパネルに合わせるにはレンダースケール 1.73 が必要で、画素数は 3 倍になります。第 6 節にはもっと良い答えがあります。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-pixel-density.svg" localized="true" caption="例のレンズと FOV、25 PPD のパネルにおける、軸から端までの 1 度あたりの画素数。正接空間で一様なアイバッファ（紫）は、中心では画素が足りず（橙の領域）、42° を超えるとディスプレイが表示できる以上の画素を持ちます（青の領域）。レンダースケール 1.2（破線）は曲線を上へずらしますが、形は変えません。" %}

## 5. 遅延とリプロジェクション

### 5.1 最新の姿勢をできるだけ遅く使う

3D ビジョン第 10 回では、ランタイムが頭部姿勢をどう予測するか、そして予測時間が長くなると誤差がどれほど速く増えるかを示しました。この予測時間は 2 か所で短縮できます。

**レイトラッチング**（late latching）。CPU は描画呼び出しを記録しますが、シェーダはビュー行列をバッファから読み、CPU は GPU が開始する直前に、このバッファをより新しい姿勢で上書きします。これで最大 1 フレーム分の遅延がなくなります（[Meta の Unity ガイド](https://developers.meta.com/vr/documentation/unity/enable-late-latching/)）。描画に使う姿勢がシミュレーションに使った姿勢と異なることになるので、カリングには少し広めの視錐台を使います。

**タイムワープ**（timewarp）。フレームの描画後、コンポジタは、ディスプレイが更新される直前に測った姿勢に合わせて、フレームを再サンプリングします。

### 5.2 タイムワープは参照方向を回転させる

$R\_{\text{render}}$ と $R\_{\text{display}}$ を 2 つの時刻における目の向きとします。どちらも目の座標系の方向を部屋の座標系へ写します。表示画素 $\mathbf p$ は、現在の目の座標系の方向 $\mathbf d = (D(\mathbf p), -1)$ に見えます。これは部屋の座標系では $R\_{\text{display}}\,\mathbf d$ であり、完成した画像の目の座標系では次のようになります。

$$
\mathbf d' = R_{\text{render}}^\top R_{\text{display}}\,\mathbf d .
$$

したがって、この画素には、完成した画像の正接位置 $(d'\_x,\, d'\_y)/(-d'\_z)$ の値を表示しなければなりません。目が回転するだけなら、目に入る光線は変わらないので、これはどの奥行きでも厳密です。レンズ補正とタイムワープを合わせても、画素と色ごとにテクスチャを 1 回参照するだけです。正接の単位では、このワープは単なる回転行列です。画素の単位では、[3D ビジョン第 10 回の 3.4 節]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})のホモグラフィ $K R K^{-1}$ になります。$K$ は正接を画素に変換し、ここでは新しい画像から古い画像へと逆向きにたどります。次のコードは、レンズを省いて、遠方の模様のテスト画像をワープします。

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

ワープは補間のノイズ程度まで誤差を取り除きますが、新しいビューには一度も描画されなかった方向も必要です。それらは端で黒いまま残ります（下の図の左上）。典型的な補正量は小さいものです。予測誤差 0.2° は 5 表示画素で、100°/s の頭の回転中に 90 Hz で 1 フレーム落とすと 1.1° です。アプリは余白（**ガードバンド**、guard band）として広めの FOV を描画できますが、各辺に 5° を加えると画素数は 43% 増えます。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-reprojection.svg" localized="true" caption="リプロジェクションには知り得ないもの。左上：右に 5° 回転した後、描画済みの画像（紫）はもはやビュー（濃い枠）を覆いきれず、覆われない帯は黒になります。破線の枠は各辺 5° の余白です。右上：目が $b$ だけ動くと、手前の物体に隠れていた壁の一部が現れます。下：25 PPD でのこの穴の幅（表示画素）。線は式による値で、点は 1 行の画素を深度とともにワープして数えたものです。" %}

### 5.3 並進には深度が必要

純粋な回転はまれです。首は目より後ろにあるので、頭を回すと必ず目も移動します。目が横に $b$ だけ動くと、深度 $z$ の点は正接の単位で $b/z$ ずれますが、どんな回転でもこれは再現できません。$b=1$ cm（頭が 0.5 m/s で 20 ms 動く場合）、$z=0.6$ m では、誤差は 24 表示画素です。**ポジショナルリプロジェクション**（positional reprojection）は深度バッファを読み、画素ごとにそれぞれの量だけ移動します。OpenXR では、アプリがメインのレイヤーに深度バッファを添付し（`XR_KHR_composition_layer_depth`）、ランタイムはそれを利用できます。

深度があってもすべては解決しません。深度 $z\_2$ の壁の手前にある深度 $z\_1$ の物体の縁では、物体は $b/z\_1$、壁は $b/z\_2$ だけずれます。その間に幅

$$
g = b\left(\frac{1}{z_1}-\frac{1}{z_2}\right)
$$

の穴が開き、そこには何も描かれていません（**ディスオクルージョン**、disocclusion）。$z\_1=0.6$ m、$z\_2=3$ m、$b=1$ cm では $g = 0.0133$、つまり 19 表示画素です（上の図の右上と下）。通常の対処は、背景を穴の中へ引き伸ばすか、ぼかして埋めることです。ガラス、煙、反射は 1 つの画素に複数の深度が混ざっていて、どれか 1 つのずれ量で正しく扱うことはできません。

{% include widget.liquid name="graphics-engine-xr-timewarp" height="640" caption="画面をドラッグして頭を回し、スライダーで横に移動します。そのまま表示した古いフレーム、回転のみの再投影、深度を使う再投影を比べてください。黒は一度も描画されなかった方向、マゼンタは穴を示します。ライブモードでは頭が自動で動き、遅延のスライダーでフレームの古さを設定します。姿勢予測はありません。" %}

### 5.4 スペースワープ：1 フレームおきに外挿で作る

タイムワープが補正するのは頭の動きで、物体の動きではありません。モーションスムージング（motion smoothing）とも呼ばれる**スペースワープ**（spacewarp）は後者を加えます。アプリはリフレッシュレートの半分で描画します。各フレームとともに、画素ごとの深度と**モーションベクトル**（motion vector）、つまり前の描画フレームからの変位も書き出します。どちらも低解像度で十分です。コンポジタはこれらを使い、中間のフレームのために画素を前へ進めます。描画フレームの間隔を $T$、ある点の位置を $x(t)$ とします。中間のフレームには $x(t+T/2)$ が必要で、外挿は次のようになります。

$$
x\bigl(t+\tfrac T2\bigr) \approx x(t) + \tfrac12\bigl[x(t)-x(t-T)\bigr].
$$

速度 $v$ と加速度 $a$ を使ったテイラー展開で誤差が分かります。真の位置は $x + vT/2 + aT^2/8$ です。前のフレームでの位置は $x - vT + aT^2/2$ だったので、推定値は $x + vT/2 - aT^2/4$ になります。差は

$$
\tfrac18 aT^2 + \tfrac14 aT^2 = \tfrac38\,aT^2 .
$$

描画した 2 フレームの間を補間すれば誤差はこの 3 分の 1 の $aT^2/8$ になりますが、後のフレームを待たなければならないので、少なくとも $T/2$ の遅延が加わります。PC のフレーム生成はこれを受け入れていますが（[グラフィックスエンジン第 06 回の第 2 節]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})）、ヘッドセットでは受け入れられません。

例として、手が 1 秒に 1 回、±15 cm の幅で振れるとすると、最大速度は 0.94 m/s、最大加速度は 5.9 m/s² です。72 Hz のディスプレイで毎秒 36 フレームを描画すると、$T=27.8$ ms です。中間では、フレームを繰り返すと手の位置が最大 13.1 mm ずれ、外挿では最大 1.7 mm です。0.5 m の距離から見ると、それぞれ 37 表示画素と 5 表示画素になります。次の図は、この動きと誤差を示しています。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-spacewarp.svg" localized="true" caption="上：毎秒 36 フレームで描画した、動く手（黒）。間のリフレッシュでは、古い位置（赤）か外挿した位置（紫）が表示されます。外挿した位置は真の曲線の近くに保たれます。下：中間フレームの最大誤差。外挿や補間ではフレームレートの 2 乗に反比例して減りますが、古いフレームを繰り返す場合は 1 乗にしか反比例しません。" %}

Meta の Application SpaceWarp は、[最初のテスト](https://developers.meta.com/vr/blog/introducing-application-spacewarp/)で、アプリが使える計算時間を最大 70% 増やしました。OpenXR は 2025 年 2 月からベンダー共通の拡張 `XR_EXT_frame_synthesis` を提供していて、Meta の以前の `XR_FB_space_warp` は 2026 年 3 月に非推奨となりました（[SDK の変更履歴](https://github.com/KhronosGroup/OpenXR-SDK-Source/blob/main/CHANGELOG.SDK.md)）。この手法からは 2 つの弱点が生じます。動く物体の後ろに穴が開くことと、透明な面には 2 つの動きが必要なのに画素は 1 つしか保持できないことです（[Meta のガイド](https://developers.meta.com/vr/documentation/native/android/os-app-spacewarp/)）。Meta が PC 向けに出した最初の版は、アプリからベクトルを受け取らず、画像そのものから動きを推定しなければならなかったので、繰り返し模様や急な明るさの変化にも惑わされました（[ブログ](https://developers.meta.com/vr/blog/asynchronous-spacewarp/)）。[ExtraNet](https://doi.org/10.1145/3478513.3480531) や [GFFE](https://doi.org/10.1145/3687923) などの学習ベースの外挿は、穴とシェーディングに取り組んでいます。

## 6. 中心窩レンダリング

### 6.1 目が使える画素はどれだけか

人がはっきり見えるのは、視線の周りの数度にあたる**中心窩**（fovea）だけです。視線と見ている方向の間の角度を**偏心度**（eccentricity）$e$ と呼びます。目が解像できる最も細かい模様は、明線 1 本と暗線 1 本を合わせた幅である周期（度）で表します。線形モデルが実験とよく合います。

$$
\omega(e) = \omega_0 + m\,e .
$$

典型的な値は、中心窩で $\omega\_0 = (1/48)^\circ$（[Krajancich et al., 2023](https://doi.org/10.1145/3592406)）、$m$ は 0.022 から 0.0275 の間です（[Guenter et al., 2012](https://doi.org/10.1145/2366145.2366183)）。1 周期には 2 画素が必要なので、目が使えるのは 1 度あたり最大 $2/\omega(e)$ 画素です。$e=20^\circ$ では周期は $\omega=0.46^\circ$ で、4.3 PPD あれば足ります。密度 $\rho$（PPD）のディスプレイが制約になるのは、次の範囲の内側だけです。

$$
e^* = \frac{2/\rho - \omega_0}{m},
$$

$\rho=25$ の Quest 3 では 2.7°、37 PPD の Meta VR Glasses では 1.5° です（[Compare devices](https://developers.meta.com/vr/essentials/compare-devices/)、下の図の上段）。それより外側には、目が使える以上の画素があります。この直線は控えめな見積もりで、約 8° を超えると実際の視力はさらに速く低下します（[Jabbireddy et al., 2022](https://arxiv.org/abs/2205.04529)）。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-acuity.svg" localized="true" caption="上：目が使える 1 度あたりの画素数（$m$ が 0.022 の場合が線、0.0275 の場合が帯の下端）と、2 つのヘッドセットの密度。下：視線（赤い十字）の周りに 5° の余裕を取った場合に、25 PPD のアイバッファの各部分で選ばれるシェーディングレート。画像の 93% では、4×4 画素のセルが 1 回のシェーダ呼び出しを共有します。" %}

### 6.2 節約量の積分

アイバッファの画素のうち、何画素が 1 つのサンプルを共有できるでしょうか。中心でのバッファの密度を $\rho$ とし、視線は正面を向いているとします。このバッファは正接の単位あたり $180\rho/\pi$ 画素を持ちます。角度 $e$ にある正接平面上の小さな面積 $dx\,dy$ が張る立体角は $\cos^3 e\;dx\,dy$ です。距離が $1/\cos e$ 倍になる効果は 2 乗で効き、さらに面は $e$ だけ傾いているからです。目に必要なのは、一辺 $\omega/2$ の正方形あたり 1 サンプルです。したがって、1 サンプルあたりの画素数は

$$
A(e) = \Bigl(\frac{\rho\,\omega(e)}{2}\Bigr)^2\frac{1}{\cos^3 e}.
$$

$e=20^\circ$、$\rho=25$ で確かめると、$(25\cdot0.461/2)^2/0.83 = 40$ 画素／サンプルです。$A<1$ の場所ではバッファが粗すぎるので、すべての画素をシェーディングします。シェーディングの仕事量は、次の係数の分だけ減ります。

$$
G = \frac{\iint dx\,dy}{\iint dx\,dy\,/\max(1, A)} .
$$

これを現実的にするには、2 つの補正が必要です。ハードウェアが提供するレートは少数で、ここではシェーダ呼び出し 1 回あたり 1、2、4、8、16 画素とします。また、視線は正確には分からないので、$e$ を $\max(0, e-\delta)$ に置き換えて、余裕（マージン）$\delta$ の範囲までは完全な品質を保ちます。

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

教訓は 2 つです。効果を決めるのはマージンです。**アイトラッキング型**（eye-tracked）の中心窩レンダリングは小さなマージンで済みますが、**固定型**（fixed）は視線が分からないので、ユーザーが頭を動かさずに 20° 横を見る場合を見込む必要があります。そして、中心窩レンダリングは時間の代わりに品質を買うこともできます。中心でパネルに一致する（25 PPD）バッファを 10° のマージンで使うと、片眼あたりのシェーディングは 1.06 Mpx です。中心窩レンダリングなしの既定の Quest 3 のバッファは約 3 Mpx かかるのに、中心は 14.4 PPD しかありません。

これらの係数が数えているのはシェーダ呼び出しだけです。GPU 時間のうち画素シェーディングの割合を $\phi$ とすると、フレーム全体は $1/(1-\phi+\phi/G)$ 倍速くなります。$\phi=0.6$、$G=8.6$ では 2.1 倍で、2.5 倍を超えることはありません（次の図の右）。Meta は、画素処理の重いアプリで、固定型の中心窩レンダリングにより毎秒のフレーム数が最大 25% 増えると報告しています（[Foveated rendering](https://developers.meta.com/vr/essentials/fixed-foveated-rendering/)）。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-foveation-savings.svg" localized="true" caption="左：シェーダ呼び出しの削減率 $G$ は、視線の周りのマージンが大きくなると急速に下がります（中心の密度が 2 通りの場合）。右：画素シェーディングの割合 $\phi$ ごとの、GPU フレーム全体の高速化率。画素処理が 60% の場合、削減率が約 8 を超えてもほとんど効果は増えません。" %}

### 6.3 ハードウェアの対応

- **可変レートシェーディング**（variable-rate shading、`VK_KHR_fragment_shading_rate`）：1 回のシェーダ呼び出しが 1×1 から 4×4 画素を覆います。レートは描画呼び出し、プリミティブ、画面領域の単位で選べます。カバレッジと深度は画素ごとに計算されるので、エッジは鮮明なままです。
- **フラグメント密度マップ**（fragment density map、`VK_EXT_fragment_density_map`）：小さな画像で領域ごとの望ましい密度を指定すると、タイルベース GPU はタイル全体を低い解像度で描画します。これはメモリ転送量も節約します。
- **クアッドビュー**（quad views）：アプリは片眼あたり、広くて粗い画像と、小さくて鮮明な差し込み画像の計 4 枚を描画します。OpenXR 仕様は Varjo Aero を例に挙げていて、片眼あたり 14.75 Mpx の代わりに 3.5 Mpx で済みます。代償は、ジオメトリ処理が 2 ビューではなく 4 ビュー分になることです。

粗いシェーディングには注意深いフィルタリングが必要です。周辺視野は細部をあまり見分けませんが、ちらつきやコントラストの低下には気づきます（[Patney et al., 2016](https://doi.org/10.1145/2980179.2980246)）。

### 6.4 視線は新しくなければならない

目は**サッカード**（saccade）と呼ばれる高速な跳躍運動で、点から点へと移ります。鮮明な領域が遅れて届くと、ユーザーは新しい注視点でぼけを目にします。[Albert et al. (2017)](https://doi.org/10.1145/3127589) の研究では、アイトラッキングの追加遅延が 20〜40 ms ならほとんど害はなく、80〜150 ms では許容できる中心窩レンダリングの度合いが明らかに小さくなりました。著者らは、合計 50〜70 ms までは許容できるとしています。Meta は Quest Pro のテストアプリで、エンドツーエンドで 46〜57 ms を測定しました（[ブログ](https://developers.meta.com/vr/blog/save-gpu-with-eye-tracked-foveated-rendering/)）。同社の[製品一覧表](https://developers.meta.com/vr/essentials/compare-devices/)では、アイトラッキングは Meta VR Glasses にはありますが Quest 3 と 3S にはないので、後者では中心窩レンダリングは固定型のままです。[ホームページの中心窩レンダリングのデモ]({{ '/' | relative_url }}#lab)は、カーソルを視線に見立ててこの原理を示します。

## 7. モバイルのタイルベース GPU のフレーム予算

### 7.1 バイト数を数える

**タイルベース**（tiled）GPU は、まず頂点シェーダを実行して、三角形を画面のタイルに振り分けます（**ビニング**、binning）。次に、オンチップメモリでタイルごとに描画し、完成したタイルをメインメモリに書き出します。メインメモリの読み出しはタイルメモリの読み出しより約 10 倍遅く（[Meta のガイド](https://developers.meta.com/vr/documentation/native/android/gpu-impaired-algorithms/)）、すべての転送は電力を消費します。したがって、注視すべき予算は、チップの境界を越える画素あたりのバイト数です。両眼では $2\cdot1680\cdot1760 = 5.91$ Mpx です。次の 4 つのレンダラを考えます（次の図にも示しています）。

- **4×MSAA を使うフォワードレンダリング**（MSAA はマルチサンプルアンチエイリアス：画素あたり 4 つの色と深度のサンプル）。サンプルはチップ上に留まり、平均した色の 4 バイトだけが書き出されます。1 フレームあたり 23.7 MB、90 Hz では 2.1 GB/s です。
- **その上に HDR のポスト処理パスを 1 つ追加。** ハイダイナミックレンジ（HDR）の色 8 バイトを書き出し、読み戻し、4 バイトの結果を書き出します。転送量は 5 倍です。
- **MSAA のサンプルを保存し、後のパスで平均する。** 4 バイトのサンプル 4 つを書き出し、読み戻し、4 バイトの結果を書き出します。転送量は 9 倍です。
- **ポスト処理パス付きのディファードシェーディング**（[グラフィックス第 11 回の第 1 節]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})）。20 バイトの G バッファと 8 バイトの HDR 画像をそれぞれ書き出して読み戻し、さらに 4 バイトの結果を書き出します。1 フレームあたり 355 MB、32 GB/s です。

{% include blog_figure.liquid path="assets/img/blog/graphics-engine/07-tiled-budget.svg" localized="true" caption="レンダースケール 1.0 の Quest 3 の両眼分のアイバッファについて、4 つのレンダラのメインメモリ転送量。違いはタイルメモリの外へ出て読み戻されるものだけから生じます。シェーディングの量は数えていません。" %}

### 7.2 避けるべきこと

- **全画面のポスト処理パス**（ブルーム、被写界深度、スクリーンスペース反射など）。転送量がかかるうえ、Quest では、中心窩レンダリングと MSAA は、アプリがスワップチェーンの画像に直接描画している間しか機能しません（同じガイド）。トーンマッピングはマテリアルシェーダの最後で、またはタイル内に留まるサブパスで行いましょう。
- **テンポラルアンチエイリアス。** ポスト処理パスと、片眼ごとの履歴画像が 1 枚増えます。ぼけやゴースト（[グラフィックス第 11 回の第 6 節]({{ '/blog/2026/graphics-11-real-time-rendering-techniques/' | relative_url }})）はレンズで拡大され、しかも頭は決して静止しません。[Meta が推奨している](https://developers.meta.com/vr/documentation/native/android/gpu-improved-algorithms/)のは 4×MSAA で、タイルベース GPU では安価です。
- **オーバードロー。** 透明なレイヤーは、1 枚ごとに画素を再びシェーディングします。不透明な物体は手前から奥の順に描き、煙や植物は小さく保ちます。
- **多すぎる頂点。** 頂点シェーダは 1 フレームに少なくとも 2 回実行されます。ビニングで 1 回、そして三角形がかかる各タイルでもう 1 回ずつです。

### 7.3 動的解像度

負荷はシーンによって変わりますが、リフレッシュレートは変わりません。そこでレンダースケール $\sigma$ を調整します。$t\_{\text{gpu}}$ を測定した GPU 時間、$t\_{\text{fix}}$ を解像度に依存しない部分、$B$ を予算とします。画素の処理量は $\sigma^2$ に比例するので、

$$
\sigma_{\text{new}} = \sigma\,\sqrt{\frac{B - t_{\text{fix}}}{t_{\text{gpu}} - t_{\text{fix}}}} .
$$

例：11.1 ms のうち 2 ms をコンポジタのために確保すると、$B=9.1$ ms です。$\sigma=1$ で GPU は 10.4 ms を要し、そのうち 3.2 ms が固定分です。すると $\sigma\_{\text{new}} = \sqrt{5.9/7.2} = 0.905$ となり、バッファは約 1520 × 1590、画素数は 18% 減ります。測定値は数フレーム前のものなので、1 フレームあたりの変化量は制限します。メモリを再確保する必要はありません。アプリはスワップチェーン画像の一部に描画し、その矩形を提出します（2.1 節の `subImage`）。WebXR は `recommendedViewportScale` で推奨値を示します。

## 8. 複合現実：パススルーとオクルージョン

パススルー（passthrough）モードでは、ランタイムがアプリのレイヤーの背後に、部屋のカメラ映像を表示します。OpenXR にはそのためのブレンドモード `XR_ENVIRONMENT_BLEND_MODE_ALPHA_BLEND` があり、ランタイムが対応していれば、2.1 節のループの `OPAQUE` をこれに置き換えます。アプリは部屋を見せたい場所の不透明度を $\alpha=0$ のままにし、コンポジタはカメラ映像を重み $1-\alpha$ で加えます。アプリはさらに、実物の後ろにある仮想物体を隠さなければなりません。各フラグメントの深度 $z$ を、センサーで測った深度 $z\_{\text{room}}$ と比較し、色と不透明度に $\operatorname{clamp}\bigl((z\_{\text{room}} - z)/\varepsilon + \tfrac12,\,0,\,1\bigr)$ を掛けます。数センチメートルの遷移幅 $\varepsilon$ が、粗い部屋の深度のノイズを隠します。この深度がどこから来るのか、なぜその誤差が目に見えるのかは、[3D ビジョン第 10 回の第 5 節]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})の話題です。

## 試してみよう

1. レンズのウィジェットで、図 3 がまっすぐになる事前歪み補正を見つけてください。次に、色の倍率だけを変えて、拡大表示している格子点を観察してください。
2. タイムワープのウィジェットで、まず頭を回すだけ、次に横に移動するだけを試してください。それぞれの場合にどのワープが破綻し、穴はどこにできるでしょうか。
3. ヘッドセットで [WebXR samples](https://immersive-web.github.io/webxr-samples/) を開き、`view.projectionMatrix` の 4 つの成分 $P\_{00}, P\_{02}, P\_{11}, P\_{12}$ を出力して、各目の FOV の角度を計算してください。配列は列ごとに格納されているので、要素 0、8、5、9 がこれに当たります。

## 代表的な論文

| 論文 | 掲載先 | 年 | リンク | 意義 |
| --- | --- | --- | --- | --- |
| Mark, McMillan & Bishop, Post-Rendering 3D Warping | I3D | 1997 | [doi](https://doi.org/10.1145/253284.253292) | 完成したフレームを深度を使ってワープし、穴の埋め方を研究 |
| van Waveren, The Asynchronous Time Warp for Virtual Reality on Consumer Hardware | VRST | 2016 | [doi](https://doi.org/10.1145/2993369.2993375) | コンポジタがアプリと独立に毎リフレッシュをワープする方法 |
| Pohl, Johnson & Bolkart, Improved Pre-Warping for Wide Angle, Head Mounted Displays | VRST | 2013 | [doi](https://doi.org/10.1145/2503713.2503752) | 事前歪み補正のフィルタリングを改良して画像を鮮明に |
| Toth, Nilsson & Akenine-Möller, Comparison of Projection Methods for Rendering Virtual Reality | HPG | 2016 | [doi](https://doi.org/10.2312/hpg.20161202) | 複数の小さな投影により、4.4 節の無駄な画素を回避 |
| Guan et al., Perceptual Requirements for Eye-Tracked Distortion Correction in VR | SIGGRAPH Conference Papers | 2022 | [doi](https://doi.org/10.1145/3528233.3530699) | 視線に依存するレンズ補正に必要な精度を調べたユーザー実験 |
| Guenter et al., Foveated 3D Graphics | ACM TOG (SIGGRAPH Asia) | 2012 | [doi](https://doi.org/10.1145/2366145.2366183) | 線形の視力モデル。デスクトップディスプレイで 5〜6 倍の高速化（著者らの結果） |
| Patney et al., Towards Foveated Rendering for Gaze-Tracked Virtual Reality | ACM TOG (SIGGRAPH Asia) | 2016 | [doi](https://doi.org/10.1145/2980179.2980246) | 周辺視野で安定し、コントラストを保つフィルタリング |
| Albert et al., Latency Requirements for Foveated Rendering in Virtual Reality | ACM TAP | 2017 | [doi](https://doi.org/10.1145/3127589) | ユーザーが許容できるアイトラッキング遅延の大きさ |
| Friston, Ritschel & Steed, Perceptual Rasterization for Head-Mounted Display Image Synthesis | ACM TOG (SIGGRAPH) | 2019 | [doi](https://doi.org/10.1145/3306346.3323033) | 1 回のラスタパスで、画素ごとに表示時刻を持つ、中心窩対応でレンズ歪みを含む画像を描画 |
| Kaplanyan et al., DeepFovea: Neural Reconstruction for Foveated Rendering and Video Compression Using Learned Statistics of Natural Videos | ACM TOG (SIGGRAPH Asia) | 2019 | [doi](https://doi.org/10.1145/3355089.3356557) | 少数のサンプルから周辺視野をネットワークで再構成 |
| Guo et al., ExtraNet: Real-Time Extrapolated Rendering for Low-Latency Temporal Supersampling | ACM TOG (SIGGRAPH Asia) | 2021 | [doi](https://doi.org/10.1145/3478513.3480531) | 穴の部分を新たにシェーディングする学習ベースのフレーム外挿 |
| Wu et al., GFFE: G-buffer Free Frame Extrapolation for Low-latency Real-time Rendering | ACM TOG (SIGGRAPH Asia) | 2024 | [doi](https://doi.org/10.1145/3687923), [arXiv](https://arxiv.org/abs/2406.18551) | 新しいフレームの G バッファを使わない外挿 |

## 学習リソース

- S. M. LaValle, [*Virtual Reality*](https://lavalle.pl/vr/)、ビジュアルレンダリングを扱う第 7 章（無料のオンライン版）。
- Stanford [EE267: Virtual Reality](https://web.stanford.edu/class/ee267/)：光学、ステレオ、事前歪み補正を、学生が自分で組み立てるヘッドセットとともに学ぶ講義。
- Khronos [OpenXR Tutorial](https://openxr-tutorial.com/)：OpenXR アプリをゼロから、章ごとに作るチュートリアル。
- [WebXR samples](https://immersive-web.github.io/webxr-samples/)：ヘッドセットのブラウザで動く小さなページ集。
- [Monado](https://monado.freedesktop.org/)：オープンソースの OpenXR ランタイム。本記事の後で、そのコンポジタを読んでみてください。

## 演習

1. $y$ 軸が下向きで深度範囲が 0 から 1 の場合の `projection_vulkan` を書いてください。左上の隅、近クリップ面、遠クリップ面は、それぞれ NDC のどの位置になりますか。

   <details markdown="1"><summary>ヒント</summary>

   2 行目の $u$ と $d$ を入れ替え、3.2 節の深度の行を使います。左上の隅は $(-1,-1)$、近クリップ面は深度 0、遠クリップ面は深度 1 に写るはずです。

   </details>

2. 頭が 200°/s で回転していて、アプリが 72 Hz で 1 フレーム落とします。補正量はどれくらいで、ビューのどれだけが黒くなり、それを隠すマージンには画素数でどれだけのコストがかかりますか。

   <details markdown="1"><summary>ヒント</summary>

   角度は $200/72 = 2.8^\circ$ です。`timewarp` を使うと、右に回転した後は左の画像の約 5%、左に回転した後は約 7% が黒くなります。左に回る場合は、左目の視野がより外側まで届くためです。コストは、4 つの角度をすべて 2.8° 広げて $(r-l)(u-d)$ を比較します。画素数は約 22% 増えます。

   </details>

3. `lens`、4.3 節の色の倍率、`timewarp` を 1 つの関数にまとめ、最終的な表示画像を計算してください。表示画素 1 つにつき、テクスチャの読み出しは何回必要ですか。

   <details markdown="1"><summary>ヒント</summary>

   チャンネルごとに、表示位置 $\mathbf p$ から始めて、$\gamma\_c D(\mathbf p)$ を方向の最初の 2 成分、−1 を第 3 成分とし、回転してから割り算します。色ごとに 1 回、合計 3 回の読み出しです。

   </details>

4. 過去の 3 フレームを通る放物線を使って、5.4 節の外挿を改良してください。振れる手の誤差はどれくらいになりますか。また、ランタイムがそれでも単純な版を選ぶ可能性があるのはなぜでしょうか。

   <details markdown="1"><summary>ヒント</summary>

   $x(t)$、$x(t-T)$、$x(t-2T)$ の重みは $15/8$、$-10/8$、$3/8$ です。最大誤差は 1.71 mm から 0.25 mm に下がります。しかし、位置に含まれる独立なノイズは 1.6 倍ではなく 2.3 倍に増幅され、急停止時のオーバーシュートが大きくなり、穴はさらに古いフレームから埋めなければなりません。

   </details>

グラフィックスエンジンのシリーズは、ひとまずこの回で終わりです。ヘッドセットのループのもう半分を見るには、[3D ビジョン第 10 回]({{ '/blog/2026/3d-vision-10-3d-vision-for-ar-vr/' | relative_url }})へ進んでください。
