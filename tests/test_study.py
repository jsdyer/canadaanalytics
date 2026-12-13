import json, unittest
from pathlib import Path
class International(unittest.TestCase):
    def test_keeps_dates_counts_and_missing_cells(self):
        d=json.loads((Path(__file__).resolve().parents[1]/'web/study.json').read_text())
        self.assertEqual(d['visits'][0],110620637)
        self.assertEqual(d['agencies']['live']['desktop'][11],680631752)
        self.assertEqual(d['agencies']['live']['channels']['Direct'],8509857281)
        for g in d['agencies'].values():
            for k,v in d['ca'].items():
                self.assertEqual(len(v),12)
                self.assertEqual(len(g[k]),12)
                den=g['devices' if k in ('mobile','desktop') else 'os']
                self.assertTrue(all(n is None or 0<=n<=total for n,total in zip(g[k],den)))
