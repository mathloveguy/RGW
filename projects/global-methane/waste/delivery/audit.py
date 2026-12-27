"""Frozen low-vs-high water experiment. The unit of reporting is a recording.

Use an OSF file for the complete calibration at each anchor and remove the
entire anchor flow from evaluation, including all other repetitions. This
is an exploratory evaluation, not a randomized or independent field trial.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import numpy as np
from fetch import valid

BENCHES = ("micro","macro")
ANCHORS = {"micro":("225a.txt","2425a.txt"),"macro":("M200A.txt","M2400A.txt")}
FEATURES = ["Vx","Vy","Vz","Dx","Dy","Dz","Sx","Sy","Sz","total"]
NO_DATA, LOW, MIXED, HIGH = 1,2,3,4
ROOT = Path(__file__).resolve().parent


def nominal(name):
    if not re.fullmatch(r"M?\d+(?:-\d+)?[a-zA-Z]\.txt",name):
        raise ValueError("Unexpected series name "+name)
    return float(re.search(r"\d+(?:-\d+)?",name).group().replace("-","."))


def experiment_set(bench,q):
    if q in [nominal(n) for n in ANCHORS[bench]]:
        return "anchor"
    if 0 < q <= 400:
        return "low"
    if q < 1600:
        return "between"
    if q <= 3200:
        return "high"
    return "above"


def records(folder, exe, cache, require_all=True,history=False):
    cache.mkdir(exist_ok=True,parents=True)
    with (ROOT/"series.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows)!=382 or len(set(r["sha256"] for r in rows))!=375:
        raise ValueError("Expected 382 OSF entries with 375 distinct digests")
    seen = set()
    binary = hashlib.sha256(exe.read_bytes()).hexdigest()[:16]+('history' if history else '')
    for r in rows:
        bench,name = r["bench"],r["name"]
        q = nominal(name)
        f = folder/bench/name
        if not valid(f,r["bytes"],r["sha256"]):
            if require_all:
                raise ValueError(f"Missing or altered series {f}")
            continue
        with f.open("rb") as src:
            h = src.readline().decode("utf-8-sig",errors="replace").strip()
        m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*[Ll]/[hH]",h)
        record = dict(bench=bench,name=name,lph=q,header=h,band=experiment_set(bench,q))
        if not m or float(m[1])!=q:
            yield dict(**record,reason="header"), None
            continue
        if r["sha256"] in seen:
            yield dict(**record,reason="duplicate"), None
            continue
        seen.add(r["sha256"])
        file = cache/(binary+r["sha256"]+".npy")
        if file.exists():
            a = np.load(file,allow_pickle=False)
        else:
            ret = subprocess.run([str(exe),str(f)]+(['history'] if history else []),stdout=subprocess.PIPE)
            if ret.returncode not in (0,3,4,5,6):
                raise RuntimeError(f"Unexpected replay failure {ret.returncode}")
            if ret.returncode:
                yield dict(**record,reason="parse"+str(ret.returncode)), None
                continue
            a = np.loadtxt(io.BytesIO(ret.stdout),delimiter=",",ndmin=2)
            np.save(file,a)
        if a.shape[1]!=(25 if history else 11) or not np.isfinite(a).all():
            raise ValueError("Corrupt feature cache")
        yield dict(**record,reason=""), a


def profile(anchor,baseline=False):
    # A rising signal is required. Use median separation in log units
    # relative to robust variation within the two calibration series.
    low, high = [np.log1p(a[a[:,0]==1,1:]) for a in anchor]
    if min(len(low),len(high))<30:
        return None
    lo,hi = [np.median(a,axis=0) for a in (low,high)]
    scale = np.maximum(.1,np.median(abs(low-lo),axis=0)+np.median(abs(high-hi),axis=0))
    i = 9 if baseline else int(np.argmax((hi-lo)/scale))
    if hi[i]<=lo[i]:
        return None
    if not baseline and (hi[i]-lo[i] < .30 or (hi[i]-lo[i])/scale[i] < 1.):
        return None
    mid=(lo[i]+hi[i])/2
    band=(hi[i]-lo[i])/6 if not baseline else 0.
    return int(i),float(np.expm1(mid-band)),float(np.expm1(mid+band))


def votes(a,cal):
    m = len(a)//3
    if cal is None:
        return np.full(m,NO_DATA)
    i,lo,hi=cal
    z=a[:m*3].reshape(m,3,-1)
    valid = (z[:,:,0]==1).all(axis=1)
    v = z[:,:,i+1]
    low = ((v<=lo).sum(axis=1)>=2)
    high = (((v>=hi)&(v>lo)).sum(axis=1)>=2)
    return np.select([~valid,low,high],[NO_DATA,LOW,HIGH],MIXED)


def save(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def analyze(data, out):
    lookup={r["name"]:a for r,a in data}
    cal={}
    for bench in BENCHES:
        anchors=[lookup[name] for name in ANCHORS[bench]]
        if any(a is None for a in anchors):
            raise ValueError("Unusable reference series")
        cal[bench]=profile(anchors)
        cal[bench+"_total"]=profile(anchors,True)
    tables,detail=[],[]
    for bench in BENCHES:
        subset=[(r,a) for r,a in data if r["bench"]==bench and a is not None]
        for model in ("local","total","transfer"):
            key = {"local":bench,"total":bench+"_total",
                   "transfer":BENCHES[1-BENCHES.index(bench)]}[model]
            for band in ("low","between","high","above"):
                points=[]
                for r,a in subset:
                    if r["band"]!=band:
                        continue
                    y=votes(a,cal[key])
                    rate=[np.mean(y==v) for v in (LOW,MIXED,HIGH,NO_DATA)]
                    points.append([r["lph"],*rate])
                    detail.append(dict(bench=bench,name=r["name"],method=model,band=band,
                        windows=len(y),low=int(sum(y==LOW)),mixed=int(sum(y==MIXED)),
                        high=int(sum(y==HIGH)),invalid=int(sum(y==NO_DATA))))
                if not points:
                    continue
                p=np.array(points)
                # Equal weight per flow setting, equal per recording within a setting.
                rates=np.unique(p[:,0])
                agg=np.array([p[p[:,0]==q,1:].mean(axis=0) for q in rates])
                lo,unk,hi,bad=agg.mean(axis=0)
                target={"low":0,"high":2}.get(band)
                worst="" if target is None else round(min(agg[:,target]),5)
                tables.append(dict(bench=bench,method=model,band=band,settings=len(rates),
                    records=len(points),low=round(lo,5),mixed=round(unk,5),high=round(hi,5),
                    invalid=round(bad,5),worst_setting_correct=worst))
    out.mkdir(parents=True,exist_ok=True)
    save(out/"rates.csv",tables)
    save(out/"exceptions.csv",[r for r,a in data if a is None] or
         [dict(bench="",name="",lph="",header="",band="",reason="none")])
    (out/"anchors.json").write_text(json.dumps(cal,indent=2,sort_keys=True)+"\n")
    return detail


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("exe",type=Path)
    p.add_argument("cache",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--inventory",action="store_true")
    a=p.parse_args()
    data=list(records(a.folder,a.exe.resolve(),a.cache,not a.inventory))
    print("available, excluded",len(data),sum(x is None for _,x in data))
    if a.inventory:
        for r,x in data:
            if x is None:
                print(r["name"],r["header"],r["reason"])
    else:
        detail=analyze(data,a.out)
        save(a.cache/"window_counts.csv",detail)
