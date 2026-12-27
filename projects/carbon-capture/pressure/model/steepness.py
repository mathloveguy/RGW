"""Stress the $300/kW/K, 12-section, wet 66 bar budget against finite cooperative slopes."""
from math import atanh, log, tanh, exp, isclose
from sorbate import COLD, HOT, Z, DRY, WET, prepare, Q, LIFT, water_heat
from cost import charge, TARGET, M, STEAM, K
from staged import MASS, contact
from search import MAX_GAS
from temperatures import rate
from drying import SPEC
from utilities import AUX, COOLING_DUTY

TERMS = prepare(66,Z,12)
FEED,MEAN,BASE,POWER = TERMS
GROSS = FEED['gross']
MASS_FLOW = MASS*GROSS
MEDIA = sum(charge(MASS_FLOW,SPEC).values())
EXPENSE = AUX/COOLING_DUTY
H_LIMIT = (STEAM+MAX_GAS)*M/GROSS-47*Z
NOMINAL = -2*log(.8)
OLD = LIFT*(log(DRY)+MEAN+NOMINAL)


def physical(n,ratio=1.,f=WET):
    """At infinite bed contact and perfect sensible recovery. H in kJ/mol."""
    b = 4*atanh(Q/3)/n
    return LIFT*(log(f*ratio)+MEAN+b)


def measured_shape(b,dx=4,dq=.10):
    """Upper swing bound on horizontal translations of the dry dmpn 40 C shape.

    Read the upper black 40 C interpolation in Milner SI Fig. S7, 1280 x 621 px.
    Treat points independently within ±dx px and ±dq mol/kg. x=970 is 1 bar.
    The upper endpoint is restricted to the measured span ending at the last
    datum. Require monotonicity only. The first interval starts at zero loading.
    """
    x = [611,628,641,658,671,679,686,696,704,709,721,731,739,747,761,
         772,782,799,818,829,840,850,867,880,902,918,938,953,962,970]
    y = [505.5,498.5,490,471,439.5,409,379.5,338,312.5,298.5,267.5,252.5,242,
         233,219,211,203,190.5,181,174.5,167.5,159.5,149.5,140,125,113,97,83,74.5,66.5]
    q = [(523.7-u)/121.1 for u in y]
    assert len(x)==len(y)
    span = b*171.2/log(10)
    upper = q[0]+dq
    for i in range(1,len(q)):
        # If i is the first marker at or above the rich endpoint,
        # then x_rich >= x[i-1]-dx and x_lean = x_rich-span.
        # All markers satisfying this inequality lie at/below x_lean.
        lower = max([0.]+[a-dq for j,a in zip(x,q) if j+dx<=x[i-1]-dx-span])
        upper = max(upper,q[i]+dq-lower)
    return upper


def point(h,n,ratio=1.,f=WET,original=False,water=47.):
    """Symmetric Hill step, transition centered optimally for fixed log headroom."""
    b = h/LIFT-log(f*ratio)-MEAN
    if original:
        assert h == OLD
        dq = 3*(1/(1+.8**n)-1/(1+exp(n*(b-NOMINAL/2))))
    else:
        dq = 3*tanh(n*b/4)
    effective = h+(water-47)*Z
    if dq <= Q or effective>=H_LIMIT:
        return (float('inf'),)
    # Existing cost optimizer is used at the same new mean isostere.
    # Adding contact time shifts every feasible cost by the same lot charge
    # because contact alone is longer than the 360 s cycle floor.
    terms = FEED, MEAN+(effective-OLD)/LIFT, BASE, POWER
    row = rate(66,Z,34,145,terms,0.,300.,EXPENSE)
    if not row:
        return (float('inf'),)
    assert isclose(effective,row['h'])
    heat = K*GROSS*(h+water*Z)*1000/(143.1*MASS_FLOW)
    def hold(capacity):
        return sum(contact(heat/4,heat/6.04,Q/capacity,cold=COLD,hot=HOT))
    ideal = hold(3)
    assert ideal > 360
    extra = hold(dq)-ideal
    sec = row['seconds']+extra
    return (row['shared']+.25+MEDIA*extra, h, b, dq, sec, sec*MASS_FLOW/1000)


def best(n,ratio=1.,f=WET,retain=True,water=47.):
    lo = max(physical(n,ratio,f),LIFT*(log(f*ratio)+MEAN+(NOMINAL if retain else 0)))
    hi = H_LIMIT-(water-47)*Z
    if lo>=hi:
        return (float('inf'),)
    dh = (hi-lo)/64
    vals = [point(lo+i*dh,n,ratio,f,water=water) for i in range(64)]
    win = min(vals)
    i = vals.index(win)
    if not win[0]<float('inf'):
        return win
    x,y = lo+max(0,i-1)*dh, lo+(i+1)*dh
    for _ in range(25):
        a,b = (2*x+y)/3,(x+2*y)/3
        v,w = point(a,n,ratio,f,water=water),point(b,n,ratio,f,water=water)
        win = min(win,v,w)
        if v < w:
            y=b
        else:
            x=a
    return win


def main():
    print('H ceiling, lift, nominal $5.787 H',H_LIMIT,LIFT,OLD)
    print('required excess logarithmic budget, wet n minimum')
    budget = H_LIMIT/LIFT-log(WET)-MEAN
    print(budget,4*atanh(Q/3)/budget)
    lo,hi = 0.,4.
    for _ in range(48):
        mid = (lo+hi)/2
        if measured_shape(mid)<Q:
            lo = mid
        else:
            hi = mid
    print('dmpn-shape upper at nominal and maximum B, B and H needed',
          measured_shape(NOMINAL),measured_shape(budget),lo,LIFT*(log(WET)+MEAN+lo))
    assert measured_shape(budget)<Q and lo>budget
    print('n, equilibrium H needed, max hysteresis, fixed step dry and wet USD/t, wet optimized USD/t, H, B, dq, sec, t active')
    for n in (4.76,5,6,8,10,11,12,14,15,20,25,30,50,100):
        f0 = point(OLD,n,1.,DRY,True)
        f1 = point(OLD,n,1.,WET,True)
        print(n,*[round(y,5) for y in (physical(n),exp(budget-4*atanh(Q/3)/n),f0[0],f1[0],*best(n))])
    for n in (12,15,20,50,100):
        print('hysteresis ratio and USD/t at n',n,[(v,round(best(n,v)[0],5)) for v in (1.,1.05,1.1,1.2,1.3,1.5,2.)])
    hw = water_heat()
    print('wet CO2, water H =',hw,'kJ/mol. n, hysteresis ratio, BEFORE unpriced USD/t, room, Hc, B, dq, sec, t active')
    for n in (10,12,14,15,20,100):
        for r in (1.,1.05,1.1):
            cost,*rest = best(n,r,water=hw)
            print(n,r,*[round(y,5) for y in (cost-.25,TARGET+.25-cost,*rest)])
    assert isclose(point(OLD,12,1.,DRY,True)[0],5.8904544538,abs_tol=1e-8)
    assert isclose(point(OLD,12,1.,WET,True)[0],5.8635595551,abs_tol=1e-8)
    assert isclose(rate(66,Z,34,145,TERMS,0.,300.,EXPENSE)['shared']+.25,5.78729385,abs_tol=1e-8)


if __name__ == '__main__':
    main()
