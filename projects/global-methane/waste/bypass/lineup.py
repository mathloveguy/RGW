"""Three panels and shared collectors. Test the actual topology at fixed area.

S3 has two dual-ended center spans and returns on the outer half spans.
P3 repeats three independent P4 panels. D3x4 means three dual-ended spans
of four tubes each. Each row is coupled to its own two ambient references.
"""
from dataclasses import replace
from pathlib import Path
from itertools import product
import argparse
import numpy as np
from flat import Panel
from compact import Small,RATE
from banktest import FLAT
from reserve import write
from comb import H,split,cause
from spread import physics,fail
from skip import L,Grid,Damage,solve,Challenge
from duct import Duct
from rivals import EndLoss


def pieces(code):
    """(plan, low and high global coordinates in active metres, header indices).
    Reversed half pieces use decreasing coordinates, from header to turn.
    """
    terminal=FLAT[1 if code=="U3" else 0]
    dual=Small("D4",.06)
    if code in ("D3x4","D600","D500"):
        if code=="D600":
            dual=Small("D4",.60,1.45)
        elif code=="D500":
            dual=Small("D4",.50,1.50)
        for i in range(3):
            yield dual,i*L,(i+1)*L,i,i+1
    elif code=="P3":
        for i in range(3):
            yield terminal,i*L+H,i*L,i,None
            yield terminal,i*L+H,(i+1)*L,i,None
    elif code in ("S3","U3","aligned"):
        if code=="aligned":
            dual=Small("D4",.85,1.20)
        yield terminal,H,0.,0,None
        yield dual,H,H+L,0,1
        yield dual,H+L,H+2*L,1,2
        yield terminal,H+2*L,3*L,2,None
    else:
        raise ValueError(code)


def load(a,b,patch,mid,x):
    import math
    base=RATE*(3-patch)*abs(a-b)/(3*L)
    # Move 5% of ONE 122 m² panel duty, not 5% of the 366 m² row.
    def cdf(v):
        return math.erf((v-mid)/(2*math.sqrt(2)))
    part=RATE*patch*abs(cdf(b)-cdf(a))/(cdf(3*L)-cdf(0.))
    return Challenge(base+part,part/(base+part),x,(mid-a)/(b-a))


def network(code,test,h,m):
    # Use an absolute damage location across all plans. For "row", a
    # complete receiver is out and the affected source must still balance.
    z=H/30
    patch=0. if test in ("intact","row 1","row 2","row 3","row 4") else .05
    which=int(test[-1])-1 if test.startswith("row ") else -1
    band={"outer":(0.,.50),"two":(H-z,0.),"near":(H-z,.50),
          "middle":(H+L-z,.50),"wide":(H+L-z,1.50),
          "last":(3*L-z,.50)}
    start,width=band.get(test,(0,0))
    center=start+z/2
    xfeed=0.
    lost=0.
    jobs=[]
    names=set()
    for g,a,b,left,right in pieces(code):
        length=abs(b-a)
        mesh=Grid(h,m*(2 if g.full else 1))
        fronts=(left,right) if g.full else (left,)
        names.update(fronts)
        feed=load(a,b,patch,center,xfeed)
        limbs=[]
        if test in band and min(a,b)<center<max(a,b):
            begin=round((center-a)/(b-a)*mesh.rows-m/60)
            lanes=tuple(i for i,x in enumerate(g.centers()) if x<=width+1.e-8)
            if test=="two":
                lanes=(0,1)
            if lanes:
                limbs.append((lanes,begin))
        if g.full:
            if limbs:
                f,d=fail("dual",g,mesh,limbs)
            else:
                f=g
                d=EndLoss(extra=tuple((j,-1.) for j in range(4)) if left==which else (),
                          far=tuple(range(4)) if right==which else ())
        elif left==which:
            lost+=feed.feed
            continue
        else:
            f,d=cause(g,mesh,cuts=limbs)
        points=[]
        for i,n in enumerate(fronts):
            for j,x in enumerate(g.centers()):
                if i==0 and (j,-1.) in d.extra:
                    continue
                if i==1 and j in d.far:
                    continue
                points.append((n,float(x)))
        jobs.append((f,d,mesh,feed,length,points))
    assert abs(sum(j[3].feed for j in jobs)+lost-3*RATE)<1.e-10
    return jobs,names,lost


def coupled(code,test,h,m):
    jobs,names,lost=network(code,test,h,m)
    pressure={key:0. for job in jobs for key in job[5]}
    grid={n:sorted(x for i,x in pressure if i==n) for n in names}
    for t in range(20):
        peak=0.
        rates={key:0. for key in pressure}
        for g,d,mesh,feed,length,coords in jobs:
            v=solve(g,mesh,physics("hard"),d,feed,length=length,back=[pressure[k] for k in coords])
            peak=max(v.peak,peak)
            for key,q in zip(coords,v.flows,strict=True):
                rates[key]+=q
        new={}
        total=0.
        for n,xs in grid.items():
            if not xs:
                continue
            dp,l,r,_=Duct().flow(xs,[rates[n,x] for x in xs])
            total+=l+r
            new.update({(n,x):p for x,p in zip(xs,dp)})
        err=max(abs(new[k]-pressure[k]) for k in pressure)
        if err<1.e-6:
            break
        pressure=new
    else:
        raise ArithmeticError("Unresolved header pressure")
    assert abs(total+lost-3*RATE)<1.e-6
    return dict(code=code,test=test,mesh=f"{h}x{m}",peak_connected=peak,unserved=lost,
                complete=int(lost==0),q=total,max_duct=max(new.values()),min_station=min(rates.values()),
                residual=err,steps=t+1)


def series():
    for code in ("P3","S3","U3","aligned","D3x4"):
        for h,m in ((2,60),(4,240)):
            for test in ("intact","outer","two","near","middle","wide","last",
                         "row 1","row 2","row 3","row 4"):
                if test=="row 4" and code!="D3x4":
                    continue
                yield coupled(code,test,h,m)


def matched():
    for code in ("D3x4","D600","D500"):
        for test in ("intact","row 1","row 2","row 3","row 4"):
            yield coupled(code,test,4,240)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--matched",action="store_true")
    a=p.parse_args()
    write(a.out,matched() if a.matched else series())
