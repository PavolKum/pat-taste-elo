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

<sub>The order is the best guess. Bars in the chart are 90% ranges: where two bars overlap, one more video could flip the order; those in gold are clear of their neighbours. [Full table](data/ratings-current.csv) · [All generations](data/ratings-all-generations.csv), 26 models back to GPT-5.5</sub>

<!-- headline:end -->

## How it works

- Pat gives several models the same build task and ranks the results side by side, often blind. Each ranking is
  split into head-to-head pairs.
- One rating per model is fitted to all the pairs (Bradley-Terry, the model behind Elo). A 400-point gap means
  the higher model is expected to come out ahead about ten times in eleven.
- It is one person's taste on mostly visual, one-shot builds. It says nothing about cost, speed or long agentic
  work, and a model with three or four builds can move a lot with one new video.

## What stands out

- **Two models are clear of the field.** Fable 5.2 came out ahead in 43 of its 48 pairings and Opus 5.5 in 88 of
  112. Below them the ranges overlap almost everywhere.
- **Newer is not always higher.** GPT-6.2 Astra sits below GPT-6 Astra, and Gemini 4 Neon enters above every
  other non-Anthropic model on its first four builds. Both are within the noise so far.

## More

[Method with worked examples](math/METHOD.md) · [Data and its limits](data/README.md) ·
[Rerun it or add a video](pipeline/README.md)

## Credit

The judgments are Pat Simmons's, from his YouTube videos. The pooling, the fit and any mistakes in reading the
videos are this repository's. A fan project, not affiliated with him or with any model vendor.
