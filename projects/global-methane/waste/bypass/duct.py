"""Pressure penalty of a transverse, open-ended, square test duct.

Segment-by-segment resistance sensitivity. Components use the air weight
rho = 1.2 kg/m3. The laminar term uses a round tube of hydraulic diameter
D, not a claim to the exact entrance or square duct solution. Add an
independent Darcy term and a transit loss coefficient on each span.
There is no pressure recovery. No component has a field rating.
"""
from dataclasses import dataclass,replace
from itertools import product
from pathlib import Path
import argparse
import math
import numpy as np
from scipy.optimize import brentq
from comb import H,half,split,cause
from compact import Small,RATE
from spread import physics
from skip import L,Damage,Challenge,Grid,solve
from reserve import write


@dataclass(frozen=True)
class Duct:
    d: float=.05
    f: float=.060
    loss: float=1.
    ends: str="both"  # pressure references only

    def flow(self,x,rates):
        spans=np.diff(np.r_[0.,x,4.])
        assert (spans>0.).all()
        assert len(rates)==len(x)
        assert min(self.d,self.f,self.loss)>0
        if self.ends not in ("both","left","right"):
            raise ValueError("Unknown outlet")
        R=32*1.81e-5*spans/self.d**2
        B=.6*(self.loss+self.f*spans/self.d)
        factor=1.e-3/self.d**2
        cumulative=np.r_[0.,np.cumsum(rates)]
        def drop(left):
            v=factor*(cumulative-left)
            return R*v+B*v*abs(v)
        total=cumulative[-1]
        assert total>0
        if self.ends=="both":
            left=brentq(lambda s:drop(s).sum(),0.,total,xtol=1.e-13)
        else:
            left=total if self.ends=="left" else 0.
        dp=drop(left)
        p=-np.cumsum(dp)[:-1]
        if self.ends=="right":
            p+=sum(dp)
        v=(cumulative-left)*factor
        assert min(p)>-1.e-9
        if self.ends=="both":
            assert abs(sum(dp))<1.e-9
        return p.clip(0.),left,total-left,max(abs(v))


def link(halves,mesh,material,duct):
    x=halves[0][0].centers()
    take=[]
    for g,d,feed in halves:
        np.testing.assert_allclose(x,g.centers())
        take.append([j for j in range(g.n) if (j,-1.) not in d.extra])
        assert not d.lanes and g.pickup==0
    back=np.zeros(len(x))
    for n in range(40):
        rates=np.zeros(len(x))
        flows=[]
        for (g,d,feed),idx in zip(halves,take):
            r=solve(g,mesh,material,d,feed,length=H,back=back[idx])
            rates[idx]+=r.flows
            flows.append(r)
        p,a,b,v=duct.flow(x,rates)
        if min(rates)<-1.e-7:
            raise ArithmeticError("Review header reverse flow separately")
        err=max(abs(back-p))
        if err<5.e-7:
            break
        back=p
    else:
        raise ArithmeticError("Header pressures not converged")
    mismatch=abs(a+b-sum(c.feed for _,_,c in halves))
    assert mismatch<1.e-7
    return dict(peak=max(r.peak for r in flows),max_head=max(back),left=a,right=b,speed=v,
                outlet=max(r.outlet for r in flows),balance=mismatch,err_pa=err,it=n+1,
                pair_rates=" ".join(f"{u:.7f}" for u in rates))


def choice(name):
    if name=="B":
        return half(name),3.05
    return {"H3":Small("H3",.66),"H4":Small("H4",.54,1.20),
            "U4":Small("U4",.30,1.70),"E4":Small("E4",.54,1.70)}[name],RATE


def series():
    for name in ("B","H3","H4","U4","E4"):
        g,rate=choice(name)
        for h,m in ((3,120),(5,480)):
            mesh=Grid(h,m)
            z=m//30
            for test,stops,cut in (("intact",(),()),("near",(),(((0,1),0),)),
                                   ("far",(),(((0,1),m-z),)),
                                   ("span",(),(((0,),0),((0,),m-z))),
                                   ("one",(0,),()),("outer",(0,g.n-1),()),
                                   ("first three",(0,1,2),())):
                if len(stops)>=g.n:
                    continue
                for duty in (("same","one side") if cut else ("same",)):
                    cases=[]
                    for idx,feed in enumerate(split(rate)):
                        f,d=cause(g,mesh,stops,cut if not idx or duty=="same" else ())
                        cases.append((f,d,feed))
                    for end in ("both","right"):
                        spec=Duct(ends=end)
                        yield dict(layout=name,rate=rate,test=test,extent=duty,ends=end,
                                   mesh=f"{h}x{m}",**link(cases,mesh,physics("hard"),spec))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out,series())
