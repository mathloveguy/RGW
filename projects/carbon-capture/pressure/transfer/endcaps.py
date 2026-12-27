"""Low-end purge, startup, high-end incipient release and residence checks."""
from pair import (H,L,V,CO,TC,TH,Z,Q,enthalpy,mol,bar,E,step,G,heat,cuts,
                  params,tail,heats,weights,gross,cp,CO2,energy,shift)
from steps import run, endpoint
from cost import M,ELEC
from front import ldf
from staged import contact
from math import log,exp
from utilities import AUX, COOLING_DUTY

def avg(values):
    return sum(w*x for w,x in zip(weights,values))

def startup():
    n=L+Q
    for j in range(1,5):
        print('cold-heel charge',j,'hot pressure',bar(n,TH),'excess after 66 bar',n-H)
        if n>=H: break
        lo,hi=1,66
        for _ in range(50):
            p=(lo+hi)/2
            if mol(p,TH)+mol(p,TC)<n+L:lo=p
            else:hi=p
        n=mol(p,TC)+Q
        print('paired isothermal contact',j,p,n-Q)
    for extra in (Q,3.,3-Q,.003*H):
        print('max V (L/kg) to spend',extra,'on pressure lift', V*1.e3*extra/(H-L))

def purge():
    # Charge 300 ppm to retained air, no sorption, O2 leak or membrane backflux.
    max_air=Q/gross*.0003/.9995
    inert=[1-sum(tail(k,*params)) for k in cuts]
    ideal_n=V*100/(.008314462618*TC)
    print('low gas ideal, unpurged inert min avg max, max inert',ideal_n,
          *(x*ideal_n for x in (min(inert),avg(inert),max(inert))),max_air)
    renew=[log(i*ideal_n/max_air) for i in inert]
    print('mixed void replacements min avg max',min(renew),avg(renew),max(renew))
    print('extra CO2 after spending 1 plug, % sales',100*(avg(renew)-1)*ideal_n/(Q/gross))
    print('max mixed fraction after plug',max_air/ideal_n)
    # Required hold pressure at the last low-pressure portion.
    r=max_air/ideal_n/avg(inert)
    ideal=V*100*(1-r+r*log(r))
    kwh=ideal*gross/Q/M/.0036
    print('isolated isothermal evacuation lower stress',r,ideal,kwh,
          kwh*(ELEC+.0036*AUX/COOLING_DUTY))

def onset(frac=0.):
    # Freeze loaded state except for the fraction forced off the hot endpoint.
    d=H*frac
    n=H-d
    for k,h in zip(cuts,heats):
        gap=G-d*(h+47*Z)
        target=E(n,TH)-gap
        t=shift(n,TH,-gap)
        ads=enthalpy(H,TH)-h
        lo,hi=0.,.25
        for _ in range(36):
            delta=(lo+hi)/2
            internal=E(n+delta,step(n+delta,h))-delta*ads
            if internal<target: lo=delta
            else: hi=delta
        actual=step(n+delta,h) if delta>1.e-7 else t
        print(k,'dT over, early release, pressure',round(t-step(n,h),3),round(delta,5),
              round(bar(n+delta,actual),4))

def kinetic(frac=0.,seconds=.5,c_ads=None,feeds=()):
    # Stress only: if the project LDF rate continues across conditioning,
    # driving target stays at the full uptake / lean value while crossing.
    ds=frac*H
    t_a=lambda t: -1/log(1-ldf(t,1.,.5,.000525)[0])
    extra_a,extra_d=[],[]
    for h in heats:
        _,rx,rc=endpoint(h,ds,c_ads)
        ca,cd=contact(rc*1000/(4*143.1),rx*1000/(6.04*143.1),(Q+ds)/3,
                      cold=TC,hot=TH)
        decay_a=exp(-ca/t_a(TC))
        decay_d=exp(-cd/t_a(TH))
        loaded=3*(1-decay_a)/(1-decay_a*decay_d)
        lean=loaded*decay_d
        assert abs(loaded-lean-Q-ds)<1.e-6
        # Only pressure contacts, ignoring residence during sensible recovery.
        path=run(h,.001,.5,ds,return_path=True,c_ads=c_ads,feeds=feeds)
        a=(3-loaded)*(1-exp(-sum(seconds/t_a((high+low)/2) for n,m,t,t2,high,low,delta in path)))
        b=lean*(1-exp(-sum(seconds/t_a((t+t2)/2) for n,m,t,t2,high,low,delta in path)))
        extra_a.append(a)
        extra_d.append(b)
    print('periodic departure if pressure contacts alone continue the LDF proxy',
          avg(extra_a),avg(extra_d), 'vs D',ds)

if __name__=='__main__':
    startup()
    purge()
    onset(0.)
    onset(.0023)
    kinetic(0.)
    kinetic(.0023)
    from boost import plan
    for f in [.001,.003]:
        kinetic(f,c_ads='law',feeds=plan([(125,145,130),(105,130,110),(90,110,95)]))
