#!/usr/bin/env python3
"""Blind replication: carbide lime spread in 10 cm lifts to take CO2 from air.
Standard library only. Writes results.csv, lines.csv, checks.csv, one_at_a_time.csv.
AI desk model; no measurement. 2025 USD."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
C = 420e-6 * 101325 / (8.314 * 288.15)      # mol CO2 per m3 air [D]
YEAR = 3.156e7
CRF = lambda i, n=20: i / (1 - (1 + i) ** -n)

# ---- uptake inputs, order: worst, central, favorable
U = dict(
 D=(3e-7, 1.5e-6, 3e-6),      # effective CO2 diffusivity in the tilled bed, m2/s
 rho=(600, 650, 700),         # dry solids per m3 of as-spread lift, kg
 pur=(0.85, 0.90, 0.95),      # Ca(OH)2 fraction of solids (brief)
 X=(0.60, 0.85, 0.92),        # final molar conversion
 water=(0.40, 0.375, 0.35),   # water fraction of cake as delivered (brief)
 wet=(0.35, 0.60, 0.80),      # share of year the surface is fit to take up CO2, humid or irrigated
 dry=(0.10, 0.30, 0.50),      # same, arid without irrigation
 field=(0.30, 0.50, 1.00),    # lab-to-field factor: paste, clods, crust, uneven working
 katm=(0.003, 0.006, 0.010),  # air-side transfer velocity over the area, m/s
 base=(0.10, 0.03, 0.0),      # share the piled waste would have taken up anyway
)
# ---- cost inputs, order: worst, central, favorable
K = dict(
 load=(None, 0.50, 0.30), spread=(None, 0.80, 0.40), tkm=(None, 0.25, 0.10),  # $/t wet cake
 custom=(32.6, None, None),   # load+haul+spread, UMD/Delaware custom means, $/t
 pass_=(65.8, 20.0, 8.0),     # working, $/ha per pass
 rent=(1000, 400, 40),        # $/ha/y
 prep=(20000, 5000, 500),     # ground preparation, $/ha
 close=(20000, 3000, 0),      # closure at year 20, $/ha
 staff_fix=(2.0e6, 1.2e6, 0.5e6),  # $/y per programme
 staff_ha=(300, 120, 40),     # $/ha/y supervision
 mon_ha=(400, 150, 50),       # sampling and lab, $/ha/y
 mon_fix=(500e3, 300e3, 150e3),    # data staff and auditor, $/y
 ovh=(0.20, 0.12, 0.05),      # overhead+insurance on all but fees
 i=(0.125, 0.075, 0.05),
 water_mm=(2000, 1100, 600),  # irrigation applied, arid, mm/y
 water_m3=(1.00, 0.30, 0.05), # $/m3 delivered
 irr_capex=(6000, 3000, 1500),# $/ha
)
NAMES = ("pessimistic_stack", "central", "favorable_stack")

def fee(j, tpy):
    """registry fee $/net t. worst: Isometric (incl. verifier); central: Puro EUR x1.13;
    favorable: Verra levy (no suitable method exists)."""
    if j == 0: return 3.0 if tpy >= 5e5 else 6.0 if tpy >= 1e5 else 30.0
    if j == 1: return 1.13 * (0.40 if tpy >= 8e6 else 0.90 if tpy >= 8e5 else 4.00)
    return 0.23

def uptake(p, N, dry):
    """gross t CO2/ha/y for N workings a year (front model, surface reset at each working)."""
    n = p['rho'] * p['pur'] / 0.074093 * p['X']           # reactive mol per m3
    m = math.sqrt(2 * p['D'] * C * n * N * YEAR)          # mol/m2/y, fresh surface
    mix = p['X'] / (2 * (1 - math.sqrt(1 - p['X'])))      # mixed-in carbonate slows later passes
    avail = p['dry'] if dry else p['wet']
    share = math.sqrt(avail) if p.get('sqrt_avail') else avail   # flag used only after the freeze
    bed = m * mix * p['field'] * share
    cap = p['katm'] * C * YEAR * avail
    flux = 1 / (1 / bed + 1 / cap)
    return flux * 0.044009 * 10                            # mol/m2 -> t/ha

def evaluate(j, area, climate, irrig, N, up=None, cp=None):
    p = {k: v[j] for k, v in U.items()}; p.update(up or {})
    c = {k: v[j] for k, v in K.items()}; c.update(cp or {})
    dry = climate == 'arid' and not irrig
    g = uptake(p, N, dry)
    solids_per_t = 1 / (p['pur'] * p['X'] * 0.5939)        # t dry solids per gross t CO2
    wet_per_t = solids_per_t / (1 - p['water'])
    lifts = g * solids_per_t / (p['rho'] * 0.1 * 10)
    # emissions per gross t: diesel 2.7 kg CO2/L
    R = math.sqrt(area * 1e4 / math.pi) / 1000; dist = 1 + 0.7 * R
    e_haul = wet_per_t * (0.35 + 0.05 * dist) * 2.7e-3
    e_work = N * 8 * 2.7e-3 / g
    e_water = (c['water_mm'] * 10 * 0.3 * 0.5e-3 / g) if irrig else 0.0
    e_other = 0.015
    net = 1 - p['base'] - e_haul - e_work - e_water - e_other
    if net <= 0.05: return None                            # no useful net removal
    tnet_ha = g * net; T = tnet_ha * area
    if j == 0: haul = c['custom'] * wet_per_t * g
    else: haul = (c['load'] + c['spread'] + c['tkm'] * dist) * wet_per_t * g
    i = c['i']
    L = dict(load_haul_spread=haul, working=c['pass_'] * N, land_rent=c['rent'],
             ground_prep=c['prep'] * CRF(i), closure=c['close'] * i / ((1 + i) ** 20 - 1),
             water=(c['water_mm'] * 10 * c['water_m3']) if irrig else 0.0,
             irrigation_capital=(c['irr_capex'] * CRF(i)) if irrig else 0.0,
             staff=c['staff_fix'] / area + c['staff_ha'],
             monitoring=c['mon_ha'] + c['mon_fix'] / area)
    L['overhead_insurance'] = c['ovh'] * sum(L.values())
    L['registry_verification'] = fee(j, T) * tnet_ha
    per_t = {k: v / tnet_ha for k, v in L.items()}
    return dict(cost=sum(per_t.values()), gross_t_ha=g, net_factor=net, net_t_ha=tnet_ha, mt_per_yr=T / 1e6,
                passes=N, lifts_per_yr=lifts, wet_cake_mt_yr=wet_per_t * g * area / 1e6, irrigated=irrig, lines=per_t)

GRID = [1, 2, 4, 6, 12, 18, 26, 39, 52, 78, 104, 156, 208, 260, 365]
def best(j, area, climate, up=None, cp=None):
    """operator picks passes per year and, in the arid case, whether to irrigate."""
    irr = (False,) if climate == 'humid' else (False, True)
    nmax = (52, 104, 156)[j]     # working frequency limit by case
    all_ = (evaluate(j, area, climate, w, N, up, cp) for w in irr for N in GRID if N <= nmax)
    return min((r for r in all_ if r), key=lambda r: r['cost'])

def write(name, header, rows):
    with open(os.path.join(HERE, name), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)

def main():
    res, lines = [], []
    for clim in ('humid', 'arid'):
        for area in (5000, 25000):
            for j, nm in enumerate(NAMES):
                r = best(j, area, clim)
                res.append([clim, area, nm, round(r['cost'], 2), round(r['gross_t_ha'], 1), round(r['net_factor'], 3),
                            round(r['net_t_ha'], 1), r['passes'], int(r['irrigated']), round(r['lifts_per_yr'], 2),
                            round(r['mt_per_yr'], 3), round(r['wet_cake_mt_yr'], 2)])
                lines += [[clim, area, nm, k, round(v, 3)] for k, v in r['lines'].items()]
                print(*res[-1])
    write('results.csv', 'climate area_ha case usd_per_net_t gross_t_co2_ha_yr net_factor net_t_ha_yr passes_per_yr irrigated lifts_per_yr mt_net_per_yr wet_cake_mt_per_yr'.split(), res)
    write('lines.csv', 'climate area_ha case line usd_per_net_t'.split(), lines)
    # one input at a time from the favorable stack (to central) and from central (to favorable)
    sens = []
    for clim in ('humid', 'arid'):
        for start, other in ((2, 1), (1, 2)):
            for group, d in (('uptake', U), ('cost', K)):
                for k, v in d.items():
                    if v[other] is None or v[start] is None: continue
                    a = {k: v[other]}
                    r = best(start, 5000, clim, up=a if group == 'uptake' else None, cp=a if group == 'cost' else None)
                    sens.append([clim, NAMES[start], k, v[other], round(r['cost'], 2)])
    write('one_at_a_time.csv', 'climate start_case input_changed new_value usd_per_net_t'.split(), sens)
    # physics check against published thin-layer data (implied diffusivity)
    def implied(mol_m2, n, t): return mol_m2 ** 2 / (2 * C * n * t)
    chk = [['Dostie2025 CaO 0.5-1.5 cm, 33 kg/m2/yr over 24 d', implied(33000 / 44.009 * 24 / 365, 955 / 0.056077 * 0.9, 24 * 86400)],
           ['5 mm hydrated lime, 70 pct in 12.5 d (rho 500, pur 0.9 assumed)', implied(0.005 * 500 * 0.9 / 0.074093 * 0.7, 500 * 0.9 / 0.074093 * 0.85, 12.5 * 86400)]]
    write('checks.csv', ['data', 'implied_D_m2_per_s'], [[a, '%.2e' % b] for a, b in chk])
    for a, b in chk: print(a, '%.2e' % b)
    print('capacity t CO2/ha per lift', 650 * 0.1 * 10 * 0.9 * 0.85 * 0.5939)
    for x in sens: 
        if abs(x[4] - [r for r in res if r[0] == x[0] and r[1] == 5000 and r[2] == x[1]][0][3]) > 1: print(*x)

def diagnostics():
    """Added after the freeze, to explain differences from the study. Frozen outputs are unchanged."""
    free = dict(load=0.0, spread=0.0, tkm=0.0)
    tests = [('pass at $54/ha', None, {'pass_': 54.0}), ('pass at $93/ha', None, {'pass_': 93.0}),
             ('availability inside square root', {'sqrt_avail': True}, None),
             ('field factor halved', 'half', None), ('double uptake (field x2)', 'twice', None),
             ('handling free (plant places it anyway)', None, free),
             ('arid moist share 0.35', {'dry': 0.35}, None)]
    rows = []
    for clim in ('humid', 'arid'):
        for area in (5000, 25000):
            for j in (1, 2):
                for name, up, cp in tests:
                    u = up
                    if up == 'half': u = {'field': U['field'][j] / 2}
                    if up == 'twice': u = {'field': U['field'][j] * 2}
                    r = best(j, area, clim, u, cp)
                    rows.append([clim, area, NAMES[j], name, round(r['cost'], 2), round(r['gross_t_ha'], 1), r['passes']])
    write('diagnostics_post_freeze.csv', 'climate area_ha case change usd_per_net_t gross_t_ha_yr passes'.split(), rows)
    for x in rows:
        if x[1] == 5000 or x[2] == 'favorable_stack': print(*x)

if __name__ == '__main__':
    main(); diagnostics()
