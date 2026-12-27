"""Closed fluted crossover under a perforated strip, one common outlet zone.

No geonet or extra in-plane fabric credit. Each lateral segment joins two
recesses, each connected to its tube through a finite aperture. Each recess
is allowed one separate port row. The ordinary intake also needs its own
open area. None of these custom transitions is qualified for service.
"""
import argparse
import csv
from dataclasses import dataclass,replace
from pathlib import Path
from time import perf_counter
import numpy as np
from assay import limits
from contest import CASES
from flow import Damage
from layer import Grid,Challenge,solve_grid
from shortlist import CUTS,regular

G={
    "E4":CUTS["E4"],"E10":CUTS["E10"],
    "E12":regular(8,.22,12,.12),
    "N6":CUTS["N6"],"N8":CUTS["N8"],
    "N10":regular(9,.19,10,.12),
    "X4":regular(10,.16,4,.12),
    "X6":regular(10,.16,6,.12),
}


@dataclass
class Links:
    a: np.ndarray
    b: np.ndarray
    lin: np.ndarray
    sq: np.ndarray
    width: np.ndarray
    count: int


@dataclass(frozen=True)
class Law:
    # y = (ra*u + rb*u^2) Pa per side, channel loss sy*S*u Pa
    ra: float
    rb: float
    sy: float
    joint: bool=False

    def active(self,n,rows,spans,damage,grid):
        keep=np.ones((len(rows),n),dtype=bool)
        # Compound fault: lose the transfer port closest to the axial
        # pinch, as well as the axial segment. Adjacent rails stay open.
        if self.joint and damage.lanes and damage.at>=0:
            for j in damage.lanes:
                keep[np.argmin(abs(rows-damage.at*grid.rows)),j]=False
        return keep

    def connect(self,tubes,rows,spans,gaps,damage,grid):
        n=tubes.shape[1]
        shelf=tubes[rows,-1:]+1+np.arange(n)
        keep=self.active(n,rows,spans,damage,grid)
        w=np.array([b-a for a,b in spans])[:,None]
        entry=np.broadcast_to(w,shelf.shape)[keep]
        cross=np.broadcast_to(w,(len(rows),n-1)).ravel()
        return Links(np.r_[tubes[rows][keep],shelf[:,:-1].ravel()],
                     np.r_[shelf[keep],shelf[:,1:].ravel()],
                     np.r_[self.ra/entry,(gaps*self.sy/w).ravel()],
                     np.r_[self.rb/entry**2,np.zeros_like(cross)],
                     np.r_[entry,cross],len(entry))


LAWS={
    "dry":Law(7.,92.,16.),
    "compressed":Law(10.,170.,37.),
    "weak":Law(8.,240.,limits(.25,"weak")[1]/.25),
    "clog":Law(24.,330.,75.),
}
WEAK=CASES["weak fabric"]


def analyze(g,damage,law,grid,phy=WEAK,feed=Challenge(),**kw):
    return solve_grid(g,damage,phy,feed,grid,centers=g.centers(),separate=law,**kw)


def severe(g,grid):
    for j in range((g.n+1)//2):
        for k in range(-1,grid.rows):
            yield Damage((j,),-1. if k<0 else (k+.5)/grid.rows)


def assess(g,law,grid,damage=None,phy=WEAK):
    if damage is None:
        damage=severe(g,grid)
    base=analyze(g,Damage(),law,grid,phy)
    high=0.
    tap=lateral=0.
    maxr=0.
    for i,d in enumerate(damage):
        a=analyze(g,d,law,grid,phy)
        if a.peak>high:
            high=a.peak
            d0=d
        maxr=max(maxr,a.error)
        tap=max(tap,a.transfer)
        lateral=max(lateral,a.lateral)
    return dict(shape=g.name,base=base.peak,peak=high,lanes="+".join(map(str,d0.lanes)),
                station=d0.at,transfer=tap,cross=lateral,count=i+1,
                mesh=f"{grid.half}x{grid.rows}",error=maxr)


def sweep():
    for name,g in G.items():
        for key in ("weak","dry","compressed","clog","pinch"):
            law=replace(LAWS["weak"],joint=True) if key=="pinch" else LAWS[key]
            row=assess(g,law,Grid(2,120))
            yield dict(candidate=name,law=key,**row)


def save(path,rows):
    t=perf_counter()
    with path.open("w",newline="") as f:
        for i,row in enumerate(rows):
            if not i:
                w=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                w.writeheader()
            w.writerow({k:x if isinstance(x,(int,str)) else f"{x:.9g}" for k,x in row.items()})
            f.flush()
            print(i+1,row["candidate"],row["law"],round(row["peak"],2),
                  round(row["transfer"],3),round(perf_counter()-t,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    args=p.parse_args()
    save(args.out,sweep())
