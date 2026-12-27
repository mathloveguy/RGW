"""Transient countercheck of the seven-module point. Not a fitted material or high-pressure cycle."""
from math import exp,log,expm1,ceil
from unittest.mock import patch
from candidate import best, DRIVE, ORDER
from common import write
from qualified import CO2, membranes, Film, HENRY, FACTOR, henry, Z, LIFT, WET, FW, Q, DC
from staged import split, tail
from front import ldf
from tandem import INERT

X=best()
with patch('tandem.henry',lambda t:HENRY if t==30 else henry(t)):
    d=membranes.__wrapped__(66,Z,t=20.,tail_ppm=2000,ppm=200,lo=Film(thickness=5.),
                           hi=Film(thickness=5.),enhance=FACTOR,n=1024)
G=d['gross']
F=d['feed_co2']
TARGET=G*.95*CO2
W=d['tail_water']
ARGS=Z,True,CO2-F,G,W
CUTS=split(12,95,*ARGS)[1]
TA,TD=X['ta'],X['td']
COLD,HOT=(-1/log(1-ldf(t,1,.5,.000525)[0]) for t in (307.15,418.15))
R=DC*.02
B=DRIVE
GAMMA=.1431
CW=1.5/log(4/2.5)


def layers(m,order,retain,mode):
    cfg=[]
    for i,j in zip((0,)+CUTS,CUTS):
        p,w=tail(j,*ARGS)
        h=LIFT*log(WET/(p*B*B))+Z*max(47.,LIFT*log(FW/(w*B*B)))
        # Per kg of this cell. Optionally limit rates by local conductance to fixed utilities.
        limit_c=GAMMA*CW/h if mode else 1.
        limit_h=GAMMA*6.04/h if mode else 1.
        for _ in range(m):
            cfg.append((j,(j-i)/(95*m),p*B,h,limit_c,limit_h))
    return cfg


def unload(q,eq,t,tau,limit):
    excess=q-eq
    threshold=limit*tau
    if excess>threshold:
        dt=min(t,(excess-threshold)/limit)
        t-=dt
        excess-=dt*limit
    return eq+excess*exp(-t/tau)


def simulate(m=4,steps=300,order=ORDER,retain=1.,time=1.,extra_hot=1.,thermal=False,
             variable=False,feed=1.,dump=False,detail=False,units=7,period=None,
             spec=None,volume=.02):
    cfg=spec or layers(m,order,retain,thermal)
    reload=R*volume/.02
    ta,td=TA*time,TD*extra_hot
    dt=ta/steps
    rate=Q/TARGET/ta*feed
    width=-expm1(-dt/COLD)
    init=3*retain
    lean=init/(1+B**(-order))
    start=[lean+.12+reload]*len(cfg)
    cycles=0
    while True:
        q=start.copy()
        amount=0.
        peak=0.
        trace=[]
        seconds=period or (X['seconds']+ta-TA+td-TD)
        spacing=seconds/units
        for step in range(steps):
            # Share the total feed equally across the modules on stream.
            if variable:
                def nfeed(t):
                    return sum(-1e-12 <= t-k*spacing < ta for k in range(-units,units+1))
                u,v=step*dt,(step+1)*dt
                cuts=[u]+sorted(set(t for k in range(-units,units+1) for t in (k*spacing,k*spacing+ta)
                                      if u<t<v))+[v]
                ratio=sum((b-a)/nfeed((a+b)/2) for a,b in zip(cuts,cuts[1:]))/dt*ta/spacing
            else:
                ratio=1.
            mol=dt*rate*ratio
            incoming=F
            hot=0.
            for l,(_,mass,onset,h,cmax,hmax) in enumerate(cfg):
                # Water follows instantaneous CO2 uptake. For outlet x, w=W+z(x-F+target).
                a,b=0.,min(incoming+q[l]*mass/mol,1.)
                for _ in range(29):
                    x=(a+b)/2
                    p=x/(INERT+x+W+Z*(x-F+TARGET))
                    qe=init/(1+(onset/p)**order)
                    dq=min(dt*cmax,width*(qe-q[l]))
                    if x+dq*mass/mol > incoming:
                        b=x
                    else:
                        a=x
                q[l]+=dq
                incoming=x
                peak=max(peak,h*dq/dt)
                hot+=mass*h*dq/dt
            amount+=mol*(F-incoming)
            trace.append(dict(t=(step+.5)*dt,relative_feed=ratio,
                       co2_out_bar=incoming/(INERT+incoming+W+Z*(incoming-F+TARGET)),
                       instantaneous_removal=1-incoming/F,instantaneous_kW_kg=hot))
        end=[unload(q[i],lean,td,HOT,cfg[i][-1])+reload for i in range(len(cfg))]
        err=max(abs(y-x) for x,y in zip(start,end))
        cycles+=1
        if err<1.e-7: break
        assert cycles<20
        start=end
    ledger=sum(r[1]*(qi-si) for qi,si,r in zip(q,start,cfg))
    assert abs(amount-ledger)<2e-5,(amount,ledger)
    assert abs(sum(y['relative_feed'] for y in trace)/steps-1)<1e-9
    if detail:
        return trace,q,start,ledger
    if dump:
        write('trace',trace)
        write('profiles',(dict(section=r[0],cell=i+1,kg_fraction=r[1],
                onset=r[2],heat=r[3],start=si,loaded=qi,delivered=qi-si)
                for i,(si,qi,r) in enumerate(zip(start,q,cfg))))
    # Hold the 95% case's losses fixed for the diagnostic only.
    return dict(cells=m,steps=steps,order=order,retention=retain,ta=ta,td=td,
                limited=thermal,variable=variable,feed=feed,passes=cycles,closure=err,
                captured=ledger,heat_max_kW_kg=peak,bed_removal=ledger/(rate*ta*F),
                net_proxy=.95*ledger/(Q*feed),peak_co2=trace[-1]['co2_out_bar'])


def runs():
    for m,s in [(1,150),(2,300),(4,300),(4,600),(8,600),(8,1200),(16,1200)]:
        x=simulate(m,s,thermal=True,variable=True,dump=(m==8 and s==1200))
        print(m,s,x['captured'],x['net_proxy'],flush=True)
        yield x
    for opt in [dict(),dict(thermal=True),dict(variable=True),dict(thermal=True,variable=True)]:
        yield simulate(4,400,**opt)
    for factor in (.9,.95,.97,.99,1.):
        for t in (1.,1.05,1.1,1.2):
            x=simulate(4,320,variable=True,thermal=True,retain=factor,time=t)
            print(factor,t,x['captured'],flush=True)
            yield x


if __name__=='__main__':
    write('bed',runs())
