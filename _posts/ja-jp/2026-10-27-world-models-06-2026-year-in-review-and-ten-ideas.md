---
layout: post
title: "2026 年の世界モデル：トップ会議の研究の 1 年と、推し進める価値のある 10 のアイデア"
date: 2026-10-27 15:06:00+0900
description: "NeurIPS 2025 から SIGGRAPH Asia 2026 までの約 200 本の世界モデル論文を、正確な出版状況とともに 10 の方向に分類したサーベイです。続いて 8 つのトレンドと未解決の課題を整理し、根拠、最初の実験、リスクを添えた 10 の研究アイデアを提案します。"
categories: world-models
tags: [world-models, survey, research-ideas, evaluation, memory]
series: world-models
series_order: 6
toc:
  sidebar: left
related_posts: false
---

## なぜこの記事か

本シリーズの第 1〜5 回では、この分野を基礎から組み立ててきました。モデルベース強化学習（model-based RL）と Dreamer（[第 1 回]({{ '/blog/2026/world-models-01-what-is-a-world-model/' | relative_url }})）、生成モデルの道具箱（[第 2 回]({{ '/blog/2026/world-models-02-generative-modeling-foundations/' | relative_url }})）、動画世界シミュレータ（[第 3 回]({{ '/blog/2026/world-models-03-video-world-simulators/' | relative_url }})）、明示的な 3D・4D 世界（[第 4 回]({{ '/blog/2026/world-models-04-3d-and-4d-world-generation/' | relative_url }})）、そして JEPA、評価、未解決の課題（[第 5 回]({{ '/blog/2026/world-models-05-jepa-evaluation-and-open-problems/' | relative_url }})）です。各回の最後には arXiv をもとに書いた「2025〜2026 年の進展」の節がありましたが、当時、その研究の大半はまだプレプリント（preprint）でした。学会のサイクルが一巡した今、それらの研究は査読を経て出版され、いくつかについては反対の結果も報告されています。本記事はこの 1 年を全体として読み、2 つの問いを立てます。**2025 年 12 月から 2026 年 12 月までにトップ会議は何を採択したのか、そして今なお取り組む価値があるのは何か**です。後半では 10 の研究アイデアを提案し、それぞれについて、動機となる論文と、そのアイデアの先を越す（scoop する）おそれのある最も近い研究を挙げます。基礎は繰り返しません。以前の回で導いた概念には、本文からリンクします。

## 前提知識

- 本シリーズの第 1〜5 回。特に、第 3 回の記憶の系統、第 4 回の明示的表現とピクセルのトレードオフ、第 5 回の評価に関する 5 つの問いと 8 つの未解決の課題。
- 基本的な統計：相関、信頼区間（confidence interval）、制御変量（control variate）。
- グラフィックス寄りのアイデアについては、3D ガウシアンスプラッティング（3D Gaussian Splatting、[ニューラルレンダリング第 4 回]({{ '/blog/2026/neural-rendering-04-3d-gaussian-splatting/' | relative_url }})）と位置ベースの布シミュレーション（position-based cloth、[グラフィックス第 7 回]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})）。

## 1. 論文の選び方と確認方法

**日付：2026 年 12 月 3 日時点。** 以下の内容はすべて、この日の時点での文献の状況です。

**範囲。** 6 つの調査（sweep）で、機械学習の発表先（2 つの調査：ICLR、ICML、NeurIPS、TMLR）、ビジョンの発表先（CVPR、ECCV、WACV、AAAI）、グラフィックスの発表先（SIGGRAPH、SIGGRAPH Asia、Eurographics、ACM TOG）、ロボティクスの発表先（RSS、CoRL、ICRA、IROS）、そして企業の技術レポート（technical report）と影響力のあるプレプリントを調べました。各調査で約 35 本ずつを残し、**合計 209 件：世界モデルの論文 204 本と、文脈として残したグラフィックス論文 5 本**になりました。3DV 2026 と Science Robotics も調べましたが、中心的な論文は見つかりませんでした。TPAMI と IJCV の論文は含まれていません。

**件数は発表先の統計ではありません。** これは本サーベイで扱う論文の数です。21 件とある発表先は、調査担当者が重要と判断した論文を少なくともそれだけ発表した、という意味にすぎません。

**ステータスの表記。** 本ブログの規則に従い、すべての研究に次の 3 つのラベルのいずれかを付けます。

- *出版済み（発表先、年）*：論文が論文集（proceedings）または発表先のオープンアクセスのライブラリに収録されている。
- *採択（発表先、年）*：著者または発表先が採択を明記しているが、上記の日付の時点で論文集の項目がまだ公開されていない。
- *プレプリント（arXiv の ID、月）*：それ以外のすべて。企業の技術レポートも含む。

209 件のうち、出版済みが 126 件、採択が 53 件、プレプリントが 30 件です。

**確認の方法。** タイトル、著者リスト、初回投稿日は arXiv API から読み取りました。発表先のラベルは、アクセスできた場合は論文集（ICML 2026 は PMLR 第 306 巻、NeurIPS 2025 の論文集、CVPR 2026 と WACV 2026 は CVF のオープンアクセス、ACM と RSS の論文は DOI）から、それ以外は著者による arXiv のコメント欄から取りました。口頭発表（oral）とスポットライト（spotlight）は、著者の arXiv コメントに記載がある場合に限って記しています。次の 2 種類の確認は、より弱いものです。

- ECCV 2026、CoRL 2026、ICRA 2026、IROS 2026 のラベルは、著者の arXiv コメントか、カメラレディ版（camera-ready）のフッターに基づき、ECCV の論文で Springer の DOI を示したものは、その DOI にも基づきます。ICLR 2026 のラベルは、発表先が記載されている場合は著者の arXiv コメント、カメラレディ版のヘッダー、コードリポジトリに基づき、それ以外の場合は DBLP または Semantic Scholar と照合した OpenReview のミラーに基づきます。以下で名前を挙げる ICLR 2026 の論文は、いずれも学会のサイトか論文集にも載っています（検索結果で確認）。OpenReview へのリンクは、著者自身の引用か、そのミラーから取ったものです。openreview.net にアクセスできなかったためです。SIGGRAPH Asia 2026 のいくつかの論文については、まだ DOI が見つかっていません（*採択* と表記）。
- LeWorldModel、Fast-WAM、Solaris（NeurIPS 2026）については、採択が arXiv に記載されていません。NeurIPS 2026 の学会サイト（ポスターのページとスケジュール。検索結果で確認）と、上記の OpenReview のミラーに基づいています。

**数値。** すべての数値は、著者が自身の設定で報告したものです。本文で同じ研究によるものと述べていない限り、異なる論文の数値は比較できません。

## 2. 1 年の概観

### 2.1 10 の方向

各論文には主な方向を 1 つ割り当てました。表では、件数を発表先の種類ごとにも分けています（個々の発表先は下の図を参照してください）。

| 方向 | 論文数 | 機械学習 | ビジョン | グラフィックス | ロボティクス | プレプリント |
| --- | --- | --- | --- | --- | --- | --- |
| インタラクティブ（プレイ可能）な動画世界モデルと制御信号 | 21 | 9 | 4 | 2 | 0 | 6 |
| 記憶（memory）、長期的な一貫性、ドリフト（drift） | 25 | 10 | 8 | 4 | 0 | 3 |
| 明示的な 3D/4D 世界生成 | 30 | 4 | 7 | 18 | 0 | 1 |
| 潜在・JEPA 型の世界モデル、モデルベース強化学習、プランニング | 24 | 17 | 1 | 0 | 3 | 3 |
| ロボット学習：世界行動モデル（world action model）、想像（imagination）の中での強化学習、データエンジン（data engine） | 42 | 10 | 1 | 0 | 27 | 4 |
| 自動運転の世界モデル | 10 | 4 | 4 | 0 | 1 | 1 |
| 物理的・因果的な忠実さ | 12 | 1 | 6 | 2 | 1 | 2 |
| 評価とベンチマーク | 27 | 12 | 3 | 0 | 3 | 9 |
| 効率、蒸留（distillation）、トークナイザ | 4 | 2 | 1 | 1 | 0 | 0 |
| 理論、解釈可能性（interpretability）、記号的・コードによる世界モデル | 9 | 7 | 1 | 0 | 0 | 1 |

{% include blog_figure.liquid path="assets/img/blog/world-models/06-year-at-a-glance.svg" localized="true" width="100%" caption="本サーベイの世界モデル論文 204 本を、発表先（行。コミュニティごとにまとめています）と主な方向（列）で分けた図です。各論文は 1 回だけ数えています。右のバーは各発表先の論文を、出版済み、採択（2026 年 12 月 3 日時点で論文集に未収録）、プレプリントに分けたものです。下の行は各方向の合計と、その方向を副の方向とする論文も含めた合計です。濃いブロックに注目してください。明示的な 3D/4D 世界はグラフィックスの発表先に（30 本中 18 本）、ロボット学習はロボティクスの発表先に（42 本中 27 本、CoRL 2026 だけで 15 本）、潜在・JEPA の研究は機械学習の発表先に（24 本中 17 本）集まり、評価はプレプリントが最も多くなっています（27 本中 9 本）。物理を主な方向とする論文は 12 本だけですが、物理に関わる論文は 27 本あります。文脈として残したグラフィックス論文 5 本は除いています。これは本記事で扱う論文の数であり、発表先の統計ではありません。" %}

3 つのことが目を引きます。第 1 に、図が示すとおり、**各コミュニティはそれぞれ自分の切り口で取り組んでいます**。SIGGRAPH だけを読むグラフィックスの研究者には世界モデルはシーン生成に見え、CoRL だけを読むロボット研究者には方策（policy）とシミュレータに見えます。第 2 に、**記憶はコミュニティをまたいで共有されています**。機械学習の発表先で 10 本、ビジョンの発表先で 8 本、グラフィックスの発表先で 4 本の論文が記憶を主な方向としています。インタラクティブ動画（9、4、2 本）と明示的な世界（4、7、18 本）も 3 つすべてに現れますが、それぞれ 1 つのコミュニティに偏っています。第 3 に、**効率は見出しではなくなりました**。効率を主な主張とする論文は 4 本で、ほかに 11 本が副の方向として挙げています。評価はプレプリントの割合が最も大きく（27 本中 9 本）、つまり測定の道具のほうが、それが測るシステムより新しいのです。

### 2.2 発表先

| 発表先 | 扱った論文数 | 発表先 | 扱った論文数 |
| --- | --- | --- | --- |
| NeurIPS 2025 | 16 | SIGGRAPH Asia 2025 | 5 |
| ICLR 2026 | 18 | Eurographics 2026 | 2 |
| ICML 2026 | 19 | SIGGRAPH 2026 | 7 |
| NeurIPS 2026 | 21 | SIGGRAPH Asia 2026（Technical Communication 1 本を含む） | 13 |
| TMLR 2026 | 2 | RSS 2026 | 10 |
| CVPR 2026（Findings 1 本を含む） | 22 | CoRL 2026 | 21 |
| ECCV 2026 | 12 | ICRA 2026、IROS 2026 | 2 + 2 |
| AAAI 2026、WACV 2026 | 1 + 1 | arXiv のプレプリントと技術レポート | 30 |

表は世界モデルの論文 204 本を数えたものです。文脈として残したグラフィックス論文 5 本の内訳は、SIGGRAPH 2026 の論文 1 本と SIGGRAPH Asia 2026 の論文 4 本です（5 本のうち 3 本は ACM TOG に掲載）。そのうち DAGS と S4R の 2 本は、アイデア 9 と 10 で再び登場します。

### 2.3 タイムライン

論文は、発表先に載るよりずっと前に arXiv に現れました。各論文の arXiv 初版の月で数えると、最も多い月は 2025 年 12 月（22 本）、2026 年 2 月と 3 月（20 本と 17 本）、2026 年 6 月（15 本）、そして 2025 年 10 月と 2026 年 10 月（各 14 本）です。図のステータスの積み上げが、その遅れを示しています。2025 年に初めて投稿された 76 本のうち 63 本はすでに出版済みですが、2026 年 4 月以降に投稿された 79 本のうち 59 本は、採択されたもののまだ論文集に載っていないか、プレプリントのままです。論文集だけを追う読者は、この研究の多くを、公開から数か月遅れで目にすることになります。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-timeline.svg" localized="true" width="100%" caption="arXiv 版がある 203 本について、初版（v1）の月を示した図です。上：2026 年 12 月 3 日時点のステータスで積み上げたもの。下：同じ論文を主な方向で分けたもので、色が濃いほど論文が多いことを表します。上の図は遅れのプロットとして読んでください。2025 年に初めて投稿された 76 本のうち 63 本はすでに出版済みですが、2026 年 4 月以降に投稿された 79 本のうち 59 本は、採択されたもののまだ論文集に載っていないか、プレプリントのままです。下の図では、ロボット学習の論文はまとまって現れる（2025 年 12 月に 5 本、2026 年 2 月と 3 月に 6 本と 7 本、6 月に 8 本、10 月に 6 本）一方、評価の論文は期間全体に分散しています。2026 年 12 月は途中までのデータです。" %}

2 つ目の図は、2.4 節と第 3 節で取り上げる 18 の代表的な研究を選び、それぞれを arXiv 初版の日付に置いて、現在のステータスとともに示したものです。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-landmarks.svg" localized="true" width="100%" caption="この 1 年の代表的な研究 18 件を主な方向ごとに並べ、arXiv 初版の日付に置いた図です。マーカーは 2026 年 12 月 3 日時点のステータスを、ラベルは発表先を表します。口頭発表とスポットライトは、著者の arXiv コメントに記載がある場合に限って示しています。HWM は Hierarchical Planning with Latent World Models、AIM は Action Influence Maximization、Veo World Simulator は 2.4 節の Gemini Robotics のレポートです。日付と発表先の間の遅れに注目してください。ICML 2026 と RSS 2026 の論文は 2026 年 3 月までに公開されており、最も新しい研究（2026 年 10 月）は CoRL の採択論文かプレプリントです。" %}

### 2.4 産業界のシステムとプレプリントの位置づけ

第 3〜5 回では、2026 年 11 月初めまでの企業の発表（Genie 4、Cosmos 3、Atlas、GAIA-4、Waymo World Model）を挙げました。現在では、いくつかの産業界のシステムに技術レポートがあります。技術レポートは手法を説明していますが、査読は受けていません。この表の項目はすべて**プレプリント**です。

