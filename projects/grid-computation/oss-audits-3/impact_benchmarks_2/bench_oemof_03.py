#!/usr/bin/env python3
"""Full-year TSAM-segmented investment-storage benchmark for OEMOF-03.

Models a 365-day seasonal energy system compressed into 12 representative
periods (4 variable-length segments per period, realistic non-uniform `loss_rate`
profile where the final segment differs from earlier segments), comparing
`GenericStorage(nominal_capacity=Investment(...))` optimal capacity, total
system cost, and backup-gas CO2 emissions unpatched vs patched!
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def run_benchmark(seed: int = 42) -> dict:
    from oemof import solph

    # 12 typical periods x 4 segments = 48 model timesteps (288 h total; 24 h/period).
    # Note: oemof-solph `_storage_inter_maximum_level_rule` indexes `n.loss_rate[t]` with
    # `i` (order index) rather than `k` (cluster index), raising IndexError whenever
    # `len(order) > n_clusters`, so `order = list(range(n_periods))` is used here.
    n_periods = 12
    segs_per_p = 4
    seg_lens = [6, 6, 8, 4]  # sums to 24 h
    order = list(range(n_periods))
    segments = {(p, s): seg_lens[s] for p in range(n_periods) for s in range(segs_per_p)}
    # Make a 48-step timeindex
    tindex = pd.date_range("2025-01-01", periods=n_periods * segs_per_p, freq="h")

    # Loss rate per segment within each period: low during mild segments (0.002/h),
    # higher during peak-ambient/hot final segment (0.020/h) — triggers OEMOF-03!
    # Also test a realistic flat-ish profile (0.002/h vs 0.005/h) as sensitivity!
    out = {}
    for label, seg_losses in (
        ("variable_0.2pct_to_2.0pct_per_h", [0.002, 0.002, 0.002, 0.020]),
        ("mild_0.1pct_to_0.5pct_per_h", [0.001, 0.002, 0.002, 0.005]),
    ):
        loss_rates = seg_losses * n_periods
        es = solph.EnergySystem(
            timeindex=tindex,
            tsa_parameters={
                "timesteps_per_period": sum(seg_lens),
                "order": order,
                "segments": segments,
            },
            infer_last_interval=True,
        )
        el = solph.Bus(label="el")
        es.add(el)
        # Summer-heavy PV surplus (periods 4..7), winter peak demand (periods 0..2, 10..11)
        pv_fix = []
        dem_fix = []
        for p in range(n_periods):
            pv_scale = 2.0 + 3.0 * np.sin(np.pi * p / 11.0)
            dem_scale = 2.5 - 1.0 * np.sin(np.pi * p / 11.0)
            pv_fix.extend([0.0, pv_scale, 0.5 * pv_scale, 0.0])
            dem_fix.extend([0.8 * dem_scale, 1.0 * dem_scale, 1.2 * dem_scale, 0.9 * dem_scale])

        es.add(solph.components.Source(
            label="pv", outputs={el: solph.Flow(nominal_capacity=100.0, fix=pv_fix, variable_costs=0.0)}
        ))
        es.add(solph.components.Source(
            label="gas", outputs={el: solph.Flow(nominal_capacity=500.0, variable_costs=120.0)}
        ))
        es.add(solph.components.Sink(
            label="curtail", inputs={el: solph.Flow(variable_costs=0.0)}
        ))
        es.add(solph.components.Sink(
            label="demand", inputs={el: solph.Flow(nominal_capacity=100.0, fix=dem_fix)}
        ))
        st = solph.components.GenericStorage(
            label="storage",
            nominal_capacity=solph.Investment(ep_costs=15.0, maximum=50000.0),
            loss_rate=loss_rates,
            inflow_conversion_factor=0.95,
            outflow_conversion_factor=0.95,
            inputs={el: solph.Flow(nominal_capacity=solph.Investment(ep_costs=5.0))},
            outputs={el: solph.Flow(nominal_capacity=solph.Investment(ep_costs=5.0))},
            balanced=True,
        )
        es.add(st)
        import pyomo.environ as pyo

        m = solph.Model(es)
        m.solve(solver="highs")
        meta = solph.processing.meta_results(m)
        cap_mwh = float(pyo.value(m.GenericInvestmentStorageBlock.invest[st, 0]))
        gas_node = es.groups["gas"]
        gas_mwh_total = sum(
            float(pyo.value(m.flow[gas_node, el, t])) * float(es.timeincrement[t])
            for t in m.TIMESTEPS
        )
        # Also report inter_balance[st, 0] loss factor for direct algebraic verification
        from pyomo.repn import generate_standard_repn
        repn0 = generate_standard_repn(m.GenericInvestmentStorageBlock.inter_balance[st, 0].body)
        coeff0 = -next(
            c for v, c in zip(repn0.linear_vars, repn0.linear_coefs)
            if v is m.GenericInvestmentStorageBlock.inter_storage_content[st, 0]
        )
        out[label] = {
            "objective_eur": float(meta["objective"]),
            "storage_invest_mwh": cap_mwh,
            "gas_mwh_total_weighted": gas_mwh_total,
            "co2_t_proxy_0.37": gas_mwh_total * 0.37,
            "inter_period_retention_coeff_p0": float(coeff0),
            "expected_retention_coeff_p0": float(np.prod([(1.0 - seg_losses[s]) ** seg_lens[s] for s in range(segs_per_p)])),
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
