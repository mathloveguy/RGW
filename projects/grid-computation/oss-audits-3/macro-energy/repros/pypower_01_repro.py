#!/usr/bin/env python3
"""Reproducer for pypower_01: total_load and scale_load crash negating boolean sparse matrix on SciPy >= 1.13."""
import sys
import numpy as np
from pypower.api import case9, loadcase
from pypower.idx_gen import PMIN, PMAX, QMIN, QMAX
from pypower.scale_load import scale_load
from pypower.total_load import total_load

ppc = loadcase(case9())
ppc["gen"][1, [PMIN, PMAX, QMIN, QMAX]] = [-50.0, 0.0, -10.0, 0.0]
try:
    pd_tot, qd_tot = total_load(ppc["bus"], ppc["gen"], load_zone="all")
    bus_s, gen_s = scale_load(
        np.array([400.0]),
        ppc["bus"],
        ppc["gen"],
        load_zone=np.ones(ppc["bus"].shape[0], int),
        opt={"scale": "QUANTITY"},
    )
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc}")
    sys.exit(1)
exp_p = ppc["bus"][:, 2].sum() + 50.0
exp_q = ppc["bus"][:, 3].sum() + 10.0
print(f"total_load -> Pd={pd_tot[0]}, Qd={qd_tot[0]} (expected {exp_p}, {exp_q}); scale_load QUANTITY -> ok (Pd={bus_s[:,2].sum():.2f}, disp={-gen_s[1,PMIN]:.2f})")
if not (np.isclose(pd_tot[0], exp_p) and np.isclose(qd_tot[0], exp_q)):
    sys.exit(1)
print("PASS")
