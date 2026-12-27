"""Compare fixed-feed flash models. Read README.md before interpreting any result."""
import csv
import math
import sys
from itertools import product

# NIST data, mol/m3 water/bar and g/mol in CH4, CO2, N2 order. 1 m3 water ~ 1000 kg.
H = (1.4, 34., .65)
MW = (16.0425, 44.0095, 28.0134)
PS = .0317
P0 = 1.01325
RT = 8.31446*298.15
GRAV = 9810/3600000  # kWh per m3 per m drop
DROP = .25  # incremental water head loss per separate contactor, m
RECOVERY = .65  # water power to common electrical bus
CRF = .1/(1-1.1**-10)


def flash(n, p, f):
    """Equilibrium for the contacted share, with a uniform bypass fraction 1 - f."""
    if not PS < p <= P0 or not 0 <= f <= 1 or len(n) != 3 or min(n) < 0:
        raise ValueError('Check pressure, contact fraction and three nonnegative feeds')
    q = p-PS

    def value(g):
        return sum(x/(g+h*q) for x,h in zip(n,H))

    if value(0) <= 1:
        return (0.,0.,0.)
    lo,hi = 0.,sum(n)
    for _ in range(48):
        g=(hi+lo)/2
        if value(g)>1:
            lo = g
        else:
            hi = g
    return tuple(f*g*x/(g+h*q) for x,h in zip(n,H))


def separate(c, pressures, contact, efficiency):
    """Energy and inlet volume per m3 of water. Pressure is absolute in bar."""
    n = [x/w for x,w in zip(c,MW)]
    work, volume = 0.,0.
    recovered = []
    for p in pressures:
        v = flash(n,p,contact)
        # Isothermal compression with condensing water vapor to local ambient only.
        work += sum(v)*RT*math.log((P0-PS)/(p-PS))/3600000
        volume += sum(v)*RT/1e5/(p-PS)
        recovered.append(v)
        n = [x-y for x,y in zip(n,v)]
    methane = sum(v[0] for v in recovered)
    gas = sum(map(sum,recovered))
    weakest=min((v[0]/sum(v) for v in recovered if sum(v)>0),default=0)
    return (methane*MW[0], methane/gas if gas else 0., work/efficiency, volume,weakest)


def options(row, refine=True):
    """Optimize incremental energy, comparing the same turbine in every branch."""
    read = {k:float(v) for k,v in row.items() if k!='case'}
    keys = ['CH4_mg_L','CO2_mg_L','N2_mg_L','contact','compressor_efficiency',
            'spare_head_m','gas_capacity_ratio','min_dry_share','m3_year',
            'USD_kWh','baseline_escape','extra_service_USD_year']
    if set(keys)!=set(read) or not all(math.isfinite(x) and x>=0 for x in read.values()):
        raise ValueError('Use the case template with finite nonnegative entries')
    a,b,c,f,eta,head,cap,purity,volume,price,escape,service = [read[k] for k in keys]
    if a==0 or volume==0 or max(f,purity,escape,eta)>1 or eta==0:
        raise ValueError('Check mass, volume, efficiency and fractions')
    grid = [i/100 for i in range(18,100)]
    modes = {
        'covered': [(P0,)],
        'one': [(p,) for p in grid],
        'covered_then_one': [(P0,p) for p in grid],
        'split': [(q,p) for q in grid for p in grid if q>p],
        'one_grid': [(p,) for p in grid],
    }
    modes["split_each"]=modes["split"]
    choices = {}
    for mode, schedules in modes.items():
        best = None
        def evaluate(p):
            # Same two equal exposure units in all paths. One vessel at one pressure
            # combines them into 1-(1-f)^2 coverage for that pressure only.
            mass,y,e,v,weak = separate((a,b,c),p,f if len(p)==2 else 1-(1-f)**2,eta)
            loss = DROP*len(p)
            need = loss + e/(GRAV*RECOVERY)
            if (mode=="split_each" and weak<purity) or y < purity or v>cap or mass<=0 or head<loss:
                return None
            if mode!='one_grid' and need>head:
                return None
            generation = mass/1000 * (50/3.6)*.35*.85*.97
            score = generation-e-loss*GRAV*RECOVERY
            return (score,p,mass,y,e,v,need,weak)
        best=max((q for p in schedules if (q:=evaluate(p))),default=None)
        if best and refine:
            # Local sensitivity around the discrete winner. No claim of a global optimum.
            near = [[z/1000 for z in range(max(180,round(x*1000)-12),
                                           min(990,round(x*1000)+12)+1)]
                    if x!=P0 else [P0] for x in best[1]]
            for p in product(*near):
                if len(p)==2 and p[0]<=p[1]:
                    continue
                test=evaluate(p)
                if test and test[0]>best[0]:
                    best=test
        if best:
            choices[mode]=best
    return choices


def report(row,refine=True):
    choices=options(row,refine)
    volume=float(row['m3_year'])
    price=float(row['USD_kWh'])
    annual_service=float(row['extra_service_USD_year'])
    escape=float(row['baseline_escape'])
    a=float(row['CH4_mg_L'])
    # No project and no capital or service premium is always an option.
    alt=max([0.]+[volume*(price*z[0]-.003)-5000 for k,z in choices.items()
                 if k in ('one_grid','one','covered')])
    weir=choices.get('covered_then_one')
    rival=max(alt, volume*(price*weir[0]-.003)-5000-annual_service) if weir else alt
    for mode, (score,p,mass,y,e,v,need,weak) in choices.items():
        cash=volume*(price*score-.003)-5000
        if len(p)>1:
            cash-=annual_service
        avoided=volume*(a*escape-(a-mass)-mass*.03)/1e6
        record=dict(case=row['case'],model=mode,
                    pressures_bar_abs=' '.join(f'{x:g}' for x in p),
                    CH4_to_gas_pct=round(mass/a*100,3),
                    dry_CH4_pct=round(y*100,3), weakest_dry_pct=round(weak*100,3),
                    compression_Wh_m3=round(e*1000,3),
                    suction_m3_per_m3=round(v,4),
                    head_required_m=round(need,3),
                    incremental_Wh_m3=round(score*1000,3),
                    annual_net_CH4_t=round(avoided,3),
                    max_installed_USD=round(cash/CRF),
                    premium_over_best_alternative_USD=round((cash-rival)/CRF) if mode.startswith('split') else '')
        yield record


if __name__=='__main__':
    with open(sys.argv[1],newline='',encoding='utf-8-sig') as src:
        cases=list(csv.DictReader(src))
    records=[]
    for row in cases:
        match=list(report(row))
        records.extend(match or [dict(case=row['case'],model='no outlet match')])
    writer=csv.DictWriter(sys.stdout,fieldnames=list(max(records,key=len)),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
