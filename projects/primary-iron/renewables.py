#!/usr/bin/env python3
"""
Convert cached 5-year (2021-2025, 43,824-hour) Open-Meteo ERA5 weather files
into calibrated hourly Solar PV (1-axis horizontal tracking) and Onshore Wind
(100 m IEC Class II/III) capacity factors, plus drought statistics and
standalone LCOEs.

Outputs:
  projects/primary-iron/data/weather_summary.csv
  workspace/agy/primary_iron/profiles_5yr.npz  (compact cached arrays for LP)
"""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

from fetch_weather import CACHE_DIR, EXPECTED_HOURS, SITES

DATA_DIR = Path(__file__).resolve().parent / "data"
NPZ_PATH = CACHE_DIR.parent / "profiles_5yr.npz"

# Renewable CAPEX/OPEX benchmarks (USD/kW, 7% WACC, 25 yr -> CRF = 0.08581)
CRF_25 = (0.07 * (1.07 ** 25)) / ((1.07 ** 25) - 1.0)
RE_COSTS = {
    "2026": {
        "pilbara":    {"pv_capex": 820.0,  "pv_fom": 14.0, "wind_capex": 1550.0, "wind_fom": 32.0},
        "odisha":     {"pv_capex": 680.0,  "pv_fom": 12.0, "wind_capex": 1250.0, "wind_fom": 26.0},
        "gujarat":    {"pv_capex": 650.0,  "pv_fom": 11.0, "wind_capex": 1200.0, "wind_fom": 25.0},
        "bahia":      {"pv_capex": 780.0,  "pv_fom": 13.0, "wind_capex": 1400.0, "wind_fom": 30.0},
        "sweden_se1": {"pv_capex": 1000.0, "pv_fom": 16.0, "wind_capex": 1650.0, "wind_fom": 36.0},
        "west_texas": {"pv_capex": 880.0,  "pv_fom": 15.0, "wind_capex": 1500.0, "wind_fom": 32.0},
        "pohang":     {"pv_capex": 1150.0, "pv_fom": 18.0, "wind_capex": 2300.0, "wind_fom": 48.0},
    },
    "2035": {
        "pilbara":    {"pv_capex": 580.0,  "pv_fom": 11.0, "wind_capex": 1250.0, "wind_fom": 26.0},
        "odisha":     {"pv_capex": 480.0,  "pv_fom":  9.5, "wind_capex": 1020.0, "wind_fom": 22.0},
        "gujarat":    {"pv_capex": 460.0,  "pv_fom":  9.0, "wind_capex":  980.0, "wind_fom": 21.0},
        "bahia":      {"pv_capex": 550.0,  "pv_fom": 10.5, "wind_capex": 1150.0, "wind_fom": 25.0},
        "sweden_se1": {"pv_capex": 720.0,  "pv_fom": 13.0, "wind_capex": 1350.0, "wind_fom": 29.0},
        "west_texas": {"pv_capex": 620.0,  "pv_fom": 11.5, "wind_capex": 1220.0, "wind_fom": 26.0},
        "pohang":     {"pv_capex": 830.0,  "pv_fom": 14.5, "wind_capex": 1850.0, "wind_fom": 38.0},
    },
}


