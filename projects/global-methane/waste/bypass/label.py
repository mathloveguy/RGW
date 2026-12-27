"""Do smaller pressure peaks translate to more tagged air at equal throughput?

Ideal common takeoff pressure for every option. No credit for the header.
Re-solve both halves at a common offset on each iteration. A tagged portion
can be lost to the competing sink while unlabelled air enters elsewhere.
This experiment uses no site data and establishes no gas revenue.
"""
from pathlib import Path
import argparse
from itertools import product
from scipy.optimize import brentq
from source import Sink
from comb import split,cause,H
from banktest import FLAT,OTHERS
from spread import fail,physics
from compact import RATE
from skip import Grid,Challenge,Damage,L,solve
from reserve import write


def cases(g,m,label,h=2):
    x,y,f=(0.,.43,.05)
    if label=="even":
        f=0.
    lanes=()
    k=0
    if label=="edge":
        lanes=(0,)
    if label=="pair":
        lanes=(0,1)
    if label=="500":
        # Put the leading boundary on lane 1, then reflect the same
        # 500 mm footprint toward the nearest neighboring lane.
        lanes=tuple(i for i,t in enumerate(g.centers()) if t<=g.centers()[0]+.50000001)
    if label=="remote":
        lanes=(0,1)
        k=m-m//30
        y=.01
    if g.full:
        mesh=Grid(h,m*2)
        if lanes:
            a,d=fail(g.mode,g,mesh,[(lanes,m-k-m//30)])
        else:
            a,d=g,Damage()
        yield a,d,mesh,Challenge(RATE,f,x,y),L
    else:
        mesh=Grid(h,m)
        for idx,s in enumerate(split(RATE,f,x,y)):
            a,d=cause(g,mesh,cuts=((lanes,k),) if not idx and lanes else ())
            yield a,d,mesh,s,H


def compare(entries,r,ceiling):
    cache={}
    def gap(h):
        if h not in cache:
            out=tagged=escape=foreign=0.
            peak=0.
            for g,d,mesh,f,length in entries:
                b=Sink(h,r*RATE*length/L)
                v=solve(g,mesh,physics("hard"),d,f,length=length,boundary=b)
                peak=max(v.peak,peak)
                out+=b.gross
                tagged+=b.labelled
                escape+=b.released
                foreign+=b.admitted
            assert abs(tagged+escape-RATE)<1.e-6
            cache[h]=dict(offset=h,gross=out,labelled=tagged,loss=escape,
                          foreign=foreign,share=tagged/RATE,peak=peak)
        return cache[h]["gross"]-RATE*ceiling
    h=100.
    if gap(h)>0:
        h=brentq(gap,0.,h,xtol=1.e-6)
    return cache[h]


def resolution():
    for h,m in ((2,60),(3,120),(4,240)):
        for g in FLAT[:2]+[OTHERS[1],OTHERS[-1]]:
            for test in ("intact","pair","500"):
                entries=list(cases(g,m,test,h))
                r=compare(entries,.5,1.)
                yield dict(layout=g.code,test=test,mesh=f"{h}x{m}",**r)


def series():
    for g in FLAT+OTHERS:
        for test in ("even","intact","edge","pair","500","remote"):
            for rate,ceiling in product((.1,.5,1.),(1.,1.10)):
                r=compare(list(cases(g,60,test)),rate,ceiling)
                yield dict(layout=g.code,test=test,rate=rate,ceiling=ceiling,**r)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--fine",action="store_true")
    args=p.parse_args()
    write(args.out,resolution() if args.fine else series())
