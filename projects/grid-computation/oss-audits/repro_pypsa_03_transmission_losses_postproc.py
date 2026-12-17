#!/usr/bin/env python3
"""Reproduction & impact quantification for PyPSA Bug 3:
`OptimizationAccessor.post_processing()` only adds `Line-loss / 2` to `lines_t.p0/p1`
via un-sliced in-place addition:
  (a) completely omitting `Transformer-loss` (breaking energy balance & terminal flows),
  (b) overwriting all prior windows' branch flows with `NaN` in rolling-horizon solves,
  (c) overwriting inactive (`active=False`) branches' `p0/p1` with `NaN`.

Pinned upstream target: PyPSA/PyPSA @ fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492
File: pypsa/optimization/optimize.py (OptimizationAccessor.post_processing)

Usage:
  # On unpatched upstream HEAD (verifies all 3 failure modes reproduce, exits 0):
  python repro_pypsa_03_transmission_losses_postproc.py

  # After applying patches/pypsa_03_transmission_losses_postproc.patch (verifies fix, exits 0):
  python repro_pypsa_03_transmission_losses_postproc.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import pypsa


def build_substation_network(n_hours: int = 24, include_inactive_line: bool = True) -> pypsa.Network:
    """380 kV transmission corridor + 380/110 kV step-down transformer feeding load."""
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2025-07-01", periods=n_hours, freq="h"))

    n.add("Carrier", ["AC", "wind", "gas"])
    n.add("Bus", "hv_gen", v_nom=380.0, carrier="AC")
    n.add("Bus", "hv_sub", v_nom=380.0, carrier="AC")
    n.add("Bus", "lv_load", v_nom=110.0, carrier="AC")

    hours = np.arange(n_hours)
    load_mw = 120.0 + 40.0 * np.sin((hours - 6) * np.pi / 12)
    n.add("Load", "city_load", bus="lv_load", p_set=load_mw)
    n.add("Generator", "wind", bus="hv_gen", carrier="wind", p_nom=300.0, marginal_cost=0.0)
    n.add("Generator", "gas", bus="hv_gen", carrier="gas", p_nom=300.0, marginal_cost=50.0)

    # 380 kV overhead line (~100 km, R ~ 3 Ohm, X ~ 25 Ohm)
    n.add(
        "Line",
        "hv_corridor",
        bus0="hv_gen",
        bus1="hv_sub",
        s_nom=400.0,
        r=6.0,
        x=25.0,
        active=True,
    )
    if include_inactive_line:
        n.add(
            "Line",
            "hv_outage_line",
            bus0="hv_gen",
            bus1="hv_sub",
            s_nom=400.0,
            r=6.0,
            x=25.0,
            active=False,
        )

    # 380/110 kV substation transformer (250 MVA, r=0.015 p.u., x=0.12 p.u.)
    n.add(
        "Transformer",
        "stepdown_tx",
        bus0="hv_sub",
        bus1="lv_load",
        s_nom=250.0,
        r=0.015,
        x=0.12,
    )
    return n


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert all 3 failure modes are fixed (run after applying patch 03).",
    )
    args = parser.parse_args()

    # --- Case 1 & 3: Single-horizon with Transformer + active/inactive Lines ---
    n = build_substation_network(n_hours=24, include_inactive_line=True)
    status, cond = n.optimize(
        transmission_losses=True, include_objective_constant=False, log_to_console=False
    )
    assert status == "ok" and cond == "optimal"

    tx_loss_model = float(n.model["Transformer-loss"].solution.sum())
    tx_loss_reported = float((n.transformers_t.p0["stepdown_tx"] + n.transformers_t.p1["stepdown_tx"]).sum())
    line_loss_model = float(n.model["Line-loss"].solution.sum())
    line_loss_reported = float((n.lines_t.p0["hv_corridor"] + n.lines_t.p1["hv_corridor"]).sum())
    total_load_mwh = float(n.loads_t.p["city_load"].sum())
    total_gen_mwh = float(n.generators_t.p.sum().sum())
    energy_bal_residual = float(n.statistics.energy_balance(round=6).sum())
    inactive_p0_nans = int(n.lines_t.p0["hv_outage_line"].isna().sum())

    # --- Case 2: Rolling horizon with transmission_losses=True (overlap=2) ---
    n_rh = build_substation_network(n_hours=12, include_inactive_line=False)
    n_rh.optimize.optimize_with_rolling_horizon(
        horizon=6,
        overlap=2,
        transmission_losses=True,
        include_objective_constant=False,
        log_to_console=False,
    )
    rh_line_p0_nans = int(n_rh.lines_t.p0["hv_corridor"].isna().sum())
    rh_line_p1_nans = int(n_rh.lines_t.p1["hv_corridor"].isna().sum())
    rh_tx_loss_reported = float(
        (n_rh.transformers_t.p0["stepdown_tx"] + n_rh.transformers_t.p1["stepdown_tx"]).sum()
    )
    rh_gen_minus_load = float(n_rh.generators_t.p.sum().sum() - n_rh.loads_t.p["city_load"].sum())
    rh_line_loss_reported = float(
        (n_rh.lines_t.p0["hv_corridor"] + n_rh.lines_t.p1["hv_corridor"]).sum()
    )

    print("=== PyPSA Bug 3: post_processing() transmission_losses bugs ===")
    print(f"[Single-horizon 24h] Total gen={total_gen_mwh:.2f} MWh, load={total_load_mwh:.2f} MWh, true losses={total_gen_mwh - total_load_mwh:.2f} MWh")
    print(f"  Line loss        model={line_loss_model:.3f} MWh | reported (p0+p1)={line_loss_reported:.3f} MWh")
    print(f"  Transformer loss model={tx_loss_model:.3f} MWh | reported (p0+p1)={tx_loss_reported:.3f} MWh")
    print(f"  n.statistics.energy_balance().sum() (should be 0.0): {energy_bal_residual:+.3f} MWh")
    print(f"  Inactive line p0 NaN count (of 24 snapshots):        {inactive_p0_nans}/24")
    print(f"[Rolling-horizon 12h, horizon=6, overlap=2]")
    print(f"  Line p0 NaN count: {rh_line_p0_nans}/12 | Line p1 NaN count: {rh_line_p1_nans}/12")
    print(f"  Reported (line + tx) loss vs (gen - load): {rh_line_loss_reported + rh_tx_loss_reported:.3f} vs {rh_gen_minus_load:.3f} MWh")

    if args.verify_fix:
        assert np.isclose(tx_loss_reported, tx_loss_model, rtol=1e-5)
        assert np.isclose(line_loss_reported, line_loss_model, rtol=1e-5)
        assert abs(energy_bal_residual) < 1e-3
        assert inactive_p0_nans == 0
        assert (n.lines_t.p0["hv_outage_line"] == 0.0).all()
        assert rh_line_p0_nans == 0 and rh_line_p1_nans == 0
        assert np.isclose(rh_line_loss_reported + rh_tx_loss_reported, rh_gen_minus_load, rtol=1e-4)
        print("[PASS] Fix verified: Transformer losses accounted, energy balance closes, rolling horizon & inactive lines have 0 NaNs.")
    else:
        assert tx_loss_model > 10.0
        assert np.isclose(tx_loss_reported, 0.0, atol=1e-6)
        assert np.isclose(energy_bal_residual, tx_loss_model, rtol=1e-2)
        assert inactive_p0_nans == 24
        assert rh_line_p0_nans > 0 and rh_line_p1_nans > 0
        print("[REPRODUCED] All 3 failure modes confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
