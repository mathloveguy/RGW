#!/usr/bin/env python3
"""Reproducer for powersimdata_02: _calculate_mw_miles drops new_branch additions and returns NaN for scale=0."""
import math, sys, types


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

from powersimdata.design.transmission.mwmiles import _calculate_mw_miles
from powersimdata.tests.mock_grid import MockGrid

grid = MockGrid(
    grid_attrs={
        "bus": {
            "bus_id": [1, 2],
            "lat": [47.61, 37.78],
            "lon": [-122.33, -122.42],
            "baseKV": [230, 230],
            "zone_id": [1, 1],
            "interconnect": ["Western", "Western"],
        },
        "branch": {
            "branch_id": [11],
            "from_bus_id": [1],
            "to_bus_id": [2],
            "rateA": [10],
            "from_lat": [47.61],
            "from_lon": [-122.33],
            "to_lat": [37.78],
            "to_lon": [-122.42],
            "branch_device_type": ["Line"],
            "x": [1.0],
            "from_zone_id": [1],
            "to_zone_id": [1],
            "from_zone_name": ["WA"],
            "to_zone_name": ["CA"],
            "interconnect": ["Western"],
            "status": [1],
            "ratio": [0],
        },
    }
)
grid.id2zone = {1: "WA"}

r_new = _calculate_mw_miles(grid, {"new_branch": [{"from_bus_id": 1, "to_bus_id": 2, "Pmax": 100.0}]})
r_zero = _calculate_mw_miles(grid, {"branch": {"branch_id": {11: 0}}})
print(f"new_branch only -> {r_new} (expected num_lines=1, mw_miles=67920.36)")
print(f"scale=0         -> {r_zero} (expected mw_miles=-6792.04, not NaN)")
if r_new["num_lines"] != 1 or math.isnan(r_zero["mw_miles"]):
    print("FAIL: new_branch dropped and/or scale=0 produced NaN")
    sys.exit(1)
print("PASS")
