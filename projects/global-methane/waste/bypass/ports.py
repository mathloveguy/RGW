"""F6 insert for locating twelve differential pressure taps. Reference mask only.

Dimensions in mm. There is no force or pressure rating. Neither the
press tooling nor any pressure-carrying component is in these files.
"""
from pathlib import Path
import argparse
import csv

X=(90.,270.,450.,630.)
Y=(-60.,0.,60.)
R=1.
T=2.
WIDTH=180.
RUN=720.
W=WIDTH+40


def stations():
    for i,x in enumerate(X,1):
        for j,y in zip("ABC",Y):
            yield f"p{i}{j}",x,y


def draw(out):
    import cadquery as cq
    import ezdxf
    import math
    from fixture import solid_check,box
    out.mkdir(exist_ok=True,parents=True)
    drawing=ezdxf.new("R2010")
    drawing.units=ezdxf.units.MM
    for layer in ("TRIM","CLEARANCE","SPECIMEN_REFERENCE","CENTERMARK"):
        drawing.layers.add(layer)
    m=drawing.modelspace()
    for w,layer in [(W,"TRIM"),(WIDTH,"SPECIMEN_REFERENCE")]:
        pts=[(0.,-w/2),(RUN,-w/2),(RUN,w/2),(0.,w/2)]
        m.add_lwpolyline(pts,close=True,dxfattribs={"layer":layer})
    obj=box(RUN,W,T,x=RUN/2)
    with (out/"mask.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["id","from_left_mm","from_center_mm","diameter_mm"])
        for code,x,y in stations():
            writer.writerow([code,x,y,2*R])
            m.add_circle((x,y),R,dxfattribs={"layer":"CLEARANCE"})
            for dx,dy in [(5.,0.),(0.,5.)]:
                m.add_line((x-dx,y-dy),(x+dx,y+dy),dxfattribs={"layer":"CENTERMARK"})
            hole=cq.Solid.makeCylinder(R,T+2,cq.Vector(x,y,-1))
            obj=obj.cut(hole)
    drawing.saveas(out/"mask.dxf")
    copy=ezdxf.readfile(out/"mask.dxf")
    shapes=copy.modelspace().query("CIRCLE")
    assert [(c.dxf.center.x,c.dxf.center.y) for c in shapes]==[(x,y) for _,x,y in stations()]
    volume=solid_check(out/"mask.step",{"tap_reference":obj.clean()})
    assert abs(volume-(RUN*W-12*math.pi*R*R)*T)<1.e-3


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    draw(p.parse_args().out)