| システム | 組織 | arXiv（月） | レポートの内容 |
| --- | --- | --- | --- |
| Cosmos 3 | NVIDIA | [2606.02800](https://arxiv.org/abs/2606.02800)（2026 年 6 月） | 2 つのタワーからなる mixture of transformers：推論器（テキストと視覚を入力し、テキストを出力）と、視覚・音声・行動の生成器。第 2 回と第 3 回も、アーキテクチャについてはこのレポートを引用しています。 |
| Interactive World Simulation with Cosmos | NVIDIA | [2611.06627](https://arxiv.org/abs/2611.06627)（2026 年 11 月） | 事後学習（post-training）のレシピ（因果的な学習、少ステップ（few-step）の蒸留、状態を持つストリーミング）。2 つのモードがあり、行動の結果を予測するか、外部のシミュレータが保持する状態をレンダリングします。 |
| Evaluating Gemini Robotics Policies in a Veo World Simulator | Google DeepMind | [2512.10675](https://arxiv.org/abs/2512.10675)（2025 年 12 月） | ロボットの行動で事後学習した Veo を使い、通常のシーン、分布外のシーン、安全性に関わるシーンで方策を評価します。 |
| SIMA 2 | Google DeepMind | [2512.04797](https://arxiv.org/abs/2512.04797)（2025 年 12 月） | ゲームをプレイするエージェントで、Genie 3 が生成した世界の中でも学習します。 |
| Matrix-Game 4.0 | Skywork AI | [2610.27999](https://arxiv.org/abs/2610.27999)（2026 年 10 月） | ゲームエンジンが状態を保持し、動画モデルがそのローポリゴンのプロキシ（proxy）をレンダリングします。 |
| LingBot-World 2.0 | Robbyant | [2607.07534](https://arxiv.org/abs/2607.07534)（2026 年 7 月） | 戦闘の行動、テキストによるイベント、複数のプレイヤーを備えた、ホライズン（horizon）に上限のないインタラクティブな世界。 |
| HY-World 2.0 | Tencent Hunyuan | [2604.14268](https://arxiv.org/abs/2604.14268)（2026 年 4 月） | 「オフライン」の世界モデル：パノラマ、計画した軌道、視点の生成を経て、フィードフォワード（feed-forward）の再構成で 3D ガウシアンにします。 |
| PAN 2 | MBZUAI | [2611.38268](https://arxiv.org/abs/2611.38268)（2026 年 11 月） | LLM が次の状態を構造化テキストとして予測し、潜在拡散モデルが対応する動画を予測します。 |
| Xiaomi Auto World Model 2.0 | Xiaomi | [2611.01677](https://arxiv.org/abs/2611.01677)（2026 年 11 月） | ストリーミング型のマルチビューの運転モデルで、再構成した静的・動的なガウシアンをコンテキストとしてフィードバックします。 |
| Dreamer 4、DreamZero | Google DeepMind、NVIDIA | [2509.24527](https://arxiv.org/abs/2509.24527)、[2602.15922](https://arxiv.org/abs/2602.15922) | 第 1 回の「進展」の節で扱いました。どちらもまだプレプリントです。 |

## 3. 10 の方向

各小節では、2026 年に何が変わったかを述べ、最も重要な研究を著者の報告とともに挙げ、その方向をこれまでの回やグラフィックス、3D ビジョンと結びつけます。

### 3.1 インタラクティブな動画世界モデル

**何が変わったか。** 第 3 回では、リアルタイムのインタラクティブな生成を、2025 年のプレプリントによる成果として紹介しました。2026 年にはそれが出版済みのベースラインになり、研究の焦点は*何を制御できるか*（複数のプレイヤー、テキストで起こすイベント）と、状態をどこに保持するかへ移りました。

- **WorldPlay**（Sun et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/sun26az.html)、[arXiv:2512.14614](https://arxiv.org/abs/2512.14614)）は、過去のフレームからコンパクトなコンテキストを組み直し、幾何的に重要な古いフレームを参照できる状態に保ちます。著者らは 720p・24 FPS のストリーミングを報告し、限界として、動画の長さが約 30 秒であることと、行動がナビゲーションに限られることを挙げています。
- **ActionParty**（Pondaven et al.、出版済み、ECCV 2026、[DOI](https://doi.org/10.1007/978-3-032-37271-0_5)、[arXiv:2604.02330](https://arxiv.org/abs/2604.02330)）は、*行動の結び付け*（action binding）、つまりどの行動がどのキャラクターのものかという問題に取り組みます。著者らによれば、主体ごとの永続的な状態トークンによって、46 の Melting Pot 環境で最大 7 人のプレイヤーを制御できます。
- **Solaris**（Savva et al.、採択、NeurIPS 2026、[arXiv:2602.22208](https://arxiv.org/abs/2602.22208)）は、同期した 1,264 万フレームでマルチプレイヤーの Minecraft モデルを学習します。著者らは、プレイヤーが互いの視界から外れると、共有されたコンテキストが失われると述べています。
- **Matrix-Game 4.0**（Zhang et al.、プレプリント、2026 年 10 月、[arXiv:2610.27999](https://arxiv.org/abs/2610.27999)）は、アーキテクチャ面で最もはっきりした転換です。軽量なエンジンがルールを実行して状態を保持し、動画モデルはレンダリングだけを行います。著者らは、RTX 5090 1 枚で 480p・60 FPS、キーを押してから表示までが 112 ms と報告しています。

**つながり。** Matrix-Game 4.0 は、シェーディングのパスを学習で置き換えたディファードシェーディング（deferred shading）です。エンジンが安価な幾何的プロキシを作り、ネットワークが見た目を埋めます（[グラフィックスエンジン第 6 回]({{ '/blog/2026/graphics-engine-06-ai-meets-graphics-engines/' | relative_url }})）。データの側では、**GameVerse**（He et al.、採択、NeurIPS 2026、[arXiv:2610.37257](https://arxiv.org/abs/2610.37257)）が、長く連続した学習用クリップが少ないために約 1 分で一貫性が崩れると論じ、この主張を検証するために 1,655 時間のゲームプレイを公開しています。

### 3.2 記憶と長期的な一貫性

**何が変わったか。** 第 3 回で紹介した 2025 年の記憶は、静的なシーンの*過去のフレームを検索*するものでした。2026 年の記憶は*構造を保存*し、第 3 回の 4 つの系統には、学習された読み出し（read-out）と、固定数のトークンに蒸留された幾何が加わりました。

これらはすべて、1 つの検索問題への答えです。記憶が項目 $m\_1, \dots, m\_N$（フレーム、点、平面、トークン）を保持し、次のチャンク（chunk）をカメラ姿勢 $P\_t$ に対して生成するとします。**手で設計した読み出し**（hand-written read-out）は、各項目を幾何的な重なりでスコア付けし、上位 $K$ 個を残します。

$$
\mathrm{score}(i) = \frac{\lvert \mathrm{vis}(m_i) \cap \mathrm{frustum}(P_t) \rvert}{\lvert \mathrm{frustum}(P_t) \rvert},
\qquad
\mathcal{C}_t = \operatorname{top-}K_i \; \mathrm{score}(i).
$$

**学習された読み出し**（learned read-out）は、スコアをアテンションで置き換えます。クエリトークン $q$ が重み $\mathrm{softmax}\_i(q^\top k\_i / \sqrt{d})$ で記憶のキー $k\_i$ にアテンションを向け、生成器はクエリだけを見ます。**明示的な 3D 記憶**（explicit 3D memory）は検索そのものをなくします。保存した幾何を $P\_t$ からレンダリングするので、$\mathcal{C}\_t$ は穴のある画像になります。3 つの方式は、何を誤りうるかが異なります。スコアの誤り、アテンションパターンの誤り、そして幾何の誤りです。

手で設計したスコアでさえ、見かけ以上に重要です。図は、カメラが回り道をしてから部屋に戻ってくる再訪のトイ例（toy example）で、4 つの検索ルールを比べたものです。最も近いカメラ姿勢で選んだフレームは、記憶が補うべき表面点の平均 19% しか見ていませんでした。壁を無視して姿勢だけから計算した視錐台（frustum）の重なりでは 57%、上の式の遮蔽（occlusion）を考慮した可視性スコアでは 80%、必要な表面を覆うようにフレームをまとめて選ぶ貪欲なルールでは 100% です。フレームごとのスコアによる上位 $K$ 個の選択は、1 つの良いフレームのほぼ重複したコピーを返すことがあります（図のクエリでは隣接する 3 フレーム）。後で述べる AnchorWeave が被覆（coverage）で検索するのはこのためです。2 つの 3D ルールはどちらも保存された幾何が正しいことを前提としていますが、生成したフレームから作った記憶はこの前提を破ります（アイデア 7）。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-memory-retrieval.svg" localized="true" width="100%" caption="記憶はどの過去フレームを検索すべきでしょうか。NumPy のトイ例です。カメラは 2 つの部屋を通って 349 フレーム歩き（点線）、出入口に戻って左の部屋をのぞき込みます。縁の濃い黄色の点が、記憶が補うべき点です。いま見えていて、以前のフレームには見えていたが、コンテキスト内の 6 フレームには見えていない点です。各ルールは以前のフレームを 3 つ検索します（ピンが位置と視線方向を示します）。最も近いカメラ姿勢はカメラの近くにあったフレームを返し、姿勢だけから計算した視錐台の重なりは、視野の円錐が壁を横切ったフレームを返します。遮蔽を考慮した可視性を使う 2 つのルールは、実際に左の部屋を見ていたフレームを見つけます。下：66 回の再訪すべてにわたって、検索したフレームが見ていた必要な点の割合で、平均は 0.19、0.57、0.80、1.00 です。2 つの 3D ルールはトイ例の真の幾何を使うので、幾何が正しい 3D 記憶にとっての上限です。" %}

- **PERSIST**（Garcin et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/garcin26a.html)、[arXiv:2603.03482](https://arxiv.org/abs/2603.03482)）は、潜在表現で表した 3D シーンをシミュレートし、そこからガイドとなるフレームをレンダリングします。エージェントの視野の外のダイナミクスも追跡しますが、3D の正解データによる教師が必要で、保持できる領域は有限です。
- **Spatia**（Zhao et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Zhao_Spatia_Video_Generation_with_Updatable_Spatial_Memory_CVPR_2026_paper.html)、[arXiv:2512.15716](https://arxiv.org/abs/2512.15716)）は静的な点群を保持し、自分が生成したフレームに SLAM を実行してそれを更新します（[3D ビジョン第 6 回]({{ '/blog/2026/3d-vision-06-visual-slam/' | relative_url }})）。**OctWorld**（Lv et al.、出版済み、ECCV 2026、[DOI](https://doi.org/10.1007/978-3-032-37595-7_16)、[arXiv:2609.03919](https://arxiv.org/abs/2609.03919)）は、生成した RGB-D を疎な八分木（octree）の TSDF に統合します。著者らは、点群キャッシュの 19.89 dB に対して 23.47 dB の再投影（reprojection）PSNR を報告しています。**Persistent Planar Memory**（He et al.、採択、NeurIPS 2026、[arXiv:2610.23795](https://arxiv.org/abs/2610.23795)）は、それぞれ 7 つのパラメータを持つ向き付きの平面を保存し、著者らによればシーンあたり約 5 MB です。
- **AnchorWeave**（Wang et al.、出版済み、ECCV 2026、[arXiv:2602.14941](https://arxiv.org/abs/2602.14941)）は逆の立場をとります。すべてを 1 つの大域的な再構成に統合するとずれが焼き込まれてしまうので、多数の局所的な記憶を保持し、被覆によって検索します。著者らは、残った誤差はやはり記憶に書き込まれ、蓄積しうると付け加えています。
- **MemLearner**（Yu et al.、出版済み、ECCV 2026、[arXiv:2606.31734](https://arxiv.org/abs/2606.31734)）は、動画トランスフォーマーの内部で読み出しを学習します。**GIM-World**（Wei et al.、採択、SIGGRAPH Asia 2026、[arXiv:2606.02436](https://arxiv.org/abs/2606.02436)）は、履歴を固定数のトークンに圧縮し、学習中に幾何をそのトークンへ蒸留します。
- **ReMind**（Xu et al.、採択、NeurIPS 2026、[arXiv:2605.25333](https://arxiv.org/abs/2605.25333)）は、第 3 回で永続的な動的状態と呼んだもの、つまり観測されていない間も変化し続けるものを対象とします。著者らは、短い遮蔽や暗闇では改善を報告する一方、長い空白についての系統的な実験は否定的な結果だったと述べています。

**つながり。** これらのシステムを、何を保存するか（フレーム、トークン、明示的な 3D）、何を記憶するか（静的なシーンか、見ていない間に変化する内容か）、記憶がどこから来るか（正解データか、モデル自身のフレームか）で分類すると、1 つの組み合わせが欠けています。明示的で、動的で、自前で構築するという 3 つを同時に満たす記憶は 1 つもないのです。PERSIST は画面外のダイナミクスを追跡しますが、3D の状態を正解データの教師で学習します。ReMind はモデルのキャッシュの中で動的な状態を扱います。Spatia、OctWorld、Persistent Planar Memory は自分のフレームから明示的な記憶を構築しますが、保持するのは静的なシーンであり、OctWorld と Persistent Planar Memory の著者らは動的な記憶を次の課題に挙げています。ほかの著者たちも同じ欠落を記録しています。**WorldCanvas**（Wang et al.、採択、SIGGRAPH Asia 2026、[arXiv:2512.16924](https://arxiv.org/abs/2512.16924)）は、水を注がれているカップの水位が、カメラが戻ってきたときに上がっていない例を示しています。LingBot-World 2.0 のレポートは、自らの世界を「見た目は永続的だが、同一性は永続的でない」（persistent in appearance but not in identity）と述べています。

### 3.3 明示的な 3D・4D 世界の生成

**何が変わったか。** 第 4 回は、そこで扱った生成器のどれについても、生成した世界がエージェントの学習に役立つかどうかを検証した出版済みのテストはない、という指摘で終わりました。今ではそのようなテストが 1 つあり（CoRL 2026 に採択）、「エンジンでそのまま使える」（engine-ready）ことが明示的な目標として掲げられるようになりました。

- **Lyra 2.0**（Shen et al.、出版済み、SIGGRAPH Asia 2026、[DOI](https://doi.org/10.1145/3829340.3842309)、[arXiv:2604.13036](https://arxiv.org/abs/2604.13036)）は、ユーザーが描いた経路に沿ってウォークスルー（walkthrough）動画を生成し、それを 3D ガウシアンに持ち上げ（lift）、フレームごとの幾何を*情報の受け渡しだけに*使います。過去のフレームを検索し、新しい視点と密に対応付けるためで、見た目は生成器に任せます。著者らは、ベースラインが 800 フレーム前後で劣化する一方で Lyra 2.0 は構造を保つと報告し、シーンを Isaac Sim に書き出しています。限界としては、静的なシーンに限られることと、学習データの撮影から受け継いだ露出のばらつきがガウシアンにアーティファクトを生みうることの 2 つを挙げています。
- **WorldGen**（Wang et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_WorldGen_From_Text_to_Traversable_and_Interactive_3D_Worlds_CVPR_2026_paper.html)、[arXiv:2511.16825](https://arxiv.org/abs/2511.16825)）は、テキストから歩き回れるメッシュの世界を作ります。プロシージャルなブロックアウト（blockout）がナビゲーションメッシュ（navigation mesh）を与え、画像から 3D への生成をそれに条件付けることで、歩ける領域が歩けるままに保たれます。著者らによる限界は、範囲が有限で、単一階のシーンに限られることです。
- **REST3D**（Ma et al.、採択、SIGGRAPH Asia 2026、[arXiv:2605.30338](https://arxiv.org/abs/2605.30338)）は、支持関係の木を構築し、物理的な制約のもとで最適化することで、1 枚の画像を物理的に安定したシーンに変えます。対象は剛体のみです。
- **BulletTime**（Wang et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_BulletTime_Decoupled_Control_of_Time_and_Camera_Pose_for_Video_CVPR_2026_paper.html)、[arXiv:2512.05076](https://arxiv.org/abs/2512.05076)）は、世界の時間をカメラ姿勢から切り離すので、カメラを動かしながらダイナミクスを止めたり再生したりできます。**AEON**（Zhang et al.、採択、NeurIPS 2026、[arXiv:2610.28631](https://arxiv.org/abs/2610.28631)）は、動画の潜在表現を直接 4D ガウシアンにデコードします。
- **Scaling Sim-to-Real VLA Reinforcement Learning with Generative 3D Worlds**（Choi et al.、採択、CoRL 2026、[arXiv:2603.18532](https://arxiv.org/abs/2603.18532)）が、その有用性のテストです。生成した 100 のシーンで方策を強化学習によって微調整し、著者らは実世界の成功率が 21.7% から 75% に上がったと報告しています。ただし、ピックアンドプレースのみです。

**つながり。** グラフィックスの知識が最も直接に生きるのがここです。ナビゲーションメッシュ、衝突用のプロキシ、めり込み（interpenetration）の解消、PBR マテリアルなどです。しかしシーンの検証はレンダリングと安定性の指標で行われており、エージェントがその中で何を学ぶかでは検証されていません（アイデア 10）。

### 3.4 潜在・JEPA 型の世界モデル

**何が変わったか。** 第 5 回では、JEPA の系譜を、いくつかのシステムを伴う 1 つの立場として紹介しました。2026 年には、安定した学習、識別可能性（identifiability）の理論、実機での階層化が加わり、さらに**良い予測が良いプランニングを意味するわけではない**ことを示す、綿密な論文がいくつも現れました。

潜在世界モデルの学習の目的関数は、1 行で書けるほど短いものです。エンコーダ $E$、予測器 $P$、崩壊（collapse）を防ぐ正則化項 $R$ を使うと、次のようになります。

$$
\mathcal{L} = \sum_{k=1}^{H} \big\lVert P\big(\hat z_{t+k-1}, a_{t+k-1}\big) - E(x_{t+k}) \big\rVert^2 + \lambda\, R\big(E(x)\big),
\qquad \hat z_t = E(x_t).
$$

なぜピクセルを再構成するのではなく、潜在空間で予測するのでしょうか。図は線形のトイ例でその仕組みを示しています。各フレームには滑らかに動くエージェントがあり、その隣に毎フレーム引き直されるノイズのパッチがあります。再構成の目的関数（PCA、すなわち最適な線形オートエンコーダ）は、4 つの次元をピクセルの分散が最も大きいものに費やします。予測の目的関数（連続するフレーム間の CCA、すなわち正則化項 $R$ がコードを白色化（whitening）する線形 JEPA の最適解）は、予測可能なものを残します。ノイズのピクセル分散がエージェントの約 2 倍を超えると、PCA のコードはエージェントを失い始め、約 6 倍からは完全に失います。CCA はどのレベルでもエージェントを保ちますが、その代償として、ピクセルをほとんど説明しません。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-latent-vs-pixel.svg" width="100%" caption="再構成か、予測か。線形の NumPy トイ例です。各フレームには、エージェント（位置 $s\_t$ にあり、滑らかに動くブロブ）と、その隣に毎フレーム引き直されるノイズの画面があります。上の行は 3 段階の妨害（distractor）の強さを示します（$\sigma\_d^2/\sigma\_s^2$ は、エージェントに対する妨害のピクセル分散の比です）。どちらのエンコーダも 4 次元です。PCA は再構成誤差を最小化し、連続するフレーム間の CCA は白色化の制約のもとで予測可能性を最大化します。これは線形 JEPA の最適解です。左下：最近傍プローブがコードから位置（実線）と変位（破線）を復元します。PCA は妨害の分散がエージェントの約 2 倍未満の間はエージェントを保ちますが、2.7〜3.6 倍では劣化し（R² 0.89、0.84）、6 倍を超えると失います（R² は約 -0.1）。CCA はどのレベルでも 0.99 を保ちます。右下はその代償で、CCA のコードが説明するピクセルの割合はどんどん小さくなります（R² は 0.50 から 0.01 へ）。このトイ例が示すのは仕組みであり、実際のモデルでの効果の大きさではありません。" %}

プランニングでは、予測した潜在表現がゴールの潜在表現の近くで終わるような行動を探します。$\min\_{a\_{1:H}} \lVert \hat z\_{t+H} - E(x\_g) \rVert$ です。損失が求めるのは、予測がエンコーダの出力に近いことだけです。プランナーはそれに加えて、**潜在空間のユークリッド距離が、2 つの状態を隔てる行動の数を反映している**と仮定していますが、損失の中にそれを強制するものは何もありません。

- **LeWorldModel**（Maes et al.、採択、NeurIPS 2026、[arXiv:2603.19312](https://arxiv.org/abs/2603.19312)）は、$H = 1$ とし、$R$ に SIGReg を使います（第 5 回の「進展」の節）。損失項は 2 つで、EMA の教師はなく、パラメータは約 1,500 万です。**When Does LeJEPA Learn a World Model?**（Klindt et al.、採択、NeurIPS 2026、[arXiv:2605.26379](https://arxiv.org/abs/2605.26379)）は、潜在変数が定常な加法ノイズの遷移に従い、かつガウス分布に従うとき、この目的関数の最適解が潜在変数を線形変換を除いて復元すること、そしてこの保証が成り立つ潜在分布はガウス分布だけであることを証明しています。
- **Hierarchical Planning with Latent World Models**（HWM、Zhang et al.、採択、CoRL 2026、[arXiv:2604.03208](https://arxiv.org/abs/2604.03208)）は、1 つの潜在空間で複数の時間スケールの予測器を学習します。遅いモデルの予測が、速いモデルのサブゴールになります。著者らは、1 枚のゴール画像からの実機のピックアンドプレースで、単一階層のプランニングの 0% に対して 70% の成功率を報告しています。
- **RC-aux**（Li et al.、採択、NeurIPS 2026、[arXiv:2605.07278](https://arxiv.org/abs/2605.07278)）は、このギャップをタイトルで「予測できるがプランニングできない」（predictive but not plannable）と名指しし、到達可能性（reachability）の教師を加えます。
- **DRILL**（Kang et al.、採択、NeurIPS 2026、[arXiv:2610.30814](https://arxiv.org/abs/2610.30814)）は、ターゲットそのものを変えます。世界モデルの中で改善した方策の収益（return）が高くなるように、世界モデルを学習するのです。著者らは、次フレームの誤差が 17% 大きいモデルから、より良い方策が得られたと報告しています。
- **The Surprising Difficulty of Search in Model-Based RL**（Chang et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/chang26a.html)、[arXiv:2601.21306](https://arxiv.org/abs/2601.21306)）は、モデルと価値関数が完全でも、素朴な探索は失敗しうると報告しています。探索空間がホライズンとともに指数的に増えるためです。また、学習したモデルが十分に正確な場合、探索が害になる主な理由は、探索が引き起こす価値の過大評価だと述べています。価値関数のアンサンブルの最小値をとると、探索の利点が戻ります。

**つながり。** これは第 1 回の Dreamer と MuZero の対比（すべてを再構成するか、重要なものだけを予測するか）を、より大きなモデルで再演したものです。DRILL は予測誤差を、方策による訪問とアドバンテージ（advantage）で重み付けします。これは MuZero の価値等価（value equivalence）の考え方を動画モデルに適用したものです。

### 3.5 ロボット学習：世界行動モデル、想像、データエンジン

**何が変わったか。** 第 1 回の「進展」の節では、世界行動モデル（world action model, WAM）のプレプリントは 2 本でした。今では ICLR、RSS、NeurIPS、CoRL にまたがる一群があり、テスト時にどれだけ動画を生成すべきかについて論争があります。

- **Cosmos Policy**（Kim et al.、出版済み、ICLR 2026、[OpenReview](https://openreview.net/forum?id=wPEIStHxYH)、[arXiv:2601.16163](https://arxiv.org/abs/2601.16163)）は、行動、将来の状態、価値を、事前学習済み動画モデルの追加の潜在フレームとして符号化し、best-of-N でプランニングします。著者らは、プランニング時に行動チャンク（action chunk）あたり約 5 秒かかると報告しています。
- **mimic-video**（Pai et al.、出版済み、RSS 2026、[RSS](https://www.roboticsproceedings.org/rss22/p077.html)、[arXiv:2512.15692](https://arxiv.org/abs/2512.15692)）は、動画のノイズ除去を途中までしか行わず、隠れ状態から行動をデコードします。
- **Fast-WAM**（Yuan et al.、採択、NeurIPS 2026、[arXiv:2603.16666](https://arxiv.org/abs/2603.16666)）は、動画を学習信号として残し、テスト時の生成を省きます。著者らは 190 ms のレイテンシを報告し、動画との共同学習を取り除くほうが、テスト時の想像を取り除くよりはるかに大きな害があると述べています。**TAPESTRY**（Collins et al.、採択、CoRL 2026、[arXiv:2610.36823](https://arxiv.org/abs/2610.36823)）は、1 回のノイズ除去ステップでチャンクあたり 84 ms を報告しています。
- **RISE**（Yang et al.、出版済み、RSS 2026、[RSS](https://www.roboticsproceedings.org/rss22/p012.html)、[arXiv:2602.11075](https://arxiv.org/abs/2602.11075)）は、ダイナミクスモデルと、それとは別の進捗価値モデル（progress-value model）を使い、視覚・言語・行動モデル（vision-language-action model）のオンポリシー強化学習を完全に想像の中で行います。
- **Interactive World Simulator**（Wang et al.、出版済み、RSS 2026、[RSS](https://www.roboticsproceedings.org/rss22/p018.html)、[arXiv:2603.08546](https://arxiv.org/abs/2603.08546)）は、人が学習済みモデルの*中で*遠隔操作（teleoperation）できるようにします。著者らは、このデータで学習した模倣方策が、同じ量の実データで学習した方策と同等になると報告しています。ただし、タスクごとに 1 つのモデルで、解像度は 128x128 です。
- **SuperMimic**（Liao et al.、採択、CoRL 2026 口頭発表、[arXiv:2610.28480](https://arxiv.org/abs/2610.28480)）は、シミュレータのログからヒューマノイドのダイナミクスの微分可能なニューラルモデルを 1 つフィットし、それを通して追従方策（tracking policy）を学習します。著者らは、128 GPU で 7 日間学習したトラッカーに、1 GPU・3 時間で並んだと報告しています。
- **Action Influence Maximization**（AIM、Bateman et al.、採択、CoRL 2026、[arXiv:2610.27387](https://arxiv.org/abs/2610.27387)）は、デモンストレーションで学習した動画モデルがなぜ行動を無視するのかを説明します。エキスパートの行動は状態から予測できるので、ほかの行動をとったら何が起きるかを、データが教えられないのです。この論文は、データセットの行動影響（action influence）が、それで学習したどのモデルの行動影響に対しても上限になることを証明しています。

**つながり。** 著者らが報告するレイテンシには 1 桁以上の幅があります。想像してから行動するプランニング（Cosmos Policy、H100 GPU 8 枚）では行動チャンクあたり約 5 秒、1 回のノイズ除去ステップ（TAPESTRY）では 84 ms、テスト時に生成しない場合（Fast-WAM）は 190 ms です。ロボット、チャンクの長さ、GPU が異なるので、比較できるのは桁だけです。この論争は第 1 回のトレードオフそのものです。意思決定の時点で想像するか（PlaNet、MuZero）、モデルを学習にだけ使うか（Dreamer）です。**AVIC**（Yu et al.、採択、NeurIPS 2026、[arXiv:2602.08236](https://arxiv.org/abs/2602.08236)）は、クエリごとに想像するかどうかを決め、無差別な想像は精度を下げうると報告しています。方策そのものについては[身体性 AI 第 5 回]({{ '/blog/2026/embodied-ai-05-vision-language-action-models/' | relative_url }})を参照してください。

### 3.6 自動運転

**何が変わったか。** 自動運転のモデルはピクセルの前に構造を予測するようになり、そのベンチマークは最も成熟しています。

- **WorldLens**（Liang et al.、出版済み、CVPR 2026 口頭発表、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Liang_WorldLens_Full-Spectrum_Evaluations_of_Driving_World_Models_in_Real_World_CVPR_2026_paper.html)、[arXiv:2512.10958](https://arxiv.org/abs/2512.10958)）は、運転の世界モデルを、生成、再構成、行動追従、下流タスク、人間の選好の 5 つの側面で採点します。著者らは、すべての側面で良いモデルは 1 つもないことを見いだしています。
- **GenieDrive**（Yang et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Yang_GenieDrive_Towards_Physics-Aware_Driving_World_Model_with_4D_Occupancy_Guided_CVPR_2026_paper.html)、[arXiv:2512.12751](https://arxiv.org/abs/2512.12751)）は、まず操作入力のもとで 4D の占有（occupancy）を予測し、そこから動画をレンダリングします。
- **DreamStream**（Leng et al.、採択、CoRL 2026、[arXiv:2609.26792](https://arxiv.org/abs/2609.26792)）は、交通シミュレータと蒸留した動画モデルを組み合わせます。また、FID ではシミュレータの順位付けを誤るため、公開されている運転方策のシーン特徴の上でのフレシェ距離（Fréchet distance）である FD-$\pi$ を提案しています。
- **UNIVERSE**（Liu et al.、採択、NeurIPS 2026、[arXiv:2607.05133](https://arxiv.org/abs/2607.05133)）は、Fast-WAM の問いの自動運転版です。著者らは、軌道だけの推論が、動画と行動を結合したロールアウト（rollout）より 4.3 倍速く、精度は同程度だと報告しています。

**つながり。** FD-$\pi$ は自動運転以外でも注目に値します。方策が判断に使う特徴でシミュレータを測るもので、3.8 節のどの評価器（evaluator）にとっても正しい問いです。本サーベイでは、マニピュレーションについてこのような指標は見つかりませんでした。

### 3.7 物理的・因果的な忠実さ

**何が変わったか。** 現在は 2 つの戦略が共存しています。ソルバーをループに組み込むか、2 つ目のモデルを批評家（critic）として使うかです。

- **Physical Simulator In-the-Loop Video Generation**（Foo et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Foo_Physical_Simulator_In-the-Loop_Video_Generation_CVPR_2026_paper.html)、[arXiv:2603.06408](https://arxiv.org/abs/2603.06408)）は、下書きの動画からシーンを再構成し、物質点法（material point method）でシミュレートし、シミュレートした軌道に沿って動画を生成し直します。
- **WMReward**（Yuan et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Yuan_Inference-time_Physics_Alignment_of_Video_Generative_Models_with_Latent_World_CVPR_2026_paper.html)、[arXiv:2601.10553](https://arxiv.org/abs/2601.10553)）は、V-JEPA 2 の予測の「驚き」を報酬として使い、変更していない生成器の best-of-N 選択とガイダンスを行います。著者らは、この批評家の重さや摩擦の理解は限られていると述べています。
- **PhysCoRe**（Yin et al.、採択、CoRL 2026、[arXiv:2607.20653](https://arxiv.org/abs/2607.20653)）は、微分可能な物質点法（MPM）のシミュレータに 2 つの学習モジュールを組み合わせます。1 つは視覚的な観測から粒子ごとの弾性を推定し、もう 1 つはシミュレーションのダイナミクスへの補正を予測します。対象は弾性体と弾塑性体です。
- **Interpreting Physics in Video World Models**（Joseph et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/joseph26a.html)、[arXiv:2602.07050](https://arxiv.org/abs/2602.07050)）は、動画エンコーダの内部を調べ、運動の方向はコンパクトな変数ではなく、高次元の集団符号（population code）として表されていると報告しています。

**つながり。** これらは[グラフィックス第 7 回]({{ '/blog/2026/graphics-07-physically-based-simulation/' | relative_url }})のシミュレータを、制約や審判として使うものです。弱いのは測定の側です。**PhyProbe**（Ku et al.、採択、NeurIPS 2026、[arXiv:2609.38377](https://arxiv.org/abs/2609.38377)）は、著者らの知る限り、品質、シーン、プロンプト、生成器を固定したまま物理的な一貫性を変化させる、信頼できる人手の注釈付きのベンチマークは存在しないと述べています（アイデア 3）。

### 3.8 評価

**何が変わったか。** 第 5 回では評価を 5 つの問いに分け、有用性のベンチマークは 2 つしかないと指摘しました。2026 年には、機能、世界の状態、較正（calibration）が検証され、**その結果の大半は否定的でした**。

- **World-in-World**（Zhang et al.、出版済み、ICLR 2026 口頭発表、[OpenReview](https://openreview.net/forum?id=yDmb7xAfeb)、[arXiv:2510.18135](https://arxiv.org/abs/2510.18135)）は、世界モデルを 1 つの行動 API の背後に置き、閉ループで評価します。著者らによる 3 つの発見は次のとおりです。視覚的な品質はタスクの成功を保証しない。行動に関する事後学習データを増やすほうが、より良い動画バックボーンより効果がある。プランニングの計算量を増やすと効果がある。
- **The Flip Test**（Luo et al.、プレプリント、2026 年 11 月、[arXiv:2611.19822](https://arxiv.org/abs/2611.19822)）は、ほぼ同じなのに未来が異なる 2 枚のフレーム、たとえばテーブルの縁のわずかに手前にある箱と、わずかに越えた箱をモデルに見せます。著者らによれば、11 のモデルのうち最良のものでもペアの正解率は 18.3% で、当て推量の 25% を下回ります。
- **CaliBench**（Sadeghi et al.、出版済み、TMLR 2026、[OpenReview](https://openreview.net/forum?id=rWE29rkvDz)、[arXiv:2608.16829](https://arxiv.org/abs/2608.16829)）は、答えが閉じた形で求まるシーン（ゴルトンボード、サイコロ）で、サンプルした未来が正しい*頻度*を持つかどうかを問います。著者らは、シーンとモデルの組の大半が有意に較正を外れていると報告しています。
- **ICAT**（Lai et al.、採択、NeurIPS 2026、[arXiv:2604.16405](https://arxiv.org/abs/2604.16405)）は、危険な行動について記録されている結果を、動画生成器が示せるかどうかを検証します。最も強いシステムでも、best-of-8 で 23.5% にとどまります。
- **Persistence Floors**（Surazhsky et al.、プレプリント、2026 年 11 月、[arXiv:2611.39709](https://arxiv.org/abs/2611.39709)）は、潜在世界モデルについて、最後のフレームをコピーするだけで、テストした 38 の（モデル、環境、読み出し）セルのうち 28 で 0.5 という絶対的なしきい値を超えると報告しています。

最も影響の大きい論争は、**方策の評価器としての世界モデル**をめぐるものです。標準的な根拠は、モデルの中での成功率とロボットでの成功率の相関です。

研究室内での研究は高い一致を報告しています。**WorldGym**（Quevedo et al.、出版済み、ICLR 2026、[OpenReview](https://openreview.net/forum?id=hidBHy1CAw)、[arXiv:2506.00613](https://arxiv.org/abs/2506.00613)）は $r = 0.78$、**dWorldEval**（Li et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/li26hi.html)、[arXiv:2604.22152](https://arxiv.org/abs/2604.22152)）は約 0.9、**DreamDojo**（Gao et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/gao26q.html)、[arXiv:2602.06949](https://arxiv.org/abs/2602.06949)）は 0.995 で、DreamDojo の著者らは、シミュレーション上の成功率が実機より高くなることが多いと付け加えています。2 つの独立した研究は、これと異なる結果を示しています。**PolaRiS**（Jain et al.、出版済み、RSS 2026、[DOI](https://doi.org/10.15607/RSS.2026.XXII.062)、[arXiv:2512.16881](https://arxiv.org/abs/2512.16881)）は、物理シミュレータの中にガウシアンスプラットの再構成を置くことで $r = 0.83$（RSS 版。arXiv 版では 0.9）に達し、オープンな動画世界モデルは同じ方策の順位を誤ると報告しています。**AnyRank**（Badithela et al.、採択、CoRL 2026、[arXiv:2610.14603](https://arxiv.org/abs/2610.14603)）は、ロールアウトを逐次的な実機テストの事前分布として扱い、順位の相関が $r = 0.89$ の世界モデルでも、必要な実機試行の数はわずかしか変わらなかった（204 対 195）と報告しています。

$r = 0.89$ の価値が、なぜこれほど小さくなりうるのでしょうか。トイ計算で 1 つの説明を示します。成功が方策の技能とタスクの難しさで決まると仮定し、世界モデルと、方策をまったく見ない評価器とを比べます。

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

このトイ例では、方策を無視する評価器でも $r = 0.78$ に達します。60 のセルにわたる分散の大部分が、タスクの難しさによるものだからです。このトイ例は、特定の論文について何かを主張するものではありません。集計した相関には、比較のためのヌルモデル（null model）を並べる必要があるということを示しているのです（アイデア 4）。

### 3.9 効率、蒸留、トークナイザ

**何が変わったか。** 本サーベイでは、少なくとも 10 のシステムがリアルタイム生成を報告しており、この方向の論文はその副作用を研究しています。

- **Self Forcing**（Huang et al.、出版済み、NeurIPS 2025 スポットライト、[NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f4823f831af67a3ef15e41a85434422a-Abstract-Conference.html)、[arXiv:2506.08009](https://arxiv.org/abs/2506.08009)）は、第 2 回で扱った研究で、基本となるレシピです。因果的な少ステップモデルを、分布マッチング（distribution matching）の損失で、自分自身のロールアウトの上で学習します。
- **BAgger**（Po et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Po_BAgger_Backwards_Aggregation_for_Mitigating_Drift_in_Autoregressive_Video_Diffusion_CVPR_2026_paper.html)、[arXiv:2512.12080](https://arxiv.org/abs/2512.12080)）は蒸留を使いません。モデルをロールアウトし、ドリフトしたロールアウトを*逆向きにして*実フレームへ戻る軌道を作り、それで学習します。**Stable Video Infinity**（Li et al.、出版済み、ICLR 2026、[OpenReview](https://openreview.net/forum?id=X96Ei9n34a)、[arXiv:2510.09212](https://arxiv.org/abs/2510.09212)）は、モデル自身の誤差を入力に再利用します。
- **Uncertainty DMD**（Duan et al.、採択、SIGGRAPH Asia 2026、[arXiv:2609.11265](https://arxiv.org/abs/2609.11265)）は、1 つの代償を診断します。少ステップの蒸留は異なるノイズをほぼ同じ最初のチャンクに写し、キャッシュがその崩壊を伝播させるのです。
- **DeltaTok**（Kerssies et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Kerssies_A_Frame_is_Worth_One_Token_Efficient_Generative_World_Modeling_CVPR_2026_paper.html)、[arXiv:2604.04913](https://arxiv.org/abs/2604.04913)）は、連続するフレームの特徴の*差分*を 1 つのトークンとして符号化します。著者らは、512x512 でトークン数を 1,024 分の 1 に減らしたと報告しています。

**つながり。** リスクのもとでのプランニングに使う世界モデルは、未来の正しい*広がり*を出さなければなりませんが、すべてのリアルタイムシステムが使う高速化は、その広がりを小さくします（アイデア 8）。

### 3.10 理論、解釈可能性、記号的な世界モデル

**何が変わったか。** 少数の論文が、よく予測するネットワークは世界のモデルを内に持っているのか、と問うています。答えはおおむね「必ずしもそうではない」です。

- **From Kepler to Newton**（Liu et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/liu26aj.html)、[arXiv:2602.06923](https://arxiv.org/abs/2602.06923)）は、惑星の運動でトランスフォーマーを学習します。力に基づくモデルが現れるのは、コンテキストを 2 ステップに制限したときだけです。それ以外では、ネットワークは高い精度で楕円をフィットします。
- **Verification of the Implicit World Model in a Generative Model via Adversarial Sequences**（Balogh and Jelasity、出版済み、ICLR 2026、[OpenReview](https://openreview.net/forum?id=BLOIB8CwBI)、[arXiv:2602.05903](https://arxiv.org/abs/2602.05903)）は、テストしたチェスの系列モデルのどれも健全（sound）ではないことを見いだしています。どのモデルも、不正な手へと誘導できるのです。
- **Human-Level Accuracy, Non-Human Strategies**（Li et al.、出版済み、ECCV 2026、[DOI](https://doi.org/10.1007/978-3-032-37132-4_5)、[arXiv:2609.22788](https://arxiv.org/abs/2609.22788)）は、物理的な予測で人間並みの正解率（73.2% 対 74.2%）の動画エンコーダが、26.4% の項目で人間と判断が食い違うと報告しています。人間同士の食い違いは 4.8% です。
- **Code World Models for General Game Playing**（Lehrach et al.、出版済み、ICLR 2026、[OpenReview](https://openreview.net/forum?id=1UoB7IWiku)、[arXiv:2510.04542](https://arxiv.org/abs/2510.04542)）は、別の道をとります。LLM が世界モデルを Python のプログラムとして書き、それを古典的なプランナーが使います。

**つながり。** コードの世界モデルは、言語モデルが書いた小さなゲームエンジンです。その状態は構造上正確で、これは 3.2 節のピクセルモデルに欠けている性質です。

## 4. 分野横断的なトレンド

### 4.1 8 つのトレンドと、それぞれの反証

| トレンド | 支持する研究 | 何が制約しているか |
| --- | --- | --- |
| T1. 記憶が明示的になり、幾何に根ざすようになった | PERSIST、Spatia、OctWorld、Persistent Planar Memory、GIM-World | 対象は主に静的な内容。誤差が記憶に書き戻される（AnchorWeave） |
| T2. ドリフトへの対策は、モデル自身のロールアウトでの学習と、強化学習による事後学習 | Self Forcing、BAgger、Stable Video Infinity、WorldCompass | 報酬として使える信頼できるドリフトの指標がない（WorldCompass） |
| T3. 状態がピクセルの外へ出る | Matrix-Game 4.0、Cosmos のインタラクティブ版、Lyra 2.0、GenieDrive、PAN 2 | 明示的な 3D を持たないピクセルの記憶も依然として競争力がある（Infinite-World は姿勢を使わない。WorldPlay は姿勢に基づいてフレームを検索する） |
| T4. 動画生成器が方策になった | Cosmos Policy、mimic-video、DreamZero、TAPESTRY | テスト時の想像は不要（Fast-WAM）か、有害（AVIC）かもしれない |
| T5. 評価器、強化学習の環境、データエンジンとしての世界モデル | RISE、Interactive World Simulator、DreamDojo、Veo のシミュレータ | 多様なシーンでの順位の誤り（PolaRiS、AnyRank） |
| T6. JEPA の系譜が成熟した | LeWorldModel、その識別可能性の理論、階層的プランニング | 予測できるがプランニングできない（RC-aux、DRILL、探索の論文） |
| T7. 評価が見た目から機能、状態、較正へ移った | World-in-World、Flip Test、CaliBench、ICAT | リーダーボードは自己申告で、上位は best-of-N の選択によるもの（[Physics-IQ](https://github.com/google-deepmind/physics-IQ-benchmark)、2026 年 12 月 3 日） |
| T8. 制御のインタフェースが広がり、制御可能性（controllability）の起源がデータにあるとわかった | ActionParty、Solaris、WorldCanvas、Action Influence Maximization | エキスパートのみのデータは、インタフェースにかかわらず制御可能性に上限を課す |

表のうち 3 つの研究は、上ではまだ紹介していません。Infinite-World（Wu et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/wu26v.html)、[arXiv:2602.02393](https://arxiv.org/abs/2602.02393)）は姿勢を使わない圧縮された記憶で、DreamZero は 2.4 節で挙げたもの、WorldCompass は 4.2 節で扱うものです。

### 4.2 ドリフトはなぜ学習の問題なのか：ロールアウト誤差の上界

T2 には 1 行で書ける説明があります。真のダイナミクスを $s\_{k+1} = f(s\_k)$、学習したモデルを $\hat s\_{k+1} = \hat f(\hat s\_k)$ とし、同じ状態から始めます。モデルの 1 ステップ誤差が*真の状態の上で*高々 $\varepsilon$ であり、モデルが $L$-リプシッツ（Lipschitz）であると仮定します。すると、ロールアウト誤差 $e\_k = \lVert \hat s\_k - s\_k \rVert$ は次を満たします。

$$
e_{k+1} = \big\lVert \hat f(\hat s_k) - \hat f(s_k) + \hat f(s_k) - f(s_k) \big\rVert \le L\, e_k + \varepsilon
\quad\Longrightarrow\quad
e_k \le \varepsilon\, \frac{L^k - 1}{L - 1}.
$$

教師強制（teacher forcing）が最小化するのは $\varepsilon$ だけです。モデルに自分の出力を見せることがないので、$L$ を制約するものは何もなく、$L > 1$ なら上界はホライズンとともに指数的に増えます。モデル自身のロールアウトでの学習（Self Forcing、BAgger、誤差の再利用）は、これとは違うことをします。わずかに誤った状態を正しい状態の方へ写し戻すように $\hat f$ を教えるのです。これは、重要な状態の上で $L$ を小さくすることにあたります。$L < 1$ なら、誤差は増え続けるのではなく $\varepsilon / (1 - L)$ で飽和します。

図は、この議論をトイの動画モデルで実行したものです。48 ピクセルのリングの上をこぶ（bump）が動き、小さなネットワークが次のフレームを予測し、生成したフレームには毎回少しのサンプリングノイズが加わります。教師強制は 1 ステップ誤差が最も小さい（コンテキストにノイズを加えて学習した 2 つのモデルの 0.030 と 0.081 に対して 0.004）にもかかわらず、そのロールアウトは数ステップのうちに有効なフレームの集合から外れます。最も近い有効なフレームまでの距離の中央値は、ステップ 10 で 0.54、ステップ 200 で 84 です。ノイズ拡張（noise augmentation）は、学習中に不完全な入力をモデルに見せる最も安価な方法で、フレームをノイズフロアに保ちます。ただし、代償もあります。大きいほうのノイズ（$\sigma = 0.2$）では、フレームはきれいなままですが、こぶが遅れていき、その遅れはステップ 60 で 0.52 rad、ステップ 200 で 1.78 rad になります。どちらの失敗も上界の意味でのロールアウト誤差ですが、フレームが有効に見えるかどうかだけを調べる指標は、1 つ目を捉えても 2 つ目を見逃します。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-drift.svg" width="100%" caption="トイの動画モデルにおける 2 種類のドリフト（NumPy）。各フレームは 48 ピクセルのリング上のこぶで、状態に依存する速さで動きます。残差 MLP が次のフレームを予測し、200 ステップにわたってロールアウトされます。生成したフレームには毎回少しのサンプリングノイズを加えます。TF はきれいなコンテキストで学習し（教師強制）、NA はコンテキストにスケール σ のガウスノイズを加えて学習します（ノイズ拡張）。上：1 回のロールアウトで、真のこぶの位置は破線です。左下：最も近い有効なフレームまでの距離（200 回のロールアウトの中央値と四分位、対数軸）。教師強制は 1 ステップ誤差が最も小さい（0.030 と 0.081 に対して 0.004）のに、すぐに有効なフレームの集合から外れます（中央値はステップ 10 で 0.54、ステップ 200 で 84）。一方、ノイズ拡張した 2 つのモデルはどちらもノイズフロアにとどまります。右下：フレームが表す状態の誤差。σ = 0.2 ではフレームはきれいなままですが、こぶが遅れます（ステップ 60 で 0.52 rad、ステップ 200 で 1.78 rad で、そのほぼすべてが系統的な遅れ）。σ = 0.05 ではステップ 60 で 0.06 rad に保たれます。ノイズ拡張は多様体（manifold）の外へのドリフトを取り除きますが、多すぎると多様体の上でのドリフトと引き換えになります。" %}

第 2 回の「進展」の節では、似たトイ例で、教師強制とモデル自身のロールアウトでの学習を比べました。この上界は両方のトイ例を説明します。また、強化学習による事後学習が何を加えるのかも示しています。ロールアウト*全体*に対する報酬は $e\_k$ を直接罰することができますが、それはそのための指標が存在する場合に限られます。**WorldCompass**（Wang et al.、出版済み、ICML 2026、[PMLR](https://proceedings.mlr.press/v306/wang26iu.html)、[arXiv:2602.09022](https://arxiv.org/abs/2602.09022)）は WorldPlay に強化学習による事後学習を適用し、その障害を述べています。視覚的なドリフトと空間記憶の保持について信頼できる指標がないので、報酬でそれらを罰することができないのです（アイデア 2）。

### 4.3 状態はどこにあるのか

T3 は、グラフィックスの読者が最も注意深く見守るべきトレンドです。第 4 回ではピクセルのモデルと明示的な 3D の間に線を引きましたが、2026 年にはその線がスペクトルになりました。表は、本サーベイのシステムを、世界の状態をどこに保持するかによって、フレームそのものからエンジンまで順に並べたものです。

| 状態を保持する場所 | 本サーベイのシステム | 得られるもの、失うもの |
| --- | --- | --- |
| フレームの圧縮された履歴（幾何なし） | Infinite-World（姿勢を使わない階層的な記憶） | 姿勢のない実動画で動く。幾何的な一貫性を保証するものはない |
| 手で設計したルールで検索する過去のフレーム | WorldPlay（組み直したコンテキスト）、AnchorWeave（局所的な記憶、被覆）、Lyra 2.0（フレームごとの幾何を検索と対応付けだけに使う） | 静的なシーンの再訪に対応できる。何を記憶するかはルールで決まる |
| 学習したアテンションで読む記憶トークン | MemLearner、GIM-World（固定のトークン予算、学習中に幾何を蒸留） | 手で設計したルールが要らない。何が読まれるかを調べにくく、固定予算の容量は未検証（アイデア 6） |
| モデル自身のフレームから構築した明示的な 3D | Spatia（点群、SLAM）、OctWorld（八分木 TSDF）、Persistent Planar Memory（平面） | 静的な内容は構造上永続する。生成の誤りが書き込まれる（アイデア 7） |
| ピクセルの前に予測する構造化された状態 | PERSIST（潜在表現で表した 3D シーン）、GenieDrive（4D の占有）、PAN 2（構造化テキストとしての状態） | 状態を確認・編集できる。教師かスキーマが必要 |
| エンジンまたはシミュレータ。ネットワークはレンダリングだけ | Matrix-Game 4.0、Interactive World Simulation with Cosmos の 2 つ目のモード | ルールと状態が正確。エンジンやシミュレータがモデル化するものしか存在できない |

スペクトルの右端（エンジン側）では、動画モデルはニューラルレンダラーであり、難しい問いはエンジンの問いになります。どんなプロキシを送るか、どの詳細度（level of detail）にするか、見た目をどうやって時間的に安定させるか、です。左端（フレーム側）では、モデルは見えない状態を保持しなければなりません（3.2 節）。

## 5. 未解決の課題

第 5 回では 8 つの未解決の課題を挙げました。この 1 年でそれぞれがどうなったかを示します。

| 第 5 回の課題 | 2026 年 12 月時点の状況 |
| --- | --- |
| 1. 記憶と永続性 | 課題がより明確になった。静的なシーンの再訪は改善した。**画面外の動的な状態**、**生成したフレームから構築する記憶**、**1 時間規模のホライズン**は未解決で、著者たち自身がそれを記録している。 |
| 2. 物理的なグラウンディング | ループに組み込んだソルバーは、選んだ材料では機能する。接触、小さな物体、変形体は、ロボット学習、評価、物理のいずれの論文でも、本サーベイ全体を通じて著者たちが限界として挙げている。物理はまだ視覚的な品質と切り離して測定されていない。 |
| 3. 共通の行動インタフェース | データによる上限が見つかった。データセットの行動影響が制御可能性の上限を決める。 |
| 4. 不確実性 | 最初のベンチマーク（CaliBench）はできたが、その上で較正された結果の分布を出せると示された手法はまだない。RISE（不確実性を考慮した想像）と Schrödinger's Navigator（不確実性を較正した想像。アイデア 7）が今後の課題として挙げている。 |
| 5. 予測ターゲット | 予測の質とプランニングの質が分かれるという直接の証拠（RC-aux、DRILL）。意思決定を考慮した目的関数で、合意されたものはない。 |
| 6. 有用性を予測できる評価 | 空白から意見の対立へ。研究室内での相関と、独立した研究による順位の誤り。 |
| 7. 効率 | リアルタイムのストリーミングを少なくとも 10 のシステムが報告している（3.9 節）。未解決なのは、閉ループのロボット制御のためのレイテンシ（3.5 節）と、少ステップの蒸留が引き起こす多様性の喪失（アイデア 8）。 |
| 8. マルチエージェントの世界 | 最初のモデル（ActionParty、Solaris、LingBot-World 2.0）が登場した。Solaris と LingBot-World 2.0 は永続的な状態が不完全なことを限界として挙げ、ActionParty は 1 つの共有視点の 2D ゲームでしか試されていない。 |

出版された結果のいくつかは真っ向から対立しており、その対立の 1 つ 1 つが研究の機会です。

1. **評価器への信頼。** 研究室内での高い相関と、多様なシーンでの順位の誤り（3.8 節）。
2. **テスト時の想像。** 役に立つ（Cosmos Policy、World-in-World）、不要である（Fast-WAM、TAPESTRY、UNIVERSE）、ときに害になる（AVIC）。
3. **明示的な記憶か、暗黙的な記憶か。** OctWorld、Spatia、PERSIST に対して GIM-World、MemLearner、Infinite-World があり、AnchorWeave と Lyra 2.0 はその中間にあります。
4. **長いホライズンのためにはデータか、アーキテクチャか。** GameVerse と Action Influence Maximization はデータだと言い、WorldPlay と Infinite-World は仕組みを作ります。
5. **予測は世界モデルを意味するのか。** 仮定のもとで証明できる復元に対して、ケプラー的な近道、健全でないチェスのモデル、チャンスレベルを下回る状態の読み取りがあります。

## 6. 推し進める価値のある 10 のアイデア

### アイデアの選び方

アイデアは未解決の課題の地図から起草し、arXiv と照らして 2 回見直し、23 の候補から 10 に絞りました。リストは 3 つのルールで形作られています。どのアイデアも、**博士課程の学生 1 人が数枚の GPU で始められる**ものでなければなりません。どのアイデアも、**失敗しうる仮説**を、モデルを 1 つも動かす前に決めたしきい値とともに述べなければなりません。どのアイデアも、**最も近い先行研究**を挙げなければなりません。2026 年のプレプリントがすでに中心的な実験を行っていたために、いくつかの候補は捨てるか作り直しました。それらのケースは以下で触れます。

新規性についての注意：先行研究は、arXiv（2026 年 12 月 2 日までの投稿に対するキーワード検索）と少数のウェブ検索で確認しました。OpenReview だけにある投稿や arXiv 以外の文献は検索していないので、どれかに取り組むと決める前に、その検索を行ってください。以下で「X をした論文はない」と書くときは、この検索では見つからなかったという意味です。

アイデアは意図的に測定に寄せています。第 5 節で見たように、この分野の対立は数値が何を意味するかをめぐるものであり、きれいな測定は、小さなグループでも大きな研究所と並んで貢献できるものだからです。並び順は、選定でのランキングに従っています。まず安価な測定のアイデアが 3 つ（1〜3）、次にインパクトが最も大きい統計のアイデア（4）、データと記憶（5〜6）、3D の状態と較正（7〜8）、そしてグラフィックス寄りの研究が 2 つ（9〜10）です。図は、実現可能性とインパクトによってアイデアを配置したものです。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-ideas-map.svg" localized="true" width="100%" caption="10 のアイデアを、選定時の実現可能性とインパクトのスコア（1〜5）で配置した図です。色は新規性のスコアを、円の面積は選定で根拠または最も近い先行研究として検討した異なる論文の数を表します（主なものは本文で挙げています）。表には 4 つのスコアをすべて載せています。スコアは選定プロセスの判断であり、測定値ではありません。列と行で読んでください。実現可能性が 4 なのはアイデア 1〜3 だけで、インパクトが 5 なのはアイデア 4 だけです（根拠のスコアが 5 なのもアイデア 4 だけです）。5 つのアイデアが 1 つのセル（実現可能性 3、インパクト 4）を共有しています。" %}

### アイデア 1. 幾何学的フロア：カメラ制御モデルのスコアのうち、最後のフレームの再投影でどれだけ稼げるか

**概要。** 静的なシーンなら、生成器を使わなくても新しいビューを作れます。深度を一度推定し、指令されたカメラ経路に沿って最後のフレームをワープすればよいのです。このような学習不要の予測器を段階的に並べ、学習したモデルと同じテストケースで実行して、すべてのベンチマーク指標を*フロアからのリフト*（lift over the floor）として、シーン自体の動きの大きさで分けて報告します。

**根拠。** Persistence Floors（[arXiv:2611.39709](https://arxiv.org/abs/2611.39709)、プレプリント）は、潜在世界モデルについて、最後のフレームをコピーするだけで、テストした 38 のセルのうち 28 で 0.5 という絶対的なしきい値を超えることを示し、リフトを (score - floor) / (ceiling - floor) と定義しました。WorldMark（[arXiv:2604.21686](https://arxiv.org/abs/2604.21686)、プレプリント。第 5 回）はインタラクティブなモデルの行動追従を測りますが、その表には学習不要の行がありません。World-in-World（ICLR 2026）は、視覚的な品質がタスクの成功を予測しないことを見いだしました。CodecMem（Zhu et al.、プレプリント、2026 年 12 月、[arXiv:2612.04174](https://arxiv.org/abs/2612.04174)）は、各観測を符号化する際に、自分で再構成した直前のフレームを推定したフローでワープし、ワープが失敗する箇所にだけ追加のチューブレット（tubelet）を保存します。これは、ワープがフレームの大部分を説明することを前提とした設計です。

**空白と最も近い研究。** 深度ワープの予測器を行として載せている、インタラクティブな世界モデルのベンチマークは、今回の検索では見つかりませんでした。その材料自体は新しくありません。動的な新規視点合成では、深度の再投影の上に組み立てた手法がいくつもあります（AnyView、プレプリント、2026 年 1 月、[arXiv:2601.16982](https://arxiv.org/abs/2601.16982) は、自身の AnyViewBench で、推定した深度から再投影した点群に頼るベースラインに印を付けています）。自動運転では、*Driving World Models Move the Camera, Not the Scene*（Feng and Ao、プレプリント、2026 年 11 月、[arXiv:2611.15260](https://arxiv.org/abs/2611.15260)）が、公開されたモデルは指令どおりにカメラを動かすものの、シーンの反応は実際の動画の多くても約 3 分の 1 にとどまり、軌道のスコアでは速度の指令が実行されたのか無視されたのかを区別できないと報告しています。*Prediction or Persistence?*（Maheshwari、CoRL 2026 のワークショップ論文、[arXiv:2611.15082](https://arxiv.org/abs/2611.15082)）は、潜在空間の予測器に持続性（persistence）の対照を組み合わせています。WorldScore（ICCV 2025、[CVF](https://openaccess.thecvf.com/content/ICCV2025/html/Duan_WorldScore_A_Unified_Evaluation_Benchmark_for_World_Generation_ICCV_2025_paper.html)。第 5 回）は 3D 生成器と動画モデルを 1 つのプロトコルで順位付けしますが、ヌルモデルはありません。R2M-Bench（[arXiv:2608.27328](https://arxiv.org/abs/2608.27328)、プレプリント）は再訪のスコアを補正しますが、使うのは外部の幾何的な予測器ではなく、同じロールアウトからの対照です。

**方法。** フロアは次のとおりです。F0 はコピー、F1 は回転のみのホモグラフィ（homography）、F2 は深度ワープで、穴は背景を引き伸ばして埋めるだけにします。F3 は F2 に凍結したインペインティング（inpainting）モデルを加えたもので、それ自体が生成器なので別に報告します。選んだフロアのスコアを $s\_{\mathrm{floor}}$、上限（参照動画のスコア。参照がない場合はその指標の最大値）を $s\_{\mathrm{ref}}$ とすると、正規化したスコアは次のとおりです。

$$
\mathrm{lift} = \frac{s - s_{\mathrm{floor}}}{s_{\mathrm{ref}} - s_{\mathrm{floor}}}.
$$

下のトイ例は、フロアの選び方がなぜ重要かを示します。1 次元のカメラがテクスチャの上をパンし、動的な場合にはブロブもひとりでに動きます。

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

コピーのフロアに対しては、22 dB の仮想的なモデルはどちらの行でも同じくらい良く見えます。ワープのフロアに対しては、静的なシーンでは何も学んでおらず、動的なシーンでは多くを学んでいることがわかります。

**最初の実験（6 週間、推論のみ）。** ステップ応答（step response）のベンチマーク 1 つでフロアを実装し、オープンなインタラクティブモデル 3〜4 個を同じケースで実行し、続いて再訪のベンチマーク 1 つで同じことを繰り返します。

**指標と仮説。** 指標ごと、ホライズン（1〜10 秒）ごと、動きの大小で分けた半分ごとのリフトを、ブートストラップ区間（bootstrap interval）とともに報告します。事前登録（pre-registration）する主張：5 秒までの再訪の指標と参照動画に基づく指標で、コピーのフロアで正規化したとき、深度ワープは、動きの小さい半分のケースでは学習したモデルの中央値のスコアの少なくとも 70% に達し、動きの大きい半分では 30% 未満になる。動きの大小のラベルは、どの動画を採点するよりも前に固定する。動きの小さい半分で 40% 未満にとどまれば、反証されます。生成されたカメラの動きだけから計算する指標（カメラの方向の正確さなど）は報告しますが、主張には含めません。ワープは構造上、指令どおりにカメラを動かすので、それらの指標を通過しても何も示さないからです。

**リスク。** どこでもフロアのスコアが低ければ、結果は短い検証ノートにとどまります。ベンチマークの著者が自らそのような行を加えるかもしれません。**投稿先：** NeurIPS 2027 Datasets and Benchmarks。その前に CVPR か ICCV 2027 のワークショップ。

### アイデア 2. 仕込んだドリフト：不整合の量がわかっている動画でドリフトの指標を検証する

**概要。** ドリフトの指標を強化学習の報酬として使う前に、それをアッセイ（assay）のように検証します。正確な再訪を含むカメラのループをレンダリングし、最初の訪問と帰還の間に段階的な不整合を仕込み、出版されたすべての指標について問います。スコアは用量（dose）とともに上がるか。正当な変化には反応しないか。静止した動画はどんなスコアになるか。

**根拠。** WorldCompass（ICML 2026）は、信頼できるドリフトの指標がなく、単一の報酬を最適化すると報酬ハッキング（reward hacking）につながると述べています。WorldAlign（He et al.、プレプリント、2026 年 10 月、[arXiv:2610.12382](https://arxiv.org/abs/2610.12382)）はカメラの動きに対する報酬を加えています。著者らの言葉では、幾何の報酬の「ほぼ静止した解を抑制する」（discourages nearly static solutions）ためのものです。つまり、一貫性の報酬は動かないことで満たせてしまうという証拠です。VGGRPO（An et al.、出版済み、ECCV 2026、[DOI](https://doi.org/10.1007/978-3-032-37447-9_17)、[arXiv:2603.26599](https://arxiv.org/abs/2603.26599)）は、すでに幾何の報酬で動画モデルを事後学習しています。BIFE（Zhang et al.、出版済み、SIGGRAPH Asia 2026 Technical Communications、[arXiv:2511.22973](https://arxiv.org/abs/2511.22973)）と OmniRoam（Liu et al.、出版済み、SIGGRAPH 2026、[arXiv:2603.30045](https://arxiv.org/abs/2603.30045)）は、それぞれ独自の一貫性の尺度を導入しています。

**空白と最も近い研究。** 公開されている再訪とドリフトの指標を、ドリフトの量がわかっている入力で横並びに検証した研究は、今回の検索では見つかりませんでした。単一の指標の検証はあります。DynSC-Eval（Zhang et al.、プレプリント、2026 年 10 月、[arXiv:2610.01052](https://arxiv.org/abs/2610.01052)）は、合成動画に不整合のイベントを注入し、既存の指標が反応しない場面で自身の主体の一貫性の指標が反応することを示したうえで、それを事後学習の報酬に使っています。止まった動画の失敗も記録されています。GigaWorld-1（[arXiv:2607.02642](https://arxiv.org/abs/2607.02642)、プレプリント）は、背景の一貫性と測光的な一貫性のスコアが評価器の質と負の相関を持つことを見いだしています。完全に静止した動画でも高いスコアが出るためです。WorldMemBench（[arXiv:2610.19063](https://arxiv.org/abs/2610.19063)）、WanderBench（[arXiv:2611.12557](https://arxiv.org/abs/2611.12557)）、SceneMemBench（[arXiv:2611.31803](https://arxiv.org/abs/2611.31803)）、Orbia（[arXiv:2610.20693](https://arxiv.org/abs/2610.20693)）はいずれも 2026 年のプレプリントで、モデルを順位付けするものです。R2M-Bench はすでに時間的なベースラインに対して正規化しているので、競合として含める必要があります。

**方法。** 5 種類のドリフト（露出や色のゆっくりした変化、再訪時の幾何の歪み、物体の消失、同一性の入れ替わり、テクスチャの作り直し（re-hallucination））を 5 段階の用量で仕込み、さらに指標が罰してはならない*正当な*変化、たとえば観測されていない間に動いた物体も加えます。次に選択テストを行います。再訪のビューを取り置いた実際のマルチビューキャプチャのループで、セグメントごとに 8 つの候補を生成し、各指標で選び、真のビューに対する誤差を測ります。

**最初の実験（6 週間）。** レンダリングしたループ 60 個、ドリフト 3 種類、出版済みの指標 4 つ。続いて、オープンなモデル 1 つを使い、実際のループ 100 個で best-of-8 の選択を行います。

**指標と仮説。** 指標ごとに、用量との順位相関、検出できる最小の用量、誤警報率、静止した動画とゆっくりズームする動画のスコアを測ります。主張：5 種類のドリフトのうち少なくとも 2 種類では、大半の指標の用量反応（dose-response）が平坦か非単調になり、失敗している指標で選ぶと、ランダムに選ぶより真の再訪誤差が大きくなる。すべての指標が単調であるか、失敗している指標でもなお役立つなら、反証されます。

**リスク。** 仕込んだドリフトは、モデルが起こすドリフトとは似ていないかもしれません。実際のロールアウトの一部を人間が評価することが、その歯止めになります。**投稿先：** ICCV 2027 または SIGGRAPH Asia 2027。

### アイデア 3. 布は伸びない：学習した判定者を使わない物理テストとしての片側制約

**概要。** 織物の布は自由に曲がりますが、糸の方向にはほとんど伸びません。同じたて糸またはよこ糸の上に印をつけた 2 点は、静止時の距離より目に見えて離れることはありません。この不等式は点の追跡（point track）だけから確認できます。有効なものと、わざと伸びるようにしたものの 2 種類のシミュレーションによる対照を*同じようにレンダリングして*テストを作り、動画モデルがこの不等式に違反する頻度を測り、さらに同じクリップで、学習した物理の判定者（judge）を監査します。

**根拠。** PhyProbe（NeurIPS 2026）は、著者らの知る限り、品質、シーン、プロンプト、生成器を固定したまま物理的な一貫性を変化させる、信頼できる人手の注釈付きのベンチマークはないと述べています。WMReward（CVPR 2026）は、その批評家が材料の性質を十分に捉えていないことを指摘しています。PhysCoRe（CoRL 2026）と RealSimLoop（Cen et al.、出版済み、SIGGRAPH Asia 2026、[DOI](https://doi.org/10.1145/3829340.3842376)、[arXiv:2609.09828](https://arxiv.org/abs/2609.09828)）は、どちらも変形体を正しく扱うために明示的な微分可能シミュレータを必要とします。PhysInOne（Zhou et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Zhou_PhysInOne_Visual_Physics_Learning_and_Reasoning_in_One_Suite_CVPR_2026_paper.html)、[arXiv:2604.09415](https://arxiv.org/abs/2604.09415)）は、シミュレーションによる正解データを使って、3D ダイナミクスのモデル化における弱点を明らかにしています。

**空白と最も近い研究。** PDI-Bench（[arXiv:2605.15185](https://arxiv.org/abs/2605.15185)、プレプリント）は、追跡に基づく剛性の残差をすでに計算していますが、対象は剛体の構造で、無効な対照はありません。PhysResponse（[arXiv:2611.24419](https://arxiv.org/abs/2611.24419)、プレプリント）は、シミュレータの逆問題を解くことで、生成された剛体運動の重力と摩擦を復元します。どちらも、品質をそろえた無効な対照を用いて、材料の片側制約（one-sided constraint）を検証してはいません。

**方法。** 織り目にそろえた格子の印をつけた布のあるシーンを使います。フレーム 0 では静止状態の布がカメラに正対しているので、静止長（rest length）がピクセル単位でわかります。点のペアはたて糸とよこ糸の線に沿ってだけ取ります。織物の布はせん断（shear）するので、対角方向の距離は正当に伸びうるからです。静止長 $\ell\_{ij}$、画像上の距離 $d\_{ij}(t)$ の追跡したペア $(i, j)$ について、違反とは次の状態です。

$$
d_{ij}(t) > (1 + \tau)\, \kappa\, \ell_{ij},
$$

ここで $\kappa$ はカメラに近づく動きによるスケール変化の上限、$\tau$ は実際の布でのトラッカーの誤差より大きく設定したマージンです。このテストは一方向にだけ健全です。短い距離は常に正当（折り目）ですが、糸の方向に長くなるのは正当ではありません。伸びる対照は、同じシーンを低い伸び剛性でシミュレートしたものです。この伸び剛性を決めるのが、まさにこのサイトのホームページにある XPBD の布のコンプライアンス（compliance）パラメータです。

**最初の実験（6 週間、GPU 1 枚）。** 有効な版と伸びる版を持つシミュレーションのシーン 60 個と実際のクリップ 10 本、オープンな画像から動画へのモデル 5〜6 個を使います。続いて、学習した判定者 2〜3 個で対照を採点します。

**指標と仮説。** 仮説：現在のモデルでは、追跡したペアの 20% 超が 3 秒以内に静止長を 10% より大きく上回り、実際の動画では 2% 未満である。違反と視覚的な品質の相関は弱い（$\lvert r \rvert < 0.3$）。学習した判定者が有効な対照と伸びる対照を分ける性能は、AUROC で 0.7 未満である。

**リスク。** 生成された布でトラッカーが失敗すると、伸びのように見えることがあるので、トラッカーの生存曲線を報告します。材料が 1 つでは範囲が狭いので、2 つ目の制約（剛体のペアの距離）で広げます。**投稿先：** ICCV 2027。シミュレーション中心の版なら SCA 2027。

### アイデア 4. r = 0.9 は何を意味するのか：方策評価のためのヌル評価器と実試行換算

**概要。** 方策の行動を見ることができない評価器を定義し、出版された相関のどれだけをそれらが再現するかを測り、そろえた初期状態でのエピソード単位の一致を加え、評価器の質を*想像したロールアウト 1 回が実試行何回に相当するか*に換算します。

**根拠。** 3.8 節の数値です。研究室内では $r$ が 0.78 から 0.995（WorldGym、dWorldEval、DreamDojo）である一方、多様なシーンでは順位の誤りと、わずかな試行の節約しか見られません（PolaRiS、AnyRank）。Action Influence Maximization（CoRL 2026）は、デモンストレーションで学習したモデルが、行動にかかわらずエキスパートらしい未来を描画しうることを示しています。これはまさに、ヌル評価器が利用するものです。

**空白と最も近い研究。** タイトルの問いは、ちょうど理論の側から問われたところです。*Ninety-Six Percent Correct*（Viola、プレプリント、2026 年 11 月、[arXiv:2611.41627](https://arxiv.org/abs/2611.41627)）は、報告された相関が意思決定のリグレット（regret）について何を保証するかを導き、11 本のロボット評価の論文に載っている 51 個の相関のどれも、タスクごとの方策の選択を最良から 5 ポイント以内に収めることを保証しない（最も高い 0.995 でも 14.4 ポイントの損失を排除できない）ことを示し、相関はタスクの難しさだけでも得られうると指摘しています。これは公開済みの表を再分析したもので、評価器は動かしていません。*World Models Need Not Be Right to Rank Policies Right*（[arXiv:2611.01139](https://arxiv.org/abs/2611.01139)、NeurIPS 2026 のワークショップ論文）は、2 つの DeepMind Control のタスクで、学習した状態ベースのモデルを調べています。順位付けは強いまま（Kendall $\tau$ は 0.962 と 0.800）ですが、そろえた初期状態での監査は分散をほとんど減らしません。統計の道具もあります。SureSim（Badithela et al.、プレプリント、2025 年 10 月、[arXiv:2510.04354](https://arxiv.org/abs/2510.04354)）は、物理シミュレータについて実試行とシミュレーション上の試行を組み合わせます。今回の検索で見つからなかったのは、*動画の*評価器についての実証的な対応物です。同じパイプラインで動かす行動を見ないベースライン、そろえた開始状態でのエピソード単位の一致、そして実試行との交換レートです。

**方法。** 3 つのヌルを用意します。最初のフレームと指示から成功を予測するもの、別のエピソードの行動を与えた世界モデル、参照方策の行動を与えた世界モデルです。次に統計です。エピソードの実際の結果を $y$、同じ初期状態からの評価器の結果を $f$ とします。対になった $n$ 回の実試行と $N \gg n$ 回の想像したロールアウトがあるとき、成功率の制御変量による推定量は次のとおりです。

$$
\hat\theta = \bar y_n - c\,\big(\bar f_n - \bar f_N\big),
\qquad
\operatorname{Var}\big(\hat\theta\big) \approx \frac{\sigma_y^2\,(1 - \rho^2)}{n} \quad \text{for the best } c,
$$

ここで $\rho$ は $y$ と $f$ の*エピソード単位の*相関です。つまり、評価器を使った $n$ 回の実試行は、評価器なしの最大で $n / (1 - \rho^2)$ 回に相当します。追加のロールアウトの数 $N$ が有限で、$c$ を最適に選ぶと、この倍率は $1 / (1 - \rho^2 N / (n + N))$ です。最初の想像のロールアウトは 1 回あたり実試行 $\rho^2$ 回分の価値があり、その後のものはそれより小さくなります。この $\rho^2$ が仮説 (c) の交換レートです。エピソード単位で $\rho = 0.3$ の評価器が増やす実効的な試行数は最大でも 10% で、これはタスクをまたいだ集計の $r$ がいくつであっても変わりません。

**最初の実験（6 週間、ロボットなし）。** シミュレータを「現実」として使います。LIBERO または ManiSkill の 10 タスクで、質を段階的に変えた 6 つの方策、オープンな行動条件付き世界モデル 1 つ、そして 3 つのヌルです。第 1 週に、初期条件をそろえた公開の実データのペアの集合があるかどうかを確認します。最初の候補は GigaWorld-1（アイデア 2）の WMBench で、著者らは世界モデルのロールアウトと実機での実行をペアにしたものだと説明し、公開するとしています。

**指標と仮説。** (a) 分布内の設定では、ヌルが $r^2$ の過半を再現する。(b) 集計の $r$ が 0.8 を超える場合でも、そろえた初期状態でのコーエンのカッパ（Cohen's kappa）は 0.4 未満である。(c) 多様なシーンでは交換レート $\rho^2$ が 0.3 未満であり、想像のロールアウト 1 回は実試行 0.3 回未満の価値しかない。ヌルのスコアがゼロに近く、ペアでの一致が高ければ、現在のやり方の正しさが裏付けられます。これも出版する価値のある結果です。

**リスク。** 公開されたペアの実データがなければ、シミュレータを現実とみなす研究では、実機についての主張は弱くなります。2026 年 10 月と 11 月の 2 本の論文がすでにこの問いに取り組んでおり、1 本は理論から、もう 1 本は状態ベースのモデルで迫っているので、先を越されるリスクは高いです。**投稿先：** CoRL または RSS 2027、TMLR。

### アイデア 5. データの中で行動はどれだけ重要か：オフラインの行動影響の監査

**概要。** Action Influence Maximization は、オンラインで新しいデータを集めることで弱い制御可能性を改善しましたが、ほとんどのグループにできるのは、何で学習するかを選ぶことだけです。遷移ごとの行動影響を推定する安価なオフラインの推定量を作り、真の値がわかっている場合でそれを検証し、それを使って公開のロボットデータセットの行動影響の分布を調べ、影響で選んだ部分集合がより制御しやすい世界モデルを学習させるかどうかを検証します。

**根拠。** データセットによる上限と、シミュレーションで、能動的に集めた 500 エピソードと 3k のデモンストレーションが、制御可能性において 300k のエキスパートエピソードに並ぶという著者らの報告（CoRL 2026）。World-in-World（ICLR 2026）：Web で事前学習した生成器は、未知の環境で行動による制御を無視します。CureWM（Xu et al.、プレプリント、2026 年 10 月、[arXiv:2610.09134](https://arxiv.org/abs/2610.09134)）：著者らは、取り置いた 484 の失敗の反実仮想（counterfactual）について、公式データで微調整した後に 80% の楽観（optimism）を報告しています。OPIE（Zhou et al.、プレプリント、2026 年 11 月、[arXiv:2611.39268](https://arxiv.org/abs/2611.39268)）：世界行動モデルは指令どおりにアームを動かしながら、別の行動の結果として生じる物体の状態を示すことがあります。

**空白と最も近い研究。** 既存の公開コーパスの行動影響を測った論文も、オフラインの推定値を学習したモデルの制御可能性に照らして検証した論文も、今回の検索では見つかりませんでした。*Beyond Prediction Gain*（Zhou et al.、プレプリント、2026 年 11 月、[arXiv:2611.17775](https://arxiv.org/abs/2611.17775)）は、潜在行動（latent action）について、将来の予測の改善が行動ではなく、現在の状態、エピソードの進み具合、タスクの識別から来ることがあると警告しています。以下の推定量も予測の改善量なので、同じ負の対照が必要です。*Robot Data Curation with Mutual Information Estimators*（Hejna et al.、出版済み、RSS 2025、[RSS](https://www.roboticsproceedings.org/rss21/p023.html)、[arXiv:2502.08623](https://arxiv.org/abs/2502.08623)）も相互情報量の推定でデータを評価していますが、そこで測るのは状態と行動の間の相互情報量で、デモンストレーションを選別する対象は世界モデルではなく方策です。DisCo（[arXiv:2606.07967](https://arxiv.org/abs/2606.07967)、プレプリント）は、カメラ追従の悪さをカメラの表現のもつれ（entanglement）に帰しています。これは、統制すべき競合する説明です。

**方法。** 凍結した動画エンコーダの特徴の上で、次の特徴を予測する小さな予測器を、行動ありとなしの 2 つフィットします。遷移の影響は、交差フィット（cross-fitting）した誤差の差です。

$$
I(s_t, a_t) = \big\lVert g(s_t) - \phi(s_{t+1}) \big\rVert^2 - \big\lVert h(s_t, a_t) - \phi(s_{t+1}) \big\rVert^2 .
$$

図は、この量がなぜ制御可能性を予測するのかを、線形のトイ例で示しています。エキスパートのエピソードはゴールへ向かって操縦するので、行動はほぼ状態の関数になります。実際のモデルの暗黙的な正則化の代わりとして重み減衰（weight decay）を使うと、エキスパートのデータだけにフィットしたモデルは、行動にかかわらずほぼ同じ次の状態を予測します。10 個のランダムなエピソードがこれを直しますが、それはランダムなエピソードがデータのかなりの割合を占めている間に限られます。図の影響の推定値は、上の差のガウス版（行動なしと行動ありの、取り置きデータでの残差共分散の対数比の半分で、線形ガウスのデータでは $I(a; s' \mid s)$ に等しい）で、どのモデルを学習するよりも前に計算できます。

{% include blog_figure.liquid path="assets/img/blog/world-models/06-action-influence.svg" width="100%" caption="制御可能性はなぜデータに依存するのか（線形の世界モデル s' = A s + B a による NumPy のトイ例）。エキスパートのエピソードはゴール g へほぼ決定的に向かう（灰色の経路）ので、行動はほぼ状態の関数になります。ランダムなエピソードは行動を独立に変えます。左：黒い状態から、指令した 8 つの行動が矢印の先端に至ります。100 個のエキスパートエピソードに重み減衰（$\lambda = 10^{-3}$）でフィットしたモデルは、行動にかかわらずほぼ同じ次の状態を予測します（オレンジ）。10 個のランダムなエピソードを加えると直ります（紫の輪）。右上：エキスパートのエピソード数 $N$ に対する反実仮想の行動追従誤差（10 回の実行の中央値と四分位）。重み減衰がなければ、エキスパートのデータだけでも最終的には B を同定できます（10 エピソードで 0.28、30 000 エピソードで 0.005）。重み減衰があると、エキスパートのみのモデルはどのデータ量でも行動を無視し（約 1.1）、同じ 10 個のランダムなエピソードは、それがデータのかなりの割合を占める間しか役に立ちません（エキスパート 10 エピソードで 0.02、30 000 エピソードで 0.97）。右下：各データセットの行動影響。現在の状態が与えられたときに行動が次の状態について持つ情報の推定値で、学習の前に計算します。エキスパートのデータでは 0.24 nats で、エキスパートのデータがランダムなエピソードを薄めるにつれて 3.75 から 0.31 に下がります。正則化ありの誤差曲線は、これと逆向きに動きます。" %}

エキスパート、ノイズを含むエキスパート、ランダムなプレイのデータを既知の割合で混ぜたシミュレーションで検証します。次に、2 つの公開データセットを、シーン、タスクの段階（到達、接触、運搬）、行動の次元ごとに監査し、同じサイズとステップ数で 5 つの部分集合を比べます。全体、ランダム、状態をそろえたランダム、影響の上位、エキスパートのみです。

**最初の実験（5 週間、GPU 2〜4 枚）。** まずシミュレーションによる混合データ。次に、事前計算した特徴による 2 つのデータセットの監査と、そのうち 1 つでの、小さな潜在世界モデルによる 5 つの部分集合の比較です。シードを変えた 5 回の学習が予算に収まるようにするためです。

**指標と仮説。** 仮説：データセット単位の影響と、独立に測った制御可能性（復元したエンドエフェクタの姿勢）の順位相関が 0.7 を超え、影響の上位 20% の部分集合が、状態をそろえたランダムな部分集合を上回る。相関がゼロに近ければ、反証されます。

**リスク。** このような推定量は、見た目の変化が激しい遷移を高く評価してしまうことがあります。既知の混合データでのテストが、その歯止めです。元の著者ら自身がオフラインのフィルタリングに言及しているので、先を越されるリスクは高いです。**投稿先：** CoRL または RSS 2027。

### アイデア 6. 何部屋まで覚えられるか：世界モデルの記憶の容量曲線

**概要。** 記憶の論文は、1 つか少数の固定した回り道の長さで想起（recall）を報告しています。覚えるべき量そのものを変えて調べた論文は、今回の検索では見つかりませんでした。情報量がわかっている複数の部屋からなる世界をプロシージャルに生成し、巡回を正解のコンテキストとして与え、世界が大きくなるにつれての想起を、部屋を一度も見ていないモデルと比べて測ります。そうすれば、容量（capacity）を部屋の数で、また記憶トークンあたりのビット数で述べられます。

**根拠。** GIM-World はどんな履歴も固定数のトークンに圧縮し、1 つの合成ベンチマークで評価されています。著者らによれば、MemLearner の記憶は生成時間に比例して増えます。OctWorld と Persistent Planar Memory は、それぞれが到達したサイズで比較されています。知覚の側では、Cambrian-S（Yang et al.、出版済み、ICLR 2026、[OpenReview](https://openreview.net/forum?id=rBFDvZu6pb)、[arXiv:2511.04670](https://arxiv.org/abs/2511.04670)）が、空間的な想起が 10 分の動画での 38.3% から 60 分の動画での 6.0% に下がると報告しています。

**空白と最も近い研究。** Echo-Memory（[arXiv:2606.09803](https://arxiv.org/abs/2606.09803)、プレプリント。第 3 回）は、1 つのバックボーンと 1 つの学習データセットの上で、容量も含めた記憶の*設計*を比べています。そのため、このアイデアでは、もう一方の軸である世界の大きさを変えます。その公開コードとチェックポイントは自然なテストベッドです。WorldTrace（Wu et al.、採択、NeurIPS 2026、[arXiv:2608.07408](https://arxiv.org/abs/2608.07408)）の LoopBench は、ループが通る中間のシーンを 1〜3 個に変えており、既存の研究で規模の軸に最も近いものです。MIST（[arXiv:2610.23542](https://arxiv.org/abs/2610.23542)、プレプリント）は、記憶の失敗に見えるものの多くが実行の失敗であることを示しており、これが巡回を正解として与える動機になります。

**方法。** 廊下でつながった $K$ 個の部屋があり、各部屋には大きさ $V$ の語彙から引いた識別可能な物体が $m$ 個あります。巡回はすべての部屋を一度ずつ訪れ、その後、調べる部屋に戻ります。物体を独立に引くなら、世界が持つ情報量は次のとおりです。

$$
B = K\, m \log_2 V \ \text{bits},
$$

事前分布だけのフロアと比べた想起の正解率は、保持されたビット数に換算できます。$K \in \\{2, 4, 8, 16, 32\\}$ を掃引し、モデルが許す場合は記憶トークンの数も掃引します。各点の横に、保存のバイト数とステップあたりの読み出しトークン数を報告します。

**最初の実験（6 週間）。** $K$ ごとに 30 の世界を作る生成器。固定トークンの記憶 1 つを 2 つのサイズで（2 つのサイズのチェックポイントか学習レシピがあるかを第 1 週に確認します。なければ、それを学習することが主なコストになります）、さらにフレーム検索の記憶 1 つと明示的な 3D 記憶 1 つをケーススタディとして評価します。

**指標と仮説。** 事前登録する主張は 1 つです。固定トークンの記憶では、想起は容量 $K^\star$ までは上限近くにとどまり、その後フロアに向かって下がり、$K^\star$ はトークンの数とともに増える。記憶のサイズにかかわらず想起が $K = 2$ から滑らかに劣化するなら、反証されます。

**リスク。** 合成した屋内の世界は、ゲームで学習したモデルにとって分布外です。また、系統ごとにモデルが 1 つでは、系統の違いとバックボーンの違いが交絡します。**投稿先：** ICCV 2027 または SIGGRAPH Asia 2027。

### アイデア 7. 見たのか、想像したのか：自前で構築した 3D 記憶のどこが誤っているかを、何らかの確信度の信号で予測できるか

**概要。** 自分のフレームを 3D の記憶に持ち上げる世界モデルは、観測した幾何の隣に作り出した幾何を書き込み、そのうえで両方を条件とします。何らかの不確実性の信号が誤った要素を上位に順位付けできるかどうかを、スキャンと照らして検証します。高価な信号（サンプルした補完どうしの不一致）と、コストのかからない 2 つの信号（観測した視錐台からの距離、再構成器自身の確信度）を比べます。

**根拠。** AnchorWeave の著者らは、Spatia のような統合された再構成はずれを記憶に焼き込むと論じ、自分たちの局所的な記憶にも、残った誤差が書き込まれうると述べています（3.2 節）。Lyra 2.0 はフレームごとの幾何を保持しますが、それを情報の振り分けにしか使わず、見た目は生成の事前分布に任せています。3.2 節のトイ例の 3D 検索ルールがうまく働くのは、トイ例の幾何が正確だからにすぎません。*Schrödinger's Navigator*（He et al.、採択、CoRL 2026、[arXiv:2512.21201](https://arxiv.org/abs/2512.21201)）は、想像した 3D の未来のアンサンブルの上でプランニングし、較正された想像を今後の課題に挙げています。CaliBench は、動画モデルのサンプルの多様性が較正された分布ではないことを示しているので、サンプル間の不一致は仮定するのではなく、検証しなければなりません。

**空白と最も近い研究。** World-delta（[arXiv:2611.25802](https://arxiv.org/abs/2611.25802)、プレプリント、2026 年 11 月）は、逐次的な 3D シーン生成において、観測に支えられた内容と暫定的な仮説をすでに分けています。したがって、その区別自体はすでに押さえられています。ただし、その要旨にはスキャンに対する較正のテストは報告されておらず、統合するのは新しい実画像であって、動画モデル自身のフレームではありません。FoundationCov（[arXiv:2611.39478](https://arxiv.org/abs/2611.39478)、プレプリント）は、フィードフォワードの幾何モデルに共分散を加えます。これはコストのかからない信号の候補です。C3（Mei et al.、プレプリント、2025 年 12 月、[arXiv:2512.05927](https://arxiv.org/abs/2512.05927)）は、生成した各フレームについて密で較正された信頼度を出力するように動画モデルを学習します。コードが手に入るなら、比較に加えるべきモデル自身の信号です。

**方法。** 記憶のすべての要素に、観測済み、生成、生成後に確認済み、のいずれかのタグを付けます。スキャンした屋内シーンで、生成してから持ち上げるパイプラインに数枚の実際のビューを与え、固定した経路に沿って $K = 8$ 個の補完をサンプルし、それらを 1 つのフィードフォワード再構成器で持ち上げ、スキャンと比べます。各信号で要素を順位付けし、**スパース化曲線**（sparsification curve）を描きます。最も不確かな割合を取り除き、残りの誤差をプロットするのです。誤差は、入力のビューか後のビューが幾何を決める場所でだけ数えます。そのため、一度も見ていない領域のもっともらしいが異なる補完は、誤りとは採点されません。

**最初の実験（6 週間）。** スキャンしたシーン 50 個と 3 つの信号。どれかが勝った場合に限り、閉じたループ 100 個で書き込みゲート（write gate）を試します。

**指標と仮説。** スパース化曲線の下の面積。主張：サンプル間の不一致に再投影の一貫性を加えたものは、コストのかからない 2 つの信号のどちらよりも面積が小さく、その差のシーン単位のブートストラップ区間はゼロを含まない。引き分けも有用な結果です。$K$ 倍の計算が不要になるからです。

**リスク。** 引き分けになる可能性はかなり高いです。明示的な記憶のモデルのオープンなコードは不完全かもしれません。**投稿先：** ICCV 2027 または 3DV 2028。

### アイデア 8. シーンが変われば確率も変わるか：ガイダンスと選択のもとでの条件付き較正

**概要。** 結果の確率が*目に見える*パラメータ（ゴルトンボードの傾き、くさびの上でボールを放す位置のずれ）の既知の関数になっている、パラメトリックなシーンをレンダリングします。モデルの結果の頻度がその関数に従うかどうか、そして classifier-free guidance と best-of-N の選択がそれにどう影響するかを測ります。

**根拠。** CaliBench は、6 つの画像から動画へのシステムの結果の周辺頻度を、閉じた形の参照分布に照らして検証しました。付録では、1 つのモデルと 1 つのシーンについて classifier-free guidance のスケールを振っています。Uncertainty DMD は、少ステップの生徒モデルにおける多様性の崩壊を記録しています。DeltaTok の著者らは、best-of-many の学習には分布に関する目的関数がないと指摘しています。Physics-IQ Verified のリーダーボードの上位 4 件は、いずれも WMReward による best-of-N の選択を使っています（4.1 節）。Self Forcing によって、教師から生徒への段階をオープンな重みで再現できます。

**空白と最も近い研究。** *What One Sample Cannot See*（[arXiv:2611.25632](https://arxiv.org/abs/2611.25632)、プレプリント、2026 年 11 月）は、ノイズ除去のステップを減らすと未来どうしのばらつきが小さくなり、物理のスコアが上がりうることをすでに示しています。ステップ数の問いは先を越されています。条件付きの問いにも決定論的な先例があります。GeoFlip（Li et al.、プレプリント、2026 年 10 月、[arXiv:2610.42002](https://arxiv.org/abs/2610.42002)）は、最初のフレームの幾何を変えると結果が反転するかを検証し、PhysResponse（[arXiv:2611.24419](https://arxiv.org/abs/2611.24419)、プレプリント）は、臨界的な遷移の前後のペアについて、モデルが両方の結果を再現することはまれだと報告しています。CaliBench の著者らは、参照分布を意図的に偏らせたシーンを今後の課題に挙げており、彼らのガイダンスのスイープは 1 つのモデルと 1 つのシーンだけです。そこでこのアイデアは、今回の検索で見つからなかったものの上に組み立てます。目に見えるパラメータに沿った結果の*確率曲線*と、1 つの系統のオープンな重みでのガイダンスと選択の段階です。

**方法。** パラメータ $\theta$ について、シミュレータは $10^4$ 回の実行から参照の結果確率 $p\_{\mathrm{ref}}(\theta)$ を与え、モデルは 100〜200 サンプルから $p\_{\mathrm{model}}(\theta)$ を与えます。スコアは 2 つです。

$$
\mathrm{TV}(\theta) = \tfrac12 \sum_{o} \big\lvert p_{\mathrm{model}}(o \mid \theta) - p_{\mathrm{ref}}(o \mid \theta) \big\rvert,
\qquad
\text{slope ratio} = \frac{\partial p_{\mathrm{model}} / \partial \theta}{\partial p_{\mathrm{ref}} / \partial \theta}.
$$

モデルは、平均では全変動（total variation）が小さいのに、傾きの比がゼロに近いことがありえます。結果の全体的な割合は正しいのに、シーンが変わってもそれが変わらないのです。判読できないサンプルは独立した結果のクラスとして数えるので、パイプラインのある段階が、描画に失敗することで較正されているように見えることはありません。

**最初の実験（4 週間、GPU 2〜4 枚）。** シーン 4 つ（それぞれパラメータの値 3 つ）、オープンな教師と生徒のペア 1 組、教師のガイダンスのスケール 3 つ。最初の段階ではセルあたり 100 サンプルで、短いクリップは約 5,000 本です。選択はサンプルをまとめ直して模擬します。

**指標と仮説。** 仮説：周辺分布が較正されているように見える場合でも、条件付きの傾きは参照の傾きの半分未満である。全変動はガイダンスのスケールとともに増え、物理の批評家による選択のもとでさらに増える。

**リスク。** モデルがそもそもシーンを描画できないかもしれず、その場合は較正と能力が交絡します。実際に撮影した小さな対照セットが助けになります。CaliBench の著者らは偏った参照分布への拡張を今後の課題に挙げているので、先を越されるリスクは高いです。**投稿先：** NeurIPS 2027 Datasets and Benchmarks または TMLR。

### アイデア 9. 焼き込み照明は古くなる：生成したウォークスルーの不整合の放射測定的（radiometric）な分解

**概要。** 生成したウォークスルーを 3D に持ち上げると、フレーム間の測光的な（photometric）不整合が、フローター（floater）や継ぎ目になります。スキャンした幾何の上で、表面点ごとの色の分散のうち、カメラ的な効果（フレームごとのゲインとホワイトバランス）、空間的に変化するトーン、視点依存性がそれぞれどれだけを説明するかを測り、最初の 2 つを持ち上げる前に取り除くと、取り置いたビューが改善するかどうかを検証します。

**根拠。** Lyra 2.0 の著者らは、動画モデルが学習データの撮影（DL3DV）の露出のばらつきを再現することがあり、そうした測光的な不整合がフィードフォワードのガウシアン再構成にアーティファクトを生みうると述べています。WorldExplorer（Schneider et al.、出版済み、SIGGRAPH Asia 2025、[DOI](https://doi.org/10.1145/3757377.3763946)、[arXiv:2506.01799](https://arxiv.org/abs/2506.01799)）は、ちらつきがフローターにつながると報告しています。OmniX（Huang et al.、出版済み、ECCV 2026、[DOI](https://doi.org/10.1007/978-3-032-37271-0_30)、[arXiv:2510.26800](https://arxiv.org/abs/2510.26800)）はパノラマのシーンの PBR マテリアルを予測しますが、金属度（metallic）の予測は弱いです。DAGS（出版済み、SIGGRAPH Asia 2026 Technical Communications、[DOI](https://doi.org/10.1145/3829339.3847818)、[arXiv:2610.02567](https://arxiv.org/abs/2610.02567)）は、生成的なレンダリングに残る鏡面反射のちらつきを報告しています。

**空白と最も近い研究。** WildAnySplat（Shaw et al.、出版済み、SIGGRAPH Asia 2026、[DOI](https://doi.org/10.1145/3829340.3842323)、[arXiv:2611.31023](https://arxiv.org/abs/2611.31023)）は、*実際の*写真での照明と ISP のばらつきに対して、再構成器の内部でフィードフォワードのスプラッティングを頑健にします。補正のモデルは借り物です。Lyra 2.0 の著者らは、対策の 1 つとして PPISP（Deutsch et al.、出版済み、CVPR 2026、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Deutsch_PPISP_Physically-Plausible_Compensation_and_Control_of_Photometric_Variations_in_Radiance_CVPR_2026_paper.html)、[arXiv:2601.18336](https://arxiv.org/abs/2601.18336)）を挙げており、放射輝度場のための視点ごとのバイラテラルグリッド（bilateral grid）は *Bilateral Guided Radiance Field Processing*（Wang et al.、出版済み、SIGGRAPH 2024 / ACM TOG 43(4)、[arXiv:2406.00448](https://arxiv.org/abs/2406.00448)）によるものです。どちらも実際の撮影のために作られました。*生成された*動画の不整合が実際の撮影と比べてどれほど大きいのか、そのどの部分が補正できるのかを測った研究は、今回の検索では見つかりませんでした。

**方法。** オープンなカメラ制御モデルを、スキャンしたシーンの実際の最初のフレームで条件付け、記録した経路に沿って生成し、フレームをスキャンに位置合わせして、表面点 $p$ とフレーム $f$ ごとの色のサンプル $c\_{p,f}$ を集めます。次の階層をフィットします。

$$
c_{p,f} \approx G_f\, a_p \;\;\to\;\; G_f(u_{p,f})\, a_p \;\;\to\;\; G_f(u_{p,f})\, a_p(\omega_{p,f}),
$$

つまり、フレームごとの $3 \times 3$ のゲインとホワイトバランス $G\_f$、次に画像上の位置 $u$ で空間的に変化する版（バイラテラルグリッド）、そして方向 $\omega$ に依存する見た目です。各レベルで説明される分散と残差を、露出の振る舞いをそろえた実際の撮影による対照とともに報告します。

**最初の実験（5 週間、推論のみ）。** スキャンしたシーン 40 個、オープンなモデル 2〜3 個。続いて、フィードフォワードのガウシアン再構成器 1 つの前に補正を入れます。

**指標と仮説。** 仮説：位置合わせした点での色の分散は、条件をそろえた実際の撮影の少なくとも 2 倍である。フレームごとの補正で、超過分の過半が取り除かれる。持ち上げる前に補正すると、取り置いたビューの PSNR が少なくとも 0.5 dB 上がる。

**リスク。** 位置合わせは、幾何的に安定したロールアウトでしか成功しません（生存者バイアス（survivorship bias）。報告すべきです）。頑健な再構成器がすでにそのばらつきを吸収しているかもしれませんが、その場合でも測定結果は意味を持ちます。**投稿先：** SIGGRAPH Asia 2027 または Eurographics 2028。

### アイデア 10. 生成した 3D シーンのどの欠陥がロボット学習を損なうのか

**概要。** 生成されたシーンはレンダリングの品質と安定性のチェックで判断されていますが、身体性 AI での目的は方策を学習させることです。オープンな生成器が実際にどんな欠陥を生むかを測り、その欠陥を較正した用量できれいなインタラクティブシーンに注入し、方策の転移を測ります。

**根拠。** 3.3 節の CoRL 2026 の研究（実機の成功率が 21.7% から 75% へ。ピックアンドプレースのみ）。REST3D と S4R（Dou et al.、出版済み、ACM TOG 45(6)、[DOI](https://doi.org/10.1145/3842510)、[arXiv:2609.20524](https://arxiv.org/abs/2609.20524)）は安定性とめり込みを修復し、方策の結果ではなく、物理的な妥当性の指標で検証しています。PolaRiS は単純なシステム同定（system identification）で $r = 0.83$ に達するので、許容できる欠陥もあります。WorldGen の世界は静的です。

**空白と最も近い研究。** YUBI-Real2Sim（[arXiv:2610.17521](https://arxiv.org/abs/2610.17521)、プレプリント）は、スプラットのアーティファクトが方策の*評価*にどう影響するかを測っています。著者らは、その結果からはまだシーンを受け入れるための一般的なルールは得られないと述べています。扱っているのは再構成の視覚的なアーティファクトであり、生成されたシーンの物理的な欠陥も、学習にとっての価値も扱っていません。

**方法。** ステップ 1、統計：オープンなシーン生成器 2〜3 個を固定したプロンプトのセットで実行し、衝突メッシュの誤差、スケールの誤差、カテゴリーの典型的な値に対する摩擦と質量の誤差（生成された物体には正解がないため）、関節でつながるべき部品が剛体として融合してしまった割合、テクスチャと照明の誤差を測ります。ステップ 2、注入：測定した範囲にわたる 4 段階の大きさで、各欠陥を手作りのきれいなシーンに、単独で、またペアで適用します。ステップ 3：標準的な視覚のランダム化を使って欠陥のあるコピーで方策を学習させ、きれいなシーンと、物理エンジンの異なる 2 つ目のシミュレータで評価します（[身体性 AI 第 3 回]({{ '/blog/2026/embodied-ai-03-simulation-platforms/' | relative_url }})）。

**最初の実験（6 週間）。** 50 個のシーンで欠陥の統計をとります。スキル 3 つ、欠陥 5 つ、用量 4 段階、さらにペア 3 組で、GPU 並列のシミュレータ上で約 70 回の短い学習を行います。

**指標と仮説。** 仮説：測定した中央値の用量で、少なくとも 1 つの幾何または物理の欠陥が転移の成功率を 10 ポイント超下げる一方、見た目の欠陥による低下は 3 ポイント未満である。少なくとも 1 組の欠陥のペアは、それぞれの影響の和より悪い。フィットした欠陥スコアが、取り置いた 30 個の生成シーンを学習にとっての価値で順位付けする際にレンダリングの指標より優れるかどうかは、6 週間を超えた後続の実験で検証する。

**リスク。** 「ランダム化のもとでは見た目より物理が重要だ」というのは sim-to-real の経験則に近いので、新規性を担うのは、測定した用量と相互作用です。シミュレータ間の転移（sim-to-sim）は実機を反映しないかもしれません。**投稿先：** SIGGRAPH Asia 2027 または CoRL 2027。

### 選ばれなかったもの

13 の候補は選ばれませんでした。参考になるのは、先を越されたものです。共通のバックボーンでの記憶設計の比較（Echo-Memory）、ノイズ除去のステップが結果の多様性に与える影響（*What One Sample Cannot See*）、そして 2026 年のプレプリントがすでに押さえている、動的な記憶のための書き込み方針（write policy）のアイデアのいくつかです。教訓：**推論だけで済むきれいなアイデアの半減期は数か月です**。始める週に arXiv を確認してください。

## 7. 始め方

第 1〜5 回を読み終えた人のための**読む順番**：

1. *評価。* World-in-World、次に Flip Test と CaliBench。「良い」が何を意味しないのかがわかります。
2. *記憶。* Spatia か OctWorld（明示的）、MemLearner（学習された読み出し）、ReMind（動的）、そして反論として AnchorWeave。
3. *JEPA の系譜。* LeWorldModel、階層的プランニング、そして予測とプランニングのギャップについて RC-aux と DRILL。
4. *ロボット。* Cosmos Policy と Fast-WAM、Action Influence Maximization、PolaRiS と AnyRank。
5. *グラフィックス寄り。* Lyra 2.0、WorldGen、Matrix-Game 4.0、そして強化学習のための生成 3D 世界についての CoRL 2026 の論文。

**リソース。**

- キーワード「world model」で閲覧できる論文集：[ICML 2026（PMLR 306）](https://proceedings.mlr.press/v306/)、[CVPR 2026 オープンアクセス](https://openaccess.thecvf.com/CVPR2026?day=all)、[NeurIPS 2025 の論文集](https://proceedings.neurips.cc/paper_files/paper/2025)、[RSS の論文集](https://www.roboticsproceedings.org/)。
- arXiv API（[export.arxiv.org](https://export.arxiv.org/api/query?search_query=all:%22world+model%22&max_results=5)）は、タイトル、著者、そして著者が採択を記すコメント欄を返します。本記事のステータスはここから出発し、論文が上の論文集に載っている場合はそれと照合しました。
- 本シリーズのための、このブログの文献リスト。サイトのリポジトリの `docs/reading-lists/world-models.md` にあります。

**試してみましょう。** このサイトのホームページにある XPBD の布のデモ（[インタラクティブラボ]({{ '/' | relative_url }}#lab)）は、アイデア 3 の有効な対照と伸びる対照そのものです。硬い布は格子の線に沿った距離を静止長以下に保ちますが、柔らかい（コンプライアンスの大きい）布は保ちません。その隣の Gaussian World のデモは、アイデア 9 がウォークスルーを持ち上げる先のような、小さな明示的な世界です。

## 代表的な論文

| 論文 | 発表先 | 年 | リンク | なぜ重要か |
| --- | --- | --- | --- | --- |
| World-in-World: World Models in a Closed-Loop World (Zhang et al.) | ICLR（口頭発表） | 2026 | [arXiv:2510.18135](https://arxiv.org/abs/2510.18135)、[OpenReview](https://openreview.net/forum?id=yDmb7xAfeb) | 視覚的な品質ではなく、タスクの成功をスコアにする |
| Self Forcing: Bridging the Train-Test Gap in Autoregressive Video Diffusion (Huang et al.) | NeurIPS（スポットライト） | 2025 | [arXiv:2506.08009](https://arxiv.org/abs/2506.08009)、[NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f4823f831af67a3ef15e41a85434422a-Abstract-Conference.html) | リアルタイムの因果的動画モデルの基本レシピ |
| WorldPlay: Towards Long-Term Geometric Consistency for Real-Time Interactive World Modeling (Sun et al.) | ICML | 2026 | [arXiv:2512.14614](https://arxiv.org/abs/2512.14614)、[PMLR](https://proceedings.mlr.press/v306/sun26az.html) | 組み直したコンテキスト記憶によるリアルタイムのインタラクティブ生成 |
| Beyond Pixel Histories: World Models with Persistent 3D State (Garcin et al.) | ICML | 2026 | [arXiv:2603.03482](https://arxiv.org/abs/2603.03482)、[PMLR](https://proceedings.mlr.press/v306/garcin26a.html) | 潜在表現で表した 3D シーンを世界モデルの状態とする |
| WorldCompass: Reinforcement Learning for Long-Horizon World Models (Wang et al.) | ICML | 2026 | [arXiv:2602.09022](https://arxiv.org/abs/2602.09022)、[PMLR](https://proceedings.mlr.press/v306/wang26iu.html) | 強化学習による事後学習。ドリフトの指標が存在しないと明言 |
| Spatia: Video Generation with Updatable Spatial Memory (Zhao et al.) | CVPR | 2026 | [arXiv:2512.15716](https://arxiv.org/abs/2512.15716)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Zhao_Spatia_Video_Generation_with_Updatable_Spatial_Memory_CVPR_2026_paper.html) | 生成したフレームへの SLAM で更新する点群の記憶 |
| OctWorld: Long-Range World-Consistent Video Generation with Octree-Based 3D Mapping (Lv et al.) | ECCV | 2026 | [arXiv:2609.03919](https://arxiv.org/abs/2609.03919)、[DOI](https://doi.org/10.1007/978-3-032-37595-7_16) | 適応的な八分木 TSDF の記憶 |
| AnchorWeave: World-Consistent Video Generation with Retrieved Local Spatial Memories (Wang et al.) | ECCV | 2026 | [arXiv:2602.14941](https://arxiv.org/abs/2602.14941) | 1 つに統合した再構成ではなく、局所的な記憶 |
| MemLearner: Learning to Query Context memory for Video World Models (Yu et al.) | ECCV | 2026 | [arXiv:2606.31734](https://arxiv.org/abs/2606.31734) | 学習された記憶の読み出し |
| Teaching Video Generators to Remember: Eliciting Dynamic Memory for Out-of-Sight State Evolution (ReMind, Xu et al.) | NeurIPS（採択） | 2026 | [arXiv:2605.25333](https://arxiv.org/abs/2605.25333) | 見えないところで変化する動的な状態 |
| Lyra 2.0: Explorable Generative 3D Worlds (Shen et al.) | SIGGRAPH Asia | 2026 | [arXiv:2604.13036](https://arxiv.org/abs/2604.13036)、[DOI](https://doi.org/10.1145/3829340.3842309) | 長いウォークスルーを 3D に持ち上げる。幾何は振り分けにだけ使う |
| WorldGen: From Text to Traversable and Interactive 3D Worlds (Wang et al.) | CVPR | 2026 | [arXiv:2511.16825](https://arxiv.org/abs/2511.16825)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Wang_WorldGen_From_Text_to_Traversable_and_Interactive_3D_Worlds_CVPR_2026_paper.html) | ナビゲーションメッシュで条件付けた、エンジンでそのまま使えるシーン生成 |
| Scaling Sim-to-Real VLA Reinforcement Learning with Generative 3D Worlds (Choi et al.) | CoRL（採択） | 2026 | [arXiv:2603.18532](https://arxiv.org/abs/2603.18532) | 生成した 100 のシーンで VLA を sim-to-real の強化学習で微調整（実機の成功率は 21.7% から 75% へ） |
| LeWorldModel: Stable End-to-End Joint-Embedding Predictive Architecture from Pixels (Maes et al.) | NeurIPS（採択） | 2026 | [arXiv:2603.19312](https://arxiv.org/abs/2603.19312) | 損失 2 項の JEPA 世界モデル |
| Hierarchical Planning with Latent World Models (Zhang et al.) | CoRL（採択） | 2026 | [arXiv:2604.03208](https://arxiv.org/abs/2604.03208) | 実機でのマルチスケールの潜在空間プランニング |
| DRILL: Training World Models to Improve Policies, Not Predict Pixels (Kang et al.) | NeurIPS（採択） | 2026 | [arXiv:2610.30814](https://arxiv.org/abs/2610.30814) | 意思決定を考慮した学習ターゲット |
| The Surprising Difficulty of Search in Model-Based Reinforcement Learning (Chang et al.) | ICML | 2026 | [arXiv:2601.21306](https://arxiv.org/abs/2601.21306)、[PMLR](https://proceedings.mlr.press/v306/chang26a.html) | 完全なモデルでも探索は害になりうる |
| Cosmos Policy: Fine-Tuning Video Models for Visuomotor Control and Planning (Kim et al.) | ICLR | 2026 | [arXiv:2601.16163](https://arxiv.org/abs/2601.16163)、[OpenReview](https://openreview.net/forum?id=wPEIStHxYH) | 方策、プランナー、価値関数としての動画モデル |
| Fast-WAM: Do World Action Models Need Test-time Future Imagination? (Yuan et al.) | NeurIPS（採択） | 2026 | [arXiv:2603.16666](https://arxiv.org/abs/2603.16666) | 動画は学習信号としてだけ使う |
| RISE: Self-Improving Robot Policy with Compositional World Model (Yang et al.) | RSS | 2026 | [arXiv:2602.11075](https://arxiv.org/abs/2602.11075)、[RSS](https://www.roboticsproceedings.org/rss22/p012.html) | 想像の中での VLA のオンポリシー強化学習 |
| Interactive World Simulator for Robot Policy Training and Evaluation (Wang et al.) | RSS | 2026 | [arXiv:2603.08546](https://arxiv.org/abs/2603.08546)、[RSS](https://www.roboticsproceedings.org/rss22/p018.html) | 学習したモデルの中での遠隔操作 |
| Training Controllable World Models via Action Influence Maximization (Bateman et al.) | CoRL（採択） | 2026 | [arXiv:2610.27387](https://arxiv.org/abs/2610.27387) | 制御可能性に対するデータの上限 |
| DreamDojo: A Generalist Robot World Model from Large-Scale Human Videos (Gao et al.) | ICML | 2026 | [arXiv:2602.06949](https://arxiv.org/abs/2602.06949)、[PMLR](https://proceedings.mlr.press/v306/gao26q.html) | 人間の動画による事前学習。研究室内での方策評価 |
| PolaRiS: Scalable Real-to-Sim Evaluations for Generalist Robot Policies (Jain et al.) | RSS | 2026 | [arXiv:2512.16881](https://arxiv.org/abs/2512.16881)、[DOI](https://doi.org/10.15607/RSS.2026.XXII.062) | 多様なシーンでの評価器の独立した検証 |
| AnyRank: Reliable Anytime Policy Ranking via Sequential Testing (Badithela et al.) | CoRL（採択） | 2026 | [arXiv:2610.14603](https://arxiv.org/abs/2610.14603) | ロールアウトを事前分布に、実機の試行を判定に |
| WorldLens: Full-Spectrum Evaluations of Driving World Models in Real World (Liang et al.) | CVPR（口頭発表） | 2026 | [arXiv:2512.10958](https://arxiv.org/abs/2512.10958)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Liang_WorldLens_Full-Spectrum_Evaluations_of_Driving_World_Models_in_Real_World_CVPR_2026_paper.html) | 5 つの側面からなる運転のベンチマーク。すべてで勝つモデルはない |
| Inference-time Physics Alignment of Video Generative Models with Latent World Models (WMReward, Yuan et al.) | CVPR | 2026 | [arXiv:2601.10553](https://arxiv.org/abs/2601.10553)、[CVF](https://openaccess.thecvf.com/content/CVPR2026/html/Yuan_Inference-time_Physics_Alignment_of_Video_Generative_Models_with_Latent_World_CVPR_2026_paper.html) | ピクセル生成器の物理の批評家としての JEPA |
| CaliBench: Are the Stochastic Dynamics of Video World Models Physically Calibrated? (Sadeghi et al.) | TMLR | 2026 | [arXiv:2608.16829](https://arxiv.org/abs/2608.16829)、[OpenReview](https://openreview.net/forum?id=rWE29rkvDz) | 閉じた形の参照分布で結果の分布の較正を検証 |
| The Flip Test: Video World Models Fail to Learn the World State (Luo et al.) | プレプリント | 2026 | [arXiv:2611.19822](https://arxiv.org/abs/2611.19822) | 世界の状態についての最小対（minimal pair） |
| From Kepler to Newton: Inductive Biases Guide Learned World Models in Transformers (Liu et al.) | ICML | 2026 | [arXiv:2602.06923](https://arxiv.org/abs/2602.06923)、[PMLR](https://proceedings.mlr.press/v306/liu26aj.html) | 予測は必要条件であって十分条件ではない |
| Matrix-Game 4.0: Harnessing Video Models for Real-Time Playable Game Worlds (Zhang et al.) | プレプリント | 2026 | [arXiv:2610.27999](https://arxiv.org/abs/2610.27999) | エンジンが状態を保持し、動画モデルがレンダリングする |
| Cosmos 3: Omnimodal World Models for Physical AI (NVIDIA) | プレプリント | 2026 | [arXiv:2606.02800](https://arxiv.org/abs/2606.02800) | オープンなオムニモーダルモデルの技術レポート |

## 演習

1. **ロールアウトの上界。** 4.2 節の上界を $\varepsilon = 0.01$ で使い、$L = 1.05$、$L = 1$、$L = 0.95$ について $k = 100$ での $e\_k$ を計算してください。そのホライズンで $L = 1.05$ のモデルが $L = 0.95$ のモデルに並ぶには、$\varepsilon$ を何分の 1 にする必要があるでしょうか。
2. **ヌル評価器。** 3.8 節のコードで、タスクの難しさのばらつきを 1.5 ではなく 0.3 にして再実行してください。ヌルの相関はどうなるでしょうか、そしてそれはなぜでしょうか。次に、行動を見ない評価器が $r = 0.2$ を超えられないベンチマークを設計してください。
3. **実試行換算。** ある評価器の、実際の結果とのエピソード単位の相関は $\rho = 0.6$ です。実機の試行は 50 回まで行えます。アイデア 4 の制御変量と多数の想像のロールアウトを使うと、それは最大で何回の試行に相当するでしょうか。実効サンプルサイズを 2 倍にするには、$\rho$ がいくつ必要でしょうか。
4. **容量。** ある世界には $K = 16$ の部屋があり、各部屋に語彙 $V = 64$ から引いた物体が $m = 4$ 個あります。この世界は何ビットの情報を持つでしょうか。あるモデルが物体の 70% を正しく想起し、事前分布だけのフロアが 5% のとき、保持されたビット数をおおまかに見積もり、置いた仮定を述べてください。

<details markdown="1"><summary>ヒント</summary>

1：約 26.1、1.0、0.199 で、約 131 分の 1 にする必要があります。3：$50 / (1 - 0.36) \approx 78$ で、2 倍にするには $\rho \approx 0.71$ が必要です。4：$B = 16 \cdot 4 \cdot 6 = 384$ ビットです。フロアからのリフト $(0.70 - 0.05)/(1 - 0.05) \approx 0.68$ を、本当に保存されている物体の割合とみなすと、約 263 ビットになります。

</details>

**次回：** 本記事で、2026 年の世界モデルシリーズは締めくくりとなります。3.5 節と 3.8 節のロボットの側の話は[身体性 AI]({{ '/blog/category/embodied-ai/' | relative_url }})シリーズに続き、毎月の続報は[論文速報]({{ '/blog/category/paper-digest/' | relative_url }})に掲載します。
