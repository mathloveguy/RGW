"""Reproducer for ANDES-03: system2mpc overwrites co-located PQ loads and Shunts."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/andes")
sys.path.insert(0, str(REPO))

import andes  # noqa: E402
from andes.io.matpower import system2mpc  # noqa: E402

ss = andes.System(default_config=True)
ss.config.mva = 100.0
ss.add("Bus", idx=1, name="B1", Vn=110.0)
ss.add("Bus", idx=2, name="B2", Vn=110.0)
ss.add("Slack", idx=1, bus=1)
ss.add("Line", idx=1, bus1=1, bus2=2, r=0.01, x=0.1)
# Two PQ loads and two Shunts on bus 2
ss.add("PQ", idx=1, bus=2, p0=0.4, q0=0.1)
ss.add("PQ", idx=2, bus=2, p0=0.6, q0=0.2)
ss.add("Shunt", idx=1, bus=2, g=0.02, b=0.05)
ss.add("Shunt", idx=2, bus=2, g=0.03, b=0.10)
ss.setup()

mpc = system2mpc(ss)
pd, qd, gs, bs = mpc["bus"][1, 2:6]
print(f"Bus 2 Pd={pd} (exp 100.0), Qd={qd} (exp 30.0), Gs={gs} (exp 5.0), Bs={bs} (exp 15.0)")

ok = (
    np.isclose(pd, 100.0)
    and np.isclose(qd, 30.0)
    and np.isclose(gs, 5.0)
    and np.isclose(bs, 15.0)
)
if not ok:
    print("FAIL: system2mpc silently overwrote co-located PQ/Shunt entries instead of summing")
    sys.exit(1)
print("PASS: system2mpc accumulates co-located PQ/Shunt entries")
