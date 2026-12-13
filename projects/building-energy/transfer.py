"""Compare two solar hot-water warning rules against NIST's two dated incidents."""
from collections import Counter
from datetime import date
from math import isfinite
from pathlib import Path
import sys

from solar import DAY, SHA, SUN, WATTS, read

YEAR1 = {
    "DHW": "c16841761e1f2adc626ac01cc50174f45624972b18ed97d26647a855bdd1e1c9",
    "SHW": "7f19b8357255a1bb41113d32aeab311634cc7792741d2f9d0cccb3f22bbe4041",
}
YEAR2 = {tag: SHA[tag] for tag in YEAR1}
WI, WO = "DHW_WaterTempSHWHX80galIn", "DHW_WaterTempSHWHX80galOut"
GI, GO = "DHW_SHWGlycolTempIn", "DHW_SHWGlycolTempOut"
PUMP = WATTS[1]


def check(items):
    if [h for h, _ in items] != list(range(24)):
        return "clock"
    if any(r[SUN] is None or not isfinite(r[SUN]) for _, r in items):
        return "sun missing"
    bright = [r for _, r in items if r[SUN] >= 500]
    if len(bright) < 2:
        return "low light"
    for r in bright:
        if any(r[k] is None or not isfinite(r[k]) for k in (WI, WO, GI, GO, PUMP)):
            return "channel missing"
        if not (0 <= r[WI] <= 100 and 0 <= r[WO] <= 100 and -40 <= r[GI] <= 150
                and -40 <= r[GO] <= 150 and r[PUMP] >= 0):
            return "channel range"
    powered = [r for r in bright if r[PUMP] >= 100]
    transfer = [r for r in powered if r[WO] - r[WI] >= 0.3 and r[GI] - r[GO] >= 0.3]
    return not powered, not transfer


def continuous_alerts(days):
    """Operate in date order without using the event log or any future reading."""
    last = None
    for day, items in sorted(days.items()):
        current = check(items)
        if isinstance(current, str):
            continue
        if last and day - last[0] <= 7 * DAY:
            yield day, tuple(a and b for a, b in zip(last[1], current))
        last = (day, current)


def report(root, hashes, start, stop):
    days = read(root, hashes)
    if start.year == 2013:
        # The first release has a single extra midnight row after the stated year.
        days = {d: rows for d, rows in days.items() if d <= date(2014, 6, 30)}
    groups = {"before": [], "inside": [], "after": []}
    for day, items in sorted(days.items()):
        if day in (start, stop):
            continue  # Exclude transition days from both scoring and history here.
        group = "before" if day < start else "after" if day > stop else "inside"
        groups[group].append((day, check(items)))
    print("Episode", start, "through", stop, "boundaries omitted")
    for key, rows in groups.items():
        eligible = [(t, flags) for t, flags in rows if isinstance(flags, tuple)]
        print(key, "eligible", len(eligible), "of", len(rows),
              dict(Counter(x for _, x in rows if isinstance(x, str))))
        for i, name in enumerate(("power", "transfer")):
            flags = [t for t, state in eligible if state[i]]
            warnings = [t for (s, a), (t, b) in zip(eligible, eligible[1:])
                        if a[i] and b[i] and t - s <= 7 * DAY]
            print(name, "flags", len(flags), *(str(t) for t in flags))
            print(name, "persistent days", len(warnings), *(str(t) for t in warnings))

    for i, name in enumerate(("power", "transfer")):
        active = [t for t, signals in continuous_alerts(days) if signals[i]]
        print(name, "warning days without event dates", len(active), *(str(t) for t in active))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 transfer.py YEAR1_DIRECTORY YEAR2_DIRECTORY")
    report(Path(sys.argv[1]), YEAR1, date(2013, 8, 24), date(2013, 9, 3))
    report(Path(sys.argv[2]), YEAR2, date(2015, 2, 19), date(2015, 3, 17))
