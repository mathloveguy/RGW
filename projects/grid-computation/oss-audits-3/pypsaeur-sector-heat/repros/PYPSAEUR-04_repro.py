#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-04: Alumina s_fec/eff_met bug.

Target: scripts/build_industry_sector_ratios.py:1109
Unpatched: exits 1 (methane = 142.857 MWh/t, +42.86% at eff_met = 0.70).
Patched:   exits 0 (methane = 100.000 MWh/t).
"""

from __future__ import annotations

import importlib
import os
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(
    os.environ.get(
        "PYPSAEUR_REPO", "/tmp/rgw_oss_3/pypsaeur-sector-heat/pypsa-eur"
    )
)


def _import_target():
    saved: dict = {}

    def _stub(name: str, mod: types.ModuleType) -> None:
        if name not in sys.modules:
            saved[name] = None
            sys.modules[name] = mod

    if importlib.util.find_spec("country_converter") is None:
        coco = types.ModuleType("country_converter")

        class _CC:
            def EU27as(self, _fmt):
                return types.SimpleNamespace(ISO2=pd.Series(["DE"]))

        coco.CountryConverter = _CC
        _stub("country_converter", coco)

    if importlib.util.find_spec("atlite") is None:
        helpers = types.ModuleType("scripts._helpers")
        helpers.configure_logging = lambda *_a, **_kw: None
        helpers.mute_print = lambda *_a, **_kw: None
        helpers.set_scenario_config = lambda *_a, **_kw: None
        _stub("scripts._helpers", helpers)

    sys.path.insert(0, str(REPO))
    try:
        mod = importlib.import_module("scripts.build_industry_sector_ratios")
    finally:
        for k in saved:
            sys.modules.pop(k, None)
    return mod


def _synthetic_idees() -> dict[str, pd.Series]:
    # Construct minimal index positions matching non_ferrous_metals() slices.
    fec_idx = [f"_pad_fec_{i}" for i in range(160)]
    ued_idx = [f"_pad_ued_{i}" for i in range(160)]
    emi_idx = [f"_pad_emi_{i}" for i in range(160)]
    out_idx = [f"_pad_out_{i}" for i in range(20)]

    # Alumina production: [3:31], High-enthalpy heat: [14:25], Refining: [25:31]
    fec_idx[3] = ued_idx[3] = "Alumina production"
    fec_idx[4:9] = ued_idx[4:9] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
    ]
    fec_idx[14] = ued_idx[14] = "Alumina production: High-enthalpy heat"
    fec_idx[15] = ued_idx[15] = "Natural gas and biogas"
    fec_idx[25] = ued_idx[25] = "Alumina production: Refining"
    fec_idx[26] = ued_idx[26] = "Electricity"

    # Aluminium primary production: [32:68]
    fec_idx[32] = ued_idx[32] = emi_idx[32] = "Aluminium - primary production"
    fec_idx[33:39] = ued_idx[33:39] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
        "Aluminium electrolysis (smelting)",
    ]
    fec_idx[39:42] = ued_idx[39:42] = [
        "Aluminium processing - Electric",
        "Aluminium processing  (metallurgy e.g. cast house, reheating)",
        "Aluminium finishing - Electric",
    ]
    fec_idx[42] = ued_idx[42] = "Aluminium finishing"
    emi_idx[33] = "Process emissions"

    # Aluminium secondary production: [70:112]
    fec_idx[70] = ued_idx[70] = "Aluminium - secondary production"
    fec_idx[71:76] = ued_idx[71:76] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
    ]
    fec_idx[76:82] = ued_idx[76:82] = [
        "Secondary aluminium - Electric",
        "Secondary aluminium (incl. pre-treatment, remelting)",
        "Aluminium processing - Electric",
        "Aluminium processing  (metallurgy e.g. cast house, reheating)",
        "Aluminium finishing - Electric",
        "Aluminium finishing",
    ]

    # Other non-ferrous metals: [113:156]
    fec_idx[113] = ued_idx[113] = emi_idx[113] = "Other non-ferrous metals"
    fec_idx[114:119] = ued_idx[114:119] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
    ]
    fec_idx[119:125] = ued_idx[119:125] = [
        "Metal production - Electric",
        "Other Metals: production",
        "Metal processing - Electric",
        "Metal processing  (metallurgy e.g. cast house, reheating)",
        "Metal finishing - Electric",
        "Metal finishing",
    ]
    emi_idx[114] = "Process emissions"

    out_idx[9] = "Alumina production (kt)"
    out_idx[11] = "Aluminium - primary production"
    out_idx[12] = "Aluminium - secondary production"
    out_idx[13] = "Other non-ferrous metals (kt lead eq.)"

    fec = pd.Series(1.0, index=fec_idx)
    ued = pd.Series(0.8, index=ued_idx)
    emi = pd.Series(0.0, index=emi_idx)
    out = pd.Series(1.0, index=out_idx)

    # Decisive Alumina high-enthalpy heat inputs:
    # Final energy = 100 toe, useful energy = 70 toe, gas efficiency = 0.70.
    # Converting useful energy back into methane final energy at eff_met = 0.70
    # must give 70 / 0.70 = 100 toe (not 100 / 0.70 = 142.857 toe).
    fec.iloc[14] = 100.0
    ued.iloc[14] = 70.0
    fec.iloc[15] = 100.0
    ued.iloc[15] = 70.0
    out.iloc[9] = 11.630  # makes toe_to_MWh / out == 1.0 MWh/t per toe

    return {"fec": fec, "ued": ued, "emi": emi, "out": out}


def main() -> int:
    mod = _import_target()
    mod.load_idees_data = lambda *_a, **_kw: _synthetic_idees()
    df = mod.non_ferrous_metals("unused", 2021)
    got = float(df.loc["methane", "Alumina production"])
    expected = 100.0
    rel = (got / expected - 1.0) * 100.0
    print(
        f"Alumina methane intensity (MWh/t): got={got:.6f} expected={expected:.6f} ({rel:+.2f}%)"
    )
    if not np.isclose(got, expected, rtol=1e-9):
        print("FAIL: s_fec divided by eff_met instead of s_ued (PYPSAEUR-04)")
        return 1
    print("PASS: Alumina methane uses useful energy s_ued / eff_met")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
