import math
import unittest
from dataclasses import replace

from route import Case, trips, ch4, screen, scenarios, MEAN, IMP_L


class Checks(unittest.TestCase):
    def test_all_schedules(self):
        # Independent enumeration over numbers of one-trip and two-trip days.
        for days in (1, 3, 9):
            for payload in range(1, 16):
                for stops in range(1, 12*days+2):
                    options = [s+2*d for s in range(days+1) for d in range(days-s+1)
                               if min(payload, 12)*s+min(2*payload, 12)*d >= stops]
                    self.assertEqual(trips(stops, days, payload), min(options, default=None))

    def test_units_and_cases(self):
        self.assertAlmostEqual(MEAN*IMP_L, 938.28843, places=4)
        r = {k:screen(v) for k,v in scenarios(Case()).items()}
        self.assertEqual(r["no_upgrade_or_change"]["net_CAD"], 0)
        self.assertAlmostEqual(r["submitted"]["net_CAD"], 779.92, places=2)
        self.assertEqual(r["submitted"]["baseline_trips"], 196)
        self.assertLess(r["installed_large"]["net_CAD"], 0)
        self.assertLess(r["2020_Sainte_Edwidge"]["net_CAD"], 0)
        self.assertFalse(screen(replace(Case(), days=109))["feasible"])
        with self.assertRaises(ValueError):
            screen(replace(Case(), annual_homes=2402))

    def test_counterfactual(self):
        self.assertEqual(ch4(240, 10, 10, 0), 0)
        self.assertEqual(ch4(240, 10, 12, 1), 120)
        self.assertEqual(ch4(240, 10, 12, 3), -120)
        with self.assertRaises(ValueError):
            ch4(240, 10, math.nan, 0)


if __name__ == "__main__":
    unittest.main()
