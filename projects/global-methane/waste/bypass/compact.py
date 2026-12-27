"""Small central takeoff panels tested at the lower example duty.
The end of a blind straight leg is sealed. Each return is unbroken.
"""
from dataclasses import dataclass,replace
from itertools import product
from pathlib import Path
import argparse
import numpy as np
import math
from comb import H,split,list_cases,cause
from spread import physics,fail
from skip import Grid,Challenge,solve,LOW,HIGH,ARC,RUN,R
from flow import Damage,L
from reserve import write
from shape import Cut

RATE=.017*4*L/3.6
PATTERNS={
    "H3":((0,2,0),),
    "H4":((0,2,0),(1,3,1)),
    "U4":((0,1,0),(2,3,0)),
    "N4":((0,3,1),(1,2,0)),
    "E3":(),"E4":(),"E5":(),"E6":(),
    "D3":(),"D4":(),"D5":(),"S5":(),"S6":(),"S8":()}


@dataclass(frozen=True)
class Small:
    code: str
    edge: float
    second: float=0.
    lost: tuple=()
    spans: tuple=()
    pickup: float=0.

    @property
    def n(self):
        return int(self.code[1])

    @property
    def mode(self):
        return "dual" if self.code.startswith("D") else "blind"

    @property
    def full(self):
        return self.code[0] in "DS"

    def centers(self):
        if self.second:
            assert self.n==4
            return np.array([self.edge,self.second,4-self.second,4-self.edge])
        return np.linspace(self.edge,4-self.edge,self.n)

    def form(self):
        return ((),tuple((i,j) for i,j,_ in self.connections()))

    def connections(self):
        return PATTERNS[self.code]

    def routed(self):
        x=self.centers()
        for i,j,top in PATTERNS[self.code]:
            if (1.,i,j) in self.lost:
                continue
            width=x[j]-x[i]
            assert width>=2*R
            reach=HIGH+ARC-RUN if top else LOW
            yield 1.,i,j,width+(math.pi-2)*R+2*reach

    def length(self):
        return self.n*L+2*sum(x[-1] for x in self.routed())


def events(g,grid,full):
    if not g.full:
        for test,blocked,cuts in list_cases(g,grid,full):
            if test=="bank3":
                continue
            f,d=cause(g,grid,blocked,cuts)
            yield test,f,d,(blocked,cuts)
        return
    mode=g.mode
    m=grid.rows
    z=m//60
    yield "intact",g,Damage(),()
    for j in range(g.n):
        yield "one",g,Damage((j,)),(j,)
        if j+1<g.n:
            for a in (range(0,m-z+1,z) if full else (0,1,m//2-z,m//2,m-z)):
                event=[((j,j+1),a)]
                yield "pair",*fail(mode,g,grid,event),event
        for a,b in ((0,m//2-z),(m//2,m-z),(0,10*z),(m-11*z,m-z),(0,m-z)):
            event=[((j,),a),((j,),b)]
            yield "double",*fail(mode,g,grid,event),event
        for k in range(j+1,g.n):
            yield "bank2",g,Damage((j,k)),(j,k)


def sources(g,patch):
    points=[(0.,0.),(.25,.01),(0.,.25),(.5,.25),(0.,.5),(.5,.5)]
    for x,y in (points if patch else points[:1]):
        if g.full:
            for t in ([y,1-y] if patch and y<.5 else [y]):
                yield x,t,0,Challenge(RATE,patch,x,t)
        else:
            for j,r in enumerate(split(RATE,patch,x,y)):
                if not j or (patch and y<.5):
                    yield x,y,j,r


def check(g,h,m,grade,patch=0.,all_stations=False):
    mesh=Grid(h,m*(2 if g.full else 1))
    phy=physics(grade)
    n={}
    worst={}
    for test,f,d,where in events(g,mesh,all_stations):
        for x,y,side,source in sources(g,patch):
            r=solve(f,mesh,phy,d,source,length=L if g.full else H)
            n[test]=n.get(test,0)+1
            if test not in worst or worst[test]["peak"]<r.peak:
                worst[test]=dict(test=test,peak=r.peak,x=x,y=y,side=side,out=r.outlet,
                                 lost=str(where),error=r.error)
    for k,row in worst.items():
        yield dict(plan=g.code,edge=g.edge,second=g.second,metres=g.length(),q=RATE,
                   grid=f"{h}x{mesh.rows}",material=grade,patch=patch,**row,count=n[k])


def tune():
    for name in PATTERNS:
        for a in (.06,.18,.30,.42,.54,.66):
            if a>2/int(name[1])+.05:
                continue
            for b in ((1.,1.2,1.4,1.6,1.7) if name in ("H4","U4","N4","E4") else (0.,)):
                if b and b-a<.32:
                    continue
                yield from check(Small(name,a,b),2,60,"hard")


def select(path):
    import csv
    picks={}
    with path.open() as f:
        for r in csv.DictReader(f):
            key=(r["plan"],float(r["edge"]),float(r["second"]))
            if r["test"]!="bank2":
                picks[key]=max(picks.get(key,0.),float(r["peak"]))
    for name in PATTERNS:
        _,design=min((v,k) for k,v in picks.items() if k[0]==name)
        yield Small(*design)


def confirm(path,patch):
    for g in select(path):
        for grade in ("hard","trial"):
            yield from check(g,3,120,grade,patch,not patch)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("tune","verify","patch"))
    p.add_argument("output",type=Path)
    p.add_argument("--trial",type=Path)
    a=p.parse_args()
    write(a.output,tune() if a.mode=="tune" else confirm(a.trial,.05 if a.mode=="patch" else 0.))
