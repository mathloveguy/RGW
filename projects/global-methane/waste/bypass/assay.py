"""Acceptance checks for a *clean air only* differential-spacing experiment.

Each 120 mm specimen pair is tested at 100 and 200 mm center distances.
150 mm measurements remain sealed until end predictions are frozen.
This screen cannot qualify a full strip. All pressures are differential.
"""
from dataclasses import dataclass
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

PITCHES=(100,200,150)
FLUXES=(.0625,.125,.25,.375,.4)    # L/s per m of width
WIDTH=.12                       # m
RATE_ERROR=.04                  # maximum offset from target on either side
HEAD=100.                       # Pa, engineering stop for this comparison
Q3=1000*(1.05e-8*math.sqrt(3)-3.81e-9)/1.48e-5
KEYS="lot state direction flux_l_s_m spacing_mm".split()
VALUES=("in_l_min out_l_min meter_bound_l_min leak_bound_l_min dp_pa "
        "dp_bound_pa zero_shift_pa first_flow_pa onset_bound_pa").split()
FIELDS=KEYS+["bracket"]+VALUES


def plan(stations):
    for lot in (1,2,3):
        for state in ("dry","drained"):
            for direction in ("forward","reverse"):
                for u in FLUXES:
                    for s in stations:
                        yield (lot,state,direction,u,s)


def blank(path,stations):
    with path.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(FIELDS)
        for key in plan(stations):
            for side in ("below","above"):
                w.writerow([*key,side,*([""]*len(VALUES))])


def limits(u,medium):
    # 2 isolated aperture transitions plus a continuous branch for the
    # offcut alone. Ignore parallel fabric conductance for the qualification.
    if medium not in ("reference","weak"):
        raise ValueError("Missing prior medium selection")
    area,lining,retain=(100.,4.,1.) if medium=="reference" else (50.,8.,.5)
    q=u/retain
    i=(3*q/Q3 if q<=Q3 else ((q*.001*1.48e-5+3.81e-9)/1.05e-8)**2)
    return 2*(u*lining+.6e6*(u/area)**2),11.8*i


@dataclass(frozen=True)
class Reading:
    dp: float
    err: float
    onset: float

    @property
    def lo(self):
        return self.dp-self.err

    @property
    def hi(self):
        return self.dp+self.err


def parse(row):
    if list(row)!=FIELDS or None in row.values():
        raise ValueError("Expected all columns")
    key=(int(row["lot"]),row["state"],row["direction"],
         float(row["flux_l_s_m"]),int(row["spacing_mm"]))
    u=key[3]
    vals=[float(row[k]) for k in VALUES]
    if not all(math.isfinite(a) for a in vals):
        raise ValueError("Non-finite data")
    qi,qo,dq,leak,p,dp,drift,onset,d0=vals
    if min(qi,qo,dq,p,dp,d0)<=0 or min(leak,onset)<0:
        raise ValueError(f"{key} Invalid value or missing metrology bound")
    rate=u*WIDTH*60
    side=row["bracket"]
    lo,hi=min(qi,qo)-dq-leak,max(qi,qo)+dq+leak
    if (side not in ("above","below") or lo<rate*(1-RATE_ERROR)-1.e-9
            or hi>rate*(1+RATE_ERROR)+1.e-9 or abs(qi-qo)>2*dq+leak+1.e-9
            or (side=="above" and lo<rate) or (side=="below" and hi>rate)
            or leak>.01*rate):
        raise ValueError(f"{key} Flow or leak check failed")
    d=dp+abs(drift)
    if p+d>HEAD or p<=d or onset+d0>p+d:
        raise ValueError(f"{key} Pressure or breakthrough check failed")
    return key+(side,),Reading(p,d,onset+d0)


