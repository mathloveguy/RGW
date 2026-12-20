"""Reproducer for DISPASET-01: CostExPost overwrites FixedCosts and negates ShutDown/RampDown costs."""
from __future__ import annotations

import sys
import types
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/Dispa-SET")
sys.path.insert(0, str(REPO))

# Dispa-SET eagerly imports gams.core.gdx even for pure postprocessing helpers.
g = types.ModuleType("gams")
gc = types.ModuleType("gams.core")
gdx = types.ModuleType("gams.core.gdx")
g.core = gc
gc.gdx = gdx
sys.modules.setdefault("gams", g)
sys.modules.setdefault("gams.core", gc)
sys.modules.setdefault("gams.core.gdx", gdx)

from dispaset.postprocessing.postprocessing import CostExPost  # noqa: E402

idx = pd.date_range("2020-01-01 00:00", periods=3, freq="h")
units = ["U1", "U2"]

inputs = {
    "param_df": {
        "CostFixed": pd.DataFrame({"CostFixed": [100.0, 20.0]}, index=units),
        "PowerInitial": pd.DataFrame({"PowerInitial": [50.0, 0.0]}, index=units),
        "CostStartUp": pd.DataFrame({"CostStartUp": [500.0, 200.0]}, index=units),
        "CostShutDown": pd.DataFrame({"CostShutDown": [300.0, 50.0]}, index=units),
        "CostRampUp": pd.DataFrame({"CostRampUp": [10.0, 5.0]}, index=units),
        "CostRampDown": pd.DataFrame({"CostRampDown": [8.0, 4.0]}, index=units),
        "CostVariable": pd.DataFrame(0.0, index=idx, columns=units),
        "PriceTransmission": pd.DataFrame(columns=["L1"]),
        "CostLoadShedding": pd.DataFrame(columns=["Z1"]),
        "CHPPowerLossFactor": pd.DataFrame(columns=["CHPPowerLossFactor"]),
    }
}

# t0: U1 on (50->40 MW, ramp down 10 MW), U2 off
# t1: U1 shuts down (40->0 MW, ramp down 40 MW), U2 starts up (0->20 MW, ramp up 20 MW)
# t2: U1 off (0 MW), U2 on (20 MW)
results = {
    "OutputPower": pd.DataFrame({"U1": [40.0, 0.0, 0.0], "U2": [0.0, 20.0, 20.0]}, index=idx),
    "OutputCommitted": pd.DataFrame({"U1": [1, 0, 0], "U2": [0, 1, 1]}, index=idx, dtype=object),
    "OutputFlow": pd.DataFrame(index=idx),
    "OutputShedLoad": pd.DataFrame(index=idx),
    "OutputHeat": pd.DataFrame(index=idx),
    "LostLoad_2D": pd.DataFrame(index=idx),
    "LostLoad_2U": pd.DataFrame(index=idx),
    "LostLoad_3U": pd.DataFrame(index=idx),
    "LostLoad_MaxPower": pd.DataFrame(index=idx),
    "LostLoad_MinPower": pd.DataFrame(index=idx),
    "LostLoad_RampDown": pd.DataFrame(index=idx),
    "LostLoad_RampUp": pd.DataFrame(index=idx),
    "OutputSpillage": pd.DataFrame(index=idx),
    "OutputSystemCost": pd.Series([180.0, 940.0, 20.0], index=idx),
}

costs, _ = CostExPost(inputs, results)

# Hand-derived expected costs (matching UCM.gms EQ_SystemCost):
# FixedCosts:    t0=100, t1=20, t2=20
#   (at t0 with U1 on and U2 off, buggy =+ overwrites 100 with 0!)
# CostShutDown:  t0=0,   t1=300, t2=0   (buggy code gives -300)
# CostRampDown:  t0=80,  t1=320, t2=0   (buggy code gives -80, -320)
print("FixedCosts:  ", costs["FixedCosts"].tolist(), "expected [100.0, 20.0, 20.0]")
print("CostShutDown:", costs["CostShutDown"].tolist(), "expected [0.0, 300.0, 0.0]")
print("CostRampDown:", costs["CostRampDown"].tolist(), "expected [80.0, 320.0, 0.0]")
print("Total:       ", costs.sum(axis=1).tolist(), "expected [180.0, 940.0, 20.0]")

ok = (
    costs["FixedCosts"].tolist() == [100.0, 20.0, 20.0]
    and costs["CostShutDown"].tolist() == [0.0, 300.0, 0.0]
    and costs["CostRampDown"].tolist() == [80.0, 320.0, 0.0]
)
if not ok:
    print("FAIL: CostExPost diverges from UCM.gms EQ_SystemCost objective")
    sys.exit(1)
print("PASS: CostExPost matches UCM.gms EQ_SystemCost objective")
