"""Independent check of SEASONS.md, written by a separate AI session on 24 December 2026.

It does not import seasons.py, settlement.py or demand.py. It reads the pinned
hourly input (seasons_hourly.csv), rebuilds every month with its own linear and
mixed-integer programs and its own 16:00 rolling controller, and compares the
results with seasons.csv. It then prints three things seasons.py does not:
the sensitivity with the tariff's network and connection rates charged on the
same peak, the December-February shares, and the single unbroken 18-month run.

Needs NumPy and SciPy (HiGHS). One core, about one minute.
    python3 -B seasons_check.py
"""
import csv, os, sys
import numpy as np, scipy.sparse as sp
from scipy.optimize import milp, LinearConstraint, Bounds

HERE = os.path.dirname(os.path.abspath(__file__))
c = {}
for row in csv.DictReader(l for l in open(os.path.join(HERE, "seasons_hourly.csv"), encoding="utf-8") if not l.startswith("#")):
    c[row["date"], int(row["he"])] = (int(row["da_cents"]) / 100, int(row["lfda_cents"]) / 100)
r=0.999; eta=np.sqrt(.95); B=0.4
GA=dict(zip([f'2025-{m:02d}' for m in range(6,13)]+[f'2026-{m:02d}' for m in range(1,12)],
 [59.72,14.38,30.10,61.85,48.85,18.16,-2.92,-40.62,-32.81,72.70,99.10,99.51,84.13,39.83,44.35,64.77,64.55,55.08]))
M=list(GA)
rate=lambda m:6.5553 if m<'2026-06' else 7.6543
def data(m):
    k=sorted(x for x in c if x[0][:7]==m); v=np.array([c[x] for x in k]); return v[:,0],v.sum(1)
def solve(price,stock=0.0,cap=0.8,peak_rate=None):
    # variables: c,d,s,(peak); e = .4+(c-d)/2.5
    n=len(price); I=sp.eye(n,format='csr'); Z=sp.csr_matrix((n,n))
    D=sp.eye(n)-r*sp.eye(n,k=-1)
    Aeq=sp.hstack([-eta*I,I/eta,D]).tocsr()
    beq=np.zeros(n); beq[0]=r*stock
    E=sp.hstack([I/2.5,-I/2.5,Z]).tocsr()
    lo=np.zeros(3*n); hi=np.r_[np.ones(2*n),np.full(n,8.0)]; hi[-1]=0
    cost=np.r_[price/2.5,-price/2.5,np.zeros(n)]
    A=E; lb=np.full(n,-B); ub=np.full(n,cap-B)
    if peak_rate is not None:
        Aeq=sp.hstack([Aeq,sp.csr_matrix((n,1))]).tocsr()
        E=sp.hstack([E,sp.csr_matrix((n,1))]).tocsr()
        P=sp.hstack([E[:,:3*n],-np.ones((n,1))]).tocsr()
        cost=np.r_[cost,1000*peak_rate]; lo=np.r_[lo,B]; hi=np.r_[hi,0.8]
        cons=[LinearConstraint(Aeq,beq,beq),LinearConstraint(E,lb,ub),LinearConstraint(P,-np.inf,-B)]
    else:
        cons=[LinearConstraint(Aeq,beq,beq),LinearConstraint(E,lb,ub)]
    bad=np.flatnonzero(price<=0); nv=len(cost); integ=np.zeros(nv)
    if len(bad):
        k=len(bad); cons=[LinearConstraint(sp.hstack([x.A,sp.csr_matrix((x.A.shape[0],k))]),x.lb,x.ub) for x in cons]
        pick=sp.csr_matrix((np.ones(k),(range(k),bad)),(k,n)); O=sp.csr_matrix((k,nv-n))
        cons.append(LinearConstraint(sp.hstack([pick,O,-sp.eye(k)]),-np.inf,0))
        cons.append(LinearConstraint(sp.hstack([sp.csr_matrix((k,n)),pick,sp.csr_matrix((k,nv-2*n)),sp.eye(k)]),-np.inf,1))
        cost=np.r_[cost,np.zeros(k)];lo=np.r_[lo,np.zeros(k)];hi=np.r_[hi,np.ones(k)];integ=np.r_[integ,np.ones(k)]
    res=milp(cost,constraints=cons,bounds=Bounds(lo,hi),integrality=integ,options={'mip_rel_gap':1e-9})
    assert res.success,res.message
    x=res.x; e=B+(x[:n]-x[n:2*n])/2.5
    assert np.max(np.minimum(x[:n],x[n:2*n]))<1e-6
    return e,x[2*n:3*n]
