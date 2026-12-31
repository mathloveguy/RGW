#!/usr/bin/env python3
"""Acid-neutralised alkaline effluent: documented streams and expected (E20) cost.

Stdlib only, deterministic (seed 20261231). Money in 2025 USD, tonnes = NET t CO2.
Tags: S read in an opened source, N taken from a sibling note, D derived, A assumed,
U unverified. Cost functions are copied from ../replication/effluent/replication.py
(CHECK cases); that folder is not edited.
"""
import csv
import math
import os
import random

SEED, N = 20261231, 200_000
HERE = os.path.dirname(os.path.abspath(__file__))

CRF = 0.075          # [S] conventions
EURUSD = 1.13        # [A] as in the settled model
FTE = 120000.0       # [A] as in the settled model
CLOSURE = 0.10       # [A] as in the settled model
MCO2 = 44.01e-6      # t CO2 per equivalent at 1 mol/eq
M_H2SO4_EQ = 49.04   # g per equivalent
M_HCL_EQ = 36.46
# [S] puro.earth/fees tiers as copied in the settled model
PURO = [(2000,10),(5000,8),(10000,7.75),(20000,7.5),(30000,7),(40000,6.66),(50000,6.33),(60000,6),
        (70000,5.5),(80000,5),(90000,4.5),(100000,4),(125000,3.5),(150000,3.25),(175000,3),(200000,2.75),
        (250000,2.5),(300000,2.25),(350000,2.2),(400000,2.1),(450000,2),(500000,1.75),(600000,1.5),
        (700000,1.35),(800000,1.2),(900000,1.05),(1000000,0.9),(2000000,0.75),(3000000,0.7),
        (4000000,0.66),(5000000,0.61),(6000000,0.57),(7000000,0.53),(8000000,0.48),(9000000,0.44),(1e12,0.40)]

# Rosignano 2017 [S decree PDF p.113]
ROS_M36 = 110219.5 * 0.36 / M_HCL_EQ   # million eq
ROS_M33 = 1279.9 * 0.33 / M_HCL_EQ
# Alunorte [S]: treated water m3/h 2017 (UFCG report gives both 2,327 and 2,937.5);
# aluminium in untreated samples, mg/L (SGW Table 4); pH 10.7 (SGW Table 3)
ALU_FLOW = (2327.2, 2937.5)
ALU_AL = (54.7, 77.0)
ALU_PH = 10.7
ALU_EQ_MODE = ALU_AL[0] / 26.98 + 10 ** (ALU_PH - 14) * 1000 + 1.0  # eq/m3; 1.0 carbonate etc [A]
AUG_ACID_KT = (5.0, 14.0, 19.7)   # [U] kt H2SO4/yr; 19.7 is a search summary, never opened
AUG_SODA_T, AUG_SODA_MGL, AUG_VOL = 15338.185, 3248, 4646808  # [S] treated effluent 2018, t/yr, mg/L, m3
AUG_EQ = (100.0, 250.0, 380.0)    # [A] million eq/yr; soda load above is 289 as Na2CO3, 383 as NaOH
SODA_ASH_CAO = (7.0, 20.0, 80.0)  # [S] kg CaO alkalinity per t soda ash in distiller waste (Indian EIA manual)
ROS_SODA_T = 684085.0             # [S] Rosignano soda ash, t/yr


def tri(rng, lo, mode, hi):
    return rng.triangular(lo, hi, mode)


def puro_fee(s):
    """(fixed USD/yr, USD/t)"""
    if s <= 1000:
        return (1400 + 12000) * EURUSD, 0.0
    return 1400 * EURUSD, next(f for u, f in PURO if s <= u) * EURUSD


# ------------------------------------------------------------- unknowns, per site
SITES = ('rosignano', 'aughinish', 'alunorte')

# consent to stop neutralising: (P clean grant, P grant with costly conditions); rest refused [A]
AUTHOR = {'rosignano': (0.05, 0.15), 'aughinish': (0.02, 0.08), 'alunorte': (0.02, 0.08)}  # first version
CONSENT = {'rosignano': (0.03, 0.17), 'aughinish': (0.01, 0.09), 'alunorte': (0.01, 0.09)}  # after the check
LEFT_OUT = (0.2, 0.6)      # [A] share of the acid left out under costly conditions; first version 0.4-0.8
EARLY = 0.75               # [A] share of refusals already plain from a pre-application answer
MIN_NET = 5000.0           # chosen: stop after titration if the measured load is worth less than this, t/yr
STAGED = True              # False = first version (all studies and method work paid before the answer)
OLD_LOAD = False           # True = first version's load weights
# probability the spared acid is a by-product that then has to go to limestone [A]
LEAK = {'rosignano': 0.15, 'aughinish': 0.10, 'alunorte': 0.10}
LEAK_FACTOR = 0.41   # [N] settled note: net factor if the spared acid needs limestone


def destroyed_eq(rng, site):
    """million equivalents of alkalinity now destroyed by acid each year"""
    if site == 'rosignano':
        u = rng.random()
        if not OLD_LOAD:                          # [A], informed by the soda-ash class figure [S]
            return rng.uniform(400, 700) if u < 0.70 else rng.uniform(150, 400) if u < 0.95 else ROS_M33
        if u < 0.55:
            return rng.uniform(500, 700)          # [N] after sludge acid
        if u < 0.80:
            return rng.uniform(ROS_M33, 500)      # [A] in between
        return ROS_M33                            # [D from S] only the 33 % acid
    if site == 'aughinish':
        if OLD_LOAD:
            return tri(rng, *AUG_ACID_KT) * 1000 / M_H2SO4_EQ   # kt acid -> million eq
        return tri(rng, *AUG_EQ)
    flow = rng.uniform(*ALU_FLOW) * 8760 / 1e6   # million m3/yr
    return flow * tri(rng, 2.5, ALU_EQ_MODE, 15.0)


