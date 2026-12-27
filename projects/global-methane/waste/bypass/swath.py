"""Compare a single rectangular loss across competing plans.

Hit all centerlines in a sliding transverse span and take out 508.3 mm
along the panel. Two-ended and one-ended designs get an ideal receiver.
A common header event is distinct from the same physical y position.
"""
from pathlib import Path
import argparse
from banktest import FLAT,OTHERS,Grid,evaluate,RATE,write,physics
from spread import fail
from skip import solve,Challenge


def zones(g,width):
    x=[round(u*1000) for u in g.centers()]
    marks=sorted(set(t for v in x for t in (v-width,v) if 0<=t<=4000-width)|{0,4000-width})
    groups={}
    for start in sorted(marks+[(a+b)/2 for a,b in zip(marks,marks[1:])]):
        group=tuple(i for i,v in enumerate(x) if start<=v<=start+width)
        if group and group not in groups:
            groups[group]=start
    return groups


def trial(g,mesh,incident,span,x,y):
    z=mesh.rows//30
    p=physics("hard")
    groups=zones(g,span)
    worst=None
    for lanes,a in groups.items():
        if g.full and incident=="ports":
            f,d=fail(g.mode,g,Grid(mesh.half,mesh.rows*2),[(lanes,0)])
            r=solve(f,Grid(mesh.half,mesh.rows*2),p,d,Challenge(RATE,.05,x,.07))
            record=dict(peak=r.peak,max_head=0.,balance=r.error*RATE,side=0)
        else:
            at={"seam":0,"ports":0,"remote":mesh.rows-z,"quarter":mesh.rows//2}[incident]
            record=evaluate(g,mesh,p,RATE,.05,x,y,[(lanes,at)],"both")
        if worst is None or record["peak"]>worst["peak"]:
            worst=dict(**record,start=a,lanes=" ".join(str(i+1) for i in lanes))
    return dict(code=g.code,width_mm=span,mesh=f"{mesh.half}x{mesh.rows}",test=incident,
        x=x,y=.07 if g.full and incident=="ports" else y,n=len(groups),**worst)


def series():
    for g in FLAT+OTHERS:
        for mesh in (Grid(3,120),Grid(5,480)):
            for span in (250,500,1000,1500):
                for k,x,y in [("seam",0.,.43),("remote",0.,.01),("quarter",.5,.25),
                              ("ports",0.,.43)]:
                    yield trial(g,mesh,k,span,x,y)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("path",type=Path)
    write(p.parse_args().path,series())
