"""Reproducer for DISPASET-02: get_result_analysis swaps the 1e6 MWh/TWh factor on Curtailment and MaxCurtailment."""
from __future__ import annotations

import io
import sys
import types
from contextlib import redirect_stdout
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/Dispa-SET")
sys.path.insert(0, str(REPO))

g = types.ModuleType("gams")
gc = types.ModuleType("gams.core")
gdx = types.ModuleType("gams.core.gdx")
g.core = gc
gc.gdx = gdx
sys.modules.setdefault("gams", g)
sys.modules.setdefault("gams.core", gc)
sys.modules.setdefault("gams.core.gdx", gdx)

from dispaset.postprocessing.postprocessing import get_result_analysis  # noqa: E402

idx = pd.date_range("2020-01-01 00:00", periods=2, freq="h")
demand_da = pd.DataFrame({"Z1": [1000.0, 1000.0]}, index=idx)
zero_zone = pd.DataFrame({"Z1": [0.0, 0.0]}, index=idx)
units_df = pd.DataFrame(
    {
        "Zone": ["Z1"],
        "Fuel": ["WND"],
        "Technology": ["WTON"],
        "CHPType": [""],
        "Nunits": [1],
        "PowerCapacity": [1000.0],
        "StorageCapacity": [0.0],
        "WaterWithdrawal": [0.0],
        "WaterConsumption": [0.0],
    },
    index=["U1"],
)

# Total curtailment = 200 + 300 = 500 MWh = 0.0005 TWh; peak curtailment = 300 MW.
inputs = {
    "sets": {"n": ["Z1"], "u": ["U1"], "f": ["WND"], "t": ["WTON"]},
    "units": units_df,
    "param_df": {
        "Demand": pd.DataFrame({("DA", "Z1"): demand_da["Z1"]}),
        "EmissionRate": pd.DataFrame({"U1": [0.0]}, index=["CO2"]),
        "CostVariable": pd.DataFrame({"U1": [0.0, 0.0]}, index=idx),
    },
    "parameters": {
        "CostFixed": {"val": [0.0]},
        "CostStartUp": {"val": [0.0]},
        "CostShutDown": {"val": [0.0]},
        "CostRampUp": {"val": [0.0]},
        "CostRampDown": {"val": [0.0]},
    },
}
results = {
    "OutputPower": pd.DataFrame({"U1": [800.0, 700.0]}, index=idx),
    "OutputCommitted": pd.DataFrame({"U1": [1.0, 1.0]}, index=idx),
    "OutputPowerConsumption": pd.DataFrame(index=idx),
    "OutputShedLoad": zero_zone,
    "OutputCurtailedPower": pd.DataFrame({"Z1": [200.0, 300.0]}, index=idx),
    "OutputFlow": pd.DataFrame(index=idx),
    "ShadowPrice": pd.DataFrame({"Z1": [50.0, 50.0]}, index=idx),
    "LostLoad_RampUp": zero_zone,
    "LostLoad_2D": zero_zone,
    "LostLoad_MinPower": zero_zone,
    "LostLoad_RampDown": zero_zone,
    "LostLoad_2U": zero_zone,
    "LostLoad_3U": zero_zone,
    "LostLoad_MaxPower": zero_zone,
    "LostLoad_StorageLevelViolation": 0.0,
}

buf = io.StringIO()
with redirect_stdout(buf):
    out = get_result_analysis(inputs, results, units="MWh")

print(f"Curtailment:    {out['Curtailment']} TWh (expected 0.0005 TWh)")
print(f"MaxCurtailment: {out['MaxCurtailment']} MW  (expected 300.0 MW)")
print(f"ZoneData sum:   {out['ZoneData'].loc['Z1', 'Curtailment']} TWh, max: {out['ZoneData'].loc['Z1', 'MaxCurtailment']} MW")

ok = abs(out["Curtailment"] - 0.0005) < 1e-12 and abs(out["MaxCurtailment"] - 300.0) < 1e-9
if not ok:
    print("FAIL: Curtailment (1e6x too large) and/or MaxCurtailment (1e6x too small) mis-scaled")
    sys.exit(1)
print("PASS: Curtailment (TWh) and MaxCurtailment (MW) match ZoneData units")
