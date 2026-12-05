"""Fit one rating per model from a creator's ranked side-by-side builds (extracted/*.json).

Each build is a ranking of two or more models in tiers (ties allowed). A ranking of K models is turned into its
K(K-1)/2 pairs; each pair is weighted 1/(K-1), so a model takes part in about one game per build however many
models were in it, and a tie counts as half a win each. Low-confidence builds count less.

Model: Bradley-Terry (the model behind Elo), fitted by the usual iteration, with a small prior of one drawn game
against an average opponent per model so that an unbeaten model does not run to infinity. Strengths are reported
on the Elo scale (400 points = ten-to-one odds), centred so the listed models average 1500.

Uncertainty: bootstrap over builds (resample builds with replacement, refit), 5th to 95th percentile.

    python fit.py                      # all extracted files
    python fit.py --max-order 14       # only videos 01..14 (the current generation cut)
    python fit.py --min-builds 2       # hide models with fewer builds from the table
"""
import argparse
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONF_WEIGHT = {"high": 1.0, "medium": 0.75, "low": 0.5}
PRIOR = 0.5   # half a win and half a loss against an average (strength 1) opponent

# Names the extraction may produce for the same model.
ALIASES = {
    "gpt 6.2 astra": "GPT-6.2 Astra", "gpt-6.2 astra": "GPT-6.2 Astra", "gpt6.2 astra": "GPT-6.2 Astra",
    "gpt 6.2 sol": "GPT-6.2 Sol", "gpt-6.2 sol": "GPT-6.2 Sol", "gpt-6.2 soul": "GPT-6.2 Sol",
    "gpt 6 astra": "GPT-6 Astra", "gpt-6 astra": "GPT-6 Astra", "gpt6 astra": "GPT-6 Astra",
    "gpt 6.1 sol": "GPT-6.1 Sol", "gpt-6.1 sol": "GPT-6.1 Sol", "gpt 6.1 terra": "GPT-6.1 Terra",
    "gpt-6.1 terra": "GPT-6.1 Terra", "gpt 6 sol": "GPT-6 Sol", "gpt-6 sol": "GPT-6 Sol",
    "gpt 5.6 sol": "GPT-5.6 Sol", "gpt-5.6 sol": "GPT-5.6 Sol", "gpt 5.5": "GPT-5.5", "gpt-5.5": "GPT-5.5",
    "claude fable 5.2": "Fable 5.2", "claude fable 5.1": "Fable 5.1", "claude fable 5": "Fable 5",
    "claude opus 5.5": "Opus 5.5", "claude opus 5": "Opus 5", "claude sonnet 5.5": "Sonnet 5.5",
    "claude sonnet 5": "Sonnet 5", "claude haiku 5.5": "Haiku 5.5",
}


def canon(name):
    key = re.sub(r"\s+", " ", str(name).strip().lower())
    return ALIASES.get(key, str(name).strip())


def load_builds(max_order):
    builds, skipped = [], []
    for path in sorted((HERE / "extracted").glob("*.json")):
        order = int(path.name.split("_", 1)[0])
        if max_order and order > max_order:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for b in data.get("builds") or []:
            tiers = [[canon(m) for m in tier] for tier in (b.get("ranking") or []) if tier]
            models = [m for tier in tiers for m in tier]
            label = "%s / %s" % (path.name[:14], b.get("name"))
            if len(models) < 2 or len(set(models)) != len(models):
                skipped.append((label, "fewer than two models, or a model listed twice"))
                continue
            if b.get("name_uncertain"):
                skipped.append((label, "model name uncertain"))
                continue
            conf = str(b.get("confidence", "medium")).lower()
            if conf not in CONF_WEIGHT:
                skipped.append((label, "confidence '%s'" % conf))
                continue
            builds.append({"label": label, "video": path.name, "order": order, "tiers": tiers,
                           "weight": CONF_WEIGHT[conf], "confidence": conf})
    return builds, skipped


def pairs_of(build):
    """Yield (a, b, score_a, weight): score_a is 1 if a ranked above b, 0.5 for a tie."""
    tiers = build["tiers"]
    flat = [(m, i) for i, tier in enumerate(tiers) for m in tier]
    k = len(flat)
    w = build["weight"] / (k - 1)
    for x in range(k):
        for y in range(x + 1, k):
            (a, ta), (b, tb) = flat[x], flat[y]
            yield a, b, (1.0 if ta < tb else 0.5 if ta == tb else 0.0), w


