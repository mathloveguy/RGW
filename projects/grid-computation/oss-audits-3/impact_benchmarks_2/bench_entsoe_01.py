#!/usr/bin/env python3
"""Full-year 8,760-h synthetic ENTSO-E generation XML benchmark for ENTSOE-01.

Constructs a realistic 365-day hourly GL_MarketDocument XML for a hydro-pumped-
storage-heavy grid where `Hydro Pumped Storage` (B10) appears as `Actual Consumption`
only (`outBiddingZone_Domain.mRID`, pumping-only feed into an accounting script),
quantifying total annual net MWh, net-demand sign error, and implied CO2 intensity
distortion when `parse_generation(..., nett=True)` flips consumption positive!
Also checks Case 2 (`per_plant=True, nett=True`) crash status.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def make_xml(hours: int = 8760, seed: int = 42) -> str:
    rng = np.random.default_rng(seed)
    t = np.arange(hours)
    # Typical overnight/midday pumping profile (~1,800 MW mean while pumping, ~16 TWh/yr ~ Germany/Austria scale).
    pump_mw = np.round(np.maximum(0.0, 2200.0 * (0.55 - 0.55 * np.cos(2 * np.pi * (t - 2) / 24.0)) + 250.0 * rng.normal(size=hours)), 1)
    points = "\n".join(
        f"      <Point><position>{i + 1}</position><quantity>{pump_mw[i]}</quantity></Point>"
        for i in range(hours)
    )
    return f"""<GL_MarketDocument>
  <TimeSeries>
    <MktPSRType><psrType>B10</psrType></MktPSRType>
    <outBiddingZone_Domain.mRID>10YDE-VE-------2</outBiddingZone_Domain.mRID>
    <curveType>A01</curveType>
    <Period>
      <timeInterval><start>2025-01-01T00:00Z</start><end>2026-01-01T00:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
{points}
    </Period>
  </TimeSeries>
</GL_MarketDocument>"""


def make_per_plant_xml() -> str:
    return """<GL_MarketDocument>
  <TimeSeries>
    <MktPSRType><psrType>B10</psrType><PowerSystemResources><mRID codingScheme="A01">11W0-1</mRID><name>PlantA</name></PowerSystemResources></MktPSRType>
    <inBiddingZone_Domain.mRID>10YDE-VE-------2</inBiddingZone_Domain.mRID>
    <curveType>A01</curveType>
    <Period><timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval><resolution>PT60M</resolution>
      <Point><position>1</position><quantity>100</quantity></Point>
      <Point><position>2</position><quantity>120</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <MktPSRType><psrType>B10</psrType><PowerSystemResources><mRID codingScheme="A01">11W0-1</mRID><name>PlantA</name></PowerSystemResources></MktPSRType>
    <outBiddingZone_Domain.mRID>10YDE-VE-------2</outBiddingZone_Domain.mRID>
    <curveType>A01</curveType>
    <Period><timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval><resolution>PT60M</resolution>
      <Point><position>1</position><quantity>40</quantity></Point>
      <Point><position>2</position><quantity>20</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>"""


def run_benchmark() -> dict:
    from entsoe.parsers import parse_generation

    xml = make_xml()
    df = parse_generation(xml, nett=True)
    phs_twh = float(df["Hydro Pumped Storage"].sum() / 1e6)
    # Place inside a 500 TWh grid producing 150 MtCO2/yr (true EF = 300 g/kWh).
    # Treating PHS pumping consumption as positive clean generation inflates denominator by +2 * |phs_twh|!
    other_gen_twh = 500.0
    co2_mt = 150.0
    true_net_gen = other_gen_twh - abs(phs_twh)
    reported_net_gen = other_gen_twh + phs_twh
    ef_reported = co2_mt / reported_net_gen * 1000.0
    ef_true = co2_mt / true_net_gen * 1000.0

    try:
        df_pp = parse_generation(make_per_plant_xml(), per_plant=True, nett=True)
        pp_status = f"ok:{df_pp[('PlantA', 'Hydro Pumped Storage')].tolist()}"
    except Exception as exc:
        pp_status = f"raised:{type(exc).__name__}:{exc}"

    return {
        "n_hours": int(len(df)),
        "phs_annual_twh": phs_twh,
        "phs_abs_error_twh": phs_twh - (-abs(phs_twh)),
        "grid_net_gen_twh": reported_net_gen,
        "expected_grid_net_gen_twh": true_net_gen,
        "implied_ef_g_per_kwh": ef_reported,
        "expected_ef_g_per_kwh": ef_true,
        "implied_ef_err_pct": 100.0 * (ef_reported / ef_true - 1.0),
        "per_plant_nett_status": pp_status,
    }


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
