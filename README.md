# pat-taste-elo

An Elo-style rating of AI models, built from Pat Simmons's blind side-by-side builds.

In his review videos, Pat gives several models the same build task (a website clone, a game, a 3D scene, an app),
looks at the results side by side, often with the model names hidden, and ranks them. This repo pools those
rankings across 26 videos and fits one rating per model.

It is a fan project. The judgments are Pat's; the pooling, the fit and any mistakes in reading his videos are this
repo's. Not affiliated with him or with any model vendor.

## Current models

Videos 1 to 14 (the Fable 5.1 review up to the GPT-6.2 Astra review): 46 builds.

| Rank | Model | Rating | 90% range | Builds | Pairs won-tied-lost |
|---|---|---:|---:|---:|---:|
| 1 | Fable 5.2 | 2036 | 1900 to 2175 | 9 | 28-0-2 |
| 2 | Opus 5.5 | 1885 | 1790 to 1991 | 30 | 77-0-15 |
| 3 | GPT-6.2 Astra | 1606 | 1371 to 1781 | 3 | 3-0-6 |
| 4 | Fable 5.1 | 1605 | 1527 to 1679 | 37 | 56-0-41 |
| 5 | Sonnet 5.5 | 1601 | 1517 to 1683 | 3 | 7-0-5 |
| 6 | GPT-6 Astra | 1581 | 1513 to 1634 | 40 | 46-0-63 |
| 7 | DeepSeek V4.1 Flash | 1433 | 1352 to 1522 | 3 | 4-0-8 |
| 8 | Gemini 4 Carbon | 1424 | 1287 to 1556 | 3 | 1-0-8 |
| 9 | Grok 4.7 | 1236 | 1142 to 1348 | 3 | 0-0-6 |
| 10 | Muse Wonder | 1216 | 1131 to 1339 | 4 | 0-0-12 |
| 11 | Kimi K3.1 | 1213 | 1107 to 1341 | 3 | 0-0-12 |
| 12 | Gemini 4 Argon | 1163 | 1078 to 1264 | 7 | 0-0-24 |

A 400-point gap means the higher model is expected to be ranked above the lower one about ten times in eleven.
The listed models average 1500.

All generations (26 videos, 120 builds, 27 models, back to GPT-5.5 and Opus 4.7):
[ratings-all-generations.md](ratings-all-generations.md). Ratings there are on their own scale, so the numbers
differ from the table above.

## How to read it

- **Places 3 to 6 are a tie.** Their ranges overlap almost fully. The data separates three groups: Fable 5.2 and
  Opus 5.5 at the top, a middle pack, and a lower pack.
- **Three builds is very little.** Half the models here appear in one video only. Their ranges are wide for that
  reason, and a single new video can move them a lot.
- **It measures one person's taste on one kind of task:** visual, one-shot builds judged by eye. It says nothing
  about cost, speed, long agentic work or correctness on tasks he does not run.
- **Older models met older opponents.** A model is only compared with the ones it shared a video with; ratings
  across generations are linked through the models that appear in both.

## Method

1. **Videos.** 27 videos with same-prompt comparisons, listed in [videos.tsv](videos.tsv) (1 = newest). One of
   them had no usable comparison.
2. **Rankings.** For each video, a language model read the auto-generated transcript and recorded, per build, the
   order Pat put the models in, with a short quote as evidence and a confidence mark (high: he states the order;
   medium: clear from his comments; low: inferred). The instructions it was given are in
   [prompts/extract-rankings.md](prompts/extract-rankings.md); the records are in [extracted/](extracted/).
   120 builds: 66 high, 43 medium, 11 low.
3. **Pairs.** A ranking of K models becomes its K(K-1)/2 pairs, each weighted 1/(K-1), so a model plays about one
   game per build however many models were in it. A tie is half a win each. Medium-confidence builds count 0.75,
   low 0.5.
4. **Fit.** Bradley-Terry (the model behind Elo), with a prior of one drawn game against an average opponent per
   model, so an unbeaten model does not run off to infinity. Reported on the Elo scale.
5. **Ranges.** Bootstrap over builds: resample the builds 2,000 times, refit, take the 5th to 95th percentile.

## Known limits

- The rankings were read from auto-captions by a model and have not been checked against the videos by hand.
  Model names are often mis-heard in captions. If a record is wrong, the `evidence` field shows what it was based
  on; corrections are welcome.
- Where Pat scores models on something other than his own eye (a vendor chart he reads out), it is left out.
- The transcripts themselves are not in this repo. `fetch.py` downloads them again from the video ids.
- Data ends with the GPT-6.2 Astra review; videos after it are not in yet.

## Run it

Python 3.10 or later; the fit uses the standard library only.

```
python fit.py --out ratings-all-generations
python fit.py --max-order 14 --out ratings-current --only "Fable 5.2" "Opus 5.5" "GPT-6.2 Astra" "Fable 5.1" "Sonnet 5.5" "GPT-6 Astra" "DeepSeek V4.1 Flash" "Gemini 4 Carbon" "Grok 4.7" "Muse Wonder" "Kimi K3.1" "Gemini 4 Argon"
```

`--only` chooses which models are listed and centred on 1500; the others still play as opponents. The seed is
fixed, so the tables come out the same each time.

To add a video: put its id at the top of the list, fetch the transcript (`python -m pip install
youtube-transcript-api`, then `python fetch.py`; ids are read from `selected.txt`, one per line, newest first),
extract its rankings with the prompt above into `extracted/NN_<id>.json`, and run the fit again.

## Files

| File | What |
|---|---|
| `extracted/*.json` | One file per video: builds, Pat's order, evidence quote, confidence |
| `videos.tsv` | The videos, with links and builds recorded |
| `fit.py` | The rating fit and the ranges |
| `fetch.py` | Paced transcript download |
| `prompts/extract-rankings.md` | The instructions used to read a transcript |
| `ratings-*.md`, `ratings-*.json` | The output tables, and the builds each used |
