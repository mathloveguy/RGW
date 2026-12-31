#!/usr/bin/env python3
"""How much spare alkali can one works destroy with bought acid, sector by sector?

Writes bound.csv (every number in README.md) and sources.csv. Stdlib only, deterministic,
no network. Cost model: the functions of ../effluent_sites/effluent_sites.py (not edited).
Tags: S opened this session, N sibling note, D derived, A assumed, U unverified.
"t CO2-eq" = one mol CO2 per equivalent of alkali (uptake to bicarbonate, no losses).
"""
import csv
import importlib.util
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('es', os.path.join(HERE, '..', 'effluent_sites', 'effluent_sites.py'))
ES = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ES)

SEED, N, CRF = 20261231, 200_000, ES.CRF
T_PER_MEQ = ES.MCO2 * 1e6          # t CO2 per million equivalents, one to one
MODEL = 0.70 * 0.95                # site note's size unit: net t before losses per t CO2-eq
ROWS = []


def add(section, item, value, unit, tag, basis):
    ROWS.append((section, item, value, unit, tag, basis))
    return value


def r3(x):
    return float(f'{x:.3g}')


# ---------------------------------------------------------------- A. requirement
def draws(consent, shared_free=False):
    """paper soda-works-like site (site note chemistry, consent, costs); net per model unit"""
    ref = 1e6                                             # any size far above the stop rule
    meq = ref / (T_PER_MEQ * MODEL)
    old = ES.destroyed_eq, ES.CONSENT['rosignano']
    ES.destroyed_eq = lambda rng, site: meq
    ES.CONSENT['rosignano'] = consent
    rng = random.Random(SEED)
    out = []
    for _ in range(N):
        shared = rng.random()
        c = ES.site_costs(rng)
        state, net, _ = ES.site_draw(rng, 'rosignano', shared)
        protocol = ES.tri(rng, .3e6, 1e6, 3e6)
        out.append((c, state, net / ref, protocol))
    ES.destroyed_eq, ES.CONSENT['rosignano'] = old
    return out


def expected(dr, size):
    cost = net = 0.0
    for c, state, ratio, protocol in dr:
        t = ratio * size
        cost += ES.standalone_cost(c, state, t, protocol)
        if state not in ES.OUT:
            net += t
    return cost / net if net else float('inf')


def pooled_limit(dr, size):
    """many identical works: method, central team and registry account spread to nothing;
    each works keeps desk, permit, capital, site monitoring, site staff, per-tonne cost."""
    cost = net = 0.0
    for c, state, ratio, _ in dr:
        t = ratio * size
        cost += c['desk'] * CRF
        if state == 'stopped':
            continue
        cost += c['permit'] * CRF
        if state == 'refused':
            continue
        mult = c['cond_mrv'] if state == 'cond' else 1.0
        capex = c['capex'] * (1.5 if state == 'cond' else 1.0)
        fixed = c['mrv_site'] * mult + c['fte_site'] * ES.FTE
        cost += capex * (1 + ES.CLOSURE) * CRF + capex * .04 + fixed * (1 + c['ovh'])
        cost += (c['var'] + 1.0 * ES.EURUSD) * t          # [A] registry fee at about 1 Mt/y volume
        net += t
    return cost / net if net else float('inf')


def solve(fn, target):
    lo, hi = 6000.0, 2e7
    for _ in range(22):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if fn(mid) <= target else (mid, hi)
    return r3(hi)


today = draws((.03, .17))
clean = draws((1.0, 0.0))
REQ = {}
ACIDS = (('HCl_100', 36.46, 1.0), ('HCl_36', 36.46, .36), ('HCl_33', 36.46, .33),
         ('H2SO4_98', 49.04, .98), ('H2SO4_96', 49.04, .96))
