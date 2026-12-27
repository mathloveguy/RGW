"""R3. Keep the four terminal loops continuous across the outer receivers.

A center row receives the two tips of each loop. The other takeoff is at
two thirds of the hydraulic length down each leg. Four through tubes
obstruct the duct at the outer receivers, so stress
all five spans with the same extra loss. A blocked takeoff does not
mean a blocked run. Test the common mode separately.
"""
from dataclasses import dataclass,replace
from itertools import product
from pathlib import Path
import argparse
import math
import numpy as np
from banktest import FLAT
from compact import RATE
from lineup import load
from duct import Duct
from spread import physics
from skip import solve,Damage,Grid,L
from reserve import write

RUN=1.5*L
ALL=tuple(range(4))


@dataclass(frozen=True)
class Window:
    opened: tuple=ALL
    eff: float=.6
    width: float=.064
    at: float=2/3
    run_k: float=1.5

    @property
    def orifice(self):
        return .6e6/(4*math.pi*3**2*self.eff)**2


def challenge(g,i,key,h,m,eff,inside=False):
    # Active coordinate 0 at the middle, RUN at a terminal turn.
    grid=Grid(h,m*3)
    n=grid.rows
    step=m//30
    br=2*m
    center_off=key in ("middle","middle plus patch","middle plus pair")
    shut=key in ("outside","outside plus patch","outside plus pair","crushed") and i==0
    ends=() if center_off else ALL
    holes=() if shut else ALL
    cuts=[]
    patch=0.
    mid=0.
    if key in ("middle plus patch","outside plus patch"):
        patch=.05
        mid=RUN
    if key in ("crushed","middle plus pair","outside plus pair","edge seam","outer pair","end pair") and i==0:
        lanes=ALL if key=="crushed" else ((1,2) if inside else (0,1))
        k={"edge seam":0,"outer pair":br,"end pair":n-step}.get(key,br)
        cuts=[(j,(t+.5)/n) for t in range(k,k+step) for j in lanes]
        if k==0:
            ends=tuple(j for j in ends if j not in lanes)
        if k==br:
            holes=tuple(j for j in holes if j not in lanes)
        if k==n-step:
            g=replace(g,lost=tuple((1.,j,k) for j,k,_ in g.connections() if j in lanes or k in lanes))
    if key in ("edge seam","outer pair","end pair"):
        patch=.05
        mid={"edge seam":.01,"outer pair":L,"end pair":RUN}[key]
    # Every job needs the same global feed even if only one half is hit.
    a=RUN
    b=2*RUN if i==0 else 0.
    feed=load(a,b,patch,a+mid,.50 if inside else 0.)
    # Prevent sheet transfer at the intervening receiver. The blocked
    # grid face is half an axial cell beyond the nominal centerline.
    feed=replace(feed,seam=2/3,retain=0.)
    branch=Window(holes,eff)
    nodes=[(0,j) for j in ends]+[(1+i,j) for j in holes]
    d=Damage(extra=tuple((j,-1.) for j in ALL if j not in ends)+tuple(cuts))
    return g,grid,d,feed,branch,nodes


def simulate(g,key,h,m,eff=.60,loss=6.,inside=False):
    # One direct collector, two unobstructed references per receiver.
    # Transport through a pierced tube remains open after a header-only
    # outage. A crush across all four axes is a disconnected component.
    if key=="crushed":
        return dict(complete=0,peak="",duct="",q="",max_window="",balance="",
                    max_direct="",residual="",unserved=RATE/2,steps=0)
    jobs=[challenge(g,i,key,h,m,eff,inside) for i in range(2)]
    assert abs(sum(item[3].feed for item in jobs)-3*RATE)<1.e-10
    back=np.zeros((3,4))
    for step in range(22):
        q=np.zeros_like(back)
        peak=max_side=max_mid=0.
        for f,mesh,d,feed,branch,indices in jobs:
            bp=[back[k] for k in indices]
            s=solve(f,mesh,physics("hard"),d,feed,length=RUN,branch=branch,back=bp)
            for k,v in zip(indices,s.flows,strict=True):
                q[k]+=v
                if k[0]:
                    max_side=max(max_side,v)
                else:
                    max_mid=max(max_mid,v)
            peak=max(peak,s.peak)
        press=np.zeros_like(q)
        total=0.
        for i,row in enumerate(q):
            if abs(row.sum())<1.e-12:
                continue
            assert min(row)>=-1.e-8
            head,a,b,v=Duct(loss=1. if i==0 else loss).flow(g.centers(),row)
            press[i]=head
            total+=a+b
        err=abs(back-press).max()
        if err<1.e-6:
            break
        back=press
    else:
        raise ArithmeticError("Unconverged coupled headers")
    assert abs(total-3*RATE)<1.e-6
    return dict(complete=1,peak=peak,duct=press.max(),q=total,max_window=max_side,
                balance=abs(total-3*RATE),max_direct=max_mid,residual=err,unserved=0,steps=step+1)


def generate():
    for g in FLAT[:2]:
        for h,m in ((2,60),(3,120),(4,240)):
            for eff,k in ((.60,6.),(.30,12.),(.15,20.)):
                for test in ("intact","middle","outside","edge seam","outer pair","end pair",
                             "middle plus patch","outside plus patch","middle plus pair",
                             "outside plus pair","crushed"):
                    yield dict(ends=g.code,test=test,mesh=f"{h}x{3*m}",eff=eff,loss=k,
                               **simulate(g,test,h,m,eff,k))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out,generate())
