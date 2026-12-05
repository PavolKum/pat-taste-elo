"""Add one video's extracted rankings (the JSON that extract-rankings.md asks for) to the CSVs in data/.

    python pipeline/import_extracted.py work/extracted/<video_id>.json --published 2026-12-01 --title "..."

Model names are cleaned with ALIASES below. A video already in data/ is replaced, not duplicated. The video list is
re-sorted newest first and the order column renumbered (1 = newest). The CSVs in data/ are the only source of truth
for the fit; the JSON is a working file and is not kept in the repository.
"""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Names the extraction may produce for the same model, as the creator says them or as captions mis-hear them.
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
    "gemini 4-neon": "Gemini 4 Neon", "gemini 4 neon": "Gemini 4 Neon", "gemini neon": "Gemini 4 Neon",
    "opus-5.5": "Opus 5.5", "opus 55": "Opus 5.5", "fable 52": "Fable 5.2", "sonnet 55": "Sonnet 5.5",
    "gpt 62 astra": "GPT-6.2 Astra", "gpt 62 sol": "GPT-6.2 Sol", "gpt 6.2 soul": "GPT-6.2 Sol",
}

VIDEO_COLS = ["order", "video_id", "published", "title", "url", "builds"]
NOTE_COLS = ["video_id", "setup", "overall_verdict", "problems"]
BUILD_COLS = ["build_id", "video_id", "build_no", "name", "task", "judged_on", "confidence", "name_uncertain",
              "evidence", "notes"]
RANK_COLS = ["build_id", "model", "tier", "tied", "score"]


def canon(name):
    key = re.sub(r"\s+", " ", str(name).strip().lower())
    return ALIASES.get(key, str(name).strip())


def read(name):
    path = DATA / name
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, cols, rows):
    with open(DATA / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def one_line(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def convert(record, published, title):
    """Turn one extracted JSON record into (video row, note row, build rows, ranking rows)."""
    vid = record["video_id"]
    builds, ranks = [], []
    for n, b in enumerate(record.get("builds") or [], start=1):
        bid = "%s.%d" % (vid, n)
        conf = str(b.get("confidence", "medium")).lower()
        if conf not in ("high", "medium", "low"):
            raise SystemExit("%s: confidence '%s' is not high, medium or low" % (bid, conf))
        builds.append({"build_id": bid, "video_id": vid, "build_no": n, "name": one_line(b.get("name")),
                       "task": one_line(b.get("task")), "judged_on": one_line(b.get("judged_on")),
                       "confidence": conf, "name_uncertain": "yes" if b.get("name_uncertain") else "no",
                       "evidence": one_line(b.get("evidence")), "notes": one_line(b.get("notes"))})
        scores = {canon(k): v for k, v in (b.get("scores") or {}).items()}
        tiers = [t for t in (b.get("ranking") or []) if t]
        for i, tier in enumerate(tiers, start=1):
            for m in tier:
                m = canon(m)
                ranks.append({"build_id": bid, "model": m, "tier": i, "tied": "yes" if len(tier) > 1 else "no",
                              "score": one_line(scores.get(m, ""))})
    video = {"order": 0, "video_id": vid, "published": published, "title": title,
             "url": "https://www.youtube.com/watch?v=" + vid, "builds": len(builds)}
    note = {"video_id": vid, "setup": one_line(record.get("setup")),
            "overall_verdict": one_line(record.get("overall_verdict")), "problems": one_line(record.get("problems"))}
    return video, note, builds, ranks


def save(items):
    """items: list of (video, note, builds, ranks). Replaces those videos in data/ and rewrites all four CSVs."""
    new_ids = {v["video_id"] for v, _n, _b, _r in items}
    videos = [v for v in read("videos.csv") if v["video_id"] not in new_ids]
    notes = [n for n in read("video-notes.csv") if n["video_id"] not in new_ids]
    builds = [b for b in read("builds.csv") if b["video_id"] not in new_ids]
    keep = {b["build_id"] for b in builds}
    ranks = [r for r in read("rankings.csv") if r["build_id"] in keep]
    for v, n, b, r in items:
        videos.append(v)
        notes.append(n)
        builds.extend(b)
        ranks.extend(r)
    # newest first; same-day videos keep their existing order, a newly added one goes first
    videos.sort(key=lambda v: (v["published"], -int(v.get("order") or 0)), reverse=True)
    for i, v in enumerate(videos, start=1):
        v["order"] = i
    order = {v["video_id"]: int(v["order"]) for v in videos}
    notes.sort(key=lambda n: order[n["video_id"]])
    builds.sort(key=lambda b: (order[b["video_id"]], int(b["build_no"])))
    pos = {b["build_id"]: i for i, b in enumerate(builds)}
    ranks.sort(key=lambda r: (pos[r["build_id"]], int(r["tier"]), r["model"]))
    write("videos.csv", VIDEO_COLS, videos)
    write("video-notes.csv", NOTE_COLS, notes)
    write("builds.csv", BUILD_COLS, builds)
    write("rankings.csv", RANK_COLS, ranks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json", help="one extracted JSON file")
    ap.add_argument("--published", required=True, help="publication date, YYYY-MM-DD")
    ap.add_argument("--title", help="video title (default: the title in the JSON)")
    args = ap.parse_args()
    record = json.loads(Path(args.json).read_text(encoding="utf-8"))
    item = convert(record, args.published, args.title or record.get("title", ""))
    save([item])
    print("imported %s: %d builds" % (record["video_id"], len(item[2])))


if __name__ == "__main__":
    main()
