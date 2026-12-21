"""Read three Phase III LT Portfolio Data tabs directly from the draft ZIP.
Run alongside pacificorp_audit.py, with the ZIP path as the sole argument.
No installed-MW variable here measures hourly available MW or MWh.
"""
from collections import defaultdict
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile
from pacificorp_audit import parse_xlsb

PORTS = {"MN": "341163", "SC": "342767", "HH": "342345"}
PLANTS = ["DaveJohnston 3", "DaveJohnston 4", "Wyodak", "JimBridger 3", "JimBridger 4"]


def report(w):
    data = w['Portfolio Data']
    assert all(data[0][k] == val for k, val in [
        (3, 'Child Name'), (4, 'Category'), (5, 'Fiscal Year'), (6, 'Max Capacity (MW)'),
        (7, 'Installed Capacity (MW)'), (11, 'Value'), (16, 'Thermal Plant'),
        (20, 'Portfolio Summary'), (37, 'Bubble')])
    sums = defaultdict(float)
    wind = {}
    for i, r in data.items():
        if not i:
            continue
        y, cat, mw = int(r[5]), r[4], r[11]
        sums['installed', cat, y] += r.get(7, 0)
        if y == 2027 and cat == 'Wind':
            wind[r[3]] = (i+1, r[7])
        if y == 2027 and 'Chehalis' in r[3]:
            print(f'  H{i+1} Chehalis {r[7]:.3f}')
        if r[20] == 'Renewable - Wind':
            sums['wind', y, r[37]] += mw
            sums['wind', y] += mw
            sums['wind'] += mw
        if r[20] in ('Coal Plant Ceases as Coal', 'Coal - Gas Conversions', 'Unallocated Coal'):
            sums[r[20]] += mw
            sums[r[20], y] += mw
        unit = next((name for name in PLANTS if name in r[3]), None)
        if unit and cat in ('Coal', 'Coal-Conversions', 'Unallocated Coal'):
            # Ignore ~0.1 MW placeholders. Distinguish the capacity change in L
            # from the reported maximum in G, installed MW in H and the 2030
            # re-allocation between ordinary and "UnAlloc" copies.
            if abs(mw) > 1:
                print(f'  L{i+1} {y} {r[3]} {cat} {mw:+.4f}')
            if r[7] > 1:
                sums[unit, cat, y] += r[6]
    for i,r in w['Portfolio Summary'].items():
        if r.get(1) == 'Renewable - Wind':
            print('Rounded LT summary row', i+1, '2030', r[5], 'total', r[23])
    for c in ('Coal Plant Ceases as Coal', 'Coal - Gas Conversions', 'Unallocated Coal'):
        print(c, {y: round(sums[c, y], 3) for y in range(2027, 2047) if abs(sums[c,y])>0.01},
              'total', round(sums[c], 3))
    print('Wind changes in 2030, MW', {x:round(sums['wind',2030,x], 3) for x in ['BDG','DJW']},
          'all locations', round(sums['wind',2030],3), '20 years', round(sums['wind'],3))
    print('Annual max MW of nontrivial installed rows [coal, gas conversion, unallocated coal]')
    for name in PLANTS:
        prev = None
        for y in range(2027,2047):
            cap = [round(sums[name,cat,y],3) for cat in ('Coal','Coal-Conversions','Unallocated Coal')]
            if cap != prev:
                print(' ',name,y,cap)
            prev = cap
    return sums, wind


def compare(archive, p, sums):
    """Compare generator capacities across dispatch futures for this portfolio."""
    fleets = {}
    for q in ('MN', 'LN', 'MM', 'HH', 'SC'):
        key = f'PhaseIII.PRM.2606{p}.{q}.{PORTS[p]}'
        name, = (n for n in archive.namelist() if '/ST/' in n and key in n and n.endswith('.xlsb'))
        w = parse_xlsb(BytesIO(archive.read(name)))
        t = w['Generator_by_Category']
        assert t[0][28] == 'Installed Capacity (MW)' and t[0][29] == 'YR'
        cap = {(r[1], int(r[29])): r[28] for i, r in t.items() if i}
        assert len(cap) == len(t)-1
        fleets[q] = cap
        if q == 'MN':
            old = [r for i,r in t.items() if i and r[1] == 'Wind' and r[29] <= 2029]
            print('MN 2027-29 existing wind GWh', round(sum(r[5] for r in old),3))
            fuel = next(r for i,r in t.items() if i and r[1] == 'Coal' and r[29] == 2027)
            print('MN 2027 coal GWh / fuel BBtu / ratio', round(fuel[5],3),
                  round(fuel[7],3), round(fuel[7]/fuel[5],4))
        values = [cap['Wind',2027], cap['Coal',2030], cap['Unallocated Coal',2030]]
        values += [cap['Coal-Conversions',y] for y in (2030,2031,2032,2033,2034)]
        print('ST',p,q,'wind 2027, coal 2030, unallocated 2030, conversions 2030-34',
              *(round(mw,3) for mw in values))
    print('LT 2027 Wind, 2030-34 conversions', round(sums['installed','Wind',2027],3),
          *(round(sums['installed','Coal-Conversions',y],3) for y in range(2030,2035)))
    for q, cap in fleets.items():
        diff = defaultdict(list)
        for (c,y),mw in cap.items():
            d = mw - fleets['MN'][c,y]
            if abs(d) > 1.0:
                diff[c,round(d,4)].append(y)
        for (c,d),ys in diff.items():
            print('ST change vs MN >1 MW',q,c,d,'years',min(ys),max(ys),len(ys))


def run(path):
    with ZipFile(path) as archive:
        for p, key in PORTS.items():
            names = [n for n in archive.namelist() if '/LT/' in n and
                     f'PhaseIII.2606{p}.{p}.' in n and f' - {key} ' in n and n.endswith('.xlsb')]
            if len(names) != 1:
                raise ValueError((p, names))
            print('\n',Path(names[0]).name)
            sums, wind = report(parse_xlsb(BytesIO(archive.read(names[0]))))
            compare(archive,p,sums)
            if p == 'MN':
                baseline = wind
            else:
                for unit in sorted(set(baseline) | set(wind)):
                    a, b = baseline.get(unit,(None,0)), wind.get(unit,(None,0))
                    if a[1] != b[1]:
                        print('Wind in 2027, unit, (row, MW), MN vs', p, unit, a, b)


if __name__ == '__main__':
    run(sys.argv[1])
