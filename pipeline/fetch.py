"""Paced transcript download.

    python pipeline/fetch.py                 # every video in data/videos.csv that has no transcript yet
    python pipeline/fetch.py ID [ID ...]     # these video ids (for videos not yet in data/)
    python pipeline/fetch.py --dry-run

Writes <dir>/<video_id>.md (default dir: pipeline/work/transcripts, which git ignores). Needs
`python -m pip install youtube-transcript-api`.

YouTube blocks an IP after about 20 quick transcript fetches, so fetches are spaced by a random 45 to 90 seconds
and the run stops at the first block. Exit codes: 0 = done, 3 = blocked (run again later). A second route when
blocked: `python -m yt_dlp --write-auto-subs --skip-download <url>`.
"""
import argparse
import csv
import random
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGLISH = ["en", "en-US", "en-GB"]


def log(msg):
    print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


def fetch_english(api, video_id):
    from youtube_transcript_api._errors import NoTranscriptFound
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
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--dir", default=str(ROOT / "pipeline" / "work" / "transcripts"))
    ap.add_argument("--min-delay", type=float, default=45)
    ap.add_argument("--max-delay", type=float, default=90)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api._errors import (IpBlocked, NoTranscriptFound, RequestBlocked, TranscriptsDisabled,
                                                VideoUnavailable)

    titles = {}
    with open(ROOT / "data" / "videos.csv", encoding="utf-8", newline="") as f:
        for v in csv.DictReader(f):
            titles[v["video_id"]] = v["title"]
    ids = args.ids or list(titles)
    out = Path(args.dir)
    out.mkdir(parents=True, exist_ok=True)
    api = YouTubeTranscriptApi()
    fetched_any, missing = False, 0
    for vid in ids:
        if (out / f"{vid}.md").exists() or list(out.glob(f"*_{vid}.md")):
            continue
        title = titles.get(vid, "")
        if args.dry_run:
            log(f"would fetch: {vid} {title}")
            continue
        if fetched_any:
            time.sleep(random.uniform(args.min_delay, args.max_delay))
        try:
            lang, generated, text = fetch_english(api, vid)
        except (IpBlocked, RequestBlocked) as exc:
            log(f"BLOCKED by YouTube at {vid}: {type(exc).__name__}. Stopping; run again later.")
            return 3
        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable) as exc:
            log(f"NO TRANSCRIPT for {vid}: {type(exc).__name__}")
            missing += 1
            fetched_any = True
            continue
        fetched_any = True
        head = (f"# {title}\n\nvideo_id: {vid}\nurl: https://www.youtube.com/watch?v={vid}\n"
                f"language: {lang}\nauto_generated: {generated}\n\n")
        (out / f"{vid}.md").write_text(head + text + "\n", encoding="utf-8")
        log(f"fetched {vid} ({len(text):,} chars) {title}")
    log(f"done; {missing} without a transcript")
    return 0


if __name__ == "__main__":
    sys.exit(main())
