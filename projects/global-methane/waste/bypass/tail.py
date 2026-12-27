"""Replace the duplicate final port with an independent short textile fold.

One metre of stronger textile at the terminal end adds transverse flow
even if the damaged lane has no open ports there. Use a lower-bound trial
value of 0.935e-6 m²/s for the added textile only. Pressure continuity
requires a test. All named products are clean air geometry hypotheses.
"""
import argparse
import csv
from dataclasses import replace
from pathlib import Path
from time import perf_counter
import numpy as np
from faults import Patch,impairment,PINCH,WEAK,PENALTY,RIVALS
from cassette import LAWS,analyze,severe,save
from guard import guarded
from shape import Cut
from layer import Grid,Challenge,L,Damage

FOLD=Challenge(apron=1.,added_theta=.935e-6)


def shape(name):
    n,k,u=map(int,name[1:].split("."))
    if not k:
        return Cut(n,.10)
    return replace(guarded(n,k,u,False),edge=.10)


def nameplate():
    for n in (8,9,10):
        yield f"T{n}.0.0"
        for u,counts in ((1,(5,6,8,10,12)),(2,(3,4,5,6,7,8)),(3,(3,4,5))):
            for k in counts:
                yield f"T{n}.{k}.{u}"


def extremes(name,tag,g,mesh,events,phy=WEAK,feed=FOLD):
    peak=0.
    max_t=max_x=maxr=0.
    for count,(d,law) in enumerate(events,1):
        r=analyze(g,d,law,mesh,phy,feed)
        max_t=max(max_t,r.transfer)
        max_x=max(max_x,r.lateral)
        maxr=max(maxr,r.error)
        if r.peak>peak:
            peak=r.peak
            hardest=d
    return dict(candidate=name,law=tag,tube_m=g.parts()["tube_m"],ports=g.parts()["outlets"],
                landings=len(g.spans)*g.n,sheet_m2=g.parts()["web_m2"],
                apron_m2=4*feed.apron,peak=peak,transfer=max_t,cross=max_x,
                lane=hardest.lanes[0],station=hardest.at,count=count,error=maxr,
                grid=f"{mesh.half}x{mesh.rows}")


def small(g,mesh):
    # All axial cuts at one outer edge. Probe the inner lanes separately.
    for j in range((g.n+1)//2):
        steps=range(-1,mesh.rows,1 if j==0 else 8)
        for h in steps:
            at=-1. if h<0 else (h+.5)/mesh.rows
            yield Damage((j,),at),PINCH


def scan():
    mesh=Grid(1,60)
    for name in nameplate():
        g=shape(name)
        yield extremes(name,"screen",g,mesh,small(g,mesh))


def cuts(g,mesh,length,full=False):
    # Fault positions coincide with grid intervals to avoid accidentally
    # rounding the damage out to an extra full interval at some stations.
    if full:
        m=mesh.rows
        count=max(1,round(length*m/L))
        for j in range((g.n+1)//2):
            for t in range(-count+1,m):
                # 1e-7 m inward offset prevents floating point ambiguity.
                yield impairment(j,L*(t+count/2)/m,L*count/m-2.e-7,m)
    else:
        s={0.,L,L-1.,L-.5,L-.25}
        for a,b in g.spans:
            s.update((a,b,.5*(a+b)))
        for a in np.linspace(0,L,26):
            s.add(a)
        for j in sorted(set([0,1,g.n//2])):
            for q in sorted(s):
                yield impairment(j,q,length,mesh.rows)


def probes(codes):
    mesh=Grid(2,120)
    for name in codes:
        if name in RIVALS:
            g,phy=RIVALS[name]
            feed=Challenge()
        else:
            g,phy,feed=shape(name),WEAK,FOLD
        expensive=replace(phy,length_mult=1.3,connector_mult=1.5)
        for k,p,l in [("pinch",phy,PINCH),("lossy",expensive,PINCH),
                      ("fouled",phy,replace(LAWS["clog"],joint=True))]:
            if name in RIVALS and k=="fouled":
                continue
            tests=((d,l if g.spans else None) for d in severe(g,mesh))
            yield extremes(name,k,g,mesh,tests,p,feed)
        for tag,length in [("short",.125),("half",.50),("long",1.)]:
            tests=cuts(g,Grid(2,240),length)
            yield extremes(name,tag,g,Grid(2,240),tests,phy,feed)
        if name not in RIVALS:
            for tag,theta in [("no contact",0.),("folded base",.325e-6)]:
                yield extremes(name,tag,g,mesh,small(g,mesh),WEAK,
                               replace(feed,added_theta=theta))


def extended(codes):
    mesh=Grid(3,240)
    for name in codes:
        g,phy=RIVALS.get(name,(None,None))
        if g:
            feed=Challenge()
        else:
            g,phy,feed=shape(name),WEAK,FOLD
        for tag,length in [("one cell",.125),("four cells",.50)]:
            tests=cuts(g,mesh,length,True)
            yield extremes(name,tag,g,mesh,tests,phy,feed)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["scan","probes","extended"])
    p.add_argument("out",type=Path)
    p.add_argument("names",nargs="*")
    a=p.parse_args()
    if a.mode!="scan" and not a.names:
        p.error("Supply candidates")
    save(a.out,scan() if a.mode=="scan" else
         probes(a.names) if a.mode=="probes" else extended(a.names))
