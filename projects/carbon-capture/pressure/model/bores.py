"""Alternative parallel branch counts. Actual bores, common flow resistance and inactive stubs."""
from math import pi,sqrt,ceil
from functools import lru_cache
from common import K,write,OWN
from qualified import HENRY, FACTOR, Film, membranes, henry, Z, P,A,T, Q
from unittest.mock import patch
from candidate import BASE, best, replace, humid, score, DRIVE
from switching import (CV,POWER,FLOW,TORQUE,UPLIFT,purchase,INCH,
                       FEED,TAIL,RAW,RHO_IN,RHO_OUT,excess_fan,switching,renewal,ANNUAL)

# Walworth Class 600 d, L in mm, nominal six through sixteen inches.
ID=(150,201,252,303,334,385)
L=(559,660,787,838,889,991)
N=len(ID)
VEL=30.
COST=[sum(purchase('lean',600,i+2)) for i in range(N)]
AREA=[pi*(d*.001)**2/4 for d in ID]
FLOWCOEFF=[(6.89476/(.0000630902*CV[600][i+2])**2+.25/(a*a))**(-.5) for i,a in enumerate(AREA)]


def flowrate():
    from tandem import C, R_GAS, PRESS, INERT
    with patch('tandem.henry',lambda t:HENRY if t==30 else henry(t)):
        d=membranes.__wrapped__(66,Z,t=20.,tail_ppm=2000,ppm=200,lo=Film(thickness=5.),
                           hi=Film(thickness=5.),enhance=FACTOR,n=1024)
    rate=K/C*R_GAS*307.15/PRESS
    feed=(INERT+d['feed_co2']+d['tail_water']+C*d['gross']*Z)*rate
    tail=(INERT+d['feed_co2']-C*d['gross']+d['tail_water'])*rate
    return feed,tail


INLET,EXIT=flowrate()


@lru_cache(None)
def select(q,mixed=True,limit=VEL):
    """Cost minimum over parallel bores under equal dp, then minimum catalog torque."""
    goal=q/limit
    # Search from the most economical area. Even unrestricted flow requires sum A >= q/v.
    order=sorted(range(N),key=lambda i:COST[i]/AREA[i])
    winner=None

    def search(depth,indices,area,spent):
        nonlocal winner
        if area>=goal:
            g=sum(FLOWCOEFF[i] for i in indices)
            peak=q*max(FLOWCOEFF[i]/AREA[i] for i in indices)/g
            if peak<=limit+1.e-9:
                torque=sum(TORQUE[600][i+2] for i in indices)
                value=(spent,torque,(q/g)**2,tuple(INCH[i+2] for i in indices),peak,
                       area,sum(AREA[i]*L[i]/1000 for i in indices))
                if not winner or value<winner:
                    winner=value
                return
        if depth==N or (winner and spent>=winner[0]):
            return
        i=order[depth]
        if winner and spent+max(0.,goal-area)*COST[i]/AREA[i]>winner[0]+1e-5:
            return
        # At the root this includes the feasible all-one-size solution. With a
        # mix, no member can need >ceil(total q / (A*v)) at a cost optimum.
        for k in range(ceil(goal/AREA[i]),-1,-1):
            if k and not mixed and indices:
                continue
            search(depth+1,indices+[i]*k,area+k*AREA[i],spent+k*COST[i])
    search(0,[],0.,0.)
    return winner


def charge(x,mixed,limit):
    n=x['units']
    sec=x['seconds']
    original=switching(x['volume'],P,0,units=n,cold=x['ta']/sec,hot=x['td']/sec,period=sec)
    ads=original['ads']
    f,e=select(INLET/ads,mixed,limit),select(EXIT/ads,mixed,limit)
    eq=(INLET*f[2]*RHO_IN+EXIT*e[2]*RHO_OUT)/RAW
    def cost(price,torque):
        return n*(price*(UPLIFT*OWN+renewal(7446*3600/sec,1e6)/ANNUAL)
                +torque*pi/(.15*sec*1000)*POWER/FLOW)
    from switching import bank
    old=[bank(q/ads,rho,600,'lean',VEL,.5) for q,rho in [(FEED,RHO_IN),(TAIL,RHO_OUT)]]
    delta=cost(f[0]+e[0],f[1]+e[1])-sum(cost(x[0],x[5]) for x in old)
    delta+=excess_fan(eq)-original['excess_fan']
    def ports(t):
        return '+'.join(f'{t.count(i)}x{i}' for i in sorted(set(t)))
    return dict(inlet=INLET,exit=EXIT,ads=ads,feed=ports(f[3]),tail=ports(e[3]),
        equivalent_pa=eq,max_m_s=max(f[4],e[4]),added=delta,adjusted=x['total']+delta,
        m2=n*(f[5]+e[5]),face_m3=n*(f[6]+e[6]))


