"""Check whether re-tuning both solid temperatures reverses the tandem decision."""
import csv
from math import log,log1p
from cost import HERE, K, HEAT, STEAM, ANNUITY, FLOW, TARGET, pressure, charge
from staged import R, MASS, Q, SPEED, split, contact, saturation
from drying import SPEC, CO2
from tandem import Film, Pinch, membranes
from utilities import account
from optimize import PENALTY
from burden import LABOR, EXTRA, MEMBRANE, MODULE
from search import MAX_GAS
from report import write

with (HERE/'states.csv').open() as f:
    states=list(csv.DictReader(f))
    FUG={(int(x['temp']),int(x['bar'])):float(x['fugacity']) for x in states}
    DENSITY={(int(x['temp']),int(x['bar'])):float(x['mol_L']) for x in states}


def prepare(p,z,count,thick=5.,external=0.):
    film=Film(thickness=5.)
    d=membranes(p,z,t=20.,tail_ppm=2000.,lo=film,hi=Film(thickness=thick,external=external),n=512)
    split.cache_clear()
    mean=split(count,95,z,True,CO2-d['feed_co2'],d['gross'],d['tail_water'])[0]/95
    fa,pa=d['feed_m2'],d['product_m2']
    package=pressure(p,SPEC)
    base=(LABOR+package['power']+(pa+fa)*MEMBRANE+
          (package['compression']+ANNUITY*(MODULE*fa+200*pa))*(1+EXTRA))
    return d,mean,base,package['power']


def rate(p,z,a,t,terms,returned=0.,installed=500.,penalty=PENALTY):
    if z*p/(1+z)>=saturation(t+273.15):
        return None
    d,mean,base,power=terms
    h=R*(log(FUG[t,p]/.64)+mean)/(1/(273.15+a)-1/(273.15+t))
    gross=d['gross']
    returned_mol=returned*2.125*DENSITY[t,p]
    if returned_mol+Q>=3.:
        return None
    react=K*gross*(h+47*z)*(1+returned_mol/Q)
    duty=react*.0036/FLOW
    if duty>=STEAM+MAX_GAS:
        return None
    mass=MASS*gross
    cap=1.5*mass
    increment=cap*(t-a)*.0036/FLOW
    hi=min(1.,(STEAM+MAX_GAS-duty)/increment)
    if hi<=.001:
        return None
    hot,cold=151.04-t,a-30
    factor=1000/(143.1*mass)
    tar,tdr=factor*react/cold,factor*react/hot
    extra=sum(contact(tar,tdr,(Q+returned_mol)/3.,cold=273.15+a,hot=273.15+t))-tar-tdr
    media=sum(charge(mass,SPEC).values())
    def score(v):
        u=cap*(1/v-1)
        dt=v*(t-a)
        heat=duty+increment*v
        rated=react*(1/hot+1/cold)+cap*(log1p(dt/hot)+log1p(dt/cold))+u
        sec=max(SPEED,extra+(rated+u)*factor)
        subtotal=(base+media*sec+rated*installed*ANNUITY*(1+EXTRA)+
                  HEAT*max(0.,heat-STEAM))
        return subtotal+heat*penalty,v,subtotal,sec,heat,rated
    # Coarse scan including steam and heat limits, with local refinement.
    options=[score(hi)]+[score(k/100) for k in range(1,101) if k/100<hi]
    kink=(STEAM-duty)/increment
    if .001<kink<hi:
        options.append(score(kink))
    winner=min(options)
    l,u=max(.001,winner[1]-.01),min(hi,winner[1]+.01)
    for _ in range(22):
        m=(2*l+u)/3
        n=(l+2*u)/3
        y1,y2=score(m),score(n)
        winner=min(winner,y1,y2)
        if y1<y2:
            u=n
        else:
            l=m
    _,v,subtotal,sec,heat,rated=winner
    x=dict(d,partial=subtotal,power=power,heat_GJ_t=heat)
    cooling=account(x,t=20.)
    return dict(cold=a,hot=t,bar=p,z=z,h=h,recovery=1-v,heat=heat,seconds=sec,UA=rated,
                capture=d['capture'],partial=subtotal,shared=cooling['shared'],
                cooling=cooling['including_cooling'],remaining=TARGET-cooling['including_cooling'])


def explore():
    for count in (5,12):
        for z in (.028,.032,.0352,.036,.040,.045,.050):
            ok=0
            best=None
            for p in range(15,71):
                try:
                    q=prepare(p,z,count)
                except Pinch:
                    continue
                for a in range(32,51):
                    for t in range(125,151):
                        x=rate(p,z,a,t,q)
                        if x is not None:
                            ok+=1
                            if best is None or x['cooling']<best['cooling']:
                                best=x
            if best:
                yield dict(stages=count,eligible=ok,**best)


if __name__=='__main__':
    check=rate(28,.036,40,140,prepare(28,.036,5))
    assert abs(check['cooling']-8.27113472)<.0002,check
    write('temperatures.csv',explore())