def read(path,stations):
    rows={}
    with path.open(newline="",encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key,m=parse(row)
            if key in rows:
                raise ValueError(f"{key} Duplicate row")
            rows[key]=m
    if set(rows)!={k+(s,) for k in plan(stations) for s in ("below","above")}:
        raise ValueError("Incomplete or unexpected bench conditions")
    # Bound the pressure at an identical flow without interpolating its
    # nonlinear dependence on flow. Require monotonicity on this branch.
    bounds={}
    for key in plan(stations):
        a,b=rows[key+("below",)],rows[key+("above",)]
        if a.dp>b.dp:
            raise ValueError(f"{key} Non-monotone pressure response")
        bounds[key]=Reading(.5*(a.lo+b.hi),.5*(b.hi-a.lo),max(a.onset,b.onset))
        # A response which cannot resolve target ordering cannot pass.
        lot,state,direction,q,s=key
        z=FLUXES.index(q)
        if z>0 and bounds[(lot,state,direction,FLUXES[z-1],s)].hi>=bounds[key].lo:
            raise ValueError(f"{key} Cross-rate monotonicity is unresolved")
    return bounds


def predict(a,b,pitch=.15):
    t=(pitch-.10)/.10
    lo=(1-t)*(a.lo if t<=1 else a.hi)+t*b.lo
    hi=(1-t)*(a.hi if t<=1 else a.lo)+t*b.hi
    return lo,hi


def forecast(rows,medium):
    lines=[]
    for *keys,_ in plan([100]):
        key=tuple(keys)
        a,b=[rows[key+(i,)] for i in (100,200)]
        # Slopes in Pa/m. A fixed effective width cancels on both ends.
        entrylo,entryhi=2*a.lo-b.hi,2*a.hi-b.lo
        ylo,yhi=10*(b.lo-a.hi),10*(b.hi-a.lo)
        budget_x,budget_y=limits(key[-1],medium)
        p0,p1=predict(a,b)
        p2,p3=predict(a,b,.475)
        reason=[]
        if min(entrylo,ylo)<=0:
            reason.append("unresolved")
        if max(a.onset,b.onset)>budget_x:
            reason.append("breakthrough")
        if entryhi>budget_x:
            reason.append("junction")
        if yhi>budget_y:
            reason.append("sheet")
        lines.append(dict(zip(KEYS[:-1],key),entry_low=entrylo,entry_high=entryhi,
                          slope_low=ylo,slope_high=yhi,entry_limit=budget_x,
                          slope_limit=budget_y,blind_low=p0,blind_high=p1,
                          forecast475_low=p2,forecast475_high=p3,holds=reason))
    return lines


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(observed,path,medium):
    lines=forecast(read(observed,PITCHES[:2]),medium)
    record=dict(version=1,medium=medium,source=digest(observed),forecast=lines)
    with path.open("x") as f:
        json.dump(record,f,indent=2,allow_nan=False)
        f.write("\n")
    return sum(bool(r["holds"]) for r in lines)


def reveal(observed,path,blind,report,full=None):
    record=json.loads(path.read_text())
    medium=record["medium"]
    lines=forecast(read(observed,PITCHES[:2]),medium)
    if record!=dict(version=1,medium=medium,source=digest(observed),forecast=lines):
        raise ValueError("Changed model, data or forecast")
    middle=read(blind,PITCHES[2:])
    service=read(full,[475]) if full else None
    failed=0
    with report.open("x",newline="") as out:
        for i,row in enumerate(lines):
            k=tuple(row[s] for s in KEYS[:-1])
            m=middle[k+(150,)]
            if m.hi<row["blind_low"] or m.lo>row["blind_high"]:
                row["holds"].append("spacing")
            if m.onset>row["entry_limit"]:
                row["holds"].append("blind_onset")
            if m.hi>row["entry_limit"]+.15*row["slope_limit"]:
                row["holds"].append("blind_head")
            # Conservative: a systematic drift bounded only by a wide
            # sensor interval should not rescue an uninformative coupon.
            if m.hi-m.lo>.10*(row["entry_limit"]+.15*row["slope_limit"]):
                row["holds"].append("precision")
            if service is not None:
                far=service[k+(475,)]
                threshold=row["entry_limit"]+.475*row["slope_limit"]
                if far.hi<row["forecast475_low"] or far.lo>row["forecast475_high"]:
                    row["holds"].append("extrapolation")
                if far.onset>row["entry_limit"] or far.hi>threshold:
                    row["holds"].append("pitch_head")
                if far.hi-far.lo>.1*threshold:
                    row["holds"].append("pitch_precision")
                if far.lo<=m.hi:
                    row["holds"].append("pitch_order")
                row.update(pitch_pa=far.dp,pitch_bound=far.err)
            failed+=bool(row["holds"])
            row["holds"]=" ".join(row["holds"])
            row.update(blind_pa=m.dp,blind_bound=m.err)
            if not i:
                writer=csv.DictWriter(out,fieldnames=list(row),lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
    return failed


if __name__=="__main__":
    p=argparse.ArgumentParser()
    cmd=p.add_subparsers(dest="action",required=True)
    form=cmd.add_parser("blank")
    form.add_argument("directory",type=Path)
    lock=cmd.add_parser("freeze")
    lock.add_argument("medium",choices=("reference","weak"))
    test=cmd.add_parser("reveal")
    for c in (lock,test):
        c.add_argument("ends",type=Path)
        c.add_argument("forecast",type=Path)
    test.add_argument("blind",type=Path)
    test.add_argument("report",type=Path)
    test.add_argument("--full",type=Path)
    args=p.parse_args()
    if args.action=="blank":
        args.directory.mkdir(exist_ok=True,parents=True)
        blank(args.directory/"ends.csv",PITCHES[:2])
        blank(args.directory/"blind.csv",PITCHES[2:])
        blank(args.directory/"pitch.csv",[475])
    elif args.action=="freeze":
        n=freeze(args.ends,args.forecast,args.medium)
        print("Hold conditions before reveal",n)
        print("Archive this digest separately",digest(args.forecast))
    else:
        n=reveal(args.ends,args.forecast,args.blind,args.report,args.full)
        print(f"HOLD in {n} cells" if n else
              "Review a full-size clean-air trial only" if args.full else
              "Middle pitch only. A blind 475 mm run remains required.")
        if n:
            raise SystemExit(1)
