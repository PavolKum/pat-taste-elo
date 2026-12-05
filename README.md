# pat-taste-elo

An Elo-style rating of AI models, pooled from Pat Simmons's side-by-side builds on YouTube.

<!-- headline:start (written by math/fit.py) -->

- **1** Fable 5.2: 2009 (90% range 1894 to 2162), 18 builds
- **2** Opus 5.5: 1847 (90% range 1764 to 1944), 40 builds
- **3-4 (tie)** Gemini 4 Neon: 1751 (90% range 1529 to 1936), 4 builds
- **3-4 (tie)** Sonnet 5.5: 1655 (90% range 1499 to 1797), 9 builds
- **5-7 (tie)** Fable 5.1: 1589 (90% range 1505 to 1666), 37 builds
- **5-7 (tie)** GPT-6 Astra: 1563 (90% range 1491 to 1621), 40 builds
- **5-7 (tie)** GPT-6.2 Astra: 1508 (90% range 1294 to 1678), 6 builds
- **8-10 (tie)** Gemini 4 Carbon: 1472 (90% range 1314 to 1600), 6 builds
- **8-10 (tie)** DeepSeek V4.1 Flash: 1424 (90% range 1341 to 1516), 3 builds
- **8-10 (tie)** GPT-6.2 Sol: 1391 (90% range 1261 to 1524), 4 builds
- **11-14 (tie)** Grok 4.7: 1227 (90% range 1126 to 1347), 3 builds
- **11-14 (tie)** Kimi K3.1: 1206 (90% range 1099 to 1341), 3 builds
- **11-14 (tie)** Muse Wonder: 1206 (90% range 1113 to 1343), 4 builds
- **11-14 (tie)** Gemini 4 Argon: 1150 (90% range 1057 to 1257), 7 builds

Current models: 17 videos, 59 builds, from the Fable 5.1 review to the newest video. All generations: 29 videos, 133 builds, 26 models.
Newest video included: [I Made Fable 5.2, Opus 5.5 & Sonnet 5.5 Launch the Same Product (RAW RESULTS)](https://www.youtube.com/watch?v=k4BYMjsMGHk), published 2026-12-01.

<!-- headline:end -->

Full tables: [current models](data/ratings-current.csv), [all generations](data/ratings-all-generations.csv)
(every model back to GPT-5.5 and Opus 4.7, on its own scale, so its numbers differ from the list above).

## How to read it

- A 400-point gap means the higher model is expected to be ranked above the lower one about ten times in eleven.
  The listed models average 1500; only differences mean anything.
- **Tied places** (for example 3-6) are models whose 90% ranges each contain the other's rating: the data cannot
  order them.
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