def site_draw(rng, site, shared_u):
    """one possible world for one site: consent state and net tonnes if the works goes ahead"""
    u = shared_u if rng.random() < 0.5 else rng.random()   # consent partly correlated [A]
    p_clean, p_cond = CONSENT[site]
    state = 'clean' if u < p_clean else 'cond' if u < p_clean + p_cond else 'refused'
    # state quantile order: low u = granted, so a common lenient draw helps all sites
    eq = destroyed_eq(rng, site)
    if site == 'rosignano':
        hyd = rng.uniform(0.75, 1.0)
    else:
        hyd = rng.uniform(0.50, 0.95)
    chem = hyd + (1 - hyd) * 0.41                       # [N] carbonate gives 41 %
    eta = tri(rng, 0.4, 0.65, 0.8) if site == 'alunorte' else tri(rng, 0.5, 0.70, 0.8)
    v = rng.random()
    if site == 'rosignano':                             # calcium-rich liquor
        loss = 0.15 if v < 0.10 else 0.6 if v < 0.45 else 1.0
    else:
        loss = 0.6 if v < 0.15 else 1.0
    if rng.random() < 0.05:                             # [A] no additional uptake at all
        loss = 0.0
    leak = LEAK_FACTOR if rng.random() < LEAK[site] else 1.0
    dosed_left = rng.uniform(*LEFT_OUT) if state == 'cond' else 1.0  # share of acid allowed to be left out
    net = eq * 1e6 * MCO2 * chem * eta * loss * leak * 0.95 * dosed_left
    known = eq * 1e6 * MCO2 * chem * 0.70 * 0.95      # what a year of titration would show
    if STAGED:
        early = rng.random() < EARLY
        if known < MIN_NET or (state == 'refused' and early):
            state = 'stopped'                          # only the desk stage is spent
    return state, net, eq


OUT = ('refused', 'stopped')


def low_costs(c):
    """settled best-case per-site inputs, for a sensitivity run"""
    c.update(permit=0.5e6, capex=1e6, mrv1=3e5, fte1=0.5, mrv_site=1e5, fte_site=0.2, ovh=0.10, var=0.2)
    return c


def site_costs(rng):
    """per-site cost inputs [N central/best/worst of the settled CHECK cases, spread A]"""
    return {
        'desk': tri(rng, 1.0e5, 2.0e5, 4.0e5) if STAGED else 0.0,   # titration year, first talk [N, spread A]
        'permit': tri(rng, 0.5e6, 2e6, 5e6),
        'capex': tri(rng, 1e6, 3e6, 6e6),
        'mrv1': tri(rng, 3.0e5, 5.5e5, 1.0e6),     # USD/yr at 100 kt, stand-alone
        'fte1': tri(rng, 0.5, 1.5, 4.0),
        'mrv_site': tri(rng, 1.0e5, 2.0e5, 4.0e5), # per site inside a pooled programme [A]
        'fte_site': tri(rng, 0.2, 0.5, 1.5),
        'ovh': tri(rng, 0.10, 0.20, 0.30),
        'var': tri(rng, 0.2, 1.0, 3.0),
        'cond_mrv': tri(rng, 1.2, 1.5, 2.5),
    }


LOW_SITE = False


def standalone_cost(c, state, net, protocol, registry=True, small=False):
    """yearly cost of one site. Stopped: desk stage only. Refused after a full application: desk and
    permit stage. Method work is paid only once consent is granted (first version: before the answer)."""
    if state == 'stopped':
        return c['desk'] * CRF
    if state == 'refused' and STAGED:
        return (c['desk'] + c['permit']) * CRF
    sunk = (c['desk'] + c['permit'] + protocol) * CRF
    if state == 'refused':
        return sunk
    mult = c['cond_mrv'] if state == 'cond' else 1.0
    mrv = c['mrv1'] * (max(net, 5000.0) / 1e5) ** math.log10(1.0 / 0.55) * mult
    capex = c['capex'] * (1.5 if state == 'cond' else 1.0)
    fte = c['fte1'] * FTE
    fixed = sunk + capex * (1 + CLOSURE) * CRF + capex * 0.04 + mrv + fte + c['ovh'] * (mrv + fte)
    rf, rv = puro_fee(net) if registry else (0.0, 0.0)
    return fixed + rf + (c['var'] + rv) * net


def pooled_cost(cs, worlds, central, registry=True):
    """shared: method and protocol, central MRV team (model code, data, travelling sampling,
    verifier contract), one registry account and volume tier. Not shared: sensors, permit and
    ecology studies, site hydrodynamic model (inside mrv_site), site operator time."""
    granted = [(c, w) for c, w in zip(cs, worlds) if w[0] not in OUT]
    total = sum((c['desk'] + (0.0 if w[0] == 'stopped' else c['permit'])) * CRF for c, w in zip(cs, worlds))
    if granted or not STAGED:
        total += central['protocol'] * CRF
    net = sum(w[1] for _, w in granted)
    if not granted:
        return total, 0.0
    fixed_c = central['mrv'] + central['fte'] * FTE
    total += fixed_c * (1 + central['ovh'])
    for c, w in granted:
        mult = c['cond_mrv'] if w[0] == 'cond' else 1.0
        capex = c['capex'] * (1.5 if w[0] == 'cond' else 1.0)
        site_fixed = c['mrv_site'] * mult + c['fte_site'] * FTE
        total += capex * (1 + CLOSURE) * CRF + capex * 0.04 + site_fixed * (1 + c['ovh']) + c['var'] * w[1]
    if registry:
        rf, rv = puro_fee(net)
        total += rf + rv * net
    if STAGED:      # the programme may run the granted sites separately if that is cheaper
        alone = sum(standalone_cost(c, w[0], w[1], central['protocol'], registry) for c, w in zip(cs, worlds))
        total = min(total, alone - (len(granted) - 1) * central['protocol'] * CRF)
    return total, net


