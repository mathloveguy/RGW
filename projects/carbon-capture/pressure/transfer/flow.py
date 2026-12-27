"""Indicative pressure equalization time. A sizing sensitivity, not a hydraulic design."""
from math import sqrt, log, exp
from pair import iP,iT,iDmolar, CO, DmolarT_INPUTS, V, H, bar, heats, weights
from steps import run

def path(frac=.0023, head=.001,**kw):
    return [run(h,head,.5,frac*H,return_path=True,**kw) for h in heats]

def estimate(contact,length,area,frac,cd=.7,nu=None,N=96):
    # Transient driving pressure assumed linear in amount exchanged.
    # Properties at midpoint. Uniform gas release/uptake per unit bed length.
    n,m,t1,t2,t3,t4,dp1=contact
    d=frac*H
    dp0=(bar(n,t1)-bar(m-d,t4))*1.e5
    dp1*=1e5
    # 1 kg active solid per pair, A is bed face area per kg.
    pellet=.000525
    eps=.68
    A=1/(320*length)
    visc=inertia=0.
    B=tau=0.
    for x,t in [((n+m)/2,(t1+t2)/2),((n+m)/2-d,(t3+t4)/2)]:
        CO.update(DmolarT_INPUTS,x/V,t)
        scale=1/(A*CO.rhomolar())
        a=150*CO.viscosity()*(1-eps)**2/eps**3/pellet**2
        b=1.75*CO.rhomass()*(1-eps)/eps**3/pellet
        visc+=.5*a*length*scale
        inertia+=b*length*scale**2/3
        if nu:
            # Linearized pressure suppressed by finite gas/solid heat transfer.
            pt=CO.first_partial_deriv(iP,iT,iDmolar)
            gas=x*CO.cvmolar()
            solid=1500.
            conductance=nu*CO.conductivity()/pellet*6*(1-eps)/(pellet*320)
            bd=t*(V/x)*pt**2/gas*solid/(solid+gas)
            B+=bd
            tau+=bd/(conductance*(1/gas+1/solid))
        if area:
            # A single equivalent restriction between beds.
            inertia+=.25*CO.rhomass()*(scale/(cd*area))**2
    # dp=visc*rate+inertia*rate^2. Integrate dt=dq/rate analytically.
    def rate(p):
        return 2*p/(visc+sqrt(visc**2+4*inertia*p))
    if nu:
        # du/dt = B*dq/dt-u/tau. Actual head is fully mixed head minus u.
        # Constant rate over each log-pressure interval, implicit end head.
        tau/=B
        k=(dp0-dp1)/(n-m)
        u=elapsed=0.
        z=dp0
        ratio=(dp1/dp0)**(1/N)
        for _ in range(N):
            dq=z*(1-ratio)/k
            z*=ratio
            lo,hi=0.,rate(z)
            for _ in range(24):
                r=.5*(lo+hi)
                alpha=exp(-dq/(tau*r))
                next_u=alpha*u+B*r*tau*(1-alpha)
                if visc*r+inertia*r*r+next_u>z: hi=r
                else: lo=r
            elapsed+=dq/r
            u=next_u
        return elapsed
    hi,lo=rate(dp0),rate(dp1)
    return (n-m)/(dp0-dp1)*(visc*log(hi/lo)+2*inertia*(hi-lo))

def screen(frac=.0023,head=.001,**kw):
    rows=path(frac,head,**kw)
    nmean=sum(w*len(r) for w,r in zip(weights,rows))
    print('return fraction, head bar',frac,head,'average count',nmean)
    for length,area in [(1,None),(.2,.001),(1,.01),(1,.003),(1,.001),(2,.001),(1,.0005)]:
        times=[[estimate(x,length,area,frac) for x in r] for r in rows]
        avg=sum(w*sum(a) for w,a in zip(weights,times))/nmean
        print('m, port fraction, average s, max s',length,area,round(avg,4),round(max(map(max,times)),4))

if __name__=='__main__':
    screen()
    screen(0.)
    for head in [.001,.01]:
        r=run(heats[0],head,.5,.0023*H,return_path=True)
        print('First material, terminal head',head,'bar, 1 m and 0.003 port area')
        for nu,N in [(None,0),(2,96),(2,384),(6,96),(20,96)]:
            t=[estimate(x,1,.003,.0023,nu=nu,N=N) for x in r]
            print('Nu, slices, average s, maximum s',nu,N,round(sum(t)/len(t),5),round(max(t),5))

    from boost import plan
    spec=plan([(125,145,130),(105,130,110),(90,110,95)])
    screen(.001,c_ads='law',feeds=spec)
    for frac in [.001,.003]:
        r=run(heats[0],.001,.5,frac*H,return_path=True,c_ads='law',feeds=spec)
        print('First material with hot product recovery, f, 1 m and 0.003 port area',frac)
        for nu,N in [(None,0),(2,96),(2,384),(6,96),(20,96)]:
            t=[estimate(x,1,.003,frac,nu=nu,N=N) for x in r]
            print('Nu, slices, average s, maximum s',nu,N,round(sum(t)/len(t),5),round(max(t),5))
