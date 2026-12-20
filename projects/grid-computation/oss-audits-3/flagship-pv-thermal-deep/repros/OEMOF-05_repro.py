"""Reproducer for OEMOF-05: storage_costs in TSAM mode crashes with AttributeError
because GenericStorageBlock and GenericInvestmentStorageBlock reference
non-existent m.TIMESTEPS_ORIGINAL and self.storage_content.

Exits 1 on unpatched HEAD (cb22cd570f5d717f02c76d228b8bd07d70691f13), 0 when patched.
"""

import math
import sys

import pandas as pd
from oemof import solph


def _run_tsam_case(investment: bool) -> tuple[float, float]:
    ti = pd.date_range("2022-01-01", periods=4, freq="h")
    es = solph.EnergySystem(
        timeindex=ti,
        tsa_parameters={"timesteps_per_period": 2, "order": [0, 1, 1, 0]},
        infer_last_interval=True,
    )
    b = solph.Bus(label="el")
    es.add(b)
    es.add(solph.components.Source(label="wind", outputs={b: solph.Flow(fix=[1000, 0, 0, 50], nominal_capacity=1)}))
    es.add(solph.components.Sink(label="demand", inputs={b: solph.Flow(fix=[100] * 4, nominal_capacity=1)}))
    es.add(solph.components.Sink(label="excess", inputs={b: solph.Flow()}))
    nom = solph.Investment(ep_costs=0.0, maximum=2000) if investment else 2000
    cost = 0.5
    st = solph.components.GenericStorage(
        label="st",
        nominal_capacity=nom,
        inputs={b: solph.Flow()},
        outputs={b: solph.Flow()},
        loss_rate=0.01,
        inflow_conversion_factor=0.9,
        outflow_conversion_factor=0.8,
        storage_costs=cost,
    )
    es.add(st)
    m = solph.Model(es)
    m.solve(solver="highs")

    blk = m.GenericInvestmentStorageBlock if investment else m.GenericStorageBlock
    expected = 0.0
    for p, i, g in m.TIMEINDEX_CLUSTER:
        k = es.tsa_parameters[p]["order"][i]
        soc_end = (
            float(blk.inter_storage_content[st, i].value) * (0.99 ** (g + 1))
            + float(blk.intra_storage_delta[st, p, k, g + 1].value)
        )
        expected += soc_end * cost
    return float(m.objective()), expected


def main() -> int:
    failed = False
    for inv in (False, True):
        name = "GenericInvestmentStorage" if inv else "GenericStorage"
        try:
            got, expected = _run_tsam_case(inv)
        except Exception as exc:
            print(f"OEMOF-05 FAIL ({name}): {type(exc).__name__}: {exc}")
            failed = True
            continue
        print(f"OEMOF-05 ({name}): got={got:.6f}, expected_from_soc={expected:.6f}")
        if not math.isclose(got, expected, rel_tol=1e-6, abs_tol=1e-6):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
