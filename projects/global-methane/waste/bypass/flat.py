"""Can two ordinary planar loops replace valves, end fittings and crossings?

E = separate blind straights, U = adjacent, P = nested. All use the same
midline takeoffs. D uses both ends. Include unused stock before comparing.
"""
import argparse
from dataclasses import dataclass,replace
from itertools import product
from pathlib import Path
import csv
import math
from compact import Small,check,solve,split,Grid,H,physics,RATE,write,R
from comb import cause

INSIDE=.040
OUTSIDE=.140
TAIL=.100


@dataclass(frozen=True)
class Panel(Small):
    def connections(self):
        if self.code=="P4":
            return ((0,3,OUTSIDE),(1,2,INSIDE))
        if self.code=="U4":
            return ((0,1,INSIDE),(2,3,INSIDE))
        return ()

    def routed(self):
        x=self.centers()
        for i,j,lead in self.connections():
            if (1.,i,j) not in self.lost:
                assert x[j]-x[i]>=2*R
                yield 1.,i,j,x[j]-x[i]+(math.pi-2)*R+2*lead

    def stock(self):
        if self.connections():
            return sum(math.ceil(1000*(2*(H+TAIL)+ell)) for _,_,_,ell in self.routed())
        if self.full:
            return self.n*math.ceil(1000*(2*H+(2 if self.mode=="dual" else 1)*TAIL))
        return self.n*math.ceil(1000*(H+TAIL))


def scenarios(g,m):
    z=m//30
    yield "center",(),(((0,1),0),),0.,.5
    yield "inner",(),(((1,2),0),),.50,.5
    yield "far",(),(((0,1),m-z),),0.,0.
    yield "tail",(),(((0,),0),((0,),m-z)),0.,0.
    yield "span",(),(((0,),m-11*z),((0,),m-z)),0.,0.
    yield "inner span",(),(((1,),0),((1,),m-z)),.50,0.
    yield "bank edge",(0,3),(),0.,0.
    yield "bank inside",(1,2),(),.5,.25
    yield "pair inside",(),(((1,2),m-z),),.5,0.
    yield "tail inside",(),(((2,),m-11*z),((2,),m-z)),.50,0.
    yield "lateral",(),(((0,1),0),),.25,.25


def tune():
    mesh=Grid(2,60)
    p=physics("hard")
    for code in ("P4","U4","E4"):
        for a,b in product(range(100,901,50),range(900,1801,50)):
            if b-a<350:
                continue
            g=Panel(code,a*.001,b*.001)
            values={}
            for label,stops,cuts,x,y in scenarios(g,mesh.rows):
                f,d=cause(g,mesh,stops,cuts)
                feed=next(split(RATE,.05,x,y))
                r=solve(f,mesh,p,d,feed,length=H)
                values[label]=r.peak
            yield dict(code=code,a=a,b=b,length=g.length(),half_mm=g.stock(),
                coil_mm=3*g.stock(),test=max(values,key=values.get),peak=max(values.values()),**values)


def choose(path):
    with path.open() as f:
        rows=list(csv.DictReader(f))
    for code in ("P4","U4","E4"):
        group=[r for r in rows if r["code"]==code and int(r["coil_mm"])<=198000]
        best=min(group,key=lambda r:float(r["peak"]))
        yield Panel(code,int(best["a"])*.001,int(best["b"])*.001)


def verify(path):
    for g in choose(path):
        for mode in ("hard","trial"):
            for patch in (0.,.05):
                yield from check(g,4,240,mode,patch,not patch)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("tune","verify"))
    p.add_argument("out",type=Path)
    p.add_argument("--trial",type=Path)
    a=p.parse_args()
    write(a.out,tune() if a.mode=="tune" else verify(a.trial))
