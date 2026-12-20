#!/usr/bin/env python3
"""Multi-climate annual outdoor TMY Arrhenius benchmark for PVDEG-01.

Evaluates `pvdeg.degradation.degradation_spectral()` across 8,760 hourly
synthetic module-temperature & RH traces for 3 climate archetypes
(Phoenix hot-arid, Munich temperate with freezing hours, Singapore tropical),
with realistic UV activation energy Ea=50 kJ/mol, comparing unpatched Celsius
bug vs patched Kelvin formula.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def synth_climate(t_mean: float, t_season: float, t_diurnal: float, rh_mean: float, seed: int = 42):
    rng = np.random.default_rng(seed)
    t_h = np.arange(8760, dtype=float)
    doy = t_h / 24.0
    hr = t_h % 24.0
    temp_c = t_mean - t_season * np.cos(2 * np.pi * (doy - 15.0) / 365.0) + t_diurnal * np.sin(2 * np.pi * (hr - 8.0) / 24.0) + 2.0 * rng.normal(size=8760)
    rh = np.clip(rh_mean - 10.0 * np.sin(2 * np.pi * (hr - 8.0) / 24.0) + 5.0 * rng.normal(size=8760), 10.0, 98.0)
    # Daytime UV spectral proxy (3 wavelengths, 300-350 nm)
    sun = np.maximum(0.0, np.sin(np.pi * (hr - 6.0) / 12.0))
    idx = pd.RangeIndex(8760)
    spectra = pd.Series([[0.5 * s, 1.0 * s, 0.8 * s] for s in sun], index=idx)
    return spectra, pd.Series(rh, index=idx), pd.Series(temp_c, index=idx), np.array([300, 325, 350])


def run_benchmark() -> dict:
    import pvdeg

    climates = {
        "Phoenix_hot_arid": (30.0, 14.0, 12.0, 28.0),
        "Munich_temperate": (12.0, 11.0, 8.0, 72.0),
        "Singapore_tropical": (31.0, 1.5, 7.0, 80.0),
        "Positive_only_20_60C": (40.0, 10.0, 10.0, 45.0),
    }
    out = {}
    for name, params in climates.items():
        spectra, rh, temp_c, wl = synth_climate(*params)
        deg = float(pvdeg.degradation.degradation_spectral(
            spectra=spectra, rh=rh, temp=temp_c, wavelengths=wl, time=None, Ea=50.0
        ))
        out[name] = {
            "temp_min_c": float(temp_c.min()),
            "temp_max_c": float(temp_c.max()),
            "hours_le_0c": int((temp_c <= 0.0).sum()),
            "deg_spectral_ea50": deg if np.isfinite(deg) else str(deg),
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
