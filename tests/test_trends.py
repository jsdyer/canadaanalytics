import json
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import trends as t


class Trends(unittest.TestCase):
    def test_calendar_windows(self):
        self.assertEqual(t.earlier("2024-01", 1), "2023-12")
        values = {t.earlier("2024-02", n): 1 for n in range(13)}
        values["2024-01"] = 0
        self.assertEqual(t.total(values, "2024-02"), 11)
        del values["2024-01"]
        self.assertIsNone(t.total(values, "2024-02"))
        self.assertEqual(t.change(0, 2), "Up from zero")
        self.assertEqual(t.change(2, 0), "Down 100.0%")
        self.assertEqual(t.change(None, 0), "Comparison unavailable")

    def test_published_pages(self):
        months = [t.earlier("2026-11", n) for n in reversed(range(24))]
        data = dict(months=months, sourceUpdated="", built="2026-12-04", source="csv", catalog="catalog",
                    series=[dict(group=t.OS, label="GNU/Linux", values=[1]*12+[2]*12, unit="number"),
                            dict(group=t.MONTH, label="Visits", values=[100]*24, unit="number")])
        with tempfile.TemporaryDirectory() as directory:
            stage = Path(directory)
            (stage / "data").mkdir()
            (stage / "index.html").write_text((ROOT / "web/index.html").read_text())
            t.publish(stage, data)
            fact = json.loads((stage / "data/facts.json").read_text())["facts"][0]
            self.assertEqual((fact["previous12"], fact["trailing12"]), (12, 24))
            self.assertEqual(parse_qs(urlsplit(fact["chart"]).query)["label"], ["GNU/Linux"])
            self.assertIn("2.00", (stage / "trends/linux/index.html").read_text())
            self.assertIn("trends/linux/", (stage / "index.html").read_text())
            clock = stage / "visits-vs-page-views/index.html"
            self.assertIn("lacks a usable pair", clock.read_text())
            data["series"].append(dict(group=t.MONTH,label="Page Views",values=[None]*22+[0,471],unit="number"))
            t.publish(stage,data)
            self.assertIn("4.71 views per visit", clock.read_text())
            self.assertIn("<td>0.00</td>", clock.read_text())
            data["series"][1]["values"][-1] = 0
            t.publish(stage,data)
            self.assertIn("lacks a usable pair", clock.read_text())
            for loc in ElementTree.parse(stage / "sitemap.xml").findall(".//{*}loc"):
                self.assertTrue((stage / loc.text.removeprefix(t.BASE) / "index.html").exists())

    def test_chatgpt_comparison_follows_source_and_requires_all_six_counts(self):
        row = {"2026-09": 100, "2026-10": 20, "2026-11": 0}
        visits = {"2026-09": 1000, "2026-10": 1100, "2026-11": 1250}
        html = t.referral_comparison(row, visits)
        self.assertIn("Down 100.0%", html)
        self.assertIn("Up 25.0%", html)
        self.assertIn("from=2026-09&amp;to=2026-11", html)
        row["2026-11"] = 150
        self.assertIn("Up 50.0%", t.referral_comparison(row, visits))
        row["2026-09"] = 0
        self.assertIn("index=0", t.referral_comparison(row, visits))
        self.assertEqual(t.referral_comparison(row, {**visits, "2026-10": None}), "")
        del row["2026-09"]
        self.assertEqual(t.referral_comparison(row, visits), "")
