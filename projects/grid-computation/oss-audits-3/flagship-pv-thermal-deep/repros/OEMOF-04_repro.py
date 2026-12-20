"""Reproducer for OEMOF-04: processing._calculate_soc_from_inter_and_intra_soc
double-counts cumulative i_offset when advancing t_offset across periods.

Exits 1 on unpatched HEAD (cb22cd570f5d717f02c76d228b8bd07d70691f13), 0 when patched.
"""

import sys

import pandas as pd
from oemof import solph
from oemof.solph.processing import _calculate_soc_from_inter_and_intra_soc


def main() -> int:
    tsa_parameters = [
        {"timesteps_per_period": 2, "order": [0, 1], "occurrences": {0: 1, 1: 1}, "timesteps": 2},
        {"timesteps_per_period": 2, "order": [0, 1], "occurrences": {0: 1, 1: 1}, "timesteps": 2},
        {"timesteps_per_period": 2, "order": [0, 1], "occurrences": {0: 1, 1: 1}, "timesteps": 2},
    ]
    # 3 periods * 2 clusters/period * 2 timesteps/cluster = 12 timesteps
    loss_rate = [0.01 * (idx + 1) for idx in range(12)]
    bus = solph.Bus(label="b")
    storage = solph.components.GenericStorage(
        label="st",
        nominal_capacity=10,
        loss_rate=loss_rate,
        inputs={bus: solph.Flow()},
        outputs={bus: solph.Flow()},
    )
    soc = {
        "inter": pd.DataFrame({"value": [1.0] * 7}),
        "intra": {
            (p, k): pd.DataFrame({"value": [0.0, 0.0, 0.0]})
            for p in range(3)
            for k in range(2)
        },
    }
    try:
        out = _calculate_soc_from_inter_and_intra_soc(soc, storage, tsa_parameters)
    except IndexError as exc:
        print(f"OEMOF-04 FAIL: {type(exc).__name__}: {exc}")
        return 1

    # Verify exact retention factor for period 2, cluster 0 (starts at t=8 -> loss_rate[8]=0.09)
    expected_t9 = 1.0 * (1.0 - loss_rate[8])
    got_t9 = float(out.loc[out["timestep"] == 9, "value"].iloc[0])
    print(f"OEMOF-04 OK: got_t9={got_t9:.6f}, expected_t9={expected_t9:.6f}")
    if abs(got_t9 - expected_t9) > 1e-12:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
