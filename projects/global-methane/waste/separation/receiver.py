"""Seam ahead of the final tip. Removable, supported receiver for weighing.

The flat or grooved runout is cut from the same plate profile. The tool
stops before the seam. No blade contact with the receiver is allowed.
All dimensions are nominal. No motive power or machine interface.
"""
import argparse
from itertools import combinations
import math
from pathlib import Path
import cadquery as cq
from hardware import parts,PANELS,coupon,box

STOP=-100.
SEAM=-103.
SPLIT=.1


def tilt(name,angle,height=0.):
    spec=PANELS[name]
    a=math.radians(angle)
    L=spec.plan.length
    shift=(0.,-L*math.cos(a),height+L*math.sin(a))
    return {k:v.rotate((0,0,0),(1,0,0),-angle).translate(shift)
            for k,v in parts(spec).items()}


def split(wave):
    ref=coupon(wave)
    catcher=ref.intersect(box(125.,150.+SEAM-SPLIT,7.,(-62.5,-150.,-5.)))
    track=ref.intersect(box(125.,50.-SEAM,7.,(-62.5,SEAM,-5.)))
    support=box(120.,200.,8.,(-60.,-150.,-12.))
    assert abs(catcher.distance(track)-SPLIT)<1.e-6
    assert abs(catcher.Volume()-120*46.9*4)<.02
    assert abs(track.Volume()-120*153*4)<.02
    return dict(receiver=catcher,track=track,backing=support)


def write(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for wave in (False,True):
        beds=split(wave)
        title="W16" if wave else "flat"
        tools=tilt("P6",45.,.2 if wave else 0)
        # The unloaded edge travels from 0 to -100. All other tooling
        # must clear the surface. Ignore actuator and hand access here.
        for tip in (0.,STOP):
            tool={k:v.translate((0.,tip,0.)) for k,v in tools.items()}
            for name,part in tool.items():
                for code,plate in beds.items():
                    if name=="insert" and code=="track":
                        assert part.distance(plate)<1.e-5
                    else:
                        assert part.distance(plate)>.1
            assert tool["insert"].distance(beds["receiver"])>2.
        items={**tool,**beds}
        assert all(v.isValid() for v in items.values())
        model=cq.Assembly(name="Weigh_"+title)
        for key,v in items.items():
            model.add(v,name=key)
        path=folder/("P6-45-"+title+".step")
        model.export(str(path))
        again=cq.importers.importStep(str(path)).solids().vals()
        assert len(again)==len(items) and all(v.isValid() for v in again)
        assert abs(sum(v.Volume() for v in items.values())-sum(v.Volume() for v in again))<.005
        print(title,len(items),beds["receiver"].Volume(),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out)
