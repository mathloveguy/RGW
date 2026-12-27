"""F6 alignment block. Compare a plain straight-bore cut with a flared mouth.

The roof is screened as a simply supported strip spanning an oversized
square void. This cannot model a rounded arch, concentrated platen loads,
assembly preload, tube flattening, joint motion or long-term deformation.
"""
from dataclasses import dataclass
import math
from itertools import product
import argparse
from pathlib import Path
import csv
from guide import Profile,REF,ENTRY

NEW=Profile("B55",30.,30.,55.,55.)
T=20.
OFFSET=21.25


def flex(d,t,load=.048,E=350.,nu=.38):
    if min(t,E,d,load)<=0:
        raise ValueError("Positive span, thickness, load and modulus needed")
    sag=5*load*d**4/(32*E*t**3)
    shear=load*d**2/(8*(5/6)*t*(.5*E/(1+nu)))
    stress=.75*load*(d/t)**2
    return sag,shear,stress


def check(p,skin,E,load):
    # Simultaneously charge the smaller bore to the fit, larger bore to the
    # span and a depleted cap thickness. These are independent stress bounds.
    a=math.radians(2.5)
    def position(x):
        nominal=p.radius(x)
        d=2*nominal+.20
        t=skin-.20-d/2
        fit=nominal-.10-12.75/math.cos(a)-.4-x*math.tan(a)
        sag,shear,stress=flex(d,t,load,E)
        return dict(x=x,roof=t,sag=sag,shear=shear,stress=stress,
                    unloaded=fit,remaining=fit-sag-shear)
    # For the flared profile, gap less deflection is concave on each
    # linear segment. Evaluate endpoints of both segments.
    return min((position(t) for t in (0.,p.land/2,p.size/2)),key=lambda r:r["remaining"])


def write(folder):
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/"roof.csv").open("w",newline="") as f:
        first=True
        for (p,t),E,load in product([(REF,18.),(ENTRY,18.),(NEW,T)],
                                     (350.,620.,1450.),(.012,.024,.048,.096)):
            r=check(p,t,E,load)
            row=dict(shape=p.name,cap=t,E_MPa=E,pressure_kPa=load*1000,**r)
            if first:
                w=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                w.writeheader()
                first=False
            w.writerow({k:v if isinstance(v,str) else round(v,7) for k,v in row.items()})


def solids():
    from fold_tool import V,LIFT,PILOT,box,cq
    h=NEW.size
    r=NEW.bore/2
    p=OFFSET
    cuts=[cq.Solid.makeCylinder(r,h+2,V(-h/2-1,0,0),V(1,0,0)),
          cq.Solid.makeCylinder(r,h+2,V(0,-h/2-1,LIFT),V(0,1,0))]
    for x,y in product((-p,p),repeat=2):
        cuts.append(cq.Solid.makeCylinder(PILOT/2,2*T+LIFT+2,V(x,y,-T-1)))
    parts={}
    for lo,hi,key in [(-T,0.,"bottom"),(0.,LIFT,"middle"),(LIFT,LIFT+T,"top")]:
        parts[key]=box(h,h,hi-lo,z=lo).cut(*cuts).clean()
    expected=(h*h-4*math.pi*(PILOT/2)**2)*(2*T+LIFT)-2*math.pi*r*r*h
    assert abs(sum(q.Volume() for q in parts.values())-expected)<.001
    # The bore runs from 27.5 mm before to 27.5 mm after Y=200.
    return parts


def export(out,refit=False):
    from guide import witness
    from fold_tool import solid_check,V,setup,build_rod,Y,box
    from fold_tool import draw,cut_sheet,F6
    from refit import B
    layout=B if refit else F6()
    points=[round(1000*layout.centers()[i]) for i in (1,4)]
    draw(out/"turns.dxf",size=NEW.size,g=layout)
    print("Cumulative length",cut_sheet(out/"stock.csv",g=layout))
    parts=solids()
    vol=solid_check(out/"B55.step",parts)
    print("B55 volume mm3",vol,flush=True)
    with (out/"B55-check.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["tilt_deg","offset_mm","max_od","axis_mm","nominal_margin_mm","overlap_mm3"])
        for a in (0.,2.5,5.):
            for h,u,v in witness(parts,a,.4,25.5,NEW):
                w.writerow([a,.4,25.5,h,round(u,6),round(v,6)])
    full={k:build_rod(x,u,h,t) for k,x,u,h,t in setup(layout)}
    clip=box(500.,700.,200.,x=points[0],y=100.,z=-100.)
    window={k:v.intersect(clip) for k,v in full.items() if k!="U46"}
    for j,x in enumerate(points):
        for k,v in parts.items():
            body=v.translate((x,Y,0))
            assert abs(min(body.distance(full[name]) for name in ("U13","U25","U46"))-2.5)<1e-5
            full[f"spacer{j+1}_{k}"]=body
            if j==0:
                window[k]=body
    solid_check(out/"F6.step",full)
    solid_check(out/"F6-window.step",window)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--cad",action="store_true")
    p.add_argument("--rev-b",action="store_true")
    a=p.parse_args()
    write(a.out)
    if a.cad:
        export(a.out,a.rev_b)
