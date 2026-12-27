"""Four-lane planar loops, C64 lab duct and full trimmed F6 assembly.

A through bore enters both faces. The drawing defines a laboratory
observation envelope, not seals, structural support or a field fitting.
No holes through any liner. No live suction or process gas.
"""
import csv
import math
from pathlib import Path
from itertools import combinations
import argparse
import cadquery as cq
import ezdxf
from fixture import box,solid_check
from fold_tool import V,HALF,R,OD,ID,build_rod,setup,Y
from flat import Panel,TAIL
from refit import B
from spacer import solids

OUT=64.
IN=50.
PORT=27.5
ENTRY=12.
RUN=HALF+ENTRY
MID=HALF+OUT/2
PLAN={"P4":Panel("P4",.85,1.2),"U4":Panel("U4",.25,1.6)}
GAUGE=1.2
TIP=OUT/2-ENTRY


def conduit(length,stations,taps=False):
    shell=box(length,OUT,OUT,x=length/2,z=-OUT/2)
    channel=box(length+2,IN,IN,x=length/2,z=-IN/2)
    perfs=[]
    for x in stations:
        perfs.append(cq.Solid.makeCylinder(PORT/2,OUT+2,V(x,-OUT/2-1,0),V(0,1,0)))
        if taps:
            for u in (x-80.,x+80.):
                perfs.append(cq.Solid.makeCylinder(GAUGE/2,10.,V(u,0,24)))
    obj=shell.cut(channel,*perfs).clean()
    wall=(OUT-IN)/2
    volume=(OUT**2-IN**2)*length-2*wall*len(stations)*math.pi*(PORT/2)**2
    if taps:
        volume-=2*wall*len(stations)*math.pi*(GAUGE/2)**2
    assert abs(obj.Volume()-volume)<.001
    return obj


def coupon(path):
    # Straight witnesses stop 5 or 9 mm past the inner wall. The annulus
    # must be blanked and leak tested by the laboratory.
    rail=conduit(600.,[300.],True)
    parts={"datum_rail":rail}
    for name,sign in (("front",1),("rear",-1)):
        a=V(300,sign*TIP,0)
        b=V(0,sign,0)
        rod=cq.Solid.makeCylinder(OD/2,200.,a,b).cut(cq.Solid.makeCylinder(ID/2,202.,a-b,b))
        parts[name]=rod
        assert abs(rod.distance(rail)-(PORT-OD)/2)<1.e-6
    assert abs(parts["front"].distance(parts["rear"])-2*TIP)<1.e-6
    solid_check(path,parts)


def patterns(out,name,xs):
    doc=ezdxf.new("R2010")
    doc.units=ezdxf.units.MM
    for level in ("REFERENCE","PORT_BOTH_FACES","AXIS","DATUM"):
        doc.layers.add(level)
    model=doc.modelspace()
    model.add_lwpolyline([(0,-32),(4000,-32),(4000,32),(0,32)],close=True,
                         dxfattribs={"layer":"REFERENCE"})
    model.add_line((0,0),(4000,0),dxfattribs={"layer":"AXIS"})
    for x in xs:
        model.add_circle((x,0),PORT/2,dxfattribs={"layer":"PORT_BOTH_FACES"})
        model.add_line((x,-22),(x,22),dxfattribs={"layer":"DATUM"})
    path=out/f"{name}-faces.dxf"
    doc.saveas(path)
    doc=ezdxf.readfile(path)
    assert [a.dxf.center.x for a in doc.modelspace().query("CIRCLE")]==list(xs)


