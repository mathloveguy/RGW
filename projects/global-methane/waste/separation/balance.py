"""Blind-coded receiver mass comparison for a clean inert paste surrogate.

Require all balanced crossover rows, weigh the receiver itself, and retain
material in every other location. Report bounds, with no adoption verdict.
"""
from itertools import product
from pathlib import Path
import argparse
import csv
import math

TOOLS=("P6-45","R6-30","P8-45","incumbent")
ORDER=((0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1))
META="plate lot order tool".split()
NUM=("applied_g tare_g final_g blade_g plate_g slot_g other_g mass_bound_g "
     "normal_n drag_n elapsed_s manual_s min_seam_mm min_free_mm").split()
FIELDS=META+NUM+["condition","run_id"]


def schedule():
    for plate in ["flat","W16"]:
        for lot,order in enumerate(ORDER,1):
            for i,index in enumerate(order,1):
                yield plate,lot,i,TOOLS[index]


def blank(path):
    with path.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows([*s,*([""]*(len(NUM)+2))] for s in schedule())


def parse(row):
    if list(row)!=FIELDS or None in row.values():
        raise ValueError("Unexpected columns")
    key=tuple(row[k] for k in META)
    v=[float(row[k]) for k in NUM]
    if not all(math.isfinite(x) and x>=0 for x in v):
        raise ValueError("Invalid reading")
    load,tare,last,on_tool,track,slot,other,bound,n,drag,t,manual,seam,free=v
    received=last-tare
    if row["condition"]!="ok" or min(free,seam)<=0 or not row["run_id"].strip():
        raise ValueError("Interrupted run, interference or damage")
    if not (t>0 and manual<=t and bound>0 and load>bound and tare>bound
            and received>=0 and received<=load+3*bound):
        raise ValueError("Invalid mass, time or precision")
    # Seven measured quantities, each with its own absolute error bound.
    delta=load-received-on_tool-track-slot-other
    if abs(delta)>7*bound or 7*bound>.02*load:
        raise ValueError("Mass closure or resolution failure")
    if abs(n-9.6)>.48:
        raise ValueError("Force unmatched")
    lower=max(0.,(received-2*bound)/(load+bound))
    upper=min(1.,(received+2*bound)/(load-bound))
    return key,dict(load=load,seconds=t,manual=manual,force=n,drag=drag,delta=delta,
                    low=lower,high=upper,mid=received/load)


def audit(path):
    keys={tuple(map(str,s)) for s in schedule()}
    rows={}
    ids=set()
    with path.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            k,v=parse(row)
            rid=row["run_id"].strip()
            if rid in ids or k not in keys:
                raise ValueError("Duplicate or unplanned run")
            keys.remove(k)
            ids.add(rid)
            rows[k[0],k[1],k[3]]=v
    if keys:
        raise ValueError("Incomplete test")
    results=[]
    for plate,lot in product(("flat","W16"),map(str,range(1,5))):
        base=rows[plate,lot,"incumbent"]
        for tool in TOOLS[:-1]:
            item=rows[plate,lot,tool]
            if abs(item["load"]/base["load"]-1)>.03:
                raise ValueError("Application unmatched")
            results.append(dict(plate=plate,lot=lot,tool=tool,delta_low=item["low"]-base["high"],
                       delta_high=item["high"]-base["low"],drag_change_n=item["drag"]-base["drag"],
                       elapsed_change_s=item["seconds"]-base["seconds"],
                       manual_change_s=item["manual"]-base["manual"]))
    return results


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("blank","compare"))
    p.add_argument("path",type=Path)
    a=p.parse_args()
    if a.action=="blank":
        blank(a.path)
    else:
        import sys
        lines=audit(a.path)
        w=csv.DictWriter(sys.stdout,fieldnames=list(lines[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(lines)
