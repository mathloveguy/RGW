#!/usr/bin/env python3
"""Blind rebuild: un-neutralised alkaline effluent as air CO2 removal. Stdlib only.
Money in 2025 USD. Site size = NET tonnes CO2 removed per year. Tags: S source,
D derived, A assumed, U unverified."""
import csv, math, os

CRF = 0.075                 # [S] conventions yearly capital charge
EURUSD = 1.13               # [A]
FTE = 120000.0              # [A]
SIZES = (20000, 100000, 500000)
CASES = {  # documented-worst, central, best-defensible
 'worst':   dict(capex=6e6, permit=5e6, om=0.05, mrv_fix=1.5e6, mrv_var=3.0, fte=4.0, audit=2e5, ovh=0.30,
                 eta=0.60, life=0.90, addl=0.80, acid_price=80.0, registry='isometric', contactor=True),
 'central': dict(capex=1.5e6, permit=1e6, om=0.03, mrv_fix=4e5, mrv_var=1.0, fte=1.5, audit=7.5e4, ovh=0.20,
                 eta=0.75, life=0.98, addl=1.0, acid_price=120.0, registry='puro', contactor=False),
 'best':    dict(capex=3e5, permit=2.5e5, om=0.02, mrv_fix=1.2e5, mrv_var=0.2, fte=0.5, audit=3e4, ovh=0.10,
                 eta=0.85, life=0.99, addl=1.0, acid_price=150.0, registry='verra', contactor=False),
}
# [S] puro.earth/fees tiers (upper CORC bound, EUR per CORC); whole-volume reading [A]
PURO = [(2000,10),(5000,8),(10000,7.75),(20000,7.5),(30000,7),(40000,6.66),(50000,6.33),(60000,6),
 (70000,5.5),(80000,5),(90000,4.5),(100000,4),(125000,3.5),(150000,3.25),(175000,3),(200000,2.75),
 (250000,2.5),(300000,2.25),(350000,2.2),(400000,2.1),(450000,2),(500000,1.75),(600000,1.5),
 (700000,1.35),(800000,1.2),(900000,1.05),(1000000,0.9),(2000000,0.75),(3000000,0.7),
 (4000000,0.66),(5000000,0.61),(6000000,0.57),(7000000,0.53),(8000000,0.48),(9000000,0.44),(1e12,0.40)]
# Contactor needed if the permit forces near-neutral pH before discharge [A], per net t
CT_KWH, CT_PRICE, CT_CAPEX, CT_OM = 800.0, 0.10, 600.0, 0.04
CONTACTOR = CT_KWH*CT_PRICE + CT_CAPEX*(CRF+CT_OM)

def registry(name, s):
    """(fixed USD/yr, USD per t, includes third-party audit)"""
    if name == 'none': return 0.0, 0.0, False
    if name == 'puro':
        if s <= 1000: return (1400+12000)*EURUSD, 0.0, False
        return 1400*EURUSD, next(f for u, f in PURO if s <= u)*EURUSD, False
    if name == 'verra': return 750.0+5000.0, 0.23, False   # [S] Verra FAQ
    if name == 'goldstandard': return 1000.0, 0.25, False  # [U] search summary
    if name == 'isometric': return 0.0, 8.0, True          # [S] partial: one band, 50-75 kt
    raise ValueError(name)

def cost(case, s, reg=None, crf=CRF, mrv_scale=1.0, contactor=None):
    c = CASES[case]; reg = reg or c['registry']
    contactor = c['contactor'] if contactor is None else contactor
    rf, rv, inc = registry(reg, s)
    lines = [
     ('capital at works', c['capex']*crf, 'A'),
     ('permit and discharge-consent change, annualised', c['permit']*crf, 'A'),
     ('maintenance and insurance', c['capex']*c['om'], 'A'),
     ('MRV fixed (sampling, sensors, plume model)', c['mrv_fix']*mrv_scale, 'A'),
     ('staff', c['fte']*FTE, 'A'),
     ('overhead on staff and MRV', c['ovh']*(c['fte']*FTE+c['mrv_fix']*mrv_scale), 'A'),
     ('third-party verification audit', 0.0 if inc else c['audit'], 'A'),
     ('registry fixed', rf, 'S'),
     ('MRV per tonne', c['mrv_var']*s*mrv_scale, 'A'),
     ('registry per tonne', rv*s, 'S'),
     ('contactor to near-neutral pH', CONTACTOR*s if contactor else 0.0, 'A')]
    return sum(v for _, v, _ in lines)/s, lines

