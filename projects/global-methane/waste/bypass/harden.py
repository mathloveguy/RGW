"""Refinement, fabric alternatives and partial transfer failures for onlays."""
import csv
import argparse
from dataclasses import replace
from pathlib import Path
from time import perf_counter
import numpy as np
from layer import Grid, Challenge, solve_grid, positions
from flow import Damage, WET, L
from shortlist import CUTS
from contest import CASES
from shape import Cut

WEAK=CASES["weak fabric"]


def edges(g,old,mesh):
    # Retest all rows on either side of the exact onlay and projected
    # leading/trailing edges. Include center as well as perimeter failures.
    I={0,int(old["lanes"]),1,g.n//2}
    q=float(old["station"])
    K=[q]+[x/L for a,b in g.spans for x in (a,.5*(a+b),b)]
    for i in sorted(I):
        cuts={-1}
        for f in K:
            if f<0:
                continue
            k=int(f*mesh.rows)
            cuts.update(j for j in range(k-2,k+3) if 0<=j<mesh.rows)
        for h in sorted(cuts):
            yield Damage((i,),-1. if h<0 else (h+.5)/mesh.rows)


def measure(name,g,case,tests,mesh,phy,feed=Challenge()):
    centers=g.centers()
    high=0.
    worst_tap=0.
    worst_g=0.
    for i,d in enumerate(tests):
        a=solve_grid(g,d,phy=phy,grid=mesh,centers=centers,feed=feed)
        if a.peak>high:
            high=a.peak
            d0=d
        worst_tap=max(worst_tap,a.tap)
        worst_g=max(worst_g,a.gradient)
    return dict(candidate=name,case=case,peak=high,entry=worst_tap,gradient=worst_g,
                lane="+".join(map(str,d0.lanes)) or "none",station=d0.at,
                count=i+1,mesh=f"{mesh.half}x{mesh.rows}")


def series(rows):
    for name,g in CUTS.items():
        old=rows[name]
        # Use the same failure families for the cut list, then refine
        # the most relevant banded constructions further.
        grid=Grid(3,240)
        yield measure(name,g,"edge",edges(g,old,grid),grid,WEAK)
        if name in ("N8","N6","E10","E4","N4"):
            for i in range(len(g.spans)):
                # Lose a whole width of transfer in addition to an outlet.
                cut=replace(g,spans=g.spans[:i]+g.spans[i+1:])
                ds=[Damage((j,)) for j in range((g.n+1)//2)]
                yield measure(name,cut,f"missing_{i+1}",ds,grid,WEAK)
            cases=[
                ("lossy tubes",replace(WEAK,length_mult=1.3,connector_mult=1.5)),
                ("restricted",replace(WEAK,area=25.,retain=.25)),
                ("contact",replace(WEAK,lining=40.))]
            for label,p in cases:
                yield measure(name,g,label,edges(g,old,Grid(1,60)),Grid(2,120),p)
    # Legal rivals include changing the weight of the entire nonwoven.
    # These are different products and radial coupons, not equal price.
    for name,g in [(f"Simple{n}",Cut(n,.06)) for n in (6,7,8,9,10,11,12)]:
        for theta in (WET,1.87e-6,7.24e-6):
            trial=(Damage((j,),f) for j in range((g.n+1)//2) for f in [-1,.15,.3,.45,.60,.75,.90])
            yield measure(name,g,f"theta_{theta:g}",trial,Grid(2,120),replace(WEAK,theta=theta))
    for name in ("N4","E4","E10","N8","N6"):
        g=CUTS[name]
        grid=Grid(4,480)
        yield measure(name,g,"fine",edges(g,rows[name],grid),grid,WEAK)


def run(source,path):
    with source.open() as f:
        rows={r["candidate"]:r for r in csv.DictReader(f)}
    start=perf_counter()
    with path.open("w",newline="") as out:
        for i,r in enumerate(series(rows)):
            if i==0:
                w=csv.DictWriter(out,fieldnames=list(r),lineterminator="\n")
                w.writeheader()
            w.writerow({k:x if isinstance(x,(int,str)) else f"{x:.9g}" for k,x in r.items()})
            out.flush()
            print(r["candidate"],r["case"],round(r['peak'],3),r["count"],
                  round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.source,a.out)
