#!/usr/bin/env python3
"""Reproducer for powersimdata_04: construct_load_shed passes TransformProfile instead of DataFrame (and Analyze.get_load_shed omits ct)."""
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

from unittest.mock import patch
import pandas as pd
from powersimdata.output.output_data import construct_load_shed
from powersimdata.tests.mock_grid import MockGrid

grid = MockGrid(grid_attrs={"bus": {"bus_id": [1, 2], "zone_id": [1, 1], "Pd": [60.0, 40.0]}})
info = {"start_date": "2016-01-01 00:00:00", "end_date": "2016-01-01 01:00:00", "interval": "2H"}
demand = pd.DataFrame({1: [100.0, 200.0]}, index=pd.date_range("2016-01-01 00:00:00", periods=2, freq="1h"))
try:
    with patch("powersimdata.output.output_data.TransformProfile") as mock_tp:
        mock_tp.return_value.get_profile.return_value = demand
        shed = construct_load_shed(info, grid, ct={}, infeasibilities={0: 10})
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc}")
    sys.exit(1)
print(f"load_shed row 0: {shed.iloc[0].to_dict()} (expected {{1: 6.0, 2: 4.0}})")
print("PASS")
