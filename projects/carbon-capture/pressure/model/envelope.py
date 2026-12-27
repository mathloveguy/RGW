"""Optimistic interval costs conditional on the published architecture. See BOUND.md."""
from functools import lru_cache
from math import ceil, log, log1p, sqrt
from common import OWN, HEAT, STEAM, FLOW, M, K, write, ELEC, ANNUITY
from plant import Train, Z, COOL, LIMIT, LABOR, FUG, R, split, SPEC, pressure, contact_time
from lifetime import cost
from switching import switching
from vessel import bare, LB_M3, CHEAP
from utilities import KILN, DENSE

# Discounted media floor. Give all lots a full ten calendar years.
MEDIA=sum(cost(1.,1300.,1.e9)[-2:])
MEAN=split(12,95,0.,True)[0]/95
COLD_MIN=32
COLD_MAX=50
HOT_MIN=125
HOT_MAX=150


@lru_cache(None)
def minimum_switch(p,basis,units):
    counts=range(4,101) if units==0 else (units,)
    return min(switching(1200,p,legs=0,basis=basis,units=n)['capital_upkeep'] for n in counts)


def intervals(a,b,step):
    if a==b:
        yield a,b
    for i in range(ceil((b-a)/step-1.e-8)):
        yield a+i*step,min(a+(i+1)*step,b)


def lower(step=1.,dq=.25,qmin=0.,qmax=3.,rho=320.,levels=-1,z=Z,phi=.87,
          branch='lean',shell=1.,units=0,thermal=300.,staff=1.,barrel=True,drive=.8,
          price=6.,gamma=143.1,cycles=True):
    """Outer ranges are continuous. Each relaxation lowers cost or is an explicit condition."""
    best=None
    count=0
    tested=0
    g=1000/gamma
    annual=thermal*OWN
    # Discard cooling of all condensation. Count only the pressure work and terminal enthalpy changes here.
    nonrx=COOL*(KILN+DENSE)
    fixed=staff*LABOR+nonrx
    for p in range(15,70):
        b=pressure(p+1,SPEC)
        compressor=b['power']*(1+.0036*COOL/ELEC)+b['compression']*OWN/ANNUITY
        valves=0. if not branch else min(minimum_switch(j,branch,units) for j in (p,p+1))
        base=fixed+valves+compressor
        # Lower mass from cylindrical stress balance and cheapest in-range unit mass.
        kg_cost=MEDIA*price/6
        m_lb=2*(p-1)*.1/140*LB_M3/rho
        if barrel:
            kg_cost+=shell*m_lb*bare(920000.)/920000.*OWN
        active=g*kg_cost
        link=annual+2*active
        trim=annual+active
        lift=R*(log(phi*p/(drive*drive))+MEAN)
        # A very favorable hot gas density. Pure CO2 Z<=1 assumed here.
        refill=0. if levels<0 else (1000/rho-1)*max(0.,p/(10*R*(HOT_MAX+273.15))-.04)/(levels+1)
        for a0,a1 in intervals(COLD_MIN,COLD_MAX,step):
            for t0,t1 in intervals(HOT_MIN,HOT_MAX,step):
                h=lift/(1/(273.15+a0)-1/(273.15+t1))+47*z
                if h>=LIMIT*M:
                    continue
                cold=a1-30
                hot=151.04-t0
                span=t0-a1
                logs=log1p(span/hot)+log1p(span/cold)
                ua=K*h*(1/cold+1/hot)
                for q0,q1 in intervals(qmin,qmax,dq):
                    tested+=1
                    factor=1+refill/q1
                    duty=h/M*factor
                    if duty>=LIMIT or q0+refill>=3.:
                        continue
                    count+=1
                    mass=K/q1
                    cp=mass*1.5
                    s=cp*span*.0036/FLOW
                    end=min(1.,(LIMIT-duty)/s)
                    u=link*cp
                    # Independent lower bounds for thermal recovery inventory and contact.
                    contact_s=sum(contact_time(a1,t1,(q0+refill)/3.,1.)) if cycles and q0+refill>0 else 0.
                    material=max(mass*contact_s,g*ua*factor)*kg_cost
                    start=base+ua*factor*annual+material+duty*COOL
                    slope=s*COOL+cp*trim*logs
                    kink=(STEAM-duty)/s
                    def f(v):
                        return start+u*(1/v-1)+slope*v+HEAT*max(0.,duty+s*v-STEAM)
                    # Convex cost on both sides of the host heat kink.
                    if kink>=end:
                        v=min(end,sqrt(u/slope))
                    elif kink<=0:
                        v=min(end,sqrt(u/(slope+s*HEAT)))
                    else:
                        v=max(min(kink,sqrt(u/slope)),min(end,sqrt(u/(slope+s*HEAT))))
                    value=f(v)
                    if best is None or value<best[0]:
                        best=value,p,a0,t0,q0,v,duty,material,valves
    if not best:
        return None
    return dict(step=step,dq=dq,eligible=count,tested=tested,cost=best[0],p_low=best[1],a_low=best[2],
                t_low=best[3],q_low=best[4],v=best[5],duty=best[6],bare_media_shell=best[7],valve=best[8])


def sensitivities():
    yield 'coarse',dict(step=1.,dq=.25)
    yield 'half',dict(step=.5,dq=.125)
    yield 'quarter',{}
    yield 'fixed_swing',dict(qmin=2.42,qmax=2.42)
    yield 'fixed_units',dict(units=24)
    yield 'no_valve',dict(branch=None)
    yield 'no_vessel',dict(barrel=False)
    yield 'dense',dict(rho=800.)
    yield 'cheap_both',dict(shell=CHEAP,branch='fob')
    yield 'relaxed_drive',dict(drive=.9)
    yield 'half_staff',dict(staff=.5)
    yield 'fast',dict(gamma=286.2,cycles=False)
    yield 'dry',dict(z=0.)
    yield 'low_water',dict(z=.028)
    yield 'cheap_thermal',dict(thermal=200.)
    yield 'four_transfers',dict(levels=4)
    yield 'isolated',dict(levels=0)
    yield 'eighth',dict(step=.125,dq=.05)


def rows():
    for name,kw in sensitivities():
        params=dict(step=.25,dq=.1)
        params.update(kw)
        result=lower(**params)
        print(name,result and result['cost'],flush=True)
        if result:
            yield dict(case=name,**result)


if __name__=='__main__':
    write('envelope',rows())
