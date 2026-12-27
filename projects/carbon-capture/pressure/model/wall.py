"""Combined pressure and heat surface. Supply the project's humid/model path as argv[1]."""
import csv
from math import log, log1p
from pathlib import Path
import sys
from vessel import BASE, RATE, LB_M3, KG_LB, ANNUAL, PPI_Q106, NOV, steel_GJ_t

if __name__ == '__main__' and len(sys.argv) > 1:
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))

from temperatures import (prepare, FUG, K, MASS, Q, R, SPEC, Pinch, MAX_GAS, HEAT, STEAM,
                          FLOW, SPEED, charge, contact, saturation, account)
from utilities import AUX, COOLING_DUTY

MEDIA = sum(charge(1., SPEC).values())  # USD/t per kg active
GAMMA = 143.1                          # W/kg/K
COOL = AUX/COOLING_DUTY                # variable USD/GJ
Z_SET = (.028, .032, .0352, .036, .040, .045, .050)


def points():
    """Recalculate the thermal-independent parts once for each candidate."""
    for z in Z_SET:
        for p in range(15, 71):
            try:
                d, mu, fixed, power = prepare(p, z, 12)
            except Pinch:
                continue
            m = MASS*d['gross']
            k = 1000/(GAMMA*m)
            # The variable cooling rate is linear in heat duty at fixed feed.
            base = account(dict(d, partial=fixed, power=power, heat_GJ_t=1.), t=20.)['shared'] - COOL
            for a in range(32, 51):
                for t in range(125, 151):
                    if z*p/(1+z) >= saturation(t+273.15):
                        continue
                    h = R*(log(FUG[t,p]/.64)+mu)/(1/(273.15+a)-1/(273.15+t))
                    q = K*d['gross']*(h+47*z)
                    duty = q*.0036/FLOW
                    if duty >= STEAM + MAX_GAS:
                        continue
                    dh, dc = 151.04-t, a-30
                    ua_reaction = q*(1/dh+1/dc)
                    contact_min = sum(contact(k*q/dc, k*q/dh, Q/3., cold=273.15+a, hot=273.15+t))
                    # NIST integral in kJ/kg/K, averaged over the two bed temperatures.
                    cp = steel_GJ_t(1, a, t, 1) * ANNUAL*1000/(t-a)
                    yield p, z, a, t, m, base, duty, ua_reaction, contact_min, cp


def price(point, fraction=1., stress=140., installed=300., density=320., metal=0.):
    p,z,a,t,m,base,duty,ua_reaction,contact_min,cp = point
    dh,dc,dt = 151.04-t, a-30, t-a
    ratio = 2*(p-1)*.1/stress * LB_M3*KG_LB/density
    cap = m*(1.5 + fraction*ratio*cp)
    swing = cap*dt*.0036/FLOW
    top = min(1., (STEAM+MAX_GAS-duty)/swing)
    factor = 1000/(GAMMA*m)
    # All retained points have contact alone longer than the cycle floor.
    assert contact_min >= SPEED and top > 0
    cost_g = installed*RATE
    cost_m = MEDIA*1000/GAMMA
    metal_rate = metal*ratio*RATE/KG_LB

    def areas(v):
        rec = cap*(1/v-1)
        trim = cap*(log1p(v*dt/dh)+log1p(v*dt/dc))
        ua = rec+trim+ua_reaction
        seconds = contact_min+(2*rec+trim)*factor
        return ua, m*seconds

    # Strict convexity permits bisection using a subgradient.
    def slope(v):
        heating = COOL + (HEAT if duty+swing*v >= STEAM else 0)
        a1, b1 = cost_g, cost_m
        if metal:
            ua,kg = areas(v)
            if kg*metal_rate > ua*cost_g:
                a1, b1 = 0., cost_m+metal_rate*1000/GAMMA
        return (swing*heating - cap*(a1+2*b1)/v**2 +
                cap*(a1+b1)*(dt/(dh+v*dt)+dt/(dc+v*dt)))

    if slope(top) <= 0:
        v = top
    else:
        left, right = 0., top
        for _ in range(46):
            v = (left+right)/2
            if slope(v)>0:
                right=v
            else:
                left=v
        v=(left+right)/2
    ua,kg = areas(v)
    heat = duty+swing*v
    cost = base + max(ua*cost_g, kg*metal_rate) + kg*MEDIA + HEAT*max(0.,heat-STEAM) + COOL*heat
    return dict(fraction=fraction, index_MPa=stress, usd_per_kW_K=installed, bar=p, z=z,
                cold=a, hot=t, recovery=1-v, kg=kg, metal_t=ratio*kg/1000, usd_lb=metal,
                UA=ua, heat=heat, usd_t=cost, room=5.84-cost)


def scenarios():
    for f in (0., .1, .25, .4, .5, .75, 1.):
        yield f, 140., 300., 0.
    for s in (120.7, 275.9):
        yield 1., s, 300., 0.
    for u in (150., 200., 250., 500.):
        yield 1., 140., u, 0.
    for s, cost in ((120.7, 70600/36900), (275.9, 2.75)):
        for u in (0., 150., 300.):
            yield 1., s, u, cost*NOV/PPI_Q106*1.18


def best_price(options, f, stress, u, metal=0.):
    return min((price(x,f,stress,u,metal=metal) for x in options), key=lambda x:x['usd_t'])


def quote_ceiling(options, reserve):
    # Global minimum across grid points, continuous sensible recovery.
    u=200.
    for _ in range(12):
        best=best_price(options,1.,140.,u)
        if abs(best['room']-reserve) < 1e-8:
            return best
        u+=(best['room']-reserve)/(best['UA']*RATE)
        assert u>0.
    raise ArithmeticError("quote did not converge")


def screen():
    pool=list(points())
    reference=[x for x in pool if x[:4] == (66, .0352, 34, 145)]
    assert len(reference)==1 and abs(price(reference[0],0.)['usd_t']-BASE)<1e-7
    assert abs(price(reference[0])['usd_t']-6.48174)<1e-5
    for f,stress,u,metal in scenarios():
        for name, options in [('fixed', reference), ('retuned', pool)]:
            best=best_price(options,f,stress,u,metal)
            yield dict(grid=name, eligible=len(options), **best)
    for reserve in (0., .25, .60):
        for name, options in [('fixed', reference), ('retuned', pool)]:
            yield dict(grid=name+'_ceiling', eligible=len(options), **quote_ceiling(options,reserve))


if __name__=='__main__':
    out=None
    for row in screen():
        if out is None:
            out=csv.DictWriter(sys.stdout,row.keys(),lineterminator='\n')
            out.writeheader()
        out.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
        sys.stdout.flush()