def totals():
    wet=humid(drive=DRIVE)
    for limit in (25.,30.,35.,40.):
        for mix in (False,True):
            pool=[]
            for n in range(6,33):
                y=best(counts=[n])
                if y:
                    pool.append(dict(units=n,nominal=y['total'],kg=y['mass'],**charge(y,mix,limit)))
            for kind,x in [('fixed',next(r for r in pool if r['units']==7)),
                           ('resize',min(pool,key=lambda r:r['adjusted']))]:
                yield dict(case=kind,limit=limit,mixed=mix,**x)


def stubs():
    # Iterating an assumed isolated stub volume does not change the priced outer vessel size.
    for length in (0.,.10,.20,.25,.30,.4,.5):
        for limit in (30.,35.):
            v=0.
            for j in range(50):
                x=best(replace(BASE,extra_void=v),counts=[7])
                if x is None:
                    break
                c=charge(x,True,limit)
                target=c['m2']*length*1000/x['mass']
                if abs(target-v)<1e-8:
                    yield dict(length=length,limit=limit,void=v+.02,kg=x['mass'],**c)
                    break
                v=(target+v)*.5
            else:
                print('no fixed point',length,limit)


def budget():
    """Re-solve after a local change. Fixed seven modules and bore rule."""
    from qualified import capacity
    from vessel import steel_GJ_t, LB_M3, KG_LB
    from common import TARGET, ANNUAL as annual, OWN
    specific=steel_GJ_t(1,A,T,1)*annual*1000/(T-A)
    thickness=2*.000525/2*sqrt(1/5)
    heat_per_micron=LB_M3*KG_LB*1.e-6/(thickness*1000)*specific/1.5
    for limit in (30.,35.):
        for name,good,bad in [('void',.02,.06),('retain',1.,.885),('seconds',0.,150.),
                              ('thermal',150.,195.),('price',6.,8.),('turns',210000.,100000.),
                              ('head',20.,32.),('resistance_heat',0.,.2),('shell',BASE.shell,.7),
                              ('order',30.,21.),('drag',0.,500.)]:
            def calc(value):
                b=BASE
                w=humid(drive=DRIVE)
                if name=='order':
                    b=replace(b,clean_swing=capacity(value,DRIVE))
                elif name=='drag':
                    w=humid(drive=DRIVE,drag=value)
                else:
                    b=replace(b,**{name:value})
                x=best(b,w,counts=[7]) if w else None
                if not x: return 1e9
                return charge(x,True,limit)['adjusted']
            assert calc(good)<=TARGET<calc(bad),name
            for _ in range(21):
                mid=(good+bad)/2
                if calc(mid)<=TARGET:
                    good=mid
                else:
                    bad=mid
            yield dict(limit=limit,variable=name,passes=good,fails=bad,
                 price_pass=calc(good),price_fail=calc(bad),
                 steel_equivalent_um=good/heat_per_micron if name=='resistance_heat' else None)


def effects():
    for label,kw,extra in [
          ('new',{},{}),('less_1',dict(retain=.99),{}),('less_5',dict(retain=.95),{}),
          ('less_10',dict(retain=.90),{}),('21e4_shell',{},{}),
          ('reference_shell',dict(shell=1.),{}),('reference_hx',dict(thermal=300.),{}),
          ('both',dict(shell=1.,thermal=300.),{}),
          ('power',{},dict(chill=True)),('dryer',{},dict(drag=500)),
          ('1pct_30s',dict(retain=.99,seconds=30),{}),
          ('foil_10pct',dict(resistance_heat=.1),{}),
          ('extra_void',dict(extra_void=.005),{}),
          ('combined',dict(retain=.99,seconds=30.,fill=1.02/(1/.94+.02)),dict(drag=100)),
          ('all',dict(head=85.,shell=1.,thermal=300.,resistance_heat=.1,
             retain=.95,seconds=30.),dict(chill=True,new_cool=True,drag=500))]:
        w=humid(drive=DRIVE,**extra)
        cfg=replace(BASE,**kw)
        for limit in (30.,35.):
            points=[]
            for n in range(6,33):
                x=best(cfg,w,counts=[n])
                if x:
                    c=charge(x,True,limit)
                    cost=0.
                    if label=='21e4_shell':
                        cost=x['vessel']/OWN*renewal(7446*3600/x['seconds'],210000)/ANNUAL
                    points.append(dict(scenario=label,limit=limit,units=n,nominal=x['total'],
                       additional=c['added'],shell_renewal=cost,total=c['adjusted']+cost,
                       seconds=x['seconds'],kg=x['mass'],ads=c['ads']))
            yield min(points,key=lambda r:r['total'])


if __name__=='__main__':
    write('bores',totals())
    write('stubs',stubs())
    write('mixed_edges',budget())
    write('mixed_cost',effects())
