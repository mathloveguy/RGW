"""Check dry pressure trajectories, mass, heat, entropy and onset by intermediate states."""
from math import log
from pair import (V,CO,DmolarT_INPUTS,L,H,Z,Q,TC,TH,cp,G,energy,enthalpy,heats,
                  weights,donor,E,bar,step,shift,saturation)
from steps import run, endpoint, cap
from boost import plan

def entropy(n,t):
    CO.update(DmolarT_INPUTS,n/V,t)
    return cp*log(t/TC)+n*CO.smolar()/1000

def check(f,bisect=2,c_ads=None,feeds=()):
    d=H*f
    def avg(keys): return sum(w*x for w,x in zip(weights,keys))
    def threshold(h):
        add,rxh,rxl=endpoint(h,d,c_ads)
        gate=step(H-d,h)
        return E(H-d,TH)-E(H-d,gate)+add.energy(TH)-add.energy(gate)+rxh-Q*(h+47*Z)
    onset=avg([threshold(h) for h in heats])
    print('fraction, frozen-trim threshold kJ/kg, budget',f,onset,G)
    print('closed-vessel reaction correction in high and low legs (kJ/kg)',
          energy(H,TH)-energy(H-d,TH)-d*enthalpy(H,TH),
          energy(L+d,TC)-energy(L,TC)-d*enthalpy(L,TC))
    adv=dew=pressure=s=1.e6
    masserr=heaterr=0.
    for h in heats:
        path=run(h,d=d,return_path=True,c_ads=c_ads,feeds=feeds)
        add,*_=endpoint(h,d,c_ads)
        masserr=max(masserr,abs(sum(n-m for n,m,*rest in path)+d+L-H))
        for n,m,t,t2,high,low,dp in path:
            u=E(n,t)+E(m-d,low)+add.energy(low)
            s0=entropy(n,t)+entropy(m-d,low)
            heaterr=max(heaterr,abs(E(m,t2)+E(n-d,high)+add.energy(high)-u))
            for r in range(bisect+1):
                q=(n-m)*r/bisect
                x,y=n-q,m+q-d
                hot,_=donor(n,t,x)
                cold=low
                for i in range(3):
                    cold+=(u-E(x,hot)-E(y,cold)-add.energy(cold))/(cap(y,cold)+add.cap(cold))
                adv=min(adv,hot-step(x,h),step(y,h)-cold)
                dew=min(dew,saturation(cold)-Z/(1+Z)*bar(y,cold),saturation(hot)-Z/(1+Z)*bar(x,hot))
                pressure=min(pressure,bar(x,hot)-bar(y,cold))
                if r>0:
                    mid=(cold+low)/2
                    ds=(cold-low)/6*(add.cap(low)/low+4*add.cap(mid)/mid+add.cap(cold)/cold)
                    s=min(s,entropy(x,hot)+entropy(y,cold)+ds-s0)
    print('max mol/kg residual, max contact kJ/kg residual',masserr,heaterr)
    print('min phase clearance K, ideal vapor margin bar, pressure bar, entropy increase kJ/kg/K',adv,dew,pressure,s)
    assert adv>.499999 and dew>0. and pressure>.0009999 and s>0.

if __name__=='__main__':
    for f in [0.,.0023]:
        check(f)
    for f in [.001,.004]: check(f,c_ads='law',feeds=plan([(125,145,130),(105,130,110),(90,110,95)]))
