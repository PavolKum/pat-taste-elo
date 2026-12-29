# Pat’s Taste Elo · Full guide for agents and readers

[One-minute overview](README.md) · [Eight-card story](https://pavolkum.github.io/pat-taste-elo/)

![43 of 48 pair wins for Fable 5.2 in the December snapshot](story/cover.svg)

[Current ratings](data/ratings-current.svg) · [Data and update procedure](data/README.md)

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
