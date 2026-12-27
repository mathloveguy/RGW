"""Refine the edge-lane transition and check sustained performance conditions.
The 100 Pa/3.05 L/s criterion is internal. Never set plant controls from it.
"""
from dataclasses import replace
from itertools import product
from pathlib import Path
import argparse
from skip import F6,MEDIA,Challenge,Grid,solve,Damage
from reserve import phases,write,record
from weave import event


def corner():
    g=F6()
    for n,h in ((120,2),(240,3),(480,4),(960,5)):
        mesh=Grid(h,n)
        for source in ("trial","lossy"):
            for th in ((.935,1.87) if source=="trial" else (1.7,1.87,2.,2.2)):
                p=replace(MEDIA[source],theta=th*1.e-6)
                for k in ("paired","trapped","block","far apart"):
                    for f,d in phases(g,n,k):
                        if h>=5 and d.lanes[0]!=0:
                            continue
                        yield record(f,d,k,p,mesh,Challenge(),source,"threshold grid")


def extended(g,mesh,name):
    n=mesh.rows
    z=n//60
    if name=="pair phase":
        for i in range(3):
            for k in range(0,n-z+1):
                yield event(g,n,(i,i+1),k,z)
    elif name=="double phase":
        for i in range(3):
            for k in range(0,n-11*z+1):
                a,d=event(g,n,(i,),k,z)
                b,e=event(a,n,(i,),k+10*z,z)
                yield replace(b,lost=a.lost+b.lost),replace(d,extra=d.extra+e.extra+((i,e.at),))
    elif name=="paired outlets":
        for i in range(3):
            yield g,Damage((i,i+1))
    else:
        raise ValueError(name)


def rotate():
    for probe in ("trial","heavy","lossy"):
        for n,h in ((120,2),(240,3)):
            mesh=Grid(h,n)
            for name in ("pair phase","double phase","paired outlets"):
                for f,d in extended(F6(),mesh,name):
                    for tag in ["onset"] if probe!="lossy" else ["1.87","2.20"]:
                        p=MEDIA[probe]
                        if probe=="lossy":
                            p=replace(p,theta=float(tag)*1.e-6)
                        yield record(f,d,name,p,mesh,Challenge(),probe,"phase sweep")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("mesh","phase"))
    p.add_argument("out",type=Path)
    args=p.parse_args()
    write(args.out,corner() if args.mode=="mesh" else rotate())