# ------------------------------------------------------------- statistics
def sig(x, n=3):
    if x is None or x != x or x == float('inf'):
        return 'no removal'
    if x == 0:
        return '0'
    return f'{float(f"{x:.{n}g}"):.10g}'


def stats(costs, nets):
    sc, sn = sum(costs), sum(nets)
    per = sorted(c / t if t > 0 else float('inf') for c, t in zip(costs, nets))
    n = len(per)
    q = lambda p: per[int(p * (n - 1))]
    share = lambda lim: sum(1 for v in per if v <= lim) / n
    return {
        'expected_usd_per_net_t': sig(sc / sn) if sn > 0 else 'no net removal',
        'median': sig(q(0.5)), 'p10': sig(q(0.1)), 'p90': sig(q(0.9)),
        'share_no_removal': sig(sum(1 for t in nets if t <= 0) / n),
        'share_le_20': sig(share(20)), 'share_le_50': sig(share(50)), 'share_le_100': sig(share(100)),
        'expected_net_t_per_yr': sig(sn / n),
        'net_t_per_yr_if_any': sig(sn / max(1, sum(1 for t in nets if t > 0))),
        'expected_cost_usd_per_yr': sig(sc / n),
    }


def simulate(registry=True, consent_override=None, leak_override=None):
    saved = dict(CONSENT), dict(LEAK)
    if consent_override is not None:
        for k in CONSENT:
            CONSENT[k] = consent_override[k] if isinstance(consent_override, dict) else consent_override
    if leak_override is not None:
        for k in LEAK:
            LEAK[k] = leak_override
    rng = random.Random(SEED)
    keys = list(SITES) + ['pool_all', 'rosignano_if_it_proceeds', 'pool_if_any_proceeds']
    acc = {k: ([], []) for k in keys}
    for _ in range(N):
        shared = rng.random()
        cs = [site_costs(rng) for _ in SITES]
        if LOW_SITE:
            cs = [low_costs(c) for c in cs]
        worlds = [site_draw(rng, s, shared) for s in SITES]
        protocol = tri(rng, 0.3e6, 1.0e6, 3.0e6)   # method, protocol and model development [A]
        central = {'protocol': protocol, 'mrv': tri(rng, 2.0e5, 3.5e5, 6.0e5),
                   'fte': tri(rng, 0.5, 1.0, 2.0), 'ovh': tri(rng, 0.10, 0.20, 0.30)}
        for s, c, w in zip(SITES, cs, worlds):
            net = w[1] if w[0] not in OUT else 0.0
            acc[s][0].append(standalone_cost(c, w[0], w[1], protocol, registry))
            acc[s][1].append(net)
        pc, pn = pooled_cost(cs, worlds, central, registry)
        acc['pool_all'][0].append(pc)
        acc['pool_all'][1].append(pn)
        if worlds[0][0] not in OUT:
            acc['rosignano_if_it_proceeds'][0].append(acc['rosignano'][0][-1])
            acc['rosignano_if_it_proceeds'][1].append(acc['rosignano'][1][-1])
        if any(w[0] not in OUT for w in worlds):
            acc['pool_if_any_proceeds'][0].append(pc)
            acc['pool_if_any_proceeds'][1].append(pn)
    CONSENT.update(saved[0])
    LEAK.update(saved[1])
    return {k: stats(*v) for k, v in acc.items()}


def consent_free():
    """Rosignano keeps its permit band (5.5-9.5 [S]) and only moves the dosing set point up,
    so a share U(0, 0.10) of the acid is left out [A; the present mean outfall pH was not found].
    No discharge application; a small monitoring programme and the registry still have to be paid."""
    rng = random.Random(SEED)
    costs, nets = [], []
    for _ in range(N):
        _, net, _ = site_draw(rng, 'rosignano', rng.random())
        c = site_costs(rng)
        # undo the consent share; keep the physics
        net_full = net
        f = rng.uniform(0.0, 0.10)
        n = net_full * f
        mrv = tri(rng, 0.05e6, 0.15e6, 0.3e6)
        rf, rv = puro_fee(n)
        costs.append(mrv * (1 + c['ovh']) + rf + (c['var'] + rv) * n + tri(rng, 0, 2e5, 5e5) * CRF)
        nets.append(n)
    return stats(costs, nets)


