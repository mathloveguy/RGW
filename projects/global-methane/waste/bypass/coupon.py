"""Geometry of a fluted insert, curved seat, assembly and one-roll cut patterns.

The bore and rod are independent laboratory surrogates. No pressure source,
seals, holder, cover penetration or in-service connection is in these files.
"""
import argparse
import csv
import math
from pathlib import Path
import cadquery as cq
import ezdxf
from fixture import box,along_y,witness,WITNESSES,solid_check
from flute import gauge
from tail import shape

H=5.
T=gauge(H)
BASE=13.5
THICK=1.15
SLOT=8.
DEPTH=2.5
WIDTH=120.
BORE=25.30
OUTER=BORE+2*THICK


def saddle():
    outer=along_y(OUTER,WIDTH,BASE)
    bore=along_y(BORE,WIDTH+2,BASE)
    feet=box(12.,WIDTH,BASE)
    slot=box(SLOT,WIDTH+2,BASE+1,z=-1)
    part=outer.fuse(feet).cut(bore).cut(slot).clean()
    assert len(part.Solids())==1 and part.isValid()
    assert math.isclose(part.BoundingBox().zmin,0.,abs_tol=1.e-6)
    # Nominal bearing lands 4 <= |x| <= 6.
    for sx in (-1.,1.):
        for x in (3.99,4.01,5.99,6.01):
            assert part.isInside(cq.Vector(sx*x,0,.001))==(4<x<6)
    return part


def strip(pitch):
    # One-piece envelope with half ribs on the 120 mm edges. Model
    # the full 40 flutes, including the two solid end walls of half gauge.
    length=270. if pitch<=200 else pitch+50.
    stock=box(length,WIDTH,H)
    # All through-ducts run across the local x axis. A compound cutter
    # preserves planar windows and avoids long sequential booleans.
    flutes=[box(length+2,3.-T,H-2*T,y=-58.5+3*j,z=T) for j in range(40)]
    band=stock.cut(*flutes)
    for x in (-pitch/2,pitch/2):
        band=band.cut(box(SLOT,WIDTH+2,DEPTH+1,x=x,z=H-DEPTH))
    band=band.clean()
    # Subtract the full top skin in both slots and DEPTH minus the skin
    # from each remaining rib, including the two half ribs.
    expected=length*WIDTH*(2*T+(H-2*T)*T/3)-2*SLOT*WIDTH*(T+(DEPTH-T)*T/3)
    assert abs(band.Volume()-expected)<1.e-3
    assert math.isclose(band.BoundingBox().zmax,H,abs_tol=1e-6)
    for x in (-pitch/2,pitch/2):
        assert not band.isInside(cq.Vector(x,0,2.51))
        assert band.isInside(cq.Vector(x,0,2.49))
        assert not band.isInside(cq.Vector(x,1.5,2.49))
    return band


def assemble(pitch,band,rod,ring=None):
    parts={"insert":band}
    base=BASE if ring else math.sqrt(12.5**2-(SLOT/2)**2)
    for sign,name in [(-1,"A"),(1,"B")]:
        x=sign*pitch/2
        member=rod.translate((x,0,H+base-17.))
        parts["rod_"+name]=member
        assert abs(member.intersect(band).Volume())<1.e-5
        if ring:
            cap=parts["seat_"+name]=ring.translate((x,0,H))
            assert abs(cap.intersect(band).Volume())<1.e-6
            assert abs(member.distance(cap)-.15)<1.e-5
            assert cap.distance(band)<1.e-5
        else:
            assert member.distance(band)<1.e-5
    return parts


def pattern(path,g):
    # Trim allowance beyond the two outer landing centers is 25 mm.
    pitch=1000*(4-2*g.edge)/(g.n-1)
    length=pitch*(g.n-1)+50.
    width=round((g.spans[0][1]-g.spans[0][0])*1000)
    assert all(abs((b-a)*1000-width)<1.e-6 for a,b in g.spans)
    assert width%120==0
    d=ezdxf.new("R2010")
    d.units=ezdxf.units.MM
    for name in ("TRIM","TOP_POCKET_D2_50","FLUTE_DIRECTION_REFERENCE"):
        d.layers.add(name)
    m=d.modelspace()
    def rect(x,dx,layer):
        m.add_lwpolyline([(x,0),(x+dx,0),(x+dx,width),(x,width)],close=True,
                         dxfattribs={"layer":layer})
    rect(0,length,"TRIM")
    for i in range(g.n):
        rect(25.+i*pitch-SLOT/2,SLOT,"TOP_POCKET_D2_50")
    m.add_line((0.,-10.),(length,-10.),dxfattribs={"layer":"FLUTE_DIRECTION_REFERENCE"})
    d.saveas(path)
    check=ezdxf.readfile(path)
    assert len(check.modelspace())==g.n+2 and check.units==ezdxf.units.MM
    return length,width,pitch


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    cap=saddle()
    rod=witness(next(s for s in WITNESSES if s.code=="P2"))
    print("Seat volume mm3",solid_check(folder/"seat.step",{"load_spreader":cap}),flush=True)
    for k in (100,150,200,475):
        band=strip(k)
        print("Strip",k,solid_check(folder/f"strip{k}.step",{"strip":band}),flush=True)
        if k in (150,475):
            for name,r in [("bare",None),("foot",cap)]:
                solid_check(folder/f"{name}{k}.step",assemble(k,band,rod,r))
    with (folder/"stations.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["option","number","start_mm","end_mm","center_mm",
                    "length_mm","width_mm","first_x_mm","pitch_mm","slots"])
        for code in ("T9.10.1","T9.12.1","T9.8.2"):
            g=shape(code)
            a,b,c=pattern(folder/(code+".dxf"),g)
            for j,(lo,hi) in enumerate(g.spans,1):
                w.writerow([code,j,round(lo*1000),round(hi*1000),round(500*(lo+hi)),
                            round(a),b,round(1000*g.edge),c,g.n])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    args=p.parse_args()
    main(args.directory)