def size_for(case, target=5.0, reg=None):
    """smallest net t/yr with cost <= target; None if never below 100 Mt"""
    s = 100
    while s <= 100_000_000:
        if cost(case, s, reg)[0] <= target: return s
        s += 100 if s < 100000 else 1000
    return None

def acid_credit(case, h=1.0):
    """acid not bought, USD per net t; h = hydroxide share of the alkalinity"""
    c = CASES[case]
    t_acid = (98.08/(2*44.01))/(h*c['eta']*c['life']*c['addl'])
    return t_acid*c['acid_price'], t_acid

def chemistry():
    return [('CO2_per_t_H2SO4_hydroxide', 2*44.01/98.08), ('CO2_per_t_HCl100_hydroxide', 44.01/36.46),
            ('CO2_per_t_H2SO4_if_all_CaCO3', 44.01/98.08)]

def flux(pH, kl=2e-5):
    """[D/A] kg CO2/m2/yr into a quiescent basin, fast-reaction limit E=max(1,Ha)"""
    oh = 10**(pH-14)*1000.0  # mol/m3
    k = 8.5*oh               # 1/s, k2 = 8500 L/mol/s [A]
    ha = math.sqrt(k*1.9e-9)/kl
    return kl*max(1.0, ha)*0.83*0.0172*44.01e-3*3.156e7

# ---------------------------------------------------------------- independent check
# Blind functions above are unchanged, so results.csv still equals frozen.csv.
# MRV fixed cost (staff, modelling, audits) is anchored on the checked rebuild in
# ../ancillary: USD 0.3-1 M/yr at 100 kt/yr and 0.5-2 M/yr at 1 Mt/yr [A there];
# central = geometric middle. A power law joins the two sizes.
CHECK = {
 'worst':   dict(capex=6e6, permit=5e6, om=0.05, mrv=(1.0e6, 2.0e6), mrv_var=3.0, fte=4.0, ovh=0.30, eta=0.60, life=0.90, addl=0.80, reg='isometric'),
 'central': dict(capex=3e6, permit=2e6, om=0.04, mrv=(5.5e5, 1.0e6), mrv_var=1.0, fte=1.5, ovh=0.20, eta=0.70, life=0.95, addl=1.0, reg='puro'),
 'best':    dict(capex=1e6, permit=5e5, om=0.03, mrv=(3.0e5, 5.0e5), mrv_var=0.2, fte=0.5, ovh=0.10, eta=0.80, life=0.98, addl=1.0, reg='puro'),
}
CLOSURE = 0.10  # [A] removal of the works at end of life, share of capital, charged as capital

def iso_fee(s):
    """USD 6/t from 100 kt/yr and 3/t from 500 kt/yr [S, read by the study]; 8/t for 50-75 kt [S];
    8 is also used below 50 kt, where the real fee is higher, and for 75-100 kt [A]"""
    return 8.0 if s < 100000 else 6.0 if s < 500000 else 3.0

def check_cost(case, s, reg=None, neutralise=0.0):
    c = CHECK[case]; reg = reg or c['reg']
    lo, hi = c['mrv']; mrv = lo*(s/1e5)**math.log10(hi/lo)
    if reg == 'isometric': rf, rv = 0.0, iso_fee(s)
    else: rf, rv, _ = registry(reg, s)
    fixed = c['capex']*(1+CLOSURE)*CRF + c['permit']*CRF + c['capex']*c['om'] + mrv + c['fte']*FTE
    fixed += c['ovh']*(mrv + c['fte']*FTE) + rf
    return fixed/s + c['mrv_var'] + rv + neutralise

