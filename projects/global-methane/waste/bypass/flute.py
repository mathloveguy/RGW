"""Routed transverse channels inside a sacrificial clean-air coupon.

Pressure Pa, geometry mm, flows L/s, viscosity Pa s. The unit is a pair of
smooth perforated witnesses connected through a 120 mm wide twin-wall strip.
A deliberately pessimistic gallery clearance represents the narrowest space
between the curved witness and the tops of rib remnants. It is not a seal.
"""
from dataclasses import dataclass
from functools import lru_cache
import argparse
import csv
import math
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import spsolve
from flow import graph
from assay import limits

MU=1.81e-5
RHO=1.2
P=3.       # rib spacing
MASS={3:500,4:800,5:1000,6:1500}  # grams/m^2
# Fit dry work losses in aperture.csv at n=12, r=3D, 7D and 40D plenums.
# Pa per u and u^2, u in L/(s m) across a 120 mm witness.
FIT={"P1":(17.89328,64.29057),"P2":(5.99813,56.02429),
     "F1":(15.55798,59.02660),"F2":(5.03184,47.89701)}


def gauge(h):
    # Solve for the smaller common skin/rib thickness equivalent to
    # the measured areal mass with unfilled 900 kg/m^3 polypropylene.
    md=MASS[h]/900
    return ((2*P+h)-math.sqrt((2*P+h)**2-8*P*md))/4


@lru_cache(maxsize=500)
def conductance(a,b):
    """Stokes duct solution for m^3/s per Pa/m, no slip at all four walls."""
    if min(a,b)<=0:
        raise ValueError("Blocked passage")
    h,w=sorted((a/1000,b/1000))
    n=np.arange(1,102,2)
    corr=1-192*h/(np.pi**5*w)*np.sum(np.tanh(n*np.pi*w/(2*h))/n**5)
    return w*h**3*corr/(12*MU)


@dataclass(frozen=True)
class Stock:
    h: int=5
    slot: float=8.
    depth: float=2.5
    intrusion: float=.4   # loss of clearance at the pipe relative to rigid geometry
    crush: float=.10     # relative loss of flute clear height away from groove
    exit_k: float=3.     # both ends of a channel together
    throat_k: float=1.   # extra loss per aperture for near-wall turning
    gallery_k: float=0.  # extra local loss per 3 mm of travel along a gallery

    def dimensions(self):
        t=gauge(self.h)
        w=P-t
        h=(self.h-2*t)*(1-self.crush)
        if not (0<self.slot<25 and t<self.depth<self.h-t
                and 0<=self.crush<1 and self.intrusion>=0):
            raise ValueError("Nonphysical stock")
        sag=12.5-math.sqrt(12.5**2-(self.slot/2)**2)
        return t,w,h,self.depth-sag-self.intrusion

    def rib_limit(self,E,ratio=1.):
        # Pinned-column warning only, in kPa per plan area.
        t=gauge(self.h)*ratio
        return 1000*math.pi**2*E*t**3/(12*(self.h-2*t)**2*P)


@dataclass(frozen=True)
class Pattern:
    port: str="P2"
    index: int=0             # half-pitch shifts of the right tube
    loss: str="none"


