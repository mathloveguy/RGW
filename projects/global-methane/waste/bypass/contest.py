"""Compare clean-air layouts under a single closed outlet or severed path."""
from pathlib import Path
import csv
from time import perf_counter
import sys
import numpy as np
from flow import Layout, Physics, Damage, solve, WET

FEED = 3.05
LIMIT = 100.
SOAK = Physics(area=50.,lining=8.,retain=.5)
CASES = {"reference":Physics(),"weak transfer":SOAK,
         "weak fabric":Physics(theta=WET*.5,area=50.,lining=8.,retain=.5)}


def candidates():
    for n in range(4,19):
        yield Layout(n)
        yield Layout(n,"dual")
        if n%2==0:
            yield Layout(n,"arc")
            yield Layout(n,"offset")
        yield Layout(n,"bar",.5)
        yield Layout(n,"bar",1.)
        yield Layout(n,"loop",.5)
        if 6<=n<=13:
            for w in (.2,.3,.4,.5,.6,.8,1.):
                yield Layout(n,"web",1.,w)
                yield Layout(n,"web",.5,w)
                for station in (.4,.5,.6):
                    yield Layout(n,"tail",station,w)
                yield Layout(n,"spaced",1.,w)


def layout_id(g):
    name = f"{g.n:02d}-{g.mode}"
    if g.mode in ("bar","web","loop","tail"):
        name += f"-{round(100*g.station)}"
    if g.webs():
        name+=f"-w{round(100*g.band)}"
    return name


def report(plan, phy, M=30, full=False):
    # Every axial link, or a pilot grid of extreme and interior locations.
    # Mirror reduction is valid for the reported symmetric layouts.
    lanes=range((plan.n+1)//2) if full else [0]
    at=[-1.]+[(j+.5)/M for j in range(M)] if full else [
        -1.,.01,.15,.335,.405,.505,.605,.67,.81,.97]
    base=solve(plan,FEED,phy=phy,M=M)
    cases=[]
    for j in lanes:
        for t in at:
            res=solve(plan,FEED,Damage((j,),t),phy,M)
            cases.append((res.peak,j,t,res.max_gradient,res.qmax,abs(res.balance)))
    peak,lane,t,*_=max(cases)
    return dict(layout=layout_id(plan),**plan.materials(),base=base.peak,
                outlet=cases[0][0],worst=peak,lane=lane,at=t,
                count=len(cases),gradient=max(r[3] for r in cases),
                qmax=max(r[4] for r in cases),balance=max(r[5] for r in cases))


def run(out,full):
    ids=set()
    if out.exists():
        with out.open() as f:
            for row in csv.DictReader(f):
                if row["balance"] is None:
                    raise ValueError("Incomplete results file")
                ids.add((row["layout"],row["case"]))
    start=perf_counter()
    options=list(candidates())
    chosen = {"06-dual","08-arc","08-bar-100","08-bar-50","08-loop-50",
              "08-blind","10-blind","11-blind","12-blind","16-blind",
              "08-tail-50-w40","08-tail-50-w60","08-tail-50-w80",
              "08-web-100-w60","08-spaced-w40","09-tail-50-w60","10-tail-50-w40"}
    assert len(set(map(layout_id,options)))==len(options)
    assert not chosen-set(map(layout_id,options))
    done=0
    with out.open("a",newline="") as f:
        for key,physics in CASES.items():
            for g in options:
                tag=layout_id(g)
                if (tag,key) in ids or (full and tag not in chosen):
                    continue
                row = dict(case=key,**report(g,physics,60 if full else 30,full))
                if done==0:
                    writer=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                    if not f.tell():
                        writer.writeheader()
                writer.writerow({k:v if isinstance(v,(str,int)) else f"{v:.8g}"
                                 for k,v in row.items()})
                done+=1
                f.flush()
                if done%(1 if full else 100)==0:
                    print(done,key,tag,round(perf_counter()-start,1),flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),"--full" in sys.argv[2:])
