"""Open end bands in full contact. No pressure-connected fittings added.
This best-contact case assigns the earlier weak geonet law to short strips.
Inlet aperture is neither duplicated nor enlarged. Verify contact first.
"""
import argparse
from dataclasses import replace
from itertools import product
from pathlib import Path
from refit import B
from reserve import write
from duty import samples
from spread import physics
from skip import L,Challenge,Grid,solve


def bands(g,count,w,spacing=1.,setback=0.):
    locations=[(setback+i*spacing,setback+i*spacing+w) for i in range(count)]
    return replace(g,spans=tuple(locations+[(L-b,L-a) for a,b in reversed(locations)]))


def inspect(g,mesh,medium,points,fraction=.05):
    # A loss that removes the nearby transverse material too can revert to
    # the case without bands. Keep this favorable branch as a diagnostic.
    by={}
    counts={}
    for key,plan,d in samples(g,mesh):
        for x,y in points:
            case=Challenge(3.05,fraction,x,y)
            r=solve(plan,mesh,physics(medium),d,case)
            counts[key]=counts.get(key,0)+1
            if key not in by or by[key]["peak"]<r.peak:
                cuts=[(i,d.at) for i in d.lanes]+list(d.extra)
                blocked=" ".join(f"{i}@{int(j*mesh.rows) if j>=0 else -1}" for i,j in cuts)
                by[key]=dict(test=key,material=medium,mesh=f"{mesh.half}x{mesh.rows}",
                        fraction=fraction,x=x,y=y,peak=r.peak,maxport=r.outlet,cuts=blocked,
                        inactive=str(plan.lost),highest_gradient=r.gradient,error=r.error)
    for key,row in by.items():
        yield dict(**row,count=counts[key])


def scan():
    points=[(.29,.01),(.03,.10),(.29,.25),(.5,.5)]
    for n,w,step,delta in [(0,0.,0.,0.),(1,.12,1.,0.),(1,.24,1.,0.),(1,.5,1.,0.),
                           (1,1.,1.,0.),(2,.12,1.,0.),(2,.24,1.,0.),
                           (3,.12,1.,0.),(4,.12,1.5,0.),(6,.12,1.,0.),(6,.24,1.,0.),
                           (5,.12,3.,0.),(10,.12,1.5,0.),(15,.12,1.,0.)]:
        g=bands(B,n,w,step,delta)
        for r in inspect(g,Grid(2,120),"hard",points):
            yield dict(per_end=n,web=w,spacing=step,setback=delta,area=8*n*w,**r)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out,scan())
