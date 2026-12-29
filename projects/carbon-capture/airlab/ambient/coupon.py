"""Diagnostic headspace sensitivity using the selected 165 C improved response."""
from math import exp, log
from common import B, CAPTURE, FINANCE, K, MC, R, T, write
from humidity import FULL, P0
from plate import DH, MASS, N, CAP, START, P50, VOID, VELO, COLD, turns, sunlight
from weather import annual

def replay():
    hot = 438.15
    q = START*.155
    p = P50 * (q/(CAP-q))**(1/N) * exp(DH*1000/R*(1/T-1/hot))
    heat = DH*(START-q)+.2*45+.2*(1.4+2.4/MASS)*(hot-T)
    pref = sunlight(next(a for site, a in annual() if site=='phoenix'), hot)
    s = .01
    for added in (0., 5., 10., 15., 20., 25., 30., 35., 40., 45.):
        v = VOID + added*1e-6/.010  # m3/kg, 10 g coupon
        holdup = p*v/(R*hot)
        y = START-q-holdup
        dry = y/(y+1000*v/(R*T)) if y>0 else 0.
        feasible = y > 0 and dry >= .995
        row = dict(added_hot_mL=added, total_hot_mL=v*1.e4, target_kPa=p/1000,
                   hot_solid_mmol=10*q, gas_at_cut_mmol=10*holdup,
                   usable_mmol=10*max(0., y), usable_g=10*max(0.,y)*MC,
                   modeled_dry_fraction=dry if y>0 else None, heat_kJ=heat*.010,
                   volume_limit_for_nonzero_mL=(START-q)*R*hot/p*1.e4,
                   valid_yield_and_purity=int(feasible))
        if feasible:
            t = max(MASS*y*R*T/(P0*CAPTURE*VELO*3600),
                    9.452968174/60 * log(1+y/(COLD-START))/log(2))
            n = turns(pref, heat*MASS, t)
            m = n * MASS * y * MC
            purge = 1.e5*v*(1-s+s*log(s))/(.5*3600*MC*y)
            fan = 2*R*T/(P0*CAPTURE*.65*3600*MC)
            comp = K*(FULL-log(p/P0))/.8
            c = (purge+fan+comp)*.0851 + .30*MASS*1000*max(1/5,n/25000)/m
            row.update(kg_m2_y=m, pump_kWh_t=purge, power_and_media_USD_t=c,
                       max_equipment_USD_m2=m*(B-c)/(1000*(FINANCE+.02)))
        yield row

if __name__ == '__main__':
    write('coupon.csv', replay())
