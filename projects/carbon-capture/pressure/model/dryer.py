"""Vary the sweep humidity and the 30 C product dryer factor at fixed 66 bar."""
from math import exp, log, tanh, isclose
from unittest.mock import patch
import sys
from sorbate import CO2, split, tail, LIFT, FW, WET, DRY, Z, Q, COLD, HOT
from steepness import MEDIA, MASS, K, EXPENSE, rate, contact, TERMS
from tandem import membranes, Film, Pinch, henry
from burden import MEMBRANE, MODULE, ANNUITY, EXTRA
from staged import saturation


# NIST dew-point experiment Table 2 at 303.15 K. MPa, yW, measured enhancement.
DATA = [(1.0003,.0046867,1.1038),(2.0008,.0026054,1.2273),(3.0013,.0019371,1.3689),
        (4.0019,.0016650,1.5689),(5.0055,.0015022,1.7705)]


def spycher(p):
    """Spycher et al. (2003) Tables 1-2 at 30 C with the gas root. p in bar."""
    t,k = 30.,303.15
    rt = 83.14462618*k  # bar cm^3/mol
    a,b = 7.54e7-4.13e4*k,27.8
    def pressure(v):
        return rt/(v-b)-a/(k**.5*v*(v+b))
    lo,hi = 150.,rt/p
    assert 10<=p<=66 and pressure(lo)>p>pressure(hi)
    for _ in range(65):
        v = (lo+hi)/2
        if pressure(v)>p:
            lo = v
        else:
            hi = v
    assert abs(pressure(v)-p)<1e-8
    def phi(bi,ai):
        r = bi/b
        return exp(r*(p*v/rt-1)-log(p*(v-b)/rt)+(2*ai/a-r)*a/(b*rt*k**.5)*log(v/(v+b)))
    phic,phiw = phi(b,a),phi(18.18,7.89e7)
    kw = 10**(-2.209+.03097*t-1.098e-4*t*t+2.048e-7*t**3)*exp(18.1*(p-1)/rt)
    kc = 10**(1.189+.01304*t-5.446e-5*t*t)*exp(32.6*(p-1)/rt)
    A,B = kw/(phiw*p),phic*p/(55.508*kc)
    y = (1-B)/(1/A-B)
    x = B*(1-y)
    return y,p*y/saturation(k),55.508*x/(1-x)/(p*(1-y))


def check_heos():
    import CoolProp.CoolProp as CP
    gas = CP.AbstractState('HEOS','CO2&Water')
    gas.specify_phase(CP.iphase_gas)
    print('p MPa, yW, measured enhancement, forced-gas reciprocal fugacity coefficient')
    for p,y,measured in DATA+[(6.6,.0002,None),(6.6,.00181,None)]:
        gas.set_mole_fractions([1-y,y])
        gas.update(CP.PT_INPUTS,p*1e6,303.15)
        if measured:
            assert abs(10*p*y/saturation(303.15)-measured)<.001
        print(p,y,measured,1/gas.fugacity_coefficient(1))


def case(factor,ppm,drag=0.,n=512,effective=None):
    """Reuse membrane model and heat optimizer. Modulate water heat by section."""
    # Scoped substitution on the uncached function. No project source changes.
    def solubility(c):
        return effective if (effective and c==30.) else henry(c)
    with patch('tandem.henry',solubility):
        d = membranes.__wrapped__(66,Z,t=20.,tail_ppm=ppm,ppm=200,lo=Film(thickness=5.),
                                  hi=Film(thickness=5.,external=drag),enhance=factor,n=n)
    old,_,base,power = TERMS
    fa,pa = d['feed_m2'],d['product_m2']
    base += (fa-old['feed_m2'])*(MEMBRANE+MODULE*ANNUITY*(1+EXTRA))
    base += (pa-old['product_m2'])*(MEMBRANE+200.*ANNUITY*(1+EXTRA))
    args = Z,True,CO2-d['feed_co2'],d['gross'],d['tail_water']
    split.cache_clear()
    area,ends = split(12,95,*args)
    hc = LIFT*(area/95+log(WET/.64))
    hw = sum((j-i)*max(47.,LIFT*log(FW/(.64*tail(j,*args)[1])))
             for i,j in zip((0,)+ends,ends))/95
    mean = area/95+log(WET/DRY)+Z*(hw-47)/LIFT
    x = rate(66,Z,34,145,(d,mean,base,power),0.,300.,EXPENSE)
    if x is None:
        raise Pinch('heat allowance')
    assert isclose(x['h'],hc+Z*(hw-47))
    heat = K*(hc+Z*hw)*1000/(143.1*MASS)
    def hold(capacity):
        return sum(contact(heat/4,heat/6.04,Q/capacity,cold=COLD,hot=HOT))
    assert hold(3.)>360
    def width(order):
        q = 3*tanh(-.5*order*log(.8))
        extra = hold(q)-hold(3.)
        return x['shared']+extra*MEDIA*d['gross']/old['gross']
    return (x['shared'],ppm,fa,pa,100*d['capture'],hc,hw,x['seconds'],width(12.),width(20.))


def screen():
    print('p bar, observed factor, modeled y, factor, dissolved CO2 mol/kg/bar')
    for p,_,observed in DATA:
        print(10*p,observed,*spycher(10*p))
    y,f,k = spycher(66)
    print(66,None,y,f,k)
    # Bracket the change in sign at fixed 2000 ppmv sweep and n=20.
    for drag,allowance in ((39.,.25),(490.,0.)):
        for intervals in (1024,4096):
            costs = [case(f,2000,drag+i,intervals,k)[-1]+allowance for i in (0,1)]
            assert costs[0]<5.84<costs[1]
            print('s/m, allowance, intervals, totals at drag and drag+1',drag,allowance,intervals,*costs)
    print('factor, s/m, $/t sharp, tail ppm, feed m2, product m2, bed capture %, Hc, Hw, seconds, $/t at n=12,20')
    raw = case(1.4,2000)
    assert isclose(raw[0],5.54630,abs_tol=.00001)
    for factor,effective in ((1.4,None),(1.7705,None),(f,k),(2.8,None)):
        ceiling = 200*66/factor
        print('dry-end pinch at ppmv',ceiling)
        for drag in (0.,500.,2000.,5100.):
            vals = []
            for ppm in range(2000,int(ceiling),200):
                try:
                    vals.append(case(factor,ppm,drag,n=128,effective=effective))
                except Pinch:
                    continue
            if not vals:
                print(factor,drag,'no tested feasible case')
                continue
            for ppm in sorted(set((2000,min(vals)[1]))):
                try:
                    row = case(factor,ppm,drag,n=1024,effective=effective)
                    print(factor,drag,*[round(k,5) for k in row])
                except Pinch:
                    print(factor,drag,ppm,'no fine solution')


if __name__=='__main__':
    if '--heos' in sys.argv:
        check_heos()
    screen()
