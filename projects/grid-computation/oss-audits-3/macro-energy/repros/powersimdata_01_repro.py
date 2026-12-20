#!/usr/bin/env python3
"""Reproducer for powersimdata_01: temporal_curtailment exceeds 100% when firm generation > demand."""
import sys, types


class _AnyMod(types.ModuleType):
    __path__ = []

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        return type(k, (), {})


for _m in [
    "pypsa", "pypsa.descriptors", "fs", "fs.sshfs", "fs.azureblob",
    "fs.tempfs", "fs.osfs", "fs.memoryfs", "fs.errors", "fs.multifs",
    "fs.copy", "fs.base", "fs.glob", "fs.path", "fs.info", "fs.subfs",
    "fs.opener", "fs.walk", "paramiko",
]:
    sys.modules.setdefault(_m, _AnyMod(_m))
sys.modules["fs.errors"].ResourceNotFound = FileNotFoundError
sys.modules["fs.errors"].CreateFailed = OSError

import numpy as np
import pandas as pd
from powersimdata.design.generation.curtailment import temporal_curtailment
from powersimdata.tests.mock_scenario import MockScenario

mock_plant = {
    "plant_id": [0, 1, 2],
    "type": ["nuclear", "wind", "solar"],
    "Pmax": [100, 50, 50],
    "Pmin": [100, 0, 0],
}
scenario = MockScenario(
    grid_attrs={"plant": mock_plant},
    demand=pd.DataFrame({1: [50.0, 120.0]}),
    wind=pd.DataFrame({1: [20.0, 20.0]}),
    solar=pd.DataFrame({2: [10.0, 10.0]}),
)
cf = temporal_curtailment(scenario, pmin_by_type={"nuclear": 1.0})
print(f"temporal_curtailment={cf:.6f} ({cf * 100:.1f}%), expected={2/3:.6f} (66.7%)")
if not np.isclose(cf, 2.0 / 3.0):
    print("FAIL: negative net demand allowed negative dispatch, inflating curtailment fraction")
    sys.exit(1)
print("PASS")
