"""Reproducer for ENTSOE-02: parse_aggregated_bids ignores <position>.

On unpatched fboerman/entsoe-py @ 2de114ce, _parse_aggregated_bids_timeseries zips
timestamps directly with XML <Point> elements instead of using each point's <position>.
When position 2 is absent, position 3 (300.0 MW) is shifted onto 01:00Z instead of 02:00Z.

Exits 1 while buggy, 0 when fixed.
"""
import math
import sys

import pandas as pd

from entsoe.parsers import parse_aggregated_bids

XML_SPARSE_BIDS = """
<Doc>
  <TimeSeries>
    <mRID>1</mRID>
    <flowDirection.direction>A01</flowDirection.direction>
    <curveType>A03</curveType>
    <Period>
      <timeInterval><start>2025-01-01T00:00Z</start><end>2025-01-01T04:00Z</end></timeInterval>
      <resolution>PT60M</resolution>
      <Point><position>1</position><quantity>100</quantity></Point>
      <Point><position>3</position><quantity>300</quantity></Point>
    </Period>
  </TimeSeries>
</Doc>
"""


def main() -> int:
    df = parse_aggregated_bids(XML_SPARSE_BIDS)
    offered = df[("Up", 1, "Offered")]
    t0 = pd.Timestamp("2025-01-01T00:00Z")
    t1 = pd.Timestamp("2025-01-01T01:00Z")
    t2 = pd.Timestamp("2025-01-01T02:00Z")
    v0, v1, v2 = offered.loc[t0], offered.loc[t1], offered.loc[t2]
    print(f"Offered at 00:00Z={v0}, 01:00Z={v1}, 02:00Z={v2} (expected 100.0, nan, 300.0)")
    ok = (v0 == 100.0) and (pd.isna(v1) or (isinstance(v1, float) and math.isnan(v1))) and (v2 == 300.0)
    if not ok:
        print("FAIL: point at position=3 shifted to wrong timestamp")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