for target in (20, 50, 100):
    for label, dr in (('today_consent_odds', today), ('consent_already_held', clean)):
        size = solve(lambda s: expected(dr, s), target)
        eq_t = r3(size / MODEL)
        key = f'usd{target}_{label}'
        REQ[(target, label)] = eq_t
        add('requirement', key + '_model_size', size, 't/y (net before losses, uptake 0.7)', 'D on N,A', 'site-note paper works')
        add('requirement', key + '_alkali', eq_t, 't CO2-eq/y (to bicarbonate)', 'D', 'model size / 0.665')
        add('requirement', key + '_alkali_to_carbonate', r3(eq_t / 2), 't CO2/y (to carbonate)', 'D', 'half')
        add('requirement', key + '_million_eq', r3(eq_t / T_PER_MEQ), 'million eq/y', 'D', '')
        for name, eqw, frac in ACIDS:
            add('requirement', f'{key}_{name}', r3(eq_t / T_PER_MEQ * eqw / frac), 't/y of solution', 'D', 'equivalent weight / strength')
for label, dr in (('today_consent_odds', today), ('consent_already_held', clean)):
    add('check', f'expected_at_700000_model_size_{label}', r3(expected(dr, 7e5)), 'USD/net t', 'D',
        'site note / expected what_if gives 17.8 at today odds')
    for target in (20, 50):
        add('check', f'net_after_losses_at_usd{target}_{label}',
            r3(REQ[(target, label)] * sum(d[2] for d in dr if d[1] not in ES.OUT) * MODEL /
               sum(1 for d in dr if d[1] not in ES.OUT)), 'net t/y per works that proceeds', 'D', '')

# ---------------------------------------------------------------- B. sector bounds
# (key, works, output text, million eq/y upper bound, tag, basis, what is done today)
NAOH, CAO, NA2O = 40.0, 28.04, 30.99


def keq(kg_per_t, eqw):
    return kg_per_t / eqw                                   # thousand eq per t product


