"""Distributed layer comparison and a deterministic perturbation challenge.

The head budget is a research screen, not an allowable site pressure.
No live service, cost, leak or gas-displacement credit is computed.
"""
import argparse
import csv
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.stats import qmc
from contest import CASES, layout_id
from flow import Physics, Layout, Damage, WET
from layer import Grid, Challenge, solve_grid

CANDIDATES = [
    Layout(12),Layout(16),Layout(6,"dual"),Layout(7,"dual"),Layout(10,"arc"),
    Layout(12,"arc"),Layout(8,"loop",.5),Layout(8,"spaced",1.,.8),
    Layout(9,"tail",.5,.8),Layout(10,"tail",.5,.4),
]
CODES = {layout_id(g):g for g in CANDIDATES}
MESH = Grid(2,120)


def check(g,condition,physics,damage,feed,grid):
    r=solve_grid(g,damage,physics,feed,grid)
    label="+".join(str(i) for i in damage.lanes) or "none"
    return dict(layout=layout_id(g),case=condition,feed=feed.feed,spot=feed.spot,
                lanes=label,station=damage.at,grid=f"{grid.half}x{grid.rows}",
                peak=r.peak,port=r.outlet,entry_pa=r.tap,tube=r.tube,gradient=r.gradient,
                watts=r.power,residual=r.residual,imbalance=r.error,steps=r.steps)


def one(g, key):
    phy=CASES[key]
    feed=Challenge()
    result=check(g,key,phy,Damage(),feed,MESH)
    base=result["peak"]
    maxerr=result["imbalance"]
    maxr=result["residual"]
    maxq=result["tube"]
    maxi=result["gradient"]
    count=1
    # Each outlet and axial interval on each distinct lane. Mirror symmetry
    # halves the transverse enumeration. With dual outlets include the
    # opposite end by symmetry. Separate losses that straddle a band matter.
    for i in range((g.n+1)//2):
        for j in range(-1,MESH.rows):
            d=Damage((i,),-1. if j<0 else (j+.5)/MESH.rows)
            trial=check(g,key,phy,d,feed,MESH)
            maxerr=max(maxerr,trial["imbalance"])
            maxr=max(maxr,trial["residual"])
            maxq=max(maxq,trial["tube"])
            maxi=max(maxi,trial["gradient"])
            if trial["peak"]>result["peak"]:
                result=trial
            count+=1
    return dict(**result,base=base,count=count,maxerr=maxerr,maxr=maxr,maxq=maxq,maxi=maxi)


def challenges():
    # No probability interpretation. Freeze a separate seed, pressure sources
    # and perturbation ranges. All designs see the same physical locations.
    for i,row in enumerate(qmc.Sobol(12,seed=33021,scramble=True).random_base2(8)):
        a,b,c,d,e,f,h,j,k,l,m,n=row
        phy=Physics(theta=WET*(.5+1.5*a),area=50+100*b,lining=2+6*c,retain=.5+.5*d,
                    length_mult=.8+.6*e,connector_mult=.7+1.3*f,
                    cross_mult=.5+2*f,through_mult=.4*m)
        feed=Challenge(3.05,spot=.25*h,x=j,y=k)
        yield f"S{i:03d}",phy,feed,l,(-1 if i%4==0 else n)


def trials(g):
    for tag,phy,feed,x,t in challenges():
        lane=min(g.n-1,int(x*g.n))
        yield tag,phy,Damage((lane,),t),feed
    # Joint failures are outside the one-fault requirement. Include them
    # as adversarial probes, not as estimates of failure probabilities.
    for key in ("reference","weak fabric"):
        phy=CASES[key]
        for label,d in [
            ("blocked_pair",Damage((0,1))),
            ("pair_sag",Damage((0,1),.50)),
            ("whole_fold",Damage(tuple(range(g.n)),.50)),
            ("closed_cross_and_port",Damage((0,),bridge_lost=True)),
        ]:
            yield key+" "+label,phy,d,Challenge()
        for rate in (.14425,1.,4.6,8.):
            yield key+f" rate {rate}",phy,Damage((0,)),Challenge(rate)


def study(path, mode):
    seen=set()
    if path.exists():
        with path.open() as f:
            for r in csv.DictReader(f):
                if None in r.values():
                    raise ValueError("Incomplete checkpoint")
                seen.add((r["layout"],r["case"]))
    start=perf_counter()
    done=0
    with path.open("a",newline="") as stream:
        def write(row):
            nonlocal done
            if done==0:
                nonlocal_writer.append(csv.DictWriter(stream,fieldnames=list(row),
                                                      lineterminator="\n"))
                if not stream.tell():
                    nonlocal_writer[0].writeheader()
            nonlocal_writer[0].writerow({k:v if isinstance(v,(int,str)) else f"{v:.9g}"
                                         for k,v in row.items()})
            done+=1
            stream.flush()
            if mode=="one" or done%50==0:
                print(done,row["layout"],row["case"],f"{row['peak']:.2f}",
                      round(perf_counter()-start,1),flush=True)
        nonlocal_writer=[]
        if mode=="one":
            for key in CASES:
                for code,g in CODES.items():
                    if (code,key) not in seen:
                        write(one(g,key))
        elif mode=="stress":
            for code,g in CODES.items():
                for key,phy,d,feed in trials(g):
                    if (code,key) not in seen:
                        write(check(g,key,phy,d,feed,Grid(3,240)))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("one","stress"))
    p.add_argument("path",type=Path)
    a=p.parse_args()
    study(a.path,a.mode)
