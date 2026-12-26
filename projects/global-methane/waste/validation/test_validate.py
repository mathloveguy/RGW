import csv
import io
import json
from pathlib import Path
import unittest
import validate as v

HERE = Path(__file__).resolve().parent


class ValidationTest(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((HERE / 'example_plan.json').read_text())
        self.rows = list(csv.DictReader((HERE / 'synthetic.csv').read_text().splitlines()))

    def score(self):
        stream = io.StringIO()
        w = csv.DictWriter(stream, v.INPUT)
        w.writeheader()
        w.writerows(self.rows)
        stream.seek(0)
        return v.assess(self.plan, stream)

    def test_example(self):
        result, pairs = self.score()
        self.assertEqual(result['decision'], 'REVIEW FOR REPLICATION')
        self.assertEqual(result['tail_if_independent'], 1/256)
        self.assertEqual(result['minimum_means']['min_avoided_kg_h'], 46)
        # Independent calculation for P1. Net 260 kW paid, 10 kW error allowance.
        p1 = next(r for r in pairs if r['pair'] == 'P1')
        self.assertAlmostEqual(p1['min_surplus_USD_h'], 250*.075-260*.035-1-50000/8760)

    def test_profit_with_emissions_increase(self):
        with (HERE / 'synthetic_hold.csv').open() as f:
            result, pairs = v.assess(self.plan, f)
        self.assertEqual(result['tail_if_independent'], 9/256)
        self.assertEqual(result['decision'], 'HOLD')
        self.assertEqual(pairs[0]['avoided_kg_h'], -3)
        self.assertGreater(pairs[0]['min_surplus_USD_h'], 0)

    def test_missing_unverified_or_impossible(self):
        self.rows.pop()
        self.rows[2]['review'] = 'GAP'
        self.rows[5]['paid_kWh'] = 'nan'
        self.rows[8]['paid_kWh'] = '900000'
        result, _ = self.score()
        self.assertEqual(result['incomplete'], 4)
        self.assertIsNone(result['tail_if_independent'])
        self.assertIsNone(result['minimum_means'])
        self.assertEqual(result['decision'], 'HOLD')

    def test_no_repeated_measurements(self):
        self.rows.append(self.rows[-1])
        with self.assertRaises(ValueError):
            self.score()

    def test_no_repeated_site_or_time(self):
        self.plan['pairs'][3][1] = 'a1'
        with self.assertRaises(ValueError):
            self.score()
        self.plan['pairs'][3][1] = 'A4'
        self.plan['after'] = self.plan['before']
        with self.assertRaises(ValueError):
            self.score()

    def test_cheap_flare_diversion(self):
        # Positive paid power but only 10 extra kg/h, so conservative cap is 18 kW.
        self.rows[1]['collected_kg'] = str(float(self.rows[1]['collected_kg']) - 55*672)
        _, pairs = self.score()
        self.assertEqual(pairs[0]['min_paid_kW'], 18)
        self.assertLess(pairs[0]['min_surplus_USD_h'], 0)

    def test_four_pairs_are_too_few_even_if_positive(self):
        self.rows = self.rows[:16]
        self.plan['pairs'] = self.plan['pairs'][:4]
        result, _ = self.score()
        self.assertEqual(result['tail_if_independent'], 1/16)
        self.assertEqual(result['decision'], 'HOLD')


if __name__ == '__main__':
    unittest.main()
