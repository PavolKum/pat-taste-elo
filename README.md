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

## How to read it

- A 400-point gap means the higher model is expected to be ranked above the lower one about ten times in eleven.
  The listed models average 1500; only differences mean anything.
- **Places are the best guess.** Where two models' 90% ranges contain each other's rating, the data cannot really
  order them; only bold places are clear of their neighbours.
- **A few builds is very little.** Several models appear in one video only, so their ranges are wide and one new
  video can move them a lot.
- **One person's taste on one kind of task:** mostly visual, one-shot builds judged by eye. It says nothing about
  cost, speed, long agentic work or correctness on tasks he does not run.
- **Read by a model from auto-captions.** A language model read each video's auto-generated transcript and
  recorded his order; captions often mis-hear model names. Hand check so far: see Limits.
- **Older models met older opponents.** A model is compared only with the models it shared a build with.

## What counts as current

Builds from videos published on or after the Fable 5.1 review (2 Sep 2026). Listed: every model whose first build
in the data falls in that window and that is linked to the other models through shared builds. Older models in
the window (Fable 5, Opus 5, GPT-5.6 Sol, Sonnet 5) still count as opponents but are not listed. Models that only
ever met each other (the Grok Bot, Dots and Muse agent comparison) cannot be put on the same scale and are not
listed in either table. The rule is `CURRENT_SINCE_VIDEO` and `current_cut()` in [math/fit.py](math/fit.py).

## Method, short

Each ranked build becomes pairs (a ranking of K models gives K(K-1)/2 pairs, each weighted 1/(K-1); a shared
place is a draw). Medium-confidence builds count 0.75, low 0.5. A Bradley-Terry model (the model behind Elo) is
fitted with one prior drawn game per model, reported on the Elo scale. Ranges: 5th to 95th percentile over 2,000
bootstrap resamples of the builds. Written out with worked examples: [math/METHOD.md](math/METHOD.md).

## Limits

- Checked by hand: 10 of the 120 builds recorded up to the GPT-6.2 Astra review, drawn at random (seed 261205),
  were compared with the transcript passage; all 10 orders held. Nothing else has been checked by hand.
- Where he reads out a vendor's benchmark chart instead of judging himself, it is left out.
- In sponsored or tool-focused videos the image and video generation may come from the same outside model for
  every contestant; those builds judge direction and concept. [data/video-notes.csv](data/video-notes.csv) says
  so where it applies.
- Not every build is visual: a few judge writing or office work.
- Corrections are welcome: every build has the evidence quote it was based on in
  [data/builds.csv](data/builds.csv).

## Rerun

Python 3.10 or later, standard library only.

```
python math/fit.py          # rewrites data/ratings-*.csv and the list at the top of this file
python math/test_fit.py     # checks the method, the worked examples and the data
```

The seed is fixed, so the tables come out the same each time.

To add a video: list the channel's uploads (`python -m yt_dlp --flat-playlist --print "%(id)s %(title)s"
<channel videos URL>`), fetch the transcript (`python -m pip install youtube-transcript-api`, then
`python pipeline/fetch.py <video_id>`), extract the rankings with
[pipeline/extract-rankings.md](pipeline/extract-rankings.md) into a JSON file, add it with
`python pipeline/import_extracted.py <file.json> --published YYYY-MM-DD`, and run the fit.

## Files

| Path | What |
|---|---|
| `data/videos.csv` | The videos, newest first: order, id, date, title, link, builds recorded |
| `data/builds.csv` | One row per build: task, what he judged, confidence, evidence quote, notes |
| `data/rankings.csv` | One row per model per build: tier (1 = best) and whether the tier is shared |
| `data/video-notes.csv` | Per video: how the runs were made, his overall verdict, reading problems |
| `data/ratings-*.csv` | The output tables |
| `math/` | The method, the fit and its tests |
| `pipeline/` | Transcript fetch, extraction instructions, import into `data/` |

Transcripts are not in this repository; `pipeline/fetch.py` downloads them again from the video ids.

## Credit

The judgments are Pat Simmons's, from his videos. The pooling, the fit and any mistakes in reading the videos
are this repository's. A fan project, not affiliated with him or with any model vendor.
