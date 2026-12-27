"""Unbroken U returns joined at one midline. No side perforation required.
Enumerate non-crossing, possibly nested pairings. One pickup per lane in
the hydraulic test, each has two tube ends and a connection to a header.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import argparse
import csv
from pathlib import Path
import math
from time import perf_counter
import numpy as np
from fold import Fold,solve,WEAK,PENALTY
from flow import W,L,Damage
from layer import Grid,Challenge


@lru_cache(None)
def pairs(n,lo=0):
    if n==0:
        return ((),)
    ans=[]
    for j in range(1,n,2):
        for a in pairs(j-1,lo+1):
            for b in pairs(n-j-1,lo+j+1):
                ans.append(((lo,lo+j),)+a+b)
    return tuple(ans)


def connected(p,q):
    reached={0}
    last=-1
    while len(reached)!=last:
        last=len(reached)
        for a,b in p+q:
            if a in reached or b in reached:
                reached|={a,b}
    return len(reached)==2*len(p)


@dataclass(frozen=True)
class Loop(Fold):
    near: int=0
    far: int=1
    step: float=.05
    shift: tuple=()

    def __post_init__(self):
        super().__post_init__()
        if self.n%2 or self.mode!="ring" or self.step<.025:
            raise ValueError("Odd or overlapping returns")
        if min(np.diff(self.centers()))<2*self.r:
            raise ValueError("Small spacing")
        if self.shift and len(self.shift)!=self.n:
            raise ValueError("Invalid position vector")

    def centers(self):
        return np.array(self.shift) if self.shift else super().centers()

    def routes(self):
        xs=self.centers()
        for f,h in [(0.,self.near),(1.,self.far)]:
            steps={}
            for i,j in reversed(pairs(self.n)[h]):
                k=1+max((v for u,v in steps.items() if i<u<j),default=-1)
                steps[i]=k
                yield f,i,j,xs[j]-xs[i]+self.r*(math.pi-2)+2*k*self.step,k

    def routed(self):
        return [(f,i,j,ell) for f,i,j,ell,k in self.routes() if (f,i,j) not in self.lost]

    def material(self):
        return self.n*L+sum(ell for f,i,j,ell,k in self.routes())

    def form(self):
        return [pairs(self.n)[i] for i in (self.near,self.far)]

    def code(self):
        return f"{self.n}.{self.near}.{self.far}"


def fast(n=6):
    mesh=Grid(1,60)
    for h,q in enumerate(pairs(n)):
        for k,p in enumerate(pairs(n)[:h+1]):
            rev=lambda x:tuple(sorted((n-1-j,n-1-i) for i,j in x))
            a,b=sorted((pairs(n).index(rev(p)),pairs(n).index(rev(q))))
            if (a,b)<(k,h):
                continue
            for edge in (.12,.16,.20,.24,.26,.28,.30,.32):
                yield trial(Loop(n,edge,near=k,far=h),mesh,WEAK,"outlet","weak")


def event(g,m,lanes,k,num):
    # A fracture in the end zone removes the turn on that lane. A damaged
    # center link also closes the branch, even if only one side is cut.
    a=max(k,0)
    b=min(k+num,m)
    if b<=a:
        raise ValueError("No overlap with tested area")
    hit=[(i,(j+.5)/m) for i in lanes for j in range(a,b)]
    if a<=m//2<=b:
        hit.extend((i,-1.) for i in lanes)
    lost=tuple((f,i,j) for f,i,j,d in g.routed() if
               ((a==0 and f==0) or (b==m and f==1)) and (i in lanes or j in lanes))
    return replace(g,lost=lost),Damage((hit[0][0],),hit[0][1],tuple(hit[1:]))


def exposures(g,mesh,test):
    m,n=mesh.rows,g.n
    if test=="intact":
        yield g,Damage()
    elif test=="outlet":
        for i in range(n):
            yield g,Damage((i,))
    elif test=="lost returns":
        for i in range(n):
            yield g,Damage((i,),bridge_lost=True)
    elif test=="single":
        for i,k in product(range(n),range(m)):
            yield g,Damage((i,),(k+.5)/m)
    elif test in ("half","probe"):
        z=round(.5*m/L)
        ks=(range(-z+1,m) if test=="half" else
            sorted({*range(0,m,m//30),m-1,m-z,m//2-z,m//2-z//2,m//2-1,m//2+1}))
        for i,k in product(range(n),ks):
            yield event(g,m,(i,),k,z)
    elif test=="pair":
        for i,k in product(range(n-1),range(0,m,m//60)):
            yield event(g,m,(i,i+1),k,m//60)
    elif test=="double":
        z=m//60
        for i,gap in product(range(n),(2*z,10*z)):
            for k in range(0,m-gap,z):
                a,x=event(g,m,(i,),k,z)
                b,y=event(a,m,(i,),k+gap,z)
                yield replace(b,lost=a.lost+b.lost),replace(x,extra=x.extra+y.extra+((i,y.at),))
    elif test=="seam":
        for side in (0.,1.):
            lost=tuple((f,i,j) for f,i,j,d in g.routed() if f==side)
            for i in range(n):
                yield replace(g,lost=lost),Damage((i,))
    else:
        raise ValueError(test)


def trial(g,mesh,phy,test,label,feed=Challenge()):
    peak=err=maxq=0.
    for count,(f,d) in enumerate(exposures(g,mesh,test),1):
        a=solve(f,mesh,phy,d,feed)
        if a.peak>peak:
            peak=a.peak
            lane,at,disabled,extra=d.lanes[0] if d.lanes else -1,d.at,f.lost,d.extra
        maxq=max(maxq,a.outlet)
        err=max(err,a.error)
    return dict(code=g.code(),connected=int(connected(*g.form())),edge=g.edge,
                positions_mm=" ".join(str(round(t*1000)) for t in g.centers()),
                radius=g.r,tube_m=g.material(),q=feed.feed,medium=label,test=test,
                peak=peak,maxq=maxq,lane=lane,station=at,disabled=str(disabled),
                other=" ".join(f"{j}@{int(s*mesh.rows) if s>=0 else -1}" for j,s in extra),
                count=count,mesh=f"{mesh.half}x{mesh.rows}",error=err)


def save(path,series):
    start=perf_counter()
    with path.open("w",newline="") as f:
        for i,r in enumerate(series,1):
            if i==1:
                w=csv.DictWriter(f,fieldnames=list(r),lineterminator="\n")
                w.writeheader()
            w.writerow({k:v if isinstance(v,(int,str)) else f"{v:.9g}" for k,v in r.items()})
            f.flush()
            print(i,r["code"],r["test"],round(r["peak"],3),round(perf_counter()-start,2),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    args=p.parse_args()
    save(args.out,fast())
