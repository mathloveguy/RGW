"""Nine-point 45 C conditional exclusion test. Input bands must already include setpoint error."""
import csv
from pathlib import Path
import sys
from math import log
from contact import FIT, gab, toth, dry, inventory, H
from weather_io import HERE, MC, output, sat, P_ATM, G, B

RH=(.15,.53,.60,.66,.73,.80)
PRESSURES=(42.,140.,460.,1500.,5000.)
FIELD=('w_low','w_high','q_low','q_high')

def demo():
    # Entirely synthetic readings, assuming CO2 within 0.005 and water within 0.01 mol/kg.
    from contact import transition
    t=45
    switch=next(r['transition_RH'] for r in transition() if r['T_C']==t and r['p_CO2_Pa']==42.)
    for rh,p in [(a,42.) for a in RH]+[(.8,p) for p in PRESSURES[1:]]:
        w=inventory(t,.15) if rh<switch else gab(t,rh)
        q=dry(t,p) if rh<switch else toth(p,FIT[t][1])
        yield dict(origin='synthetic', T_C=t, RH=rh, CO2_Pa=p, w_low=w-.01,w_high=w+.01,
                   q_low=q-.005,q_high=q+.005)

def limits(knots,bands):
    # Feasible monotone lower and upper traces. Use endpoint rectangles in log coordinates.
    assert len(knots)==len(bands)
    low=[max(u for u,v in bands[:i+1]) for i in range(len(knots))]
    high=[min(v for u,v in bands[i:]) for i in range(len(knots))]
    if any(not (0<=a<=b) for a,b in zip(low,high)):
        raise ValueError('Uncertainty intervals incompatible with a monotone trace')
    steps=[log(b/a) for a,b in zip(knots,knots[1:])]
    return sum(a*b for a,b in zip(steps,low)),sum(a*b for a,b in zip(steps,high[1:]))

def certificate(rows):
    if any(float(r['T_C'])!=45. for r in rows):
        raise ValueError('Use 45 C bands')
    pts={(float(r['RH']),float(r['CO2_Pa'])):tuple(float(r[k]) for k in FIELD) for r in rows}
    required={(a,42.) for a in RH}|{(.8,p) for p in PRESSURES}
    if len(pts)!=len(rows) or set(pts)!=required:
        raise ValueError('Use the nine specified distinct endpoints')
    if any(not (0<=l<=u<1.e4 and 0<=m<=n<1.e4) for l,u,m,n in pts.values()):
        raise ValueError('Require finite ordered nonnegative loading intervals in mol/kg')
    dry_pt=pts[.15,42.]
    du=log(PRESSURES[-1]/PRESSURES[0])
    w=limits(RH,[pts[a,42.][:2] for a in RH])
    q=limits(PRESSURES,[pts[.8,p][2:] for p in PRESSURES])
    lower=w[0]+q[0]-dry_pt[1]*H-dry_pt[3]*du
    upper=w[1]+q[1]-dry_pt[0]*H-dry_pt[2]*du
    # Derived independently of every fitted loading. Credit all the wet vapor pressure.
    span=log((P_ATM-.8*sat(318.15))/PRESSURES[-1])
    threshold=span*(.30*1000)/(25000*MC*(B-58.50*G/1000))
    if upper<0.:
        label='inconsistent_with_stable_equilibrium'
    elif upper<threshold:
        label='excludes_price_under_stated_conditions'
    else:
        label='unresolved'
    return dict(raw_lower_mol_kg=lower,upper_mol_kg=upper,necessary_mol_kg=threshold,
                gap_to_requirement=threshold-upper,conclusion=label)

if __name__=='__main__':
    if len(sys.argv)==1:
        output('synthetic.csv',demo())
        with (HERE/'synthetic.csv').open() as f:
            output('demo.csv',[dict(origin='synthetic',**certificate(list(csv.DictReader(f))))])
    else:
        with Path(sys.argv[1]).open() as f:
            print(certificate(list(csv.DictReader(f))))
