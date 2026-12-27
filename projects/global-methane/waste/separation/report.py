"""Compare measured-width and full-width mechanics. Keep invalid poses visible."""
import csv
import sys
from pathlib import Path
import numpy as np
from challenge import cases,PANELS


def read(root,name,keys,count):
    with (root/(name+".csv")).open() as f:
        raw=list(csv.DictReader(f))
    index={tuple(r[x] for x in keys.split()):r for r in raw}
    if len(index)!=count or len(raw)!=count:
        raise ValueError(f"{name} is incomplete or duplicated")
    return index


def save(root,name,rows):
    with (root/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:x if isinstance(x,(int,str)) else f"{x:.7g}" for k,x in row.items()})


def main(root):
    a=read(root,"challenge","case panel",680)
    direct=read(root,"alignment","offset k panel",160)
    continued=read(root,"ramp","offset k panel",40)
    med=read(root,"medium","case panel",25)
    fine=read(root,"fine","offset k panel",5)
    angles={c.name:c.angle for c in cases()}
    for ds in (a,med):
        for (name,p),row in ds.items():
            assert row["status"] in ("ok","edge")
            row["jaw_mm"]=float(row["root_mm"])-np.cos(np.deg2rad(angles[name]))
    assert all(direct[(offset,k,p)]["status"]=="ok" or k=="300.0"
               for offset,k,p in direct)
    assert all(r["status"]=="ok" for r in continued.values())
    for k,v in continued.items():
        w=direct[k]
        if w["status"]=="ok":
            for term in ("travel","gap72","peak2"):
                np.testing.assert_allclose(float(v[term]),float(w[term]),atol=.0001,rtol=.00001)
    by_pose=direct|continued
    results=[]
    for p in PANELS:
        # Primary comparison excludes the eight hand-picked challenges.
        items=[a[(c,p)] for c in angles if c.startswith("H")]
        ok=[r for r in items if r["status"]=="ok"]
        def q(field,pct):
            return np.percentile([float(r[field]) for r in ok],pct)
        # 0.7 mm is only a proxy for an unwiped patch. Any bead accumulated
        # at the jaw can be higher, and the entire kinematics need checking.
        results.append(dict(panel=p,ok=len(ok),reversals=len(items)-len(ok),
                   below_07=sum(r["jaw_mm"]<=.7 for r in ok),
                   gap50_um=q("gap_um",50),gap90_um=q("gap_um",90),
                   missed90=q("missed",90),min_jaw=q("jaw_mm",0),
                   peak2_90=q("peak2",90),min_angle=q("min_deg",0),
                   max_strain=q("strain",100)))
    save(root,"summary",results)
    tilt=read(root,"angle","case panel",408)
    rotated=[]
    for p in ("P6","R6","P8"):
        runs=[tilt[(k,p)] for k in angles if k.startswith("H")]
        valid=[r for r in runs if r["status"]=="ok"]
        def percentile(k,pct):
            return np.percentile([float(r[k]) for r in valid],pct)
        rotated.append(dict(panel=p,ok=len(valid),invalid=len(runs)-len(valid),
                     gap90_um=percentile("gap_um",90),gap72_90=percentile("gap72",90),
                     maxgap=percentile("gap_um",100),missed90=percentile("missed",90),
                     peak2_90=percentile("peak2",90),jaw_min=percentile("jaw_mm",0),
                     min_angle=percentile("min_deg",0),max_strain=percentile("strain",100)))
    save(root,"rotated",rotated)
    phases=[]
    for p in PANELS:
        for k in ("0.3","3.0","30.0","300.0"):
            items=[by_pose[(str(x),k,p)] for x in range(0,16,2)]
            def col(key):
                return [float(r[key]) for r in items]
            phases.append(dict(panel=p,k=k,gap72_min=min(col("gap72")),
                    gap72_mean=np.mean(col("gap72")),gap72_max=max(col("gap72")),
                    missed72_mean=np.mean(col("missed72")),peak2_max=max(col("peak2")),
                    clearance_min=min(col("jaw_mm"))))
    save(root,"phase",phases)
    changes=[]
    for (c,p),r in med.items():
        z=a[(c,p)]
        changes.append(dict(panel=p,case=c,fast=z["status"],medium=r["status"],
                       gap_fast=z["gap_um"],gap_med=r["gap_um"],
                       gap_fine=fine[("0","3.0",p)]["gap_um"] if c=="wave" else "",
                       jaw_fast=z["jaw_mm"],jaw_med=r["jaw_mm"]))
    save(root,"refinement",changes)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path("results"))
