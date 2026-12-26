"""Research-only portfolio accounting. See README.md for GAINS CC BY-NC-SA attribution."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

STREAMS = ('WASTE_MSW', 'WASTE_IND', 'WWATER_DOM', 'WWATER_IND')
YEARS = (2030, 2035, 2040, 2045, 2050)
HASHES = {
    'gains.xlsx': 'aa0a80a4e18a08a79bba3e924431d0128ed34eb517630111803a5ecd8c797779',
    'cmip.zip': 'dd8e78131cd5519fef2b3dedb3ace581886cabc86fb237e978add39af2f6f39d',
}


def close(a, b):
    if not math.isclose(a, b, rel_tol=0, abs_tol=1e-6):
        raise ValueError(f'Inconsistent input {a} vs {b}')


def reference(source):
    """Check annual marker values directly at the five GAINS knots."""
    reply = json.loads((source / 'sector.json').read_bytes())
    series = reply['results']
    values = {}
    for fields in series['data']:
        row = dict(zip(series['columns'], fields, strict=True))
        key = row['step_year'], row['variable']
        if key[0] not in YEARS or key[1] not in ('Emissions|CH4', 'Emissions|CH4|Waste'):
            continue
        if (key in values or row['version'] != 1 or row['region'] != 'World'
                or row['unit'] != 'Mt CH4/yr' or row['scenario'] != 'Low - SSP2 (Marker)'
                or row['model'] != 'MESSAGEix-GLOBIOM-GAINS 2.1-M-R12'):
            raise ValueError(f'Unexpected marker data for {key}')
        values[key] = row['value']
    with ZipFile(source / 'cmip.zip') as z:
        name, = [f for f in z.namelist() if f.endswith('/emissions_1750-2500.csv')]
        with io.TextIOWrapper(z.open(name)) as file:
            gases, = [r for r in csv.DictReader(file) if r['scenario'] == 'L'
                      and r['variable'] == 'CH4' and r['unit'] == 'Mt CH4/yr']
    return {y: values[y, 'Emissions|CH4|Waste'] *
            min(1, float(gases[str(y + .5)]) / values[y, 'Emissions|CH4']) for y in YEARS}


def inventory(source):
    wb = load_workbook(source / 'gains.xlsx', read_only=True, data_only=True)
    world = {}
    for row in wb['World CH4 projection'].iter_rows(min_row=8, values_only=True):
        if row[1] in YEARS and row[2] in ('Waste', 'Wastewater'):
            key = row[1], row[3]
            if key in world or key[1] not in STREAMS:
                raise ValueError(f'Unexpected stream {key}')
            world[key] = row[7], row[9], row[10]  # H, J, K
    regions = defaultdict(float)
    seen = set()
    for row in wb['ByRegion CH4 projection'].iter_rows(min_row=8, values_only=True):
        if row[2] == 2050 and row[3] in ('Waste', 'Wastewater'):
            key = row[0], row[4]
            if key in seen or key[1] not in STREAMS:
                raise ValueError(f'Unexpected region/stream {key}')
            seen.add(key)
            regions[row[1], row[4]] += row[10]  # K, one column to the right
    if len(seen) != 77 * len(STREAMS):
        raise ValueError('Incomplete source coverage')
    actors = defaultdict(set)
    signed = defaultdict(float)
    for row in wb['World_costs'].iter_rows(min_row=8, values_only=True):
        if row[1] in YEARS and row[3] in STREAMS:
            actors[row[3]].add(row[7])
            signed[row[1], row[3]] += row[8] - row[10]
    wb.close()
    for stream in STREAMS:
        _, mtfr, _ = world[2050, stream]
        close(sum(v for (r, s), v in regions.items() if s == stream), mtfr)
        for year in YEARS:
            x, y, _ = world[year, stream]
            close(signed[year, stream], x - y)
        expected = 'PRIVATE' if stream.endswith('_IND') else 'PUBLIC'
        if actors[stream] != {expected}:
            raise ValueError(f'Unexpected actor in {stream}')
    return world, regions


def write(out, name, labels, rows):
    with (out / name).open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(labels.split())
        for row in rows:
            writer.writerow([f'{v:.6f}' if isinstance(v, float) else v for v in row])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--balance', type=Path, default=Path(__file__).with_name('checkpoints.csv'))
    args = p.parse_args()
    for name, digest in HASHES.items():
        if hashlib.sha256((args.inputs / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Check release of {name}')
    base = reference(args.inputs)
    world, regions = inventory(args.inputs)
    with args.balance.open() as f:
        checks = {(r['case'], int(r['year'])): float(r['waste_CH4_Mt']) for r in csv.DictReader(f)}
    path = []
    for year in YEARS:
        pledge, mtfr, high = (sum(column) for column in zip(*(world[year, s] for s in STREAMS)))
        scale = base[year] / pledge
        cut = scale * (pledge - mtfr)
        goal = base[year] * .75 * (year - 2027) / 23
        gap = goal - cut
        extra = scale * (mtfr - high)
        if year in (2030, 2040, 2050):
            close(checks['technical_only', year], cut)
            close(checks['advanced_75', year], goal)
        path.append([year, base[year], cut, goal, gap, extra, gap - extra])
    # The terminal year is 2050. Distribute only the residual using GAINS shares.
    residual = {s: scale * world[2050, s][1] for s in STREAMS}
    close(sum(residual.values()) - gap, .25 * base[2050])
    print(f'Transfer factor {scale:.9f}, target {gap:.6f}, post-MTFR {sum(residual.values()):.6f}')
    print('Share of post-MTFR emissions needed', f'{100 * gap / sum(residual.values()):.4f}%')
    grouped = [[region, *(regions[region, s] * scale for s in STREAMS)]
               for region in sorted({r for r, s in regions})]
    rows = []
    for s in STREAMS:
        a, b, c = world[2050, s]
        rows.append([s, scale * a, scale * (a - b), scale * b, scale * (b - c), scale * c])
    solids = residual['WASTE_MSW'] + residual['WASTE_IND']
    industrial = residual['WASTE_IND'] + residual['WWATER_IND']
    print('Solid-only fraction needed', gap / solids, 'industrial upper screen', industrial)
    print('All municipal solid emissions as a share of the goal', residual['WASTE_MSW']/gap)
    hurdles = []
    for fraction in (0., .25, .5, .75, 1.):
        # No industrial wastewater credit. A common net reduction fraction across solids.
        needed = max(0., gap - fraction * solids)
        share = needed / residual['WWATER_DOM']
        hurdles.append([fraction, fraction * solids, needed, share, share / .8])
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out, 'path.csv', 'year reference technical_cut design_cut gap high_cost_increment gap_after_high_cost', path)
    write(args.out, 'streams.csv', 'stream reference technical_cut residual high_cost_increment residual_high_cost', rows)
    write(args.out, 'areas.csv', 'GAINS_group ' + ' '.join(STREAMS), grouped)
    write(args.out, 'requirements.csv', 'net_solid_share solid_cut domestic_needed domestic_net_share domestic_reach_at_80pct', hurdles)


if __name__ == '__main__':
    main()
