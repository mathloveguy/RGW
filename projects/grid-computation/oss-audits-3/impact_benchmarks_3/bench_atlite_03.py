#!/usr/bin/env python3
"""Full-year European 400 kV overhead-line ampacity benchmark for ATLITE-03.

Executes PyPSA/atlite's actual convert_line_rating() across 8,760 h (52 N Central
Europe, deterministic seed=42 synthetic weather + exact astronomical solar geometry),
comparing unpatched (horizontal influx_direct treated as DNI) vs patched (DNI = fdir/sin(alt)).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr


def _solar_pos(lat_deg: float, hours_of_year: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    lat = np.deg2rad(lat_deg)
    doy = np.floor(hours_of_year / 24.0) + 1.0
    hr = hours_of_year % 24.0
    decl = np.deg2rad(23.44) * np.sin(2 * np.pi * (284.0 + doy) / 365.0)
    ha = np.deg2rad(15.0 * (hr - 12.0))
    sin_alt = np.sin(lat) * np.sin(decl) + np.cos(lat) * np.cos(decl) * np.cos(ha)
    sin_alt = np.clip(sin_alt, -1.0, 1.0)
    alt = np.arcsin(sin_alt)
    cos_az = (np.sin(decl) - np.sin(lat) * sin_alt) / np.maximum(np.cos(lat) * np.cos(alt), 1e-9)
    az = np.arccos(np.clip(cos_az, -1.0, 1.0))
    az = np.where(ha > 0, 2 * np.pi - az, az)  # radians clockwise from north
    return alt, az


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.repo)))
    from atlite.convert import convert_line_rating

    rng = np.random.default_rng(42)
    h = np.arange(8760, dtype=float)
    doy = h / 24.0
    alt, az = _solar_pos(52.0, h)
    sin_alt = np.sin(alt)

    # Clear-sky DNI (Kasten/Meinel approximation ~ 900 * 0.7^(AM^0.678)) + synthetic cloudiness
    am = np.where(sin_alt > 0.02, 1.0 / np.maximum(sin_alt, 0.02), 50.0)
    dni_cs = np.where(sin_alt > 0.02, 1000.0 * (0.72 ** (np.minimum(am, 20.0) ** 0.678)), 0.0)
    # Daily AR(1) cloud factor: clear ~35% of days, partly cloudy ~45%, overcast ~20%
    cloud_d = np.zeros(365)
    c = 0.0
    for d in range(365):
        c = 0.55 * c + rng.normal(0, 1.0)
        cloud_d[d] = c
    kt = np.clip(0.65 + 0.35 * np.tanh(cloud_d), 0.15, 1.0)
    dni = dni_cs * kt[np.floor(doy).astype(int)]
    fdir = np.maximum(0.0, dni * sin_alt)

    # Ambient temperature (K): 10.5 C mean, +/-10 C seasonal, +/-4.5 C diurnal, AR(1) weather
    noise_t = np.zeros(8760)
    for i in range(1, 8760):
        noise_t[i] = 0.96 * noise_t[i - 1] + rng.normal(0, 0.6)
    temp_k = 273.15 + 10.5 - 10.0 * np.cos(2 * np.pi * (doy - 15) / 365.0) - 4.5 * np.cos(2 * np.pi * h / 24.0) + noise_t
    # Wind speed at 100 m (m/s): calm summer afternoons produce lowest ampacity / highest solar sensitivity
    wnd = np.clip(rng.weibull(2.0, size=8760) * 5.2 - 1.2 * np.maximum(0, -np.cos(2 * np.pi * (doy - 15) / 365.0)), 0.5, 20.0)
    wnd_az = rng.uniform(0.0, 2 * np.pi, size=8760)

    t = pd.date_range("2025-01-01", periods=8760, freq="h")
    ds = xr.Dataset(
        {
            "temperature": ("time", temp_k),
            "wnd100m": ("time", wnd),
            "wnd_azimuth": ("time", wnd_az),
            "height": ("time", np.full(8760, 50.0)),
            "influx_direct": ("time", fdir),
            "solar_altitude": ("time", alt),
            "solar_azimuth": ("time", az),
        },
        coords={"time": t},
    )

    D = 0.02814
    R = 9.39e-5
    epsilon = 0.8
    alpha = 0.8
    v_kv = 400.0
    mva_factor = np.sqrt(3.0) * v_kv / 1000.0  # A -> MVA per 3-phase circuit

    cases = {}
    for name, psi, ts_c in [
        ("EW_80C", 90.0, 80.0),
        ("EW_100C", 90.0, 100.0),
        ("NS_80C", 0.0, 80.0),
    ]:
        amp = np.asarray(convert_line_rating(ds, psi, R, D, 273.15 + ts_c, epsilon, alpha), dtype=float)
        # Summer midday window (Jun-Aug, 10:00-15:00 local solar time)
        months = t.month.values
        hrs = t.hour.values
        summer_mid = (months >= 6) & (months <= 8) & (hrs >= 10) & (hrs <= 15)
        daytime = alt > np.deg2rad(1.0)
        cases[name] = {
            "amp_all": amp.tolist(),
            "amp_mean_A": float(amp.mean()),
            "amp_min_A": float(amp.min()),
            "amp_summer_mid_mean_A": float(amp[summer_mid].mean()),
            "mva_mean": float(amp.mean() * mva_factor),
            "mva_summer_mid_mean": float(amp[summer_mid].mean() * mva_factor),
            "daytime_hours": int(daytime.sum()),
        }

    out = {"label": args.label, "lat_deg": 52.0, "voltage_kV": v_kv, "mva_per_A": mva_factor, "cases": cases}
    Path(args.out).write_text(json.dumps(out))
    print(f"Wrote {args.out}: EW_80C summer_mid={cases['EW_80C']['amp_summer_mid_mean_A']:.2f} A ({cases['EW_80C']['mva_summer_mid_mean']:.1f} MVA)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
