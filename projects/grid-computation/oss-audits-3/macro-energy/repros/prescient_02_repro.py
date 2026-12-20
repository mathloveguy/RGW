#!/usr/bin/env python3
"""Reproducer for prescient_02: update_dict_avgs omits 1/(sced_count+1) divisor for late-appearing keys."""
import datetime, importlib.util, sys, types
from pathlib import Path

ROOT = Path("/tmp/rgw_oss_3/macro-energy/Prescient")
for name in ["prescient", "prescient.stats"]:
    m = types.ModuleType(name)
    m.__path__ = []
    sys.modules[name] = m
for mod_name, rel in [
    ("prescient.stats.operations_stats", "prescient/stats/operations_stats.py"),
    ("prescient.stats.hourly_stats", "prescient/stats/hourly_stats.py"),
]:
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = m
    spec.loader.exec_module(m)

opts = types.SimpleNamespace(compute_market_settlements=False)
day = datetime.date(2020, 7, 10)
hs = sys.modules["prescient.stats.hourly_stats"].HourlyStats(opts, day, 0)
for sced in range(4):
    ops = sys.modules["prescient.stats.operations_stats"].OperationsStats(
        opts, datetime.datetime(2020, 7, 10, 0, sced * 15)
    )
    ops.sced_runtime = 0.0
    ops.fixed_costs = 0.0
    ops.variable_costs = 0.0
    ops.on_offs = 0
    ops.sum_on_off_ramps = 0.0
    ops.sum_nominal_ramps = 0.0
    ops.quick_start_additional_costs = 0.0
    ops.total_demand = 10.0
    ops.power_generated = 10.0
    ops.load_shedding = 0.0
    ops.over_generation = 0.0
    ops.total_thermal_headroom = 0.0
    ops.available_quickstart = 0.0
    ops.renewables_available = 0.0
    ops.renewables_used = 0.0
    ops.renewables_curtailment = 0.0
    ops.quick_start_additional_power_generated = 0.0
    ops.price = 0.0
    ops.thermal_fleet_capacity = 100.0
    ops.used_as_quickstart = {}
    ops.reserve_shortfalls = {}
    ops.observed_renewables_curtailment = {"wind1": 100.0} if sced == 3 else {}
    hs.incorporate_operations_stats(ops)

val = hs.observed_renewables_curtailment["wind1"]
print(f"Hourly mean wind1 curtailment={val} (expected 25.0 for [0, 0, 0, 100])")
if abs(val - 25.0) > 1e-9:
    print(f"FAIL: overstated by {val / 25.0:.1f}x")
    sys.exit(1)
print("PASS")