def paper_site(net_if_granted, granted_only, shared_fixed=True):
    """PAPER CASE: one soda-works-like site of a given size, central inputs, consent weights of
    Rosignano. Returns USD/net t (ratio of expectations)."""
    mean = lambda a, b, c: (a + b + c) / 3
    c = {'desk': mean(1e5, 2e5, 4e5), 'permit': mean(0.5e6, 2e6, 5e6), 'capex': mean(1e6, 3e6, 6e6), 'mrv1': mean(3e5, 5.5e5, 1e6),
         'fte1': mean(.5, 1.5, 4), 'ovh': 0.2, 'var': mean(.2, 1, 3), 'cond_mrv': mean(1.2, 1.5, 2.5)}
    protocol = mean(0.3e6, 1e6, 3e6)
    p_clean, p_cond = CONSENT['rosignano']
    if granted_only:
        return standalone_cost(c, 'clean', net_if_granted, protocol) / net_if_granted
    part, no = sum(LEFT_OUT) / 2, 1 - p_clean - p_cond
    cost = (p_clean * standalone_cost(c, 'clean', net_if_granted, protocol)
            + p_cond * standalone_cost(c, 'cond', part * net_if_granted, protocol)
            + no * (1 - EARLY) * standalone_cost(c, 'refused', 0, protocol)
            + no * EARLY * standalone_cost(c, 'stopped', 0, protocol))
    return cost / (p_clean * net_if_granted + p_cond * part * net_if_granted)


def size_for(target, granted_only):
    s = 1000
    while s <= 5_000_000:
        if paper_site(s, granted_only) <= target:
            return s
        s += 1000
    return None


def floor_cost(s):
    """best-case inputs of the settled CHECK model (consent granted, Puro fee); lower bound"""
    mrv = 3.0e5 * (s / 1e5) ** math.log10(5.0 / 3.0)
    capex, permit, fte = 1.0e6, 5.0e5, 0.5 * FTE
    rf, rv = puro_fee(s)
    fixed = capex * (1 + CLOSURE) * CRF + permit * CRF + capex * 0.03 + mrv + fte + 0.10 * (mrv + fte) + rf
    return fixed / s + 0.2 + rv


def seawater_alk(ph, dic=2.2, bt=0.42):
    """eq/m3 at fixed carbon, 20 C seawater constants rounded [A]; no Mg(OH)2 or CaCO3"""
    h, k1, k2, kb, kw = 10 ** -ph, 10 ** -5.86, 10 ** -8.98, 10 ** -8.62, 10 ** -13.3
    d = h * h + k1 * h + k1 * k2
    return dic * (k1 * h + 2 * k1 * k2) / d + bt * kb / (kb + h) + (kw / h - h) * 1000


def spared(old, new, load, flow=8000 * 8760 / 1e6):
    """share of the acid no longer needed; flow million m3/yr, 6,000-9,000 m3/h in the decree [S]"""
    base, dose = seawater_alk(8.1), load / flow
    room = lambda ph: seawater_alk(ph) - base
    return min(1.0, (room(new) - room(old)) / (dose - room(old)))


def derived():
    out = []
    add = lambda k, v, u, t: out.append((k, v, u, t))
    best_net = lambda meq: meq * 1e6 * MCO2 * 0.80 * 0.98      # t/yr, settled best uptake
    for name, meq in (('rosignano_700meq', 700), ('rosignano_all_acid_in_table', ROS_M36 + ROS_M33), ('aughinish_19.7kt_acid', 19700 / M_H2SO4_EQ),
                      ('alunorte_15eq_m3', ALU_FLOW[1] * 8760 / 1e6 * 15.0)):
        s = best_net(meq)
        add(f'floor_net_t_{name}', sig(s), 't/yr', 'D on A')
        add(f'floor_cost_{name}', sig(floor_cost(s)), 'USD/net t', 'D on A')
    all_s = sum(best_net(m) for m in (700, 19700 / M_H2SO4_EQ, ALU_FLOW[1] * 8760 / 1e6 * 15.0))
    add('sum_of_three_highest_readings', sig(all_s), 't/yr', 'D on A,U')
    add('floor_cost_if_that_sum_were_one_site', sig(floor_cost(all_s)), 'USD/net t', 'D on A (paper case)')
    # the same three readings as three sites sharing one programme, every input at its best
    central = 2.0e5 + 0.5 * FTE
    per_site = 1.0e6 * ((1 + CLOSURE) * CRF + 0.03) + 5.0e5 * CRF + (1.0e5 + 0.2 * FTE) * 1.10
    rf, rv = puro_fee(all_s)
    total = central * 1.10 + 3.0e5 * CRF + 3 * per_site + rf + (rv + 0.2) * all_s
    add('floor_cost_pooled_three_sites', sig(total / all_s), 'USD/net t', 'D on A')
    # Rosignano HCl supply, 2017 [S decree]: by-product of chloromethanes vs made from Cl2 and H2
    byp, syn_clm, cl2_syn = 30092, 4530, 41023
    syn = syn_clm + cl2_syn * 2 * 36.46 / 70.90
    add('rosignano_hcl_byproduct', sig(byp / 1000), 'kt HCl/yr', 'S')
    add('rosignano_hcl_made_on_purpose', sig(syn / 1000), 'kt HCl/yr', 'D from S')
    add('rosignano_on_purpose_share', sig(syn / (syn + byp)), 'share', 'D from S')
    add('rosignano_acid_in_soda_unit_table', sig((ROS_M36 + ROS_M33) * 36.46 / 1000), 'kt HCl/yr', 'D from S')
    ros_eq = [0.70 * 550, 0.25 * 275, 0.05 * ROS_M33]
    add('rosignano_mean_destroyed', sig(sum(ros_eq)), 'million eq/yr', 'D on A')
    alu_mean = sum(ALU_FLOW) / 2 * 8760 / 1e6 * (2.5 + ALU_EQ_MODE + 15.0) / 3
    add('alunorte_mean_destroyed', sig(alu_mean), 'million eq/yr', 'D on S,A')
    k = MCO2 * 1e6 * 0.70 * 0.95
    add('rosignano_all_soda_unit_acid', sig(ROS_M36 + ROS_M33), 'million eq/yr', 'D from S')
    add('rosignano_all_soda_unit_acid_net', sig((ROS_M36 + ROS_M33) * k), 'net t/yr', 'D from S,A')
    add('rosignano_all_soda_unit_acid_one_to_one', sig((ROS_M36 + ROS_M33) * MCO2 * 1e6), 't CO2/yr', 'D from S')
    for n, v in zip(('low', 'typical', 'high'), SODA_ASH_CAO):
        add(f'rosignano_from_class_figure_{n}', sig(v * 1000 / 28.04 * ROS_SODA_T / 1e6), 'million eq/yr', 'D from S')
    for n, m in (('Na2CO3', 53.0), ('NaOH', 40.0)):
        q = AUG_SODA_T / m
        add(f'aughinish_soda_load_as_{n}', sig(q), 'million eq/yr', 'D from S')
        add(f'aughinish_acid_equal_to_soda_as_{n}', sig(q * M_H2SO4_EQ / 1000), 'kt H2SO4/yr', 'D from S')
        add(f'aughinish_net_if_soda_as_{n}', sig(q * k), 'net t/yr', 'D from S,A')
    # share of the acid a higher outfall limit would spare: seawater CO2 system, no solids [A]
    for lim in (9.8, 10.0):
        for load in (300, 600):
            add(f'share_spared_if_limit_9.5_becomes_{lim}_load_{load}', sig(spared(9.5, lim, load), 2), 'share', 'D on A')
    # world ceiling: order of magnitude, two sectors, never supply
    for n, v in zip(('low', 'typical', 'high'), SODA_ASH_CAO):
        add(f'world_ceiling_soda_ash_{n}', sig(52.0e6 * v * 1000 / 28.04 / 1e6 * k / 1e6, 2), 'Mt CO2/yr', 'D from S,A')
    aug = AUG_SODA_T / 53.0 / 1.9                       # million eq per Mt alumina; 1.9 Mt/yr [N]
    add('world_ceiling_alumina_at_aughinish_rate', sig(150 * aug * k / 1e6, 2), 'Mt CO2/yr', 'D from S,N,A')
    add('world_ceiling_alumina_all_residue_liquor', sig(150 * 1.23 * 327 * k / 1e6, 2), 'Mt CO2/yr', 'D from S,N,A')
    return out


