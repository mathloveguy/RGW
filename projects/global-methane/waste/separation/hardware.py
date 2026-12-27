"""R6 clean coupon fixture. Units mm. Local heel plane z=0.

No machine interface, load frame, drive, liquids or gas-handling equipment
are supplied. Bolt envelopes and female threads use major diameters only.
"""
import argparse
import math
from pathlib import Path
import cadquery as cq
import ezdxf
from challenge import PANELS

JAW = 120
HEEL = 24
SPAN = 96
FASTEN = (-54,54)
MOUNT = (-30,30)
ANGLE = 30.


def contour(spec):
    """Section looking down the length. Start on the flat bottom left."""
    p, t = spec.plan, spec.stock
    if not p.pitch:
        return [(-48,0),(48,0),(48,t),(-48,t)]
    if p.lip or not spec.trim or p.floor>=t:
        raise ValueError("Expected a constant section with relieved ends")
    x = 48.-spec.trim
    points = [(-48.,0.),(48.,0.),(48.,p.floor)]
    while x > -48:
        end = x-(p.pitch-p.groove)
        points.extend([(x,p.floor),(x,t),(end,t),(end,p.floor)])
        x -= p.pitch
    points.append((-48.,p.floor))
    return points


def tongue(spec):
    # A positive extrusion on the XZ plane runs toward -y.
    L = spec.plan.length
    return (cq.Workplane("XZ", origin=(0,L,0)).polyline(contour(spec)).close()
            .extrude(HEEL+L).val())


def cylinder(x,y,r,low,high):
    return cq.Solid.makeCylinder(r,high-low,cq.Vector(x,y,low))


def box(x,y,z,origin):
    return cq.Solid.makeBox(x,y,z,cq.Vector(*origin))


def parts(spec):
    t = spec.stock
    lower = (cq.Workplane("YZ",origin=(-60,0,0))
             .polyline([(-24,0),(0,0),(0,-1),(-24,-13)]).close().extrude(JAW).val())
    upper = box(JAW,HEEL,10,(-60,-24,t))
    for x in MOUNT:
        upper = upper.cut(cylinder(x,-12,2.5,t-1,t+11))
    bolts = {}
    for x in FASTEN:
        lower = lower.cut(cylinder(x,-17,2.,-14,1))
        upper = upper.cut(cylinder(x,-17,2.25,t-1,t+11))
        screw = cylinder(x,-17,2.,t-6,t+10).fuse(cylinder(x,-17,3.5,t+10,t+14))
        bolts["cap_"+("L" if x<0 else "R")] = screw
    return dict(wedge=lower, jaw=upper, insert=tongue(spec), **bolts)


def fixture(spec, height=0.):
    """Transform to unloaded first touch. Blank coupon top at global z=0."""
    L = spec.plan.length
    a = math.radians(ANGLE)
    delta = (0., -L*math.cos(a), L*math.sin(a)+height)
    return {k:v.rotate((0,0,0),(1,0,0),-ANGLE).translate(delta)
            for k,v in parts(spec).items()}


def coupon(wave=False):
    # A supported one-piece control. The test patch occupies y = -65 to -30.
    if not wave:
        return box(120,200,4,(-60,-150,-4))
    # Hermite segments of two millimetres. Bound on vertical interpolation
    # error is 0.2*(pi/8)**4*2**4/384 mm, below 0.00020 mm.
    curve = cq.Workplane("XZ",origin=(0,50,0)).moveTo(-60,-4).lineTo(60,-4)
    f = lambda x: .2*math.sin(math.pi*x/8)
    df = lambda x: (.2*math.pi/8)*math.cos(math.pi*x/8)
    curve = curve.lineTo(60,f(60))
    for a in range(60,-60,-2):
        b = a - 2
        curve = curve.bezier([(a-2/3,f(a)-2/3*df(a)),(b+2/3,f(b)+2/3*df(b)),
                              (b,f(b))],includeCurrent=True)
    return curve.close().extrude(200).val()


def check(spec, solids):
    p = spec.plan
    assert all(s.isValid() and len(s.Solids())==1 for s in solids.values())
    total = 0
    for i,(n,a) in enumerate(solids.items()):
        for b in list(solids.values())[:i]:
            total += a.intersect(b).Volume()
    assert abs(total)<1e-6
    edge = solids["insert"]
    cross = SPAN*spec.stock
    if p.pitch:
        cut = (SPAN//p.pitch-1)*p.groove+2*spec.trim
        cross -= cut*(spec.stock-p.floor)
    assert abs(edge.Volume()-cross*(HEEL+p.length))<1e-5
    for axis,dim in zip("xyz",(SPAN,HEEL+p.length,spec.stock)):
        assert abs(getattr(edge.BoundingBox(),axis+"len")-dim)<1.e-6
    assert math.isclose(edge.distance(solids["wedge"]),0.,abs_tol=1e-6)
    assert math.isclose(edge.distance(solids["jaw"]),0.,abs_tol=1e-6)
    fitted = fixture(spec)
    assert abs(fitted["insert"].BoundingBox().zmin)<1e-6
    gap = p.length*.5-math.cos(math.radians(ANGLE))
    assert abs(fitted["wedge"].BoundingBox().zmin-gap)<1e-6
    assert min(v.BoundingBox().zmin for k,v in fitted.items() if k!="insert")>0
    return cross,gap


def drawing(path,spec):
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    m = doc.modelspace()
    doc.layers.add("INSERT_XZ")
    m.add_lwpolyline(contour(spec),close=True,dxfattribs={"layer":"INSERT_XZ"})
    doc.saveas(path)
    again = ezdxf.readfile(path)
    assert again.units == ezdxf.units.MM
    item, = again.modelspace()
    assert item.closed and list(item.get_points("xy")) == contour(spec)


def export(folder):
    folder.mkdir(exist_ok=True,parents=True)
    colors = {"insert":(.02,.62,.52), "wedge":(.27,.36,.45), "jaw":(.57,.66,.73),
              "coupon":(.87,.89,.90)}
    for code,spec in PANELS.items():
        solids = parts(spec)
        section,stand = check(spec,solids)
        print(f"{code}  section {section:.3f} mm2   volume {solids['insert'].Volume():.1f}"
              f" mm3   unclamped-load jaw clearance {stand:.3f} mm")
        drawing(folder/f"{code}-section.dxf",spec)
    assembly = cq.Assembly(name="R6")
    shapes = dict(**fixture(PANELS["R6"]),coupon=coupon())
    for name,part in shapes.items():
        assembly.add(part,name=name,color=cq.Color(*colors.get(name,(.14,.20,.26))))
    step = folder/"R6.step"
    assembly.export(str(step))
    again = cq.importers.importStep(str(step))
    assert len(again.solids().vals())==6
    assert abs(sum(s.Volume() for s in again.solids().vals())-
               sum(s.Volume() for s in shapes.values()))<1.e-4
    assert math.isclose(shapes["insert"].distance(shapes["coupon"]),0.,abs_tol=1e-6)
    wave = coupon(True)
    assert wave.isValid() and abs(wave.Volume()-96000)<.02
    assert abs(wave.BoundingBox().zmax-.2)<.001
    cq.exporters.export(wave,str(folder/"W16.step"))
    back=cq.importers.importStep(str(folder/"W16.step"))
    assert back.val().isValid() and abs(back.val().Volume()-96000)<.02


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    export(parser.parse_args().out)
