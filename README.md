# pat-taste-elo

An Elo-style rating of AI models, pooled from Pat Simmons's side-by-side builds on YouTube.

<!-- headline:start (written by math/fit.py) -->

**[Latest release](https://github.com/PavolKum/pat-taste-elo/releases/latest)** · data to 2026-12-01 · 59 builds, 17 videos

<img src="data/ratings-current.svg" alt="Rating and 90% range per model" width="820">

<details><summary>As a table</summary>

| # | Model | Rating |
|:---:|---|---:|
| 1 | **Fable 5.2** | **2009** |
| 2 | **Opus 5.5** | **1847** |
| 3 | Gemini 4 Neon | 1751 |
| 4 | Sonnet 5.5 | 1655 |
| 5 | Fable 5.1 | 1589 |
| 6 | GPT-6 Astra | 1563 |
| 7 | GPT-6.2 Astra | 1508 |
| 8 | Gemini 4 Carbon | 1472 |
| 9 | DeepSeek V4.1 Flash | 1424 |
| 10 | GPT-6.2 Sol | 1391 |
| 11 | Grok 4.7 | 1227 |
| 12 | Kimi K3.1 | 1206 |
| 13 | Muse Wonder | 1206 |
| 14 | Gemini 4 Argon | 1150 |

</details>

<sub>Dot = rating, bar = 90% range. Where bars overlap, the order is a best guess; bold places are clear of their neighbours.</sub>

<!-- headline:end -->

## How it works

- Pat gives several models the same build task and ranks the results side by side, often blind.
- Every ranking is split into head-to-head pairs, and one rating per model is fitted to all of them.
- A 400-point gap means the higher model comes out ahead about ten times in eleven.

## What stands out

- **Two models are clear of the field:** Fable 5.2 came out ahead in 43 of 48 pairings, Opus 5.5 in 88 of 112.
- **Gemini 4 climbs about 300 points a release:** Argon 1150 (October), Carbon 1472, Neon 1751 (late November).
  Neon rests on four builds from one video.

## Details

One person's taste on mostly visual, one-shot builds; several models have only a handful of builds. The method,
the data notes, the limits and how to rerun it are in [math/METHOD.md](math/METHOD.md), with the data as CSV in
[data/](data/).

## Credit

The judgments are Pat Simmons's, from his YouTube videos. The pooling, the fit and any mistakes in reading the
videos are this repository's. A fan project, not affiliated with him or with any model vendor.

## Licence

[MIT](LICENSE). The judgments themselves are Pat Simmons's; see Credit.
