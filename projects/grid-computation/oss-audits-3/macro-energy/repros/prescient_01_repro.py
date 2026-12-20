#!/usr/bin/env python3
"""Reproducer for prescient_01: DailyStats and OverallStats drop 100% of daily thermal uplift payments."""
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
    ("prescient.stats.daily_stats", "prescient/stats/daily_stats.py"),
    ("prescient.stats.overall_stats", "prescient/stats/overall_stats.py"),
]:
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = m
    spec.loader.exec_module(m)

opts = types.SimpleNamespace(compute_market_settlements=True)
day = datetime.date(2020, 7, 10)
ds = sys.modules["prescient.stats.daily_stats"].DailyStats(opts, day)
for hr in range(24):
    hs = sys.modules["prescient.stats.hourly_stats"].HourlyStats(opts, day, hr)
    ops = sys.modules["prescient.stats.operations_stats"].OperationsStats(
        opts, datetime.datetime(2020, 7, 10, hr)
    )
    ops.sced_runtime = 0.0
    ops.fixed_costs = 100.0 if hr == 0 else 0.0
    ops.variable_costs = 20.0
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
    ops.price = 10.0
    ops.thermal_fleet_capacity = 100.0
    ops.reserve_shortfalls = {}
    ops.observed_costs = {"g1": (100.0 if hr == 0 else 0.0) + 20.0}
    ops.thermal_gen_revenue = {"g1": 10.0}
    ops.thermal_per_reserve_revenue = {}
    ops.thermal_uplift = {"g1": 0.0}
    ops.renewable_gen_revenue = {}
    ops.renewable_uplift = {}
    ops.virtual_gen_revenue = {}
    ops.virtual_uplift = {}
    ops.used_as_quickstart = {}
    hs.incorporate_operations_stats(ops)
    ds.incorporate_hour_stats(hs)

ov = sys.modules["prescient.stats.overall_stats"].OverallStats(opts)
ov.incorporate_day_stats(ds)
final_ops_u = ds.hourly_stats[-1].operations_stats[-1].thermal_uplift["g1"]
print(f"final_ops.thermal_uplift[g1]={final_ops_u}, DailyStats.thermal_uplift={ds.thermal_uplift}, OverallStats.total_thermal_uplift_payments={ov.total_thermal_uplift_payments}")
if abs(ds.thermal_uplift - 340.0) > 1e-9 or abs(ov.total_thermal_uplift_payments - 340.0) > 1e-9:
    print("FAIL: daily/overall thermal uplift silently dropped (expected 340.0)")
    sys.exit(1)
print("PASS")
