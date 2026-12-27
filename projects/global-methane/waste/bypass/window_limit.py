"""W4 screening. Hold transverse losses fixed while varying effective area."""
from pathlib import Path
import argparse
from scipy.optimize import brentq
from banktest import FLAT
from continuity import simulate
from reserve import write


def sweep():
    for g in FLAT[:2]:
        for case in ("middle","middle plus patch","outer pair","outside plus patch","middle plus pair"):
            for h,m in ((3,120),(4,240)):
                def margin(eta):
                    return simulate(g,case,h,m,eff=eta,loss=12.)["peak"]-100.
                a,b,c=map(margin,(.15,.30,.90))
                # Report a bracketed crossing only. Endpoints cannot prove monotonicity.
                root=brentq(margin,.15,.90,xtol=1.e-6) if a*b<0 or b*c<0 else None
                if root is not None:
                    assert margin(root-.0001)>0>margin(root+.0001)
                yield dict(ends=g.code,test=case,mesh=f"{h}x{3*m}",duct_K=12,
                           p15_pa=a+100,p30_pa=b+100,p90_pa=c+100,
                           crossing_fraction="" if root is None else root)


def refine():
    for g,case in ((FLAT[0],"outside plus patch"),(FLAT[1],"outer pair")):
        for h,m in ((3,120),(4,240),(5,480),(6,960)):
            r=simulate(g,case,h,m,eff=.30,loss=12.)
            yield dict(ends=g.code,test=case,mesh=f"{h}x{3*m}",duct_K=12,
                       effective_fraction=.30,**r)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--refine",action="store_true")
    a=p.parse_args()
    write(a.out,refine() if a.refine else sweep())