def ducts(s,layout,pitch):
    """Node 0 is the inlet. Last node is the outlet, set to zero."""
    t,w,h,gap=s.dimensions()
    if gap<=0 or pitch<=s.slot or min(s.exit_k,s.throat_k,s.gallery_k)<0:
        raise ValueError("No gallery or invalid hardware")
    # 80 stations per side spaced 1.5 mm. Closed ends at 0 and 120.
    # x=0 in y below is a rib center. Flutes occupy the odd stations.
    y=np.arange(81)
    a,b=1+y,82+y
    n=163
    dia=int(layout.port[-1])
    count=20//dia**2
    rows=(np.arange(count)+.5)*(80/count)
    ia=a[rows.astype(int)]
    ib=b[((rows+layout.index)%80).astype(int)]
    if layout.loss in ("inlet","two"):
        ia=np.delete(ia,count//2)
    if layout.loss=="two":
        ib=ib[1:]
    live=np.ones(40,bool)
    if layout.loss=="ends":
        live[::2]=False
    elif layout.loss=="island":
        live[10:30]=False
    elif layout.loss not in ("none","inlet","two"):
        raise ValueError("Unknown obstruction")
    taps=np.where(live)[0]*2+1
    ng=160
    nc=len(taps)
    nh=len(ia)+len(ib)
    i=np.r_[a[:-1],b[:-1],a[taps],np.zeros(len(ia),int),ib]
    j=np.r_[a[1:],b[1:],b[taps],ia,np.full(len(ib),n)]
    ag=1.5e-6/conductance(gap,s.slot)
    ac=(pitch-s.slot)*1.e-6/conductance(w,h)
    aa,bb=FIT[layout.port]
    # Nominal coupon pitch in metres per hole. Translate its local
    # flow to flux. Do not rescale the remaining ports after a loss.
    pa=count/.12
    af=.25*math.pi*dia**2
    lin=np.r_[np.full(ng,ag),np.full(nc,ac),np.full(nh,aa*pa)]
    dim=np.r_[np.full(ng,gap*s.slot),np.full(nc,w*h),np.full(nh,af)]
    k=np.r_[np.full(ng,.5*s.gallery_k),np.full(nc,s.exit_k),np.full(nh,s.throat_k)]
    sq=.5*RHO*1.e6*k/(dim**2)
    sq[-nh:]+=bb*pa**2
    dh=np.r_[np.full(ng,2*gap*s.slot/(gap+s.slot)),np.full(nc,2*w*h/(w+h)),np.full(nh,dia)]
    return n,i,j,lin,sq,dim,dh,ng,nc,nh,pa


def solve(s,layout,pitch=500.,flux=.25):
    n,i,j,lin,sq,dim,dh,ng,nc,nh,pa=ducts(s,layout,pitch)
    load=.12*flux
    if load<=0:
        raise ValueError("Missing clean air rate")
    p=np.zeros(n+1)
    for it in range(40):
        dp=p[i]-p[j]
        root=np.sqrt(lin*lin+4*sq*abs(dp))
        q=2*dp/(lin+root)
        r=(np.bincount(i,q,n+1)-np.bincount(j,q,n+1))
        r[0]-=load
        r[n]+=load
        if abs(r).max()<1.e-9*load:
            break
        p[:n]-=spsolve(graph(i,j,1/root,n),r[:n])
    else:
        raise ArithmeticError("Micro network did not converge")
    assert abs(dp@q-p[0]*load)<1.e-7 and min(p)>-1.e-7
    velocity=1000*abs(q)/dim
    re=RHO*velocity*.001*dh/MU
    work=dp*q/load
    f=abs(q[-nh:])*pa
    return dict(head=p[0],gallery=work[:ng].sum(),flutes=work[ng:ng+nc].sum(),
                openings=work[-nh:].sum(),re_g=max(re[:ng]),re_f=max(re[ng:ng+nc]),
                re_p=max(re[-nh:]),local_min=min(f),local_max=max(f),balance=abs(r).max(),
                gap=s.dimensions()[-1])


def series():
    # Same free area in every aperture family. The 0.4 mm closure is a
    # scenario. The near-contact case probes when larger holes cease to help.
    for h in (4,5,6):
        for depth in (1.5,2.,2.5,3.):
            for intrusion in (.0,.4,.8,1.2):
                s=Stock(h=h,depth=depth,intrusion=intrusion,gallery_k=1.)
                if s.dimensions()[-1]<=0:
                    continue
                for key in FIT:
                    for shift in (0,1,4,8):
                        yield "geometry",s,Pattern(key,shift),500.,.25
    for h in (4,5,6):
        for condition,intrusion,crush,ke,kt,kg in [
            ("clear",0.,0.,1.,0.,0.),("trial",.4,.1,3.,1.,1.),
            ("compressed",1.2,.30,6.,3.,2.)]:
            s=Stock(h=h,depth=2.5,intrusion=intrusion,crush=crush,exit_k=ke,
                    throat_k=kt,gallery_k=kg)
            for key in FIT:
                for loss in ("none","inlet","two","ends","island"):
                    for dist in (100.,150.,200.,452.5,475.,500.,508.57142857):
                        for u in (.0625,.125,.25,.375,.40):
                            yield condition,s,Pattern(key,0,loss),dist,u


def sweep(path):
    with path.open("w",newline="") as f:
        for i,(tag,stock,pattern,pitch,u) in enumerate(series()):
            prediction=solve(stock,pattern,pitch,u)
            x,y=limits(u,"weak")
            row=dict(trial=tag,**vars(stock),**vars(pattern),pitch=pitch,flux=u,
                     **prediction,weak=x+y*pitch/1000)
            if i==0:
                writer=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                writer.writeheader()
            writer.writerow({k:v if isinstance(v,(str,int)) else f"{v:.9g}" for k,v in row.items()})
            if i%500==0:
                print(i,tag,round(row["head"],3),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    args=p.parse_args()
    sweep(args.out)
