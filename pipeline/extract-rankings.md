# Brief: extract the creator's model rankings from one video transcript

You are given ONE transcript of a YouTube video by a creator who reviews AI models by giving several models the
same build task (a website clone, a game, a 3D scene, an app, a design) and judging the results side by side.
Your job is to record, for each build or test in the video, the order in which the creator ranked the models.
The records from many videos will be combined into a rating, so accuracy matters more than coverage: a ranking
you are not sure of must be marked as such or left out.

## What to do

1. Read the whole transcript (in chunks if it is long). It is auto-generated captions: no punctuation, and model
   names are often mis-heard.
2. Find every build or test where TWO OR MORE models were given the same task and the creator compares the
   results. Skip parts where only one model is shown, sponsor segments, pricing talk and benchmark charts the
   creator reads out from a vendor (those are not his own judgment).
3. For each such build, write one record (see the format below).
4. Write the result as JSON with the Write tool to the output path you were given. Then reply with one line:
   the number of builds recorded and the output path. Nothing else.

Read-only otherwise: do not edit the transcript, do not run programs, do not browse the web.

## Model names

Use these exact names when the transcript clearly means one of them (common mis-hearings in brackets):

- Anthropic: `Fable 5.2`, `Fable 5.1`, `Fable 5`, `Opus 5.5`, `Opus 5`, `Opus 4.8`, `Opus 4.7`, `Sonnet 5.5`,
  `Sonnet 5`, `Haiku 5.5` (Fable may appear as "fable", "fabel", "table"; Opus as "opus", "opis"; versions are
  often said without the dot: "fable 52", "opus 55", "sonet 55")
- OpenAI: `GPT-6.2 Astra` ("62 astra", "gbt62 astra"), `GPT-6.2 Sol` ("62 soul", "soul", "sole"), `GPT-6.1 Sol`,
  `GPT-6.1 Terra` ("tara"), `GPT-6 Astra` ("astro"), `GPT-6 Sol`, `GPT-6 Luna`, `GPT-5.6 Sol`, `GPT-5.5`
- Google: `Gemini 4 Neon` ("4-neon", "neon"), `Gemini 4 Carbon`, `Gemini 4 Argon` ("argonne", "are gone"),
  `Gemini 3.8 Flash`, `Gemini 3.5 Pro`
- Others: `Kimi K3.1`, `Kimi K3` ("kimmy", "kimi k3"), `GLM 5.2`, `Grok 4.7`, `Muse Wonder`, `Grok Bot`, `Dots`,
  `Muse`

If the creator names a model that is not on this list, use the name as he says it, cleaned up. If you cannot tell
WHICH version he means (for example just "Opus" or "GPT 6" with no way to tell from the context of the video),
write the name as said and set `"name_uncertain": true` on that build. Use the video title and the creator's
introduction to work out which versions are in the test; he usually lists the contestants at the start.

## How to record a ranking

`ranking` is a list of tiers from best to worst. Each tier is a list of model names; models he calls equal, or
does not separate, share a tier. Example: Fable 5.2 best, then GPT-6.2 Astra, then Opus 5.5 and GPT-6 Astra about
equal = `[["Fable 5.2"], ["GPT-6.2 Astra"], ["Opus 5.5", "GPT-6 Astra"]]`.

- Record only what the creator says or clearly shows (a stated place, a score, "this one wins", "clearly the
  worst", "I'd put X above Y"). Do not rank from your own impression of the descriptions.
- If he ranks only some of the models in a build, include only those.
- If he gives scores (for example out of 10), put them in `scores` as well and derive the tiers from them.
- A model that failed to produce a working result and that he places last goes in the last tier; note the
  failure in `notes`.
- `confidence`: `high` = he states the order explicitly; `medium` = the order is clear from his comments but he
  never lists it; `low` = you are inferring from scattered remarks. Leave out anything weaker than `low`.

## Output format (JSON, UTF-8)

```json
{
  "video_id": "...",
  "title": "...",
  "contestants": ["model names in this video's comparisons"],
  "setup": "one or two sentences: harness/CLI, effort level, plan or API, anything he says about how runs were made",
  "builds": [
    {
      "name": "short name of the build or test",
      "task": "one sentence on what the models had to make",
      "judged_on": "what he looks at: visual design, fidelity to a reference, whether it works, gameplay, ...",
      "ranking": [["best"], ["second"], ["tied third", "tied third"]],
      "scores": {"Model name": "score as stated"},
      "evidence": "one or two short verbatim snippets (at most 30 words each) where he states the order",
      "confidence": "high | medium | low",
      "name_uncertain": false,
      "notes": "cost or time per model if he gives it, failures, caveats; empty string if none"
    }
  ],
  "overall_verdict": "his stated overall ranking or conclusion for the video, in one or two sentences, or empty",
  "problems": "anything that made this transcript hard to read reliably; empty string if none"
}
```

`scores` may be an empty object. If the video has no build with two or more models compared, write the JSON with
an empty `builds` list and say why in `problems`.
