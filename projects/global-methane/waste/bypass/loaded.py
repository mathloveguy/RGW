"""Final protected geometry. Mask ALL ordinary intake under every seat.

Use discrete, measured-length link cuts. The 240-row mesh has 127.08 mm
between nodes. Four lost links span 508.33 mm, not a 500 mm event.
"""
from dataclasses import replace,dataclass
from pathlib import Path
from time import perf_counter
import argparse
import csv
import numpy as np
from tail import shape,cuts,WEAK,PENALTY,PINCH,FOLD,RIVALS
from cassette import analyze,LAWS,severe,Law
from faults import impairment
from layer import Grid,Challenge,Damage,L
from shape import Cut

TYPES=["T9.10.1","T9.12.1","T9.8.2"]
SHIELDED=replace(FOLD,shield=True)
TEST=Grid(2,240)
COMPARISON={
    **RIVALS,
    "Heavy8-50":(RIVALS["Heavy8"][0],replace(WEAK,theta=.935e-6)),
    "Plain8":(Cut(8,.25),WEAK),"Plain9":(Cut(9,.10),WEAK),
    "Plain9-fold":(Cut(9,.10),WEAK),
}


def catalog(name):
    if name in TYPES:
        return shape(name),WEAK,SHIELDED
    g,p=COMPARISON[name]
    return g,p,FOLD if name=="Plain9-fold" else Challenge()


@dataclass(frozen=True)
class Cluster(Law):
    events: tuple=()

    def active(self,n,rows,spans,damage,grid):
        keep=np.ones((len(rows),n),bool)
        for j,lo,hi in self.events:
            for i,(a,b) in enumerate(spans):
                if hi>a and lo<b:
                    keep[i,j]=False
        return keep


def cut(i,t,k,m):
    return impairment(i,L*(t+k/2)/m,L*k/m-2.e-7,m)


def cluster(j,t,second,other,k,m):
    d,a=cut(j,t,k,m)
    e,b=cut(second,other,k,m)
    mask=Cluster(**vars(LAWS["weak"]),
                 events=((j,a.lower,a.upper),(second,b.lower,b.upper)))
    return replace(d,extra=d.extra+((second,e.at),)+e.extra),mask


def families(g,mesh,tasks):
    m=mesh.rows
    if "point" in tasks:
        yield "point",((d,PINCH) for d in severe(g,mesh))
    if "short" in tasks:
        yield "short",cuts(g,mesh,.125,True)
    if "half" in tasks:
        yield "half",cuts(g,mesh,.50,True)
    if "cluster" in tasks:
        # Multiple defects observed in one or more drainage runs motivate
        # stress tests. Sizes, coordinates and joint losses are invented.
        step=m//60
        yield "pair", (cluster(0,k,1,k,step,m) for k in range(0,m-step+1,step))
        yield "tandem", (cluster(0,k,0,k+d,step,m) for d in (2*step,10*step)
                         for k in range(0,m-step-d+1,step))
        yield "long", (cut(j,k,2*step,m) for j in (0,1,g.n//2)
                        for k in range(0,m-2*step+1,step))
        yield "fold", ((Damage(tuple(range(g.n)),f,bridge_lost=True),PINCH)
                       for f in (.10,.30,.50,.70,.90))
    if "fine" in tasks:
        phases={0,m-1}
        for a,b in g.spans:
            for x in (a,(a+b)/2,b):
                i=round(m*x/L)
                phases.update([i-1,i,i+1])
        for s,t in zip(g.spans,g.spans[1:]):
            j=round(.25*sum(s+t)*m/L)
            phases.update([j-1,j,j+1])
        phases.update(round(x*m) for x in np.arange(0.,1.,.05))
        # At least one end cross completely covered by the 0.508 m case.
        yield "fine_point", ((Damage((0,),(i+.5)/m),PINCH)
                             for i in sorted(phases) if 0<=i<m)
        yield "fine_half", (cut(0,i-4,8,m) for i in sorted(phases) if 0<=i<=m)


def record(name,g,p,feed,mesh,tag,mode,events):
    peak=transfer=through=maxq=maxerr=0.
    for n,(d,law) in enumerate(events,1):
        if mode=="dirty":
            dirty=LAWS["clog"]
            law=replace(law,ra=dirty.ra,rb=dirty.rb,sy=dirty.sy)
        r=analyze(g,d,law if g.spans else None,mesh,p,feed)
        if r.peak>peak:
            peak,hard=r.peak,d
        transfer=max(transfer,r.transfer)
        through=max(through,r.lateral)
        maxq=max(maxq,r.tube)
        maxerr=max(maxerr,r.error)
    shots=[(j,hard.at) for j in hard.lanes]+list(hard.extra)
    blocked=[(j,int(min(mesh.rows-1,t*mesh.rows))) for j,t in shots if t>=0]
    length=len(set(blocked))*L/mesh.rows
    places=" ".join(f"{j}@{h}" for j,h in sorted(set(blocked)))
    if not places:
        places="outlet "+str(hard.lanes[0])
    return dict(candidate=name,test=tag,medium=mode,peak=peak,transfer=transfer,
                lateral=through,tube=maxq,blocked_total_m=length,lanes_cells=places,
                count=n,mesh=f"{mesh.half}x{mesh.rows}",imbalance=maxerr)


def series(mode):
    for name in (TYPES if mode!="compare" else COMPARISON):
        g,p,feed=catalog(name)
        if mode=="primary":
            for label,ev in families(g,TEST,{"short","half","point","cluster"}):
                yield record(name,g,p,feed,TEST,label,"weak",ev)
        elif mode=="compare":
            # Use the same checks for uncoated rivals. Include all single
            # cuts and outlet failures at the common 120-row reference.
            mesh=Grid(2,120)
            for label,ev in families(g,mesh,{"point","cluster"}):
                yield record(name,g,p,feed,mesh,label,"specified",ev)
        elif mode=="detail":
            mesh=Grid(4,480)
            for case,material in [
                    ("weak",p),("lossy",PENALTY),("dirty",p)]:
                for label,ev in families(g,mesh,{"fine"}):
                    yield record(name,g,material,feed,mesh,label,case,ev)
        elif mode=="joints":
            mesh=Grid(2,120)
            for case,phy,source in [
                ("lossy",PENALTY,feed),("dirty",p,feed),
                ("both",PENALTY,feed),("detached",p,replace(feed,added_theta=0.)),
                ("half apron",p,replace(feed,added_theta=feed.added_theta/2))]:
                for label,ev in families(g,mesh,{"point"}):
                    if case=="both":
                        ev=((d,replace(LAWS["clog"],joint=True)) for d,l in ev)
                    yield record(name,g,phy,source,mesh,label,case,ev)


def run(path,mode):
    start=perf_counter()
    with path.open("w",newline="") as f:
        for i,r in enumerate(series(mode)):
            if not i:
                w=csv.DictWriter(f,fieldnames=list(r),lineterminator="\n")
                w.writeheader()
            w.writerow({k:v if isinstance(v,(str,int)) else f"{v:.9g}" for k,v in r.items()})
            f.flush()
            print(i+1,r["candidate"],r["test"],r["medium"],round(r["peak"],2),
                  round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("primary","compare","detail","joints"))
    p.add_argument("out",type=Path)
    args=p.parse_args()
    run(args.out,args.mode)
