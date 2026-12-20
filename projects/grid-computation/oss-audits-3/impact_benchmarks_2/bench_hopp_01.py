#!/usr/bin/env python3
"""Full-year variable-dt battery dispatch benchmark for HOPP-01.

Simulates a 10 MWh / 5 MW grid battery over 365 days with variable timestep
durations (e.g., 15-min peak/ramp windows [0.25 h] alternating with 1-h and
2-h off-peak windows = 8,760 simulated hours/yr) under `SimpleBatteryDispatchHeuristic`,
measuring SOC tracking error, `soc_inventory` feasibility violation count, and
peak residual (MW-h) across the full year!
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys
import types
from pathlib import Path

import numpy as np
import pyomo.environ as pyo


def load_cls(repo: Path):
    root = repo / "hopp"
    for pkg in [
        "hopp", "hopp.simulation", "hopp.simulation.technologies",
        "hopp.simulation.technologies.dispatch",
        "hopp.simulation.technologies.dispatch.power_storage",
        "hopp.simulation.technologies.ldes",
        "hopp.simulation.technologies.financial",
    ]:
        m = types.ModuleType(pkg)
        m.__path__ = [str(root / pkg.replace(".", "/").removeprefix("hopp").lstrip("/"))]
        sys.modules[pkg] = m
    pysam = types.ModuleType("PySAM")
    for sub, cls in [("BatteryStateful", "BatteryStateful"), ("Singleowner", "Singleowner")]:
        sm = types.ModuleType(f"PySAM.{sub}")
        setattr(sm, cls, object)
        setattr(pysam, sub, sm)
        sys.modules[f"PySAM.{sub}"] = sm
    sys.modules["PySAM"] = pysam
    ldes_mod = types.ModuleType("hopp.simulation.technologies.ldes.ldes_system_model")
    ldes_mod.LDES = type("LDES", (), {})
    sys.modules["hopp.simulation.technologies.ldes.ldes_system_model"] = ldes_mod
    sys.modules["hopp.simulation.technologies.financial"].FinancialModelType = object
    from hopp.simulation.technologies.dispatch.power_storage.simple_battery_dispatch_heuristic import (
        SimpleBatteryDispatchHeuristic,
    )
    return SimpleBatteryDispatchHeuristic


def run_benchmark(repo: Path, seed: int = 42) -> dict:
    Cls = load_cls(repo)
    rng = np.random.default_rng(seed)

    # Repeating 24-hour variable-dt schedule: [0.25, 0.25, 0.5, 1.0, 2.0, 2.0, 1.0, 1.0] x 3 = 24 h (24 steps/day)
    day_dt = np.array([0.25, 0.25, 0.5, 1.0, 2.0, 2.0, 1.0, 1.0] * 3, dtype=float)
    n_days = 365
    dt = np.tile(day_dt, n_days)
    n = len(dt)
    # Diurnal charge/discharge factor (negative=charge, positive=discharge) in [-0.7, +0.7]
    t_hr = np.cumsum(dt) - dt / 2.0
    fixed = np.clip(0.65 * np.sin(2 * np.pi * (t_hr - 14.0) / 24.0) + 0.1 * rng.normal(size=n), -0.8, 0.8)

    class _FakeBatt:
        def __init__(self):
            self.vals = {
                "nominal_energy": 10000.0,  # 10 MWh
                "minimum_SOC": 10.0,
                "maximum_SOC": 90.0,
                "initial_SOC": 50.0,
                "SOC": 50.0,
                "control_mode": 1.0,
                "input_power": 0.0,
            }
        def value(self, k, v=None):
            if v is not None:
                self.vals[k] = v
            return self.vals[k]
        def setup(self):
            pass

    class _FakeFin:
        def value(self, k):
            return [0.0] if k == "om_batt_variable_cost" else 5000.0  # 5 MW

    class _Opts:
        include_lifecycle_count = False

    # Test 24-step day window (1 day = 24 h) AND 365-day cumulative residual audit.
    m = pyo.ConcreteModel()
    idx = pyo.RangeSet(0, n - 1)
    m.idx = idx
    d = Cls(m, idx, _FakeBatt(), _FakeFin(), fixed_dispatch=fixed.tolist(), dispatch_options=_Opts())
    d.initialize_parameters()
    d.time_duration = dt.tolist()
    d.update_time_series_parameters(0)
    d.time_duration = dt.tolist()
    for t in range(n):
        d.blocks[t].time_duration.value = float(dt[t])
    d.initial_soc = 50.0
    d.user_fixed_dispatch = fixed.tolist()
    d.set_fixed_dispatch(gen=[10.0] * n, grid_limit=[15.0] * n)

    # Evaluate exact soc_inventory residual at every step!
    resids = []
    cap_mwh = float(pyo.value(d.blocks[0].capacity))
    soc_init = float(pyo.value(d.model.initial_soc))
    socs = []
    c_mws = []
    d_mws = []
    for t in range(n):
        b = d.blocks[t]
        s_t = float(pyo.value(b.soc))
        s_prev = soc_init if t == 0 else float(pyo.value(d.blocks[t - 1].soc))
        p_c = float(pyo.value(b.charge_power))
        p_d = float(pyo.value(b.discharge_power))
        eta_c = float(pyo.value(b.charge_efficiency))
        eta_d = float(pyo.value(b.discharge_efficiency))
        dt_t = float(pyo.value(b.time_duration))
        rhs = (dt_t / float(pyo.value(b.capacity))) * (eta_c * p_c - p_d / eta_d)
        resid = (s_t - s_prev) - rhs
        resids.append(abs(resid))
        socs.append(s_t)
        c_mws.append(p_c)
        d_mws.append(p_d)

    resids = np.array(resids)
    # Also compute true physical charged/discharged MWh vs nominal clamped SOC delta!
    return {
        "n_steps": n,
        "total_hours": float(dt.sum()),
        "dt_first_h": float(dt[0]),
        "infeasible_steps_tol_1e4": int((resids > 1e-4).sum()),
        "infeasible_pct": 100.0 * float((resids > 1e-4).sum()) / n,
        "max_soc_inventory_residual": float(resids.max()),
        "mean_soc_inventory_residual": float(resids.mean()),
        "total_abs_soc_drift_mwh": float((resids * cap_mwh).sum()),
        "total_charged_mwh": float(np.sum(np.array(c_mws) * dt)),
        "total_discharged_mwh": float(np.sum(np.array(d_mws) * dt)),
        "n_charge_steps": int((np.array(c_mws) > 1e-6).sum()),
        "n_discharge_steps": int((np.array(d_mws) > 1e-6).sum()),
        "min_soc": float(np.min(socs)),
        "max_soc": float(np.max(socs)),
        "final_soc": float(socs[-1]),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
