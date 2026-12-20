#!/usr/bin/env python3
"""Reproducer for pypower_03: opf_costfcn(return_hessian=True) slices qcost[ng+1:2*ng] and fails bool test on 2D qcost."""
import sys
import numpy as np
from pypower.api import case9, loadcase, opf_costfcn, opf_setup, ppoption
from pypower.ext2int import ext2int

ppc = loadcase(case9())
ng = ppc["gen"].shape[0]
qcost = ppc["gencost"].copy()
qcost[:, 4:] = [0.02, 3.0, 0.0]
qcost[0, 4:] = [0.05, 1.0, 0.0]
ppc["gencost"] = np.vstack([ppc["gencost"], qcost])

ppci = ext2int(ppc)
om = opf_setup(ppci, ppoption(OUT_ALL=0))
om.build_cost_params()
x0 = np.zeros(om.getN("var"))
try:
    _, _, d2f = opf_costfcn(x0, om, return_hessian=True)
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc} (and line 145 slices qcost[ng+1:2*ng] -> shape {ppci['gencost'][ng+1:2*ng].shape}, missing gen 0!)")
    sys.exit(1)
qg_diag = d2f.diagonal()[-ng:]
expected = 2.0 * ppci["gencost"][ng:, 4] * ppci["baseMVA"] ** 2
print(f"Qg Hessian diag={qg_diag.tolist()} (expected {expected.tolist()})")
if not np.allclose(qg_diag, expected):
    print("FAIL: Qg cost Hessian mismatch")
    sys.exit(1)
print("PASS")
