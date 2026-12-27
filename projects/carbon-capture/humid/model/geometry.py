"""Optimistic uniform-slab feasibility check. No mechanical design assumed."""
from math import sqrt
from cost import SURFACE, ANNUITY, LOW, TARGET
from burden import EXTRA
from staged import MASS, contact
from optimize import candidate


def limits(x, k, rho=320., price=500., active_only=False):
    # d is full plate spacing. Even treating both faces as available, the
    # area of partitions is at least V/d. For uniform volumetric heat
    # production with both walls isothermal, Tmean-Twall = q''' d^2/(12 k).
    # Thus A >= max(V/d, G d/(6 k)), minimized at their crossing.
    area_price = SURFACE*LOW.install
    inventory = x['inventory']
    g = 1000*x['UA']
    if active_only:
        r=x['recovery']
        rec=1000*MASS*x['gross']*1.5*r/(1-r)
        inventory=(g+rec)/143.1
    u = area_price*1000/price
    nominal = g/u
    volume = inventory/rho
    kmin = g*volume/(6*nominal**2)
    best_d = sqrt(6*k*volume/g)
    amin = volume/best_d
    cost = amin*area_price*ANNUITY
    budget_area = ((TARGET-x['partial'])/(1+EXTRA)+x['thermal'])/ANNUITY/area_price
    return dict(k=k, k_min_for_nominal=kmin, U=u, area=nominal,
                d_mm=1000*best_d, area_bound=amin, annualized=cost,
                installed_price_budget=((TARGET-x['partial'])/(1+EXTRA)+x['thermal'])/ANNUITY/amin,
                k_min_with_budget=g*volume/(6*budget_area**2),
                partial=x['partial']+(cost-x['thermal'])*(1+EXTRA))


if __name__=='__main__':
    print('minimum contact times',contact(0.,0.,2.42/3.))
    for n,p in ((5,28),(12,32)):
        x=candidate(p,.036,20.,n,divisions=4096)
        print(n,p,x['inventory'],x['UA'],x['thermal'],x['duration'])
        print('active mass only',limits(x,.56,active_only=True))
        for k in (.10,.56,1.):
            print(*(f'{a}={v:.4f}' for a,v in limits(x,k).items()))
