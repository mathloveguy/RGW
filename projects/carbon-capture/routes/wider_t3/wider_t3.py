#!/usr/bin/env python3
"""Other readings of "current cost" (readings.csv) and the study's non-machine routes (context.csv).
No new cost estimate: every figure is read from another note's CSV or from inputs.csv.
Usage: python3 -B wider_t3.py [routes directory, default ..]"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..')

def read(path, local=False):
    with open(os.path.join(HERE if local else ROUTES, path), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def one(rows, col, text, exact=False):
    hit = [r for r in rows if (r[col] == text if exact else text in r[col])]
    if not hit:
        raise SystemExit('no row: %s %s' % (col, text))
    return hit[0]

def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None

def span(s):
    """'3900-4900' or '$1,000-1,300/t (press)' -> (low, high)."""
    v = [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*', s.split('(')[0])]
    return v[0], v[1] if len(v) > 1 else v[0]

def write(name, fields, rows):
    with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def g(x):
    return '' if x is None else '%.4g' % x

COLS = ['floor', 'works_first', 'works_mature', 'expected_first', 'expected_mature']
sit = read('target3/situations.csv')
inp = {r['key']: float(r['value']) for r in read('inputs.csv', local=True)}

# Lowest figure of any examined design, by place and route class (yardsticks and the
# developer's-estimate case left out).
groups = {}
for r in sit:
    if r['kind'].startswith('yardstick') or r['situation'] == 'england' or not r['best_design'] or r['best_design'] == 'none examined':
        continue
    rc = 'research only' if r['kind'].startswith('research') else r['kind']
    # a California design judged on the Texas figure keeps its own place
    k = ('tracy' if r['place'].startswith('Tracy') else r['situation'], rc)
    grp = groups.setdefault(k, {'place': r['place'], 'c0': float(r['c0_middle']), 'low': {}})
    for c in COLS:
        v = num(r[c])
        p = num(r['lowest_pct_any_design_' + c])
        if p is not None:  # another design of the same note can be lower than the best one
            alt = p / 100 * float(r['c0_middle'])
            if v is None or alt < v - 0.6:
                v = alt
        if v is not None:
            grp['low'][c] = min(v, grp['low'].get(c, v))
for k, key in ((('permian', 'machine'), 'texas_commodity_floor'), (('gulf_us', 'machine'), 'louisiana_commodity_floor')):
    groups[k]['low']['floor'] = min(groups[k]['low']['floor'], inp[key])

OUT = []

def add(reading, k, c0, basis, lfl, low=None, place=None):
    gp = groups.get(k)
    low = gp['low'] if low is None else low
    row = dict(reading=reading, situation=k[0], route_class=k[1], place=place or gp['place'],
               current_cost_usd_per_net_t=g(c0), current_cost_basis=basis, target_3pct=g(0.03 * c0))
    for c in COLS:
        v = low.get(c)
        row['lowest_' + c] = g(v)
        row['pass_' + c] = '' if v is None else ('yes' if v <= 0.03 * c0 else 'no')
    row['like_for_like'] = lfl
    OUT.append(row)

# 1. The study's reading
LFL = {('tracy', 'machine'): 'two places: a California design on the Texas plant\'s cost; none is published for Tracy',
       ('oman', 'rock on land'): 'same place, other kind of route: current cost is the capture machine there',
       ('quebec', 'rock on land'): 'same province, other kind of route: current cost is the capture machine modeled at Becancour',
       ('korea', 'seawater route'): 'same country, other kind of route: current cost is the capture machine there',
       ('arabian_gulf', 'seawater route'): 'same coast, other kind of route: current cost is the capture machine there',
       ('halifax', 'seawater route'): 'same place (the study\'s rule); first columns are magnesia, the mature one is electrodialysis',
       ('tuas', 'seawater route'): 'same place (the study\'s rule); a larger plant than the one it is judged against'}
for k in groups:
    add('1 as designed, same place', k, groups[k]['c0'], 'target3/situations.csv',
        LFL.get(k, 'research only: uptake unproven, not permitted' if k[1] == 'research only' else 'same place (the study\'s rule); mature columns assume many earlier plants'))

# 1b. The built plants' own figures, as designed (the study uses a lower one for these places)
def head(s):
    return float(re.match(r'\d+', s).group())
ALB = ('alberta', 'machine')
ICE, HAL = ('iceland', 'machine'), ('halifax', 'seawater route')
add('1b built plant itself, as designed: first Icelandic plant', ICE, head(one(read('baseline_t3/plants.csv'), 'plant', 'Orca')['cost_as_designed_usd_per_net_t']),
    'baseline_t3/plants.csv', 'same place; a tiny plant against larger designs, staff judged')
add('1b built plant itself, as designed: second Icelandic plant if fully built', ICE, head(one(read('baseline_t3/plants.csv'), 'plant', 'Mammoth')['cost_as_designed_usd_per_net_t']),
    'baseline_t3/plants.csv', 'same place; 60 of 72 units are unbuilt')
add('1b built plant itself, as designed: Alberta test site', ALB, head(one(read('baseline_t3/plants.csv'), 'plant', 'Deep Sky')['cost_as_designed_usd_per_net_t']),
    'baseline_t3/plants.csv', 'not like for like: a tiny test site against large designs')

# 2 and 3. Delivered cost and price
plants = read('baseline_t3/plants.csv')
for name, tag in (('Orca', 'first Icelandic plant'), ('Mammoth', 'second Icelandic plant')):
    p = one(plants, 'plant', name)
    lo, hi = span(p['cost_as_delivered_usd_per_net_t'])
    for end, v in (('low', lo), ('high', hi)):
        add('2 as delivered: %s, %s end' % (tag, end), ICE, v, 'baseline_t3/plants.csv',
            'not like for like: delivered by a small or part-built early plant, against paper designs assumed to work or a modeled expected cost'
            + ('; all announced capital charged to 12 of 72 units' if name == 'Mammoth' else '; one audited winter quarter, staff judged'))
    plo, phi = span(p['price_claim_or_target_NOT_A_COST'])
    for end, v in ((('low', plo), ('high', phi)) if plo != phi else (('only figure', plo),)):
        add('3 price quoted: %s, %s' % (tag, end + ' end' if plo != phi else end), ICE, v, 'baseline_t3/plants.csv (press)',
            'not like for like: a price is not a cost')
add('2 as delivered: Alberta test site, lower bound', ALB, inp['alberta_delivered_lower_bound'], 'baseline_t3/plants.csv (over 80000 in commissioning; not meaningful)',
    'not like for like and not meaningful: 2.96 t certified while the site was being commissioned')
h = one(plants, 'plant', 'Halifax')
add('2 as delivered: Halifax 2024', HAL, span(h['cost_as_delivered_usd_per_net_t'])[0], 'baseline_t3/plants.csv',
    'not like for like: early operation below contract size')
add('3 price quoted: Halifax contract', HAL, span(h['price_claim_or_target_NOT_A_COST'])[0], 'baseline_t3/plants.csv',
    'not like for like: a price is not a cost')

# 4. Expected cost of the study's first plant, one figure for every machine place
c916 = float(one(read('machines_e20/results.csv'), 'case', 'first plant today, hydroxide')['expected'])
for k in groups:
    if k[1] == 'machine':
        add('4 expected first plant, one figure', k, c916, 'machines_e20/results.csv',
            'not like for like: counts failures and one generic site, against floors and if-it-works figures; closer for the expected columns')

# 5. Routes without a machine against their own present practice
duck = float(one(read('rock_sea_t3/checks.csv'), list(read('rock_sea_t3/checks.csv')[0])[0], 'Duck pilot')[list(read('rock_sea_t3/checks.csv')[0])[1]])
sea = read('rock_sea_t3/ratios.csv')
nowait = read('rock_sea_t3/no_waiting.csv')
for place in ('Norway', 'Oman'):
    k = ('norway' if place == 'Norway' else 'oman', 'research only')
    add('5 own practice: US sand pilot, %s designs' % place, k, duck, 'rock_sea_t3/checks.csv',
        'not like for like: another coast, a 5,000 t research pilot, mostly monitoring; design research only')
def sea_low(rows, design, place, wcol, ecol, floor_col=None):
    low = {}
    for r in rows:
        if r.get('situation', r['place']) == place and r['design'].startswith(design):
            s = 'mature' if r['maturity'] == 'mature' else 'first'
            low['works_' + s] = float(r[wcol])
            low['expected_' + s] = float(r[ecol])
            if floor_col:
                low['floor'] = float(r[floor_col])
    return low
k = ('norway', 'research only')
add('5x same, surf sand (breaks the nickel guideline)', k, duck, 'rock_sea_t3/ratios.csv',
    'not allowed: about 100 times the nickel guideline', sea_low(sea, 'dunite sand', 'Norway', 'if_it_works', 'expected', 'floor'))
for d, tag in (('fine rock', 'fine rock'), ('dunite sand', 'surf sand (breaks the nickel guideline)')):
    add('5y same, %s, waiting for dissolution not charged' % tag, k, duck, 'rock_sea_t3/no_waiting.csv',
        'not allowed by the study\'s accounting: tonnes counted before they are removed', sea_low(nowait, d, 'Norway', 'works', 'expected'))
pr = one(read('desert_t3/ratios.csv'), 'design', 'PRESENT PRACTICE')
tk = ('mount_keith_tailings', 'rock on land')
for col, tag in (('if_it_works', 'if it works'), ('expected', 'expected')):
    add('5 own practice: tailings as tilled today, %s' % tag, tk, float(pr[col]), 'desert_t3/ratios.csv',
        'same mine; present practice is itself modeled and the mine is idle')
for k in (('brazil', 'rock on land'), ('halifax', 'seawater route')):
    add('5 own practice: %s' % ('farmland rock as modeled' if k[0] == 'brazil' else 'outfall as operated'), k, groups[k]['c0'],
        'target3/situations.csv', 'same figure as reading 1')

# What current cost would a design need in order to pass (best figure / 0.03)
need = []
COMP = 'composite of elements from several notes'
for rc in ('machine', COMP, 'rock on land', 'seawater route', 'research only'):
    row = dict(reading='C current cost needed for a pass', situation='any place', route_class=rc, place='lowest design anywhere',
               current_cost_basis='lowest figure / 0.03', like_for_like='arithmetic only')
    for c in COLS:
        v = [gp['low'][c] for k, gp in groups.items() if k[1] == rc and c in gp['low']]
        row['lowest_' + c] = g(min(v)) if v else ''
        row['pass_' + c] = 'needs %d' % round(min(v) / 0.03) if v else ''
    need.append(row)
# The same place by place, for machines: how many times the as-designed cost there a pass would need
for rc in ('machine', COMP):
    row = dict(reading='C times the as-designed cost at the same place, smallest', situation='any place', route_class=rc,
               place='see pass columns', current_cost_basis='lowest (figure / 0.03 / C0) over places', like_for_like='arithmetic only')
    for c in COLS:
        t, k = min((gp['low'][c] / 0.03 / gp['c0'], k[0]) for k, gp in groups.items() if k[1] == rc and k[0] != 'tracy' and c in gp['low'])
        row['lowest_' + c] = g(groups[(k, rc)]['low'][c])
        row['pass_' + c] = '%.2g times, %s' % (t, k)
    need.append(row)
fields = ['reading', 'situation', 'place', 'route_class', 'current_cost_usd_per_net_t', 'current_cost_basis', 'target_3pct']
fields += [x for c in COLS for x in ('lowest_' + c, 'pass_' + c)] + ['like_for_like']
write('readings.csv', fields, OUT + need)

# Part B
machine = {k[0]: gp['c0'] for k, gp in groups.items() if k[1] == 'machine'}
for r in sit:
    if r['kind'] == 'machine':
        machine.setdefault(r['situation'], float(r['c0_middle']))
cmin, cmax = min(machine.values()), max(machine.values())
ctx = []
for it in read('context_items.csv', local=True):
    col, text = it['match'].split('=', 1)
    src = read(it['file'])
    if it['file'].endswith('ledger.csv'):
        src = [r for r in src if 'expected (E20)' in r['variant']]
    raw = one(src, col, text)[it['column']]
    if num(raw) is None:
        raise SystemExit('bad %s %r %s' % (it['label'], raw, one(src, col, text)))
    v = float(raw)
    here = machine.get(it['here_situation']) if it['here_situation'] else None
    ctx.append(dict(item=it['label'], storage_class=it['class'], origin=it['origin'], figure_kind=it['kind'], expected_usd_per_net_t=g(v),
                    machine_place_compared=it['here_place'], match=it['here_match'], machine_cost_there=g(here),
                    pct_of_machine_there='' if here is None else '%.1f' % (100 * v / here),
                    pct_of_dearest_machine_place='%.1f' % (100 * v / cmax), pct_of_cheapest_machine_place='%.1f' % (100 * v / cmin),
                    at_or_below_3pct_there='' if here is None else ('yes' if v <= 0.03 * here else 'no'),
                    at_or_below_3pct_of_dearest='yes' if v <= 0.03 * cmax else 'no', source=it['file']))
ctx.sort(key=lambda r: (r['storage_class'][0], float(r['expected_usd_per_net_t'])))
write('context.csv', list(ctx[0]), ctx)

print('machine places', cmin, cmax, '3% of dearest', 0.03 * cmax)
for r in OUT + need:
    print(r['reading'], '|', r['situation'], r['route_class'], '|', r.get('current_cost_usd_per_net_t'), r.get('target_3pct'), '|',
          ' '.join('%s=%s/%s' % (c[:1] + c[-1], r['lowest_' + c], r['pass_' + c]) for c in COLS))
for r in ctx:
    print(r['storage_class'], r['expected_usd_per_net_t'], r['pct_of_machine_there'], r['pct_of_dearest_machine_place'], r['pct_of_cheapest_machine_place'], r['item'][:60])
