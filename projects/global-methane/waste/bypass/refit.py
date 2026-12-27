"""Frozen Rev B. Test new damage locations and grade sensitivities.

Symmetry of the two halves and of the transverse plan is used only in the
paired phase sweep, not for the crossed-pair or block challenges.
"""
from dataclasses import replace
from itertools import product
import argparse
from pathlib import Path
from positions import TRAIN,Grid,place,check,write,stress
from spread import screen

FIXED=(220,720,1660)
B=place(*FIXED)
A=place(200,920,1640)


def challenge():
    for h,m in ((2,120),(3,240),(4,480),(5,960)):
        mesh=Grid(h,m)
        for p in (("trial","heavy","hard","target") if h<5 else ("hard","target")):
            yield check(B,mesh,p,(*TRAIN,"pairs","blocks"))


def exhaustive():
    for g,label in [(B,"heavy"),(B,"hard"),(A,"hard")]:
        yield check(g,Grid(2,120),label,("variable","sweep"))


def gaps():
    for label in ("heavy","hard","target","trial"):
        for h,m in ((2,120),(3,240),(4,480)):
            for key in ("one port","close","gaps"):
                yield screen("F6",B,Grid(h,m),label,key)


def tolerance():
    # Move each tube independently. Reflecting x makes edge-first tests
    # alone insufficient, so include all pairs and all block locations.
    for j,d in product(range(3),(-.05,-.025,.025,.05)):
        x=B.centers()
        x[j]+=d
        g=replace(B,shift=tuple(x))
        yield dict(lane=j,delta_mm=round(d*1000),**check(g,Grid(2,120),"hard",
                   ("pairs","blocks")))


if __name__=="__main__":
    modes={"challenge":challenge,"sweep":exhaustive,"gaps":gaps,"tolerance":tolerance}
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=list(modes))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,modes[a.mode]())