SECTORS = [
 ('alumina, all bought caustic (chemical ceiling)', 'Alunorte, Brazil', '6.3 Mt/y capacity [S]',
  6.3 * keq(83.16, NAOH) * 1000, 'D on S', '83.16 kg NaOH/t (Lanjigarh) x 6.3 Mt, all destroyed by acid',
  'most leaves in red mud solids; effluent water acid-neutralized'),
 ('soda ash (ammonia-soda)', 'Shandong Haihua, China', '3.0 Mt/y capacity [S]; its process [U]',
  3.0 * keq(80, CAO) * 1000, 'D on S,N', '80 kg CaO/t (top of manual range, includes undissolved lime) x 3.0 Mt',
  'Rheinberg: discharged without acid; Rosignano: HCl; Lukavac: flue gas ordered'),
 ('textile dyeing cluster, one common operator', 'Keqiao, China', 'over 170 million m3/y [S]',
  170e6 * 2 * 1.04 / 49.04 * 1000 / 1e6, 'D on S,A', 'twice the 1.04 kg H2SO4/m3 of one Turkish plant',
  'not found; acid, flue gas, biology and ferrous coagulant all used in the sector'),
 ('propylene oxide, chlorohydrin', 'Dow Stade, Germany', '590 kt/y [S, 2004]',
  0.59 * 0.20 * 2 / 58.08 * 1e6, 'D on S,A', '20 % excess base on 2 eq per mol PO',
  'brine recycle or discharge; excess lime often recovered [U]'),
 ('kraft pulp', 'Suzano Ribas do Rio Pardo, Brazil', '2.55 Mt/y [S]',
  2.55 * keq(30, NAOH) * 1000, 'D on S,A', '30 kg/t make-up caustic lost, all destroyed by acid',
  'recovered; acid and alkaline filtrates mixed; own sulfuric acid'),
 ('carbide-acetylene PVC, process water only', 'Xinjiang Zhongtai', '2.2 Mt/y PVC [U]',
  2.2 * 10 * 44, 'D on U,A', '10 m3/t of saturated lime water (44 eq/m3) sent to acid',
  'water recycled; slag to cement and other uses'),
 ('chlor-alkali', 'a large complex', '3 Mt/y NaOH [A]',
  3 * keq(10, NAOH) * 1000, 'D on A', '1 % of output lost to effluent', 'small; on-site HCl'),
 ('coal-ash sluice and pond water', 'a very large power station', '100 million m3/y [A]',
  100 * 5.0, 'D on A', '5 eq/m3', 'settled; acid or CO2 where pH is high'),
 ('aluminium finishing', 'a large extrusion and anodizing works', '20 kt/y NaOH [A]',
  20 * 1000 / NAOH, 'D on A', 'all etch caustic destroyed', 'mixed with own anodizing acid'),
 ('petroleum refining and ethylene spent caustic', 'a 3 Mt/y ethylene complex', '3 Mt/y [A]',
  3 * keq(5, NAOH) * 1000, 'D on A', '5 kg NaOH/t', 'wet-air oxidation, then acid or effluent plant'),
 ('tungsten, vanadium, chromium and other alkaline leaching', 'a large works', '15 kt/y spare NaOH [A]',
  15 * 1000 / NAOH, 'D on A', 'spare caustic all destroyed', 'recovery or acid'),
 ('food and beverage cleaning', 'a very large dairy or brewery', '10 kt/y NaOH [A]',
  10 * 1000 / NAOH, 'D on A', 'all cleaning caustic destroyed', 'acid, CO2 or mixing with acid cleaner'),
 ('steel slag leachate', 'Gwangyang, Korea', '23 Mt/y steel [U]',
  23 * 0.15 * 1.0 * 45, 'D on U,A', '15 % slag, 1 m3 water/t slag, saturated lime', 'reused for quenching; some acid'),
 ('gold and uranium alkaline circuits', 'a very large mill', '100 million m3/y [A]',
  100 * 1.0, 'D on A', '1 eq/m3 free alkali', 'recycled; detox uses SO2 or peroxide'),
 ('seawater magnesia', 'a 0.3 Mt/y MgO works', '0.3 Mt/y [A]',
  0.3 * 400 * 1.0, 'D on A', '400 m3 seawater/t at 1 eq/m3', 'discharged to sea, mostly without acid [U]'),
 ('cement and lime kiln dust leachate', 'a very large works', '1 million m3/y [A]',
  1 * 45.0, 'D on A', 'saturated lime', 'dust returned to kiln; CO2 or acid'),
 ('lime softening and desalination', 'any', 'sludge is carbonate, brine is not alkaline',
  0.0, 'D', 'no free hydroxide to spare', 'CO2 recarbonation'),
]
BOUND = {}
for key, works, out, meq, tag, basis, today_fate in SECTORS:
    t = r3(meq * T_PER_MEQ)
    BOUND[key] = t
    add('sector', key, t, 't CO2-eq/y upper bound', tag, f'{works}; {out}; {basis}; today: {today_fate}')
    for target in (20, 50, 100):
        add('sector_share', f'{key}: share of USD{target} requirement', r3(t / REQ[(target, "today_consent_odds")]),
            'ratio', 'D', 'today consent odds')
    add('sector_share', f'{key}: share of USD20 requirement, consent held', r3(t / REQ[(20, "consent_already_held")]), 'ratio', 'D', '')

# narrower readings used in the text
for item, meq, tag, basis in (
    ('soda ash 3.0 Mt at typical 20 kg CaO/t', 3.0 * keq(20, CAO) * 1000, 'D on S,N', 'manual typical value'),
    ('soda ash 3.0 Mt at Rosignano acid rate', 3.0 * (ES.ROS_M36 + ES.ROS_M33) / (ES.ROS_SODA_T / 1e6), 'D on N', 'all soda-unit acid per t'),
    ('Rosignano documented acid', ES.ROS_M36 + ES.ROS_M33, 'D from N', '2017 table, site note'),
    ('Alunorte effluent, high reading (site note)', ES.ALU_FLOW[1] * 8760 / 1e6 * 15, 'D on N,A', '15 eq/m3'),
    ('soda ash 3.0 Mt, dissolved hydroxide, low (9 kg OH/t)', 3.0 * keq(9, 17.01) * 1000, 'D on S', 'manual Table 3-4'),
    ('soda ash 3.0 Mt, dissolved hydroxide, high (30 kg OH/t)', 3.0 * keq(30, 17.01) * 1000, 'D on S', 'manual Table 3-4'),
    ('Alunorte at Aughinish effluent soda rate, as Na2CO3', 6.3 * ES.AUG_SODA_T / 53.0 / 1.9, 'D on S,N', '1.9 Mt/y Aughinish alumina [N]'),
    ('Alunorte at Aughinish effluent soda rate, as NaOH', 6.3 * ES.AUG_SODA_T / 40.0 / 1.9, 'D on S,N', ''),
    ('Alunorte at 53 kg caustic per t (Utkal)', 6.3 * keq(53, NAOH) * 1000, 'D on U', 'search summary'),
    ('Alunorte at 110 kg caustic per t (top of an industry range)', 6.3 * keq(110, NAOH) * 1000, 'D on S,U', 'trade article, unnamed estimates'),
    ('Keqiao from the same plant CO2 dose, 0.44 kg/m3', 170e6 * 0.44 / 44.01 * 1000 / 1e6, 'D on S,A', 'CO2 that does the same neutralizing'),
    ('Keqiao at one Turkish dose', 170e6 * 1.04 / 49.04 * 1000 / 1e6, 'D on S,A', '1.04 kg H2SO4/m3'),
    ('propylene oxide at 10 % excess', 0.59 * 0.10 * 2 / 58.08 * 1e6, 'D on S,U', ''),
    ('Cranston textile works, acid no longer bought since the 1990s', 2.66e6 * 453.59 / 49.04 / 1e6, 'D from U', '2.66 million lb H2SO4'),
):
    add('reading', item, r3(meq * T_PER_MEQ), 't CO2-eq/y', tag, basis)