def turn(out,g):
    doc=ezdxf.new("R2010")
    doc.units=ezdxf.units.MM
    for key in ("REFERENCE","AXIS_Z0"):
        doc.layers.add(key)
    a=doc.modelspace()
    data={"layer":"AXIS_Z0"}
    a.add_line((0,0),(4000,0),dxfattribs={"layer":"REFERENCE"})
    centers=[round(v*1000) for v in g.centers()]
    for i,j,h in g.connections():
        x,u=centers[i],centers[j]
        y=h*1000
        r=R*1000
        for v in (x,u):
            a.add_line((v,-200),(v,y),dxfattribs=data)
        a.add_arc((x+r,y),r,90,180,dxfattribs=data)
        a.add_arc((u-r,y),r,0,90,dxfattribs=data)
        a.add_line((x+r,y+r),(u-r,y+r),dxfattribs=data)
    path=out/f"{g.code}-turns.dxf"
    doc.saveas(path)
    assert len(ezdxf.readfile(path).modelspace().query("ARC"))==4


def blank(out,g):
    # One coil supplies any three halves, each is identical before mirroring.
    used=0
    with (out/f"{g.code}-stock.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["half","lanes","lead_mm","span_mm","finished_mm","whole_mm",
                    "cumulative_mm","remaining_before_kerf_mm"])
        for h in ("I","II","III"):
            for (_,i,j,length),(_,_,lead) in zip(g.routed(),g.connections(),strict=True):
                trim=2*RUN+length*1000
                raw=math.ceil(2*(HALF+TAIL*1000)+length*1000)
                used+=raw
                w.writerow([h,f"{i+1} to {j+1}",round(lead*1000),
                            round((g.centers()[j]-g.centers()[i])*1000),
                            round(trim,3),raw,used,200000-used])
        assert used==3*g.stock() and used<=198000


def build(out,name):
    g=B if name=="F6" else PLAN[name]
    xs=[round(v*1000) for v in g.centers()]
    rail=conduit(4000.,xs)
    parts={"C64":rail}
    patterns(out,name,xs)
    side={}
    if name=="F6":
        for key,x,u,h,t in setup(B):
            side[key]=build_rod(x,u,h,t-2*(200.-ENTRY),run=RUN)
        for i,x in enumerate((xs[1],xs[4])):
            for key,v in solids().items():
                side[f"support{i+1}_{key}"]=v.translate((x,Y,0.))
    else:
        blank(out,g)
        turn(out,g)
        for (_,i,j,ell),(_,_,lead) in zip(g.routed(),g.connections(),strict=True):
            side[f"U{i+1}{j+1}"]=build_rod(xs[i],xs[j],False,2*RUN+1000*ell,
                                            run=RUN,start=lead*1000)
    for key,v in side.items():
        a=v.translate((0,MID,0))
        b=a.mirror("XZ")
        parts["A_"+key]=a
        parts["B_"+key]=b
        if key.startswith("U"):
            for obj in (a,b):
                assert abs(rail.distance(obj)-(PORT-OD)/2)<1.e-4
            assert abs(a.distance(b)-2*TIP)<1.e-4
    for a,b in combinations(parts.values(),2):
        assert a.intersect(b).Volume()<1.e-6
    vol=solid_check(out/f"{name}-assembled.step",parts)
    bb=cq.Compound.makeCompound(list(parts.values())).BoundingBox()
    assert abs(bb.xlen-4000)<.002
    print(name,len(parts),round(vol,3),round(bb.xlen,3),round(bb.ylen,3),round(bb.zlen,3))
    return [name,len(parts),round(vol,3),round(bb.xlen,3),round(bb.ylen,3),round(bb.zlen,3)]


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--stock-seal",action="store_true")
    args=p.parse_args()
    if args.stock_seal:
        # Separate blank requiring the laboratory to confirm seal and
        # surface requirements. Only smooth witnesses enter this option.
        PORT=32.
        ENTRY=16.
        RUN=HALF+ENTRY
        TIP=OUT/2-ENTRY
        assert (OUT-51)/2>=6.5
    out=args.folder
    out.mkdir(parents=True,exist_ok=True)
    coupon(out/"C64-600.step")
    with (out/"check.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow("model solids volume_mm3 x_mm y_mm z_mm".split())
        for code in (*PLAN,"F6"):
            w.writerow(build(out,code))
