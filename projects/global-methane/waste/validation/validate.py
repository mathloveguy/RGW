"""Matched landfill trial. Analyze completed records only. Python 3.10+."""
from argparse import ArgumentParser
import csv
from datetime import date, timedelta
from hashlib import sha256
import json
from io import StringIO
from math import comb, isfinite
from pathlib import Path
import re

KEY = ['pair', 'site', 'window', 'start', 'hours']
INPUT = KEY + ['review', 'collected_kg', 'emitted_kg', 'paid_kWh', 'variable_USD']
OUTPUT = ['pair', 'status', 'reason', 'extra_kg_h', 'avoided_kg_h', 'paid_kW',
          'cost_change_USD_h', 'surplus_USD_h', 'min_extra_kg_h', 'min_avoided_kg_h',
          'min_paid_kW', 'min_surplus_USD_h']
INDICATORS = OUTPUT[-4:]
CHARGES = ['price_USD_kWh', 'annual_charge_USD', 'max_meter_kWh_per_kg']
ERRORS = ['collected_kg_h', 'emitted_kg_h', 'paid_kW', 'variable_USD_h']


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(x):
    v = float(x)
    check(not isinstance(x, bool) and isfinite(v) and 0 <= v <= 1e12, 'Invalid amount')
    return v


def design(plan):
    check(set(plan) == set(['label', 'before', 'after', 'days', 'max_error_per_row', 'pairs'] + CHARGES),
          'Check plan fields')
    check(plan['label'] in ('SYNTHETIC', 'FIELD'), 'Choose SYNTHETIC or FIELD')
    days = plan['days']
    check(type(days) is int and 1 <= days <= 366, 'Use 1 to 366 days')
    dates = [date.fromisoformat(plan[k]) for k in ('before', 'after')]
    check(dates[0] + timedelta(days=days) <= dates[1], 'Overlapping or reversed windows')
    check(all(number(plan[k]) > 0 for k in CHARGES), 'Price, annual charge and conversion bound must be positive')
    err = plan['max_error_per_row']
    check(set(err) == set(ERRORS) and all(number(err[k]) > 0 for k in ERRORS),
          'Supply a positive uncertainty allowance for every reading')
    pairs = plan['pairs']
    check(type(pairs) is list and 1 <= len(pairs) <= 500, 'Use 1 to 500 independent pairs')
    sites = set()
    expected = {}
    for row in pairs:
        check(type(row) is list and len(row) == 3, 'Use [pair, trial_site, comparison_site]')
        pair, trial, control = row
        check(all(isinstance(s, str) and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,39}', s) for s in row),
              'Use short alphanumeric IDs')
        check(pair not in expected and trial.lower() != control.lower()
              and not sites.intersection([trial.lower(), control.lower()]), 'Repeated pair or site')
        sites.update([trial.lower(), control.lower()])
        expected[pair] = [(pair, site, w, plan[w], str(days * 24))
                          for site in (trial, control) for w in ('before', 'after')]
    return expected