def check_size(case, reg, target=5.0):
    s = 1000
    while s <= 20_000_000:
        if check_cost(case, s, reg) <= target: return s
        s += 1000
    return None

def check_net(case, meq):
    c = CHECK[case]; return meq*1e6*44.01e-6*c['eta']*c['life']*c['addl']

def basin(c0, s=20000.0, usd_m2=10.0, om=0.02):
    """strong liquor of c0 mol OH/m3 taken to exhaustion: mean of sqrt(c) is half its start value.
    returns km2 for s t/yr and USD/t. Lined pond at USD 10/m2 is the waters note's assumption."""
    f = 0.5*flux(14+math.log10(c0/1000.0))
    return s*1000/f/1e6, usd_m2*(CRF+om)/f*1000

def check_rows():
    out = []
    add = lambda k, v, u, t: out.append((k, v, u, t))
    for case in CHECK:
        for s in SIZES:
            add(f'check_{case}_{s}_consent_granted', f'{check_cost(case, s):.2f}', 'USD/net t', 'D on A')
        for s in SIZES:
            add(f'check_{case}_{s}_no_registry', f'{check_cost(case, s, "none"):.2f}', 'USD/net t', 'D on A')
        for r in ('none', 'puro', 'isometric'):
            add(f'check_size5_{case}_{r}', check_size(case, r) or 'never', 'net t/yr', 'D on A')
        c = CHECK[case]; ta = 98.08/88.02/(c['eta']*c['life']*c['addl'])
        add(f'check_acid_t_per_net_t_{case}', f'{ta:.2f}', 't H2SO4', 'D')
        for s in SIZES:
            add(f'check_acid_needed_{case}_{s}', f'{ta*s/1000:.0f}', 'kt H2SO4/yr', 'D')
    for s in SIZES:
        add(f'check_worst_{s}_consent_refused_contactor', f'{check_cost("worst", s, neutralise=CONTACTOR):.2f}', 'USD/net t', 'D on A')
    for r in ('none', 'puro'):
        n = check_size('best', r); c = CHECK['best']
        add(f'check_acid_at_best_size5_{r}', f'{98.08/88.02/(c["eta"]*c["life"])*n/1000:.0f}', 'kt H2SO4/yr', 'D')
    for c0 in (50.0, 100.0):
        a, u = basin(c0)
        add(f'check_basin_20kt_{c0:.0f}molm3_area', f'{a:.1f}', 'km2', 'D on A')
        add(f'check_basin_{c0:.0f}molm3_cost', f'{u:.0f}', 'USD/t', 'D on A')
    # share of the climate effect of one equivalent of alkalinity spared that is air removal
    for name, released in (('hydroxide', 0.0), ('carbonate', 0.5), ('bicarbonate', 1.0)):
        add(f'check_uptake_{name}', f'{0.85-released:.2f}', 'mol CO2 from air/eq', 'D')
        add(f'check_avoided_release_{name}', f'{released:.2f}', 'mol CO2/eq', 'D')
    # Rosignano 2017 [S: decree PDF p.113]
    m36, m33 = 110219.5*0.36/36.46, 1279.9*0.33/36.46   # million eq
    add('check_rosignano_acid_36pct', f'{m36:.0f}', 'million eq', 'D from S')
    add('check_rosignano_acid_33pct', f'{m33:.1f}', 'million eq', 'D from S')
    add('check_rosignano_all_acid_as_CO2_1to1', f'{(m36+m33)*44.01/1000:.1f}', 'kt/yr', 'D from S')
    add('check_rosignano_acid_as_H2SO4', f'{(m36+m33)*98.08/2/1000:.0f}', 'kt/yr', 'D from S')
    c = CHECK['best']; eq = check_size('best', 'puro')/(44.01e-6*c['eta']*c['life'])  # eq/yr at the Puro threshold
    add('check_soda_works_for_best_size5_puro', f'{eq/((m36+m33)*1e6/684085)/1e6:.1f}', 'Mt soda/yr (Rosignano made 684,085 t)', 'D from S')
    for case, m in (('best', 700), ('central', 500)):
        n = check_net(case, m)
        add(f'check_rosignano_net_{case}', f'{n:.0f}', 'net t/yr', 'D on A')
        add(f'check_rosignano_cost_{case}', f'{check_cost(case, n):.2f}', 'USD/net t', 'D on A')
        add(f'check_rosignano_cost_no_registry_{case}', f'{check_cost(case, n, "none"):.2f}', 'USD/net t', 'D on A')
        add(f'check_rosignano_net_{case}_if_only_33pct_acid', f'{check_net(case, m33):.0f}', 'net t/yr', 'D from S')
    return out