SOURCES = [
 ('mite_dm38', 'https://va.mite.gov.it/File/Documento/574322', 'permit decree and technical opinion: soda-unit reagent table 2017, chloromethane and electrolysis HCl tables, outfall flows, sludge attack with HCl', 'opened'),
 ('mite_ph', 'https://va.mite.gov.it/File/Documento/679794', 'operator study of outfall pH: HCl dosing 33 %, limits 5.5-9.5, alkaline streams', 'opened'),
 ('mite_2007a', 'https://va.mite.gov.it/File/Documento/267036', '2007 non-technical summary; no acid split', 'opened'),
 ('mite_2007b', 'https://va.mite.gov.it/File/Documento/267084', '2007 process report; no acid split', 'opened'),
 ('mite_564614', 'https://va.mite.gov.it/File/Documento/564614', 'permit update; no acid tonnage used', 'opened (searched)'),
 ('mite_630653', 'https://va.mite.gov.it/File/Documento/630653', '2022 report; lists HCl as raw material, no tonnage', 'opened (searched)'),
 ('mite_633575', 'https://va.mite.gov.it/File/Documento/633575', 'same', 'opened (searched)'),
 ('mite_277496', 'https://va.mite.gov.it/File/Documento/277496', '404 (also 277497, 277498)', 'could_not_open'),
 ('aughinish_eiar', 'https://www.pleanala.ie/publicaccess/EIAR-NIS/312146/EIAR/EIAR%20Main%20Text/EIAR%20(All%20Chapters).pdf', 'sulphuric acid neutralisation, sludge recycle, 1250 m3/h limit, PIC water pH < 11.5; no acid tonnage', 'opened'),
 ('epa_ie', 'https://epawebapp.epa.ie/ and https://leap.epa.ie/', 'refused (403) earlier in this study; search results pointing there were not fetched', 'could_not_open'),
 ('ufcg_alunorte', 'https://hydro.com/globalassets/07-media/brasil-situation/documents/ufcg_auditoria_hydro-relatorio_assinado_en.pdf', 'sulphuric acid neutralisation pH 8-14 to 7.5-8; treated water 2017 flow; rainfall 2650 mm', 'opened'),
 ('sgw_alunorte', 'https://www.hydro.com/globalassets/07-media/brasil-situation/documents/pj1333c5330_-sgw-environmental-review-report-updated-april-14.pdf', 'Table 3 pH 10.7 untreated; Table 4 aluminium 54.7 and 77 mg/L; water balance', 'opened'),
 ('task_force', 'https://apublica.org/wp-content/uploads/2018/08/10.-internal-task-force-report.compressed.pdf', 'treatment area diagram with H2SO4 dosing; pH 6-9 limit', 'opened'),
 ('ufpa_alunorte', 'https://repositorio.ufpa.br/bitstream/2011/11016/1/Dissertacao_AvaliacaoTratamentoEfluentes.pdf', 'untreated effluent sample pH 12.1', 'opened'),
 ('ufpa_14326', 'https://www.repositorio.ufpa.br/bitstream/2011/14326/1/Dissertacao_Reducaocustosaumento.pdf', 'opened; unrelated packaging plant', 'opened'),
 ('hydro_capacity', 'https://www.hydro.com/en/global/media/news/2020/new-water-treatment-system-starts-operations-in-alunorte/', 'capacity 14,500 m3/h; no chemistry', 'opened'),
 ('hydro_drp_old', 'https://drp.hydro.com/ and https://old.hydro.com/', 'host names did not resolve', 'could_not_open'),
 ('xunta_res', 'https://ficheiros-web.xunta.gal/medio-ambiente/litoral/concesions/2026/CNC10-24-27-0001-resolucion-emisario-ALCOA.pdf', 'San Ciprian outfall 1086 m, max 500 m3/h; no acid', 'opened'),
 ('xunta_2017', 'https://www.xunta.gal/dog/Publicados/2017/20170420/AnuncioG0422-040417-0008_es.html', 'temporary higher flow and fluoride limits; no acid', 'opened'),
 ('boe_search', 'https://www.boe.es/buscar/pdf/2026/BOE-A-2026-17287-consolidado.pdf', 'Cantabria environmental law, not about the works', 'opened'),
 ('solvay_emas', 'https://www.solvay.com/', 'Torrelavega environmental statements: NOT fetched, the site refused an automated request earlier in this study; a person can open them', 'not attempted'),
 ('nlwkn_nienburg', 'https://www.nlwkn.niedersachsen.de/download/175068/2._Aenderungsbescheid.pdf', 'unrelated industrial park', 'opened'),
 ('mithapur_search', 'https://www.tatachemicals.com/', 'search results only; no acid dosing mentioned', 'search snippet only'),
 ('gramercy_news', 'https://lailluminator.com/2025/11/25/refinery-discharge-river/', 'search summary only: high-pH discharges to the Mississippi', 'search snippet only'),
 ('tateho', 'https://www.city.kitakyushu.lg.jp/files/000165542.pdf', 'seawater magnesium hydroxide works discharging to sea; search summary; no acid', 'search snippet only'),
 ('premier_periclase', 'https://engineersireland.ie/Engineers-Journal/Mechanical/sintermagnesia-production-for-the-manufacturing-industry', 'search summary: spent seawater to Irish Sea; no acid', 'search snippet only'),
 ('it_art101', 'https://brocardi.it/codice-dell-ambiente/parte-terza/sezione-ii/titolo-iii/capo-iii/art101.html', 'D.Lgs. 152/2006 art. 101(5): limits may not be met by diluting with water drawn only for that; search summary', 'search snippet only'),
 ('epa_acid', 'https://www.epa.gov/system/files/documents/2023-03/Sulfuric%20Acid%20Supply%20Chain%20Profile.pdf', 'direct water treatment < 1 % of US sulfuric acid use; this is the water sector, not works neutralising their own effluent', 'opened'),
 ('acid_supply', 'https://news.metal.com/newscontent/103653178/', 'search summary: smelter acid is involuntary, sulfur burning is not', 'search snippet only'),
 ('puro', 'https://puro.earth/fees', 'fee tiers as copied in ../replication/effluent', 'not re-opened'),
 ('aughinish_aa', 'https://www.pleanala.ie/publicaccess/EIAR-NIS/312146/Planning/Planning%20Documents/Reports%20in%20Support%20of%20the%20Appropriate%20Assessment%20Process.pdf', 'PDF p.318 streams at pH 11-13; p.319 treated effluent 2018: 4,646,808 m3, soda 3,248 mg/L and 15,338 t, limit pH 6-9; p.101 and 108 volumes and soda 2014-2020; basis of soda not stated', 'opened'),
 ('ebb_macoma', 'https://doi.org/10.3389/fenve.2025.1641277', 'US permit WA0991051 allows seawater below pH 9.8 into a mixing zone; pilot', 'opened'),
 ('csprt_2018', 'https://www.ecologie.gouv.fr/sites/default/files/5_CR_CSPRT_20180213_approuv_membres_avis.pdf', 'Gardanne: six-year exemption at pH 12.4 against 9.5 in the rules; CO2 chosen, 700 kg/h', 'opened'),
 ('lukavac_2024', 'https://fmoit.gov.ba/wp-content/uploads/dokumenti/DOZVOLA-SSL-09.04.-NAJNOVIJA-FINAL.docx', 'soda works overflow about 400 m3/h at pH 11.5, limit 6.5-9; permit requires neutralising with flue gas', 'opened'),
 ('soda_ash_manual', 'https://environmentclearance.nic.in/writereaddata/Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf', 'Table 3-4: distiller waste alkalinity 7-20-80 kg CaO per t soda ash', 'opened'),
 ('usgs_mcs_2026', 'https://pubs.usgs.gov/periodicals/mcs2026/', 'world synthetic soda ash 52 Mt, alumina 150 Mt (2025)', 'opened (two chapters)'),
 ('thomas_2026', 'https://doi.org/10.1021/acs.estlett.6c00081', 'abstract only: 11-32 Mt CO2/yr potential of alkaline industrial wastewater; full text refused', 'abstract only'),
 ('cranston', 'https://www.mass.gov/', 'about 1,200 t/yr sulfuric acid, ended; page refused', 'search snippet only'),
 ('drogheda', 'premier periclase press report, 1999', 'about 190,000 m3/day at pH about 11 sent to sea without acid; page refused', 'search snippet only'),
 ('halifax', 'https://www.planetarytech.com/halifax-project-update/', 'search summary: alkalinity trial under an existing permit', 'search snippet only'),
]


