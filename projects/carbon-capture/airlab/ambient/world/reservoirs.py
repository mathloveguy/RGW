"""Closed-cycle work accounting on a changing sequence of weather reservoirs."""
from math import log
from weather_io import traces, output, B, G, R, K, T, X, MC, P_ATM

# Occupancy swing ceilings in mol/kg. Hc and Hw are energy centering terms in J/mol.
CARDS = {'Fiban scenario': (.84,20.,60000.,2000.),
         '218 scenario': (2.921346294,1.616980805,114505.578,2000.)}
POWER = 58.50

def falls(x):
    # Closed trajectory. Sum of positive falls equals half the total variation.
    return sum(max(0.,x[i-1]-now) for i,now in enumerate(x))

def yearly(meta, a):
    elig = [h for h in a if 5<=h.c<=45 and .05<=h.rh<=.95]
    p0 = max(X*(h.p-h.rh*h.ps) for h in elig)
    L = log(P_ATM/p0)
    full = L + G/K
    assert POWER*K*full/1000>B
    beta = [1/h.k-1/T for h in elig]
    v = [log(h.rh) for h in elig]
    var = falls(beta)
    basis = [-(log(h.k/T)+T/h.k-1)/R for h in elig]
    for name,(q,w,hc,hw) in CARDS.items():
        x = [hc*b/R+37.*k for b,k in zip(beta,basis)]
        z = [a+hw*b/R+75.3*k for a,b,k in zip(v,beta,basis)]
        carbon,water = q*falls(x), w*falls(z)
        per_100 = 100000*var/R
        # Fixed-ratio exchange example expressed per mol/kg of carbon swing.
        switched = falls([u-8*h for u,h in zip(x,z)])
        e = carbon+water
        grant = B - POWER*G/1000
        def value(energy, lift, room):
            return 5*energy*MC*room/(1000*lift)
        threshold = .30*1000*full/(5*B*MC)
        yield dict(**meta, medium=name, eligible=len(elig), max_inlet_Pa=p0,
                   RH_log_fall=falls(v), RH_only_molRT_kg=w*falls(v),
                   carbon_molRT_kg=carbon, water_molRT_kg=water,
                   extra_per_100kJ_kg=per_100, coupled_log_fall_for_8=switched,
                   coupled_to_RH_only_ratio=switched/(8*falls(v)),
                   linked_C_mol_kg=min(q,w/8),
                   linked_full_5y_USD_kg_if_D100=value(min(q,w/8)*switched+per_100,full,B),
                   E_if_D_100kJ_kg=e+per_100,
                   ATM_5y_USD_kg_if_D0=value(e,L,grant),
                   ATM_5y_USD_kg_if_D100=value(e+per_100,L,grant),
                   full_5y_USD_kg_if_D0=value(e,full,B),
                   full_5y_USD_kg_if_D100=value(e+per_100,full,B),
                   full_5y_USD_kg_if_D300=value(e+3*per_100,full,B),
                   D_kJ_kg_needed_for_30c_full=max(0.,100*(threshold-e)/per_100))

if __name__=='__main__':
    output('envelope.csv', (r for meta, a in traces() for r in yearly(meta,a)))