def solar_1axis_cf(
    times_iso: List[str],
    lat_deg: float,
    lon_deg: float,
    ghi: np.ndarray,
    direct_horiz: np.ndarray,
    diffuse: np.ndarray,
    temp_c: np.ndarray,
    dc_ac_ratio: float = 1.30,
    bos_loss: float = 0.14,
) -> np.ndarray:
    """
    1-axis horizontal N-S tracking PV capacity factor using exact solar position.
    Open-Meteo 'direct_radiation' is direct radiation on a horizontal plane (W/m2),
    so DNI = direct_horiz / max(sin(elev), 0.08), clipped cleanly at 1,050 W/m2.
    """
    n = len(times_iso)
    # Vectorized day-of-year and UTC hour
    doy = np.empty(n, dtype=np.float64)
    hr_utc = np.empty(n, dtype=np.float64)
    for i, ts in enumerate(times_iso):
        dt = datetime.fromisoformat(ts)
        doy[i] = dt.timetuple().tm_yday
        hr_utc[i] = dt.hour + 0.5  # midpoint of hour

    lat = math.radians(lat_deg)
    # Declination (Cooper equation)
    decl = np.radians(23.45 * np.sin(np.radians(360.0 * (284.0 + doy) / 365.0)))
    # Equation of time (minutes)
    B = np.radians(360.0 * (doy - 81.0) / 365.0)
    eot_min = 9.87 * np.sin(2.0 * B) - 7.53 * np.cos(B) - 1.5 * np.sin(B)
    solar_time = hr_utc + lon_deg / 15.0 + eot_min / 60.0
    hra = np.radians(15.0 * (solar_time - 12.0))

    sin_elev = np.sin(lat) * np.sin(decl) + np.cos(lat) * np.cos(decl) * np.cos(hra)
    elev = np.arcsin(np.clip(sin_elev, -1.0, 1.0))
    # Solar azimuth (East positive for tracker rotation about N-S horizontal axis)
    sin_az = -np.cos(decl) * np.sin(hra) / np.maximum(np.cos(elev), 1e-6)
    cos_az = (np.sin(decl) - np.sin(lat) * sin_elev) / np.maximum(np.cos(lat) * np.cos(elev), 1e-6)

    # Optimal N-S horizontal tracker rotation angle (rotation about y=N axis)
    # x = East, y = North, z = Up; sun vector = (cos_el*sin_az, cos_el*cos_az, sin_el)
    sun_e = np.cos(elev) * sin_az
    sun_z = sin_elev
    tilt = np.arctan2(sun_e, np.maximum(sun_z, 1e-4))
    tilt = np.clip(tilt, -math.radians(60.0), math.radians(60.0))

    # Plane-of-array irradiance:
    # Beam on horizontal / max(sin_elev, 0.08) -> DNI, then project onto tilted normal
    # Normal = (sin(tilt), 0, cos(tilt))
    dni = np.where(sin_elev > 0.05, np.clip(direct_horiz / np.maximum(sin_elev, 0.08), 0.0, 1050.0), 0.0)
    cos_aoi = np.clip(sun_e * np.sin(tilt) + sun_z * np.cos(tilt), 0.0, 1.0)
    poa_beam = dni * cos_aoi
    poa_diff = diffuse * (1.0 + np.cos(tilt)) / 2.0
    poa_alb = ghi * 0.20 * (1.0 - np.cos(tilt)) / 2.0
    poa = np.where(sin_elev > 0.01, poa_beam + poa_diff + poa_alb, 0.0)

    # Cell temperature NOCT model (NOCT = 45 C, gamma = -0.35%/C)
    t_cell = temp_c + ((45.0 - 20.0) / 800.0) * poa
    t_derate = np.clip(1.0 - 0.0035 * (t_cell - 25.0), 0.72, 1.12)
    p_dc_per_ac = (poa / 1000.0) * t_derate * dc_ac_ratio * (1.0 - bos_loss)
    return np.clip(p_dc_per_ac, 0.0, 1.0)


def wind_100m_cf(
    wind_ms: np.ndarray,
    hub_height_m: float = 135.0,
    shear_exp: float = 0.14,
    v_cut_in: float = 2.5,
    v_rated: float = 9.5,
    v_cut_out: float = 25.0,
    wake_avail_loss: float = 0.10,
) -> np.ndarray:
    """
    Modern IEC Class III onshore wind turbine power curve (e.g., 150-163 m rotor,
    135 m hub height scaled uniformly from ERA5 100 m via power-law shear 0.14).
    No per-site bias correction is applied; ERA5 ~30 km cells therefore understate
    micro-sited ridge wind farms (conservative for wind LCOE).
    """
    v = np.maximum(wind_ms, 0.0) * ((hub_height_m / 100.0) ** shear_exp)
    cf = np.zeros_like(v, dtype=np.float64)
    ramp = (v >= v_cut_in) & (v < v_rated)
    cf[ramp] = (v[ramp] ** 3 - v_cut_in ** 3) / (v_rated ** 3 - v_cut_in ** 3)
    rated = (v >= v_rated) & (v <= v_cut_out)
    cf[rated] = 1.0
    return np.clip(cf * (1.0 - wake_avail_loss), 0.0, 1.0)


