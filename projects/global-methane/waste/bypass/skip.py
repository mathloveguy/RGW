"""F6. Actual single-layer and raised returns. All dimensions here in m.
A common undamaged pressure reference sits at the center of the strip.
The two directions of approach share a 200 mm equivalent outlet stub.
A common blocked outlet disables BOTH approaching tubes. The center seam,
tube end transitions and supports are separate bench qualification items.
"""
from dataclasses import dataclass,replace
from itertools import product
import argparse
from pathlib import Path
import math
from weave import Loop,trial,save,event,exposures,solve,Grid,Damage,L,Challenge
from return_test import MEDIA

LOW=.080
HIGH=.250
Z=.040
RUN=.150
R=.120
BEND=(RUN**2+Z**2)/(4*Z)
ANGLE=2*math.atan(Z/RUN)
ARC=2*BEND*ANGLE
BASE=((0,2),(1,4),(3,5))
# Same pressure source, same stock, all returns in the same plane.
SIMPLE=((0,1),(2,3),(4,5))


@dataclass(frozen=True)
class F6(Loop):
    edge: float=.20
    r: float=R
    near: int=0
    far: int=0
    plain: bool=False

    def form(self):
        return (SIMPLE,SIMPLE) if self.plain else (BASE,BASE)

    def code(self):
        return "U6" if self.plain else "F6"

    def routes(self):
        x=self.centers()
        for side,row in enumerate(self.form()):
            for i,j in row:
                raised=i==1 and not self.plain
                reach=HIGH+ARC-RUN if raised else LOW
                ell=x[j]-x[i]+self.r*(math.pi-2)+2*reach
                yield float(side),i,j,ell,int(raised)


def coarse():
    for plain in (False,True):
        for edge in (.14,.18,.20,.24,.28):
            g=F6(edge=edge,plain=plain)
            for mode in ("trial","lossy","heavy"):
                for key in ("outlet","probe","pair"):
                    yield trial(g,Grid(1,60),MEDIA[mode],key,mode)


def verify():
    for plain in (False,True):
        for mode in ("trial","heavy","lossy","light"):
            for key in ("intact","outlet","single","half","pair","double","seam","lost returns"):
                yield trial(F6(plain=plain),Grid(2,120),MEDIA[mode],key,mode)


def fine():
    for mode in ("trial","heavy","lossy"):
        for key in ("intact","outlet","probe","pair","double"):
            yield trial(F6(),Grid(3,240),MEDIA[mode],key,mode)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("coarse","verify","fine"))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    save(a.out,{"coarse":coarse,"verify":verify,"fine":fine}[a.mode]())