def fit(builds, iters=400):
    wins = defaultdict(float)                      # weighted wins per model
    games = defaultdict(float)                     # weighted games per unordered pair
    models = set()
    for b in builds:
        for a, c, s, w in pairs_of(b):
            models.update((a, c))
            wins[a] += s * w
            wins[c] += (1 - s) * w
            games[frozenset((a, c))] += w
    models = sorted(models)
    p = {m: 1.0 for m in models}
    for _ in range(iters):
        new = {}
        for m in models:
            denom = 2 * PRIOR / (p[m] + 1.0)        # the prior game against a strength-1 opponent
            for pair, n in games.items():
                if m in pair:
                    (other,) = pair - {m}
                    denom += n / (p[m] + p[other])
            new[m] = (wins[m] + PRIOR) / denom
        p = new
    return p


def to_elo(p, centre_on):
    logs = {m: 400 * math.log10(v) for m, v in p.items()}
    present = [m for m in centre_on if m in logs]
    shift = 1500 - sum(logs[m] for m in present) / len(present) if present else 1500
    return {m: v + shift for m, v in logs.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-order", type=int, default=0, help="use only videos numbered up to this (1 = newest)")
    ap.add_argument("--min-builds", type=int, default=1)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=261118)
    ap.add_argument("--only", nargs="*", help="show only these models (others still play as opponents)")
    ap.add_argument("--out", default="ratings")
    args = ap.parse_args()

    builds, skipped = load_builds(args.max_order)
    if not builds:
        raise SystemExit("no usable builds under extracted/")
    n_builds, record = defaultdict(int), defaultdict(lambda: [0.0, 0.0, 0.0])
    for b in builds:
        for m in {m for tier in b["tiers"] for m in tier}:
            n_builds[m] += 1
        for a, c, s, _w in pairs_of(b):
            for who, sc in ((a, s), (c, 1 - s)):
                record[who][0 if sc == 1 else 1 if sc == 0.5 else 2] += 1
    shown = [m for m in n_builds if n_builds[m] >= args.min_builds and (not args.only or m in args.only)]
    elo = to_elo(fit(builds), shown)

    rng = random.Random(args.seed)
    samples = defaultdict(list)
    for _ in range(args.boot):
        resample = [rng.choice(builds) for _ in builds]
        e = to_elo(fit(resample, iters=120), shown)
        for m in shown:
            if m in e:
                samples[m].append(e[m])

    rows = []
    for m in sorted(shown, key=lambda x: -elo[x]):
        s = sorted(samples[m])
        lo = s[int(0.05 * len(s))] if s else float("nan")
        hi = s[int(0.95 * len(s)) - 1] if s else float("nan")
        w, t, l = record[m]
        rows.append({"model": m, "elo": round(elo[m]), "low": round(lo), "high": round(hi), "builds": n_builds[m],
                     "pair_wins": int(w), "pair_ties": int(t), "pair_losses": int(l)})

    lines = ["| Rank | Model | Rating | 90% range | Builds | Pairs won-tied-lost |", "|---|---|---:|---:|---:|---:|"]
    for i, r in enumerate(rows, start=1):
        lines.append("| %d | %s | %d | %d to %d | %d | %d-%d-%d |" % (
            i, r["model"], r["elo"], r["low"], r["high"], r["builds"], r["pair_wins"], r["pair_ties"],
            r["pair_losses"]))
    table = "\n".join(lines)
    print(table)
    print("\nbuilds used: %d from %d videos; skipped: %d" % (len(builds), len({b["video"] for b in builds}),
                                                             len(skipped)))
    for label, why in skipped:
        print("  skipped %s: %s" % (label, why))
    out = HERE / (args.out + ".json")
    out.write_text(json.dumps({"rows": rows, "builds_used": len(builds), "skipped": skipped,
                               "builds": [{k: b[k] for k in ("label", "tiers", "confidence")} for b in builds]},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / (args.out + ".md")).write_text(table + "\n", encoding="utf-8")
    print("written:", out)


if __name__ == "__main__":
    main()