def roll(price,cap=0.8,nightly=False):
    n=len(price); price=np.maximum(price,0.01); out=np.empty(n); pos=0; st=0.0
    for end in range(24,n+1,24):
        stop=end if (nightly or end==n) else end-8
        e,s=solve(price[pos:end],st,cap)
        out[pos:stop]=e[:stop-pos]; st=s[stop-pos-1]; pos=stop
    return out
def run(rate,months,full=True):
    res={}; prev=None
    for m in M:
        da,o=data(m); R=rate(m); sig=da+60
        if m in months:
            net=lambda e:-((o+GA[m])@(e-B)+1000*R*(e.max()-B))
            x={}
            x['base']=B*o.sum()
            x['best']=o@(B-solve(o)[0])
            e=roll(da); x['roll']=o@(B-e); x['eo']=net(e); d=e-B; x['be']=np.maximum(d,0).sum()/np.maximum(-d,0).sum()
            x['night']=o@(B-roll(da,nightly=True))
            he=solve(o+GA[m],peak_rate=R)[0]; x['hind']=net(he); x['hkw']=1000*he.max()
            for cap in (450,500,600,700,800): x[cap]=net(roll(sig,cap/1000))
            if prev is not None:
                cap=solve(prev+60,peak_rate=R)[0].max(); x['cap']=1000*cap; x['carried']=net(roll(sig,cap))
            res[m]=x
        prev=da
    return res

def main():
    ok = True
    def check(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + name + (": " + detail if detail else ""))
    res = run(rate, M)
    rows = {x["month"]: x for x in csv.DictReader(open(os.path.join(HERE, "seasons.csv"), encoding="utf-8"))}
    keys = [("base", "base_cad"), ("roll", "roll_saved"), ("best", "best_saved"), ("eo", "energy_only_net"),
            ("hind", "hindsight_net"), ("hkw", "hindsight_kw"), ("cap", "carried_cap_kw"), ("carried", "carried_net")]
    keys += [(k, f"cap{k}_net") for k in (450, 500, 600, 700, 800)]
    worst = 0.0
    for m, x in res.items():
        for k, col in keys:
            if k in x and rows[m][col]:
                worst = max(worst, abs(x[k] - float(rows[m][col])))
    check("every monthly figure matches seasons.csv", worst < 0.01, f"largest difference {worst:.4f}")
    T = lambda R, k, ms=M: sum(R[m][k] for m in ms if k in R[m])
    share = 100 * T(res, "roll") / T(res, "best")
    check("pooled rolling share is 99.70%", abs(share - 99.70) < 0.005, f"{share:.4f}%")
    check("energy-only net is 31,380 and loses in 7 months",
          round(T(res, "eo")) == 31380 and sum(res[m]["eo"] < 0 for m in M) == 7)
    kept = 100 * T(res, "carried") / T(res, "hind", M[1:])
    check("carried limit keeps 88.5% over 17 months and loses in March 2026",
          abs(kept - 88.5) < 0.05 and res["2026-03"]["carried"] < 0, f"{kept:.2f}%, March {res['2026-03']['carried']:.2f}")
    check("500 and 600 kW never lose with the distribution charge alone",
          min(res[m][500] for m in M) > 0 and min(res[m][600] for m in M) > 0)

    print("\nNetwork (4.5787) and connection (2.5918) rates added to the same peak, CAD:")
    net_rate = 4.5787 + 2.5918
    comb = run(lambda m: rate(m) + net_rate, M)
    for k in (450, 500, 600, "eo", "carried", "hind"):
        v = [(m, comb[m][k]) for m in M if k in comb[m]]
        lost = [m for m, x in v if x < 0]
        print(f"  {str(k):>8}: total {sum(x for _, x in v):>8.0f}, losing months {len(lost):>2}, worst {min(x for _, x in v):>7.0f}  {' '.join(lost)}")
    check("with those rates a constant 500 kW limit loses in four months",
          sum(comb[m][500] < 0 for m in M) == 4)

    pct = lambda ms: 100 * sum(res[m]["roll"] for m in ms) / sum(res[m]["base"] for m in ms)
    w = ["2025-12", "2026-01", "2026-02"]
    print(f"\nRolling saving as a share of direct heating: December-February {pct(w):.2f}%, other 15 months {pct([m for m in M if m not in w]):.2f}%")
    da = np.concatenate([data(m)[0] for m in M]); o = np.concatenate([data(m)[1] for m in M])
    one = 100 * (o @ (B - roll(da))) / (o @ (B - solve(o)[0]))
    print(f"One unbroken 18-month run keeps {one:.3f}% of perfect foresight")
    check("unbroken run is 99.69%", abs(one - 99.69) < 0.005)
    print("\nALL PASS" if ok else "\nSOME CHECKS FAILED")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
