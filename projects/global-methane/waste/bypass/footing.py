"""Recheck the end-band gain on unused source locations and simple controls."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import argparse
from duty import samples
from skip import Grid,Challenge,solve
from refit import B
from reserve import channels,write
from spread import physics,fail
from flare import bands


def scenes(name,g,kind,mesh):
    n=g.n
    m=mesh.rows
    z=m//60
    i0,i1=(0,m-z) if kind=="dual" else (m//2-z,m//2)
    if name.startswith("B"):
        kind="F6"
    for j in range(n):
        if j+1<n:
            for k in sorted({0,m-z,i0,i1}):
                yield "pair",*fail(kind,g,mesh,[((j,j+1),k)])
        for k,t in ((0,m//2-z),(m//2,m-z),(0,10*z),(m-11*z,m-z),(0,m-z)):
            yield "double",*fail(kind,g,mesh,[((j,),k),((j,),t)])


def series():
    points=[(0.,0.),(.125,.18),(.235,.05),(.305,.225),(.415,.44),(.50,.03),(.5,.5)]
    alternatives=[
        ("B",B,"F6",1.),("B-end",bands(B,2,.12),"F6",1.),
        ("B-wide",bands(B,15,.12),"F6",1.),
        ("B-poor",bands(B,15,.12),"F6",.25),
        ("Ladder6",*channels("Ladder6"),1.),
        ("Two6",*channels("Two6"),1.)]
    for name,g,kind,retain in alternatives:
        for mesh in (Grid(2,120),Grid(3,240)):
            p=physics("hard")
            p=replace(p,retain=p.retain*retain)
            counts={}
            best={}
            for test,f,d in scenes(name,g,kind,mesh):
                for x,y in points:
                    a=solve(f,mesh,p,d,Challenge(3.05,.05,x,y))
                    counts[test]=counts.get(test,0)+1
                    if test not in best or best[test]["peak"]<a.peak:
                        cuts=[(i,d.at) for i in d.lanes]+list(d.extra)
                        best[test]=dict(layout=name,test=test,mesh=f"{mesh.half}x{mesh.rows}",
                            x=x,y=y,retention=p.retain,peak=a.peak,outlet=a.outlet,
                            cuts=" ".join(f"{i}@{int(t*mesh.rows) if t>=0 else -1}" for i,t in cuts),
                            far=str(getattr(d,"far",())),disabled=str(getattr(f,"lost",())),
                            max_gradient=a.gradient,error=a.error)
            for k,row in best.items():
                yield dict(**row,count=counts[k])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out,series())
