"""Straight, turn and twin-ended alternatives at matched material and load.

Disable near and far takeoffs if their physical locations are inside a
finite footprint. Twin legs can use their remaining connection after a cut.
"""
from dataclasses import replace,dataclass
from pathlib import Path
from itertools import product
import argparse
import math
import csv
from time import perf_counter
from fold import solve,Fold
from flow import Damage,L
from layer import Challenge,Grid
from shape import Cut
from return_test import MEDIA
from skip import F6
from weave import exposures,trial


def pairs(n):
    # Alternatives share the same inlet fabric. Default outlet penalties
    # are common. A builder must price access to either face of a roll.
    for mode in ("dual","blind","arc","mid","ladder"):
        if mode=="arc" and n%2:
            continue
        if mode in ("mid","ladder"):
            for e in (.06,.12,.18,.24,.30,.36):
                if e<=2/n+.08:
                    yield mode,Fold(n,e,"straight" if mode=="mid" else "all")
        else:
            for e in (.06,.12,.18,.24,.30,.36):
                if e<=2/n+.08:
                    yield mode,Cut(n,e,mode=mode)


@dataclass(frozen=True)
class EndLoss(Damage):
    far: tuple=()


def event(mode,n,lanes,m,z,k):
    # The dual header is assumed accessible in its entirety. One outlet
    # failure disables only one stub, not a shared trunk segment.
    loc=m//2 if mode in ("mid","ladder") else 0
    stop=[(i,(j+.5)/m) for j in range(max(k,0),min(k+z,m)) for i in lanes]
    if k<=loc<=k+z:
        stop.extend((i,-1.) for i in lanes)
    far=tuple(lanes) if (mode=="dual" and k+z>=m) else ()
    return EndLoss((stop[0][0],),stop[0][1],tuple(stop[1:]),False,far)


def tests(g,mode,m,key):
    n=g.n
    sample=range((n+1)//2)
    if key=="intact":
        yield Damage()
    elif key=="outlet":
        for i in sample:
            yield Damage((i,))
    elif key=="joint":
        for i in sample:
            yield Damage((i,i+1))
    elif key=="single":
        for i,k in product(sample,range(m)):
            yield Damage((i,),(k+.5)/m)
    elif key=="half":
        z=round(.5*m/L)
        for i,k in product(sample,range(-z+1,m)):
            yield event(mode,n,(i,),m,z,k)
    elif key in ("pair","double"):
        z=m//60
        for i,k in product(sample,range(0,m,z)):
            if key=="pair":
                yield event(mode,n,(i,i+1),m,z,k)
            else:
                for h in (2*z,10*z):
                    if k+h>=m:
                        continue
                    d,b=[event(mode,n,(i,),m,z,t) for t in (k,k+h)]
                    yield replace(d,extra=d.extra+b.extra+((i,b.at),),far=b.far)
    else:
        raise ValueError(key)


def challenge(g,mode,mesh,material,key):
    p=MEDIA[material]
    peak=maxq=err=0.
    for count,d in enumerate(tests(g,mode,mesh.rows,key),1):
        r=solve(g,mesh,p,d)
        if r.peak>peak:
            peak=r.peak
            at=d.at
            lane=d.lanes[0] if d.lanes else -1
        err=max(err,r.error)
        maxq=max(maxq,r.outlet)
    cost=g.material() if isinstance(g,Fold) else g.parts()["tube_m"]
    ports=g.n*(1+int(mode=="dual"))
    return dict(mode=mode,n=g.n,edge=g.edge,medium=material,test=key,
                tube_m=cost,ports=ports,peak=peak,maxq=maxq,lane=lane,
                station=at,count=count,mesh=f"{mesh.half}x{mesh.rows}",error=err)


def screen():
    mesh=Grid(1,60)
    for n in range(4,11):
        for mode,g in pairs(n):
            for material in ("trial","heavy"):
                yield challenge(g,mode,mesh,material,"outlet")


def save(path,it):
    start=perf_counter()
    with path.open("w",newline="") as f:
        for i,row in enumerate(it,1):
            if i==1:
                w=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                w.writeheader()
            w.writerow({k:v if isinstance(v,(int,str)) else f"{v:.9g}" for k,v in row.items()})
            f.flush()
            if i%5==0:
                print(i,row["mode"],row["n"],row["test"],round(row["peak"],2),
                      round(perf_counter()-start,2),flush=True)


def duel():
    # Include straight midline stubs at 6,8 and end-fed 8,9. The arc and
    # ladder keep every turn, even if the nearby lane is cut (optimistic).
    profiles=[
        ("dual",4,.36),("dual",5,.24),("dual",6,.18),
        ("ladder",5,.30),("ladder",6,.24),("mid",6,.06),("mid",8,.06),
        ("blind",8,.06),("blind",9,.06),("arc",8,.06)]
    for mode,n,e in profiles:
        g=next(g for code,g in pairs(n) if code==mode and g.edge==e)
        for material in ("trial","heavy"):
            for key in ("intact","outlet","joint","half","pair","double"):
                yield challenge(g,mode,Grid(2,120),material,key)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("screen","duel"))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    save(a.out,screen() if a.mode=="screen" else duel())
