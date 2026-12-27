"""Audit the four-lane geometry off the training points.

C64 is coupled to the two actual halves for P4 and U4. Other end-header
cases are given a favorable zero-pressure boundary. The fixed feed patch
is projected onto each half with its correct area, including end truncation.
"""
from itertools import product
from dataclasses import replace
from pathlib import Path
import argparse
from comb import split,cause,H,Grid,physics,solve,write
from duct import Duct,link
from compact import Small,RATE
from flat import Panel,scenarios
from spread import fail
from layer import Challenge
from refit import B
from shape import Cut
from skip import Damage
from flare import bands

FLAT=[Panel("P4",.85,1.20),Panel("U4",.25,1.60),Panel("E4",.20,1.80)]
OTHERS=[Small("D3",.66),Small("D4",.06),Small("S5",.42),Small("S6",.06)]


def probes(g,m):
    # Physical distance measured from the midline towards one free end.
    # Include one-sided severance near the takeoff, edge and central spots.
    z=m//30
    yield "pair",((0,1),),[0],0.,.43
    yield "pair",((0,1),),[m-z],0.,.065
    yield "pair",((0,1),),[10*z],.18,.35
    yield "pair",((1,2),),[0],.5,.41
    yield "pair",((1,2),),[m-z],.5,.08
    yield "pair",((1,2),),[18*z],.44,.22
    yield "double",((0,),(0,)),[0,m-z],0.,.095
    yield "double",((0,),(0,)),[0,18*z],0.,.39
    yield "double",((0,),(0,)),[m-17*z,m-z],.07,.015
    yield "double",((1,),(1,)),[m-17*z,m-z],.4,.015
    yield "double",((1,),(1,)),[0,19*z],.405,.325
    yield "double",((2,),(2,)),[8*z,27*z],.595,.125
    # Co-occurring losses on different parts of both outskirts of a panel.
    yield "two places",((0,),(1,)),[0,m-z],.06,.01
    yield "two places",((0,),(2,)),[2*z,m-z],.06,.01
    yield "two places",((0,),(g.n-1,)),[0,0],0.,.49
    yield "two places",((1,),(2,)),[0,m-z],.5,.21


def evaluate(g,mesh,p,rate,spot,x,y,cuts,ends):
    if g.full:
        m=mesh.rows
        grid=Grid(mesh.half,m*2)
        records=[]
        for sign in (0,1):
            # Physical cuts and patch reflected together. Single header
            # plans must face the patch from both ends in turn.
            full=[(cells,m-k-m//30 if not sign else m+k) for cells,k in cuts]
            f,d=fail(g.mode,g,grid,full)
            r=solve(f,grid,p,d,Challenge(rate,spot,x,1-y if sign else y))
            records.append(dict(peak=r.peak,max_head=0.,balance=r.error*rate,side=sign))
        return max(records,key=lambda r:r["peak"])
    cases=[]
    for idx,feed in enumerate(split(rate,spot,x,y)):
        f,d=cause(g,mesh,cuts=cuts if not idx else ())
        cases.append((f,d,feed))
    r=link(cases,mesh,p,Duct(ends=ends))
    return dict(peak=r["peak"],max_head=r["max_head"],balance=r["balance"],side=0)


def exercise():
    for g in FLAT+OTHERS:
        for mesh in (Grid(3,120),Grid(5,480)):
            for u,(kind,groups,at,x,y) in enumerate(probes(g,mesh.rows)):
                cuts=list(zip(groups,at,strict=True))
                for mode in ("hard","trial"):
                    row=evaluate(g,mesh,physics(mode),RATE,.05,x,y,cuts,"both")
                    yield dict(code=g.code,grade=mode,patch=.05,x=x,y=y,test=kind,
                               id=u,mesh=f"{mesh.half}x{mesh.rows}",**row)


def margins():
    mesh=Grid(4,240)
    for g in FLAT[:2]:
        for head in ("both","left","right"):
            for theta in (1.20,1.50,1.87,2.20):
                p=replace(physics("hard"),theta=theta*1.e-6)
                for fraction in (0.,.05,.10):
                    for key,stops,cuts,x,y in scenarios(g,mesh.rows):
                        cases=[]
                        for i,feed in enumerate(split(RATE,fraction,x,y)):
                            f,d=cause(g,mesh,stops,cuts if not i else ())
                            cases.append((f,d,feed))
                        res=link(cases,mesh,p,Duct(ends=head))
                        yield dict(plan=g.code,ends=head,theta=theta,patch=fraction,test=key,**res)


def reversals():
    for h,m in ((3,240),(4,480),(5,960)):
        mesh=Grid(h,m)
        for keep in (.5,.125):
            g=bands(B,15,.12)
            p=replace(physics("hard"),retain=keep)
            f,d=fail("F6",g,mesh,[((0,1),0)])
            for deleted in (0,1):
                r=solve(replace(f,spans=f.spans[deleted:]),mesh,p,d,Challenge(3.05,.05,0,0))
                yield dict(mesh=f"{h}x{m}",test="patch",keep=keep,deleted=deleted,
                           peak=r.peak,error=r.error)
        for tag,g,d in [("two",B,Damage((0,1))),("three",B,Damage((0,1,2))),
                        ("two6",Cut(6,.18,mode="dual"),Damage(tuple(range(6))))]:
            r=solve(g,mesh,physics("hard"),d)
            yield dict(mesh=f"{h}x{m}",test=tag,keep=0,deleted=0,peak=r.peak,error=r.error)
        x=replace(B,shift=(.17,.67,1.61,2.29,3.33,3.83))
        f,d=fail("F6",x,mesh,[((3,4),m//2-m//60)])
        r=solve(f,mesh,physics("hard"),d)
        yield dict(mesh=f"{h}x{m}",test="tolerance",keep=0,deleted=0,peak=r.peak,error=r.error)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    modes={"other":exercise,"margins":margins,"reversal":reversals}
    p.add_argument("mode",choices=list(modes))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,modes[a.mode]())
