"""Fit one rating per model from the ranked side-by-side builds in data/, and write every table.

    python math/fit.py           # regenerates data/ratings-*.csv, the chart and the headline in README.md
    python math/fit.py --check   # exit 1 if any of those files would change (nothing is written)

The method is written out step by step in math/METHOD.md. Standard library only.
"""
import argparse
import csv
import io
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
README = ROOT / "README.md"

CONF_WEIGHT = {"high": 1.0, "medium": 0.75, "low": 0.5}
PRIOR = 0.5            # one drawn game (half a win, half a loss) against a strength-1 opponent, per model
ITERS = 400            # iterations of the fit
BOOT_ITERS = 120       # iterations per bootstrap refit
BOOT = 2000            # bootstrap resamples
SEED = 261118          # fixed, so every run gives the same tables

# The rule for "current models", in one place:
# - the current window is every video published on or after the Fable 5.1 review (video SgqdiS3H1Vg);
# - only builds from that window are used for the current table;
# - a model is listed if its first build in the whole data set falls inside the window, and it is linked to the
#   largest group of models through shared builds (models that only ever met each other cannot be placed on the
#   same scale);
# - older models that appear in the window still count as opponents but are not listed.
CURRENT_SINCE_VIDEO = "SgqdiS3H1Vg"

HEAD_START = "<!-- headline:start (written by math/fit.py) -->"
HEAD_END = "<!-- headline:end -->"
REPO_URL = "https://github.com/PavolKum/pat-taste-elo"


# ---------------------------------------------------------------- data

