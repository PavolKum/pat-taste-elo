"""Checks for fit.py. Each could fail: see the README for the broken copies they were run against.

    python math/test_fit.py
"""
import csv
import random
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit  # noqa: E402


def build(*tiers, weight=1.0):
    return {"tiers": [list(t) for t in tiers], "weight": weight}


def elo(builds, centre=None):
    p = fit.fit(builds)
    return fit.to_elo(p, centre or sorted(p))


class Toy(unittest.TestCase):
    def test_two_models_known_answer(self):
        # A beat B once: p_A is the root of x^3 - x^2 - x - 3 = 0 (METHOD.md, step 4)
        p = fit.fit([build("A", "B")])
        x = p["A"]
        self.assertAlmostEqual(x ** 3 - x ** 2 - x - 3, 0, places=9)
        self.assertAlmostEqual(p["A"] * p["B"], 1, places=9)
        self.assertAlmostEqual(x, 2.1304, places=4)

    def test_tie_gives_equal_ratings(self):
        e = elo([build(("A", "B"))])
        self.assertAlmostEqual(e["A"], e["B"], places=9)
        e = elo([build("C", ("A", "B"), "D")])
        self.assertAlmostEqual(e["A"], e["B"], places=9)

    def test_symmetry_under_renaming(self):
        rng = random.Random(1)
        names = ["M%d" % i for i in range(6)]
        builds = []
        for _ in range(30):
            ms = rng.sample(names, rng.randint(2, 5))
            tiers, i = [], 0
            while i < len(ms):
                k = rng.choice((1, 1, 2))
                tiers.append(ms[i:i + k])
                i += k
            builds.append(build(*tiers, weight=rng.choice((1.0, 0.75, 0.5))))
        rename = dict(zip(names, ["Z", "Y", "X", "W", "V", "U"]))
        renamed = [build(*[[rename[m] for m in t] for t in b["tiers"]], weight=b["weight"]) for b in builds]
        e1, e2 = elo(builds), elo(renamed)
        for m in names:
            self.assertAlmostEqual(e1[m], e2[rename[m]], places=6)

    def test_order_matters(self):
        # winning must raise a rating, and the 1/(K-1) weight must give one game per model per build
        e = elo([build("A", "B", "C")])
        self.assertGreater(e["A"], e["B"])
        self.assertGreater(e["B"], e["C"])
        games = {}
        for a, b, _s, w in fit.pairs_of(build("A", ("B", "C"), "D", weight=0.75)):
            games[a] = games.get(a, 0) + w
            games[b] = games.get(b, 0) + w
        for m in "ABCD":
            self.assertAlmostEqual(games[m], 0.75)


class MethodExample(unittest.TestCase):
    """The worked examples in METHOD.md: the numbers here must also be the numbers printed there."""

    def setUp(self):
        self.text = (HERE / "METHOD.md").read_text(encoding="utf-8")

    def test_pairs_example(self):
        wins = {}
        for a, b, s, w in fit.pairs_of(build("A", ("B", "C"), "D")):
            self.assertAlmostEqual(w, 1 / 3)
            wins[a] = wins.get(a, 0) + s * w
            wins[b] = wins.get(b, 0) + (1 - s) * w
        self.assertEqual([round(wins.get(m, 0), 9) for m in "ABCD"], [1, 0.5, 0.5, 0])

    def test_first_iteration(self):
        p = fit.fit([build("A", "B")], iters=1)
        self.assertAlmostEqual(p["A"], 1.5)
        self.assertAlmostEqual(p["B"], 0.5)
        self.assertIn("p_A = (1 + 1/2) / (1/(1+1) + 1/(1+1)) = 1.5 / 1 = 1.5", self.text)

    def test_two_model_ratings(self):
        e = elo([build("A", "B")])
        self.assertEqual((round(e["A"]), round(e["B"])), (1631, 1369))
        self.assertIn("**A = 1631, B = 1369**", self.text)
        self.assertIn("p_A = 2.1304", self.text)

    def test_more_cases(self):
        self.assertEqual([round(v) for v in elo([build(("A", "B"))]).values()], [1500, 1500])
        e = elo([build("A", "B", weight=0.75)])
        self.assertEqual((round(e["A"]), round(e["B"])), (1614, 1386))
        self.assertIn("A = 1614, B = 1386", self.text)
        e = elo([build("A", "B", "C")])
        self.assertEqual([round(e[m]) for m in "ABC"], [1658, 1500, 1342])
        self.assertIn("A = 1658, B = 1500, C = 1342", self.text)


class Data(unittest.TestCase):
    """The CSVs in data/ hang together."""

    def read(self, name):
        with open(HERE.parent / "data" / name, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def test_keys(self):
        videos, builds, ranks = self.read("videos.csv"), self.read("builds.csv"), self.read("rankings.csv")
        vids = [v["video_id"] for v in videos]
        bids = [b["build_id"] for b in builds]
        self.assertEqual(len(vids), len(set(vids)))
        self.assertEqual(len(bids), len(set(bids)))
        self.assertTrue({b["video_id"] for b in builds} <= set(vids))
        self.assertTrue({r["build_id"] for r in ranks} <= set(bids))
        for v in videos:
            self.assertEqual(int(v["builds"]), sum(b["video_id"] == v["video_id"] for b in builds), v["video_id"])
            self.assertRegex(v["published"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual([int(v["order"]) for v in videos], list(range(1, len(videos) + 1)))
        self.assertEqual([v["published"] for v in videos], sorted((v["published"] for v in videos), reverse=True))
        for b in builds:
            self.assertIn(b["confidence"], fit.CONF_WEIGHT)
            self.assertLessEqual(len(re.findall(r"\S+", b["evidence"])), 60, b["build_id"])

    def test_tied_flag_matches_tiers(self):
        count = {}
        for r in self.read("rankings.csv"):
            count[(r["build_id"], r["tier"])] = count.get((r["build_id"], r["tier"]), 0) + 1
        for r in self.read("rankings.csv"):
            self.assertEqual(r["tied"] == "yes", count[(r["build_id"], r["tier"])] > 1, r)

    def test_tables_are_current(self):
        # regenerating must not change anything that is committed
        self.assertEqual(fit.main_check(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
