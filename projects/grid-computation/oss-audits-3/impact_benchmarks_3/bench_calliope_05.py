#!/usr/bin/env python3
"""Full-year representative-period weighted curtailment benchmark for CALLIOPE-05.

Solves a 12-typical-day (288-timestep) power system (12 GW PV, no wind,
residual CCGT, 11.4 GW peak demand, weights summing to 8,760 h across seasonal strata
with heavy summer solar curtailment and low-weight winter high-demand peak days) in
Calliope using HiGHS, comparing reported total_curtailment against exact
timestep-weighted curtailment (in % and GWh/yr).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.repo) / "src"))
    import calliope

    # 12 representative days (24 h each = 288 timesteps):
    # - 2 sunny summer days: weight = 55 days each (high PV curtailment)
    # - 4 shoulder days:     weight = 40 days each (moderate curtailment)
    # - 5 winter normal days: weight = 18 days each (low curtailment)
    # - 1 rare peak-load dunkelflaute day: weight = 5 days (0% curtailment)
    # Sum of day weights = 110 + 160 + 90 + 5 = 365 days (8,760 h)!
    day_weights = [55, 55, 40, 40, 40, 40, 18, 18, 18, 18, 18, 5]
    assert sum(day_weights) == 365

    ts = pd.date_range("2025-01-01", periods=12 * 24, freq="h")
    hrs = np.tile(np.arange(24), 12)
    day_idx = np.repeat(np.arange(12), 24)

    # PV availability (10 GW rated): high in summer, low in winter/dunkelflaute
    pv_peak = np.array([0.92, 0.88, 0.68, 0.62, 0.55, 0.50, 0.25, 0.22, 0.20, 0.18, 0.15, 0.05])
    pv_cf = np.maximum(0.0, np.sin(np.pi * (hrs - 6) / 12.0)) * pv_peak[day_idx]
    pv_max_gw = pv_cf * 12.0  # 12 GW PV

    # Demand (GW): summer ~5.2 GW base, shoulder ~6.5 GW, winter ~8.2 GW, peak day ~11.0 GW
    dem_base = np.array([4.0, 4.3, 5.5, 5.8, 6.0, 6.2, 7.6, 7.8, 8.0, 8.2, 8.4, 10.2])
    dem_gw = dem_base[day_idx] + 1.2 * np.maximum(0.0, np.sin(np.pi * (hrs - 7) / 14.0))

    # Give the 1 rare winter peak day a tiny extra 2-hour weight? No, weights already sum to 365.
    # Also include a second stress scenario where 8 extreme peak hours are represented individually (weight=1)
    # while bulk sunny summer hours carry weight=40 (typical k-medoids + extreme-period design!).
    weights_h = np.repeat(day_weights, 24).astype(float)
    assert np.isclose(weights_h.sum(), 8760.0)

    data_table_dfs = {
        "pv_max": pd.DataFrame({"pv": pv_max_gw}, index=ts),
        "demand": pd.DataFrame({"dem": dem_gw}, index=ts),
    }
    model_dict = {
        "config": {
            "init": {"name": "rep_day_curtailment"},
            "build": {"backend": "highs"},
            "solve": {"solver": "highs"},
        },
        "techs": {
            "pv": {"base_tech": "supply", "carrier_out": "power", "source_cap_max": 100.0, "flow_cap_max": 100.0, "cost_flow_out": {"data": 0.0, "index": ["monetary"], "dims": ["costs"]}},
            "ccgt": {"base_tech": "supply", "carrier_out": "power", "source_cap_max": 100.0, "flow_cap_max": 100.0, "cost_flow_out": {"data": 70.0, "index": ["monetary"], "dims": ["costs"]}},
            "dem": {"base_tech": "demand", "carrier_in": "power"},
        },
        "nodes": {"n1": {"techs": {"pv": {}, "ccgt": {}, "dem": {}}}},
        "data_tables": {
            "pv_max": {"table": "pv_max", "rows": "timesteps", "columns": "techs", "add_dims": {"inputs": "source_use_max", "nodes": "n1"}},
            "demand": {"table": "demand", "rows": "timesteps", "columns": "techs", "add_dims": {"inputs": "sink_use_equals", "nodes": "n1"}},
        },
    }
    m = calliope.read_dict(model_dict, data_table_dfs=data_table_dfs)
    m.inputs["source_use_max"].loc[{"nodes": "n1", "techs": "pv"}] = pv_max_gw
    m.inputs["timestep_weights"] = ("timesteps", weights_h)
    m.build()
    m.solve()

    su = m.results.source_use.sel(nodes="n1", techs="pv").values
    smax = m.inputs.source_use_max.sel(nodes="n1", techs="pv").values
    got = float(m.results.total_curtailment.sel(nodes="n1", techs="pv").item())
    avail_gwh = float((smax * weights_h).sum())
    used_gwh = float((su * weights_h).sum())
    true_curt = 1.0 - used_gwh / avail_gwh
    curt_gwh_reported = got * avail_gwh
    curt_gwh_true = true_curt * avail_gwh

    out = {
        "label": args.label,
        "sum_timestep_weights_h": float(weights_h.sum()),
        "pv_available_GWh_yr": avail_gwh,
        "pv_used_GWh_yr": used_gwh,
        "curtailment_reported_frac": got,
        "curtailment_true_weighted_frac": true_curt,
        "err_pp": (got - true_curt) * 100.0,
        "curtailment_reported_GWh_yr": curt_gwh_reported,
        "curtailment_true_GWh_yr": curt_gwh_true,
        "err_GWh_yr": curt_gwh_reported - curt_gwh_true,
    }
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(f"Wrote {args.out}: got={got*100:.2f}% vs true={true_curt*100:.2f}% ({out['err_pp']:+.2f} pp, {out['err_GWh_yr']:+.1f} GWh/yr)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
