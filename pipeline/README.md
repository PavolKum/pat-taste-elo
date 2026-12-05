# Rerun it, or add a video

Python 3.10 or later, standard library only. From the repository root:

```
python math/fit.py          # rewrites data/ratings-*.csv, the chart and the top of the main README
python math/test_fit.py     # checks the method, the worked examples and the data
```

The seed is fixed, so the tables come out the same each time.

## Add a video

1. List the channel's uploads:
   `python -m yt_dlp --flat-playlist --print "%(id)s %(title)s" <channel videos URL>`
2. Fetch the transcript: `python -m pip install youtube-transcript-api`, then
   `python pipeline/fetch.py <video_id>`
3. Extract the rankings with [extract-rankings.md](extract-rankings.md) into a JSON file.
4. Add it: `python pipeline/import_extracted.py <file.json> --published YYYY-MM-DD`
5. Run the fit and the tests.
