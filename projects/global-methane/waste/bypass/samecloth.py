"""Match all alternatives on the exact same sheet and transverse conductance.

Pair failures at identical physical stations for every architecture, plus
a long and short double cut. These are fixed stress cases, not frequencies.
"""
import argparse
from dataclasses import replace
from pathlib import Path
from itertools import product
from skip import Grid,Challenge,solve
from flare import bands
from reserve import channels,write
from spread import physics,fail
from fold import Fold
from shape import Cut


def versions():
    for name in ("B","U6","Two5","Two6","Mid6","Ladder6","Plain8"):
        plan,kind=channels(name)
        yield name,plan,"F6" if kind=="fold" else kind
    yield "Mid5",Fold(5,.20,"straight"),"mid"
    yield "Mid6b",Fold(6,.22,"straight"),"mid"
    yield "Single6",Cut(6,.18),"blind"


def attacks(g,kind,mesh):
    m=mesh.rows
    z=m//60
    for j in range(g.n):
        if j+1<g.n:
            for k in (0,m//2-z,m//2,m-z):
                yield "pair",*fail(kind,g,mesh,[((j,j+1),k)])
        for k,t in ((0,m//2-z),(m//2,m-z),(0,10*z),(m-11*z,m-z),(0,m-z)):
            yield "double",*fail(kind,g,mesh,[((j,),k),((j,),t)])


def run(g,kind,mesh,points,p,spot=.05):
    best={}
    counts={}
    for test,f,d in attacks(g,kind,mesh):
        for x,y in points:
            s=solve(f,mesh,p,d,Challenge(3.05,spot,x,y))
            counts[test]=counts.get(test,0)+1
            if test not in best or best[test]["peak"]<s.peak:
                stops=[(i,d.at) for i in d.lanes]+list(d.extra)
                best[test]=dict(test=test,x=x,y=y,peak=s.peak,outlet=s.outlet,
                          cuts=" ".join(f"{i}@{int(t*mesh.rows) if t>=0 else -1}" for i,t in stops),
                          far=str(getattr(d,"far",())),disabled=str(getattr(f,"lost",())),
                          max_gradient=s.gradient,error=s.error)
    for k,row in best.items():
        yield dict(**row,count=counts[k])


def compare():
    points=[(0.,0.),(.125,.18),(.235,.05),(.305,.225),(.415,.44),(.50,.03),(.5,.5),
            (.29,.01),(.03,.10),(.29,.25),(0.,.50)]
    # The one-sided header has no y reflection symmetry.
    mesh=Grid(3,240)
    for name,plan,kind in versions():
        group=points+[(x,1-y) for x,y in points if y<.5] if kind=="blind" else points
        for keep in (0.,.125,.5):
            g=bands(plan,15,.12) if keep else plan
            p=replace(physics("hard"),retain=keep or .5)
            for r in run(g,kind,mesh,group,p):
                yield dict(layout=name,retention=keep,mesh="3x240",**r)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out,compare())
