"""Standalone reproducer for OGE-01 (singularity-energy/open-grid-emissions).

Pinned HEAD: ed4d7a0820752c70d5c62fb7af74696e6157c4fa (src/oge/consumed.py:467-498)
Bug: HourlyConsumed.output_results sums emission mass skipping NaN (unsolved hours)
while summing net_consumed_mwh across all hours, biasing monthly/annual rates
downward and turning all-NaN periods into 0.0 instead of NaN.

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/open-grid-emissions/src \
      /tmp/rgw_oss_4/emissions-lca/venv_oge/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/OGE-01_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
import pandas as pd
import oge.consumed as consumed


def main() -> int:
    hours = pd.date_range("2025-01-01", periods=4, freq="h", tz="UTC", name="datetime_utc")
    hc = object.__new__(consumed.HourlyConsumed)
    hc.year = 2025
    hc.prefix = "2025/"
    hc.skip_outputs = True
    hc.regions = ["A"]
    hc.import_regions = []
    hc.generation_regions = []
    hc.generation = pd.DataFrame({"A": [100.0] * 4}, index=hours)
    hc.demand = pd.DataFrame({"A": [100.0] * 4}, index=hours)
    hc.ba_ref = pd.DataFrame({"timezone_local": ["UTC"]}, index=["A"])
    hc.results = {"A": pd.DataFrame(index=hours, dtype=np.float64)}
    for pol in consumed.POLLUTANTS:
        for adj in consumed.ADJUSTMENTS:
            rcol = consumed.get_pollutant_rate_column_name(pol, adj, generated=False)
            mcol = consumed.get_pollutant_mass_column_name(pol, adj)
            hc.results["A"][rcol] = [1000.0, 1000.0, 1000.0, np.nan]
            hc.results["A"][mcol] = np.nan
    hc.results["A"]["net_consumed_mwh"] = np.nan
    hc.results["A"]["consumed_nox_rate_lb_per_mwh_for_electricity"] = np.nan

    captured = {}
    orig_output = consumed.output_to_results
    consumed.output_to_results = lambda df, year, ba, path, prefix, skip_outputs=False: captured.__setitem__(
        path, df.copy()
    )
    try:
        hc.output_results()
    finally:
        consumed.output_to_results = orig_output

    failed = False
    for label, path in [("monthly", "/carbon_accounting/monthly/"), ("annual", "/carbon_accounting/annual/")]:
        out = captured[path]
        co2_rate = float(out["consumed_co2_rate_lb_per_mwh_for_electricity"].iloc[0])
        nox_rate = float(out["consumed_nox_rate_lb_per_mwh_for_electricity"].iloc[0])
        pct_bias = (co2_rate - 1000.0) / 1000.0 * 100.0
        print(f"{label}: CO2={co2_rate:.2f} lb/MWh (expected 1000.00, bias={pct_bias:+.2f}%), NOx={nox_rate} (expected nan)")
        if not np.isclose(co2_rate, 1000.0) or not pd.isna(nox_rate):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
