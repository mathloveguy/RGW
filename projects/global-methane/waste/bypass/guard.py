"""Redundancy of the last transfer. Separate a terminal cut from loss of its tap."""
import argparse
import csv
from dataclasses import replace
from pathlib import Path
import numpy as np
from layer import Grid, Damage, Challenge, L
from shape import Cut
from cassette import LAWS, analyze, assess, save, WEAK


def guarded(n,k,u,extra=True):
    # u is the number of 120 mm modules working in parallel per landing.
    # Preserve an extra 140 mm clear gap before the final landing.
    w=.12*u
    stations=[round(L*i/k+w/2,2) for i in range(1,k)]
    if extra:
        stations.append(round(L-w-.14,2))
    stations.append(L)
    edge={8:.25,9:.20,10:.20}[n]
    return Cut(n,edge,tuple((round(b-w,2),b) for b in stations))


def pilot(g,grid):
    mids=np.array([round(.5*(a+b)*grid.rows/L) for a,b in g.spans])
    ii={0,1,grid.rows-1,grid.rows-2}
    for x in [*mids,*((mids[1:]+mids[:-1])/2)]:
        ii.update([int(x)-1,int(x)])
    for j in [0,1,g.n//2]:
        yield Damage((j,))
        for h in sorted(ii) if j==0 else [0,grid.rows//3,grid.rows//2,grid.rows-2]:
            if 0<=h<grid.rows:
                yield Damage((j,),(h+.5)/grid.rows)


def scan():
    grid=Grid(1,120)
    for n in (8,9,10):
        for u in (1,2,3):
            for k in range(3,14):
                g=guarded(n,k,u)
                law=replace(LAWS["weak"],joint=True)
                row=assess(g,law,grid,pilot(g,grid))
                yield dict(candidate=f"G{n}.{k}.{u}",law="pinch",**g.parts(),**row)


def read(code,extra=True):
    n,k,u=map(int,code[1:].split("."))
    return guarded(n,k,u,extra)


def qualify(codes):
    for code in codes:
        g=read(code)
        for key,law,phy,guard in [
            ("weak",LAWS["weak"],WEAK,True),
            ("single",replace(LAWS["weak"],joint=True),WEAK,False),
            ("pinch",replace(LAWS["weak"],joint=True),WEAK,True),
            ("fouled",replace(LAWS["clog"],joint=True),WEAK,True),
            ("lossy",replace(LAWS["weak"],joint=True),
                replace(WEAK,length_mult=1.3,connector_mult=1.5),True)]:
            product=read(code,guard)
            row=assess(product,law,Grid(2,120),phy=phy)
            yield dict(candidate=code,law=key,**product.parts(),**row)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("codes",nargs="*")
    args=p.parse_args()
    save(args.out,qualify(args.codes) if args.codes else scan())
