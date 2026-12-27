"""Challenge the implicit short-separation assumption and retune the cheapest rival.

Each 508.33 mm event wipes the local outlets when it reaches them. A
closure at a return deactivates that return. Keep end ladder connections
in the low-cost optimistic benchmark. No confirmed distribution of damage.
"""
import argparse
from dataclasses import replace
from itertools import product
from pathlib import Path
import math
from time import perf_counter
from skip import F6,Grid,solve,Damage
from shape import Cut
from fold import Fold
from weave import event
from rivals import event as straight
from reserve import MEDIA,write
from flow import L


def plans(tune=False):
    if tune:
        for e in (.04,.08,.10,.12,.14,.16,.20,.24,.28):
            yield "dual",Cut(5,e,mode="dual")
        return
    yield "F6",F6()
    yield "dual",Cut(5,.12,mode="dual")
    yield "dual",Cut(6,.18,mode="dual")
    yield "ladder",Fold(6,.24,"all")


def fail(name,g,mesh,indices):
    m=mesh.rows
    z=m//60
    cuts=set()
    f=g
    for cells,k in indices:
        if name=="F6":
            a,d=event(f,m,cells,k,z)
            f=replace(a,lost=f.lost+a.lost)
        else:
            d=straight(name,g.n,cells,m,z,k)
        cuts.update([(j,d.at) for j in d.lanes]+list(d.extra))
    d=replace(d,lanes=(),at=-1.,extra=tuple(sorted(cuts)))
    # Far-end connection lost whenever *either* hit intersects the end.
    if name=="dual":
        far=set(i for cells,k in indices if k+z>=m for i in cells)
        d=replace(d,far=tuple(sorted(far)))
    return f,d


def make(name,g,grid,test):
    m=grid.rows
    z=m//60
    n=g.n
    lanes=range((n+1)//2)
    if test=="intact":
        yield g,Damage()
    elif test=="one port":
        for j in lanes:
            yield g,Damage((j,))
    elif test=="pair":
        for j,k in product(range(n//2),range(m+1-z)):
            yield fail(name,g,grid,[((j,j+1),k)])
    elif test=="one":
        for j,k in product(lanes,range(m+1-z)):
            yield fail(name,g,grid,[((j,),k)])
    elif test=="all gaps":
        for i,k in product(lanes,range(0,m-z,z)):
            for v in range(k+z,m,z):
                yield fail(name,g,grid,[((i,),k),((i,),v)])
    elif test=="gaps":
        for j in lanes:
            for gap in (z,2*z,10*z,20*z,28*z,29*z,30*z,40*z,58*z,59*z):
                for k in sorted({0,m//2-gap-z,m//2-gap,m//2-z,m//2,m-gap-z}):
                    if 0<=k<=m-gap-z:
                        yield fail(name,g,grid,[((j,),k),((j,),k+gap)])
    elif test=="close":
        probes=(0,1,10*z,m//2-z-1,m//2-z,m//2-z//2,m//2,m//2+1,m-z-1,m-z)
        for j,k in product(range(n//2),probes):
            yield fail(name,g,grid,[((j,j+1),k)])
    else:
        raise ValueError(test)


def physics(label):
    if label in MEDIA:
        return MEDIA[label]
    if label=="hard":
        return replace(MEDIA["lossy"],theta=1.87e-6)
    if label=="target":
        return replace(MEDIA["lossy"],theta=2.20e-6)
    raise ValueError(label)


def screen(name,g,grid,label,key):
    phy=physics(label)
    peak=maxerr=0.
    for count,(f,d) in enumerate(make(name,g,grid,key),1):
        s=solve(f,grid,phy,d)
        maxerr=max(maxerr,s.error)
        if s.peak>peak:
            peak=s.peak
            loss=str(getattr(f,"lost",()))
            cuts=[(i,d.at) for i in d.lanes]+list(d.extra)
            pair=" ".join(f"{j}@{int(t*grid.rows) if t>=0 else -1}" for j,t in cuts)
            end=str(getattr(d,"far",()))
    return dict(name=name,n=g.n,edge=g.edge,test=key,mode=label,theta=phy.theta,
                mesh=f"{grid.half}x{grid.rows}",peak=peak,cuts=pair,far=end,turns=loss,
                count=count,error=maxerr)


def series(mode):
    for name,g in plans(mode=="offset"):
        if mode=="offset":
            keys=["intact","one port","one","pair","gaps"]
            labels=["heavy","trial"]
            meshes=[Grid(2,120)]
        elif mode=="broad":
            keys=["all gaps"]
            labels=["heavy","hard"]
            meshes=[Grid(1,60)]
        elif mode=="final":
            keys=["one port","pair","gaps"]
            labels=["heavy","hard","target"]
            meshes=[Grid(3,240)]
        elif mode=="edge":
            keys=["close","gaps"]
            labels=["heavy","hard","target"]
            meshes=[Grid(4,480)]
        for mesh,label,key in product(meshes,labels,keys):
            yield screen(name,g,mesh,label,key)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("offset","broad","final","edge"))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,series(a.mode))
