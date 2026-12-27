"""W4 / W4S. Branch-only qualification on smooth lab witnesses.

No field or gas procedures. No row passing this screen establishes
fitness in longitudinal through-flow. Test that interaction separately.
"""
import argparse
import csv
import math
import hashlib
from itertools import product
from pathlib import Path

CODES=("W4","W4S")
STATES=("dry","drained")
RATES=(.05,.10,.15,.20,.23,.25)
AREA=36*math.pi
META="code lot state inlet_side shift_mm target_l_s".split()
DATA=("in_l_min left_l_min right_l_min per_meter_bound_l_min leak_bound_l_min "
      "bore_to_left_pa bore_to_right_pa pressure_bound_pa zero_drift_pa first_flow_pa onset_bound_pa").split()
COLUMNS=META+["record","status"]+DATA


def sequence():
    for i in range(3):
        for state in STATES:
            for side in ("front","rear"):
                for shift in (0.,-8.,8.):
                    for code in (CODES if i!=1 else CODES[::-1]):
                        for flow in RATES:
                            yield code,str(i+1),state,side,shift,flow


def blank(path):
    with path.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(COLUMNS)
        for r in sequence():
            w.writerow([*r,*([""]*(len(COLUMNS)-len(r)))])


def branch(q):
    # Full branch pressure allowance for the 30% effective-area case.
    # The lab check omits the .20 m tube and fitting allowance to
    # avoid spending it twice when adding separately measured losses.
    return .6e6*(q/(.30*AREA))**2


def check(row):
    key=tuple(row[n] for n in META[:4])+(float(row["shift_mm"]),float(row["target_l_s"]))
    if row["status"]!="ok" or not row["record"].strip():
        raise ValueError("Hold incomplete or stopped run")
    vals=[float(row[s]) for s in DATA]
    if not all(map(math.isfinite,vals+list(key[-2:]))):
        raise ValueError("Non-finite measurement")
    qi,ql,qr,dq,leak,pl,pr,dp,zero,start,ds=vals
    if min(qi,ql,qr,dq,leak,pl,pr,dp,ds)<=0 or start<0:
        raise ValueError("Invalid readings or uncertainty")
    target=60*key[-1]
    lo=(min(qi-dq,ql+qr-2*dq)-leak)/60
    hi=(max(qi+dq,ql+qr+2*dq)+leak)/60
    if (lo<.96*key[-1] or hi>1.04*key[-1] or abs(qi-ql-qr)>3*dq+leak or
            3*dq+leak>.03*target or leak>.01*target):
        raise ValueError("Unresolved flow balance")
    e=dp+abs(zero)
    upper=max(pl,pr)+e
    lower=min(pl,pr)-e
    if lower<=0 or upper>=100 or start+ds>=100:
        raise ValueError("Head not resolved or outside review range")
    # Charge the worst recorded re-opening peak against every rate.
    demand=max(upper,start+ds)
    eff=lo/AREA*math.sqrt(.6e6/demand)
    return key,dict(low_l_s=lo,high_l_s=hi,low_pa=lower,high_pa=upper,
                    required_pa=demand,limit_pa=branch(lo),effective_min=eff,
                    verdict="review" if eff>=.30 else "hold")


def audit(path,out):
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    rows={}
    traces=set()
    with path.open(encoding="utf-8-sig",newline="") as f:
        w=csv.DictReader(f)
        if w.fieldnames!=COLUMNS:
            raise ValueError("Unexpected column order")
        for row in w:
            if None in row or None in row.values():
                raise ValueError("Missing or extra cells")
            k,r=check(row)
            trace=row["record"].strip()
            if k in rows or trace in traces:
                raise ValueError("Duplicate")
            rows[k]=r
            traces.add(trace)
    if set(rows)!=set(sequence()) or before!=hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError("Incomplete or changed inputs")
    last={}
    for k in sequence():
        if last.get(k[:-1],0)>=rows[k]["low_pa"]:
            raise ValueError(f"Cannot resolve pressure increase for {k}")
        last[k[:-1]]=rows[k]["high_pa"]
    with out.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(META+list(next(iter(rows.values())))+["sha256"])
        for k in sequence():
            w.writerow([*k,*rows[k].values(),before])
    return sum(r["verdict"]=="hold" for r in rows.values())


if __name__=="__main__":
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("blank").add_argument("out",type=Path)
    c=sub.add_parser("audit")
    c.add_argument("input",type=Path)
    c.add_argument("out",type=Path)
    a=p.parse_args()
    if a.action=="blank":
        blank(a.out)
    else:
        n=audit(a.input,a.out)
        if n:
            raise SystemExit(f"Hold on {n} readings")
        print("Review through-flow and wet cycling only. No service release.")
