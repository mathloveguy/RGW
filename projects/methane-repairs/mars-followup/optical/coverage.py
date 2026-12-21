"""Recount coverage and match individual dates, using the frozen scene ledger only."""
import csv
import sys
from datetime import date
from pathlib import Path

from cases import CASES, phase

SCREENS = ["primary", "loose", "tight", "no_centre", "scl_only"]


def gap(a, b):
    delta = abs((date.fromisoformat(a).replace(year=2000)
                 - date.fromisoformat(b).replace(year=2000)).days)
    return min(delta, 366-delta)


def distinct_pairs(pres, posts, same_platform):
    # One-to-one matching across calendar dates by augmenting paths.
    edges = {}
    for r in posts:
        options = sorted((gap(r["day"], p["day"]), p["scene"], p["day"])
                         for p in pres if r["orbit"] == p["orbit"] and
                         (not same_platform or p["platform"] == r["platform"]))
        options = [o for o in options if o[0] <= 30]
        match = r["nearest_same_platform" if same_platform else "nearest"]
        assert (options[0][1] if options else "") == match
        edges[r["day"]] = [o[2] for o in options]
    assigned = {}

    def augment(day, seen):
        for t in edges[day]:
            if t in seen:
                continue
            seen.add(t)
            if t not in assigned or augment(assigned[t], seen):
                assigned[t] = day
                return True
        return False

    for day in edges:
        augment(day, set())
    return sum(bool(v) for v in edges.values()), len(assigned)


def wind_check(data, weather, pres, posts):
    from statistics import median
    from wind import angular
    speeds, errors = [], []
    for r in data:
        if r["pass_best"] != "1" or r["listed"] != "1" or r["period"] == "exclude":
            continue
        obs = weather[r["scene"]]
        if obs["era_minus_listed_ms"]:
            speeds.append(abs(float(obs["era_minus_listed_ms"])))
        if obs["angle_difference"]:
            errors.append(float(obs["angle_difference"]))
    print("  median absolute wind mismatch, m/s and degrees", len(speeds),
          median(speeds) if speeds else "-", len(errors), median(errors) if errors else "-")
    for tol in (.5, 1, 2):
        by_speed = by_both = 0
        for r in posts:
            a = weather[r["scene"]]
            if not a["wind_ms"]:
                continue
            speed = direction = False
            for p in pres:
                if r["orbit"] != p["orbit"] or gap(r["day"], p["day"]) > 30:
                    continue
                b = weather[p["scene"]]
                if not b["wind_ms"] or abs(float(a["wind_ms"])-float(b["wind_ms"])) > tol+1e-9:
                    continue
                speed = True
                if (a["wind_from"] and b["wind_from"] and
                        min(float(a["wind_ms"]), float(b["wind_ms"])) > .5 and
                        angular(float(a["wind_from"]), float(b["wind_from"])) <= 45):
                    direction = True
            by_speed += speed
            by_both += direction
        print("  near listed positive with wind tolerance", tol, "speed, speed+bearing",
              by_speed, by_both)


def summarize(rows, weather=None):
    assert len({r["scene"] for r in rows}) == len(rows)
    for sid in CASES:
        data = [r for r in rows if r["case"] == sid]
        for r in data:
            assert phase(sid, date.fromisoformat(r["day"])) == r["period"]
            assert int(r["primary"]) == int(
                r["centre_ok"] == "1" and int(r["near_ok"]) >= 397 and
                int(r["all_ok"]) >= 8161 and float(r["sun_deg"]) >= 20)
        def counts(items):
            return [sum(r[name] == "1" for r in items) for name in SCREENS]

        passes = [r for r in data if r["pass_best"] == "1"]
        days = [r for r in data if r["day_best"] == "1"]
        assert len(set(r["day"] for r in data)) == len(days) == len(set(r["day"] for r in days))
        assert len(set((r["platform"], r["orbit"], r["datatake"]) for r in data)) == len(passes)
        print(sid, "items, passes, days:", len(data), len(passes), len(days))
        for period in ("before", "exclude", "after"):
            labels = [r for r in passes if r["period"] == period and r["listed"] == "1"]
            ds = [r for r in days if r["period"] == period]
            eligible = [r for r in ds if r["primary"] == "1"]
            print(" ", period, "positive keys", len(labels), counts(labels),
                  "days", len(ds), "eligible", len(eligible))
            # A day can use any product passing the alternative screen.
            for name in SCREENS[1:]:
                valid = {r["day"] for r in data if r["period"] == period and r[name] == "1"}
                if period != "exclude":
                    print("   ", name, len(valid))
            if period == "before":
                pres = [r for r in labels if r["primary"] == "1"]
            if period == "after":
                if weather:
                    wind_check(data, weather, pres, eligible)
                for same in (False, True):
                    print("  same platform" if same else "  any platform",
                          "(days with a neighbour, max distinct pairs)",
                          distinct_pairs(pres, eligible, same))
        for start, end in ((1, 183), (184, 365)):
            rel = lambda r: (date.fromisoformat(r["day"]) - CASES[sid][0]).days
            ds = [r for r in days if start <= rel(r) <= end]
            print("  post days", start, "to", end, "eligible / acquired",
                  sum(r["primary"] == "1" for r in ds), "/", len(ds))
        if sid == "TKM_S_053":
            for lo, hi in (("2025-08-01", "2026-01-31"), ("2026-02-01", "2026-07-31")):
                window = [r for r in days if lo <= r["day"] <= hi]
                print("  calendar half", lo, hi, sum(r["primary"] == "1" for r in window),
                      "/", len(window))
        for orbit in sorted({r["orbit"] for r in data}):
            for period in ("before", "after"):
                subset = [r for r in data if r["orbit"] == orbit and
                          r["platform"] == "S2B" and r["period"] == period]
                acquired = {r["day"] for r in subset}
                valid = {r["day"] for r in subset if r["primary"] == "1"}
                print(" ", orbit, "S2B", period, len(valid), "/", len(acquired))


if __name__ == "__main__":
    weather = None
    if len(sys.argv) > 2:
        with Path(sys.argv[2]).open(newline="") as handle:
            weather = {r["scene"]: r for r in csv.DictReader(handle)}
    with Path(sys.argv[1]).open(newline="") as stream:
        print("Screens", *SCREENS)
        summarize(list(csv.DictReader(stream)), weather)