def assess(plan, file):
    expected = design(plan)
    records = {key: None for group in expected.values() for key in group}
    reader = csv.DictReader(file)
    check(reader.fieldnames == INPUT, 'Use the original template header')
    for row in reader:
        key = tuple(row[k] for k in KEY)
        check(None not in row and key in records and records[key] is None,
              f'Unexpected, changed or duplicated row at line {reader.line_num}')
        records[key] = row
    h = 24 * plan['days']
    price = number(plan['price_USD_kWh'])
    fixed = number(plan['annual_charge_USD']) / 8760
    yield_cap = number(plan['max_meter_kWh_per_kg'])
    cg, air, energy, cost = [4 * number(plan['max_error_per_row'][k]) for k in ERRORS]
    results = []
    for pair, group in expected.items():
        data, missing = [], []
        for key in group:
            row = records[key]
            try:
                check(row is not None and row['review'] == 'OK', 'Unverified')
                readings = [number(row[k]) for k in INPUT[6:]]
                check(readings[2] <= yield_cap * readings[0] + 1e-9, 'Reconcile power with gas')
                data.append(readings)
            except (ValueError, TypeError, OverflowError):
                missing.append('/'.join(key[1:3]))
        if missing:
            results.append(dict(pair=pair, status='INCOMPLETE', reason=' '.join(missing)))
            continue
        # Trial after minus before, less simultaneous change in the comparison site.
        extra, increase, paid, expenses = [(b - a - (d - c)) / h for a, b, c, d in zip(*data)]
        surplus = paid * price - expenses - fixed
        # Existing flare diversion can earn money without any additional capture.
        # Do not assign more saleable electricity or methane reduction than the extra gas permits.
        additional = max(0., extra - cg)
        credited_power = min(paid - energy, additional * yield_cap)
        low = [extra - cg, min(-increase - air, additional), credited_power,
               credited_power * price - expenses - fixed - cost]
        reasons = [name for name, v in zip(INDICATORS, low) if v <= 1e-9]
        status = 'SHORTFALL' if reasons else 'CLEARS'
        fields = [pair, status, ' '.join(reasons), extra, -increase, paid, expenses, surplus, *low]
        results.append(dict(zip(OUTPUT, fields)))
    results.sort(key=lambda x: (['INCOMPLETE', 'SHORTFALL', 'CLEARS'].index(x['status']),
                                x.get('min_surplus_USD_h', 0), x['pair']))
    total = len(results)
    wins = sum(r['status'] == 'CLEARS' for r in results)
    complete = all(r['status'] != 'INCOMPLETE' for r in results)
    summary = dict(label=plan['label'], decision='HOLD', pairs=total, clear_pairs=wins,
                   incomplete=sum(r['status'] == 'INCOMPLETE' for r in results),
                   tail_if_independent=None, minimum_means=None,
                   annual_charge_USD_per_site=plan['annual_charge_USD'])
    if complete:
        # Exact one-sided probability of at least wins successes at p = 1/2.
        # Compare integers so rounding cannot turn a hold into a pass.
        tail = sum(comb(total, j) for j in range(wins, total + 1))
        means = {k: sum(r[k] for r in results) / total for k in INDICATORS}
        summary.update(tail_if_independent=tail / 2**total, minimum_means=means)
        if (20 * tail <= 2**total and min(means.values()) > 1e-9 and
                all(r['min_avoided_kg_h'] > 1e-9 for r in results)):
            summary['decision'] = 'REVIEW FOR REPLICATION'
    return summary, results


def main():
    p = ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(dest='mode', required=True)
    for name in ['prepare', 'score']:
        sub = cmd.add_parser(name)
        sub.add_argument('plan', type=Path)
        if name == 'score':
            sub.add_argument('fingerprint', type=Path)
            sub.add_argument('observations', type=Path)
        sub.add_argument('out', type=Path)
    a = p.parse_args()
    try:
        blob = a.plan.read_bytes()
        digest = sha256(blob).hexdigest()
        plan = json.loads(blob)
        expected = design(plan)
        if a.mode == 'prepare':
            name, header = 'measurements.csv', INPUT
            rows = [dict(zip(KEY, key)) for group in expected.values() for key in group]
            print('Archive the plan and fingerprint independently before measurement.')
        else:
            check(a.fingerprint.read_text().strip() == digest, 'Plan does not match recorded fingerprint')
            observed = a.observations.read_bytes()
            summary, rows = assess(plan, StringIO(observed.decode('utf-8-sig'), newline=''))
            summary.update(plan_sha256=digest,
                           observations_sha256=sha256(observed).hexdigest())
            name, header = 'pairs.csv', OUTPUT
        a.out.mkdir(parents=True, exist_ok=False)
        with (a.out / name).open('w', newline='', encoding='utf-8') as f:
            out = csv.DictWriter(f, header, lineterminator='\n')
            out.writeheader()
            for row in rows:
                out.writerow({k: round(v, 9) if isinstance(v, float) else v for k, v in row.items()})
        if a.mode == 'score':
            text = json.dumps(summary, indent=2)
            (a.out / 'summary.json').write_text(text + '\n')
            print(text)
        else:
            (a.out / 'fingerprint.txt').write_text(digest + '\n')
    except (ValueError, TypeError, KeyError, OSError, csv.Error) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
