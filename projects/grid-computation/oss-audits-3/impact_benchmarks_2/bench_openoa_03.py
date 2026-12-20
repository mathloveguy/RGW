#!/usr/bin/env python3
"""Full-year 8,760-h met-tower wind-shear benchmark for OPENOA-03.

Builds a realistic Rayleigh/Weibull hourly wind-speed record (50 m and 100 m
anemometers, mean ~7.5 m/s at 100 m, realistic shear alpha=0.14) where 1.0 m/s
calm/near-cut-in readings occur naturally at ~2%–5% frequencies (quantized to
0.1 m/s or integer 1 m/s SCADA/cup-anemometer reporting), and measures exact
mean u_ref, Weibull A/k, NaN loss, and implied cubic wind-energy proxy (u^3)!
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def run_benchmark(seed: int = 42) -> dict:
    from openoa.utils import met_data_processing as met

    rng = np.random.default_rng(seed)
    n = 8760
    # Weibull wind speed at 100 m (scale 8.5 m/s, shape k=2.0 -> mean ~7.5 m/s)
    ws100 = np.clip(8.5 * rng.weibull(2.0, size=n), 0.3, 25.0)
    alpha_true = 0.14
    ws50 = ws100 * (50.0 / 100.0) ** alpha_true * np.clip(1.0 + 0.05 * rng.normal(size=n), 0.7, 1.3)

    out = {}
    for label, decimals in (("scada_0.1ms_quantized", 1), ("scada_1ms_integer", 0)):
        w1 = np.round(ws50, decimals)
        w2 = np.round(ws100, decimals)
        df = pd.DataFrame({"w1": w1, "w2": w2})
        alpha, z_ref, u_ref = met.compute_shear(df, {"w1": 50.0, "w2": 100.0}, return_reference_values=True)
        u_ref = np.asarray(u_ref, dtype=float)
        # Analytical expected geometric mean of (w1, w2) at z_ref=sqrt(50*100)
        exp_u = np.sqrt(w1 * w2)
        valid = np.isfinite(u_ref)
        # Simple cut-in 3 m/s, rated 12 m/s cubic power curve proxy
        def p_proxy(u):
            uu = u[np.isfinite(u)]
            return float(np.where(uu < 3.0, 0.0, np.where(uu < 12.0, ((uu - 3.0) / 9.0) ** 3, 1.0)).mean())

        out[label] = {
            "n_hours": n,
            "count_exact_1ms_w1": int((w1 == 1.0).sum()),
            "count_exact_1ms_w2": int((w2 == 1.0).sum()),
            "count_both_1ms_dropped_nan": int((~valid).sum()),
            "mean_uref_ms": float(np.nanmean(u_ref)),
            "expected_mean_uref_ms": float(np.nanmean(exp_u)),
            "mean_uref_err_pct": 100.0 * (float(np.nanmean(u_ref)) / float(np.nanmean(exp_u)) - 1.0),
            "mean_u3_proxy_err_pct": 100.0 * (float(np.nanmean(u_ref ** 3)) / float(np.nanmean(exp_u ** 3)) - 1.0),
            "cf_proxy_err_pct": 100.0 * (p_proxy(u_ref) / p_proxy(exp_u) - 1.0),
            "max_abs_err_ms": float(np.nanmax(np.abs(u_ref - exp_u))),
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
