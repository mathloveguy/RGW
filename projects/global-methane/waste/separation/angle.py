"""Can a shorter plain insert regain clearance by rotating the same jaw?

Preserve the original cases and perturbations, changing only the nominal
angle from 30 to 45 degrees. Exploratory comparator after the first study.
"""
import argparse
import csv
from dataclasses import replace
from pathlib import Path
from time import perf_counter
import numpy as np
from challenge import cases,evaluate,load_kernel,FIELDS
from alignment import PANELS


def run(lib,out):
    fields=FIELDS+["gap72","missed72","jaw_mm"]
    seen={}
    if out.exists():
        with out.open() as f:
            for row in csv.DictReader(f):
                if list(row)!=fields or row["jaw_mm"] is None:
                    raise ValueError("Partial result")
                seen[row["panel"],row["case"]]=row
    start=perf_counter()
    with out.open("a",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n")
        if not f.tell():
            w.writeheader()
        for c in cases():
            a=replace(c,angle=c.angle+15.)
            for p in ("P6","R6","P8"):
                if (p,c.name) in seen:
                    continue
                data=evaluate(lib,a,p,"fast",True)
                row=dict(case=c.name,panel=p,level="fast",
                         **{k:v if isinstance(v,str) else f"{v:.8g}" for k,v in data.items()})
                w.writerow(row)
                f.flush()
                seen[p,c.name]=row
                if len(seen)%15==0 or row["status"]!="ok":
                    print(len(seen),p,c.name,row["status"],round(perf_counter()-start,1),flush=True)
    for p in ("P6","R6","P8"):
        group=[r for (b,n),r in seen.items() if b==p and n.startswith("H") and r["status"]=="ok"]
        print(p,len(group),"of 128 admissible")
        for key in ["gap_um","gap72","missed","peak2","min_deg","jaw_mm","strain"]:
            print(key,np.percentile([float(r[key]) for r in group],[0,50,90,100]))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("lib",type=Path)
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    run(load_kernel(a.lib),a.out)
