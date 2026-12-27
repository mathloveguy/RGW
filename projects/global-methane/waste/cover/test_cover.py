import unittest

from bench import PLAN, failures
from mechanics import distributed, min_gap
from screen import BASE, assess


class Cover(unittest.TestCase):
    def test_budget(self):
        a = assess(BASE)
        self.assertAlmostEqual(a['ordinary'],5*4*1400+307*(89.74+57.11+2*15.35))
        self.assertGreater(a['vs_ordinary_no_gas'],0)
        self.assertLess(a['annual_net'],0)
        self.assertAlmostEqual(assess(dict(BASE,retained_net_usd_mmbtu=a['min_price']))['annual_net'],0)

    def test_reversal(self):
        a = dict(BASE,ordinary_tarp_flux_g_m2_day=207,retained_net_usd_mmbtu=12)
        self.assertGreater(assess(a)['annual_net'],0)
        self.assertLess(assess(dict(a,available_fraction=.68))['annual_net'],0)
        self.assertLess(assess(dict(a,incumbent_sets_per_year=.5))['annual_net'],0)
        self.assertAlmostEqual(assess(dict(a,active_life_cycles=assess(a)['min_cycles']))['annual_net'],0)

    def test_zero(self):
        a = assess(dict(BASE,area_fraction=0,oxidized_before=.15,oxidized_after=.15,
                        extra_losses_t_year=0))
        self.assertEqual(a['paid_mmbtu'],0)
        self.assertAlmostEqual(a['t_net'],0)
        self.assertLess(assess(dict(BASE,contact_fraction=0))['t_net'],0)

    def test_drop(self):
        h=min_gap(207,25)
        self.assertAlmostEqual(distributed(207,h),25)
        self.assertAlmostEqual(distributed(207,h,1),100)

    def test_cards(self):
        rows=[]
        for name in PLAN:
            arm=name[-1]
            row=list(name)+["230","0","0","0","0"]
            row+=["",""] if arm=="A" else ["3.7","0"]
            row+=["1.9","2.0","1.98"] if arm=="C" else ["","",""]
            rows.append(row)
        self.assertFalse(failures(rows))
        next(r for r in rows if r[2]=="C")[-2]="3.1"
        self.assertIn("air resistance",failures(rows)[0])
        with self.assertRaises(ValueError):
            failures(rows[:-1])
        with self.assertRaises(ValueError):
            assess(dict(BASE,paid_fraction=1.2))


if __name__ == "__main__":
    unittest.main()
