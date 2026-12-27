"""C64 comparison. Opposite legs vent separately into the same open test duct.

Resolve each independent half, with distributed inlet on the active 15.25 m
and no mass transfer between the two sheets. Each outlet has the original
0.20 m equivalent loss and its own single-entry penalty. Any pressure
variation inside a real duct costs additional head. Measure it separately.
"""
from pathlib import Path
from itertools import combinations,product
from dataclasses import replace
import argparse
import math
from refit import B
from reserve import channels,write
from spread import physics,fail
from fold import Fold
from flow import L,Damage
from skip import Grid,Challenge,solve
from flare import bands

H=L/2


def half(name):
    if name=="B":
        return replace(B,pickup=0.,lost=tuple((0.,i,j) for i,j in B.form()[0]))
    if name=="U6":
        g=channels(name)[0]
        return replace(g,pickup=0.,lost=tuple((0.,i,j) for i,j in g.form()[0]))
    if name=="Ladder6":
        return replace(
            channels(name)[0],pickup=0.,lost=tuple((0.,j) for j in range(5)))
    if name.startswith("End"):
        return Fold(int(name[3:]),.22,"straight",pickup=0.)
    raise ValueError(name)


def cause(g,mesh,blocks=(),cuts=(),tear=False):
    m=mesh.rows
    z=m//30
    lost=set(g.lost)
    stop={(j,-1.) for j in blocks}
    spans=list(g.spans)
    for lanes,k in cuts:
        assert k>=0 and k+z<=m
        for j in lanes:
            if k==0:
                stop.add((j,-1.))
            stop.update((j,(t+.5)/m) for t in range(k,k+z))
            if k+z==m:
                if hasattr(g,"form"):
                    lost.update((1.,i,h) for i,h in g.form()[1] if j in (i,h))
                elif g.mode=="all":
                    lost.update((1.,i) for i in (j-1,j) if 0<=i<g.n-1)
        if tear:
            spans=[(a,b) for a,b in spans if b<=k*H/m or a>=(k+z)*H/m]
    return replace(g,lost=tuple(sorted(lost)),spans=tuple(spans)),Damage(extra=tuple(sorted(stop)))


def list_cases(g,mesh,full=False):
    m=mesh.rows
    z=m//30
    yield "intact",(),()
    lanes=range(g.n)
    for j in lanes:
        yield "one",(j,),()
        if j<g.n-1:
            pts=range(0,m-z+1,z) if full else (0,1,m//2,m-z)
            for a in pts:
                yield "pair",(),(((j,j+1),a),)
        for a,b in ((0,m-z),(0,10*z),(m-11*z,m-z)):
            yield "double",(),(((j,),a),((j,),b))
    for k in (2,3):
        for sub in combinations(lanes,k):
            yield "bank"+str(k),sub,()


def split(q,patch=0.,x=0.,y=0.):
    # y is measured from one remote end of the whole roll. Integrate
    # the truncated Gaussian analytically to set the half duty. The
    # other half receives the complementary patch, reflected in y.
    for center in (H-y*L,y*L-H):
        base=q*(1-patch)/2
        def integral(t):
            return math.erf((t-center)/(2*math.sqrt(2)))
        w=(integral(H)-integral(0))/(integral(H)-integral(-H))
        extra=q*patch*w
        yield Challenge(base+extra,extra/(base+extra),x,center/H)


def benchmark(name,mesh,mode,rate,patch=0.,band=0.,tear=False,full=False,penalty=1.):
    g=half(name)
    p=physics(mode)
    p=replace(p,connector_mult=p.connector_mult*penalty)
    if band:
        g=replace(g,spans=tuple((H-i-.12,H-i) for i in reversed(range(15))))
        p=replace(p,retain=band)
    best={}
    counts={}
    coords=[(0,0),(.29,.01),(.125,.18),(.5,.25),(0,.5),(.5,.5)] if patch else [(0,0)]
    for test,blocked,cuts in list_cases(g,mesh,full):
        f,d=cause(g,mesh,blocked,cuts,tear)
        if sum(1 for _,t in d.extra if t<0)==g.n:
            continue
        for x,y in coords:
            # Both halves see the same family of possible failures, so
            # take the union of their separate maxima. The remote half
            # outside the patch can still have a peak at the seam.
            for idx,feed in enumerate(split(rate,patch,x,y)):
                if idx and (not patch or y==.5):
                    continue
                r=solve(f,mesh,p,d,feed,length=H)
                counts[test]=counts.get(test,0)+1
                if test not in best or best[test]["peak"]<r.peak:
                    best[test]=dict(test=test,peak=r.peak,peak_outlet=r.outlet,
                        x=x,y=y,side=idx,share=feed.feed/rate,
                        stops=" ".join(str(i) for i in blocked),cuts=str(cuts),
                        error=r.error,gradient=r.gradient)
    for k,row in best.items():
        yield dict(plan=name,mesh=f"{mesh.half}x{mesh.rows}",grade=mode,
                   q=rate,patch=patch,band=band,tear=int(tear),penalty=penalty,
                   **row,count=counts[k])


def generate(what):
    if what=="compare":
        for name in ("B","U6","Ladder6","End4","End5","End6","End8"):
            for q in (.576111111111,3.05):
                for grade in ("hard","trial"):
                    yield from benchmark(name,Grid(3,120),grade,q,full=True)
    elif what=="patch":
        for name in ("B","U6","Ladder6","End4","End6"):
            for q,band,tear in ((.576111111111,0.,False),(3.05,0.,False),
                                (3.05,.50,False),(3.05,.50,True)):
                yield from benchmark(name,Grid(3,120),"hard",q,.05,band,tear)
    elif what=="limits":
        for mesh in (Grid(2,60),Grid(3,120),Grid(4,240),Grid(5,480)):
            for penalty in (1.,2.,3.):
                yield from benchmark("B",mesh,"hard",3.05,penalty=penalty)
    elif what=="bank":
        for name in ("B","U6","Ladder6","End6"):
            g=half(name)
            for mesh in (Grid(3,120),Grid(4,240)):
                for lost in combinations(range(6),3):
                    f,d=cause(g,mesh,lost)
                    r=solve(f,mesh,physics("hard"),d,Challenge(3.05/2),length=H)
                    yield dict(plan=name,mesh=f"{mesh.half}x{mesh.rows}",test="bank",
                        lost="".join(str(i+1) for i in lost),peak=r.peak,
                        outlet=r.outlet,error=r.error)
    else:
        raise ValueError(what)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("compare","patch","limits","bank"))
    p.add_argument("out",type=Path)
    args=p.parse_args()
    write(args.out,generate(args.mode))
