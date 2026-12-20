#!/usr/bin/env python3
"""Flexible-fleet 1-week (168 h) UC benchmark for PYPSA-04 (`p_min_pu < SU - RU`).

Contrasts with `bench_pypsa_04.py` (where `p_min_pu >= max(SU - RU, SD - RD)`
masked the bug at ~0.016%). Here flexible thermal units (`p_min_pu=0.15`,
`RU=RD=0.15`, `SU=SD=0.65` -> spurious floor `0.50 * p_nom` > `0.15 * p_nom`)
represent modern fast-ramping/low-min-load CCGTs/peakers cycling against VRE.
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


def run_benchmark(repo: Path, hours: int = 168, seed: int = 42) -> dict:
    sys.path.insert(0, str(repo))
    install_optional_stubs()
    import pypsa  # noqa: E402

    rng = np.random.default_rng(seed)
    t = np.arange(hours)
    sns = pd.date_range("2025-04-01", periods=hours, freq="h")

    # High-VRE spring week: deep midday net-load troughs forcing frequent cycling!
    diurnal = 0.25 * np.sin(2 * np.pi * (t - 7) / 24.0)
    load_mw = np.clip(700.0 * (1.0 + diurnal + 0.04 * rng.normal(size=hours)), 380.0, 980.0)
    solar_pu = np.clip(np.maximum(0.0, np.sin(np.pi * ((t % 24) - 6) / 12.0)) * 0.85, 0.0, 0.90)
    wind_pu = np.clip(0.35 + 0.28 * np.sin(2 * np.pi * t / 48.0 + 0.5) + 0.06 * rng.normal(size=hours), 0.05, 0.90)

    n = pypsa.Network(snapshots=sns)
    n.add("Bus", "bus")
    n.add("Carrier", "ccgt_flex", co2_emissions=0.37)
    n.add("Carrier", "ocgt", co2_emissions=0.55)
    n.add("Carrier", "wind", co2_emissions=0.0)
    n.add("Carrier", "solar", co2_emissions=0.0)
    n.add("Load", "demand", bus="bus", p_set=load_mw)

    # Modern flex CCGT: p_min_pu=0.15, RU=RD=0.15, SU=SD=0.65 -> spurious floor 0.50 > 0.15!
    for idx, mc in ((1, 70.0), (2, 76.0)):
        n.add(
            "Generator", f"ccgt_flex_{idx}", bus="bus", carrier="ccgt_flex", p_nom=350.0,
            committable=True, p_min_pu=0.15, marginal_cost=mc,
            start_up_cost=1500.0, shut_down_cost=300.0,
            ramp_limit_up=0.15, ramp_limit_down=0.15,
            ramp_limit_start_up=0.65, ramp_limit_shut_down=0.65,
        )
    # 2 x 150 MW modular flex CCGT
    n.add(
        "Generator", "ccgt_mod_flex", bus="bus", carrier="ccgt_flex",
        p_nom=300.0, p_nom_mod=150.0, build_mode="modular",
        committable=True, p_min_pu=0.15, marginal_cost=73.0,
        start_up_cost=800.0, shut_down_cost=150.0,
        ramp_limit_up=0.15, ramp_limit_down=0.15,
        ramp_limit_start_up=0.65, ramp_limit_shut_down=0.65,
    )
    # OCGT peaker
    n.add("Generator", "ocgt_peak", bus="bus", carrier="ocgt", p_nom=900.0, marginal_cost=165.0)
    n.add("Generator", "wind", bus="bus", carrier="wind", p_nom=450.0, p_max_pu=wind_pu, marginal_cost=0.0)
    n.add("Generator", "solar", bus="bus", carrier="solar", p_nom=600.0, p_max_pu=solar_pu, marginal_cost=0.0)

    status, cond = n.optimize(solver_name="highs", solver_options={"mip_rel_gap": 1e-3, "time_limit": 45.0})
    p = n.c.generators.dynamic.p
    ef = n.c.carriers.static["co2_emissions"].reindex(n.c.generators.static["carrier"]).fillna(0.0).values
    gen_mwh = {col: float(p[col].sum()) for col in p.columns}
    co2_t = float((p.values * ef[None, :]).sum())
    vre_avail = float((450.0 * wind_pu + 600.0 * solar_pu).sum())
    curt_mwh = vre_avail - (gen_mwh["wind"] + gen_mwh["solar"])
    return {
        "hours": hours,
        "status": status,
        "condition": cond,
        "objective_eur": float(n.objective),
        "co2_t": co2_t,
        "curtailment_mwh": curt_mwh,
        "load_mwh": float(load_mw.sum()),
        "gen_mwh": gen_mwh,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--hours", type=int, default=168)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo, hours=args.hours), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
