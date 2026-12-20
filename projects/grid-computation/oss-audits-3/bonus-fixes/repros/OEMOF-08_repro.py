#!/usr/bin/env python3
"""Standalone reproducer for OEMOF-08.

All four TSAM inter-period storage level limit rules in
`src/oemof/solph/components/_generic_storage.py` (lines 718, 750, 1852, 1889)
compute `t = m.get_timestep_from_tsam_timestep(p, i, g)` using the occurrence
sequence position `i` (`0..len(order)-1`) instead of the typical-period
cluster index `k = m.es.tsa_parameters[p]["order"][i]`, even though `tk` is
computed from `k` on the adjacent line.

Case A (`order = [0, 1, 0]`, `len(order) > n_clusters`): crashes with
`IndexError` when `loss_rate`, `min_storage_level`, or `max_storage_level` is
a cluster-length sequence (for both `GenericStorage` and `GenericStorage` with
`Investment`).

Case B (`order = [1, 0]`, reordered clusters): builds without crashing but
silently reads cluster `i`'s `min_storage_level`, `max_storage_level`, and
`loss_rate` instead of cluster `k`'s.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import math
import sys

import pandas as pd
from pyomo.repn import generate_standard_repn

from oemof import solph


def _build_model(order: list[int], invest: bool) -> tuple[solph.Model, solph.components.GenericStorage]:
    tindex = pd.date_range("2022-01-01", periods=4, freq="h")
    es = solph.EnergySystem(
        timeindex=tindex,
        tsa_parameters={"timesteps_per_period": 2, "order": order},
        infer_last_interval=True,
    )
    bus = solph.Bus(label="el")
    es.add(bus)
    es.add(solph.components.Source(label="src", outputs={bus: solph.Flow()}))
    es.add(solph.components.Sink(label="sink", inputs={bus: solph.Flow()}))
    kwargs = dict(
        label="st",
        loss_rate=[0.01, 0.02, 0.10, 0.20],
        min_storage_level=[0.1, 0.1, 0.3, 0.3],
        max_storage_level=[0.6, 0.6, 0.9, 0.9],
        inputs={bus: solph.Flow()},
        outputs={bus: solph.Flow()},
    )
    if invest:
        st = solph.components.GenericStorage(nominal_capacity=solph.Investment(ep_costs=10, maximum=100), **kwargs)
    else:
        st = solph.components.GenericStorage(nominal_capacity=100, **kwargs)
    es.add(st)
    return solph.Model(es), st


def _extract_inter_max(model: solph.Model, st, invest: bool, i: int, g: int) -> tuple[float, float]:
    blk = model.GenericInvestmentStorageBlock if invest else model.GenericStorageBlock
    cstr = blk.storage_inter_maximum_level[st, 0, i, g]
    repn = generate_standard_repn(cstr.body)
    inter_var = blk.inter_storage_content[st, i]
    loss_coeff = next(
        float(c) for v, c in zip(repn.linear_vars, repn.linear_coefs) if v is inter_var
    )
    if invest:
        cap_var = blk.storage_capacity[st, 0]
        max_lvl = -next(
            float(c) for v, c in zip(repn.linear_vars, repn.linear_coefs) if v is cap_var
        )
    else:
        max_lvl = float(cstr.upper()) / 100.0
    return loss_coeff, max_lvl


def _extract_inter_min(model: solph.Model, st, invest: bool, i: int, g: int) -> tuple[float, float]:
    blk = model.GenericInvestmentStorageBlock if invest else model.GenericStorageBlock
    cstr = blk.storage_inter_minimum_level[st, 0, i, g]
    repn = generate_standard_repn(cstr.body)
    inter_var = blk.inter_storage_content[st, i]
    # For GenericStorage (lhs <= rhs), Pyomo moves rhs to body with lower=lhs -> -rhs <= -lhs.
    # For GenericInvestmentStorage (lhs <= rhs, both vars), body is lhs - rhs <= 0.
    sign = -1.0 if invest else 1.0
    loss_coeff = sign * next(
        float(c) for v, c in zip(repn.linear_vars, repn.linear_coefs) if v is inter_var
    )
    if invest:
        cap_var = blk.storage_capacity[st, 0]
        min_lvl = next(
            float(c) for v, c in zip(repn.linear_vars, repn.linear_coefs) if v is cap_var
        )
    else:
        min_lvl = float(cstr.lower()) / 100.0 if cstr.lower() is not None else float(-cstr.upper()) / 100.0
    return loss_coeff, min_lvl


def main() -> int:
    failed = False
    for invest in (False, True):
        kind = "GenericInvestmentStorage" if invest else "GenericStorage"
        # Case A: len(order) = 3 > n_clusters = 2
        try:
            _build_model(order=[0, 1, 0], invest=invest)
            print(f"{kind} Case A (len(order)>n_clusters): OK")
        except Exception as exc:
            print(f"{kind} Case A (len(order)>n_clusters): FAIL {type(exc).__name__}: {exc}")
            failed = True

        # Case B: reordered order = [1, 0]; at i=0, k=1 -> tk = 2 (g=0) and 3 (g=1)
        m, st = _build_model(order=[1, 0], invest=invest)
        loss_max, max_lvl = _extract_inter_max(m, st, invest, i=0, g=1)
        loss_min, min_lvl = _extract_inter_min(m, st, invest, i=0, g=1)
        exp_loss = (1.0 - 0.20) ** 1
        exp_max, exp_min = 0.9, 0.3
        ok = (
            math.isclose(loss_max, exp_loss, rel_tol=1e-9)
            and math.isclose(max_lvl, exp_max, rel_tol=1e-9)
            and math.isclose(loss_min, exp_loss, rel_tol=1e-9)
            and math.isclose(min_lvl, exp_min, rel_tol=1e-9)
        )
        print(
            f"{kind} Case B (order=[1,0], i=0, k=1, g=1): "
            f"max=(loss={loss_max:.4f}, lvl={max_lvl:.2f}) min=(loss={loss_min:.4f}, lvl={min_lvl:.2f}) "
            f"expected=(loss={exp_loss:.4f}, max={exp_max:.2f}, min={exp_min:.2f}) -> {'OK' if ok else 'FAIL'}"
        )
        if not ok:
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