# ------------------------------------------------------------- tables
STREAM_HEAD = ['plant', 'country', 'receiving_water', 'acid', 'acid_t_per_yr', 'acid_tag',
               'alkalinity_destroyed_million_eq', 'form_of_base', 'net_t_co2_per_yr', 'net_tag',
               'ph_band', 'acid_origin', 'stopper', 'status', 'sources']


def streams():
    k = MCO2 * 1e6 * 0.70 * 0.95  # t per million eq, hydroxide
    alu_eq = [f * 8760 / 1e6 * e for f, e in ((ALU_FLOW[0], 2.5), (sum(ALU_FLOW) / 2, ALU_EQ_MODE),
                                              (ALU_FLOW[1], 15.0))]
    aug_eq = [a * 1000 / M_H2SO4_EQ for a in AUG_ACID_KT]
    return [
        ('Solvay Rosignano soda works', 'Italy', 'Mediterranean via open channel', 'HCl',
         '110219.5 t of 36 % + 1279.9 t of 33 % (2017, soda unit)', 'S',
         f'{ROS_M33:.1f} to 700 (all acid {ROS_M36 + ROS_M33:.0f})', 'excess lime (hydroxide)',
         f'{sig(ROS_M33 * k)} to {sig(700 * k)}', 'D on S,A', '5.5-9.5 (3 h mean) [S]',
         'site makes by-product and on-purpose HCl [S]', 'calcium rich; CaCO3 at outfall; pH band',
         'documented acid; share going to the outfall inferred', 'mite_dm38; mite_ph'),
        ('Aughinish alumina', 'Ireland', 'Shannon estuary', 'H2SO4', 'about 5000-19700', 'U',
         f'{aug_eq[0]:.0f}-{aug_eq[2]:.0f} from acid [U]; soda load {AUG_SODA_T / 53:.0f} as Na2CO3, {AUG_SODA_T / 40:.0f} as NaOH (upper readings)', 'hydroxide, aluminate, carbonate; streams at pH 11-13 [S]',
         f'{sig(AUG_EQ[0] * k)} to {sig(AUG_EQ[2] * k)}', 'D on S,A', '6-9 [S]',
         'not found', 'acid also precipitates aluminium [S]; 1250 m3/h flow limit [S]',
         'practice, flow and soda load documented; acid tonnage not', 'aughinish_eiar; aughinish_aa'),
        ('Hydro Alunorte alumina', 'Brazil', 'Para river (tidal), Amazon estuary', 'H2SO4',
         f'load implies about {sig(alu_eq[1] * M_H2SO4_EQ / 1000, 2)} kt', 'D',
         f'{alu_eq[0]:.0f}-{alu_eq[2]:.0f} (central {alu_eq[1]:.0f})',
         'aluminate, hydroxide, carbonate; raw pH 8-14, typically 10.7-12 [S]',
         f'{sig(alu_eq[0] * k)} to {sig(alu_eq[2] * k)} (central {sig(alu_eq[1] * k)})', 'D on S,A',
         '5-9 national rule, 6-9 cited for the works; treated to 7.5-8 [S]', 'not found', 'aluminium 55-77 mg/L in untreated water [S]',
         'practice, flow and composition documented; acid tonnage not found', 'ufcg_alunorte; sgw_alunorte; ufpa_alunorte'),
        ('Alteo Gardanne alumina', 'France', 'Mediterranean, deep canyon', 'CO2 since about 2019', 'none', 'S',
         '218-283', 'caustic, aluminate, carbonate', '0 (not additional)', 'N', 'below 9.5 expected [S]',
         'not applicable', 'already neutralised with CO2', 'excluded', 'gardanne notes'),
        ('Alcoa San Ciprian alumina', 'Spain', 'Ria / sea by 1086 m outfall, max 500 m3/h [S]', 'unknown', '', 'U',
         '', 'alumina effluent', '', '', 'not read', '', '', 'no acid figure found', 'xunta_res; xunta_2017'),
        ('Solvay Torrelavega soda works', 'Spain', 'Saja-Besaya estuary', 'unknown', '', 'U',
         '', 'distiller liquor', '', '', 'not read', '', 'operator statements not opened (site had refused)',
         'no acid figure read', 'boe_search'),
        ('Atalco Gramercy alumina', 'United States', 'Mississippi River', 'unknown', '', 'U',
         '', 'red mud lake water', '', '', 'exceedances reported [U]', '', 'river; enforcement case',
         'no acid figure found', 'gramercy_news'),
        ('Tata Mithapur and other Indian soda works', 'India', 'Arabian Sea', 'none shown', '', 'U',
         '', 'distiller liquor', '', '', 'not read', '', '', 'no acid dosing found', 'mithapur_search'),
        ('Sisecam Soda Lukavac', 'Bosnia and Herzegovina', 'river', 'none now', 'none', 'S',
         '', 'distiller liquor, about 400 m3/h at pH 11.5', '0 (no acid to leave out)', 'S', '6.5-9 [S]', '',
         'permit orders neutralising with flue gas', 'excluded', 'lukavac_2024'),
        ('Premier Periclase Drogheda (closed)', 'Ireland', 'Irish Sea', 'none', 'none', 'U',
         '', 'spent seawater, pH about 11', '0 (already discharged alkaline)', 'U', 'not read', '',
         'nothing to add', 'excluded', 'drogheda'),
        ('Cranston Print Works', 'United States', 'river', 'H2SO4', 'about 1200 (ended)', 'U',
         f'{1200 / M_H2SO4_EQ:.0f}', 'textile caustic', sig(1200 / M_H2SO4_EQ * k), 'D on U', 'not read', '',
         'river; ended', 'excluded', 'cranston'),
    ]


