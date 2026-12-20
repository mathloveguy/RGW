#!/usr/bin/env python3
"""Realistic 1-month (720 h) multi-generator UC benchmark for PYPSA-04.

Compares unpatched vs patched PyPSA/PyPSA `define_ramp_limit_constraints` on a
deterministic synthetic 30-day fleet (coal, CCGT, OCGT, wind, solar) with
literature-style thermal ramp parameters where SU > RU and SD > RD.
"""

from __future__ import annotations

import argparse
import importlib.machinery
import json
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd


def install_optional_stubs() -> None:
    roots = (
        "plotly",
        "pydeck",
        "folium",
        "cartopy",
        "seaborn",
        "netCDF4",
        "tables",
        "pypsa_data",
    )

    class _Dummy:
        def __getattr__(self, _name: str):
            return _Dummy()

        def __call__(self, *args, **kwargs):
            return _Dummy()

        def __or__(self, _other):
            return _Dummy()

        def __ror__(self, _other):
            return _Dummy()

    class _Mod(types.ModuleType):
        def __getattr__(self, _name: str):
            return _Dummy()

    class _Finder:
        def find_spec(self, fullname: str, path, target=None):
            if fullname.split(".")[0] in roots:
                return importlib.machinery.ModuleSpec(fullname, self, is_package=True)
            return None

        def create_module(self, spec):
            mod = _Mod(spec.name)
            mod.__path__ = []
            return mod

        def exec_module(self, module):
            pass

    sys.meta_path.insert(0, _Finder())


def run_benchmark(repo: Path, hours: int = 720, seed: int = 42) -> dict:
    sys.path.insert(0, str(repo))
    install_optional_stubs()
    import pypsa  # noqa: E402

    rng = np.random.default_rng(seed)
    t = np.arange(hours)
    sns = pd.date_range("2025-01-01", periods=hours, freq="h")

    # Diurnal + weekly + synoptic load (GW-scale -> MW), realistic European residual swing.
    diurnal = 0.22 * np.sin(2 * np.pi * (t - 7) / 24.0) - 0.08 * np.cos(4 * np.pi * (t - 2) / 24.0)
    weekly = 0.07 * np.cos(2 * np.pi * (t / 24.0) / 7.0)
    load_mw = np.clip(950.0 * (1.0 + diurnal + weekly + 0.03 * rng.normal(size=hours)), 450.0, 1450.0)

    # Correlated synoptic wind + daytime solar.
    wind_raw = np.zeros(hours)
    for i in range(1, hours):
        wind_raw[i] = 0.96 * wind_raw[i - 1] + 0.28 * rng.normal()
    wind_pu = np.clip(0.38 + 0.32 * np.tanh(wind_raw), 0.02, 0.95)
    solar_pu = np.maximum(0.0, np.sin(np.pi * ((t % 24) - 6) / 12.0)) * (
        0.55 + 0.35 * np.sin(2 * np.pi * t / (24.0 * 9.0) + 0.7)
    )
    solar_pu = np.clip(solar_pu, 0.0, 0.90)

    n = pypsa.Network(snapshots=sns)
    n.add("Bus", "bus")
    n.add("Carrier", "coal", co2_emissions=0.90)  # tCO2/MWh_el
    n.add("Carrier", "ccgt", co2_emissions=0.37)
    n.add("Carrier", "ocgt", co2_emissions=0.55)
    n.add("Carrier", "wind", co2_emissions=0.0)
    n.add("Carrier", "solar", co2_emissions=0.0)
    n.add("Load", "demand", bus="bus", p_set=load_mw)

    # Thermal fleet with SU > RU and SD > RD (standard cycling literature ratios).
    # Coal: slow running ramp (15%/h), higher start/shut ramp (40%/h), min stable 35%.
    n.add(
        "Generator", "coal_1", bus="bus", carrier="coal", p_nom=400.0,
        committable=True, p_min_pu=0.35, marginal_cost=55.0,
        start_up_cost=12000.0, shut_down_cost=2000.0,
        min_up_time=6, min_down_time=6,
        ramp_limit_up=0.15, ramp_limit_down=0.15,
        ramp_limit_start_up=0.40, ramp_limit_shut_down=0.40,
    )
    # CCGT: 20%/h running ramp, 50%/h start/shut ramp, min stable 30%.
    for idx, mc in ((1, 78.0), (2, 84.0)):
        n.add(
            "Generator", f"ccgt_{idx}", bus="bus", carrier="ccgt", p_nom=350.0,
            committable=True, p_min_pu=0.30, marginal_cost=mc,
            start_up_cost=6000.0, shut_down_cost=1000.0,
            min_up_time=3, min_down_time=3,
            ramp_limit_up=0.20, ramp_limit_down=0.20,
            ramp_limit_start_up=0.50, ramp_limit_shut_down=0.50,
        )
    # Fast OCGT peakers (no commitment floor issue, RU=RD=1.0).
    n.add(
        "Generator", "ocgt_peak", bus="bus", carrier="ocgt", p_nom=700.0,
        marginal_cost=145.0,
    )
    # Zero-cost VRE.
    n.add("Generator", "wind", bus="bus", carrier="wind", p_nom=600.0, p_max_pu=wind_pu, marginal_cost=0.0)
    n.add("Generator", "solar", bus="bus", carrier="solar", p_nom=500.0, p_max_pu=solar_pu, marginal_cost=0.0)

    # Also include 1 modular CCGT unit (2 x 150 MW modules) with SU > RU, SD > RD.
    n.add(
        "Generator", "ccgt_mod", bus="bus", carrier="ccgt",
        p_nom=300.0, p_nom_mod=150.0, build_mode="modular",
        committable=True, p_min_pu=0.30, marginal_cost=81.0,
        start_up_cost=2500.0, shut_down_cost=500.0,
        ramp_limit_up=0.20, ramp_limit_down=0.20,
        ramp_limit_start_up=0.50, ramp_limit_shut_down=0.50,
    )

    status, cond = n.optimize(solver_name="highs", solver_options={"mip_rel_gap": 1e-3, "time_limit": 60.0})
    p = n.c.generators.dynamic.p
    ef = n.c.carriers.static["co2_emissions"].reindex(n.c.generators.static["carrier"]).fillna(0.0).values
    gen_mwh = {col: float(p[col].sum()) for col in p.columns}
    co2_t = float((p.values * ef[None, :]).sum())
    vre_avail = float((600.0 * wind_pu + 500.0 * solar_pu).sum())
    vre_used = gen_mwh["wind"] + gen_mwh["solar"]
    curt_mwh = vre_avail - vre_used

    return {
        "hours": hours,
        "status": status,
        "condition": cond,
        "objective_eur": float(n.objective),
        "co2_t": co2_t,
        "curtailment_mwh": curt_mwh,
        "load_mwh": float(load_mw.sum()),
        "gen_mwh": gen_mwh,
        "spurious_floor_mw": {
            "coal_1": 400.0 * (0.40 - 0.15),
            "ccgt_1_2": 350.0 * (0.50 - 0.20),
            "ccgt_mod_per_module": 150.0 * (0.50 - 0.20),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--hours", type=int, default=720)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    res = run_benchmark(args.repo, hours=args.hours)
    text = json.dumps(res, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