# alumina soda balance and the carbide solid
add('reading', 'Lanjigarh Na2O leaving in red mud, per t alumina at 1.2 t mud/t', r3(1.2 * 0.0457 * 1000 * NAOH / NA2O), 'kg NaOH-eq/t', 'D on S,A', 'Na2O 4.57 % [S]; mud rate assumed')
lan = add('reading', 'Lanjigarh alumina output implied by its water figures, 2024-25', r3((6643.19 + 2102.28) * 365 / 1.62), 't/y', 'D from S', '(process + drinking water per day) x 365 / 1.62 m3/t')
add('reading', 'Lanjigarh red mud rate, 2024-25', r3(2926414 / lan), 't/t alumina', 'D from S', '2,926,414 t dry mud')
add('reading', 'Lanjigarh soda in red mud at that rate', r3(2926414 / lan * 0.0457 * 1000 * NAOH / NA2O), 'kg NaOH-eq/t', 'D from S', 'exceeds the 74.57 kg bought: solids take essentially all of it')
add('reading', 'caustic per t at which Alunorte alone would meet USD20, today odds', r3(REQ[(20, 'today_consent_odds')] / T_PER_MEQ / 6.3 * NAOH / 1000), 'kg NaOH/t', 'D', '')
add('reading', 'Keqiao bound as caustic per t of cloth (4 m3 per 100 m, 0.25 kg/m)', r3(2 * 1.04 / 49.04 * 1000 * 160 * NAOH / 1000), 'kg NaOH/t', 'D on S,A', 'water use 3-5 t per 100 m [S]; cloth weight [A]')
add('reading', 'Lanjigarh caustic bought, low year', 74.57, 'kg/t', 'S', 'Form V 2024-25')
add('reading', 'Lanjigarh caustic bought, high year', 83.16, 'kg/t', 'S', 'Form V 2023-24')
add('reading', 'Keqiao alkali dose if it alone met USD50, today odds', r3(REQ[(50, "today_consent_odds")] / T_PER_MEQ / 170), 'eq/m3', 'D', '')
add('reading', 'Keqiao alkali dose if it alone met USD20, today odds', r3(REQ[(20, "today_consent_odds")] / T_PER_MEQ / 170), 'eq/m3', 'D', '')
add('reading', 'one Turkish dose as equivalents', r3(1.04 / 49.04 * 1000), 'eq/m3', 'D from S', '')
add('reading', 'carbide slag as solid lime, not acid-destroyed (2.2 Mt PVC x 2.1 t x 90 %)', r3(2.2e6 * 2.1 * .9 / 74.09 * 2 * 44.01), 't CO2-eq/y', 'D on U,A', 'a different route: nothing to leave out')

