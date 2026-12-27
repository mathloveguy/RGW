"""Redistribute nested tube lengths at constant combined stock per coil."""
from pathlib import Path
import argparse
from flat import Panel
from reserve import write
from continuity import simulate

CASES=("intact","middle","outside","edge seam","outer pair","end pair",
       "middle plus patch","outside plus patch","outside plus pair","middle plus pair")


def offer(a):
    return Panel("P4",a/1000,(2050-a)/1000)


def holdout():
    # Equal-area and equal-stock candidates. Challenge the two middle
    # lanes together as well as the first two. This can strand an inner U.
    for a in (400,500,600,850):
        for inside in (False,True):
            for test in CASES:
                if inside and test in ("intact","middle","outside"):
                    continue
                yield dict(edge_mm=a,next_mm=2050-a,test=test,eta=.30,duct_K=12,
                           position="axis" if inside else "edge",mesh="4x720",
                           **simulate(offer(a),test,4,240,eff=.30,loss=12.,inside=inside))


def finalist():
    for h,m,eta,loss in ((4,240,.60,6.),(5,480,.30,12.)):
        for inside in (False,True):
            for test in CASES:
                if inside and test in ("intact","middle","outside"):
                    continue
                yield dict(edge_mm=600,next_mm=1450,test=test,eta=eta,duct_K=loss,
                           position="axis" if inside else "edge",mesh=f"{h}x{3*m}",
                           **simulate(offer(600),test,h,m,eff=eta,loss=loss,inside=inside))


def trials():
    for a in range(350,851,50):
        g=offer(a)
        for test in CASES:
            yield dict(edge_mm=a,next_mm=2050-a,test=test,eta=.30,duct_K=12,
                       mesh="2x180",**simulate(g,test,2,60,eff=.30,loss=12.))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--holdout",action="store_true")
    p.add_argument("--finalist",action="store_true")
    a=p.parse_args()
    write(a.out,finalist() if a.finalist else holdout() if a.holdout else trials())
