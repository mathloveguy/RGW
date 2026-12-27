"""Two-level bend alternatives. Each end is three continuous pieces.

Crossings are a physical challenge. They are not additional flow nodes.
"""
from dataclasses import dataclass,replace
from itertools import product
import math
from pathlib import Path
import argparse
from return_test import MEDIA
from weave import Loop,trial,save,Grid


def enumerate_sets(available):
    if not available:
        yield ()
        return
    i=available[0]
    for k,j in enumerate(available[1:],1):
        if j-i<2:
            continue
        for tail in enumerate_sets(available[1:k]+available[k+1:]):
            yield ((i,j),)+tail


SETS=tuple(enumerate_sets(tuple(range(6))))


@dataclass(frozen=True)
class Over(Loop):
    def form(self):
        if self.n!=6:
            raise ValueError("Need six lanes")
        return (SETS[self.near],SETS[self.far])

    def code(self):
        return f"O{self.n}.{self.near}.{self.far}"

    def routes(self):
        # Allow 50 mm extra reach at each successive height. Extra
        # allowance of 100 mm per return for transitions. Fit bend losses
        # separately. Do not count any collection in the folded area.
        x=self.centers()
        for f,row in enumerate(self.form()):
            for k,(i,j) in enumerate(row):
                yield float(f),i,j,x[j]-x[i]+self.r*(math.pi-2)+2*k*self.step+.10,k


def course():
    for a,row in enumerate(SETS):
        for b in range(a,len(SETS)):
            for e in (.14,.20,.26,.30):
                g=Over(6,e,near=a,far=b)
                for medium in ("trial","heavy"):
                    for key in ("outlet","pair"):
                        yield trial(g,Grid(1,60),MEDIA[medium],key,medium)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    print(SETS)
    save(p.parse_args().out,course())
