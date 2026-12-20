"""Reproducer for ANDES-02: Line.build_Bp checks 'fdxb' typo instead of 'fdbx'."""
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
ss.add("Slack", idx=1, bus=1, v0=1.0, a0=0.0)
ss.add("Line", idx=1, bus1=1, bus2=2, r=0.1, x=0.1, b=0.0)
ss.setup()

# In the BX fast-decoupled method ('fdbx'), B' neglects resistance:
#   y12 = 1 / (j*x) = -10j  =>  Bp[0, 0] = -10.0.
# With the 'fdxb' typo, y12 = 1 / (r + j*x) = 5 - 5j  =>  Bp[0, 0] = -5.0 (50% error!).
Bp = ss.Line.build_Bp(method="fdbx")
bp_00 = float(Bp[0, 0])
print(f"Bp[0, 0] for method='fdbx': {bp_00:.6f} (expected -10.000000)")

if not np.isclose(bp_00, -10.0, atol=1e-9):
    print("FAIL: Line.build_Bp(method='fdbx') retained line resistance due to 'fdxb' typo")
    sys.exit(1)
print("PASS: Line.build_Bp(method='fdbx') neglects line resistance")
