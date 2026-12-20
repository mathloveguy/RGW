"""Reproducer for ENTSOE-03: parse_imbalance_volumes drops Resolution when include_resolution=True.

On unpatched fboerman/entsoe-py @ 2de114ce, line 324 calls df.bfill(axis=1).iloc[:, 0]
unconditionally, which discards the Resolution column, casts Imbalance Volume to object,
and can backfill a missing Imbalance Volume with a pd.Timedelta resolution value.

Exits 1 while buggy, 0 when fixed.
"""
import sys

import pandas as pd

from entsoe.parsers import parse_imbalance_volumes

XML_IMB_VOL = """
<Doc>
  <TimeSeries>
    <curveType>A01</curveType>
    <flowDirection.direction>A01</flowDirection.direction>
    <Period>
      <timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T02:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>10</quantity></Point>
      <Point><position>2</position><quantity>20</quantity></Point>
    </Period>
  </TimeSeries>
  <TimeSeries>
    <curveType>A01</curveType>
    <flowDirection.direction>A02</flowDirection.direction>
    <Period>
      <timeInterval><start>2025-01-01T01:00Z</start><end>2025-01-01T03:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>50</quantity></Point>
      <Point><position>2</position><quantity>60</quantity></Point>
    </Period>
  </TimeSeries>
</Doc>
"""


def main() -> int:
    result = parse_imbalance_volumes(XML_IMB_VOL, include_resolution=True)
    print(f"Got type={type(result).__name__}, expected DataFrame with ['Imbalance Volume', 'Resolution']")
    if not isinstance(result, pd.DataFrame):
        print(f"FAIL: returned {type(result).__name__} with dtype={result.dtype}, dropping Resolution column")
        return 1
    if list(result.columns) != ["Imbalance Volume", "Resolution"]:
        print(f"FAIL: unexpected columns {list(result.columns)}")
        return 1
    t2 = pd.Timestamp("2025-01-01T02:00Z")
    if result.loc[t2, "Imbalance Volume"] != -60.0 or result.loc[t2, "Resolution"] != "60min":
        print(f"FAIL: unexpected row at {t2}: {result.loc[t2].to_dict()}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
