"""Refine positions once around the first, coarse candidate and freeze the pick."""
import argparse
import csv
from itertools import product
from pathlib import Path
from positions import Grid,place,TRAIN,write,check

FINE=tuple(product(range(180,261,20),range(700,801,20),range(1640,1761,20)))


def tune():
    for pos in FINE:
        g=place(*pos)
        if g.material()+2.4<199.5:
            yield check(g,Grid(2,120),"hard",TRAIN)


def pick(path):
    with path.open() as f:
        rows=list(csv.DictReader(f))
    x=min(rows,key=lambda r:(float(r["peak"]),float(r["tube_m"])))
    p=tuple(int(x[k]) for k in ("a_mm","b_mm","c_mm"))
    return p


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,tune())
    print(pick(a.out))
