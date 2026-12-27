"""Tune roll width, edge offset and transverse offcut placement.

Only the attenuated fabric + weak transfer corner is used in screening.
All peak and cost comparisons require checking the selected cuts on a
finer mesh, at interior failures, and against alternative layouts.
"""
from dataclasses import dataclass
import argparse
import csv
from pathlib import Path
from time import perf_counter
import numpy as np
from flow import W, L, Layout, Damage
from layer import Grid, solve_grid, Challenge
from contest import CASES


@dataclass(frozen=True)
class Cut:
    n: int = 8
    edge: float = .25
    spans: tuple = ()
    mode: str = "blind"

    def __post_init__(self):
        if not 0 < self.edge < W/2:
            raise ValueError("Bad tube offset")
        end=0.
        for a,b in self.spans:
            if a<end or a>=b or b>L:
                raise ValueError("Bad band positions")
            end=b
        Layout(self.n,self.mode,.5)

    @property
    def name(self):
        code=f"{self.n:02d}-{self.mode}-{round(1000*self.edge)}"
        return code+"".join(f"_{round(100*a)}-{round(100*b)}" for a,b in self.spans)

    def bridges(self):
        return Layout(self.n,self.mode,.5).bridges()

    def centers(self):
        return np.linspace(self.edge,W-self.edge,self.n)

    def parts(self):
        parts=Layout(self.n,self.mode,.5).materials()
        factor=(W-2*self.edge)*self.n/((self.n-1)*W)
        parts["tube_m"]=self.n*L+sum(t*factor for _,_,t in self.bridges())
        parts["web_m2"]=sum((b-a) for a,b in self.spans)*W
        return parts

    @classmethod
    def read(cls,code):
        tag,*bands=code.split("_")
        n,mode,edge=tag.split("-")
        spans=tuple(tuple(int(x)/100 for x in row.split("-")) for row in bands)
        g=cls(int(n),int(edge)/1000,spans,mode)
        if code!=g.name:
            raise ValueError("Inconsistent layout tag")
        return g


def layout(n,edge,stations,widths,mode="blind"):
    spans=[]
    for t,w in zip(stations,widths,strict=True):
        hi=min(L,round(t*L+w/2,1))
        spans.append((round(hi-w,2),hi))
    return Cut(n,edge,tuple(spans),mode)


def generate():
    # Boundary conditions and lower-detail rivals with no web.
    for mode,counts in [("blind",range(8,17)),("dual",range(5,8)),
                        ("loop",range(7,10)),("arc",[8,10,12])]:
        for n in counts:
            for edge in np.arange(.04,W/n,.02):
                yield Cut(n,round(edge,2),mode=mode)
    for n in (8,9):
        for edge in ([.19,.22,.25] if n==8 else [.16,.19,.22]):
            for stations in [
                (.25,.87),(.4,.94),(.45,.82),(.35,.80),(.5,1.),
                (.15,.52,.87),(.23,.57,.89),(.3,.6,.84),(1/3,2/3,1.),
                (.29,.56,.94),(.16,.36,.66,.88),(.23,.48,.69,.93),
                (.25,.50,.75,1.),(.28,.52,.73,.94)]:
                # Round to 50 mm widths. Keep the total area distinct.
                for count in (15,20,24,28,32,36,40,44,48):
                    for slope in (0,.33,.60):
                        m=len(stations)
                        sequence=np.linspace(1+slope,1-slope,m)
                        steps=np.rint(count*sequence/m).astype(int)
                        steps[0]+=count-sum(steps)
                        if steps.min()>=2 and steps.max()<=23:
                            widths=[round(z*.05,2) for z in steps]
                            yield layout(n,edge,stations,widths)


def pilot(g,mesh):
    # The scan covers only a small set of failures, mostly at the edge.
    # Do not use these values for acceptance.
    stations=[-1.,.28,.51,.77]
    for a,b in g.spans:
        if b<L:
            stations.append(min(1.,b/L+.51/mesh.rows))
    for j,t in [(0,z) for z in stations]+[(1,-1),(g.n//2,-1),(g.n//2,.51)]:
        yield Damage((j,),t)


def challenge(g,grid=Grid(1,60),full=False,phy=CASES["weak fabric"],dangers=None):
    if dangers is None:
        dangers=(Damage((j,),-1. if t<0 else (t+.5)/grid.rows)
                 for j in range((g.n+1)//2) for t in range(-1,grid.rows)) if full else pilot(g,grid)
    centers=g.centers()
    steady=solve_grid(g,phy=phy,grid=grid,centers=centers)
    peak=0.
    count=1
    max_tap=max_g=0.
    for d in dangers:
        result=solve_grid(g,d,phy=phy,grid=grid,centers=centers)
        max_tap=max(max_tap,result.tap)
        max_g=max(max_g,result.gradient)
        count+=1
        if result.peak>peak:
            peak=result.peak
            critical=d
    return dict(shape=g.name,**g.parts(),base=steady.peak,peak=peak,
                lanes="+".join(str(j) for j in critical.lanes),station=critical.at,
                max_tap=max_tap,max_g=max_g,grid=f"{grid.half}x{grid.rows}",count=count)


def write(rows,out,interval):
    start=perf_counter()
    with out.open("w",newline="") as f:
        for i,row in enumerate(rows):
            if i==0:
                wr=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                wr.writeheader()
            wr.writerow({k:x if isinstance(x,(int,str)) else f"{x:.9g}" for k,x in row.items()})
            if i%interval==0:
                f.flush()
                print(i+1,row["shape"],round(row["peak"],2),round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("codes",type=str,nargs="*")
    a=p.parse_args()
    if a.codes:
        write((challenge(Cut.read(c),Grid(2,120),True) for c in a.codes),a.out,1)
    else:
        cuts={g.name:g for g in generate()}
        assert all(Cut.read(c).name==c for c in cuts)
        write((challenge(g) for g in cuts.values()),a.out,50)