# ---------------------------------------------------------------- unit chain, mean factors over sites that proceed
def chain():
    rng = random.Random(SEED)
    eta = carb = cal = 0.0
    for _ in range(N):
        h = rng.uniform(.75, 1.0)
        carb += h + (1 - h) * .41
        eta += ES.tri(rng, .5, .70, .8)
        v = rng.random()
        cal += .15 if v < .10 else .6 if v < .45 else 1.0
    return eta / N, carb / N, cal / N


eta, carb, cal = chain()
leak = 1 - .15 * (1 - ES.LEAK_FACTOR)
run = 1.0
for name, f in (('mol CO2 taken up per equivalent', eta), ('carbonate share counts 41 %', carb), ('calcium carbonate at the outfall', cal),
                ('5 % chance of no extra uptake', .95), ('spared acid that needs limestone', leak), ('own emissions and storage buffer', .95)):
    run *= f
    add('chain', name, r3(f), 'factor', 'N,A', 'site note, mean')
    add('chain', 'running product after: ' + name, r3(run), 'net per t CO2-eq', 'D', 'gross uptake after the first two' if name.startswith('carb') else '')
FULL = run
PART = (.03 + .17 * .4) / .20
add('chain', 'part of the acid left out, mean over full and conditional grants', r3(PART), 'factor', 'N,A', '3 % full, 17 % at 20-60 %')
for label, dr in (('today_consent_odds', today), ('consent_already_held', clean)):
    eq = REQ[(20, label)]
    add('chain', f'usd20_{label}: gross uptake, full grant', r3(eq * eta * carb), 't/y', 'D', '')
    add('chain', f'usd20_{label}: net, full grant', r3(eq * FULL), 'net t/y', 'D', 'site note thresholds.csv gives 374,000 and 123,000 from mean inputs')
    add('chain', f'expected cost if all Rosignano soda-unit acid (48,400) went to the outfall, {label}', r3(expected(dr, (ES.ROS_M36 + ES.ROS_M33) * T_PER_MEQ * MODEL)), 'USD/net t', 'D on N,A', '')
add('chain', 'usd20_today: expected net, all outcomes', r3(REQ[(20, 'today_consent_odds')] * FULL * PART * .20), 'net t/y', 'D', '20 % chance of any consent')
add('chain', '700,000 net-equivalent in CO2-eq', r3(7e5 / MODEL), 't CO2-eq/y', 'D', '')

# ---------------------------------------------------------------- C. pooled programmes
for label, dr in (('today_consent_odds', today), ('consent_already_held', clean)):
    for target in (20, 50):
        low = [(dict(c, permit=.5e6, capex=1e6, mrv1=3e5, fte1=.5, mrv_site=1e5, fte_site=.2, ovh=.10, var=.2), st, q, p) for c, st, q, p in dr]
        for nm, fn in (('alone', expected), ('unlimited pool', pooled_limit)):
            add('sensitivity', f'USD{target}, lowest per-site costs, {nm}, {label}', r3(solve(lambda x: fn(low, x), target) / MODEL), 't CO2-eq/y per works', 'D on N,A', 'settled best-case site costs')
        s = solve(lambda x: pooled_limit(dr, x), target)
        add('pool', f'smallest works that passes USD{target} in an unlimited pool, {label}', r3(s / MODEL), 't CO2-eq/y per works', 'D on N,A', 'shared costs set to zero')
        add('pool', f'same as million eq, USD{target}, {label}', r3(s / MODEL / T_PER_MEQ), 'million eq/y', 'D', '')
        add('pool', f'textile effluent per works for USD{target}, {label}, at 21.2 eq/m3', r3(s / MODEL / T_PER_MEQ / (1.04 / 49.04 * 1000) * 1e6 / 365), 'm3/day', 'D on S,A', '')
for d in (10_000, 50_000):
    meq = d * 365 * 1.04 / 49.04 * 1000 / 1e6
    for label, dr in (('today_consent_odds', today), ('consent_already_held', clean)):
        add('pool', f'unlimited pool of {d} m3/day textile plants, {label}', r3(pooled_limit(dr, meq * T_PER_MEQ * MODEL)), 'USD/net t', 'D on A', 'best possible sharing')
    add('pool', f'alkali of one {d} m3/day textile plant', r3(meq * T_PER_MEQ), 't CO2-eq/y', 'D on S,A', '')
