"""Additional checks on the selected pressure sequence."""
from math import log,exp
from pair import H,G,heats,weights,TC,TH,step,Q,E,donor,bar
from phase import slack
from steps import endpoint,run,cap
from verify import entropy
from front import ldf
from allocate import schedule
from flow import estimate
from staged import contact
from price import gamma,up,down

def verify(grid):
    extra=sum(w*slack(h,H*i/10000,.5) for h,i,w in zip(heats,grid,weights))
    assert extra>=0.
    s=adv=pressure=1.e6
    rmax=0.
    uptake=release=dmean=0.
    for h,i,w in zip(heats,grid,weights):
        d=H*i/10000
        quota=G-slack(h,d,.5)+extra
        path=run(h,d=d,c_ads='law',feeds=schedule,quota=quota,return_path=True)
        add,rh,rl=endpoint(h,d,'law')
        for n,m,t,t2,high,low,dp in path:
            x,y=(n+m)/2,(n+m)/2-d
            hot=donor(n,t,x)[0]
            total=E(n,t)+E(m-d,low)+add.energy(low)
            cold=low
            for _ in range(3):
                cold+=(total-E(x,hot)-E(y,cold)-add.energy(cold))/(cap(y,cold)+add.cap(cold))
            adv=min(adv,hot-step(x,h),step(y,h)-cold)
            pressure=min(pressure,bar(x,hot)-bar(y,cold))
            mid=(high+low)/2
            ds=(high-low)/6*(add.cap(low)/low+4*add.cap(mid)/mid+add.cap(high)/high)
            s=min(s,entropy(m,t2)+entropy(n-d,high)+ds-entropy(n,t)-entropy(m-d,low))
            rmax=max(rmax,abs(total-E(m,t2)-E(n-d,high)-add.energy(high)))
        a,b=contact(rl*1000/(down*gamma),rh*1000/(up*gamma),(Q+d)/3.,cold=TC,hot=TH)
        def tau(t): return -1/log(1-ldf(t,1.,.5,.000525)[0])
        qa,qb=exp(-a/tau(TC)),exp(-b/tau(TH))
        loaded=3*(1-qa)/(1-qa*qb)
        lean=loaded*qb
        assert abs(loaded-lean-Q-d)<1.e-6
        uptake+=w*(3-loaded)*(1-exp(-sum(.5/tau((u+v)/2) for n,m,t,t2,u,v,dp in path)))
        release+=w*lean*(1-exp(-sum(.5/tau((t+t2)/2) for n,m,t,t2,u,v,dp in path)))
        dmean+=w*d
        if h in (heats[0],heats[-1]):
            for nu in [None,2,6]:
                ts=[estimate(x,1,.003,d/H,nu=nu) for x in path]
                print('h, Nu, avg s, max s',h,nu,sum(ts)/len(ts),max(ts))
    assert s>0. and adv>=.49999 and pressure>.00099999 and rmax<1.e-8
    print('min pressure midpoint head, step margin, contact entropy, max heat residual',pressure,adv,s,rmax)
    print('LDF change loaded, lean, mean D',uptake,release,dmean)

if __name__=='__main__':
    verify([30,31,33,34,36,37,39,41,43,45,48,51])
