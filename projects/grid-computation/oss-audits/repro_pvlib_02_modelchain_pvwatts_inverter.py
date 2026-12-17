#!/usr/bin/env python3
"""Reproduction & impact quantification for pvlib Bug 2:
`ModelChain.pvwatts_inverter()` in `pvlib/modelchain.py` passes `self.results.dc` directly to
`self.system.get_ac('pvwatts', ...)` without extracting `'p_mp'` when `self.results.dc` is a
`DataFrame` (or tuple of `DataFrame`s) from any physics-based DC model (`cec`, `desoto`,
`sapm`, `pvsyst`).

Instead of returning a `pd.Series` of AC power [W] (as documented on `ModelChainResult.ac`),
`mc.results.ac` returns a 7-column `pd.DataFrame` where array voltages (`v_oc`, `v_mp`) and
currents (`i_sc`, `i_mp`) are fed into `inverter.pvwatts()` as if they were DC power in Watts,
fabricating hundreds of Watts of spurious AC output in non-power columns on both single-array
and multi-array systems.

Pinned upstream target: pvlib/pvlib-python @ dc8ff6c47911b01d9653ba18e86fdc908c5e3c7c
File: pvlib/modelchain.py (ModelChain.pvwatts_inverter, lines 746-749)

Usage:
  # On unpatched upstream HEAD (verifies bug reproduces, exits 0):
  python repro_pvlib_02_modelchain_pvwatts_inverter.py

  # After applying patches/pvlib_02_modelchain_pvwatts_inverter.patch (verifies fix, exits 0):
  python repro_pvlib_02_modelchain_pvwatts_inverter.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import pvlib
from pvlib.location import Location
from pvlib.modelchain import ModelChain
from pvlib.pvsystem import Array, FixedMount, PVSystem, retrieve_sam


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pvlib_02_modelchain_pvwatts_inverter.patch).",
    )
    args = parser.parse_args()

    loc = Location(33.45, -112.07, tz="America/Phoenix", altitude=330)
    times = pd.date_range("2025-07-15 00:00", periods=24, freq="h", tz="America/Phoenix")
    weather = loc.get_clearsky(times)
    weather["temp_air"] = 35.0
    weather["wind_speed"] = 2.0

    mod = retrieve_sam("CECMod")["Canadian_Solar_Inc__CS5P_220M"]
    temp_params = pvlib.temperature.TEMPERATURE_MODEL_PARAMETERS["sapm"]["open_rack_glass_glass"]

    # Case 1: Single-array 3.1 kW residential CEC system with PVWatts inverter
    sys_single = PVSystem(
        surface_tilt=30,
        surface_azimuth=180,
        module_parameters=mod,
        inverter_parameters={"pdc0": 3500.0},
        temperature_model_parameters=temp_params,
        modules_per_string=7,
        strings_per_inverter=2,
    )
    mc_single = ModelChain(
        sys_single, loc, dc_model="cec", ac_model="pvwatts", aoi_model="no_loss", losses_model="no_loss"
    )
    mc_single.run_model(weather)
    expected_single = pvlib.inverter.pvwatts(mc_single.results.dc["p_mp"], 3500.0).fillna(0)

    # Case 2: Multi-array East/West split-roof CEC system with PVWatts inverter
    arr_e = Array(
        mount=FixedMount(surface_tilt=25, surface_azimuth=90),
        module_parameters=mod,
        temperature_model_parameters=temp_params,
        modules_per_string=7,
        strings=1,
    )
    arr_w = Array(
        mount=FixedMount(surface_tilt=25, surface_azimuth=270),
        module_parameters=mod,
        temperature_model_parameters=temp_params,
        modules_per_string=7,
        strings=1,
    )
    sys_multi = PVSystem(arrays=[arr_e, arr_w], inverter_parameters={"pdc0": 3500.0})
    mc_multi = ModelChain(
        sys_multi, loc, dc_model="cec", ac_model="pvwatts", aoi_model="no_loss", losses_model="no_loss"
    )
    mc_multi.run_model(weather)
    expected_multi = pvlib.inverter.pvwatts_multi(
        tuple(df["p_mp"] for df in mc_multi.results.dc), 3500.0
    ).fillna(0)

    print("=== pvlib Bug 2: ModelChain.pvwatts_inverter() fails to extract p_mp from DC DataFrames ===")
    print(f"[Single-array CEC] type(results.ac)={type(mc_single.results.ac).__name__} | true daily AC={expected_single.sum() / 1e3:.3f} kWh")
    if isinstance(mc_single.results.ac, pd.DataFrame):
        fake_voc_kwh = mc_single.results.ac["v_oc"].sum() / 1e3
        fake_vmp_kwh = mc_single.results.ac["v_mp"].sum() / 1e3
        print(
            f"  BUG: returned {mc_single.results.ac.shape[1]}-column DataFrame {list(mc_single.results.ac.columns)}; "
            f"spurious 'AC power' from voltage columns: v_oc={fake_voc_kwh:.3f} kWh, v_mp={fake_vmp_kwh:.3f} kWh "
            f"(+{(fake_voc_kwh + fake_vmp_kwh) / (expected_single.sum() / 1e3) * 100:.1f}% if summed)"
        )
    else:
        print(f"  Returned pd.Series daily AC={mc_single.results.ac.sum() / 1e3:.3f} kWh (exact match)")

    print(f"[Multi-array CEC]  type(results.ac)={type(mc_multi.results.ac).__name__} | true daily AC={expected_multi.sum() / 1e3:.3f} kWh")
    if isinstance(mc_multi.results.ac, pd.DataFrame):
        fake_voc_m = mc_multi.results.ac["v_oc"].sum() / 1e3
        fake_vmp_m = mc_multi.results.ac["v_mp"].sum() / 1e3
        print(
            f"  BUG: returned {mc_multi.results.ac.shape[1]}-column DataFrame; "
            f"summed E+W voltages treated as Watts: v_oc={fake_voc_m:.3f} kWh, v_mp={fake_vmp_m:.3f} kWh "
            f"(+{(fake_voc_m + fake_vmp_m) / (expected_multi.sum() / 1e3) * 100:.1f}% if summed)"
        )
    else:
        print(f"  Returned pd.Series daily AC={mc_multi.results.ac.sum() / 1e3:.3f} kWh (exact match)")

    if args.verify_fix:
        assert isinstance(mc_single.results.ac, pd.Series)
        assert isinstance(mc_multi.results.ac, pd.Series)
        np.testing.assert_allclose(mc_single.results.ac.values, expected_single.values, rtol=1e-12, atol=1e-12)
        np.testing.assert_allclose(mc_multi.results.ac.values, expected_multi.values, rtol=1e-12, atol=1e-12)
        print("[PASS] Fix verified: single-array and multi-array CEC + ac_model='pvwatts' return exact pd.Series.")
    else:
        assert isinstance(mc_single.results.ac, pd.DataFrame) and "v_oc" in mc_single.results.ac.columns
        assert isinstance(mc_multi.results.ac, pd.DataFrame) and "v_oc" in mc_multi.results.ac.columns
        assert mc_single.results.ac["v_oc"].sum() > 3000.0  # >3 kWh fake AC from Volts!
        assert mc_multi.results.ac["v_oc"].sum() > 8000.0   # >8 kWh fake AC from summed E+W Volts!
        print("[REPRODUCED] Bug confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
