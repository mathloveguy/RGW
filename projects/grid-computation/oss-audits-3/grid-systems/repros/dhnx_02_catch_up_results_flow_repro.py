"""Standalone reproducer for DHNX-02: catch_up_results overwrites pipe flow with 0.0 for all earlier pipe types.

Pinned repo: oemof/dhnx @ dev 7cd69cb7d0b2a10cfd636c75d35e2204f113dae1
Location: src/dhnx/optimization/optimization_models.py:730, 744

In `catch_up_results()`, `df.at[r, "flow"] = c[ahp + ".flow"]` runs unconditionally
for every `ahp` in `active_hp`, overwriting real flows of earlier invested pipe types
with `0.0` whenever multiple pipe types are active (as in DHNx's own
`discrete_DN_numbers` example, where 16 of 17 invested pipes report `flow = 0.0`).
Line 730 also passes the built-in function `id` instead of row index `r`.
"""
import os
import sys
import warnings
import dhnx


def main() -> int:
    warnings.filterwarnings("ignore")
    ex = os.environ.get(
        "DHNX_DISCRETE_EXAMPLE",
        "/tmp/rgw_oss_3/grid-systems/dhnx/examples/optimisation/discrete_DN_numbers",
    )
    network = dhnx.network.ThermalNetwork()
    network = network.from_csv_folder(os.path.join(ex, "twn_data"))
    invest_opt = dhnx.input_output.load_invest_options(os.path.join(ex, "invest_data"))
    network.optimize_investment(invest_options=invest_opt, solver="highs")

    res = network.results.optimization["components"]["pipes"]
    invested = res[res["capacity"] > 1e-3]
    zero_flow = invested[invested["flow"].abs() < 1e-6]
    print(f"Invested pipes: {len(invested)}, with flow == 0.0: {len(zero_flow)}")
    if len(zero_flow) > 0:
        print(zero_flow[["from_node", "to_node", "hp_type", "capacity", "flow", "direction"]].head(8).to_string())
        print(f"FAIL: {len(zero_flow)}/{len(invested)} invested pipes had flow silently overwritten with 0.0.")
        return 1
    print("PASS: all invested pipes preserved their non-zero thermal power flow.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
