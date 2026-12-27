"""Check the allocation on saved duties, without importing the optimization code.

Usage: python3 allocation_check.py duties.csv allocation.csv
All pressure-drop and investment assumptions are left to the dispatch model.
"""
import csv
from math import log
import sys

# Average raw gas heat-capacity rate from the inlet composition and 160–40 C enthalpies.
FLOW = 1181467*.95/8760
CP = (.3075*4.8338043+.0595*4.0902706+.6052*3.5056079+.0278*3.5877943)
CP *= FLOW*1e6/(44.0095*.3075*.95*3600*120)


def audit(duty, row):
    C = 1.5*float(duty['kg'])/float(duty['period'])
    D = 145-float(duty['adsorb'])
    c = float(duty['cold_lmtd'])
    gamma = float(duty['gamma'])
    s = float(row['steam_span'])
    k = float(row['weight'])
    a = int(row['legs'])
    r = CP/C
    b = r*float(row['drop'])
    budget = float(duty['free_s'])*gamma/1500
    last = D*(1-float(duty['recovery']))+1.e-6
    # Uniform positive margin certifies the steam-span feasibility bisection
    # on this duty for drops up to 60 K. Negative values are inconclusive.
    margin = a*D/(last+60*r)**2-(1/6.04+1/c)

    # Work in u=s+x instead of x. Compute the integrals after removing both
    # derivative terms as boundary logs. No inverse-LMTD implementation.
    def z(u):
        low = max(0.,b+u-D)
        high = min(b,u-s,r*(10+u))
        return min(high,max(low,(15+u-k*s)/(1/r+k)))

    R = -log((s+b)/s)
    G = -r*log((15+D-b/r)/(15+s))
    pts = [tuple(map(float,p.split('/'))) for p in row['knots'].split()]
    assert max(abs(v-z(x+s)) for x,v in pts)<2e-7
    # Rounded knots are only quadrature split points. Evaluate z afresh.
    cuts = [s]+[s+x for x,v in pts[1:-1]]+[D]
    resolution = 4096
    for left,right in zip(cuts,cuts[1:]):
        dr = dg = 0.
        for i in range(resolution+1):
            u = left+(right-left)*i/resolution
            v = z(u)
            factor = 1 if i in (0,resolution) else 4 if i%2 else 2
            dr += factor/(s+v)
            dg += factor/(15+u-v/r)
        R += dr*(right-left)/(3*resolution)
        G += r*dg*(right-left)/(3*resolution)
    T = a*R+3*G+log((6.04+s)/6.04)+log((s+b+c)/c)
    dual_gap = C*(budget-T)/(a*k*k-3) if a*k*k>3+1e-8 else None
    assert abs(T*1500/gamma-float(row['time_s']))<2e-6
    assert abs(C*G-float(row['gas_UA']))<2e-6
    assert abs(C*R-float(row['rec_UA']))<2e-6
    return C*R,C*G,T*1500/gamma,dual_gap,margin


if __name__=='__main__':
    with open(sys.argv[1]) as f:
        duties = {row['case']:row for row in csv.DictReader(f)}
    with open(sys.argv[2]) as f:
        print('case unit recovery_UA gas_UA seconds estimated_gap_UA time_margin')
        for row in csv.DictReader(f):
            print(row['case'],row['unit'],*audit(duties[row['case']],row))
