"""Investigate lower tube counts on the more conductive textile.
Keep the full-coupon, 50% and weaker assumptions separate.
"""
import argparse
from dataclasses import replace
from itertools import product
from pathlib import Path
from weave import Loop,WEAK,PENALTY,Grid,trial,save


MEDIA={
    "light":WEAK,
    "trial":replace(WEAK,theta=.935e-6),
    "lossy":replace(PENALTY,theta=.935e-6,cross_mult=2.),
    "heavy":replace(WEAK,theta=1.87e-6),
}
PARTS=[
    Loop(6,.30,near=1,far=2),Loop(6,.30,near=0,far=0),
    Loop(6,.18,near=1,far=2),Loop(6,.18,near=0,far=0),
    Loop(6,.18,near=0,far=3),Loop(4,.38,near=0,far=1),
]


def screen():
    for g in PARTS:
        for mode,phy in MEDIA.items():
            for key in ("intact","outlet","probe","pair"):
                yield trial(g,Grid(1,60),phy,key,mode)


def verify():
    for g in [PARTS[2],PARTS[3],PARTS[4]]:
        for mode in ("trial","lossy","heavy"):
            for key in ("intact","outlet","single","half","pair","double","seam","lost returns"):
                yield trial(g,Grid(2,120),MEDIA[mode],key,mode)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("screen","verify"))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    save(a.out,screen() if a.mode=="screen" else verify())
