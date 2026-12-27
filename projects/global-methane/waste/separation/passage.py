"""Check the split receiver clearance and a harder contact for the finalist.

The forced plate lies under the leading lower edge only. Retain failures
and geometric reversals. No fluid, abrasion or coating yield is computed.
"""
import csv
from pathlib import Path
from time import perf_counter
import argparse
from itertools import product
import numpy as np
from challenge import PANELS,Case,GRIDS
from nonlinear import load_kernel,Coupon
from design import window


def measure(lib,panel,angle,phase,force,drag):
    dx,ny,nz=GRIDS["fast"]
    spec=PANELS[panel]
    cell=Coupon(lib,spec,dx=dx,ny=ny,nz=nz,E=1500.,angle=angle)
    z=Case("wave",(phase,)).profile(cell.x)
    w=cell.wt.copy()
    w[(cell.x<12)|(cell.x>84)]=0.
    w[(cell.x==12)|(cell.x==84)]*=.5
    assert abs(w.sum()-72.)<1.e-9
    start=None
    for k in (3.,30.,300.):
        head=dict(panel=panel,angle=angle,phase=phase,load=force,drag=drag,k=k)
        try:
            a=cell.solve(z,load=force,spring=k,drag=drag,initial=start)
        except ArithmeticError as e:
            yield dict(**head,status=str(e))
            start=None
            continue
        start=a.u
        assert abs(a.force.sum()-96*force)<1.e-6
        edge_angle=(3*a.u[:,:3]-4*a.u[:,3:6]+a.u[:,6:9])/(spec.plan.length/ny)
        edge_angle+=np.array([0.,1.,0.])
        local=np.rad2deg(np.arctan2(-edge_angle@cell.normal,edge_angle@cell.tangent))
        # Motion in the fixed tangential direction. At the end of travel
        # the nominal lower edge lies 3 mm downstream of the seam.
        travel=a.u[:,:3]@cell.tangent
        gap=spec.plan.length*np.sin(np.deg2rad(angle))-a.d-z.max()-np.cos(np.deg2rad(angle))
        yield dict(**head,status="edge" if min(local)<=0 else "ok",
                   peak2=(window(cell.x,cell.wt)@(a.force/cell.wt)).max(),
                   tangent_min=travel.min(),tangent_max=travel.max(),seam=3.+travel.min(),
                   jaw_mm=gap,gap72=1000*np.average(a.gap,weights=w),
                   miss72=np.average(a.gap>.020,weights=w),strain=a.peak_strain,
                   angle_min=min(local),residual=a.norm)


def run(lib,path):
    start=perf_counter()
    with path.open("x",newline="") as f:
        writer=None
        for p,t in [("P6",45.),("P8",45.),("R6",30.)]:
            for phase,(load,drag) in product(range(0,16,2),[(.1,0.),(.08,.012),(.12,.012)]):
                for row in measure(lib,p,t,phase,load,drag):
                    if writer is None:
                        writer=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                        writer.writeheader()
                    writer.writerow({k:v if isinstance(v,(int,str)) else f"{v:.8g}" for k,v in row.items()})
                    f.flush()
                print(p,phase,load,round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("library",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(load_kernel(a.library),a.out)
