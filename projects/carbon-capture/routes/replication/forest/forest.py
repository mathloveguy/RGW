#!/usr/bin/env python3
"""Blind rebuild: cost per net tonne of CO2 removed by natural / assisted forest
regrowth on cheap land. CLASS C STORAGE (decades, living forest), not durable removal.

Run: python3 forest.py            -> writes results.csv, ledger.csv, comparison.csv
     python3 forest.py --freeze   -> also (re)writes frozen.csv with the current time
Also writes comparison.csv (reconciliation, added after freezing).
Standard library only, deterministic. Sources are listed in sources.csv.
"""
import csv, math, os, random, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
R = 0.075          # capital / time charge used by the study [A: study convention]
YEARS = 30         # programme and crediting period
CO2_C = 44.0 / 12.0
ROOT = 0.25        # root:shoot; Williams et al. 2024 give 22-28 % extra [S]
LIFECYCLE = 0.02   # fencing, vehicles, patrols, as a share of gross [A]
LEVY = 0.23        # Verra issuance levy, US$ per credit [S]
DEV = 20.0         # US$/ha design and consent work, spent even if refused [A]

# Uptake shape over 30 years (relative), normalised to mean 1 [A]: slow start,
# faster middle, slowing after year 20 (Robinson et al. 2025: peak at 20-40 y
# globally, about 23 y in moist tropics [S])
_shape = [0.5, 0.7, 0.9] + [1.15] * 17 + [0.85] * 10
SHAPE = [s * YEARS / sum(_shape) for s in _shape]

def run(p, r=R):
    """One hectare enrolled. p: dict of inputs. Returns dict of PV and totals."""
    ag, soil = p['ag'], p['soil']
    gross_rate = CO2_C * (ag * (1 + ROOT) + soil)          # tCO2/ha/yr, 30-y mean
    net_factor = ((1 - p['leak']) * (1 - p['bau']) * (1 - p['albedo'])
                  * (1 - LIFECYCLE))
    alive, cum, prev_stock = 1.0, 0.0, 0.0
    pv_c = DEV * (1 + p['ovh'])
    tot_c = pv_c
    pv_t = 0.0
    if p.get('refused'):
        return dict(pv_c=pv_c, tot_c=tot_c, pv_t=0.0, end_t=0.0,
                    rate=gross_rate, nf=net_factor)
    for y in range(1, YEARS + 1):
        h = p['h']
        if p.get('collapse') and y >= p['collapse']:
            h = min(0.5, h + 0.10)
        d = (1 + r) ** -y
        cost = alive * (p['rent'] * (1 + p['prem']) + p['upkeep'] + p['mrv'])
        if y == 1:
            cost += p['est']
        cost *= 1 + p['ovh']
        cum += gross_rate * SHAPE[y - 1]
        alive *= 1 - h
        stock = cum * alive * net_factor
        dt = stock - prev_stock          # may be negative: reversal
        prev_stock = stock
        cost += LEVY * max(dt, 0.0)
        pv_c += cost * d
        tot_c += cost
        pv_t += dt * d
    return dict(pv_c=pv_c, tot_c=tot_c, pv_t=pv_t, end_t=prev_stock,
                rate=gross_rate, nf=net_factor)

def lev(o):
    """Levelised cost: PV cost / PV tonnes (headline)."""
    if o['pv_t'] <= 0 or o['end_t'] <= 0:
        return float('inf')
    return o['pv_c'] / o['pv_t']

def undis(o):
    """Total cash / tonnes still stored at year 30 (no time charge)."""
    return o['tot_c'] / o['end_t'] if o['end_t'] > 0 else float('inf')

def mixed(o):
    """PV cost / tonnes still stored at year 30, undiscounted."""
    return o['pv_c'] / o['end_t'] if o['end_t'] > 0 else float('inf')

def sig(x, n=3):
    if x == float('inf'):
        return 'no removal'
    if x == 0:
        return 0
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return int(v) if abs(v) >= 100 else v

# ---------------- deterministic cases ----------------
# Deployment A: degraded pasture near remaining forest, Brazilian Amazon frontier.
WORST = dict(ag=0.6, soil=0.0, rent=139, prem=0.6, est=1024, upkeep=45, mrv=15,
             ovh=0.45, leak=0.55, bau=0.40, albedo=0.15, h=0.08)
CENTRAL = dict(ag=1.7, soil=0.2, rent=90, prem=0.2, est=500, upkeep=20, mrv=6,
               ovh=0.20, leak=0.25, bau=0.12, albedo=0.03, h=0.015)
