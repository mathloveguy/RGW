"""Replay the decision tests in a new directory. No network requests."""
from pathlib import Path
import csv
import math
import os
import subprocess
import sys
import argparse

HERE=Path(__file__).resolve().parent
TESTS={
 "core":"""
strip strip
strip half --half
lineup lineup
continuity continuous
flat tune flat
flat verify verifyflat --trial flat
label label
label label_fine --fine
banktest reversal reversal
""",
 "pitch":"""
lineup matched --matched
window_limit window_limit
window_limit window_refine --refine
pitch_r3 pitch_r3
pitch_r3 pitch_holdout --holdout
pitch_r3 pitch_finalist --finalist
""",
 "panel":"""
banktest other other
banktest margins margins
ablation ablation
swath swath
duct duct
""",
 "search":"""
compact tune compact
compact verify compactcheck --trial compact
compact patch compactpatch --trial compact
comb bank c_bank
comb compare c_compare
comb limits c_limits
comb patch c_patch
"""}


def compare(path):
    ref=HERE/"results"/path.name
    def read(p):
        with p.open(newline="") as f:
            return list(csv.reader(f))
    a,b=read(ref),read(path)
    if len(a)!=len(b) or not a or a[0]!=b[0]:
        raise ValueError(f"Unexpected shape {path}")
    for i,(c,d) in enumerate(zip(a,b,strict=True)):
        for j,(u,v) in enumerate(zip(c,d,strict=True)):
            if u==v:
                continue
            try:
                ok=math.isclose(float(u),float(v),rel_tol=1.e-6,abs_tol=1.e-7)
            except ValueError:
                ok=False
            if not ok:
                raise ValueError(f"{path.name} row {i+1}, field {a[0][j]}: {u} -> {v}")
    print(path.name,len(a)-1,"rows matched",flush=True)


def run(group,out):
    out.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",VECLIB_MAXIMUM_THREADS="1",
             MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
    outputs={v.stem for v in (HERE/"results").glob("*.csv")}
    for line in TESTS[group].strip().splitlines():
        name,*args=line.split()
        idx=int(name in {"banktest","flat","compact","comb"})
        file=args[idx]
        assert file in outputs
        args[idx]=str(out/(file+".csv"))
        if "--trial" in args:
            args[-1]=str(out/(args[-1]+".csv"))
        with (out/(file+".log")).open("w") as log:
            subprocess.run([sys.executable,HERE/(name+".py"),*args],
                           cwd=HERE,env=env,stdout=log,check=True)
        compare(out/(file+".csv"))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("group",choices=list(TESTS))
    p.add_argument("out",type=Path)
    args=p.parse_args()
    run(args.group,args.out.resolve())
