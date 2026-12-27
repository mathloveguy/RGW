"""Reprice equalization-free 66 bar with cyclic axial uptake and full throughput."""
from math import exp,log,expm1
from time import monotonic
from functools import lru_cache
from dataclasses import replace
import ctypes as c
import sys
from bed import (F, INERT, W, Z, TARGET as INTAKE, X, R, TA, TD, COLD, HOT,
                 CUTS, B, LIFT, layers, GAMMA, CW)
from plant import terms,evaluate
from qualified import P,A,T,Q,humid,capacity
from candidate import BASE,DRIVE
from common import write
from bores import charge
CLOCK=monotonic()
WET=humid(drive=DRIVE)
PER=X['seconds']


def link(file):
    global march
    march=c.CDLL(file).bed
    march.argtypes=[c.c_int]*3+[c.POINTER(c.c_double)]*4
    march.restype=c.c_int


def vec(xs):
    return (c.c_double*len(xs))(*xs)


@lru_cache(None)
def waveform(ta,period,n,s):
    spacing=period/n
    assert 1.<ta/spacing<n-1
    dist=ta-int(ta/spacing)*spacing
    count=int(ta/spacing)
    def mass(t):
        k=int(t/spacing)
        rem=t-k*spacing
        return k*(dist/(count+1)+(spacing-dist)/count)+min(dist,rem)/(count+1)+max(0.,rem-dist)/count
    cuts=[mass(ta*j/s) for j in range(s+1)]
    xs=[(b-a)/spacing for a,b in zip(cuts,cuts[1:])]
    assert abs(sum(xs)-1.)<1e-9
    return xs


def config(m,beta,bias,slope,throttle=1.):
    # Allocate relatively more material to the late cuts for beta>0.
    adjusted=[]
    for j,w,onset,h,ca,cd in layers(m,30,1,True):
        u=j/95-.5
        shift=bias+slope*u
        he=h+shift*LIFT
        adjusted.append([w*exp(u*beta),onset*exp(-shift),he,GAMMA*CW/he,throttle*GAMMA*6.04/he])
    total=sum(x[0] for x in adjusted)
    for x in adjusted:
        x[0]/=total
    return adjusted


def cycle(feed,ta=TA,td=TD,period=PER,n=7,m=2,s=90,beta=0.,bias=0.,slope=0.,
          order=30,retention=1.,speed=1.,void=.02,throttle=1.):
    rates=waveform(ta,period,n,s)
    cfg=config(m,beta,bias,slope,throttle)
    dt=ta/s
    reload=R*void/.02
    a=vec([F,INERT+W+Z*(INTAKE-F),Z,-expm1(-dt*speed/COLD),3*retention,
                    3*retention/(1+B**(-order)),reload,td,HOT/speed,dt])
    work=vec([0.]*len(cfg))
    it=march(len(cfg),s,order,a,vec([y for x in cfg for y in x]),
             vec([x*Q/INTAKE*feed for x in rates]),work)
    assert it
    delivered=sum(r[0]*x for r,x in zip(cfg,work))
    heat=sum(r[0]*(x+reload)*r[2] for r,x in zip(cfg,work))/(delivered+reload)
    return delivered/(Q*feed)*.95,delivered,heat


def reprice(ta,td,period,n,feed,heat,retention,order,void,limit=30.,thermal=150.,shell=BASE.shell):
    q=Q*feed
    cfg=replace(BASE,units=n,retain=retention,clean_swing=capacity(order,DRIVE),void=void,
                thermal=thermal,shell=shell)
    wet=(*WET[:7],heat-Z*WET[8],*WET[8:])
    pr=terms(cfg,P,A,T,Z,q,wet)
    if not pr:
        return None
    pr=(*pr[:-2],ta,td)
    high=pr[15]
    rec=period-ta-td
    cap,hot,cold,factor=pr[13],pr[16],pr[17],pr[18]
    def time(v):
        span=v*(T-A)
        return cap*factor*(2*(1/v-1)+log((1+span/hot)*(1+span/cold)))
    if rec<=time(high): return None
    low=.00001
    for _ in range(38):
        v=(low+high)/2
        if time(v)<rec:
            high=v
        else:
            low=v
    # Fixed period. Rank feasible recovery levels, retain the priced extra valves.
    stop=pr[15]
    def at(v):
        row=evaluate(cfg,P,A,T,Z,q,pr,v,period)
        if not row: return None
        sw=charge(row,True,limit)
        return dict(base_v=v,bore_cost=sw['added'],mixed=sw['adjusted'],**row)
    grid=[x for i in range(13) if (x:=at(high+(stop-high)*i/12))]
    if not grid: return None
    best=min(grid,key=lambda x:x['mixed'])
    for j in range(4):
        step=(stop-high)/(12*4**(j+1))
        v=best['base_v']
        for k in (-3,-2,-1,1,2,3):
            if high<v+step*k<stop:
                x=at(v+step*k)
                if x and x['mixed']<best['mixed']: best=x
    return best


def solve(ta=TA,td=TD,period=PER,n=7,m=2,s=90,beta=0.,bias=0.,slope=0.,
          order=30,retention=1.,speed=1.,void=.02,exact=0,throttle=1.):
    cfg=dict(ta=ta,td=td,period=period,n=n,m=m,s=s,beta=beta,bias=bias,slope=slope,
             order=order,retention=retention,speed=speed,void=void,throttle=throttle)
    # Bracket the 95% service on the original wet feed, before site losses not in the model.
    lo=.35
    hi=1.19
    if cycle(lo,**cfg)[0]<.95 or cycle(hi,**cfg)[0]>=.95:
        return None
    for _ in range(15 if exact else 10):
        mid=(lo+hi)*.5
        if cycle(mid,**cfg)[0]>=.95: lo=mid
        else: hi=mid
    removal,delivered,heat=cycle(lo,**cfg)
    y=reprice(ta,td,period,n,lo,heat,retention,order,void)
    if y:
        return dict(beta=beta,bias=bias,slope=slope,hill=order,retention=retention,
                 speed=speed,cells=m,ticks=s,net=removal,delivered=delivered,step_heat=heat,**y)
    return None


def record(tag,x):
    if x:
        print(round(monotonic()-CLOCK,1),tag,*(round(x[k],6) for k in
             ('beta','bias','slope','q','seconds','mixed')),flush=True)
        return dict(tag=tag,**x)
    print('outside',tag,flush=True)


def control():
    for m,s in ((1,120),(2,120),(4,300),(8,600),(16,1200)):
        print('initial',m,s,*cycle(1.,m=m,s=s),flush=True)
        r=record('fixed',solve(m=m,s=s,exact=True))
        if r: yield r


if __name__=='__main__':
    link(sys.argv[1])
    write('fixed',control())