BEST = dict(ag=3.0, soil=0.415, rent=50, prem=0.0, est=190, upkeep=10, mrv=2,
            ovh=0.10, leak=0.05, bau=0.057, albedo=0.0, h=0.004)
# Deployment B (PAPER CASE): cheapest decile of humid-tropical land anywhere.
PAPER_BEST = dict(BEST, rent=39)
PAPER_CENTRAL = dict(CENTRAL, rent=40, ag=1.5, h=0.025)

# ---------------- expected cost (E20) ----------------
def tri(rng, lo, mode, hi):
    return rng.triangular(lo, hi, mode)

def draw_A(rng):
    p = dict(
        ag=tri(rng, 0.9, 1.7, 3.0),        # tC/ha/yr aboveground, 30-y mean
        soil=tri(rng, -0.1, 0.2, 0.415),
        rent=tri(rng, 50, 90, 140),
        prem=tri(rng, 0.0, 0.2, 0.6),
        est=tri(rng, 190, 500, 1024),
        upkeep=tri(rng, 10, 20, 45),
        mrv=tri(rng, 2, 6, 15),
        ovh=tri(rng, 0.10, 0.20, 0.45),
        leak=tri(rng, 0.05, 0.25, 0.55),
        bau=tri(rng, 0.05, 0.12, 0.35),
        albedo=tri(rng, 0.0, 0.03, 0.15),
        # log-normal hazard: median 1.5 %/y, 90 % range about 0.4-6 %
        h=min(0.3, 0.015 * math.exp(0.84 * rng.gauss(0, 1))),
    )
    p['collapse'] = rng.randint(3, 30) if rng.random() < 0.10 else 0
    p['refused'] = rng.random() < 0.10
    return p

def draw_B(rng):
    p = draw_A(rng)
    p['rent'] = tri(rng, 25, 40, 100)
    p['ag'] = tri(rng, 0.6, 1.5, 2.8)
    p['h'] = min(0.3, 0.025 * math.exp(0.84 * rng.gauss(0, 1)))
    p['collapse'] = rng.randint(3, 30) if rng.random() < 0.20 else 0
    p['refused'] = rng.random() < 0.20
    return p

