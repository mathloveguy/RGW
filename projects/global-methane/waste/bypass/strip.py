"""X500. A transverse clean-air test that needs 2 m² per panel.

Analytically integrate each cell. No axial gradient or flow outside
the coupon. Port losses apply to the whole 500 mm line. Conductance
uses m and L/s, reference calculations use Pa above ambient.
"""
from dataclasses import dataclass
from pathlib import Path
import math
import csv
import argparse
import numpy as np
from scipy.optimize import root
from flow import A,B,C
from compact import RATE
from reserve import write

LENGTH=.5
THETA=1.87e-6
HEIGHT=11.8
LANES={"P4":(.85,1.2,2.8,3.15),"U4":(.25,1.60,2.4,3.75),
       "E4":(.2,1.8,2.2,3.8)}
TAPS=(25,575,1175,1575,2000,2425,2825,3425,3975)
STATIONS=np.arange(9)*.5


def volumes(patch,reverse=False):
    def fraction(z,s):
        return math.erf(z/(s*math.sqrt(2)))
    edge=np.diff([fraction(x,.4) for x in STATIONS])/fraction(4.,.4)
    ratio=fraction(LENGTH,2.)/fraction(30.5,2.)
    uniform=RATE*(1-patch)*LENGTH/30.5
    v=uniform/8+RATE*patch*ratio*edge
    assert abs(sum(v)-uniform-RATE*patch*ratio)<1.e-12
    return v[::-1] if reverse else v


def integral(x,v):
    # Integral of cumulative injected flow from 0 to x.
    a=STATIONS[:-1]
    d=np.clip(x-a,0.,.5)
    return np.dot(v*2.,d*(x-a-.5*d))


def loss(q):
    u=q/LENGTH
    return 8*u+240*u*abs(u)+1.30*.20*(A*q+B*q**3)+1.5*C*q*abs(q)


@dataclass
class Result:
    x: np.ndarray
    q: np.ndarray
    p0: float
    v: np.ndarray
    k: float

    def pressure(self,t):
        return self.p0-(integral(t,self.v)-np.dot(self.q,np.maximum(0.,t-self.x)))/self.k

    def peak(self):
        # Inside each interval p' is linear. Include every stationary
        # point, the ports, bin borders and the two sealed edges.
        knots=sorted(set([*STATIONS,*self.x]))
        crit=list(knots)
        for a,b in zip(knots,knots[1:]):
            x=(a+b)*.5
            i=int(x*2)
            t=i*.5+(self.q[self.x<x].sum()-sum(self.v[:i]))/(2*self.v[i])
            if a<t<b:
                crit.append(t)
        return max((self.pressure(t),t) for t in crit)


def solve_strip(code,closed,patch,theta=THETA,reverse=False,duty=1.):
    x=np.delete(np.array(LANES[code]),[closed-1] if closed else [])
    v=volumes(patch,reverse)*duty
    k=1000*theta*LENGTH/HEIGHT
    total=sum(v)
    def check(z):
        r=Result(x,z[1:]*total,z[0],v,k)
        return np.r_[sum(z[1:])-1,[r.pressure(t) for t in x]-loss(r.q)]
    fit=root(check,np.r_[20.,np.full(len(x),1/len(x))],tol=1.e-10)
    r=Result(x,fit.x[1:]*total,fit.x[0],v,k)
    assert max(abs(check(fit.x)))<1.e-8 and min(r.q)>0.
    return r


def trials(duty=1.):
    for name in LANES:
        for theta in (1.20e-6,1.50e-6,THETA,2.20e-6):
            for patch in (0.,.05):
                for closed in (0,1,2):
                    s=solve_strip(name,closed,patch,theta,duty=duty)
                    peak,t=s.peak()
                    v=[s.pressure(x/1000) for x in TAPS]
                    bound=""
                    if closed==1:
                        last={"P4":2,"U4":3,"E4":3}[name]
                        bound=(integral(TAPS[last]*.001,s.v)-integral(.025,s.v))/s.k
                        assert abs(v[0]-v[last]-bound)<1.e-7
                    yield dict(code=name,duty=duty,theta=theta*1.e6,patch=patch,closed=closed or "none",
                        test="edge" if patch else "uniform",peak=peak,x_m=t,total_l_min=sum(s.v)*60,
                        dp_to_tap=bound,**{f"p{x}":u for x,u in zip(TAPS,v)},
                        **{f"feed{i+1}":q*60 for i,q in enumerate(s.v)},
                        l_min_open_order=" ".join(f"{q*60:.6f}" for q in s.q))


def draw(folder):
    import ezdxf
    folder.mkdir(exist_ok=True,parents=True)
    for code in LANES:
        doc=ezdxf.new("R2010")
        doc.units=ezdxf.units.MM
        for key in ("SPECIMEN","TUBE_AXIS","TAP_MARK","FEED_REFERENCE","INDEX"):
            doc.layers.add(key)
        m=doc.modelspace()
        m.add_lwpolyline([(0,0),(4000,0),(4000,500),(0,500)],close=True,
                         dxfattribs={"layer":"SPECIMEN"})
        for x in STATIONS[1:-1]:
            m.add_line((1000*x,0),(1000*x,500),dxfattribs={"layer":"FEED_REFERENCE"})
        for x in LANES[code]:
            m.add_line((1000*x,0),(1000*x,500),dxfattribs={"layer":"TUBE_AXIS"})
        for x in TAPS:
            m.add_circle((x,250),1.,dxfattribs={"layer":"TAP_MARK"})
            assert min(abs(x-1000*t) for t in LANES[code])>=25-1.e-6
        m.add_line((0,-25),(0,-5),dxfattribs={"layer":"INDEX"})
        path=folder/f"X500-{code}.dxf"
        doc.saveas(path)
        read=ezdxf.readfile(path)
        assert list(TAPS)==[q.dxf.center.x for q in read.modelspace().query("CIRCLE")]


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--draw",type=Path)
    p.add_argument("--half",action="store_true")
    a=p.parse_args()
    write(a.out,trials(.5 if a.half else 1.))
    if a.draw:
        draw(a.draw)
