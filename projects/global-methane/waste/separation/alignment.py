"""Probe the dependence on the edge stiffness and rib-to-wave registration."""
import argparse
import csv
from pathlib import Path
from time import perf_counter
from challenge import PANELS, Case, evaluate, load_kernel, FIELDS, GRIDS


def conditions(grid):
    if grid == "dense":
        yield 0, 3.
    else:
        for offset in range(0,16,2):
            for spring in (.3,3.,30.,300.):
                yield offset, spring


def run(lib, path, grid, panels, ramp=False):
    seen = set()
    fields = ["offset","k"]+FIELDS+["gap72","missed72","jaw_mm"]
    if path.exists():
        with path.open() as r:
            for row in csv.DictReader(r):
                if list(row)!=fields or row["jaw_mm"] is None:
                    raise ValueError("Invalid resume table")
                seen.add((int(row["offset"]),float(row["k"]),row["panel"],row["level"]))
    start = perf_counter()
    with path.open("a",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=fields,lineterminator="\n")
        if not f.tell():
            writer.writeheader()
        for offset, k in conditions(grid):
            if ramp and k!=300.:
                continue
            for name in panels:
                if (offset,k,name,grid) in seen:
                    continue
                case = Case("wave",(offset,),spring=k)
                d = evaluate(lib,case,name,grid,True,(3.,30.) if ramp else ())
                writer.writerow(dict(offset=offset,k=k,case="wave",panel=name,level=grid,
                                 **{a:f"{v:.8g}" if type(v)!=str else v for a,v in d.items()}))
                f.flush()
            print(offset,k,round(perf_counter()-start,1),flush=True)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument("kernel",type=Path)
    p.add_argument("path",type=Path)
    p.add_argument("--grid",choices=GRIDS,default="fast")
    p.add_argument("--panels",choices=PANELS,nargs="+",default=list(PANELS))
    p.add_argument("--ramp",action="store_true",help="Recheck k=300 by continuation")
    a=p.parse_args()
    run(load_kernel(a.kernel),a.path,a.grid,a.panels,a.ramp)