# per-works yearly fixed cost at central inputs, consent granted
m = lambda a, b, c: (a + b + c) / 3
capex, permit, desk = m(1e6, 3e6, 6e6), m(.5e6, 2e6, 5e6), m(1e5, 2e5, 4e5)
per = (desk + permit) * CRF + capex * ((1 + ES.CLOSURE) * CRF + .04) + (m(1e5, 2e5, 4e5) + m(.2, .5, 1.5) * ES.FTE) * 1.2
add('pool', 'fixed cost that stays with each works, central', r3(per), 'USD/y', 'D on N,A', 'desk, permit, capital, site monitoring, site staff')
shared = m(.3e6, 1e6, 3e6) * CRF + (m(2e5, 3.5e5, 6e5) + m(.5, 1, 2) * ES.FTE) * 1.2
add('pool', 'fixed cost a programme shares, central', r3(shared), 'USD/y', 'D on N,A', 'method, central monitoring team')

# figures quoted from opened sources or sibling notes
for item, v, unit, tag, basis in (
    ('Rheinberg distiller waste volume', 8.7, 'm3/t soda ash', 'S', 'UBA 2001, Table 2'),
    ('Rheinberg outfall pH, low', 9.5, 'pH', 'S', 'UBA 2001'), ('Rheinberg outfall pH, high', 11.3, 'pH', 'S', 'UBA 2001'),
    ('Sanyou company total, 2018', 3.4, 'Mt/y', 'S', 'two sites: 2.3 near Tangshan, 1.1 in Qinghai'),
    ('largest single works used (Haihua)', 3.0, 'Mt/y', 'S', 'industry table'),
    ('red mud Na2O at Lanjigarh', 4.57, '%', 'S', 'Form V 2024-25'),
    ('Keqiao daily capacity', 820000, 't/day', 'S', 'China News 2026'),
    ('three-site pool, site note', 622, 'USD/net t', 'N', 'effluent_sites'),
    ('Rosignano alone, site note', 497, 'USD/net t', 'N', 'effluent_sites'),
):
    add('quoted', item, v, unit, tag, basis)

