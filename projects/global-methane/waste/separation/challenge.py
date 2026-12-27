"""Matched finite-rotation challenges on shapes outside the tuning grid.

Continuous geometry uncertainties are deterministic stress cases, not draws
from a field distribution. Failed solves and physically inadmissible edge
poses must survive into the summary. Run from this directory, one process.
"""
from dataclasses import dataclass
import argparse
import csv
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.stats import qmc
from design import Spec, Plan, window
from nonlinear import Coupon, load_kernel


# Include two extreme shapes outside the internal screening envelope.
PANELS = {
    "R6": Spec(Plan(21,6,4,.20),trim=2),
    "R8": Spec(Plan(21,8,6,.25),trim=3),
    "P8": Spec(Plan(8),.5),
    "P6": Spec(Plan(6),.35),
    "P21": Spec(Plan(21),1.),
}
GRIDS = {
    "fast": (1., 6, (1,1)),
    "medium": (1., 9, (1,2)),
    "dense": (.5, 10, (1,2)),
}


@dataclass(frozen=True)
class Case:
    name: str
    params: tuple = ()
    load: float = .1
    spring: float = 3.
    drag: float = 0.
    E: float = 1500.
    angle: float = 30.
    stock: float = 0.
    floor: float = 0.

    def profile(self, x):
        if self.name == "flat":
            return np.zeros_like(x)
        if self.name == "wave":
            return .2*np.sin((x+(self.params[0] if self.params else 0))*np.pi/8)
        if self.name == "groove":
            return -.4*np.exp(-.5*((x-47)/3.8)**2)
        if self.name == "ridge":
            return .35*np.exp(-.5*((x-53)/3.8)**2)
        if self.name == "tilt":
            return (x-48)*.006
        if self.name in ("thin","thick","drag"):
            return .2*np.cos(x*np.pi/12)
        a,b,c,d,e,f,g,h = self.params
        wave = (.05+.20*a)*np.sin(2*np.pi*(x/(14+40*b)+c))
        noise = .07*d*np.cos(2*np.pi*(x/(8+15*e)+f))
        dent = (.50*g-.25)*np.exp(-.5*((x-12-72*h)/4.)**2)
        z = wave+noise+dent
        return z - np.trapezoid(z,x)/(x[-1]-x[0])


def cases():
    yield from (Case(n) for n in ("flat","wave","groove","ridge","tilt"))
    yield Case("thin", load=.12, spring=9., E=1200., stock=-.03, floor=-.04)
    yield Case("thick", load=.08, spring=9., E=1800., stock=.03, floor=.04)
    yield Case("drag", drag=.012)
    seq = qmc.Sobol(15,scramble=True,seed=7845).random_base2(7)
    for i,row in enumerate(seq):
        a,b,c,d,e,f,g = row[8:]
        yield Case(f"H{i:03d}",tuple(row[:8]),load=.08+.04*a,spring=9.**b,
                   drag=.012*c,E=1200.+600.*d,angle=27.+6.*e,
                   stock=.06*f-.03,floor=.08*g-.04)


def evaluate(lib, case, panel, level, detail=False, start=()):
    spec = PANELS[panel]
    dx,ny,nz = GRIDS[level]
    cell = Coupon(lib,spec,dx=dx,ny=ny,nz=nz,E=case.E,angle=case.angle,
                  floor_error=case.floor,stock_error=case.stock)
    z = case.profile(cell.x)
    try:
        initial=None
        for k in (*start,case.spring):
            sol=cell.solve(z,load=case.load,spring=k,drag=case.drag,initial=initial)
            initial=sol.u
    except (ArithmeticError,np.linalg.LinAlgError) as err:
        return dict(status=str(err))
    if abs(sol.force.sum()-case.load*96)>1e-6 or np.max(sol.gap*sol.force)>1e-7:
        raise ArithmeticError("Invalid contact result")
    # Incoming tangent at the free edge from the last quadratic element.
    direction = ((3*sol.u[:,:3]-4*sol.u[:,3:6]+sol.u[:,6:9])/(spec.plan.length/ny)
                 + np.array([0.,1.,0.]))
    angle = np.rad2deg(np.arctan2(-direction @ cell.normal,direction @ cell.tangent))
    local = sol.force/cell.wt
    stand = spec.plan.length*np.sin(np.deg2rad(case.angle)) - sol.d - z.max()
    metrics = dict(status="edge" if min(angle)<=0 else "ok",
                gap_um=1000*np.average(sol.gap,weights=cell.wt),
                missed=np.average(sol.gap>.020,weights=cell.wt),
                starved=np.average(local<.01,weights=cell.wt),
                peak2=(window(cell.x,cell.wt) @ local).max(),
                peak_node=max(local),travel=sol.d,min_deg=min(angle),
                root_mm=stand, strain=sol.peak_strain,det=sol.min_det,
                residual=sol.norm,steps=sol.iterations)
    if detail:
        # Composite Simpson weights on the central 72 mm only, using half
        # of the original weight at each new endpoint.
        w = cell.wt.copy()
        w[(cell.x < 12)|(cell.x > 84)] = 0.
        w[(cell.x == 12)|(cell.x == 84)] *= .5
        assert np.isclose(w.sum(),72.)
        metrics.update(gap72=1000*np.average(sol.gap,weights=w),
                       missed72=np.average(sol.gap>.020,weights=w),
                       jaw_mm=stand-np.cos(np.deg2rad(case.angle)))
    return metrics


FIELDS = ("case panel level status gap_um missed starved peak2 peak_node travel "
          "min_deg root_mm strain det residual steps").split()


def run(args):
    lib = load_kernel(args.kernel)
    start = perf_counter()
    seen = set()
    if args.out.exists():
        with args.out.open() as src:
            for row in csv.DictReader(src):
                if list(row)!=FIELDS or not row["status"] or row["steps"] is None:
                    raise ValueError("Invalid resume table")
                seen.add((row["case"],row["panel"],row["level"]))
    with args.out.open("a",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=FIELDS,lineterminator="\n")
        if not f.tell():
            writer.writeheader()
        n = 0
        for case in cases():
            if args.cases and case.name not in args.cases:
                continue
            for panel in args.panels:
                if (case.name,panel,args.grid) in seen:
                    continue
                d = evaluate(lib,case,panel,args.grid)
                row = {k:(f"{v:.8g}" if isinstance(v,(float,np.floating)) else v)
                       for k,v in d.items()}
                writer.writerow(dict(case=case.name,panel=panel,level=args.grid,**row))
                f.flush()
                n += 1
                if n%10==0 or row["status"]!="ok":
                    print(n,case.name,panel,row["status"],round(perf_counter()-start,1),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("kernel",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--grid",choices=GRIDS,default="fast")
    parser.add_argument("--panels",nargs="+",choices=PANELS,default=list(PANELS))
    parser.add_argument("--cases",nargs="+",choices=[c.name for c in cases()])
    run(parser.parse_args())
