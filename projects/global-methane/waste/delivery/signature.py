"""Exploratory multi-rate calibration, holding out every repetition of a rate."""
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from audit import BENCHES, records, save


def weights(items):
    """Equal weight per rate, then per recording, then per valid frame."""
    groups=defaultdict(list)
    for q,a in items:
        if len(a):
            groups[q].append(a)
    if not groups:
        raise ValueError("No training frames")
    means=[]
    seconds=[]
    for runs in groups.values():
        means.append(np.mean([a.mean(axis=0) for a in runs],axis=0))
        seconds.append(np.mean([a.T @ a/len(a) for a in runs],axis=0))
    mean=np.mean(means,axis=0)
    return mean,np.mean(seconds,axis=0)-np.outer(mean,mean)


def calibrate(items):
    lo,S0=weights([(q,a) for q,a in items if q<=400])
    hi,S1=weights([(q,a) for q,a in items if 1600<=q<=3200])
    S=(S0+S1)/2
    cov=.75*S+.25*np.diag(np.maximum(np.diag(S),1.e-6))
    slope=np.linalg.solve(cov,hi-lo)
    return slope,-slope @ ((hi+lo)/2)


def prepare(data):
    return [(r["bench"],r["name"],r["lph"],a[a[:,0]==1,1:],len(a))
            for r,a in data if a is not None and (r["lph"]<=400 or 1600<=r["lph"]<=3200)]


def scalar(data):
    # Same 300 samples, same validity, same training and hold-out rows.
    # Remove each axis mean per 100 samples and take pooled RMS.
    rows=[]
    for r,a in data:
        if a is None:
            continue
        m=len(a)//3
        z=a[:3*m].reshape(m,3,-1)
        energy=z[:,:,10].mean(axis=1)
        rms=np.log1p(np.sqrt(energy))
        rows.append((r,np.column_stack([(z[:,:,0]==1).all(axis=1),rms])))
    return prepare(rows)


def score(items, cross):
    rows=[]
    for bench in BENCHES:
        rig=BENCHES[1-BENCHES.index(bench)] if cross else bench
        for q in sorted({x[2] for x in items if x[0]==bench}):
            train=[(level,w) for b,_,level,w,_ in items if b==rig and (level!=q or cross)]
            slope,bias=calibrate(train)
            test=[(w,n) for b,_,level,w,n in items if b==bench and level==q]
            outcome=[]
            for w,n in test:
                k=np.sum(w @ slope + bias > 0)
                outcome.append([k/n,(len(w)-k)/n,(n-len(w))/n])
            high,low,bad=np.mean(outcome,axis=0)
            rows.append(dict(bench=bench,test="other" if cross else "held rate",lph=q,
                      records=len(test),expected="low" if q<=400 else "high",
                      high=round(high,6),low=round(low,6),invalid=round(bad,6)))
    return rows


def main(root,exe,cache,out):
    out.mkdir(exist_ok=True,parents=True)
    data=list(records(root,exe,cache,history=True))
    items=prepare(data)
    rows=score(items,False)+score(items,True)
    save(out/"held.csv",rows)
    baseline=scalar(records(root,exe,cache))
    for (a,b,q,w,n),(c,d,t,x,m) in zip(items,baseline,strict=True):
        assert (a,b,q,len(w),n)==(c,d,t,len(x),m)
    save(out/"rms.csv",score(baseline,False)+score(baseline,True))
    for b in BENCHES:
        for run in ("held rate","other"):
            for kind in ["low","high"]:
                selection=[r for r in rows if (r["bench"],r["test"],r["expected"])==(b,run,kind)]
                acc=[r[kind] for r in selection]
                print(b,run,kind,len(acc),sum(r["records"] for r in selection),
                      round(np.mean(acc),4),min(acc))
    # Training-only profiles for byte-level replay tests. Never deployed.
    for b in BENCHES:
        train=[(q,w) for rig,_,q,w,_ in items if rig==b]
        slope,bias=calibrate(train)
        np.savetxt(cache/(b+".weights"),np.r_[bias,slope])


if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
