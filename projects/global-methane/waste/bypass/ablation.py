"""Retune each competing layout, then hold lane centers constant across them."""
from pathlib import Path
import argparse
from banktest import FLAT,Panel,Grid,physics,RATE,probes,evaluate,write


def series():
    for centers in FLAT:
        for model in FLAT:
            g=Panel(model.code,centers.edge,centers.second)
            for grid in (Grid(3,120),Grid(5,480)):
                for i,(kind,groups,at,x,y) in enumerate(probes(g,grid.rows)):
                    loss=list(zip(groups,at,strict=True))
                    row=evaluate(g,grid,physics("hard"),RATE,.05,x,y,loss,"both")
                    yield dict(centers=centers.code,route=g.code,metres=g.length(),
                               mesh=f"{grid.half}x{grid.rows}",test=kind,id=i,x=x,y=y,**row)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    write(p.parse_args().out,series())
