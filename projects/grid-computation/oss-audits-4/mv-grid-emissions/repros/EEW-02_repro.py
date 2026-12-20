"""Reproducer for EEW-02: select_station uses strict '>' instead of '>=' for min_fraction_coverage."""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/mv-grid-emissions/eeweather")
sys.path.insert(0, str(REPO))

from eeweather.sources import matching  # noqa: E402

start = datetime(2023, 1, 1, 0, tzinfo=timezone.utc)
end = datetime(2023, 1, 1, 9, tzinfo=timezone.utc)
idx = pd.date_range(start, end, freq="h", tz="UTC")

candidates = pd.DataFrame({"distance_meters": [1000.0]}, index=["USW00023152"])

orig_loader = matching.load_hourly_temp_data
orig_ws = matching.WeatherStation


class _FakeStation:
    def __init__(self, station_id):
        self.id = station_id


def _make_loader(series):
    def _loader(station, start_date, end_date, fetch_from_web, source=None):
        return series, []

    return _loader


try:
    matching.WeatherStation = _FakeStation

    # Case 1: exact 90% coverage (9/10) with min_fraction_coverage=0.9
    s90 = pd.Series([20.0] * 9 + [float("nan")], index=idx, name="temperature")
    matching.load_hourly_temp_data = _make_loader(s90)
    st90, _ = matching.select_station(candidates, coverage_range=(start, end), min_fraction_coverage=0.9)

    # Case 2: 100% complete data (10/10) with min_fraction_coverage=1.0
    s100 = pd.Series([20.0] * 10, index=idx, name="temperature")
    matching.load_hourly_temp_data = _make_loader(s100)
    st100, _ = matching.select_station(candidates, coverage_range=(start, end), min_fraction_coverage=1.0)
finally:
    matching.load_hourly_temp_data = orig_loader
    matching.WeatherStation = orig_ws

print(f"90% coverage vs min=0.9: selected={st90 is not None} (expected True)")
print(f"100% coverage vs min=1.0: selected={st100 is not None} (expected True)")

if st90 is None or st100 is None:
    print("FAIL: select_station rejected candidate meeting exact min_fraction_coverage boundary")
    sys.exit(1)
print("PASS: select_station accepts candidates meeting >= min_fraction_coverage")
