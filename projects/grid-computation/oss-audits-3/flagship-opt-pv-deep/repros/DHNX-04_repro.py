"""Reproducer for DHNX-04: add_transformer passes removed oemof.solph < 0.6
keyword `summed_max` to solph.Flow despite pyproject.toml requiring
oemof.solph >= 0.6.2 (causing TypeError on every transformer model).

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import pandas as pd
from dhnx.network import ThermalNetwork
from dhnx.optimization.optimization_models import setup_optimise_investment


def main() -> int:
    tn = ThermalNetwork()
    tn.components["producers"] = pd.DataFrame(
        {"lat": [0.0], "lon": [0.0]}, index=pd.Index(["0"], name="id")
    )
    tn.components["consumers"] = pd.DataFrame(
        {"lat": [1.0], "lon": [0.0], "P_heat_max": [10.0]},
        index=pd.Index(["0"], name="id"),
    )
    tn.components["forks"] = pd.DataFrame(
        {"lat": [0.5], "lon": [0.0]}, index=pd.Index(["0"], name="id")
    )
    tn.components["pipes"] = pd.DataFrame(
        {
            "from_node": ["producers-0", "forks-0"],
            "to_node": ["forks-0", "consumers-0"],
            "length": [1.0, 1.0],
            "existing": [0, 0],
        },
        index=pd.Index(["0", "1"], name="id"),
    )
    tn.sequences["consumers"] = {
        "heat_flow": pd.DataFrame({"0": [10.0, 10.0]}, index=[0, 1])
    }

    for invest_flag in (False, True):
        invest_options = {
            "producers": {
                "bus": pd.DataFrame(
                    [
                        ["heat", 1, 0, 0, 99999, 99999],
                        ["gas", 1, 0, 0, 99999, 99999],
                    ],
                    columns=[
                        "label_2", "active", "excess", "shortage",
                        "shortage costs", "excess costs",
                    ],
                ),
                "source": pd.DataFrame([["gas", 1.0]], columns=["label_2", "variable_costs"]),
                "transformer": pd.DataFrame(
                    [
                        {
                            "label_3": "boiler",
                            "active": 1,
                            "type": "1-in_1-out",
                            "in_1": "gas",
                            "out_1": "heat",
                            "invest": invest_flag,
                            "installed": 100.0,
                            "capex": 10.0,
                            "service": 1.0,
                            "min_invest": 0.0,
                            "max_invest": 100.0,
                            "eff_out_1": 0.8,
                            "in_1_sum_max": 2.0,
                            "variable_costs": 0.0,
                        }
                    ]
                ),
            },
            "consumers": {
                "bus": pd.DataFrame(
                    [["heat", 1, 0, 0, 99999, 99999]],
                    columns=[
                        "label_2", "active", "excess", "shortage",
                        "shortage costs", "excess costs",
                    ],
                ),
                "demand": pd.DataFrame([["heat", 1.0]], columns=["label_2", "nominal_capacity"]),
            },
            "network": {
                "pipes": pd.DataFrame(
                    [
                        {
                            "label_3": "pipeA",
                            "active": 1,
                            "capex_pipes": 1.0,
                            "fix_costs": 0.0,
                            "cap_max": 100.0,
                            "cap_min": 0.0,
                            "nonconvex": 0,
                            "l_factor": 0.0,
                            "l_factor_fix": 0.0,
                        }
                    ]
                ),
            },
        }
        try:
            m = setup_optimise_investment(
                tn, invest_options, heat_demand="series", num_ts=2, solver="highs", solve_kw={"tee": False}
            )
            print(f"invest={invest_flag}: OK ({len(m.nodes)} nodes)")
        except Exception as exc:
            print(f"invest={invest_flag}: FAIL {type(exc).__name__}: {exc}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
