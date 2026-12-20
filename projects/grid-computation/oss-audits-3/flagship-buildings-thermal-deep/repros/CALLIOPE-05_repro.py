"""Standalone reproducer for CALLIOPE-05: total_curtailment omits timestep_weights.

In src/calliope/math/base.yaml:1431:
    1 - (sum(source_use, over=timesteps) / sum(source_use_max * $source_scaler, over=timesteps))
omits `* timestep_weights` in both numerator and denominator, distorting curtailment on
weighted / representative-day models.
"""

import sys

import calliope
import pandas as pd


def main() -> int:
    ts = pd.date_range("2020-01-01", periods=4, freq="h")
    data_table_dfs = {
        "source_max": pd.DataFrame({"pv": [10.0, 10.0, 2.0, 2.0]}, index=ts),
        "demand": pd.DataFrame({"dem": [5.0, 5.0, 2.0, 2.0]}, index=ts),
    }
    model_dict = {
        "config": {
            "init": {"name": "curtailment_weight_test"},
            "build": {"backend": "highs"},
            "solve": {"solver": "highs"},
        },
        "techs": {
            "pv": {"base_tech": "supply", "carrier_out": "power", "source_cap_max": 100.0, "flow_cap_max": 100.0},
            "dem": {"base_tech": "demand", "carrier_in": "power"},
        },
        "nodes": {"n1": {"techs": {"pv": {}, "dem": {}}}},
        "data_tables": {
            "source_max": {"table": "source_max", "rows": "timesteps", "columns": "techs", "add_dims": {"inputs": "source_use_max", "nodes": "n1"}},
            "demand": {"table": "demand", "rows": "timesteps", "columns": "techs", "add_dims": {"inputs": "sink_use_equals", "nodes": "n1"}},
        },
    }
    m = calliope.read_dict(model_dict, data_table_dfs=data_table_dfs)
    m.inputs["source_use_max"].loc[{"nodes": "n1", "techs": "pv"}] = [10.0, 10.0, 2.0, 2.0]
    m.inputs["timestep_weights"] = ("timesteps", [10.0, 10.0, 1.0, 1.0])
    m.build()
    m.solve()

    w = m.inputs.timestep_weights.values
    su = m.results.source_use.sel(nodes="n1", techs="pv").values
    sumax = m.inputs.source_use_max.sel(nodes="n1", techs="pv").values
    got = float(m.results.total_curtailment.sel(nodes="n1", techs="pv").item())
    expected = float(1.0 - (su * w).sum() / (sumax * w).sum())
    print(f"total_curtailment={got:.6f}, expected_weighted={expected:.6f}, err={(got-expected)*100:+.2f} pp")
    if abs(got - expected) > 1e-6:
        print("FAIL: total_curtailment ignores timestep_weights.")
        return 1
    print("PASS: total_curtailment matches timestep-weighted curtailment.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