def write(name, head, rows):
    with open(name, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(rows)

REGS = ('none','verra','goldstandard','puro','isometric')
def results():
    out = []
    add = lambda k, v, u, t: out.append((k, v, u, t))
    for k, v in chemistry(): add(k, f'{v:.3f}', 't/t', 'D')
    for p in (11, 10, 9):
        add(f'basin_flux_pH{p}', f'{flux(p):.2f}', 'kgCO2/m2/yr', 'D')
        add(f'basin_area_20kt_pH{p}', f'{20000/flux(p)*1000/1e6:.1f}', 'km2', 'D')
    add('contactor_cost', f'{CONTACTOR:.0f}', 'USD/net t', 'A')
    for case in CASES:
        for s in SIZES:
            g = cost(case, s)[0]; cr, ta = acid_credit(case)
            add(f'cost_{case}_{s}', f'{g:.2f}', 'USD/net t', 'D')
            add(f'cost_with_acid_saved_{case}_{s}', f'{g-cr:.2f}', 'USD/net t', 'D')
        for r in REGS:
            add(f'size5_{case}_{r}', size_for(case, 5.0, r) or 'never', 'net t/yr', 'D')
        add(f'acid_t_per_net_t_{case}', f'{acid_credit(case)[1]:.2f}', 't H2SO4', 'D')
    for r in REGS:
        for s in SIZES:
            add(f'central_{r}_{s}', f'{cost("central", s, r)[0]:.2f}', 'USD/net t', 'D')
    for crf in (0.05, 0.125):
        add(f'central_100000_crf{crf}', f'{cost("central",100000,crf=crf)[0]:.2f}', 'USD/net t', 'D')
    # Aughinish: acid 19,700 t/yr [U]; upper bound if all alkalinity were hydroxide
    for case in CASES:
        c = CASES[case]
        s = 19700*(88.02/98.08)*c['eta']*c['life']*c['addl']
        for h in (1.0, 0.5):
            sh = int(round(s*h))
            add(f'aughinish_net_t_{case}_h{h}', sh, 'net t/yr', 'D')
            add(f'aughinish_cost_{case}_h{h}', f'{cost(case, sh)[0]:.2f}', 'USD/net t', 'D')
            add(f'aughinish_cost_none_{case}_h{h}', f'{cost(case, sh, "none")[0]:.2f}', 'USD/net t', 'D')
    return out

# Step 3 (after frozen.csv was written): study figures copied by hand from the study's notes.
def iso_rec(case, s):
    """reconciled Isometric fee: USD 8/t below 100 kt [S partial], 6 at 100-500 kt, 3 above
    (tiers as read by the study's verification note, not re-opened)"""
    fee = 8.0 if s < 100000 else 6.0 if s <= 500000 else 3.0
    return cost(case, s, 'isometric')[0] - 8.0 + fee

def comparison():
    def size_iso(case):
        s = 1000
        while s <= 5_000_000:
            if iso_rec(case, s) <= 5: return s
            s += 1000
        return None
    def k(x): return 'never' if x is None else f'{x/1000:.0f} kt'
    rng = lambda a, b: f'{a:.0f}-{b:.0f}'
    # Rosignano: study's 500-700 million eq of destroyed base, taken as hydroxide
    c = CASES
    def ros(case, meq):
        return int(meq*1e6*44.01e-6*c[case]['eta']*c[case]['life']*c[case]['addl'])
    ros_best = [cost('best', ros('best', m))[0] for m in (500, 700)]
    ros_cen = [cost('central', ros('central', m))[0] for m in (500, 700)]
    ros_wor = [cost('worst', ros('worst', m))[0] for m in (500, 700)]
    none_lo = cost('best', ros('best', 700), 'none')[0]; none_hi = cost('central', ros('central', 500), 'none')[0]
    return [
     ('size for <=$5, no fee', f"{k(size_for(c_b,5,'none'))} (best); {k(size_for(c_c,5,'none'))} (central)", '61 kt (low fixed cost)', '57-61 kt best; 251 kt central', 'agree on the low-cost case'),
     ('size for <=$5, Puro fee', f"{k(size_for(c_b,5,'puro'))}; {k(size_for(c_c,5,'puro'))}", '180 kt', '176-180 kt best; about 500 kt central', 'agree; study gives no central-cost threshold'),
     ('size for <=$5, Isometric fee', 'never (flat $8)', '320 kt', '320 kt (study)', f"study read tiers I did not ($6 at 100-150 kt, $3 above 500 kt) and interpolated between them; holding $6 up to 500 kt instead gives {k(size_iso('best'))}. Study better supported"),
     ('size for <=$5, Verra fee', f"{k(size_for(c_b,5,'verra'))}; {k(size_for(c_c,5,'verra'))}", 'not given', 'same as blind', 'Verra suitability for this route not shown'),
     ('USD/t at 48 kt, no registry fee', rng(cost('best',48000,'none')[0], cost('central',48000,'none')[0]), '6-25', '6-25', 'agree'),
     ('USD/t at 48 kt, Puro', rng(cost('best',48000,'puro')[0], cost('central',48000,'puro')[0]), 'at least 11-30', '11-31', 'agree'),
     ('USD/t at 20 kt', rng(cost('best',20000)[0], cost('central',20000)[0]), '15-59 (no fee)', '15-60', 'agree'),
     ('Rosignano net kt/y', rng(ros('central',500)/1000, ros('best',700)/1000), '19-26 (ceiling 41)', '16-26', 'study uses full equilibration (0.85); central 0.75 gives less'),
     ('Rosignano USD/t, registry fee, free tie-in', rng(min(ros_best), max(ros_cen)), '17-69', '19-70 if consent allows', 'my low end uses the Verra levy; with Puro see next row'),
     ('Rosignano USD/t, Puro fee at its own size tier', rng(cost('best',ros('best',700),'puro')[0], cost('central',ros('central',500),'puro')[0]), '17-69 ("at least")', rng(cost('best',ros('best',700),'puro')[0], cost('central',ros('central',500),'puro')[0]), 'Puro charges EUR 7-7.5 at 10-30 kt, about $8, not the $4.5 of the 100 kt tier; study low end looks low'),
     ('Rosignano USD/t, no registry fee', rng(none_lo, none_hi), '12-64', '12-64', 'agree'),
     ('Rosignano USD/t, documented-worst (all worst inputs, with a contactor because outfall pH must stay 5.5-9.5)', rng(min(ros_wor), max(ros_wor)), 'not costed', f'{min(ros_wor):.0f}-{max(ros_wor):.0f} if consent refused', 'study assumes free tie-in; neither is measured; contactor cost is assumed'),
     ('acid needed per year for the 180 kt threshold, t H2SO4', f'{180000*acid_credit("best")[1]:.0f}-{180000*acid_credit("central")[1]:.0f}', '237000', '232000-274000', 'agree'),
     ('acid saved, USD per net t (excluded from headline)', rng(acid_credit('central')[0], acid_credit('best')[0]), '132', '132-198', 'price and realized uptake assumptions differ'),
     ('qualifying site shown', 'no', 'no', 'no', 'agree'),
     ('second acid-using site', 'Aughinish alumina, about 19 kt H2SO4/y [U]', 'none; alumina acid use not shown', 'lead only: at most 15 kt net/y', 'search summaries only; EPA pages refused (403)'),
     ('CHECK size for <=$5, no fee', f"{k(size_for(c_b,5,'none'))}; {k(size_for(c_c,5,'none'))}", '61 kt', f"{k(check_size('best','none'))} (best); {k(check_size('central','none'))} (central)", 'monitoring raised to the range of the checked ancillary rebuild'),
     ('CHECK size for <=$5, Puro fee', f"{k(size_for(c_b,5,'puro'))}; {k(size_for(c_c,5,'puro'))}", '180 kt', f"{k(check_size('best','puro'))}; {k(check_size('central','puro'))}", 'same'),
     ('CHECK size for <=$5, Isometric fee', 'never', '320 kt', f"{k(check_size('best','isometric'))}; {k(check_size('central','isometric'))}", 'fee held at $6 to 500 kt, then $3; fee includes the verifier, so some overlap'),
     ('CHECK Rosignano USD/t if consent allows', '19-72 (Puro)', '17-69', rng(check_cost('best', check_net('best',700)), check_cost('central', check_net('central',500))), 'and the hydroxide load itself is inferred, not measured'),
    ]

c_b, c_c = 'best', 'central'
COMPARISON_HEAD = ['item','blind_frozen','study','reconciled','note']

LEDGER_HEAD = ['route','variant','evidence_class','basis_year','gross_cost_usd_per_t','net_factor',
 'net_cost_usd_per_net_t','lowest_credible_usd_per_net_t','durability_class','scale_mt_per_yr_at_that_cost',
 'items_included','items_missing','binding_constraint','source_keys','tag']

def ledger():
    rows = []
    for case in ('worst','central','best'):
        c = CASES[case]; nf = c['eta']*c['life']*c['addl']
        for s in SIZES:
            v = cost(case, s)[0]
            low = check_cost('best', s)
            miss = ('no site of this size shown; consent to discharge un-neutralized; verification at the stated cost; '
                    'titrated hydroxide share; measured uptake; registry method for leaving acid out')
            if min(v, low) <= 5: miss = 'PAPER CASE: ' + miss
            rows.append(('replication/effluent', f'blind {case} {s} net t/yr ({c["registry"]})', 'AI model (superseded by check rows)', 2025,
             f'{v*nf:.2f}', f'{nf:.3f}', f'{v:.2f}', f'{low:.2f}', 'A', s/1e6,
             'capital; permit; O&M; insurance; MRV; staff; overhead; audit; registry' + ('; contactor' if c['contactor'] else ''),
             miss, 'discharge consent without neutralisation; fixed MRV; per-tonne fee',
             'puro;verra;isometric_price;he_tyka', 'D'))
    for case in ('worst', 'central', 'best'):
        c = CHECK[case]; nf = c['eta']*c['life']*c['addl']
        for s in SIZES:
            v = check_cost(case, s, neutralise=CONTACTOR if case == 'worst' else 0.0); low = check_cost('best', s)
            miss = ('no site of this size shown; consent to discharge un-neutralized; verification at the stated cost; '
                    'titrated hydroxide share; measured uptake; registry method for leaving acid out; outlet for the spared acid')
            if min(v, low) <= 5: miss = 'PAPER CASE: ' + miss
            rows.append(('replication/effluent', f'check {case} {s} net t/yr ({c["reg"]}; consent {"refused" if case == "worst" else "granted"})',
             'AI model', 2025, f'{v*nf:.2f}', f'{nf:.3f}', f'{v:.2f}', f'{low:.2f}', 'A', s/1e6,
             'capital; closure; permit; O&M; insurance; MRV with audits; staff; overhead; registry' + ('; contactor' if case == 'worst' else ''),
             miss, 'site size; discharge consent; fixed MRV', 'puro;isometric_price;isometric_oae;he_tyka;ancillary_check', 'D on A'))
    return rows

def main():
    write('results.csv', ['key','value','unit','tag'], results())
    write('check.csv', ['key','value','unit','tag'], check_rows())
    write('ledger.csv', LEDGER_HEAD, ledger())
    write('comparison.csv', COMPARISON_HEAD, comparison())
    if not os.path.exists('frozen.csv'):
        with open('frozen.csv', 'x', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['key','value','unit','tag']); w.writerows(results())

if __name__ == '__main__':
    main()
