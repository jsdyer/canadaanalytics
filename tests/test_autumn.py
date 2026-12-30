import csv
from pathlib import Path
import tempfile
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from autumn import comparison, extract, SAVED


class Referrals(unittest.TestCase):
    def test_edition(self):
        with SAVED.open() as infile:
            rows=list(csv.reader(infile))[1:]
        for lang in ['EN','FR']:
            d={r[2]:list(map(int,r[3:])) for r in rows if r[0]==lang and r[1]=='Referring Domain' and r[2]!='Typed/Bookmarked'}
            self.assertEqual(len(d),99)
            self.assertEqual(d['chatgpt.com'],[513925,107979,11226])
            self.assertEqual([sum(v[i]>d['chatgpt.com'][i] for v in d.values())+1 for i in range(3)],[15,37,81])
            self.assertEqual(min(d,key=lambda k:d[k][2]/d[k][0]),'chatgpt.com')
            self.assertEqual(min(d,key=lambda k:d[k][2]-d[k][0]),'google.com')
        self.assertEqual([r for r in rows if r[1]=='Referrer Type'],[['FR','Referrer Type','Conversational AI tools','583256','180269','77125']])
        body=comparison()
        self.assertEqual(body.count('data-values='),99)
        self.assertIn('77,125',body)
        self.assertIn('15 to 37 to 81',body)
        self.assertEqual(body.count('href="https://coolcode.ca/field-notes/where-did-chatgpt-referrals-go/"'), 1)

    def test_section_calendar_and_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'sample.csv'
            sample="""Month,2026/11/01,2026/09/01,2026/10/01
Visits,13,12,14
Referrer Type,,,
,2026/09/01,2026/10/01,2026/11/01
Referrer Type,Visits,Visits,Visits
Search Engines,1,2,3
,,,
,2026/09/01,2026/11/01,2026/10/01
Referring Domain,Visits,Visits,Visits
example.com,9,0,5
"""
            p.write_text(sample)
            self.assertEqual(extract(p),({'example.com':[9,5,0]},{'Search Engines':[1,2,3]},[12,14,13]))
            for invalid in [sample.replace(',0,5',',,5'),sample+'example.com,2,2,2',sample.replace('2026/10/01','2026/11/01')]:
                p.write_text(invalid)
                with self.assertRaises(ValueError): extract(p)
