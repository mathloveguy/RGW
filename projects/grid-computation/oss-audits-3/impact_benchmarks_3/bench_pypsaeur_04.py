#!/usr/bin/env python3
"""EU27-scale parametric alumina refining benchmark for PYPSAEUR-04.

Executes PyPSA/pypsa-eur's actual scripts/build_industry_sector_ratios.py::non_ferrous_metals()
across gas furnace efficiencies eff_met in {0.65, 0.70, 0.75, 0.80, 0.85}, scaled to
EU27 smelter-grade alumina output brackets (2.0 Mt/yr active 2022-2024 range;
5.0 Mt/yr historical capacity benchmark) using a parametric 1.20 MWh_final/t alumina
high-enthalpy calcination intensity and 0.202 tCO2/MWh_LHV natural gas factor.
(JRC-IDEES Excel workbooks are external and not bundled here.)
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import types
from pathlib import Path

import pandas as pd


def _import_bisr(repo: Path):
    for name in ["scripts.build_industry_sector_ratios"]:
        sys.modules.pop(name, None)
    coco = types.ModuleType("country_converter")

    class _CC:
        def EU27as(self, _fmt):
            return types.SimpleNamespace(ISO2=pd.Series(["DE"]))

    coco.CountryConverter = _CC
    sys.modules["country_converter"] = coco

    helpers = types.ModuleType("scripts._helpers")
    helpers.configure_logging = lambda *_a, **_kw: None
    helpers.mute_print = lambda *_a, **_kw: None
    helpers.set_scenario_config = lambda *_a, **_kw: None
    sys.modules["scripts._helpers"] = helpers

    sys.path.insert(0, str(repo))
    return importlib.import_module("scripts.build_industry_sector_ratios")


def _synthetic_idees(fec_mwh_per_t: float, eff_met: float, toe_to_mwh: float) -> dict[str, pd.Series]:
    fec_idx = [f"_pad_fec_{i}" for i in range(160)]
    ued_idx = [f"_pad_ued_{i}" for i in range(160)]
    emi_idx = [f"_pad_emi_{i}" for i in range(160)]
    out_idx = [f"_pad_out_{i}" for i in range(20)]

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

    fec_idx[32] = ued_idx[32] = emi_idx[32] = "Aluminium - primary production"
    fec_idx[33:43] = ued_idx[33:43] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
        "Aluminium electrolysis (smelting)",
        "Aluminium processing - Electric",
        "Aluminium processing  (metallurgy e.g. cast house, reheating)",
        "Aluminium finishing - Electric",
        "Aluminium finishing",
    ]
    emi_idx[33] = "Process emissions"

    fec_idx[70] = ued_idx[70] = "Aluminium - secondary production"
    fec_idx[71:82] = ued_idx[71:82] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
        "Secondary aluminium - Electric",
        "Secondary aluminium (incl. pre-treatment, remelting)",
        "Aluminium processing - Electric",
        "Aluminium processing  (metallurgy e.g. cast house, reheating)",
        "Aluminium finishing - Electric",
        "Aluminium finishing",
    ]

    fec_idx[113] = ued_idx[113] = emi_idx[113] = "Other non-ferrous metals"
    fec_idx[114:125] = ued_idx[114:125] = [
        "Lighting",
        "Air compressors",
        "Motor drives",
        "Fans and pumps",
        "Low-enthalpy heat",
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

    # Set output = 1,000 kt (1.0 Mt) so energy (ktoe) converts cleanly:
    # 1 MWh/t * 1,000 kt = 1,000 GWh = 1,000 / 11.630 ktoe
    out.iloc[9] = 1000.0
    fec_ktoe = fec_mwh_per_t * 1000.0 / toe_to_mwh
    ued_ktoe = fec_ktoe * eff_met
    fec.iloc[14] = fec.iloc[15] = fec_ktoe
    ued.iloc[14] = ued.iloc[15] = ued_ktoe
    return {"fec": fec, "ued": ued, "emi": emi, "out": out}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    bisr = _import_bisr(Path(args.repo))
    fec_mwh_per_t = 1.20  # parametric calcination final energy intensity
    ef_gas_t_per_mwh = 0.202  # standard natural gas LHV CO2 factor

    rows = []
    for eff in [0.65, 0.70, 0.75, 0.80, 0.85]:
        bisr.load_idees_data = lambda *_a, _e=eff, **_kw: _synthetic_idees(fec_mwh_per_t, _e, bisr.toe_to_MWh)
        df = bisr.non_ferrous_metals("unused", 2021)
        mwh_t = float(df.loc["methane", "Alumina production"])
        rows.append(
            {
                "eff_met": eff,
                "methane_MWh_per_t": mwh_t,
                "eu27_2Mt_TWh_yr": mwh_t * 2.0,
                "eu27_2Mt_MtCO2_yr": mwh_t * 2.0 * ef_gas_t_per_mwh,
                "eu27_5Mt_TWh_yr": mwh_t * 5.0,
                "eu27_5Mt_MtCO2_yr": mwh_t * 5.0 * ef_gas_t_per_mwh,
            }
        )

    out = {
        "label": args.label,
        "parametric_fec_MWh_per_t": fec_mwh_per_t,
        "ef_gas_tCO2_per_MWh": ef_gas_t_per_mwh,
        "rows": rows,
    }
    Path(args.out).write_text(json.dumps(out, indent=2))
    r70 = [r for r in rows if r["eff_met"] == 0.70][0]
    print(f"Wrote {args.out}: eff=0.70 -> {r70['methane_MWh_per_t']:.4f} MWh/t, 2Mt={r70['eu27_2Mt_TWh_yr']:.3f} TWh / {r70['eu27_2Mt_MtCO2_yr']:.3f} MtCO2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
