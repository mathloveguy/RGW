"""Choose factory lane positions for clustered damage. No new parts.

Use only coarse training phases. Do not use the subsequent wider set of
damage tests to report an in-sample selection as a second validation.
"""
import argparse
from itertools import product,combinations
from pathlib import Path
from dataclasses import replace
from skip import F6,L,Grid,event,solve,Damage
from reserve import write
from spread import physics,fail


def place(a,b,c):
    if not 40<=a<b<c<2000 or min(b-a,c-b,4000-2*c)<300:
        raise ValueError("Lane or radius conflict")
    return F6(edge=a/1000,shift=tuple(q/1000 for q in (a,b,c,4000-c,4000-b,4000-a)))


def blocks(n):
    # A crushed spacer is conservatively treated as two lost turns.
    choices=[[(s,0,2),(s,1,4)] if side==0 else [(s,3,5),(s,1,4)]
             for s,side in product((0.,1.),range(2))]
    for i in combinations(range(4),n):
        yield tuple(sorted({t for j in i for t in choices[j]}))


def stress(g,mesh,case):
    m=mesh.rows
    z=m//60
    if case=="out":
        for i in range(3):
            yield g,Damage((i,))
    elif case=="joint":
        for i in range(3):
            yield event(g,m,(i,i+1),m//2,z)
    elif case=="block":
        for i in range(3):
            yield replace(g,lost=((0.,0,2),(0.,1,4),(1.,0,2),(1.,1,4))),Damage((i,))
    elif case=="same loop":
        for i,j in ((0,2),(1,4)):
            yield event(g,m,(i,j),m//2,z)
    elif case=="tandem":
        for j in range(3):
            yield fail("F6",g,mesh,[((j,),0),((j,),m//2-z)])
    elif case=="pairs":
        for i,j in combinations(range(6),2):
            yield g,Damage((i,j))
            for k in (0,5*z,m//2-z):
                yield event(g,m,(i,j),k,z)
    elif case=="blocks":
        for count in (1,2,4):
            for lost in blocks(count):
                for i in range(6):
                    yield replace(g,lost=lost),Damage((i,))
    elif case=="sweep":
        for j in range(3):
            for k in range(0,m//2):
                yield event(g,m,(j,j+1),k,z)
    elif case=="variable":
        for j in range(3):
            for k in range(0,m-z,z):
                for t in range(k+z,m,z):
                    yield fail("F6",g,mesh,[((j,),k),((j,),t)])
    else:
        raise ValueError(case)


def check(g,mesh,label,kinds):
    peak=error=0.
    count=0
    series={}
    p=physics(label)
    for case in kinds:
        worst=0.
        for f,d in stress(g,mesh,case):
            a=solve(f,mesh,p,d)
            count+=1
            error=max(a.error,error)
            worst=max(worst,a.peak)
            if a.peak>peak:
                peak=a.peak
                event_name=case
                cuts=[(i,d.at) for i in d.lanes]+list(d.extra)
                record=" ".join(f"{i}@{int(j*mesh.rows) if j>=0 else -1}" for i,j in cuts)
                lost=str(f.lost)
        series[case]=worst
    x,y,z,*_=g.centers()
    return dict(a_mm=round(1000*x),b_mm=round(1000*y),c_mm=round(1000*z),tube_m=g.material(),
                mesh=f"{mesh.half}x{mesh.rows}",material=label,test=event_name,peak=peak,
                cuts=record,disabled=lost,count=count,error=error,**series)


TRAIN=("out","joint","same loop","tandem","block")


def design():
    for a,b,c in product((60,80,100,120,140,160,180,200),
                         range(700,961,40),range(1460,1741,40)):
        g=place(a,b,c)
        if g.material()+2.4<199.5:
            yield check(g,Grid(1,60),"hard",TRAIN)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,design())
