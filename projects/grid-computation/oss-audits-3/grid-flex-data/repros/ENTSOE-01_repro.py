"""Reproducer for ENTSOE-01: parse_generation nett=True sign inversion and KeyError.

On unpatched fboerman/entsoe-py @ 2de114ce:
1. Single-metric Actual Consumption with nett=True returns positive values (+500, +600)
   instead of negative (-500, -600) because the single-level drop branch runs before elif nett.
2. per_plant=True, nett=True raises KeyError (indexes level 0 with levels[-2]).
3. per_plant=True, include_eic=True, nett=True raises KeyError: 'Actual Aggregated'.

Exits 1 while buggy, 0 when fixed.
"""
import sys

import pandas as pd

from entsoe.parsers import parse_generation

XML_CONS_ONLY = """
<GL_MarketDocument>
  <TimeSeries>
    <MktPSRType><psrType>B10</psrType></MktPSRType>
    <outBiddingZone_Domain.mRID>10YDE-VE-------2</outBiddingZone_Domain.mRID>
    <curveType>A01</curveType>
    <Period>
      <timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>500</quantity></Point>
      <Point><position>2</position><quantity>600</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>
"""

XML_PER_PLANT = """
<GL_MarketDocument>
  <TimeSeries>
    <MktPSRType>
      <psrType>B10</psrType>
      <PowerSystemResources>
        <mRID codingScheme="A01">11W0-0000-0001-X</mRID>
        <name>PlantA</name>
      </PowerSystemResources>
    </MktPSRType>
    <inBiddingZone_Domain.mRID>10YDE-VE-------2</inBiddingZone_Domain.mRID>
    <curveType>A01</curveType>
    <Period>
      <timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>100</quantity></Point>
      <Point><position>2</position><quantity>120</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <MktPSRType>
      <psrType>B10</psrType>
      <PowerSystemResources>
        <mRID codingScheme="A01">11W0-0000-0001-X</mRID>
        <name>PlantA</name>
      </PowerSystemResources>
    </MktPSRType>
    <outBiddingZone_Domain.mRID>10YDE-VE-------2</outBiddingZone_Domain.mRID>
    <curveType>A01</curveType>
    <Period>
      <timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>40</quantity></Point>
      <Point><position>2</position><quantity>20</quantity></Point>
    </Period>
  </TimeSeries>
</GL_MarketDocument>
"""


def main() -> int:
    failures = []

    df_cons = parse_generation(XML_CONS_ONLY, nett=True)
    vals = df_cons["Hydro Pumped Storage"].tolist()
    print(f"Case 1 (consumption-only, nett=True): got {vals}, expected [-500.0, -600.0]")
    if vals != [-500.0, -600.0]:
        failures.append("case1_sign_inversion")

    try:
        df_pp = parse_generation(XML_PER_PLANT, per_plant=True, nett=True)
        pp_vals = df_pp[("PlantA", "Hydro Pumped Storage")].tolist()
        print(f"Case 2 (per_plant=True, nett=True): got {pp_vals}, expected [60.0, 100.0]")
        if pp_vals != [60.0, 100.0]:
            failures.append("case2_per_plant_values")
    except Exception as exc:
        print(f"Case 2 (per_plant=True, nett=True): raised {type(exc).__name__}: {exc}")
        failures.append("case2_exception")

    try:
        df_eic = parse_generation(XML_PER_PLANT, per_plant=True, include_eic=True, nett=True)
        eic_vals = df_eic[("PlantA", "Hydro Pumped Storage", "11W0-0000-0001-X")].tolist()
        print(f"Case 3 (per_plant=True, include_eic=True, nett=True): got {eic_vals}, expected [60.0, 100.0]")
        if eic_vals != [60.0, 100.0]:
            failures.append("case3_eic_values")
    except Exception as exc:
        print(f"Case 3 (per_plant=True, include_eic=True, nett=True): raised {type(exc).__name__}: {exc}")
        failures.append("case3_exception")

    if failures:
        print(f"FAIL: {failures}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
