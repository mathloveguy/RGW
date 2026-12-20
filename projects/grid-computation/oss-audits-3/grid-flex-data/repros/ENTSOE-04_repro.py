"""Reproducer for ENTSOE-04: _parse_datetimeindex misses 23:00Z -> 00:00Z DST fall-back wrap.

On unpatched fboerman/entsoe-py @ 2de114ce, series_parsers.py:79 checks
`end.hour == start.hour + 1`, which is False when start.hour == 23 and end.hour == 0
(e.g., Europe/London autumn DST fall-back: 2025-10-25T23:00Z to 2025-10-27T00:00Z is 1 day, 25 h).

Exits 1 while buggy, 0 when fixed.
"""
import sys

import bs4

from entsoe.series_parsers import _parse_datetimeindex

XML_LONDON_DST_DAY = """
<TimeSeries>
  <resolution>P1D</resolution>
  <Period>
    <timeInterval>
      <start>2025-10-25T23:00Z</start>
      <end>2025-10-27T00:00Z</end>
    </timeInterval>
  </Period>
</TimeSeries>
"""


def main() -> int:
    soup = bs4.BeautifulSoup(XML_LONDON_DST_DAY, "html.parser").find("timeseries")
    idx = _parse_datetimeindex(soup)
    print(f"Got len={len(idx)}, index={list(idx)} (expected len=1)")
    if len(idx) != 1:
        print("FAIL: extra day entry emitted across 23:00Z -> 00:00Z DST fall-back")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
