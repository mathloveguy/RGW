"""Reproducer for TSAM-01: rescale_representatives() computes wrong scale_ub.

At src/tsam/pipeline/rescale.py:113-117:
    scale_ub = 1.0
    if normalize_column_means:
        scale_ub = (
            scale_ub * original_data[column].max() / original_data[column].mean()
        )
After MinMaxScaler + division by normalized_mean = (mean - min) / (max - min),
the true upper bound in normalized space is 1.0 / normalized_mean =
(max - min) / (mean - min), NOT max / mean.
- Positive-offset baseload (min=50, mean=59, max=100): true unclipped peak is
  97.3684 (= 50 + 50 * 43.2 / 45.6), whereas buggy scale_ub=1.6949 clips it
  to 65.2542 (-33.0% below unclipped peak, -34.7% below original max).
- Negative-mean series (e.g., net load or negative electricity price):
  scale_ub < 0 < lower=0.0, collapsing the series far below orig min
  (372.73% integral error on load - 70.0).
- Near-zero negative mean (-1e-14 IEEE-754 centered residual):
  scale_ub blows up negative, collapsing the series to ~ -1e17!
"""

import warnings

import numpy as np
import pandas as pd

import tsam
from tsam.config import ClusterConfig


def main() -> None:
    idx = pd.date_range("2025-01-01", periods=24 * 10, freq="h")
    # Case A: positive-offset baseload (8 days 50..60, 1 day 100, 1 day 50)
    load = np.concatenate(
        [
            np.full(24 * 8, 50.0) + np.tile(np.linspace(0, 10, 24), 8),
            np.full(24, 100.0),
            np.full(24, 50.0),
        ]
    )
    df_base = pd.DataFrame({"load": load}, index=idx)
    res_base = tsam.aggregate(
        df_base,
        n_clusters=2,
        period_duration="24h",
        cluster=ClusterConfig(
            method="hierarchical", representation="medoid", scale_by_column_means=True
        ),
        preserve_column_means=True,
    )
    expected_peak = 50.0 + 50.0 * (43.2 / 45.6)  # 97.368421...
    base_max = float(res_base.reconstructed["load"].max())
    print(
        f"Case A baseload: reconstructed max={base_max:.6f}, expected unclipped peak={expected_peak:.6f} "
        f"(true norm ub=5.5556 vs buggy max/mean=1.6949)"
    )

    # Case B: negative-mean series (e.g., net load or negative electricity price)
    df_neg = pd.DataFrame({"price": load - 70.0}, index=idx)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res_neg = tsam.aggregate(
            df_neg,
            n_clusters=2,
            period_duration="24h",
            cluster=ClusterConfig(
                method="hierarchical",
                representation="medoid",
                scale_by_column_means=True,
            ),
            preserve_column_means=True,
        )
    neg_mean_orig = float(df_neg["price"].mean())
    neg_mean_rec = float(res_neg.reconstructed["price"].mean())
    neg_min_rec = float(res_neg.reconstructed["price"].min())
    neg_dev = float(res_neg._rescale_deviations["deviation_pct"].iloc[0])
    print(
        f"Case B neg-mean: orig min=-20.0, mean={neg_mean_orig:.4f}; "
        f"rec min={neg_min_rec:.4f}, mean={neg_mean_rec:.4f}, dev={neg_dev:.2f}%"
    )

    # Case C: near-zero negative mean (IEEE-754 centered series)
    demand_c = np.full(24 * 10, 50.0)
    demand_c[: 24 * 5] += np.tile(np.linspace(0, 15, 24), 5)
    demand_c[24 * 5 : 24 * 8] += np.tile(np.linspace(0, 20, 24), 3)
    demand_c[24 * 8 : 24 * 9] += 50.0
    demand_c[24 * 9 :] += np.array([0.0] * 20 + [50.0] * 4)
    df_zero = pd.DataFrame({"net": demand_c - demand_c.mean()}, index=idx)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res_zero = tsam.aggregate(
            df_zero,
            n_clusters=2,
            period_duration="24h",
            cluster=ClusterConfig(
                method="hierarchical",
                representation="medoid",
                scale_by_column_means=True,
            ),
            preserve_column_means=True,
        )
    zero_min_rec = float(res_zero.reconstructed["net"].min())
    zero_dev = float(res_zero._rescale_deviations["deviation_pct"].iloc[0])
    print(
        f"Case C centered (orig mean={float(df_zero['net'].mean()):.3e}): "
        f"rec min={zero_min_rec:.4e}, dev={zero_dev:.4e}%"
    )

    assert np.isclose(base_max, expected_peak, atol=1e-4), (
        f"TSAM-01a: baseload peak clipped to {base_max:.4f} (expected {expected_peak:.4f})"
    )
    assert (
        np.isclose(neg_mean_rec, neg_mean_orig, atol=1e-4)
        and neg_min_rec >= -20.0 - 1e-6
    ), (
        f"TSAM-01b: negative-mean series collapsed (min={neg_min_rec:.4f}, mean={neg_mean_rec:.4f}, dev={neg_dev:.2f}%)"
    )
    assert (
        np.isclose(res_zero.reconstructed["net"].mean(), float(df_zero["net"].mean()), atol=1e-4)
        and zero_min_rec >= float(df_zero["net"].min()) - 1e-6
    ), f"TSAM-01c: centered series collapsed (min={zero_min_rec:.4e}, dev={zero_dev:.4e}%)"
    print("PASS: rescale_representatives uses exact normalized upper bound.")


if __name__ == "__main__":
    main()
