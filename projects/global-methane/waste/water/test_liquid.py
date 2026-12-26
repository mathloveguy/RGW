import csv
import unittest
from pathlib import Path
from liquid import screen


class Water(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Path(__file__).with_name('offers.csv').open() as f:
            cls.data = {r['case']: r for r in csv.DictReader(f)}
        cls.rich = cls.data['rich_high_price']

    def test_balance(self):
        x = screen(self.rich)
        self.assertEqual(x['metered_CH4_t'],59.4)
        self.assertEqual(x['avoided_CH4_t'],round(66*.7-6.6-59.4*.03,3))
        gross = 59400*.85*.97*.35*50/3.6
        self.assertEqual(x['net_kWh'],round(gross-66000))
        self.assertEqual(x['annual_margin_EUR'],3240)
        self.assertEqual(screen(self.data['rich_lower_uptime'])['joint_screen'],'hold')

    def test_threshold(self):
        x = screen(self.rich)
        for delta, expected in [(-.01,'hold'),(.01,'candidate')]:
            case = dict(self.rich, mg_L=x['minimum_mg_L']+delta)
            self.assertEqual(screen(case)['joint_screen'],expected)
        self.assertEqual(screen(dict(self.rich, rate=0))['annual_margin_EUR'],9515)

    def test_exclusions(self):
        zero = screen(self.data['already_destroyed'])
        self.assertLess(zero['avoided_CH4_t'],0)
        self.assertEqual(zero['joint_screen'],'hold')
        self.assertEqual(screen(self.data['no_outlet'])['minimum_mg_L'],'none')
        self.assertLess(screen(self.data['gravity'])['net_kWh'],0)
        for key, value in [('to_meter',1.01),('destruction',-1),('years',0),
                           ('mg_L','NaN'), ('m3_year',0), ('EUR_kWh','inf')]:
            with self.assertRaises(ValueError):
                screen(dict(self.rich, **{key:value}))

    def test_global_units(self):
        self.assertAlmostEqual(574e9*20/1e12,11.48)
        self.assertAlmostEqual(574e9*20/1e12*(.7-.1-.9*.03),6.57804)


if __name__ == '__main__':
    unittest.main()