def worst_rolling_mean(arr: np.ndarray, win_hr: int) -> float:
    cs = np.concatenate(([0.0], np.cumsum(arr)))
    means = (cs[win_hr:] - cs[:-win_hr]) / win_hr
    return float(np.min(means))


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    arrays: Dict[str, np.ndarray] = {}
    summary_rows: List[Dict] = []

    for site in SITES:
        sid = site["id"]
        path = CACHE_DIR / f"{sid}.json"
        if not path.exists():
            raise FileNotFoundError(f"Missing weather cache {path}; run fetch_weather.py first.")
        raw = json.loads(path.read_text(encoding="utf-8"))
        h = raw["hourly"]
        times = h["time"]
        assert len(times) == EXPECTED_HOURS
        ghi = np.asarray(h["shortwave_radiation"], dtype=np.float64)
        direct = np.asarray(h["direct_radiation"], dtype=np.float64)
        diffuse = np.asarray(h["diffuse_radiation"], dtype=np.float64)
        ws100 = np.asarray(h["wind_speed_100m"], dtype=np.float64)
        temp = np.asarray(h["temperature_2m"], dtype=np.float64)

        pv_cf = solar_1axis_cf(times, site["lat"], site["lon"], ghi, direct, diffuse, temp)
        w_cf = wind_100m_cf(ws100)
        blend_50 = 0.5 * pv_cf + 0.5 * w_cf

        arrays[f"{sid}_pv"] = pv_cf.astype(np.float32)
        arrays[f"{sid}_wind"] = w_cf.astype(np.float32)
        arrays[f"{sid}_temp"] = temp.astype(np.float32)

        # Year slices (2021, 2022, 2023, 2024 leap, 2025)
        years = [2021, 2022, 2023, 2024, 2025]
        yr_pv, yr_w = [], []
        idx = 0
        for y in years:
            nh = 8784 if y == 2024 else 8760
            yr_pv.append(float(np.mean(pv_cf[idx : idx + nh])))
            yr_w.append(float(np.mean(w_cf[idx : idx + nh])))
            idx += nh

        corr = float(np.corrcoef(pv_cf, w_cf)[0, 1])
        c26 = RE_COSTS["2026"][sid]
        c35 = RE_COSTS["2035"][sid]
        pv_lcoe_26 = (c26["pv_capex"] * CRF_25 + c26["pv_fom"]) / (float(np.mean(pv_cf)) * 8.760)
        w_lcoe_26 = (c26["wind_capex"] * CRF_25 + c26["wind_fom"]) / (float(np.mean(w_cf)) * 8.760)
        pv_lcoe_35 = (c35["pv_capex"] * CRF_25 + c35["pv_fom"]) / (float(np.mean(pv_cf)) * 8.760)
        w_lcoe_35 = (c35["wind_capex"] * CRF_25 + c35["wind_fom"]) / (float(np.mean(w_cf)) * 8.760)

        row = {
            "site_id": sid,
            "region": site["region"],
            "lat": site["lat"],
            "lon": site["lon"],
            "hours": len(times),
            "pv_cf_5yr": float(np.mean(pv_cf)),
            "wind_cf_5yr": float(np.mean(w_cf)),
            "pv_cf_min_yr": min(yr_pv),
            "pv_cf_max_yr": max(yr_pv),
            "wind_cf_min_yr": min(yr_w),
            "wind_cf_max_yr": max(yr_w),
            "pv_wind_corr": corr,
            "mean_wind_100m_ms": float(np.mean(ws100)),
            "mean_temp_C": float(np.mean(temp)),
            "drought_24h_min_cf": worst_rolling_mean(blend_50, 24),
            "drought_72h_min_cf": worst_rolling_mean(blend_50, 72),
            "drought_168h_min_cf": worst_rolling_mean(blend_50, 168),
            "drought_336h_min_cf": worst_rolling_mean(blend_50, 336),
            "pv_lcoe_2026_usd_mwh": pv_lcoe_26,
            "wind_lcoe_2026_usd_mwh": w_lcoe_26,
            "pv_lcoe_2035_usd_mwh": pv_lcoe_35,
            "wind_lcoe_2035_usd_mwh": w_lcoe_35,
        }
        summary_rows.append(row)
        print(
            f"  {sid:11s} | PV_CF={row['pv_cf_5yr']:.3f} (${pv_lcoe_26:4.1f}/MWh) | "
            f"Wind_CF={row['wind_cf_5yr']:.3f} (${w_lcoe_26:4.1f}/MWh) | "
            f"r={corr:+.2f} | worst_7d={row['drought_168h_min_cf']:.3f} | worst_14d={row['drought_336h_min_cf']:.3f}"
        )

    np.savez_compressed(NPZ_PATH, **arrays)
    out_csv = DATA_DIR / "weather_summary.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)
    print(f"Saved {out_csv} and {NPZ_PATH}")


if __name__ == "__main__":
    main()