def read_csv(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load():
    """Return (videos sorted newest first, builds in that order). Each build: id, video_id, tiers, weight."""
    videos = sorted(read_csv("videos.csv"), key=lambda v: int(v["order"]))
    rank_rows = defaultdict(list)
    for r in read_csv("rankings.csv"):
        rank_rows[r["build_id"]].append(r)
    by_video = defaultdict(list)
    for b in read_csv("builds.csv"):
        by_video[b["video_id"]].append(b)
    builds, skipped = [], []
    for v in videos:
        for b in sorted(by_video[v["video_id"]], key=lambda x: int(x["build_no"])):
            rows = rank_rows.get(b["build_id"], [])
            n_tiers = max((int(r["tier"]) for r in rows), default=0)
            tiers = [[r["model"] for r in rows if int(r["tier"]) == t] for t in range(1, n_tiers + 1)]
            tiers = [t for t in tiers if t]
            models = [m for t in tiers for m in t]
            if len(models) < 2 or len(set(models)) != len(models):
                skipped.append((b["build_id"], "fewer than two models, or a model listed twice"))
                continue
            if b["name_uncertain"] == "yes":
                skipped.append((b["build_id"], "model name uncertain"))
                continue
            builds.append({"id": b["build_id"], "video_id": b["video_id"], "tiers": tiers,
                           "weight": CONF_WEIGHT[b["confidence"]]})
    return videos, builds, skipped


# ---------------------------------------------------------------- the model

def pairs_of(build):
    """Yield (a, b, score_a, weight) for every pair in one build.

    score_a is 1 if a is in a better tier than b, 0.5 if they share a tier, 0 otherwise. A build with K models has
    K(K-1)/2 pairs, each weighted (confidence weight)/(K-1), so each model plays about one game per build.
    """
    flat = [(m, i) for i, tier in enumerate(build["tiers"]) for m in tier]
    k = len(flat)
    w = build["weight"] / (k - 1)
    for x in range(k):
        for y in range(x + 1, k):
            (a, ta), (b, tb) = flat[x], flat[y]
            yield a, b, (1.0 if ta < tb else 0.5 if ta == tb else 0.0), w


def fit(builds, iters=ITERS):
    """Bradley-Terry strengths p (P(a beats b) = p_a / (p_a + p_b)), with one prior drawn game per model."""
    wins = defaultdict(float)
    games = defaultdict(float)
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
            denom = 2 * PRIOR / (p[m] + 1.0)
            for pair, n in games.items():
                if m in pair:
                    (other,) = pair - {m}
                    denom += n / (p[m] + p[other])
            new[m] = (wins[m] + PRIOR) / denom
        p = new
    return p


def to_elo(p, centre_on):
    """Elo scale: 400 * log10(p), shifted so the models in centre_on average 1500."""
    logs = {m: 400 * math.log10(v) for m, v in p.items()}
    present = [m for m in centre_on if m in logs]
    shift = 1500 - sum(logs[m] for m in present) / len(present) if present else 1500
    return {m: v + shift for m, v in logs.items()}


def bootstrap(builds, shown, boot=BOOT, seed=SEED):
    """Resample the builds with replacement, refit, return the 5th and 95th percentile per model."""
    rng = random.Random(seed)
    samples = defaultdict(list)
    for _ in range(boot):
        resample = [rng.choice(builds) for _ in builds]
        e = to_elo(fit(resample, iters=BOOT_ITERS), shown)
        for m in shown:
            if m in e:
                samples[m].append(e[m])
    out = {}
    for m in shown:
        s = sorted(samples[m])
        out[m] = (s[int(0.05 * len(s))], s[int(0.95 * len(s)) - 1]) if s else (float("nan"), float("nan"))
    return out


def linked_groups(builds):
    """Groups of models connected through shared builds, largest first."""
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    for b in builds:
        ms = [m for t in b["tiers"] for m in t]
        for m in ms[1:]:
            parent[find(m)] = find(ms[0])
        find(ms[0])
    groups = defaultdict(set)
    for m in parent:
        groups[find(m)].add(m)
    return sorted(groups.values(), key=lambda g: (-len(g), sorted(g)))


def tie_groups(rows):
    """Split rows (sorted by rating) into groups that the ranges cannot separate.

    A model joins the group of the model at the top of the current group if each one's rating lies inside the
    other's 90% range; otherwise it starts a new group.
    """
    groups = []
    for r in rows:
        if groups:
            top = groups[-1][0]
            if top["low"] <= r["elo"] <= top["high"] and r["low"] <= top["elo"] <= r["high"]:
                groups[-1].append(r)
                continue
        groups.append([r])
    return groups


def table(builds, shown):
    """Rows for the listed models: rating, range, builds, pair record, place (tied places share a label)."""
    n_builds, record = defaultdict(int), defaultdict(lambda: [0, 0, 0])
    for b in builds:
        for m in {m for t in b["tiers"] for m in t}:
            n_builds[m] += 1
        for a, c, s, _w in pairs_of(b):
            for who, sc in ((a, s), (c, 1 - s)):
                record[who][0 if sc == 1 else 1 if sc == 0.5 else 2] += 1
    elo = to_elo(fit(builds), shown)
    ranges = bootstrap(builds, shown)
    rows = []
    for m in sorted(shown, key=lambda x: -elo[x]):
        w, t, l = record[m]
        rows.append({"model": m, "elo": round(elo[m]), "low": round(ranges[m][0]), "high": round(ranges[m][1]),
                     "builds": n_builds[m], "pair_wins": w, "pair_ties": t, "pair_losses": l})
    pos = 1
    for g in tie_groups(rows):
        label = str(pos) if len(g) == 1 else "%d-%d" % (pos, pos + len(g) - 1)
        for r in g:
            r["place"] = label
            r["tied"] = "yes" if len(g) > 1 else "no"
        pos += len(g)
    return rows


# ---------------------------------------------------------------- the two cuts

def current_cut(videos, builds):
    """Apply the rule above: returns (window videos, window builds, listed models)."""
    pub = {v["video_id"]: v["published"] for v in videos}
    since = pub[CURRENT_SINCE_VIDEO]
    window = [v for v in videos if v["published"] >= since]
    in_window = {v["video_id"] for v in window}
    wbuilds = [b for b in builds if b["video_id"] in in_window]
    first = {}
    for b in sorted(builds, key=lambda b: pub[b["video_id"]]):
        for m in (m for t in b["tiers"] for m in t):
            first.setdefault(m, pub[b["video_id"]])
    main = linked_groups(wbuilds)[0]
    shown = sorted(m for m in main if first[m] >= since)
    return window, wbuilds, shown


def all_cut(builds):
    return linked_groups(builds)[0]


# ---------------------------------------------------------------- output

COLUMNS = ["place", "tied", "model", "rating", "low_5pct", "high_95pct", "builds", "pair_wins", "pair_ties",
           "pair_losses"]


def to_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    for r in rows:
        w.writerow([r["place"], r["tied"], r["model"], r["elo"], r["low"], r["high"], r["builds"], r["pair_wins"],
                    r["pair_ties"], r["pair_losses"]])
    return buf.getvalue()


def headline(rows, videos, builds, window, wbuilds, all_rows):
    """The top of the README: release link, the chart, then one row per model in best-guess order.

    Every model gets its own place (the fitted rating is the best guess). Places that are clear of both neighbours (each rating outside the other's range) are bold.
    """
    newest = videos[0]
    lines = [HEAD_START, "",
             "**[Latest release](%s/releases/latest)** · data to %s · %d builds, %d videos" % (
                 REPO_URL, newest["published"], len(wbuilds), len({b["video_id"] for b in wbuilds})),
             "", '<img src="data/ratings-current.svg" alt="Rating and 90% range per model" width="820">',
             "", "<details><summary>As a table</summary>", "", "| # | Model | Rating |", "|:---:|---|---:|"]
    def close(a, b):
        return a["low"] <= b["elo"] <= a["high"] and b["low"] <= a["elo"] <= b["high"]

    marks = [i > 0 and close(rows[i - 1], r) for i, r in enumerate(rows)]
    for i, r in enumerate(rows):
        clear = not marks[i] and not (i + 1 < len(rows) and marks[i + 1])
        bold = "**" if clear else ""
        lines.append("| %d | %s%s%s | %s%d%s |" % (i + 1, bold, r["model"], bold, bold, r["elo"], bold))
    lines += ["", "</details>", "", "<sub>Dot = rating, bar = 90% range. Where bars overlap, the order is a best guess; "
              "bold places are clear of their neighbours.</sub>",
              "", HEAD_END]
    return "\n".join(lines)


LABS = [("Anthropic", "#D97757", ("Fable", "Opus", "Sonnet", "Haiku")), ("OpenAI", "#19A37F", ("GPT",)),
        ("Google", "#4C8DF6", ("Gemini",)), ("Other", "#8B949E", ())]


def lab_of(model):
    for name, colour, prefixes in LABS:
        if model.startswith(prefixes) or not prefixes:
            return name, colour


def chart_svg(rows):
    """Dot and 90% range per model, best at the top, coloured by lab. Mid-tones, so it reads on light and dark."""
    lo = min(r["low"] for r in rows) // 100 * 100
    hi = -(-max(r["high"] for r in rows) // 100) * 100
    left, right, top, step, width = 210, 70, 58, 30, 820
    height = top + step * len(rows) + 14

    def x(v):
        return left + (v - lo) * (width - left - right) / (hi - lo)

    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
           'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">' % (width, height, width, height)]
    lx = left
    for name, colour, _ in LABS:
        if any(lab_of(r["model"])[0] == name for r in rows):
            out.append('<circle cx="%d" cy="14" r="6" fill="%s"/>' % (lx, colour))
            out.append('<text x="%d" y="19" font-size="13" fill="#8b949e">%s</text>' % (lx + 12, name))
            lx += 34 + 8 * len(name)
    for v in range(lo, hi + 1, 200):
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#8b949e" stroke-opacity="0.25"/>' % (
            x(v), top - 6, x(v), height - 10))
        out.append('<text x="%.1f" y="%d" font-size="12" fill="#8b949e" text-anchor="middle">%d</text>' % (
            x(v), top - 14, v))
    solo = {r["model"] for g in tie_groups(rows) if len(g) == 1 for r in g}
    for i, r in enumerate(rows):
        y = top + step * i + step / 2
        colour = lab_of(r["model"])[1]
        weight = "700" if r["model"] in solo else "400"
        out.append('<text x="%d" y="%.1f" font-size="15" font-weight="%s" fill="#8b949e" '
                   'text-anchor="end">%d&#160;&#160;%s</text>' % (left - 16, y + 5, weight, i + 1, r["model"]))
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="4" '
                   'stroke-opacity="0.4" stroke-linecap="round"/>' % (x(r["low"]), y, x(r["high"]), y, colour))
        out.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (x(r["elo"]), y, colour))
        out.append('<text x="%.1f" y="%.1f" font-size="13" font-weight="%s" fill="%s">%d</text>' % (
            x(r["high"]) + 10, y + 4.5, weight, colour, r["elo"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def build_outputs(verbose=True):
    """Return {path: text} for every generated file."""
    videos, builds, skipped = load()
    window, wbuilds, shown = current_cut(videos, builds)
    cur = table(wbuilds, shown)
    allg = table(builds, all_cut(builds))

    outputs = {DATA / "ratings-current.csv": to_csv(cur), DATA / "ratings-all-generations.csv": to_csv(allg),
               DATA / "ratings-current.svg": chart_svg(cur)}
    text = README.read_text(encoding="utf-8")
    a, b = text.index(HEAD_START), text.index(HEAD_END) + len(HEAD_END)
    outputs[README] = text[:a] + headline(cur, videos, builds, window, wbuilds, allg) + text[b:]

    if verbose:
        for r in cur:
            print("%-6s %-22s %5d  %5d to %5d  %3d builds" % (r["place"], r["model"], r["elo"], r["low"],
                                                             r["high"], r["builds"]))
        print("builds used: %d (current), %d (all); skipped: %d" % (len(wbuilds), len(builds), len(skipped)))
        for bid, why in skipped:
            print("  skipped %s: %s" % (bid, why))
    return outputs


def changed_files(outputs):
    return [p for p, body in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != body]


def main_check():
    """0 if every generated file is up to date, 1 otherwise. Writes nothing."""
    changed = changed_files(build_outputs(verbose=False))
    for p in changed:
        print("out of date:", p.relative_to(ROOT))
    return 1 if changed else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if any output would change")
    args = ap.parse_args()
    if args.check:
        return main_check()
    outputs = build_outputs()
    for p in changed_files(outputs):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(outputs[p])
        print("written:", p.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
