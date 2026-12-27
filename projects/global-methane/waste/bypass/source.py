"""Synthetic clean-air competition with a distributed bypass to a second sink.

Use a conserved mathematical label on the supplied air. No tracer chemical,
gas operation, mixing rule for reactions, atmospheric credit or revenue.
The comparison shares the same outlet budget and total flow limit.
"""
import argparse
from dataclasses import dataclass,replace
from pathlib import Path
import csv
from time import perf_counter
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from scipy.optimize import brentq
from faults import RIVALS,impairment,PINCH,WEAK
from tail import shape,FOLD
from layer import Layout,Grid,Damage,Challenge,solve_grid
from shape import Cut


@dataclass
class Sink:
    reference: float            # Pa over collector
    rate: float                 # L/s exchanged by whole strip per 100 Pa

    def conductance(self,x,y):
        if not (self.reference>=0 and self.rate>=0 and np.isfinite([self.rate,self.reference]).all()):
            raise ValueError("Invalid reference or leak rate")
        area=np.outer(y,x)
        return area/area.sum()*(self.rate/100)

    def track(self,a,b,q,source,exchange):
        n=len(source)
        i,j=np.where(q>=0,a,b),np.where(q>=0,b,a)
        if np.any(i==n-1):
            raise ArithmeticError("A collector returned flow")
        rate=np.abs(q)
        # Each node, including the collector (last), mixes its arrivals.
        # At identical pressure, q=0, so no non-zero circulation exists.
        arrival=coo_matrix((rate,(j,i)),shape=(n,n)).tocsr()
        admitted=(-exchange).clip(min=0.)
        vent=exchange.clip(min=0.)
        inflow=np.bincount(j,rate,n)+source+admitted
        M=diags(np.where(inflow==0,1.,inflow))-arrival
        x=spsolve(M,source)
        self.labelled=float(x[-1]*inflow[-1])
        self.released=float(x@vent)
        self.gross=float(inflow[-1])
        self.admitted=float(admitted.sum())
        self.escaping=float(vent.sum())
        if (not np.isfinite(x).all() or x.min()<-1.e-8 or x.max()>1+1.e-8 or
                abs(self.labelled+self.released-source.sum())>2.e-6*source.sum()):
            raise ArithmeticError("Label or concentration failed")


def budget(g,phy,feed,d,law,grid,rate,ceiling=1.10,limit=100.):
    # Compare with either an equal head allowance or equal total outlet
    # volume, whichever is tighter. Do not infer extra gas from throughput.
    target=ceiling*feed.feed
    tests={}
    def run(h):
        if h not in tests:
            env=Sink(h,rate)
            result=solve_grid(g,d,phy,feed,grid,centers=g.centers(),separate=law,boundary=env)
            tests[h]=(env,result.peak)
        return tests[h][0].gross-target
    h=limit
    if run(h)>1.e-7:
        if run(0)>0:
            raise ValueError("Fixed inflow exceeds sink budget at zero offset")
        h=brentq(run,0.,limit,xtol=1.e-6)
    env,peak=tests[h]
    return dict(allowance=h,peak=peak,gross=env.gross,tagged=env.labelled,
                to_other=env.released,foreign_in=env.admitted,gross_to_other=env.escaping,
                purity=env.labelled/env.gross,share=env.labelled/feed.feed)


def challenge():
    pool={"T9.10.1":(shape("T9.10.1"),WEAK),"T9.12.1":(shape("T9.12.1"),WEAK),
          "Plain8":(Cut(8,.25),WEAK),"Plain9":(Cut(9,.10),WEAK),**RIVALS}
    grid=Grid(2,120)
    for name,(g,phy) in pool.items():
        initial=replace(FOLD,shield=True) if g.spans else Challenge()
        for label,q,spot in [("low",.14425,0.),("uniform",3.05,0.),
                              ("spot",3.05,.20),("high",4.60,0.)]:
            feed=replace(initial,feed=q,spot=spot,x=.03,y=.77)
            for damage,d,law in [
                ("intact",Damage(),PINCH),
                ("outlet",Damage((0,)),PINCH),
                ("pinch",Damage((0,),.78),PINCH),
                ("crush",*impairment(0,94*30.5/120,.5,120)),
                ("common",Damage(tuple(range(g.n)),.5,bridge_lost=True),None)]:
                for rate in (.305,1.525,3.05):
                    r=budget(g,phy,feed,d,law if g.spans else None,grid,rate)
                    yield dict(candidate=name,trial=label,damage=damage,rate=rate,feed=q,**r)


def run(path):
    start=perf_counter()
    with path.open("w",newline="") as f:
        for i,r in enumerate(challenge()):
            if i==0:
                w=csv.DictWriter(f,fieldnames=list(r),lineterminator="\n")
                w.writeheader()
            w.writerow({k:v if isinstance(v,(int,str)) else f"{v:.9g}" for k,v in r.items()})
            if (i+1)%60==0:
                f.flush()
                print(i+1,r["candidate"],round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    run(p.parse_args().out)
