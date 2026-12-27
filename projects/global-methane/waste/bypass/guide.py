"""Metrology screen and alternative two-axis spacer for the F6 crossing.

A rigid tube can tilt inside a round bore. In any plane normal to the
reference axis its footprint is an ellipse, with a major radius r/cos(a).
At distance u the centerline can be offset by e + |u| tan(a). This is
the worst phasing of the errors, exact if tilt and offset align.
"""
from dataclasses import dataclass
import argparse
import math
from itertools import product
import csv
from pathlib import Path


@dataclass(frozen=True)
class Profile:
    name: str
    bore: float
    mouth: float
    land: float
    size: float=68.

    def radius(self,x):
        if self.mouth==self.bore:
            return self.bore/2
        u=max(abs(x)-self.land/2,0.)
        return .5*(self.bore+u*(self.mouth-self.bore)/(.5*(self.size-self.land)))

    def clearance(self,od=25.5,miss=.4,tilt=2.5,deficit=.2):
        if not (0<=tilt<90 and miss>=0 and od>0 and deficit>=0):
            raise ValueError("Bad tolerance")
        a=math.radians(tilt)
        r=od/(2*math.cos(a))
        # Linear between breakpoints, so the minimum is at one of these.
        return min((self.radius(x)-.5*deficit-(r+miss+x*math.tan(a)),x)
                   for x in (0.,self.land/2,self.size/2))


REF=Profile("square",26.4,26.4,68.)
ENTRY=Profile("guide",27.5,30.5,16.)


def profile_parts(p):
    import cadquery as cq
    from fold_tool import W,Z0,LIFT,PINS,PILOT,V
    from fixture import box
    if W!=p.size or p.land>=W or p.bore>=p.mouth:
        raise ValueError("Expect a widening profile")
    cuts=[]
    r=p.bore/2
    t=(W-p.land)/2
    outer=p.mouth/2
    k=(outer-r)/t
    for center,d in [(V(0,0,0),V(1,0,0)),(V(0,0,LIFT),V(0,1,0))]:
        cuts.append(cq.Solid.makeCylinder(r,p.land+2.,center-d*(p.land/2+1.),d))
        for sign in [-1.,1.]:
            normal=d*sign
            cuts.append(cq.Solid.makeCone(r,outer+k,t+1,center+normal*(p.land/2),normal))
    top=Z0+LIFT
    for a,b in product((-PINS,PINS),repeat=2):
        cuts.append(cq.Solid.makeCylinder(PILOT/2,top+Z0+2,V(a,b,-Z0-1)))
    parts={}
    for lo,hi,key in [(-Z0,0.,"bottom"),(0.,LIFT,"middle"),(LIFT,top,"top")]:
        obj=box(W,W,hi-lo,z=lo)
        for cut in cuts:
            obj=obj.cut(cut)
        parts[key]=obj.clean()
    hole=math.pi*(r*r*p.land+2*t*(r*r+r*outer+outer**2)/3)
    expected=(W**2-4*math.pi*(PILOT/2)**2)*(top+Z0)-2*hole
    assert abs(sum(q.Volume() for q in parts.values())-expected)<.002
    return parts


def witness(parts,a,e,od,p):
    # Direct solid intersection independent of the analytical section test.
    import cadquery as cq
    from fold_tool import V,LIFT
    slope=math.radians(a)
    expected=p.clearance(od,e,a,0.)[0]
    for h,v in [(0.,V(1,0,0)),(LIFT,V(0,1,0))]:
        direction=v*math.cos(slope)+V(0,0,math.sin(slope))
        start=V(0,0,h+e)-direction*60
        test=cq.Solid.makeCylinder(od/2,120.,start,direction)
        volume=sum(test.intersect(t).Volume() for t in parts.values())
        if (volume>1e-6)!=(expected<0):
            raise ValueError((h,a,e,od,volume,expected))
        yield h,expected,volume


def render(out):
    from fold_tool import solid_check,block
    out.mkdir(exist_ok=True,parents=True)
    parts=profile_parts(ENTRY)
    vol=solid_check(out/"guide.step",parts)
    print("Guide volume",vol,flush=True)
    with (out/"fit.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["part","tilt_deg","offset_mm","max_od","bore_loss_mm","margin_mm",
                    "critical_station_mm"])
        for p,a,e,od in product((REF,ENTRY),(0.,1.,2.,2.5,3.,4.,5.),
                                (0.,.2,.4,.8),(25.,25.5,26.)):
            margin,x=p.clearance(od,e,a)
            w.writerow([p.name,a,e,od,.2,round(margin,6),x])
    with (out/"check.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["part","tilt_deg","offset_mm","od","axis_mm","nominal_margin_mm",
                    "cad_overlap_mm3"])
        for q,p in [(block(),REF),(parts,ENTRY)]:
            for a,e in [(0.,0.),(2.5,.4),(5.,.4)]:
                for h,u,v in witness(q,a,e,25.5,p):
                    w.writerow([p.name,a,e,25.5,h,round(u,6),round(v,5)])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    render(p.parse_args().out)
