"""W4S coupon. Four radial openings at separate axial stations.

A smooth coupon tests whether preserving more section is worth the
tighter axial registration. Section calculations use exact annulus
integrals, including the shift to the centroid of the remaining area.
"""
from pathlib import Path
import argparse
import csv
import math
from scipy.integrate import quad
import cadquery as cq
import ezdxf
from longrod import OD,ID,D,AX,IN,V,blank,duct,perforate
from fixture import solid_check

OFFSETS=((-12.,1),(-4.,-1),(4.,1),(12.,-1))


def properties():
    ro=OD/2
    ri=ID/2
    area=math.pi*(ro**2-ri**2)
    I=math.pi/4*(ro**4-ri**4)
    def chord(x,k):
        a=math.sqrt(ro**2-x**2)
        b=math.sqrt(ri**2-x**2)
        return [a-b,(a*a-b*b)/2,(a**3-b**3)/3,x*x*(a-b)][k]
    a,m,ix,iz=[quad(chord,-D/2,D/2,args=(k,))[0] for k in range(4)]
    for code,n,span in (("W4",2,AX),("W4S",1,12.)):
        rem=area-n*a
        dc=0. if n==2 else -m/rem
        xc=I-n*ix-rem*dc**2
        zc=I-n*iz
        clear=IN/2-span-D/2
        yield dict(code=code,area_fraction=rem/area,centroid_z_mm=dc,
                   Ix_fraction=xc/I,Iz_fraction=zc/I,
                   min_section_modulus_fraction=(xc/I)*ro/(ro+abs(dc)),
                   land_mm=2*span/(1 if n==2 else 3)-D,clear_mm=clear,
                   gross_mm2=math.pi*D**2,max_shift_in_30548=clear/30548)


def build(out):
    out.mkdir(exist_ok=True,parents=True)
    raw=blank()
    rod=raw
    rail=duct(600,[300],True)
    doc=ezdxf.new("R2010")
    doc.units=ezdxf.units.MM
    for name in ("WALL_POS_Z","WALL_NEG_Z","REFERENCE"):
        doc.layers.add(name)
    m=doc.modelspace()
    m.add_lwpolyline([(0,-12.5),(400,-12.5),(400,12.5),(0,12.5)],close=True,
                     dxfattribs={"layer":"REFERENCE"})
    for y,s in OFFSETS:
        # Tool travels only through the indicated wall and opens to the
        # free lumen. The fixture and tool stop belong to the lab.
        origin=V(300,y,s*15)
        axis=V(0,0,-s)
        rod=rod.cut(cq.Solid.makeCylinder(3,8,origin,axis)).clean()
        m.add_circle((200+y,0),3,dxfattribs={"layer":"WALL_POS_Z" if s>0 else "WALL_NEG_Z"})
    for y,s in OFFSETS:
        assert not rod.isInside(V(300,y,s*11.))
        assert rod.isInside(V(300,y,-s*11.))
    doc.saveas(out/"W4S.dxf")
    assert len(ezdxf.readfile(out/"W4S.dxf").modelspace().query("CIRCLE"))==4
    assert abs(rod.Volume(1.e-8)-perforate(raw,300.,0.).Volume(1.e-8))<1.e-3
    solid_check(out/"W4S-600.step",{"C64":rail,"test_tube":rod},1.e-8)
    solid_check(out/"W4S-rod.step",{"test_tube":rod},1.e-8)
    data=list(properties())
    with (out/"options.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n")
        w.writeheader()
        for row in data:
            w.writerow({k:v if isinstance(v,str) else round(v,8) for k,v in row.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
