"""Center-fed paired returns and one-header controls. Clean air only.

Keep arcs OUTSIDE the reference rectangle. No capture or intake credited
to their area. Each center takeoff also needs an inline union. One press
loss term at each outlet AND one per return. Use dedicated stress runs.
"""
import argparse
import csv
import math
from dataclasses import dataclass,replace
from pathlib import Path
from time import perf_counter
import numpy as np
from flow import W,L,Damage
from layer import Grid,Challenge,solve_grid
from shape import Cut
from cassette import WEAK
from faults import PENALTY,impairment


@dataclass(frozen=True)
class Fold:
    n: int=6
    edge: float=.26
    mode: str="ring"
    r: float=.1
    spans: tuple=()
    pickup: float=.5
    lost: tuple=()

    def __post_init__(self):
        if (self.mode not in ("ring","straight","near","far","line","all") or
            self.n<2 or not 0<self.edge<2 or not 0<self.r<=self.pitch/2 or
            (self.mode in ("ring","near","far") and self.n%2)):
            raise ValueError("Invalid spacing or radius")

    @property
    def pitch(self):
        return (W-2*self.edge)/(self.n-1)

    def centers(self):
        return np.linspace(self.edge,W-self.edge,self.n)

    def links(self):
        if self.mode=="straight":
            return
        for t in [0.,1.]:
            if (self.mode=="near" and t or self.mode=="far" and not t):
                continue
            if self.mode=="line":
                # Alternate pairings. Two corners are open to normal
                # intake but have no turnaround. Include mirror faults.
                first,step=int(t),2
            else:
                first,step=0,1 if self.mode=="all" else 2
            for j in range(first,self.n-1,step):
                if (t,j) not in self.lost:
                    extra=0. if self.mode=="all" else self.r*(math.pi-2)
                    yield t,j,self.pitch+extra

    def bridges(self):
        # layer.py rescales uniform-roll link lengths to actual gaps.
        return [(t,j,d*W/self.n/self.pitch) for t,j,d in self.links()]

    def material(self):
        return self.n*L+sum(d for t,j,d in self.links())


def solve(g,grid,phy,d=Damage(),feed=Challenge(),**kw):
    return solve_grid(g,d,phy,feed,grid,centers=g.centers(),**kw)


def cases(g,grid,task):
    m=grid.rows
    half=range((g.n+1)//2)
    asym=isinstance(g,Fold) and g.mode in ("near","far","line")
    mirror=range(m if asym else m//2)
    if task=="screen":
        for j in range(g.n if asym else (g.n+1)//2):
            yield g,Damage((j,))
            for a in (.01,.25,.49,.51,.75,.99) if asym else (.01,.25,.49):
                yield g,Damage((j,),a)
    if task=="port":
        for j in half:
            yield g,Damage((j,))
    if task=="point":
        for j in half:
            for k in mirror:
                yield g,Damage((j,),(k+.5)/m)
    if task=="half":
        step=round(.5*m/L)
        for j in half:
            for k in range(-step+1,m if asym else m//2):
                # Lose an intersected return if damage covers its turn.
                d,b=impairment(j,L*(k+step/2)/m,L*step/m-2e-7,m)
                bad=tuple((t,i) for t,i,_ in g.links()
                          if (j==i or j==i+1) and ((t==0 and k<=0) or (t==1 and k+step>=m)))
                # A cut spanning the tee also removes that pressure path.
                if k<=m//2<=k+step:
                    d=replace(d,extra=d.extra+((j,-1.),))
                yield replace(g,lost=bad),d
    if task=="pair":
        # Two damaged neighboring lanes or a single damaged center union.
        for j in half:
            for k in range(0,m//2,m//60):
                x,y=[impairment(i,L*(k+m/120)/m,L/60-2e-7,m)[0] for i in (j,j+1)]
                d=replace(x,lanes=(j,j+1),extra=x.extra+y.extra)
                if k+m//60>=m//2:
                    d=replace(d,extra=d.extra+((j,-1.),(j+1,-1.)))
                bad=tuple((t,i) for t,i,_ in g.links() if t==0 and k==0 and abs(i-j)<=1)
                yield replace(g,lost=bad),d
    if task=="tandem":
        z=m//60
        for j in half:
            for gap in (2*z,10*z):
                for k in range(0,m//2-gap//2,z):
                    x,y=[impairment(j,L*(i+z/2)/m,L/60-2e-7,m)[0] for i in (k,k+gap)]
                    d=replace(x,extra=x.extra+y.extra+((j,y.at),))
                    if any(i<=m//2<=i+z for i in (k,k+gap)):
                        d=replace(d,extra=d.extra+((j,-1.),))
                    bad=tuple((t,i) for t,i,_ in g.links() if t==0 and k==0 and j in (i,i+1))
                    yield replace(g,lost=bad),d
    if task=="lost turns":
        for j in half:
            yield g,Damage((j,),bridge_lost=True)
    if task=="intact":
        yield g,Damage()


def screen(g,grid,phy,kind,mode,feed=Challenge()):
    peak=flow=err=0.
    for c,(f,d) in enumerate(cases(g,grid,kind),1):
        r=solve(f,grid,phy,d,feed)
        if r.peak>peak:
            peak,worst,a,b,spot=r.peak,d,f,r.outlet,r.tube
        flow=max(flow,r.outlet)
        err=max(err,r.error)
    lost=" ".join(f"{int(t)}:{i}" for t,i in a.lost)
    return dict(style=g.mode,n=g.n,edge=g.edge,pitch=g.pitch,r=g.r,tube_m=g.material(),
                ports=g.n,turns=len(list(g.links())),medium=mode,test=kind,peak=peak,
                max_flow=flow,worst_port=b,worst_link=spot,
                lane=worst.lanes[0] if worst.lanes else -1,at=worst.at,lost=lost,
                count=c,mesh=f"{grid.half}x{grid.rows}",error=err)


def course():
    mesh=Grid(1,60)
    for n in (4,5,6,7,8,9,10):
        for style in ("straight","all") if n%2 else ("straight","ring","near","line","all"):
            for edge in (.08,.12,.16,.20,.24,.26,.28,.30,.32,.34):
                if edge>2/n+.04:
                    continue
                g=Fold(n,edge,style)
                yield screen(g,mesh,WEAK,"screen","weak")


def save(path,it):
    start=perf_counter()
    with path.open("w",newline="") as f:
        for i,row in enumerate(it,1):
            if i==1:
                w=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                w.writeheader()
            w.writerow({k:v if isinstance(v,(int,str)) else f"{v:.9g}" for k,v in row.items()})
            f.flush()
            print(i,row["style"],row["n"],row["edge"],row["test"],round(row["peak"],2),
                  round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    args=p.parse_args()
    save(args.out,course())
