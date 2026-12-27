import csv
from pathlib import Path
import tempfile
import unittest
from collections import Counter
from balance import FIELDS,ORDER,NUM,audit,blank,parse,schedule


class Weigh(unittest.TestCase):
    def sample(self,delta=0.):
        # Fixture data in grams. No measured results.
        row=dict(zip(FIELDS,[*next(schedule()),2,45,46.5,.1,.2,.15,.05+delta,
                              .001,9.6,.25,100,25,3.,1.,"ok","X"]))
        return row

    def test_closure(self):
        _,item=parse(self.sample())
        self.assertLess(item["low"],.75)
        self.assertGreater(item["high"],.75)
        for val in [.03,float("nan")]:
            with self.assertRaises(ValueError):
                parse(self.sample(val))
        for param in ["normal_n","min_seam_mm","min_free_mm","mass_bound_g"]:
            with self.assertRaises(ValueError):
                parse(self.sample()|{param:0})

    def test_schedule(self):
        pairs=Counter((u,v) for t in ORDER for u,v in zip(t,t[1:]))
        self.assertEqual(len(pairs),12)
        self.assertEqual(max(pairs.values()),1)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"table.csv"
            blank(path)
            with self.assertRaises(ValueError):
                audit(path)
            with path.open("w",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=FIELDS)
                writer.writeheader()
                for i,s in enumerate(schedule()):
                    writer.writerow(self.sample()|dict(zip(FIELDS,s))|{"run_id":str(i)})
            results=audit(path)
            self.assertEqual(len(results),24)
            self.assertTrue(all(q["delta_low"]<0<q["delta_high"] for q in results))


if __name__=="__main__":
    unittest.main()
