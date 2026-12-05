"""Paced transcript download for the taste-Elo study of one creator's side-by-side model reviews.

Reads selected.txt (one YouTube video id per line) and videos.tsv (id, duration, views, title from yt-dlp),
and writes transcripts/<order>_<video_id>.md, newest video first (order 01 = newest). Videos already present
are skipped.

YouTube blocks an IP after about 20 quick transcript fetches (seen 2026-11-08), so fetches are spaced by a random
45 to 90 seconds and the run stops at the first block. Exit codes: 0 = all present, 3 = blocked (run again later).

    python fetch.py            # fetch what is missing
    python fetch.py --dry-run  # list what would be fetched
"""
import argparse
import random
import sys
import time
from datetime import datetime
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (IpBlocked, NoTranscriptFound, RequestBlocked, TranscriptsDisabled,
                                            VideoUnavailable)

HERE = Path(__file__).resolve().parent
OUT = HERE / "transcripts"
ENGLISH = ["en", "en-US", "en-GB"]


def log(msg):
    print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


def fetch_english(api, video_id):
    transcripts = api.list(video_id)
    try:
        transcript = transcripts.find_transcript(ENGLISH)
    except NoTranscriptFound:
        first = next(iter(transcripts))
        transcript = first.translate("en") if first.is_translatable else first
    fetched = transcript.fetch()
    text = " ".join(seg.text.replace("\n", " ") for seg in fetched)
    return transcript.language_code, transcript.is_generated, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-delay", type=float, default=45)
    ap.add_argument("--max-delay", type=float, default=90)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    titles = {}
    for line in (HERE / "videos.tsv").read_text(encoding="utf-8-sig").splitlines():
        parts = line.split("\t")
        if len(parts) >= 4:
            titles[parts[0]] = parts[3]
    ids = [x.strip() for x in (HERE / "selected.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    OUT.mkdir(exist_ok=True)
    api = YouTubeTranscriptApi()
    fetched_any = False
    missing = 0
    for order, vid in enumerate(ids, start=1):
        dest = OUT / f"{order:02d}_{vid}.md"
        if dest.exists():
            continue
        title = titles.get(vid, "(title not in videos.tsv)")
        if args.dry_run:
            log(f"would fetch: {vid} {title}")
            continue
        if fetched_any:
            pause = random.uniform(args.min_delay, args.max_delay)
            time.sleep(pause)
        try:
            lang, generated, text = fetch_english(api, vid)
        except (IpBlocked, RequestBlocked) as exc:
            log(f"BLOCKED by YouTube at {vid}: {type(exc).__name__}. Stopping; run again later.")
            return 3
        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable) as exc:
            log(f"NO TRANSCRIPT for {vid} {title}: {type(exc).__name__}")
            missing += 1
            fetched_any = True
            continue
        fetched_any = True
        head = (f"# {title}\n\nvideo_id: {vid}\nurl: https://www.youtube.com/watch?v={vid}\n"
                f"order (1 = newest): {order}\nlanguage: {lang}\nauto_generated: {generated}\n\n")
        dest.write_text(head + text + "\n", encoding="utf-8")
        log(f"fetched {order:02d} {vid} ({len(text):,} chars) {title}")
    have = len(list(OUT.glob("*.md")))
    log(f"done: {have} of {len(ids)} transcripts present, {missing} without a transcript")
    return 0


if __name__ == "__main__":
    sys.exit(main())
