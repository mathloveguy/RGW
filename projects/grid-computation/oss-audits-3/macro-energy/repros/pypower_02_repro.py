#!/usr/bin/env python3
"""Reproducer for pypower_02: scale_load crashes on single-element load vector without load_zone."""
import sys
import numpy as np
from pypower.api import case9, loadcase
from pypower.idx_bus import PD, QD
from pypower.scale_load import scale_load

ppc = loadcase(case9())
try:
    bus_out, _ = scale_load(np.array([1.5]), ppc["bus"])
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc}")
    sys.exit(1)
print(f"Scaled total Pd={bus_out[:, PD].sum()} (expected {1.5 * ppc['bus'][:, PD].sum()})")
if not (np.allclose(bus_out[:, PD], 1.5 * ppc["bus"][:, PD]) and np.allclose(bus_out[:, QD], 1.5 * ppc["bus"][:, QD])):
    sys.exit(1)
print("PASS")
