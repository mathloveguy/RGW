"""Reproducer for TSAM-02: partial-period rescaling includes padded head rows.

At src/tsam/pipeline/orchestrator.py:664-685 and src/tsam/pipeline/rescale.py:97:
`rescale_representatives()` runs BEFORE the partial-period occurrence-count
adjustment (lines 678-684) and targets `profiles_df` (which includes head rows
padded onto the final short period by `unstack_to_periods()`). As a result,
`_rescale_deviations` falsely reports deviation_pct=0.0, converged=True while
both the weighted-representative mean and the reconstructed mean deviate
significantly from `original_data`.
"""

import warnings

import numpy as np
import pandas as pd

import tsam
from tsam.config import ClusterConfig


def main() -> None:
    idx = pd.date_range("2025-01-01", periods=24 * 3 + 6, freq="h")  # 78h = 3.25 days
    vals = np.concatenate(
        [
            np.array([100.0] * 18 + [10.0] * 6),  # day 0 (first 18h padded onto day 3!)
            np.array([10.0] * 12 + [30.0] * 12),  # day 1
            np.array([10.0] * 12 + [20.0] * 12),  # day 2
            np.full(6, 10.0),  # partial day 3
        ]
    )
    df = pd.DataFrame({"load": vals}, index=idx)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = tsam.aggregate(
            df,
            n_clusters=2,
            period_duration="24h",
            cluster=ClusterConfig(method="hierarchical", representation="medoid"),
            preserve_column_means=True,
        )
    orig_mean = float(df["load"].mean())
    rep_means = res.cluster_representatives["load"].groupby(level=0).mean()
    weights = pd.Series(res.cluster_counts)
    weighted_rep_mean = float((rep_means * weights).sum() / weights.sum())
    rec_mean = float(res.reconstructed["load"].mean())
    w_err_pct = 100.0 * (weighted_rep_mean - orig_mean) / orig_mean
    r_err_pct = 100.0 * (rec_mean - orig_mean) / orig_mean
    reported_dev = float(res._rescale_deviations["deviation_pct"].iloc[0])
    print(f"Original mean (78h):       {orig_mean:.6f}")
    print(f"Weighted-rep mean (78h):   {weighted_rep_mean:.6f} ({w_err_pct:+.2f}% error)")
    print(f"Reconstructed mean (78h):  {rec_mean:.6f} ({r_err_pct:+.2f}% error)")
    print(f"Reported deviation_pct:    {reported_dev:.6f}%")

    assert np.isclose(weighted_rep_mean, orig_mean, rtol=1e-4), (
        f"TSAM-02 reproduced: weighted-rep mean={weighted_rep_mean:.4f} vs orig={orig_mean:.4f} "
        f"({w_err_pct:+.2f}% error; reconstructed={rec_mean:.4f}, {r_err_pct:+.2f}%) "
        f"while reported deviation_pct={reported_dev:.4f}%"
    )
    print("PASS: partial-period rescaling preserves the unpadded original mean.")


if __name__ == "__main__":
    main()
