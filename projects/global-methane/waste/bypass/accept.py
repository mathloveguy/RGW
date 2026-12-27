"""Read clean-air coupon results. All 96 strip and 192 tube runs are required.

The report is a rejection screen for full-size clean experiments. There is
no authorization for testing with process gas, waste or live equipment.
This program uses only Python's standard library.
"""
import argparse
import csv
import hashlib
from itertools import product
import math
from pathlib import Path
from ports import WIDTH,stations

LOTS=(1,2,3)
STATES=("dry","drained")
WAYS=("forward","reverse")
RATES=(.005,.010,.015,.020)
TUBE=(.25,.50,.75,1.)
CURVES={"straight":(2.,0.),"low":(2.1369911184,1.),"raised":(3.6110170005,1.),
        "takeoff":(.2,1.)}
# Fit frozen in flow.py. Keep the rejection checker usable without NumPy.
A=6.575583740411774
B=5.736664641012614
C=16.80783293469222
META="lot state part direction flux".split()
QA=("in_l_min out_l_min meter_bound_l_min bypass_bound_l_min head_pa "
    "pressure_bound_pa zero_drift_pa first_flow_pa onset_bound_pa").split()
PORTS=[v[0] for v in stations()]
HEAD=100.
GAMMA=11.8


def plan(tubes):
    return product(LOTS,STATES,CURVES if tubes else ("long","cross"),
                   WAYS,TUBE if tubes else RATES)


def columns(tubes):
    return META+QA+([] if tubes else PORTS)


def create(out):
    out.mkdir(exist_ok=True,parents=True)
    for tubes in (False,True):
        path=out/("tubes.csv" if tubes else "sheet.csv")
        with path.open("x",newline="") as f:
            w=csv.writer(f,lineterminator="\n")
            w.writerow(columns(tubes))
            for key in plan(tubes):
                w.writerow([*key,*([""]*(len(columns(tubes))-len(key)))])


def reference(part,q,stress):
    length,turns=CURVES[part]
    mult=1.30 if stress else 1.
    fitting=(1.50 if part=="takeoff" else 2.) if stress else 1.
    return mult*length*(A*q+B*q**3)+fitting*turns*C*q**2


def read(path,tubes):
    result={}
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=columns(tubes):
            raise ValueError("Unexpected columns")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Missing or excess cells")
            key=tuple([int(row["lot"]),row["state"],row["part"],row["direction"],float(row["flux"])])
            if key in result:
                raise ValueError(f"Duplicate reading {key}")
            v=[float(row[k]) for k in columns(tubes)[len(META):]]
            if not all(math.isfinite(w) for w in [key[-1],*v]):
                raise ValueError(f"Invalid measurement {key}")
            result[key]=v
    if set(result)!=set(plan(tubes)):
        raise ValueError("All scheduled runs, in both directions, are required")
    return result


def check(key,values,tubes):
    lot,state,part,direction,u=key
    qi,qo,dq,bypass,head,err,drift,onset,do,*taps=values
    if min(qi,qo,dq,head,err,do)<=0 or min(bypass,onset)<0:
        raise ValueError(f"Bounds must be measured {key}")
    target=u*60*(1 if tubes else WIDTH/1000)
    low=min(qi,qo)-dq-bypass
    high=max(qi,qo)+dq+bypass
    if (low<.96*target or high>1.04*target or abs(qi-qo)>2*dq+bypass or
            bypass>.01*target):
        raise ValueError(f"Flow or bypass check failed {key}")
    dp=err+abs(drift)
    if head<=dp or head+dp>HEAD or onset+do>head+dp:
        raise ValueError(f"Unresolved or out-of-range head {key}")
    r=dict(zip(META,key),lower_l_min=low,upper_l_min=high,head_low=head-dp,
           head_high=head+dp,theta_min_micro="",interval="",base_limit="",stress_limit="")
    reasons=[]
    if tubes:
        base,limit=[reference(part,low/60,t) for t in (False,True)]
        r.update(base_limit=base,stress_limit=limit)
        if head+dp>limit:
            reasons.append("component")
        elif head+dp>base:
            reasons.append("use_lossy")
    else:
        # Taps use a common outlet datum, ordered by physical position.
        if min(taps)<=dp or max(taps)+dp>=head-dp:
            raise ValueError(f"Tap outside end pressure bounds {key}")
        rows=[taps[i:i+3] for i in range(0,12,3)]
        if direction=="reverse":
            rows.reverse()
        slope=[]
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            if min(a)-max(b)<=2*dp:
                raise ValueError(f"Unresolved segment direction {key}")
            # Charge the largest drop, a 1 mm deficit in tap distance and
            # 1 mm excess active width. This is an effective strip screen,
            # conditional on 1-D flow and verified absence of edge bypass.
            maxdrop=max(a)-min(b)+2*dp
            theta=GAMMA*(low/60000)*.179/((WIDTH+1)*.001*maxdrop)
            slope.append((theta*1e6,i+1))
        value,section=min(slope)
        r.update(theta_min_micro=value,interval=section)
        if value<1.87:
            reasons.append("low_sheet")
        elif value<2.2:
            reasons.append("block_risk")
    r["flags"]=" ".join(reasons)
    return r


def batch(data,tubes):
    last={}
    gradients={}
    for key in plan(tubes):
        r=check(key,data[key],tubes)
        prev=last.get(key[:-1])
        if prev is not None and prev>=r["head_low"]:
            raise ValueError(f"Rate ordering not resolved {key}")
        last[key[:-1]]=r["head_high"]
        if not tubes:
            v=data[key]
            bound=2*(v[5]+abs(v[6]))
            for i in range(9):
                s=abs(v[9+i]-v[12+i])
                marker=key[:-1]+(i,)
                if marker in gradients and s-bound<=gradients[marker]:
                    raise ValueError(f"Pressure gradient did not resolve across rates {key}")
                gradients[marker]=s+bound
        yield r


def audit(sheet,tubes,report):
    results=[]
    for source,flag in ((sheet,False),(tubes,True)):
        before=hashlib.sha256(source.read_bytes()).hexdigest()
        rows=list(batch(read(source,flag),flag))
        if hashlib.sha256(source.read_bytes()).hexdigest()!=before:
            raise ValueError("Changed input")
        results.extend(dict(input_hash=before,**r) for r in rows)
    with report.open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    flags={w for r in results for w in r["flags"].split()}
    return flags


if __name__=="__main__":
    cmd=argparse.ArgumentParser()
    sub=cmd.add_subparsers(required=True,dest="action")
    a=sub.add_parser("blank")
    a.add_argument("out",type=Path)
    b=sub.add_parser("audit")
    for name in ("sheet","tubes","report"):
        b.add_argument(name,type=Path)
    args=cmd.parse_args()
    if args.action=="blank":
        create(args.out)
    else:
        flags=audit(args.sheet,args.tubes,args.report)
        if flags:
            print("HOLD",*sorted(flags))
            raise SystemExit(1)
        print("Review a full-size clean-air comparison only. Never authorize field use.")