def write(name, head, rows):
    with open(os.path.join(HERE, name), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)


def main():
    write('sites.csv', STREAM_HEAD, streams())
    write('derived.csv', ['key', 'value', 'unit', 'tag'], derived())
    write('sources.csv', ['key', 'url', 'what_was_read', 'date_opened', 'status'],
          [(k, u, w, '2026-12-31', st) for k, u, w, st in SOURCES])
    runs = [
        ('base', simulate()),
        ('base, no registry fee', simulate(registry=False)),
        ('consent certain (not E20: shows what consent is worth)', simulate(consent_override=(1.0, 0.0))),
        ('lenient consent 0.3 clean, 0.4 costly, 0.3 refused', simulate(consent_override=(0.3, 0.4))),
        ('harsh consent 0, 0.05', simulate(consent_override=(0.0, 0.05))),
        ('no acid leakage', simulate(leak_override=0.0)),
        ('acid always leaks to limestone', simulate(leak_override=1.0)),
    ]
    global LOW_SITE, STAGED, OLD_LOAD, LEFT_OUT, MIN_NET
    runs.append(("first author's consent weights 5/15/80 and 2/8/90, same staging", simulate(consent_override=AUTHOR)))
    MIN_NET = 10000.0
    runs.append(('stop below 10,000 t instead of 5,000', simulate()))
    MIN_NET = 5000.0
    LEFT_OUT = (0.4, 0.8)
    runs.append(('40-80 % of the acid left out under conditions', simulate()))
    STAGED, OLD_LOAD = False, True
    runs.append(('first version of this note (no staging, its weights and loads)', simulate(consent_override=AUTHOR)))
    STAGED, OLD_LOAD, LEFT_OUT = True, False, (0.2, 0.6)
    LOW_SITE = True
    runs.append(('low per-site costs (settled best-case costs), same unknowns', simulate()))
    runs.append(('low per-site costs, consent certain (not E20)', simulate(consent_override=(1.0, 0.0))))
    LOW_SITE = False
    runs.append(('consent-free set-point move, Rosignano', {'rosignano': consent_free()}))
    cols = list(runs[0][1]['rosignano'].keys())
    write('expected.csv', ['scenario', 'deployment'] + cols,
          [[n, k] + [v[c] for c in cols] for n, res in runs for k, v in res.items()])

    th = []
    for size in (5000, 15000, 30000, 50000, 100000, 200000, 500000):
        th.append(['paper site size', size, sig(paper_site(size, True)), sig(paper_site(size, False))])
    for t in (20, 50):
        th.append([f'size for USD {t}', '', size_for(t, True) or 'never', size_for(t, False) or 'never'])
    write('thresholds.csv', ['item', 'net_t_per_yr_if_granted', 'consent_granted', 'expected_with_consent_weights'], th)

    base = runs[0][1]
    led_head = ['route', 'variant', 'evidence_class', 'basis_year', 'gross_cost_usd_per_t', 'net_factor',
                'net_cost_usd_per_net_t', 'lowest_credible_usd_per_net_t', 'durability_class',
                'scale_mt_per_yr_at_that_cost', 'items_included', 'items_missing', 'binding_constraint',
                'source_keys', 'tag']
    miss = ('acid tonnage opened for one site only (Rosignano); no titrated load; no measured uptake; '
            'no works found permitted to stop neutralising; no registry method for leaving acid out; acid saving not credited; lowest credible = every input at its best with consent granted')
    inc = 'titration and first talk; application and studies (also when refused); method development once granted; capital; closure; O&M; monitoring; staff; overhead; registry; acid leakage and CaCO3 loss weighted'
    d = {r[0]: r[1] for r in derived()}
    FLOOR = {'rosignano': d['floor_cost_rosignano_700meq'], 'pool_all': d['floor_cost_pooled_three_sites'],
             'aughinish': d['floor_cost_aughinish_19.7kt_acid'], 'alunorte': d['floor_cost_alunorte_15eq_m3']}
    FLOOR['rosignano_if_it_proceeds'] = FLOOR['rosignano']      # every input at its best, consent granted
    rows = []
    for key, label in (('rosignano', 'expected (E20) Rosignano alone'), ('pool_all', 'expected (E20) pooled three alumina and soda sites'),
                       ('rosignano_if_it_proceeds', 'Rosignano, only the draws that get consent and are built (not E20)'),
                       ('aughinish', 'expected (E20) Aughinish alone'), ('alunorte', 'expected (E20) Alunorte alone')):
        s = base[key]
        tonnes = float(s['expected_net_t_per_yr'])
        rows.append(['effluent_sites', label, 'AI model on desk inputs', 2025, '', '', s['expected_usd_per_net_t'],
                     FLOOR[key], 'A', sig(tonnes / 1e6), inc, miss,
                     'discharge consent; small documented loads; fixed monitoring',
                     'mite_dm38;mite_ph;aughinish_eiar;aughinish_aa;ufcg_alunorte;sgw_alunorte;puro', 'D on A'])
    write('ledger.csv', led_head, rows)

    print('sites.csv derived.csv expected.csv thresholds.csv ledger.csv sources.csv written')
    for r in derived():
        print(r)
    for r in streams():
        print(r[0], r[5], r[6], r[8])
    for n, res in runs:
        for k, v in res.items():
            print(n, '|', k, '|', v['expected_usd_per_net_t'], '| med', v['median'], 'p10', v['p10'],
                  '| none', v['share_no_removal'], '| <=20', v['share_le_20'], '<=100', v['share_le_100'],
                  '| t', v['expected_net_t_per_yr'], '| if any', v['net_t_per_yr_if_any'])
    for r in th:
        print(r)


if __name__ == '__main__':
    main()
