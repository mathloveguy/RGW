from pathlib import Path
from itertools import product
import csv,sys
HERE=Path(__file__).resolve().parent
def parameters():
    with (HERE.parent/'heatpump/admitted.csv').open() as f: d=next(csv.DictReader(f))
    return [d[k] for k in 'recipe capacity half binding shape water kinetic ratio hot low valve depth_mm'.split()]
def cases():
    # Change one hardware characteristic at a time around the central test.
    for medium,law in [(-1,1),(1,0),(-1,0),(-1,2),(-1,3)]:
        for k,U in product([.010,.003,.001,.030],[.10,.30,1.,3.]):
            for W,E,extra,speed in [(10,20,1,3),(4,20,1,3),(25,20,1,3),(10,0,1,3),
                                     (10,40,1,3),(10,20,0,3),(10,20,1,1)]:
                if law!=1 and (W,E,extra,speed)!=(10,20,1,3):continue
                for T,rh in product([25,15,35],[.5,.2,.8]):
                    for e in (0.,.2,.4,.6,.8):
                        yield [medium,law,T,rh,k,U,W,e,E,3,extra,speed]
if __name__=='__main__':
    print(*parameters())
    for j,x in enumerate(cases()):print(j,*x)
