"""Issue a balanced run sheet and check returned X500 measurements.

Clean-air lab use only. Keep all original traces. A censored, unbalanced
or incomplete run cannot support a full panel. Standard library only.
"""
from itertools import product
from pathlib import Path
import argparse
import csv
import math
import hashlib

TAPS=(25,575,1175,1575,2000,2425,2825,3425,3975)
PLANS=("P4","U4","E4")
KEYS="lot state feed closed layout".split()
FLOW=[f"cell{i}_ml_min" for i in range(1,9)]
SENSE=[f"p{x}_pa" for x in TAPS]
FIELDS=KEYS+["record","status"]+FLOW+("max_cell_error_ml_min total_out_ml_min "
    "out_error_ml_min leak_bound_ml_min pressure_error_pa zero_shift_pa").split()+SENSE
ORDER={"dry":0,"drained":1}


def runs():
    for i in range(3):
        for state in ("dry","drained"):
            for j,(feed,closed) in enumerate(product(("even","edge"),("none","1","2"))):
                offset=(i+j+ORDER[state])%3
                for code in PLANS[offset:]+PLANS[:offset]:
                    yield str(i+1),state,feed,closed,code


def setpoints(feed):
    # Half-duty is a separate test. There is no escalation to 100 Pa.
    if feed=="even":
        return [35.4166666667]*8
    if feed=="edge":
        return [168.1961059,67.57428775,35.73437174,33.67590305,33.64593107,
                33.6458334,33.64583333,33.64583333]
    raise ValueError(feed)


def blank(path):
    with path.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(FIELDS)
        for k in runs():
            w.writerow([*k,*([""]*(len(FIELDS)-len(k)))])


def primitive(x,rates):
    # Integrate Q(x) on uniform half-metre cells. Inputs are mL/min.
    total=0.
    for i,u in enumerate(rates):
        h=x-i*.5
        d=min(.50,max(0.,h))
        total+=2*(u/60000)*d*(h-.5*d)
    return total


def read(path):
    known=set(runs())
    tested={}
    ids=set()
    overlap={}
    with path.open(encoding="utf-8-sig",newline="") as f:
        src=csv.DictReader(f)
        if src.fieldnames!=FIELDS:
            raise ValueError("Unknown columns")
        for v in src:
            if None in v or None in v.values():
                raise ValueError("Extra or missing cells")
            k=tuple(v[col] for col in KEYS)
            trace=v["record"].strip()
            if k not in known or k in tested or not trace or trace in ids:
                raise ValueError(f"Run or record ID invalid {k}")
            ids.add(trace)
            if v["status"]!="ok":
                raise ValueError(f"Hold, preserve the stopped run {trace}")
            vals=[float(v[col]) for col in FIELDS[7:]]
            if not all(math.isfinite(t) for t in vals):
                raise ValueError(f"Invalid readings {trace}")
            feeds=vals[:8]
            df,out,do,leak,dp,drift,*taps=vals[8:]
            if min(df,do,dp,leak,out)<=0:
                raise ValueError(f"Specify verified positive absolute bounds {trace}")
            targets=setpoints(k[2])
            if any(abs(q-u)+df>.03*u for q,u in zip(feeds,targets)):
                raise ValueError(f"Outside cell duty {trace}")
            # Matched triplets must admit at least one common feed for
            # every bin. This does not prove exact equality of true flow.
            lo,hi=overlap.get(k[:-1],([0.]*8,[math.inf]*8))
            lo=[max(a,x-df) for a,x in zip(lo,feeds)]
            hi=[min(a,x+df) for a,x in zip(hi,feeds)]
            if any(a>b for a,b in zip(lo,hi)):
                raise ValueError(f"Unmatched inlet profiles {trace}")
            overlap[k[:-1]]=lo,hi
            q=sum(feeds)
            if abs(q-out)>8*df+do+leak or 8*df+do+leak>.03*q or leak>.01*q:
                raise ValueError(f"Unresolved material balance {trace}")
            e=dp+abs(drift)
            if e>.5 or min(taps)<-e or max(taps)+e>=100:
                raise ValueError(f"Pressure limit or precision {trace}")
            row=dict(zip(KEYS,k),max_low=max(taps)-e,max_high=max(taps)+e,
                     first_drop="",theta_lower_micro="",theta_upper_micro="")
            if k[3]=="1":
                # Before x=1.175 there is no live takeoff in any panel.
                # Debit all possible bypass before that interval.
                drop=taps[0]-taps[2]
                if drop<=2*e:
                    raise ValueError(f"Drop not resolved {trace}")
                def estimate(sign):
                    limits=[v+sign*df for v in feeds]
                    a=primitive(1.175,limits)-primitive(.025,limits)
                    a+=sign*(leak/60000)*1.15
                    return a*11.8*1000/(.50*(drop-sign*2*e))
                row.update(first_drop=drop,theta_lower_micro=estimate(-1),
                           theta_upper_micro=estimate(1))
            tested[k]=row
    if set(tested)!=known:
        raise ValueError("Incomplete X500 series")
    return tested


def audit(source,target):
    before=hashlib.sha256(source.read_bytes()).hexdigest()
    rows=read(source)
    if before!=hashlib.sha256(source.read_bytes()).hexdigest():
        raise ValueError("Changed input")
    differences=[]
    with target.open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(next(iter(rows.values())))+
                         ["observed_tap_contrast_low_pa","source_sha256"],lineterminator="\n")
        w.writeheader()
        for k in runs():
            r=rows[k]
            delta=""
            if k[-1]=="P4":
                delta=min(rows[k[:-1]+(s,)]["max_low"] for s in PLANS[1:])-r["max_high"]
                if k[2:4]==("edge","1"):
                    differences.append(delta)
            w.writerow(dict(**r,observed_tap_contrast_low_pa=delta,source_sha256=before))
    assert len(differences)==6
    return min(differences)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(required=True,dest="action")
    sub.add_parser("blank").add_argument("path",type=Path)
    cmd=sub.add_parser("audit")
    cmd.add_argument("source",type=Path)
    cmd.add_argument("target",type=Path)
    a=p.parse_args()
    if a.action=="blank":
        blank(a.path)
    else:
        lower=audit(a.source,a.target)
        print("Smallest paired advantage in monitored taps at the edge challenge (Pa)",lower)
        if lower<=0:
            raise SystemExit("Hold. Position advantage unresolved.")
        print("Review matched feed, complete curves and intact penalty with the lab.")
