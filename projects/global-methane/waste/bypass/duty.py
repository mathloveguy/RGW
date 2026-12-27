"""Rev B where uniform delivery and equal takeoff pressures can break down.

Probe short-separation, half-length, two-joint and adjacent failures. Apply
a distributed clean feed plus one localized patch. A separate intact
header budget is the available margin above the last pressure reference.
"""
from pathlib import Path
import argparse
import math
from itertools import product
from dataclasses import replace
from scipy.optimize import brentq
from refit import A,B
from reserve import write
from spread import physics,fail
from skip import Grid,Challenge,Damage,solve


def samples(g,mesh):
    m=mesh.rows
    z=m//60
    yield "intact",g,Damage()
    for j in range(6):
        yield "stub",g,Damage((j,))
        if j<5:
            for k in (0,m//2-z,m//2,m-z):
                yield "pair",*fail("F6",g,mesh,[((j,j+1),k)])
        for a,b in [(0,m//2-z),(m//2,m-z),(0,10*z),(m-11*z,m-z)]:
            yield "double",*fail("F6",g,mesh,[((j,),a),((j,),b)])


def patch():
    mesh=Grid(2,120)
    # Only one quadrant of the source face needed for the symmetric
    # layouts. Both ends, edges and center pressure pickups are retained.
    for obj,g in [("A",A),("B",B)]:
        for label in ("heavy","hard"):
            for u in (.576111111111,3.05):
                for spot in (0.,.05,.20):
                    by={}
                    count={}
                    for name,f,d in samples(g,mesh):
                        pts=[(.03,.10),(.03,.47),(.29,.01),(.29,.25),(.5,.5)]
                        for x,y in (pts if spot else pts[:1]):
                            s=solve(f,mesh,physics(label),d,Challenge(u,spot,x,y))
                            count[name]=count.get(name,0)+1
                            if name not in by or s.peak>by[name]["peak"]:
                                codes=[(i,d.at) for i in d.lanes]+list(d.extra)
                                by[name]=dict(layout=obj,mode=label,q=u,fraction=spot,test=name,x=x,y=y,
                                      peak=s.peak,margin=100-s.peak,outlet=s.outlet,
                                      lost=" ".join(f"{j}@{int(t*mesh.rows) if t>=0 else -1}" for j,t in codes),
                                      disabled=str(f.lost))
                    for name,row in by.items():
                        yield dict(**row,count=count[name])


def envelope():
    mesh=Grid(2,120)
    for name,g in [("A",A),("B",B)]:
        for material in ("trial","heavy","hard","target"):
            p=physics(material)
            # Keep one symmetric edge cluster and selected interior cases.
            items=list(samples(g,mesh))
            for tag in ("intact","pair","double"):
                group=[(f,d) for k,f,d in items if k==tag and
                       (not d.lanes or d.lanes[0]<3)]
                def peak(q):
                    return max(solve(f,mesh,p,d,Challenge(q)).peak for f,d in group)
                for head in (65.,85.,100.):
                    q=brentq(lambda r:peak(r)-head,.05,10.,xtol=1.e-6)
                    yield dict(layout=name,mode=material,test=tag,budget=head,q=q,
                               check=peak(q),count=len(group))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("patch","envelope"))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,patch() if a.mode=="patch" else envelope())
