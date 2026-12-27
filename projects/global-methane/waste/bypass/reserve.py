"""Where does F6 stop working? Re-evaluate near the worst damage phases.
Separate a fixed-flow test from competition for a labelled, inert inflow.
Do not interpret any label as landfill gas or assign it a dollar value.
"""
from dataclasses import replace
from itertools import product
from pathlib import Path
import argparse
import csv
from time import perf_counter
import numpy as np
from scipy.optimize import brentq
from skip import F6,Grid,MEDIA,event,solve,Challenge,Damage,L
from shape import Cut
from fold import Fold
from rivals import event as other
from source import budget


def phases(g,m,how):
    z=m//60
    js=range(3)
    if how=="paired":
        for j in js:
            for k in (0,z,5*z,m//2-z-1,m//2-z,m//2-z//2,m//2,m//2+1):
                yield event(g,m,(j,j+1),k,z)
    elif how=="trapped":
        for j in js:
            for k in (0,1,2*z,m//2-12*z,m//2-10*z):
                f,d=event(g,m,(j,),k,z)
                t,r=event(f,m,(j,),k+10*z,z)
                yield replace(t,lost=f.lost+t.lost),replace(d,extra=d.extra+r.extra+((j,r.at),))
    elif how=="far apart":
        # Co-failures in the *same* connected loop can isolate most of it.
        for i,j in ((0,2),(1,4),(3,5),(0,5)):
            yield event(g,m,(i,j),m//2,z)
            yield g,Damage((i,j))
    elif how=="block":
        # One or two crossing blocks fail and take both traversing U's
        # with them. Test the coincident loss of one center stub.
        hood=[(0.,0,2),(0.,1,4)]
        for both in (False,True):
            lost=hood+([(1.,0,2),(1.,1,4)] if both else [])
            for j in js:
                yield replace(g,lost=tuple(lost)),Damage((j,))
    elif how=="healthy":
        yield g,Damage()
    elif how=="outlet":
        for j in js:
            yield g,Damage((j,))
    else:
        raise ValueError(how)


def record(g,d,kind,phy,mesh,feed,label,what):
    s=solve(g,mesh,phy,d,feed)
    stops=sorted(set((i,int(min(mesh.rows-1,t*mesh.rows)) if t>=0 else -1)
                     for i,t in [*((i,d.at) for i in d.lanes),*d.extra]))
    return dict(test=kind,check=what,mode=label,theta=phy.theta,
                cuts=" ".join(f"{i}@{j}" for i,j in stops),
                x=feed.x,y=feed.y,patch=feed.spot,q=feed.feed,
                lane=d.lanes[0] if d.lanes else -1,at=d.at,removed=str(g.lost),
                other=" ".join(f"{j}@{int(t*mesh.rows) if t>=0 else -1}" for j,t in d.extra),
                peak=s.peak,outlet=s.outlet,imbalance=s.error,
                mesh=f"{mesh.half}x{mesh.rows}")


def convergence():
    g=F6()
    for name in ("trial","heavy","lossy"):
        for k in ("paired","trapped","far apart","block"):
            for h,n in ((1,60),(2,120),(3,240),(4,480)):
                mesh=Grid(h,n)
                for f,d in phases(g,n,k):
                    yield record(f,d,k,MEDIA[name],mesh,Challenge(),name,"mesh")


def shocks():
    g=F6()
    mesh=Grid(2,120)
    for name in ("trial","heavy"):
        for k in ("healthy","outlet","paired","trapped"):
            for q in (.14425,.576111111111,1.,3.05,4.6):
                for x,y,spot in ([(0.,.5,0.)] if q!=3.05 else
                       [(0.,.5,0.),(.03,.90,.05),(.03,.90,.2),(.5,.5,.05),(.5,.8,.2)]):
                    def scan():
                        for f,d in phases(g,mesh.rows,k):
                            yield record(f,d,k,MEDIA[name],mesh,
                                         Challenge(q,spot,x,y),name,"source")
                            if spot and d.lanes:
                                # Include the reflection of each event by
                                # instead reflecting the source.
                                for r,s in ((1-x,y),(x,1-y),(1-x,1-y)):
                                    yield record(f,d,k,MEDIA[name],mesh,Challenge(q,spot,r,s),
                                                 name,"reflected source")
                    yield max(scan(),key=lambda r:r["peak"])


def write(path,it):
    start=perf_counter()
    with path.open("w",newline="") as f:
        for i,row in enumerate(it,1):
            if i==1:
                w=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                w.writeheader()
            w.writerow({k:v if isinstance(v,(int,str)) else f"{v:.10g}" for k,v in row.items()})
            f.flush()
            if i%10==0:
                print(i,row["test"],round(perf_counter()-start,2),flush=True)


def channels(name):
    if name=="B":
        from positions import place
        return place(220,720,1660),"fold"
    if name=="F6":
        return F6(),"fold"
    if name=="U6":
        return F6(plain=True),"fold"
    if name=="Two5":
        return Cut(5,.12,mode="dual"),"dual"
    if name=="Two6":
        return Cut(6,.18,mode="dual"),"dual"
    if name=="Plain8":
        return Cut(8,.06),"blind"
    if name=="Mid6":
        return Fold(6,.06,"straight"),"mid"
    if name=="Ladder6":
        return Fold(6,.24,"all"),"ladder"
    raise ValueError(name)


def tagged():
    # Same absolute impairment stations. Additional header tests target
    # each unit's actual collection point. Each cluster disables two lanes.
    mesh=Grid(2,120)
    m=mesh.rows
    a=m//60
    for name in ("B","F6","U6","Plain8","Two5","Two6","Ladder6","Mid6"):
        g,key=channels(name)
        for media in ("trial","heavy"):
            for q in (.576111111111,3.05):
                for tag,k,size in (("healthy",0,0),("one port",0,0),
                                   ("two ports",0,0),("pair start",0,2),
                                   ("pair center",m//2,2),("pair outer",m*4//5,2)):
                    f=g
                    if not size:
                        d=Damage({"healthy":(),"one port":(0,),"two ports":(0,1)}[tag])
                    elif key=="fold":
                        f,d=event(g,m,(0,1),k,a)
                    else:
                        d=other(key,g.n,(0,1),m,a,k)
                    for rate in (.305,1.525,3.05):
                        r=budget(f,MEDIA[media],Challenge(q),d,None,mesh,rate)
                        yield dict(candidate=name,medium=media,q=q,test=tag,rate=rate,**r)


def thresholds():
    # Fit no data here. For each damage pattern, carry the same tube
    # penalties through the whole bracket. Peak pressure need not be
    # attained on the same lane as the inlet or single-hole test.
    mesh=Grid(2,120)
    for label in ("trial","lossy"):
        for k in ("paired","trapped","outlet"):
            tests=list(phases(F6(),mesh.rows,k))
            def ceiling(theta,q):
                p=replace(MEDIA[label],theta=theta*1.e-6)
                return max(solve(g,mesh,p,d,Challenge(q)).peak for g,d in tests)
            bisection=brentq(lambda x:ceiling(x,3.05)-100.,.12,7.24,xtol=1.e-5)
            for u in (.935,1.87):
                cap=brentq(lambda x:ceiling(u,x)-100.,.01,9.,xtol=1.e-5)
                yield dict(test=k,scenario=label,min_theta_micro=bisection,
                           q_3_05_at_theta=ceiling(bisection,3.05),
                           given_theta_micro=u,limit_l_s=cap,at_limit=ceiling(u,cap),
                           tested_positions=len(tests))


if __name__=="__main__":
    modes={"tag":tagged,"hot":shocks,"mesh":convergence,"limit":thresholds}
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=list(modes))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    write(a.out,modes[a.mode]())
