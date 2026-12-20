#!/usr/bin/env python3
"""Realistic 80-turbine Horns Rev 1-style offshore wind farm AEP benchmark for FOXES-02.

Layout: 8 x 10 grid (7D spacing, D=126 m scaled for NREL 5MW, 7-deg parallelogram
row stagger like Horns Rev 1), evaluated over a 12-sector x 9-wind-speed Weibull
North Sea wind rose (k=2.2, dominant SW sector 210-270 deg) at TI=0.06 (offshore)
and TI=0.04 (very low turbulence offshore sensitivity).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def make_horns_rev_layout(D: float = 126.0, nx: int = 10, ny: int = 8, spacing_d: float = 7.0):
    coords = []
    dx = spacing_d * D
    dy = spacing_d * D
    tilt = np.deg2rad(7.0)
    for j in range(ny):
        for i in range(nx):
            x = i * dx + j * dy * np.sin(tilt)
            y = j * dy * np.cos(tilt)
            coords.append((x, y))
    return coords


def make_wind_rose() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # 12 direction sectors (30 deg bins), North Sea-like dominant WSW/W frequency.
    wds = np.arange(0.0, 360.0, 30.0)
    wd_probs = np.array([0.04, 0.04, 0.05, 0.05, 0.06, 0.08, 0.11, 0.14, 0.15, 0.12, 0.09, 0.07])
    wd_probs = wd_probs / wd_probs.sum()

    # Weibull wind-speed bins (4..20 m/s, step 2 m/s), scale A=10.5 m/s, k=2.2.
    ws_bins = np.arange(4.0, 22.0, 2.0)
    A, k = 10.5, 2.2
    pdf = (k / A) * (ws_bins / A) ** (k - 1.0) * np.exp(-((ws_bins / A) ** k))
    ws_probs = pdf / pdf.sum()

    wd_all, ws_all, w_all = [], [], []
    for wd, pd_w in zip(wds, wd_probs):
        for ws, ps_w in zip(ws_bins, ws_probs):
            wd_all.append(wd)
            ws_all.append(ws)
            w_all.append(pd_w * ps_w)
    return np.array(ws_all), np.array(wd_all), np.array(w_all)


def run_benchmark(ti_val: float = 0.06) -> dict:
    import foxes
    import foxes.variables as FV

    coords = make_horns_rev_layout()
    ws_all, wd_all, w_all = make_wind_rose()

    mbook = foxes.ModelBook()
    mbook.wake_models["b16_head"] = foxes.models.wake_models.wind.Bastankhah2016(
        superposition="ws_linear", k=0.04
    )
    mbook.wake_models["b16_ref"] = foxes.models.wake_models.wind.Bastankhah2016(
        superposition="ws_linear", k=0.04, beta=2.0 * 0.077
    )

    farm = foxes.WindFarm()
    for xy in coords:
        farm.add_turbine(foxes.Turbine(xy=list(xy), turbine_models=["NREL5MW"]))

    import pandas as pd

    df_states = pd.DataFrame(
        {
            "ws": ws_all,
            "wd": wd_all,
            "ti": np.full_like(ws_all, ti_val),
            "rho": np.full_like(ws_all, 1.225),
            "weight": w_all,
        }
    )
    states = foxes.input.states.StatesTable(
        data_source=df_states,
        output_vars=[FV.WS, FV.WD, FV.TI, FV.RHO],
        var2col={FV.WS: "ws", FV.WD: "wd", FV.TI: "ti", FV.RHO: "rho", FV.WEIGHT: "weight"},
        fixed_vars={},
    )

    # Free-stream reference (no wake model) for exact wake loss %
    r_free = foxes.algorithms.Downwind(
        farm, states, rotor_model="centre", wake_models=[], mbook=mbook, verbosity=0
    ).calc_farm()
    r_head = foxes.algorithms.Downwind(
        farm, states, rotor_model="centre", wake_models=["b16_head"], mbook=mbook, verbosity=0
    ).calc_farm()
    r_ref = foxes.algorithms.Downwind(
        farm, states, rotor_model="centre", wake_models=["b16_ref"], mbook=mbook, verbosity=0
    ).calc_farm()

    def aep_gwh(res) -> float:
        p_kw = np.asarray(res[FV.P].values)  # (n_states, n_turbines)
        return float((p_kw * w_all[:, None]).sum() * 8760.0 / 1e6)

    def worst_sector(res_h, res_r) -> dict:
        p_h = np.asarray(res_h[FV.P].values)
        p_r = np.asarray(res_r[FV.P].values)
        worst = None
        for wd in np.unique(wd_all):
            m = wd_all == wd
            g_h = float((p_h[m] * w_all[m, None]).sum())
            g_r = float((p_r[m] * w_all[m, None]).sum())
            pct = 100.0 * (g_h / g_r - 1.0)
            if worst is None or abs(pct) > abs(worst["err_pct"]):
                worst = {"wd_deg": float(wd), "err_pct": pct}
        return worst

    aep_free = aep_gwh(r_free)
    aep_head = aep_gwh(r_head)
    aep_ref = aep_gwh(r_ref)
    wake_loss_head_pct = 100.0 * (1.0 - aep_head / aep_free)
    wake_loss_ref_pct = 100.0 * (1.0 - aep_ref / aep_free)

    return {
        "n_turbines": len(coords),
        "n_states": len(ws_all),
        "ti": ti_val,
        "aep_free_gwh": aep_free,
        "aep_unpatched_gwh": aep_head,
        "aep_patched_gwh": aep_ref,
        "aep_diff_gwh": aep_head - aep_ref,
        "aep_err_pct": 100.0 * (aep_head / aep_ref - 1.0),
        "wake_loss_unpatched_pct": wake_loss_head_pct,
        "wake_loss_patched_pct": wake_loss_ref_pct,
        "wake_loss_rel_err_pct": 100.0 * (wake_loss_head_pct / wake_loss_ref_pct - 1.0),
        "worst_sector": worst_sector(r_head, r_ref),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    res = {"ti_0.06": run_benchmark(0.06), "ti_0.04": run_benchmark(0.04)}
    text = json.dumps(res, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
