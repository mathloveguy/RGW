"""Clean low-differential air transfer coupon, millimetres. No field interfaces.

A removable pair of smooth witness sleeves moves to three pitches. Each
pressure/flow instrument, guard, end gland, support and perimeter seal
belongs to the qualified laboratory. The complete fixture is not a vessel.
"""
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import argparse
import csv
import math
import cadquery as cq
import ezdxf

ACTIVE=120.
T=8.           # nominal thickness envelope only
WIDTH=270.
LAND=10.
BORE=25.3
OD=25.
ID=18.30
S=40.
H=34.
PITCH=(100,150,200)


@dataclass(frozen=True)
class Witness:
    code: str
    d: float
    bevel: float=0.   # mm both faces

    @property
    def row(self):
        if not self.d:
            return []
        n=20 if self.d==1 else 5
        return [(j-(n-1)/2)*120./n for j in range(n)]


WITNESSES=[Witness("blank",0.),Witness("P1",1.),Witness("P2",2.),
           Witness("F1",1.,.25),Witness("F2",2.,.5)]


def box(dx,dy,h,x=0.,y=0.,z=0.):
    return cq.Solid.makeBox(dx,dy,h,cq.Vector(x-dx/2,y-dy/2,z))


def along_y(diameter,length,z=17.):
    return cq.Solid.makeCylinder(diameter/2,length,
             cq.Vector(0.,-length/2,z),cq.Vector(0,1,0))


def shoe():
    # Window 118 x 8 with semicircular ends. Leave a land visible at
    # each end. The bore has clearance and needs end seals or blank fails.
    slot=(cq.Workplane("XY",origin=(0,0,-1)).slot2D(118.,8.,90).extrude(11.).val())
    return box(S,140.,H).cut(along_y(BORE,144.)).cut(slot)


def witness(spec):
    # A dry-end reference flat, 22 mm long and 1 mm deep, faces AWAY
    # from the perforations. Each orifice runs on the bottom radial axis.
    v=along_y(OD,200.).cut(along_y(ID,202.)).cut(box(16.,23.,3.,y=-89.5,z=28.5))
    for y in spec.row:
        r=spec.d/2
        v=v.cut(cq.Solid.makeCylinder(r,7.,cq.Vector(0,y,3.)))
        b=spec.bevel
        if b:
            # Continue each cone beyond the curved face. The axial
            # projection of each relief is b on the central meridian.
            v=v.cut(cq.Solid.makeCone(r+b+.5,r,b+.5,cq.Vector(0,y,4.)))
            v=v.cut(cq.Solid.makeCone(r,r+b+.5,b+.5,cq.Vector(0,y,7.85-b)))
    return v


def geometry(pitch,rail,rod):
    if pitch not in PITCH:
        raise ValueError("Unknown pitch")
    side=(290.-S-pitch)/2
    z=T
    rim=box(290.,140.,T).cut(box(WIDTH,ACTIVE,T+2,z=-1))
    return {
        "bottom_reference":box(290.,140.,6.,z=-6.),
        "joint_envelope":rim,
        "specimen_envelope":box(WIDTH,ACTIVE,T),
        "filler_left":box(side,140.,H,x=(side-290.)/2,z=z),
        "shoe_left":rail.translate((-pitch/2,0,z)),
        "witness_left":rod.translate((-pitch/2,0,z)),
        "filler_middle":box(pitch-S,140.,H,z=z),
        "shoe_right":rail.translate((pitch/2,0,z)),
        "witness_right":rod.translate((pitch/2,0,z)),
        "filler_right":box(side,140.,H,x=(290.-side)/2,z=z),
    }


def drawing(path,spec):
    """Port inspection template, tangent projection. Never use as a wrap."""
    doc=ezdxf.new("R2010")
    doc.units=ezdxf.units.MM
    for name in ("BORE_AXIS","THROAT","FACES","INDEX_END"):
        doc.layers.add(name)
    m=doc.modelspace()
    m.add_line((-100.,0.),(100.,0.),dxfattribs={"layer":"BORE_AXIS"})
    m.add_line((-100.,-12.5),(-100.,12.5),dxfattribs={"layer":"INDEX_END"})
    for y in spec.row:
        m.add_circle((y,0.),spec.d/2,dxfattribs={"layer":"THROAT"})
        if spec.bevel:
            m.add_circle((y,0.),spec.d/2+spec.bevel,dxfattribs={"layer":"FACES"})
    doc.saveas(path)
    check=ezdxf.readfile(path)
    assert check.units==ezdxf.units.MM
    holes=[o for o in check.modelspace() if o.dxf.layer=="THROAT"]
    assert all(math.isclose(o.dxf.radius,spec.d/2) for o in holes)
    assert [o.dxf.center.x for o in holes]==spec.row


def solid_check(out,parts,precision=None):
    for v in parts.values():
        if not v.isValid() or len(v.Solids())!=1:
            raise ValueError("Broken solid")
    mass=sum(v.Volume(precision) for v in parts.values())
    model=cq.Assembly(name=out.stem)
    for name,item in parts.items():
        model.add(item,name=name)
    model.export(str(out))
    again=cq.importers.importStep(str(out))
    bodies=again.solids().vals()
    assert len(bodies)==len(parts) and all(v.isValid() for v in bodies)
    assert abs(mass-sum(v.Volume(precision) for v in bodies))<.005
    return mass


def build(out):
    out.mkdir(exist_ok=True,parents=True)
    rail=shoe()
    table=[]
    rods={}
    for spec in WITNESSES:
        v=rods[spec.code]=witness(spec)
        vol=solid_check(out/(spec.code+".step"),{"witness":v})
        # Test a free cylinder down each throat with radial clearance.
        if spec.row:
            assert math.isclose(len(spec.row)*spec.d**2,20)
            drawing(out/(spec.code+".dxf"),spec)
            for y in spec.row:
                gauge=cq.Solid.makeCylinder(.49*spec.d,7.,cq.Vector(0,y,3.))
                assert gauge.intersect(v).Volume()<1.e-7
                assert gauge.intersect(rail).Volume()<1.e-7
                probe=cq.Vector(0,y,6.)
                assert not v.isInside(probe)
                assert v.isInside(cq.Vector(.51*spec.d,y,6.))
        # The cylinder clears only when registered. Verify the nominal
        # clearance rather than assuming that it provides a seal.
        assert abs(rail.distance(v)-.15)<1.e-5
        table.append(dict(code=spec.code,diameter=spec.d,count=len(spec.row),
                          first_y=spec.row[0] if spec.row else "",
                          pitch_y=spec.row[1]-spec.row[0] if spec.row else "",
                          bevel=spec.bevel,area_mm2=round(math.pi*len(spec.row)*spec.d**2/4,5),
                          volume_mm3=round(vol,4)))
    for p in PITCH:
        parts=geometry(p,rail,rods["P2"])
        for a,b in combinations(parts.values(),2):
            if abs(a.intersect(b).Volume())>1.e-5:
                raise ValueError("Interference")
        mass=solid_check(out/f"S{p}.step",parts)
        print("S",p,len(parts),round(mass,3))
    with (out/"inspection.csv").open("w",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(table)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)
