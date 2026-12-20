"""Reproducer for OEMOF-03: GenericInvestmentStorageBlock._inter_storage_balance_rule
ignores TSAM segments and applies only the final timestep's loss_rate.

Exits 1 on unpatched HEAD (cb22cd570f5d717f02c76d228b8bd07d70691f13), 0 when patched.
"""

import math
import sys

import pandas as pd
from oemof import solph


def main() -> int:
    tindex = pd.date_range("2022-01-01", periods=4, freq="h")
    es = solph.EnergySystem(
        timeindex=tindex,
        tsa_parameters={
            "timesteps_per_period": 4,
            "order": [0, 1],
            "segments": {(0, 0): 1, (0, 1): 3, (1, 0): 2, (1, 1): 2},
        },
        infer_last_interval=True,
    )
    bus = solph.Bus(label="el")
    es.add(bus)
    es.add(solph.components.Source(label="src", outputs={bus: solph.Flow()}))
    es.add(
        solph.components.Sink(
            label="sink",
            inputs={bus: solph.Flow(nominal_capacity=1, fix=[1, 0, 1, 0])},
        )
    )
    loss_rates = [0.1, 0.2, 0.05, 0.3]
    st_fix = solph.components.GenericStorage(
        label="st_fix",
        nominal_capacity=10,
        loss_rate=loss_rates,
        inputs={bus: solph.Flow()},
        outputs={bus: solph.Flow()},
    )
    st_inv = solph.components.GenericStorage(
        label="st_inv",
        nominal_capacity=solph.Investment(ep_costs=10, maximum=20),
        loss_rate=loss_rates,
        inputs={bus: solph.Flow()},
        outputs={bus: solph.Flow()},
    )
    es.add(st_fix, st_inv)
    model = solph.Model(es)

    expected = (1 - 0.1) ** 1 * (1 - 0.2) ** 3

    def _retention_coeff(constr, storage):
        expr = constr.expr
        # expr is inter[1] - coeff * inter[0] - intra[...] == 0
        for arg, coeff in zip(expr.args[0].args, [1] * len(expr.args[0].args)):
            s = str(arg)
            if "inter_storage_content" in s and f"[{storage.label},0]" in s:
                return float(-arg.arg(0))
        raise RuntimeError(f"Could not extract retention coeff from {expr}")

    # Extract coefficient cleanly via Pyomo differentiate / linear_repn
    from pyomo.repn import generate_standard_repn

    repn_fix = generate_standard_repn(
        model.GenericStorageBlock.inter_balance[st_fix, 0].body
    )
    repn_inv = generate_standard_repn(
        model.GenericInvestmentStorageBlock.inter_balance[st_inv, 0].body
    )
    coeff_fix = -next(
        c
        for v, c in zip(repn_fix.linear_vars, repn_fix.linear_coefs)
        if v is model.GenericStorageBlock.inter_storage_content[st_fix, 0]
    )
    coeff_inv = -next(
        c
        for v, c in zip(repn_inv.linear_vars, repn_inv.linear_coefs)
        if v is model.GenericInvestmentStorageBlock.inter_storage_content[st_inv, 0]
    )
    rel_err = abs(coeff_inv - expected) / expected
    print(
        f"OEMOF-03: expected={expected:.6f}, GenericStorage={coeff_fix:.6f}, "
        f"GenericInvestmentStorage={coeff_inv:.6f}, rel_err={rel_err:.4%}"
    )
    if not math.isclose(coeff_inv, expected, rel_tol=1e-9):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
