import csv
import math
from pathlib import Path
import unittest

from head import flash, H, P0, PS, GRAV, MW, separate, report
from bench import assess


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Path(__file__).with_name('cases.csv').open() as f:
            cls.row=next(csv.DictReader(f))

    def test_analytic_one_gas(self):
        n=(.99,0,0)
        for p in (P0,.8,.5,.18):
            self.assertAlmostEqual(flash(n,p,1)[0],max(0,.99-H[0]*(p-PS)))
        with self.assertRaises(ValueError):
            flash(n,.02,1)

    def test_flash_balance(self):
        initial=[20/MW[0],100/MW[1],4/MW[2]]
        n=initial[:]
        work=0
        for p in (.42,.191):
            gas=flash(n,p,.85)
            for j,v in enumerate(gas):
                dissolved=n[j]-v/.85
                self.assertAlmostEqual(dissolved,H[j]*(p-PS)*v/sum(gas))
                n[j]-=v
                self.assertGreaterEqual(n[j],0)
            # Check wet-gas isothermal work by independent pressure integration.
            dp=(P0-p)/4000
            work+=sum(gas)*8.31446*298.15*sum(
                dp/(p+dp*(j+.5)-PS) for j in range(4000))/.50
        mass,_,power,_,_=separate((20,100,4),(.42,.191),.85,.50)
        self.assertAlmostEqual(work,power*3600000,delta=.01)
        self.assertAlmostEqual(mass,20-n[0]*MW[0])

    def test_hydro_and_cash(self):
        self.assertAlmostEqual(GRAV*2*.65*1000,3.5425)
        x={z['model']:z for z in report(dict(self.row,extra_service_USD_year='1000'))}
        self.assertEqual(x['split']['premium_over_best_alternative_USD'],140)
        self.assertEqual(x['split_each']['premium_over_best_alternative_USD'],-42)
        self.assertLess(x['split']['weakest_dry_pct'],60)
        self.assertGreaterEqual(x['split_each']['weakest_dry_pct'],60)
        self.assertGreater(x['one_grid']['head_required_m'],2)
        self.assertLessEqual(x['split']['head_required_m'],2)
        self.assertAlmostEqual(x['split']['annual_net_CH4_t'],66*(.84589*.97-.30),places=3)

    def test_water(self):
        with Path(__file__).with_name('synthetic.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual([assess(r)['meets_targets'] for r in rows],[True,False,False])
        with self.assertRaises(ValueError):
            assess(dict(rows[0],bus_Wh='1'))


if __name__ == '__main__':
    unittest.main()
