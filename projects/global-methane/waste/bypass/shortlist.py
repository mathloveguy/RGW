"""Prototypes with equal-width bands, plus their lowest-parts rivals."""
import argparse
from pathlib import Path
import numpy as np
from layer import Grid
from shape import Cut, layout, challenge, write


def regular(n,e,c,w):
    return layout(n,e,np.linspace(1/c,1,c),[w]*c)


CUTS={
    "Plain8":Cut(8,.25),
    "Plain12":Cut(12,.04),
    "Plain13":Cut(13,.04),
    "Plain16":Cut(16,.125),
    "Twin6":Cut(6,.26,mode="dual"),
    "Twin7":Cut(7,.22,mode="dual"),
    "Turn10":Cut(10,.08,mode="arc"),
    "Tie7":Cut(7,.26,mode="loop"),
    "Tie8":Cut(8,.22,mode="loop"),
    "E3":regular(8,.22,3,.60),
    "E4":regular(8,.22,4,.40),
    "E4s":regular(8,.22,4,.35),
    "E6":regular(8,.22,6,.20),
    "E10":regular(8,.22,10,.12),
    "N3":regular(9,.19,3,.30),
    "N4":regular(9,.19,4,.20),
    "N4b":regular(9,.19,4,.25),
    "N6":regular(9,.19,6,.12),
    "N8":regular(9,.19,8,.12),
}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write((dict(candidate=k,**challenge(g,Grid(2,120),True))
           for k,g in CUTS.items()),a.out,1)
