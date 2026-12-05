# Data

| File | What |
|---|---|
| `videos.csv` | The videos, newest first: order, id, date, title, link, builds recorded |
| `builds.csv` | One row per build: task, what he judged, confidence, evidence quote, notes |
| `rankings.csv` | One row per model per build: tier (1 = best) and whether the tier is shared |
| `video-notes.csv` | Per video: how the runs were made, his overall verdict, reading problems |
| `ratings-current.csv`, `ratings-all-generations.csv` | The output tables, written by `math/fit.py` |
| `ratings-current.svg` | The chart at the top of the main page, written by `math/fit.py` |

Transcripts are not in this repository; `pipeline/fetch.py` downloads them again from the video ids.

## What counts as current

Builds from videos published on or after the Fable 5.1 review (2 Sep 2026). Listed: every model whose first build
in the data falls in that window and that is linked to the other models through shared builds. Older models in
the window (Fable 5, Opus 5, GPT-5.6 Sol, Sonnet 5) still count as opponents but are not listed. Models that only
ever met each other (the Grok Bot, Dots and Muse agent comparison) cannot be put on the same scale and are not
listed in either table. The rule is `CURRENT_SINCE_VIDEO` and `current_cut()` in [../math/fit.py](../math/fit.py).

The all-generations table is on its own scale, so its numbers differ from the current table.

## Limits

- **Read by a model from auto-captions.** A language model read each video's auto-generated transcript and
  recorded his order; captions often mis-hear model names.
- **Checked by hand:** 10 of the 120 builds recorded up to the GPT-6.2 Astra review, drawn at random
  (seed 261205), were compared with the transcript passage; all 10 orders held. Nothing else has been checked by
  hand.
- **A few builds is very little.** Several models appear in one video only, so their ranges are wide.
- **Older models met older opponents.** A model is compared only with the models it shared a build with.
- Where he reads out a vendor's benchmark chart instead of judging himself, it is left out.
- In sponsored or tool-focused videos the image and video generation may come from the same outside model for
  every contestant; those builds judge direction and concept. `video-notes.csv` says so where it applies.
- Not every build is visual: a few judge writing or office work.
- Corrections are welcome: every build has the evidence quote it was based on in `builds.csv`.
