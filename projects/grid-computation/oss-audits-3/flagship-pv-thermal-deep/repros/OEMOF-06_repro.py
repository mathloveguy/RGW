"""Reproducer for OEMOF-06: storage_level_constraint in TSAM mode fails with
KeyError on 4-indexed m.flow[...], omits multi-period inter_i offset, and uses
misaligned loss-decay exponents / intra_storage_delta indices.

Exits 1 on unpatched HEAD (cb22cd570f5d717f02c76d228b8bd07d70691f13), 0 when patched.
"""

import sys

import pandas as pd
from oemof import solph
from pyomo.repn import generate_standard_repn


def main() -> int:
    ti = pd.date_range("2022-01-01", periods=4, freq="h")
    es = solph.EnergySystem(
        timeindex=ti,
        tsa_parameters={"timesteps_per_period": 2, "order": [0, 1, 1, 0]},
        infer_last_interval=True,
    )
    b_in = solph.Bus(label="b_in")
    b_mux = solph.Bus(label="b_mux")
    b_out = solph.Bus(label="b_out")
    es.add(b_in, b_mux, b_out)
    st = solph.components.GenericStorage(
        label="st",
        nominal_capacity=10,
        loss_rate=0.1,
        initial_storage_level=0.5,
        inputs={b_mux: solph.Flow(nominal_capacity=5)},
        outputs={b_mux: solph.Flow(nominal_capacity=5)},
    )
    es.add(st)
    es.add(solph.components.Source(label="s_in", outputs={b_in: solph.Flow(nominal_capacity=5)}))
    es.add(solph.components.Sink(label="s_out", inputs={b_out: solph.Flow(nominal_capacity=5)}))
    b_in.outputs[b_mux] = solph.Flow(nominal_capacity=5)
    b_mux.outputs[b_out] = solph.Flow(nominal_capacity=5)

    m = solph.Model(es)
    try:
        solph.constraints.storage_level_constraint(
            m, "mux", st, b_mux, input_levels={b_in: 0.5}, output_levels={b_out: 0.5}
        )
    except Exception as exc:
        print(f"OEMOF-06 FAIL: {type(exc).__name__}: {exc}")
        return 1

    # Check output decay exponent at g=0 is (1-0.1)**1 / 10 = 0.09 (end of step g=0)
    # and input uses intra_storage_delta[..., g] (start of step g=0, i.e., no intra[...,1])
    out_expr = m.mux_output_active_constraint[b_out, 0, 1, 0].body
    out_repn = generate_standard_repn(out_expr)
    inter_coeff_out = next(
        c
        for v, c in zip(out_repn.linear_vars, out_repn.linear_coefs)
        if v is m.GenericStorageBlock.inter_storage_content[st, 1]
    )
    in_expr = m.mux_input_active_constraint[b_in, 0, 1, 0].body
    in_repn = generate_standard_repn(in_expr)
    has_intra_g1_in = any(
        v is m.GenericStorageBlock.intra_storage_delta[st, 0, 1, 1]
        for v in in_repn.linear_vars
    )
    expected_out_coeff = -0.9 / 10.0
    print(
        f"OEMOF-06 check: inter_coeff_out={inter_coeff_out:.6f} "
        f"(expected {expected_out_coeff:.6f}), in_uses_g1={has_intra_g1_in}"
    )
    if abs(inter_coeff_out - expected_out_coeff) > 1e-12 or has_intra_g1_in:
        return 1
    m.solve(solver="highs")
    print("OEMOF-06 OK: TSAM storage_level_constraint built and solved cleanly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