def simulate(draw, n=200000, r=R, fn=None):
    rng = random.Random(20261231)
    crf = r / (1 - (1 + r) ** -YEARS)
    sc = st = su_c = su_t = 0.0
    cs, none = [], 0
    for _ in range(n):
        p = draw(rng)
        if fn:
            fn(p)
        o = run(p, r)
        sc += o['pv_c'] * crf
        st += o['pv_t'] * crf
        su_c += o['tot_c']
        su_t += o['end_t']
        c = lev(o)
        if c == float('inf'):
            none += 1
        cs.append(c)
    cs.sort()
    return dict(expected=sc / st, undiscounted=su_c / su_t,
                median=cs[n // 2], p10=cs[n // 10], p90=cs[9 * n // 10],
                none=none / n, le20=sum(c <= 20 for c in cs) / n,
                le50=sum(c <= 50 for c in cs) / n,
                le100=sum(c <= 100 for c in cs) / n,
                mean_t_per_ha_yr=su_t / n / YEARS)

def draw_R(rng):
    """Reconciliation case (added after freezing): cheapest modelled land as a
    Busch cost curve would select it (high growth near forest, low rent, light
    management). PAPER CASE: no documented site. All [A]."""
    p = draw_A(rng)
    p['rent'] = tri(rng, 25, 45, 100)
    p['ag'] = tri(rng, 1.2, 2.2, 3.2)
    p['est'] = tri(rng, 50, 200, 600)
    p['upkeep'] = tri(rng, 3, 10, 30)
    p['mrv'] = tri(rng, 1, 4, 10)
    p['ovh'] = tri(rng, 0.05, 0.15, 0.35)
    return p

def reconcile():
    s = simulate(draw_R)
    rows = [['headline', 'frozen_mine', 'other_estimate', 'reconciled', 'basis'],
      ['documented / stress case', 2270, 221, '220-2300',
       'median-site stress case vs a programme that fails to stop re-clearing'],
      ['central, documented land (Amazon pasture)', 47.8, 'none', 48, 'only this note prices observed land'],
      ['central, cheapest modelled land (paper)', 41.2, 8.85, '9-41', 'growth and annual costs differ'],
      ['best (paper floor)', 7.0, 3.85, '4-7', 'both stack favourable ends'],
      ['expected, documented land', 63.7, '87-193 (median modelled site)', 64, 'observed rent and measured growth'],
      ['expected, cheapest modelled land (PAPER CASE)', 64.5, '12.5 / 28', sig(s['expected']),
       'run draw_R: their land selection, my cost lines'],
      ['expected, same: p10 / p90', '40.5 / no removal', '7.3 / 23', '%s / %s' % (sig(s['p10']), sig(s['p90'])), 'draw_R'],
      ['expected, same: share at or below 20', 0.00091, '0.85 / 0.28', sig(s['le20']), 'draw_R'],
      ['supply at expected <= 20, documented, Mt/y', 0, 0, 0, 'no documented site in either'],
      ['supply at expected <= 20, paper case, Mt/y', 0, '41 / 7 (discounted tonnes)',
       '0' if s['expected'] > 20 else '7-41', 'turns on modelled land']]
    with open(os.path.join(HERE, 'ledger.csv'), 'a', newline='') as f:
        csv.writer(f, lineterminator='\n').writerow([
            'forest regrowth (class C, living forest)',
            'expected (E20), reconciled cheapest modelled land', 'model', 2025, '', '',
            sig(s['expected']), sig(s['p10']), 'C', '',
            'as above, with the land selection of a modelled cost curve',
            'PAPER CASE: modelled land, no documented site; growth, light management and low rent all assumed',
            'growth and cheap land', 'busch;robinson;nunes;vmd0054', 'A'])
    with open(os.path.join(HERE, 'comparison.csv'), 'w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(rows)
    print(rows)

def hold_100(p, extra_years=70):
    """Extra cost of keeping the year-30 stock to year 100 (rent + upkeep only,
    no further uptake counted), present value added to the levelised cost."""
    o = run(p)
    alive = (1 - p['h']) ** YEARS
    annual = alive * (p['rent'] * (1 + p['prem']) + p['upkeep'] + p['mrv']) * (1 + p['ovh'])
    pv = sum(annual * (1 + R) ** -(YEARS + k) for k in range(1, extra_years + 1))
    return (o['pv_c'] + pv) / o['pv_t']

def main():
    rows = []
    def add(metric, value, unit, note=''):
        rows.append([metric, value, unit, note])

    for name, p in [('A documented-worst', WORST), ('A central', CENTRAL),
                    ('A best-defensible', BEST),
                    ('B paper central', PAPER_CENTRAL),
                    ('B paper best', PAPER_BEST)]:
        o = run(p)
        add(name + ': levelised 7.5 %', sig(lev(o)), 'USD2025/net t')
        add(name + ': PV cost / tonnes stored at y30', sig(mixed(o)), 'USD/net t')
        add(name + ': cash / tonnes stored at y30', sig(undis(o)), 'USD/net t')
        add(name + ': levelised 5 %', sig(lev(run(p, 0.05))), 'USD/net t')
        add(name + ': gross uptake', sig(o['rate']), 'tCO2/ha/yr')
        add(name + ': net factor before reversal', sig(o['nf']), '-')
        add(name + ': net stored at y30 per enrolled ha', sig(o['end_t']), 'tCO2/ha')
    add('A central: with holding stock to year 100', sig(hold_100(CENTRAL)), 'USD/net t')

    sims = {}
    for name, d in [('A', draw_A), ('B paper', draw_B)]:
        s = simulate(d)
        sims[name] = s
        add(name + ' E20 expected (levelised 7.5 %)', sig(s['expected']), 'USD/net t')
        add(name + ' E20 cash / stored tonnes, no time charge', sig(s['undiscounted']), 'USD/net t')
        for k in ('median', 'p10', 'p90'):
            add(name + ' E20 ' + k, sig(s[k]), 'USD/net t')
        add(name + ' E20 share no net removal', sig(s['none']), 'fraction')
        for k, lab in (('le20', '20'), ('le50', '50'), ('le100', '100')):
            add(name + ' E20 share <= ' + lab, sig(s[k]), 'fraction')
        add(name + ' E20 mean net tonnes per enrolled ha per year',
            sig(s['mean_t_per_ha_yr']), 'tCO2/ha/yr')
    add('A E20 expected at 5 %', sig(simulate(draw_A, 40000, 0.05)['expected']), 'USD/net t')
    add('A E20 expected at 12.5 %', sig(simulate(draw_A, 40000, 0.125)['expected']), 'USD/net t')

    # one-at-a-time swings around central (which inputs matter)
    for k, lo, hi in [('rent', 50, 140), ('ag', 0.9, 3.0), ('h', 0.004, 0.06),
                      ('leak', 0.05, 0.55), ('est', 190, 1024), ('ovh', 0.10, 0.45),
                      ('bau', 0.05, 0.35), ('upkeep', 10, 45), ('mrv', 2, 15),
                      ('prem', 0.0, 0.6)]:
        a = lev(run(dict(CENTRAL, **{k: lo})))
        b = lev(run(dict(CENTRAL, **{k: hi})))
        add('swing ' + k, '%s to %s' % (sig(a), sig(b)), 'USD/net t', 'input %s..%s' % (lo, hi))

    # what would $20 need: rent at which central case reaches 20
    for label, base in (('central', CENTRAL), ('best', BEST)):
        lo, hi = -200.0, 500.0
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if lev(run(dict(base, rent=m))) < 20 else (lo, m)
        add('rent giving 20 USD/t, others ' + label, sig(lo), 'USD/ha/yr',
            'negative means unreachable even with free land')

    # Supply
    ha = 1.0e6
    s = sims['A']
    add('deployment A: enrolled area', 1.0, 'Mha')
    add('deployment A: expected net removal', sig(ha * s['mean_t_per_ha_yr'] / 1e6),
        'MtCO2/yr', 'average over 30 years')
    add('Busch 2024 natural regeneration below USD 20 (their costs, discounted t)',
        sig(12.0e3 / 30), 'MtCO2/yr', '12.0 Gt / 30 y; no overhead, leakage, MRV or loss')
    add('supply at expected cost <= 20, documented', 0 if s['expected'] > 20 else
        sig(ha * s['mean_t_per_ha_yr'] / 1e6), 'MtCO2/yr')

    add('tropical biophysical ceiling (215 Mha) at the deployment A rate, at its expected cost, not <= 20',
        sig(215e6 * s['mean_t_per_ha_yr'] / 1e6), 'MtCO2/yr', 'Williams 2024 area; arithmetic ceiling')
    add('realistically obtainable at deployment-A-like expected cost (about 60), judgment',
        '25-125', 'MtCO2/yr', '10-50 Mha enrolled [A]')
    with open(os.path.join(HERE, 'results.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['metric', 'value', 'unit', 'note'])
        w.writerows(rows)
    for r_ in rows:
        print(r_[0], '|', r_[1], r_[2])
    write_ledger(sims)
    reconcile()
    if '--freeze' in sys.argv:
        with open(os.path.join(HERE, 'frozen.csv'), 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['frozen_at', 'metric', 'value', 'unit', 'note'])
            now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
            w.writerows([[now] + r_ for r_ in rows])

def write_ledger(sims):
    cols = ('route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,'
            'net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,'
            'scale_mt_per_yr_at_that_cost,items_included,items_missing,'
            'binding_constraint,source_keys,tag').split(',')
    inc = ('land rent; consent premium; establishment; fire breaks and patrols; MRV; '
           'issuance levy; overhead; leakage; additionality; yearly loss hazard; albedo; '
           'life-cycle emissions; refused and collapsed programmes')
    miss = ('soil and root carbon not measured on the sites; no site documented; '
            'climate-change effect on growth and fire; value after year 30')
    out = []
    route = 'forest regrowth (class C, living forest)'
    def row(var, p, scale, lowest, net, extra_miss, tag='D'):
        o = run(p) if p else None
        gross = sig(o['pv_c'] / (o['pv_t'] / o['nf'])) if o and o['pv_t'] > 0 else ''
        out.append([route, var, 'model from published rates and costs', 2025, gross,
                    sig(o['nf']) if o else '', net, lowest, 'C', scale, inc,
                    extra_miss + miss, 'land rent and rate of regrowth; re-clearing',
                    'busch;btg;heinrich;nunes;bndes;vmd0054;williams;verra', tag])
    row('documented worst, Amazon pasture', WORST, '', '', sig(lev(run(WORST))), '')
    row('central, Amazon degraded pasture', CENTRAL, sig(sims['A']['mean_t_per_ha_yr']), '',
        sig(lev(run(CENTRAL))), '')
    row('best defensible (floor), Amazon pasture', BEST, '', sig(lev(run(BEST))),
        sig(lev(run(BEST))), 'FLOOR ONLY, assumes every input at its favourable end '
        '(western-Amazon growth on low-rent land, 0.4 %/y loss); no site documented; ')
    for key, var, lab in (('A', 'expected (E20), 1 Mha Amazon degraded pasture', ''),
                          ('B paper', 'expected (E20), cheapest-decile humid land',
                           'PAPER CASE: land rent is a model percentile; ')):
        s = sims[key]
        row(var, None, sig(s['mean_t_per_ha_yr']), sig(s['p10']), sig(s['expected']), lab)
    with open(os.path.join(HERE, 'ledger.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(cols)
        w.writerows(out)

if __name__ == '__main__':
    main()
