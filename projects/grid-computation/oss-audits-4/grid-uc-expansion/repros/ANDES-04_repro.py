"""Reproducer for ANDES-04: PFlow.run crashes with IndexError on niter=0 failure and reports argmax(xy) instead of argmax(fg)."""
from __future__ import annotations

import logging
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
ss.add("Line", idx=1, bus1=1, bus2=2, r=0.01, x=0.1)
ss.add("PQ", idx=1, bus=2, p0=0.5, q0=0.2)
ss.setup()
ss.PFlow.config.report = 0

# Case 1: niter=0 failure leaves len(self.mis) == 1 (e.g., NaN on initial residual)
orig_nr_solve = ss.PFlow.nr_solve
def nan_initial_nr():
    ss.PFlow.converged = False
    ss.PFlow.mis = [float("nan")]
    return False

ss.PFlow.nr_solve = nan_initial_nr
try:
    ret = ss.PFlow.run()
except IndexError as exc:
    print(f"FAIL: PFlow.run() raised IndexError on niter=0 failure: {exc}")
    sys.exit(1)
finally:
    ss.PFlow.nr_solve = orig_nr_solve

if ret is not False:
    print(f"FAIL: expected False, got {ret}")
    sys.exit(1)

# Also verify the non-convergent stagnant-mismatch branch logs dae.fg argmax, not dae.xy.
records = []
handler = logging.Handler()
handler.emit = lambda r: records.append(r.getMessage())
pf_logger = logging.getLogger("andes.routines.pflow")
pf_logger.addHandler(handler)
orig_nr_solve = ss.PFlow.nr_solve
try:
    ss.dae.x[:] = np.array([], dtype=float)
    def fake_nr():
        ss.PFlow.converged = False
        ss.PFlow.mis = [1.0, 1.0]
        ss.dae.y[:] = 0.0
        ss.dae.y[0] = 100.0  # largest variable is index 0
        ss.dae.g[:] = 0.0
        ss.dae.g[3] = 5.0    # largest mismatch is index 3
        return False
    ss.PFlow.nr_solve = fake_nr
    ss.PFlow.run()
finally:
    ss.PFlow.nr_solve = orig_nr_solve
    pf_logger.removeHandler(handler)

expected_name = ss.dae.xy_name[ss.dae.n + 3]
mismatch_msgs = [m for m in records if "Largest mismatch" in m]
print("Logged mismatch message:", mismatch_msgs)
if not mismatch_msgs or f"<{expected_name}>" not in mismatch_msgs[-1]:
    print("FAIL: PFlow logged argmax(dae.xy) instead of argmax(dae.fg)")
    sys.exit(1)

print("PASS: PFlow handles len(mis)==1 and logs argmax(dae.fg)")
