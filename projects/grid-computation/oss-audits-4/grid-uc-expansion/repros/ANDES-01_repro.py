"""Reproducer for ANDES-01: Line model uses gh/bh instead of gk/bk at the to-bus (a2/v2)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/andes")
sys.path.insert(0, str(REPO))

import andes  # noqa: E402

ss = andes.System(default_config=True)
ss.add("Bus", idx=1, name="B1", Vn=110.0, v0=1.0, a0=0.0)
ss.add("Bus", idx=2, name="B2", Vn=110.0, v0=1.0, a0=0.0)
ss.add("Slack", idx=1, bus=1, v0=1.0, a0=0.0, p0=0.0, q0=0.0)
# Asymmetric shunt admittance on the to-side only (g1=b1=0, g2=0.05, b2=0.20)
ss.add("Line", idx=1, bus1=1, bus2=2, r=0.01, x=0.1, g=0.0, b=0.0, g1=0.0, b1=0.0, g2=0.05, b2=0.20)
ss.setup()
ss.PFlow.config.report = 0
ss.PFlow.run()

# Independent ground truth from Y-bus: S = V * conj(Y @ V)
Y = ss.build_ybus()
Y_dense = np.array([[Y[i, j] for j in range(2)] for i in range(2)], dtype=complex)
V = ss.Bus.v.v * np.exp(1j * ss.Bus.a.v)
S_ybus = V * np.conj(Y_dense @ V)

# Evaluate Line model residual at the PFlow solution: P2 = V2^2*(gk+ghk) - ...
# At bus 2 (PQ bus with zero load), line P2 and Q2 must cancel -> S_ybus[1] == 0.
p2_err = abs(S_ybus[1].real)
q2_err = abs(S_ybus[1].imag)
print(f"Bus 2 voltage from PFlow: v2 = {ss.Bus.v.v[1]:.6f} pu, a2 = {ss.Bus.a.v[1]:.6f} rad")
print(f"Y-bus power mismatch at bus 2: P2 = {S_ybus[1].real:.6f} pu, Q2 = {S_ybus[1].imag:.6f} pu")
print(f"Line gk={ss.Line.gk.v[0]}, bk={ss.Line.bk.v[0]}, gh={ss.Line.gh.v[0]}, bh={ss.Line.bh.v[0]}")

if p2_err > 1e-6 or q2_err > 1e-6:
    print("FAIL: Line a2/v2 equations disagree with build_ybus() (using gh/bh instead of gk/bk)")
    sys.exit(1)
print("PASS: Line a2/v2 equations match build_ybus()")
