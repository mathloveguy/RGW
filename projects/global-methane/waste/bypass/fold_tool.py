"""F6 clean-air witness, two-level index block and end-setting template.
Dimensions in mm. Smooth envelopes only. No suction source or field joint.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path
import math
from itertools import combinations
import cadquery as cq
import ezdxf
from fixture import box,solid_check
from skip import F6,Z,R,LOW,HIGH,RUN,ANGLE,BEND,L

V=cq.Vector
HALF=L*500
ALLOW=200.
A=HALF+ALLOW
OD=25.
ID=18.30
W=68.
BORE=26.40
Z0=18.
PILOT=5.5
PINS=25.
Y=1000*(LOW+R)
LIFT=1000*Z


def block():
    # Datum z=0 is the lower tube center. A horizontal split at each
    # centerline allows clamping without threading the long U pieces.
    top=Z0+LIFT
    cuts=[cq.Solid.makeCylinder(BORE/2,W+2,V(-W/2-1,0,0),V(1,0,0)),
          cq.Solid.makeCylinder(BORE/2,W+2,V(0,-W/2-1,LIFT),V(0,1,0))]
    for x in (-PINS,PINS):
        for y in (-PINS,PINS):
            cuts.append(cq.Solid.makeCylinder(PILOT/2,top+Z0+2,V(x,y,-Z0-1)))
    parts={}
    for lo,hi,name in [(-Z0,0.,"bottom"),(0.,LIFT,"middle"),(LIFT,top,"top")]:
        parts[name]=box(W,W,hi-lo,z=lo).cut(*cuts).clean()
    full=W*W*(top+Z0)
    estimate=full-2*W*math.pi*(BORE/2)**2-4*(top+Z0)*math.pi*(PILOT/2)**2
    assert abs(sum(p.Volume() for p in parts.values())-estimate)<1.e-3
    return parts


def route(x,u,raised,run=A,start=None):
    # True circular arcs in a vertical plane, then a horizontal plane.
    # A tangent pair gives two zero-slope ends without an extra elbow.
    r=R*1000
    h=LIFT if raised else 0.
    y=(HIGH if raised else LOW)*1000 if start is None else start
    left=[]
    if raised:
        d=1000*BEND
        for j in range(3):
            angle=j*ANGLE/2
            left.append((d*math.sin(angle),d*(1-math.cos(angle))))
        left.extend((RUN*1000-a,h-b) for a,b in left[1::-1])
        assert abs(2*left[2][0]-1000*RUN)<1.e-6 and abs(2*left[2][1]-h)<1.e-6
    track=[]
    def walk(*vertices):
        if track:
            assert V(*track[-1][-1]).sub(V(*vertices[0])).Length<1.e-7
        track.append(vertices)
    def lead(x,back):
        body=[[(x,-run,0.),(x,0.,0.)]]
        if raised:
            for it in (0,2):
                body.append([(x,a,b) for a,b in left[it:it+3]])
        body.append([(x,1000*RUN if raised else 0.,h),(x,y,h)])
        if back:
            body=[e[::-1] for e in reversed(body)]
        for e in body:
            walk(*e)
    lead(x,False)
    k=r/math.sqrt(2)
    walk((x,y,h),(x+r-k,y+k,h),(x+r,y+r,h))
    walk((x+r,y+r,h),(u-r,y+r,h))
    walk((u-r,y+r,h),(u-r+k,y+k,h),(u,y,h))
    lead(u,True)
    return track


def build_rod(x,u,raised,expected,run=A,start=None):
    steps=route(x,u,raised,run,start)
    edges=[(cq.Edge.makeLine if len(e)==2 else cq.Edge.makeThreePointArc)(*[V(*v) for v in e])
           for e in steps]
    wire=cq.Wire.assembleEdges(edges)
    assert abs(wire.Length()-expected)<1.e-4
    def circle(d):
        return cq.Wire.makeCircle(d/2,V(x,-run,0),V(0,1,0))
    rod=cq.Solid.sweep(circle(OD),[circle(ID)],wire,True,False)
    area=math.pi*(OD**2-ID**2)/4
    assert abs(rod.Volume()-area*expected)<.03
    return rod


def setup(g=None):
    g=g or F6()
    assert math.isclose(g.r,R)
    centers=[round(x*1000) for x in g.centers()]
    for f,i,j,ell,raised in g.routes():
        if not f:
            yield ("U"+str(i+1)+str(j+1),centers[i],centers[j],raised,2*A+1000*ell)


def draw(path,size=55.,g=None):
    dxf=ezdxf.new("R2010")
    dxf.units=ezdxf.units.MM
    m=dxf.modelspace()
    for layer in ("AXIS_Z0","AXIS_Z40","RISE","REFERENCE","BLOCK"):
        dxf.layers.add(layer)
    ref={"layer":"REFERENCE"}
    m.add_line((0,0),(4000,0),dxfattribs=ref)
    for name,x,u,raised,ell in setup(g):
        layer="AXIS_Z40" if raised else "AXIS_Z0"
        data={"layer":layer}
        y=1000*(HIGH if raised else LOW)
        r=1000*R
        for t in (x,u):
            m.add_line((t,-200),(t,0),dxfattribs={"layer":"AXIS_Z0"})
            if raised:
                m.add_line((t,0),(t,RUN*1000),dxfattribs={"layer":"RISE"})
                m.add_lwpolyline([(t+i*size/2,Y+j*size/2) for i,j in
                                  ((1,1),(1,-1),(-1,-1),(-1,1))],close=True,
                                 dxfattribs={"layer":"BLOCK"})
            m.add_line((t,1000*RUN if raised else 0),(t,y),dxfattribs=data)
        m.add_arc((x+r,y),r,90,180,dxfattribs=data)
        m.add_arc((u-r,y),r,0,90,dxfattribs=data)
        m.add_line((x+r,y+r),(u-r,y+r),dxfattribs=data)
    dxf.saveas(path)
    d=ezdxf.readfile(path)
    assert len(d.modelspace().query("ARC"))==6 and d.units==ezdxf.units.MM
    assert len(d.modelspace().query("LWPOLYLINE"))==2


def cut_sheet(out,g=None):
    # Yield includes 200 mm of tail stock per tube end. Round each
    # length UP to a whole mm. Kerf is a buyer input.
    allocated=0
    with out.open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["part","left_mm","right_mm","level_mm","centerline_mm",
                    "rounded_mm","cumulative_before_trim_mm"])
        for side in ("A","B"):
            for name,x,u,raised,total in setup(g):
                allocated+=math.ceil(total)
                w.writerow([side+"-"+name,x,u,int(raised*LIFT),
                            round(total,3),math.ceil(total),allocated])
    if allocated>=200000:
        raise ArithmeticError("Off the 200 m blank")
    return allocated


def export(folder):
    folder.mkdir(exist_ok=True,parents=True)
    draw(folder/"turns.dxf")
    budget=cut_sheet(folder/"stock.csv")
    print("Length including tails and rounding, mm",budget,flush=True)
    parts=block()
    print("Volume mm3 per block",solid_check(folder/"block.step",parts),flush=True)
    rods={k:build_rod(x,u,h,t) for k,x,u,h,t in setup()}
    support={}
    for i,x in enumerate([920.,3080.]):
        for key,body in parts.items():
            support[f"index{i+1}_{key}"]=body.translate((x,Y,0))
    for p,q in combinations(rods.values(),2):
        assert p.distance(q)>=LIFT-OD-1.e-4
    for v in support.values():
        gap=min(v.distance(r) for r in rods.values())
        assert abs(gap-(BORE-OD)/2)<1.e-5
    mass=solid_check(folder/"half.step",{**rods,**support})
    print("One complete half envelope, mm3",mass,flush=True)
    # The small bench assembly is the actual crossing and adjacent rise.
    window=box(500.,700.,200.,x=920.,y=100.,z=-100.)
    close={name:part.intersect(window) for name,part in rods.items() if name!="U46"}
    close.update({name:part for name,part in support.items() if "index1" in name})
    solid_check(folder/"crossing.step",close)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    a=p.parse_args()
    export(a.out)
