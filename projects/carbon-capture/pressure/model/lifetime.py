"""Exact, discounted discrete purchases at the earlier of cycle and calendar limits."""
from math import ceil, expm1, log1p
from common import ANNUAL, RECOVERY, HOURS, WACC, TARGET, OWN, write
from temperatures import prepare, rate, MASS
from utilities import COOLING_DUTY, AUX

RATE=log1p(WACC)
YEAR=HOURS*3600


def renew(years):
    """Replacement count and present multiplier after first fill. No salvage at year 30."""
    n=max(0,ceil(30/years-1.e-10)-1)
    return n,-expm1(-n*RATE*years)/expm1(RATE*years)


def cost(kg,seconds,cycles,price=6.,calendar=10.):
    life=min(calendar,cycles*seconds/YEAR)
    n,discount=renew(life)
    first=kg*price*RECOVERY/ANNUAL
    return life,n,first,first*discount


def reference():
    terms=prepare(66,.0352,12)
    x=rate(66,.0352,34,145,terms,0.,300.,AUX/COOLING_DUTY)
    kg=MASS*terms[0]['gross']*x['seconds']
    life,n,first,rest=cost(kg,x['seconds'],1.e9)
    return x['seconds'],kg,x['shared']-first-rest


def repeated():
    period,kg,fixed=reference()
    for cycles in (1000,10000,50000,100000,120000,150000,200000,210000,220000,231914,450000,600000):
        life,n,first,other=cost(kg,period,cycles)
        total=fixed+first+other
        yield dict(cycles=cycles,hours_to_count=cycles*period/3600,paid_life_y=life,
                   renewals=n,initial=first,replacements=other,subtotal=total,
                   remaining=TARGET-total,installed_room=(TARGET-total)/OWN)


if __name__=='__main__':
    write('lifetime',repeated())
