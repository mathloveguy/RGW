"""Inventory, blending and air-ingress allowances for the proposed validation."""
from pathlib import Path
from collections import defaultdict
from pinch import rows
from score import save
from joint import psat,Z1,E1,CAP,EXT,R,exp

HERE=Path(__file__).resolve().parent


def lower_water():
    # On each 0.25 K interval the saturation pressure is increasing and b1
    # decreasing. Combine their lower endpoints independently.
    u=min(psat(278.15+i*.25)*exp(Z1+E1/R*(1/(278.15+(i+1)*.25)-1/298.15))
          for i in range(460))
    return CAP*u/((1-EXT)*(1-EXT+u))


def summary():
    assert lower_water()>13.75
    at=defaultdict(list)
    for r in rows('slices.csv'):at[r['design'],int(r['model'])].append(r)
    z={r['design']:r for r in rows('settings.csv')}
    for q in rows('assay.csv'):
        if q['cells']!=28 or q['k_relative']!=1:continue
        d,v=q['design'],int(q['model'])
        p=z[d]['three_high']
        cuts=at[d,v]
        main=[r for r in cuts if r['minimum_kPa']>=p]
        def purity(x):
            c=sum(r['CO2_mol'] for r in x)
            i=sum(r['inert_mol'] for r in x)
            return c/(c+i) if c+i>0. else None
        reject=sum(s['CO2_mol'] for s in cuts if purity([s])<.995)
        room=q['Y']*(1/.995-1.)-q['i']
        yield dict(design=d,model=v,first_dry=purity(cuts[:1]),
                   high_dry=purity(main),composite_dry=purity(cuts),
                   rejected_carbon_mol_kg=reject,after_discard=(q['Y']-reject)/q['feed'],
                   closure_adjusted_recovery=(q['Y']-q['err'])/q['feed'],
                   extra_CO2_loss_mol_kg=q['Y']-q['err']-.745*q['feed'],
                   extra_inert_mol_kg=room,
                   extra_air_mL_10g_at_25C_100kPa=room*.01*R*298.15/100.*1e6)


if __name__=='__main__':
    print('Saturation inventory floor',lower_water())
    save(HERE/'purity.csv',summary())
