"""Spatially extended faults and nested-grid tests for end protection.

Impulse failures assume one disconnected axial interval and loss of the
nearest dedicated transfer port on the same tube. A separate footprint
experiment removes all axial intervals and landing windows intersecting
a strip of given length, including both end landings when they overlap.
The fabric still works. Total folds of both fabric and tube can isolate
a source. In that case a steady pressure solution would have no meaning.
"""
import argparse
import csv
from dataclasses import replace, dataclass
from pathlib import Path
from time import perf_counter
import numpy as np
from cassette import Law,LAWS,WEAK,assess,analyze,severe,save
from guard import read,guarded
from flow import L,Layout,Damage,WET
from layer import Challenge,Grid
from shape import Cut
from shortlist import CUTS

PICKS=("G9.6.2","G9.7.2","G9.10.1","G9.12.1")
PENALTY=replace(WEAK,length_mult=1.3,connector_mult=1.5)
PINCH=replace(LAWS["weak"],joint=True)
RIVALS={
    "Plain13":(CUTS["Plain13"],WEAK),
    "Plain16":(CUTS["Plain16"],WEAK),
    "Twin6":(CUTS["Twin6"],WEAK),
    "Turn10":(CUTS["Turn10"],WEAK),
    "Tie8":(CUTS["Tie8"],WEAK),
    "Heavy8":(Cut(8,.06),replace(WEAK,theta=1.87e-6)),
}


@dataclass(frozen=True)
class Patch(Law):
    lower: float=0.
    upper: float=.1

    def active(self,n,rows,spans,damage,grid):
        keep=np.ones((len(rows),n),bool)
        for k,(a,b) in enumerate(spans):
            if self.upper>a and self.lower<b:
                for j in damage.lanes:
                    keep[k,j]=False
        return keep


def impairment(j,center,length,m):
    lo=max(0.,center-length/2)
    hi=min(L,center+length/2)
    law=Patch(**vars(LAWS["weak"]),lower=lo,upper=hi)
    affected=np.flatnonzero((np.arange(m)*L/m<hi)&((np.arange(m)+1)*L/m>lo))
    # Disable every intersected axial link. Keep physically isolated
    # inlet stubs as dead ends. Their net steady source is exactly zero.
    if not len(affected):
        raise ValueError("Empty footprint")
    middle=float((affected[len(affected)//2]+.5)/m)
    other=tuple((j,float((h+.5)/m)) for h in affected if h!=affected[len(affected)//2])
    return Damage((j,),middle,other),law


def footprints(code,g,m):
    points={0.,L}
    for a,b in g.spans:
        points.update([a,(a+b)/2,b])
    for (_,b),(c,_) in zip(g.spans,g.spans[1:]):
        points.add((b+c)/2)
    for length in (.05,.12,.15,.25,.50,1.):
        best=-1
        transfer=0.
        for p in sorted(points):
            d,law=impairment(0,p,length,m)
            r=analyze(g,d,law,Grid(2,m))
            if r.peak>best:
                best=r.peak
                worst=p
                lost=int((~law.active(g.n,g.spans,g.spans,d,Grid(2,m))).sum())
            transfer=max(transfer,r.transfer)
        yield dict(candidate=code,law="footprint",length=length,peak=best,
                   station_m=worst,lost=lost,transfer=transfer,tests=len(points),mesh=f"2x{m}")


def local():
    for code in PICKS:
        yield from footprints(code,read(code),240)
    for code in ("G9.7.2","G9.12.1"):
        yield from footprints(code,read(code),480)


def nested(m=240):
    for code in ("G9.12.1","G9.7.2","G9.6.2","G9.10.1"):
        g=read(code)
        for label,law,phy in [
            ("pinch",PINCH,WEAK),("lossy",PINCH,PENALTY),
            ("fouled",replace(LAWS["clog"],joint=True),WEAK),
        ]:
            row=assess(g,law,Grid(3,m),phy=phy)
            yield dict(candidate=code,law=label,**row)
    # Matched, less expensive rivals can invalidate an apparent gain.
    for name,(g,phy) in RIVALS.items():
        for label,p in [("pinch",phy),("lossy",replace(phy,length_mult=1.3,connector_mult=1.5))]:
            row=assess(g,None,Grid(2,120),phy=p)
            yield dict(candidate=name,law=label,**row)


def near(g,grid):
    # Revisit each side of every landing and the switching planes between
    # neighbors. Edge lane + selected interior and nearly-terminal cuts.
    mids=[.5*(a+b)/L*grid.rows for a,b in g.spans]
    probes={0,1,grid.rows-1,grid.rows-2,grid.rows-3,grid.rows-4}
    for c in [*mids,*[(a+b)/2 for a,b in zip(mids,mids[1:])]]:
        probes.update([int(c)-1,int(c),int(c)+1])
    for i in [0,1,4]:
        yield Damage((i,))
        for h in sorted(probes):
            if 0<=h<grid.rows:
                yield Damage((i,),(h+.5)/grid.rows)


def confirm():
    grid=Grid(4,480)
    for code in PICKS:
        g=read(code)
        for label,law,phy in [("pinch",PINCH,WEAK),("lossy",PINCH,PENALTY),
                              ("fouled",replace(LAWS["clog"],joint=True),WEAK)]:
            row=assess(g,law,grid,damage=near(g,grid),phy=phy)
            yield dict(candidate=code,law=label,**row)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("experiment",choices=["nested","confirm","footprint"])
    p.add_argument("out",type=Path)
    a=p.parse_args()
    save(a.out,{"footprint":local,"nested":nested,"confirm":confirm}[a.experiment]())
