#!/usr/bin/env python3
"""Batch 2 cases whose earlier scripts cannot run unchanged on the current PyPI releases.

The other ten reproductions run unchanged and print "RESULT: BUG CONFIRMED"
on the releases (see REVIEW.md). This script covers the remaining five:

  linopy 0.10.1   LINOPY-01, LINOPY-02: Model(sparse=True) now needs the
                  opt-in v1 semantics, so only the dense mode is run, with the
                  earlier cases and expected values.
                  LINOPY-03: Variable.drop_vars does not exist in this
                  release, so the objective is written as a weighted sum. Run
                  under the default (legacy) and the opt-in v1 semantics.
  calliope 0.7.0  CALLIOPE-02, CALLIOPE-04: the earlier scripts read a test
                  model from a local clone; this uses the bundled
                  time-clustering example instead.

Usage (one environment per library, Python 3.12):
    pip install linopy==0.10.1 highspy   ->  python release_check_adapted.py linopy
    pip install calliope==0.7.0          ->  python release_check_adapted.py calliope

Exit status 0 when every case behaves as recorded in REVIEW.md.
"""
import logging
import sys
import warnings

warnings.filterwarnings("ignore")
logging.disable(logging.WARNING)


def linopy_cases():
    import numpy as np
    import pandas as pd
    import linopy
    from linopy import Model

    def solve(m):
        m.solve(solver_name="highs", io_api="direct")
        assert m.termination_condition == "optimal", m.termination_condition
        return float(m.objective.value)

    ok = True
    print(f"linopy {linopy.__version__} (default semantics: {linopy.options['semantics']})")

    # LINOPY-01, case 1: min 2x, x >= 5, variable/constraint/objective scaling 10/100/0.001.
    m = Model()
    x = m.add_variables(lower=0.0, name="x", scaling=10.0)
    m.add_constraints(x >= 5.0, name="c", scaling=100.0)
    m.add_objective(2.0 * x, sense="min")
    m.objective.scaling = 0.001
    primal = solve(m)
    md = m.dualize()
    dual = solve(md)
    print(f"LINOPY-01 primal objective {primal:g}, dual objective {dual:g} (ratio {primal / dual:g})")
    ok &= np.isclose(primal / dual, 1e5, rtol=1e-4)

    # LINOPY-02: rolling(t=3, min_periods=3) on 4 steps.
    m = Model()
    t = pd.RangeIndex(4, name="t")
    x = m.add_variables(lower=0.0, upper=10.0, coords=[t], name="x")
    rolled = (1.0 * x + 15.0).rolling(t=3, min_periods=3).sum()
    consts = [float(v) for v in rolled.const.values]
    m.add_constraints(x.rolling(t=3, min_periods=3).sum() >= 25.0, name="roll_lb")
    m.add_objective(x.sum(), sense="min")
    m.solve(solver_name="highs", io_api="direct")
    status = str(m.termination_condition)
    print(f"LINOPY-02 window constants {consts}; status {status} (expected [nan, nan, 45, 45], optimal 30)")
    ok &= consts == [15.0, 30.0, 45.0, 45.0] and status == "infeasible"

    # LINOPY-03: constraints on scalar selections, then dualize.
    results = {}
    for sem in ("legacy", "v1"):
        linopy.options["semantics"] = sem
        m = Model()
        idx = pd.Index(["a", "b"], name="i")
        x = m.add_variables(lower=0.0, coords=[idx], name="x")
        m.add_constraints(x.sel(i="a") >= 2.0, name="c1")
        m.add_constraints(x.sel(i="b") >= 3.0, name="c2")
        m.add_objective((x * pd.Series([4.0, 5.0], index=idx)).sum())
        primal = solve(m)
        try:
            dual = solve(m.dualize())
            results[sem] = f"primal {primal:g}, dual {dual:g}"
        except ValueError as exc:
            results[sem] = f"primal {primal:g}, dualize raises ValueError: {str(exc)[:70]}"
        print(f"LINOPY-03 [{sem}] {results[sem]}")
    linopy.options["semantics"] = "legacy"
    ok &= results["legacy"] == "primal 23, dual 23" and "raises ValueError" in results["v1"]
    return ok


def calliope_cases():
    import calliope

    ok = True
    print(f"calliope {calliope.__version__}")
    common = {"config.init.extra_math": ["storage_inter_cluster"],
              "config.build.backend": "highs", "config.solve.solver": "highs"}

    # CALLIOPE-04: verbose_strings() with the integer clusters coordinate.
    m = calliope.examples.time_clustering(override_dict=common)
    m.build()
    try:
        m.backend.verbose_strings()
        err = None
    except ValueError as exc:
        err = str(exc)
    print(f"CALLIOPE-04 clusters dtype {m.inputs.clusters.dtype}; verbose_strings() error: {err!r}")
    ok &= err is not None and "invalid literal for int()" in err

    # CALLIOPE-02: non-cyclic battery starting half full.
    m = calliope.examples.time_clustering(override_dict={
        **common, "techs.battery.storage_initial": 0.5, "techs.battery.cyclic_storage": False})
    m.build()
    m.solve()
    r = m.results
    cap = r.storage_cap.sel(techs="battery").to_series().dropna()
    node = cap.index[0]
    sic0 = float(r.storage_inter_cluster.sel(techs="battery", nodes=node).isel(datesteps=0))
    st = r.storage.sel(techs="battery", nodes=node).to_series()
    starts = st.groupby(st.index.date).first()
    print(f"CALLIOPE-02 {node}: storage_cap {cap[node]:.3f} kWh; inter-cluster storage on the first day "
          f"{sic0:.4f} (expected {0.5 * cap[node]:.3f})")
    print(f"  intra-cluster storage at the start of each representative day: "
          f"{[round(v, 3) for v in starts.to_list()]}")
    ok &= abs(sic0 - 0.5) < 1e-6 and abs(starts.max() - 0.5 * cap[node]) < 1e-3
    return ok


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else ""
    if which == "linopy":
        ok = linopy_cases()
    elif which == "calliope":
        ok = calliope_cases()
    else:
        print(__doc__)
        return 2
    print("release behaviour as recorded" if ok else "release behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
