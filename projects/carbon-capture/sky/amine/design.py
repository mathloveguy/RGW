"""Generate a reproducible set of paired fan schedules over the laboratory region."""
from pathlib import Path
import argparse, csv, itertools, math
from scipy.stats import qmc

HERE=Path(__file__).resolve().parent
NAMES='id v T a P L speed target factor trigger hot end purge kC kW cells dt step tolerance'.split()
GRID=list(itertools.product((15,20,25,30,35),(.20,.35,.50,.65,.80)))


def pairs(n=9):
    # log-uniform velocity/depth and outlet pressure. Duplicate fan controls
    # differ only in whether the second speed is active.
    pts=qmc.Sobol(5,scramble=True,seed=2081).random_base2(n)
    for j,(a,b,c,d,e) in enumerate(pts):
        rate=2.0*(7.5**a)
        hot=85+35*b
        end=2.5*16.**c
        factor=.30+.67*d
        trigger=.28+.60*e
        for var in [False,True]:
            yield 2*j+int(var),rate,hot,end,(factor if var else 1.),trigger


def rows(n):
    for design,rate,hot,end,factor,trigger in pairs(n):
        for g,(t,rh) in enumerate(GRID):
            for v in range(4):
                j=(design*len(GRID)+g)*4+v
                yield [j,v,t,rh,100.,.010,.01*rate,.750,factor,trigger,hot,end,2.,
                       1.,1.,28,10.,.05,.0003]


def emit(name,rows):
    with Path(name).open('w') as f:
        for row in rows:
            print(*[format(x,'.11g') for x in row],file=f)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest')
    p.add_argument('--power',type=int,default=9)
    p.add_argument('--list',action='store_true')
    a=p.parse_args()
    if a.list:
        with open(a.dest,'w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('design ratio hot end multiplier trigger'.split())
            w.writerows(pairs(a.power))
    else: emit(a.dest,rows(a.power))
