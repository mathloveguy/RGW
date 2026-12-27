"""Refine the governing one-interval challenges on nested meshes."""
import csv
import argparse
from pathlib import Path
from time import perf_counter
import numpy as np
from layer import Grid, Challenge, positions
from qualification import check, CODES, CASES, Damage, MESH


def critical(station,g,mesh):
    if station<0:
        return [-1.]
    # Shift the severed interval through a window of two coarse cells.
    step=mesh.rows//MESH.rows
    i=int(station*mesh.rows)
    k=set(range(i-step,i+step+1))
    # Include the first fully disconnected cell adjacent to a web edge.
    for pair in positions(g):
        for edge in pair:
            j=int(edge*mesh.rows/30.5)
            if abs(i-j)<=step*4:
                k.update([j-1,j,j+1])
    return [(j+.5)/mesh.rows for j in sorted(k) if 0<=j<mesh.rows]


def main(source,out):
    start=perf_counter()
    with source.open() as f:
        selected=list(csv.DictReader(f))
    with out.open("w",newline="") as f:
        writer=None
        for old in selected:
            g=CODES[old["layout"]]
            key=old["case"]
            lane=int(old["lanes"])
            s=float(old["station"])
            for mesh in [MESH,Grid(3,240),Grid(4,480)]:
                if mesh==MESH:
                    stations=[s]
                else:
                    stations=critical(s,g,mesh)
                fine=[check(g,key,CASES[key],Damage((lane,),t),Challenge(),mesh)
                      for t in stations]
                best=max(fine,key=lambda r:r["peak"])
                if mesh==MESH:
                    np.testing.assert_allclose(best["peak"],float(old["peak"]),atol=1.e-6)
                row=dict(**best,coarse_peak=old["peak"],n=len(fine))
                if not writer:
                    writer=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                    writer.writeheader()
                writer.writerow({k:x if isinstance(x,(int,str)) else f"{x:.9g}"
                                 for k,x in row.items()})
                f.flush()
            print(key,old["layout"],old["peak"],f"{best['peak']:.3f}",
                  round(perf_counter()-start,2),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    main(a.source,a.out)