SOURCES = [
 ('lanjigarh_formv', 'https://d1rbiogke1jwo5.cloudfront.net/wp-content/uploads/2025/10/Environment-Statement-2024-25.pdf', 'scanned Form V, pages 2-4 and 7 viewed: caustic 83.16 and 74.57 kg/t, raw materials list no acid, zero discharge, red mud Na2O 4.57 %; re-opened by checker: also water per tonne and red mud tonnage', 'opened'),
 ('sanyou_split', 'https://www.xueqiu.com/7593174194/286755185', 'investor post: Sanyou 2.3 Mt/y at headquarters and 1.1 Mt/y in Qinghai, ammonia-soda process', 'opened (checker)'),
 ('sanyou_audit_2024', 'https://static.cninfo.com.cn/finalpage/2025-04-16/1223098367.PDF', 'audit report: 1.1 Mt/y soda ash project belongs to the group, Qinghai subsidiary', 'opened (checker)'),
 ('haihua_refit', 'https://m.gelonghui.com/live/2315549', 'plan for a 1 Mt/y combined-soda unit that saves 1.8 Mt/y limestone; no waste-liquor figure', 'opened (checker)'),
 ('caustic_range', 'https://www.alcircle.com/news/caustic-soda-plant-setup-in-india-how-aluminium-growth-is-reshaping-demand-costs-and-opportunities-121382', 'unnamed industry estimates: 70-110 kg caustic per t alumina, Odisha bauxite', 'opened (checker)'),
 ('utkal_caustic', 'Hindalco Utkal Alumina, 2024-25', 'search summary: 52.96 kg per t', 'search snippet only'),
 ('uba_soda_2001', 'https://www.umweltbundesamt.de/system/files/medien/publikation/long/3233.pdf', 'sec. 2.3 and Table 2: Rheinberg distiller waste discharged directly, pH 9.5-11.3, about 8.7 m3/t; Bernburg and Stassfurt settle then release', 'opened'),
 ('keqiao_news', 'https://www.chinanews.com.cn/sh/2026/03-06/10582351.shtml', 'Keqiao dyeing wastewater system 820,000 t/day, over 170 Mt/y; no pH or acid figure', 'opened'),
 ('fidan_textile', 'https://dergipark.org.tr/tr/download/article-file/947993', 'Table 1: one Turkish textile plant, 2018: 1.04 kg H2SO4 or 0.44 kg CO2 per m3; plant 700,000 m3/y', 'opened'),
 ('chyxx_soda', 'https://www.chyxx.com/industry/201906/750121.html', '2018 soda ash capacities (Sanyou 3.4 Mt, Haihua 3.0 Mt); process per works not stated', 'opened'),
 ('hydro_alunorte', 'https://www.hydro.com/en/global/about-hydro/hydro-worldwide/americas/brazil/barcarena/alunorte/', 'nominal capacity 6.3 Mt/y', 'opened'),
 ('andritz_suzano', 'https://www.andritz.com/newsroom-en/pulp-paper/2025-11-18-suzano-group', '2.55 Mt/y; mill makes its own sulfuric acid', 'opened'),
 ('dow_stade', 'https://www.chemeurope.com/en/news/37965/dow-adjusts-its-nameplate-propylene-oxide-production-capability-in-germany.html', 'Stade 590 kt/y PO (2004); company uses chlorohydrin technology', 'opened'),
 ('patent_soda_loss', 'https://patents.google.com/patent/US4486393', 'no per-tonne soda loss found on the page', 'opened'),
 ('keqiao_eia_file', 'https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web3001/site/attach/0/ab1f389f2a6644128526becf623c466d.pdf', 'search summary only: a Keqiao project filing; not opened', 'search snippet only'),
 ('madej_2023', 'https://pure.tudelft.nl/ws/portalfiles/portal/154513636/J_of_Chemical_Tech_Biotech_2023_Madej_Eco_efficiency_improvements_in_the_propylene_to_epichlorohydrin_process.pdf', 'fetched; text not extracted, nothing used', 'opened (not used)'),
 ('eu_textile_bat', 'https://eur-lex.europa.eu/eli/dec_impl/2022/2508/oj/eng', 'page came back empty', 'could_not_open'),
 ('ccr_pvc', 'https://ccr.com.cn/c/2018-11-07/644439.shtml', 'host name did not resolve; 2.2 Mt/y rests on a search summary', 'could_not_open'),
 ('zhongtai_snippet', 'https://faxiangongchang.com/en/reports/xinjiang-huaxueyuanliaohehuaxuezhipinzhizaoye', 'search summary: PVC capacities', 'search snippet only'),
 ('carbide_slag_snippet', 'https://patents.google.com/patent/CN106967192B', 'search summary: about 2.1 t carbide slag per t PVC', 'search snippet only'),
 ('cranston', 'https://www.mass.gov/doc/cranston-print-works-chemical-substitution-case-study/download', 'search summary: 2.66 million lb/y sulfuric acid replaced by CO2', 'search snippet only'),
 ('gwangyang', 'https://gem.wiki/POSCO_Gwangyang_steel_plant', 'search summary: 23 Mt/y', 'search snippet only'),
 ('po_excess', 'https://de.slideshare.net/JayakumarRavikumar/propylene-oxide-unit', 'search summary: about 10 % excess lime', 'search snippet only'),
 ('soda_ash_manual', 'https://environmentclearance.nic.in/writereaddata/Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf', 'Table 3-4: 7-20-80 kg CaO and 9-30 kg OH per t soda ash, before treatment', 'opened (checker)'),
 ('thomas_2026', 'https://doi.org/10.1021/acs.estlett.6c00081', 'not tried again; refused earlier in the study', 'could_not_open'),
]


def write(name, header, rows):
    with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


write('bound.csv', ['section', 'item', 'value', 'unit', 'tag', 'basis'], ROWS)
write('sources.csv', ['key', 'url', 'what_was_read', 'date_opened', 'status'],
      [(k, u, w, '2026-12-31', s) for k, u, w, s in SOURCES])
if __name__ == '__main__':
    for row in ROWS:
        if row[0] != 'sector_share' and not any(x in row[1] for x in ('_HCl_1', '_H2SO4_96', '_HCl_36')):
            print(row[0], '|', row[1], '|', row[2], row[3])
