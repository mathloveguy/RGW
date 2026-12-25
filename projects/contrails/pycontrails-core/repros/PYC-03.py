"""PYC-03: Flight.clean_and_resample never takes its large-gap branch (NaN comparison).

A flight sampled every 5 s cruises at 34,000 ft, has a 90-minute gap, and reappears at 36,000 ft.
The large-gap branch fills the gap first (step climb), and then filters the altitude. It is skipped,
so the filter sees both levels as neighbours. Exit 1 if the gap is filled at an altitude that is
neither the level before nor the level after the gap.
"""

import sys

import numpy as np

from pycontrails import Flight

n = 360
sec = np.arange(n) * 5.0
sec = np.concatenate([sec, sec[-1] + 90 * 60 + sec])
before = sec[n - 1]
after = sec[n]
fl = Flight(
    longitude=-60.0 + 0.0025 * sec,
    latitude=np.full(sec.size, 50.0),
    altitude_ft=np.where(np.arange(2 * n) < n, 34000.0, 36000.0),
    time=np.datetime64("2024-01-01", "ns") + (sec * 1e9).astype("timedelta64[ns]"),
)

print("np.max(segment_duration) =", np.max(fl.segment_duration()), "-> compared with 300.0")
out = fl.clean_and_resample()
t = (out["time"] - fl["time"][0]) / np.timedelta64(1, "s")
gap = out.altitude_ft[(t > before + 120) & (t < after - 120)]
error = np.minimum(np.abs(gap - 34000.0), np.abs(gap - 36000.0))

print(f"altitude in the gap: min {gap.min():.0f} ft, max {gap.max():.0f} ft")
print(f"share of the gap more than 500 ft from either flown level: {np.mean(error > 500):.0%}")
if np.mean(error > 500) > 0.5:
    print("DEFECT PRESENT: the gap is flown at a level the aircraft never used")
    sys.exit(1)
print("OK")
