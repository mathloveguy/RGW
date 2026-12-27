"""R3 through-window study for clean lab air. All dimensions in mm.

The exchange band is inside a 50 mm open passage. These four holes
communicate with the receiver only. Collection apertures and seals
are intentionally absent, as in the separate short-panel models.
"""
from pathlib import Path
import argparse
import math
from itertools import combinations
import csv
import cadquery as cq
import ezdxf
import numpy as np
from scipy.integrate import quad
from center import V,OD,ID,PLAN,MID,HALF,OUT,IN,solid_check,build_rod

TIP=16.
SPAN=30564.
TURN=SPAN+MID
FREE=TURN-TIP
D=6.
AX=7.5
RING=32.


def duct(length,centers,taps=False):
    from fixture import box
    s=box(length,OUT,OUT,x=length/2,z=-OUT/2)
    inner=box(length+2,IN,IN,x=length/2,z=-IN/2)
    cuts=[inner]
    for x in centers:
        cuts.append(cq.Solid.makeCylinder(RING/2,70,V(x,-35,0),V(0,1,0)))
        if taps:
            for sign in (-1,1):
                cuts.append(cq.Solid.makeCylinder(.6,10,V(x+80*sign,0,24)))
    return s.cut(*cuts).clean()


def perforate(obj,x,y):
    holes=[cq.Solid.makeCylinder(D/2,40,V(x,y+d,-20)) for d in (-AX,AX)]
    out=obj.cut(*holes).clean()
    for d in (-AX,AX):
        probe=cq.Solid.makeCylinder(.49*D,46,V(x,y+d,-23))
        assert out.intersect(probe).Volume()<1.e-6
    return out


def blank():
    a=V(300,-200,0)
    b=V(0,1,0)
    return cq.Solid.makeCylinder(OD/2,400,a,b).cut(cq.Solid.makeCylinder(ID/2,402,a-b,b))


def coupon(out):
    rod=blank()
    rail=duct(600,[300],True)
    cut=perforate(rod,300.,0.)
    assert abs(cut.distance(rail)-3.5)<1.e-6
    solid_check(out/"W4-blank.step",{"plain":rod})
    solid_check(out/"W4-rod.step",{"perforated":cut})
    solid_check(out/"W4-600.step",{"C64":rail,"test_tube":cut})
    doc=ezdxf.new("R2010")
    doc.units=ezdxf.units.MM
    for key in ("DRILL_THROUGH","PROFILE","DUCT_INSIDE","INDEX"):
        doc.layers.add(key)
    m=doc.modelspace()
    m.add_lwpolyline([(0,-12.5),(400,-12.5),(400,12.5),(0,12.5)],close=True,
                     dxfattribs={"layer":"PROFILE"})
    for sign in (-1,1):
        m.add_circle((200+AX*sign,0),D/2,dxfattribs={"layer":"DRILL_THROUGH"})
        m.add_line((200+25*sign,-17),(200+25*sign,17),dxfattribs={"layer":"DUCT_INSIDE"})
    m.add_line((200,-16),(200,16),dxfattribs={"layer":"INDEX"})
    doc.saveas(out/"W4.dxf")
    assert len(ezdxf.readfile(out/"W4.dxf").modelspace().query("CIRCLE"))==2
    return rod.Volume(1.e-8)-cut.Volume(1.e-8)


def section(path,volume):
    # Integrate the annulus with the full chord of the two opposite
    # apertures absent at the weakest plane. The moments are geometric
    # only and exclude any notch factor, stress or strain prediction.
    ro,ri=OD/2,ID/2
    def removed(a,k):
        def f(x):
            b,c=math.sqrt(ro*ro-x*x),math.sqrt(ri*ri-x*x)
            return 4*((b-c),x*x*(b-c),(b**3-c**3)/3)[k]
        return quad(f,0,a,epsabs=1.e-10)[0]
    lost=4*quad(lambda z:removed(math.sqrt((D/2)**2-z*z),0),0,D/2)[0]
    print("integral, CAD",lost,volume,flush=True)
    assert abs(lost-volume)<.02
    with path.open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["property","intact","net","fraction_retained"])
        for i,key in enumerate(("area_mm2","Iz_mm4","Ix_mm4")):
            full=math.pi*(ro*ro-ri*ri) if not i else math.pi*(ro**4-ri**4)/4
            net=full-removed(D/2,i)
            w.writerow([key,round(full,6),round(net,6),round(net/full,6)])


def assembly(out,g,volume,label=None):
    parts={}
    xs=[round(x*1000) for x in g.centers()]
    receiver=duct(4000,xs)
    name="R3-"+(label or g.code)
    for j in (-1,0,1):
        parts[f"rail_{j+1}"]=receiver.translate((0,j*SPAN,0))
    stock=0
    with (out/(name+"-cuts.csv")).open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["per_coil","left_x","right_x","centerline_mm","raw_mm","mark_from_each_finished_tip_mm",
                    "remaining_before_trim_mm"])
        for (_,i,j,ell),(_,_,lead) in zip(g.routed(),g.connections(),strict=True):
            x,u=xs[i],xs[j]
            length=2*FREE+1000*ell
            raw=math.ceil(length+2*(100-16))
            stock+=raw
            key=f"U{i+1}{j+1}"
            w.writerow([key,x,u,round(length,4),raw,round(SPAN-TIP),200000-stock])
            tube=build_rod(x,u,False,length,run=FREE,start=lead*1000).translate((0,TURN,0))
            rod=perforate(perforate(tube,x,SPAN),u,SPAN)
            assert abs(tube.Volume(1.e-8)-rod.Volume(1.e-8)-2*volume)<.04
            parts["plus_"+key]=rod
            parts["minus_"+key]=rod.mirror("XZ")
            assert abs(rod.distance(parts["rail_1"])-3.5)<.001
            assert abs(rod.distance(parts["rail_2"])-3.5)<.001
    for a,b in combinations(parts.values(),2):
        assert a.intersect(b).Volume()<1.e-5
    assert stock<=200000
    vol=solid_check(out/(name+".step"),parts,1.e-8)
    bb=cq.Compound.makeCompound(list(parts.values())).BoundingBox()
    print(name,len(parts),stock,round(vol,4),round(bb.xlen,3),round(bb.ylen,3),round(bb.zlen,3))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    args=p.parse_args()
    folder=args.out
    folder.mkdir(exist_ok=True,parents=True)
    v=coupon(folder)
    section(folder/"section.csv",v)
    for g in PLAN.values():
        assembly(folder,g,v)
    from pitch_r3 import offer
    assembly(folder,offer(600),v,"P600")
