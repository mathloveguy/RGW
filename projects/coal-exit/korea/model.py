#!/usr/bin/env python3
"""What the closing dates in Korea's coal roadmap do and do not fix.

Reads units.csv (one row per coal unit) and inputs.csv (low, central, high).
Writes results/*.csv and prints the tables used in README.md.
This is arithmetic on published dates and averages, not a dispatch model.
Standard library only. Run: python3 model.py
"""
import csv
import itertools
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
YEARS = list(range(2027, 2041))
HOURS = 8.76  # thousand hours in a year: GW x HOURS x running rate = TWh


def read(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def parse_date(text):
    """'2029' means the end of 2029; '2027-03' means the end of March 2027."""
    text = text.strip()
    if not text:
        return None
    year, _, month = text.partition("-")
    return int(year) + (int(month[:2]) / 12 if month else 1.0)


def load_units():
    units = []
    for r in read("units.csv"):
        if r["operating"] != "yes":
            continue
        part = (int(r["start_month"] or 7) - 0.5) / 12  # mid-year where the month is unknown
        units.append({"name": f'{r["station"]} {r["unit"]}', "gw": float(r["mw"]) / 1000,
                      "start": int(r["start_year"]) + part, "life_end": int(r["design_end_year"]) + part,
                      "published": parse_date(r["announced_close_or_convert_date"]), "group": r["group"]})
    return units


def roadmap_close(units):
    """Closing time of each unit under the roadmap of 16 December 2026.

    The roadmap gives no date per unit; the 12th Basic Plan is to fix them.
    Groups A (23 units, 2027-2032) and B (16 units, 2033-2037) use a date a
    source names, else the end of the 30-year life, moved into the roadmap's
    window. Three units already past 30 years with no published date (Boryeong 6,
    Samcheonpo 3 and 4) are assumed to stop at the end of 2027, because the
    government reportedly expects seven closures that year at Hadong, Boryeong
    and Samcheonpo. Group C (21 units) stops oldest first: about 5 GW
    at the end of 2038, about 5 GW at the end of 2039, the rest at the end of 2040.
    """
    window = {"A": (2027.0, 2033.0), "B": (2033.0, 2038.0)}
    close, done = {}, 0.0
    for u in sorted(units, key=lambda u: (u["start"], u["name"])):
        if u["group"] in window:
            lo, hi = window[u["group"]]
            t = u["published"] or (u["life_end"] if u["life_end"] >= 2027 else 2028.0)
            close[u["name"]] = min(hi, max(lo, t))
        else:
            done += u["gw"]
            close[u["name"]] = 2039.0 if done <= 5.5 else 2040.0 if done <= 10.5 else 2041.0
    return close


def shift(units, close, groups, years):
    """Move groups forward by a number of years (negative = later)."""
    out = dict(close)
    for u in units:
        if u["group"] in groups:
            out[u["name"]] = max(2027.0, close[u["name"]] - years)
    return out


def capacity(units, close, year):
    """Average GW open during a year, counting part-years."""
    return sum(u["gw"] * min(1.0, max(0.0, close[u["name"]] - year)) for u in units)


def main():
    p = {r["name"]: {k: float(r[k]) for k in ("low", "central", "high")} for r in read("inputs.csv")}
    c = {k: v["central"] for k, v in p.items()}
    units = load_units()
    close = roadmap_close(units)
    gw_now = sum(u["gw"] for u in units)
    ef, gas_ef = c["coal_t_per_mwh"], c["gas_t_per_mwh"]
    print(f"{len(units)} units, {gw_now:.2f} GW; {c['coal_twh_now']} TWh is a running rate of "
          f"{c['coal_twh_now'] / (gw_now * HOURS):.1%}")
    for g in "ABC":
        sel = [u for u in units if u["group"] == g]
        print(f"  group {g}: {len(sel)} units, {sum(u['gw'] for u in sel):.2f} GW")
    write("closing_dates.csv", [
        {"unit": u["name"], "mw": round(u["gw"] * 1000, 1), "group": u["group"],
         "modelled_close": round(close[u["name"]], 2),
         "date_is_published": "yes" if u["published"] and u["group"] != "C" else "no"} for u in units])

    # Table 1. What the 2035 power-sector target leaves for coal.
    gw35, room, rows = capacity(units, close, 2035), {}, []
    for end in ("loose", "tight"):
        target = c[f"power_target_2035_{end}"]
        for level in ("low", "central", "high"):
            gas = p["gas_twh_2035"][level]
            left = target - gas * gas_ef - c["other_power_mt_2035"]
            room[end, level] = max(0.0, left) / ef
            rows.append({"target_end": end, "target_mt": target, "gas_twh": gas, "coal_gw_2035": round(gw35, 2),
                         "room_for_coal_mt": round(left, 1), "room_for_coal_twh": round(room[end, level], 1),
                         "max_running_rate": round(room[end, level] / (gw35 * HOURS), 3),
                         "sector_mt_if_coal_runs_30pct": round(
                             gw35 * HOURS * 0.30 * ef + gas * gas_ef + c["other_power_mt_2035"], 1)})
    write("target_2035.csv", rows)
    print(f"\n2035: {gw35:.1f} GW of coal still open")
    for r in rows:
        print(f'  target {r["target_mt"]} Mt, gas {r["gas_twh"]:5.1f} TWh: coal {r["room_for_coal_mt"]:5.1f} Mt = '
              f'{r["room_for_coal_twh"]:5.1f} TWh, rate {r["max_running_rate"]:.1%}; '
              f'sector at a 30% rate {r["sector_mt_if_coal_runs_30pct"]} Mt')

    # Table 1a. The nearer test: what the 2030 sector target leaves for coal.
    gw30, rows = capacity(units, close, 2030), []
    for level in ("low", "central", "high"):
        left = c["power_target_2030"] - c["gas_twh_2030"] * gas_ef - p["other_power_mt_2030"][level]
        rows.append({"basis": f"target minus gas and other plants ({p['other_power_mt_2030'][level]:.0f} Mt)",
                     "coal_gw_2030": round(gw30, 2), "coal_twh": round(left / ef, 1),
                     "running_rate": round(left / ef / (gw30 * HOURS), 3)})
    rows.append({"basis": "coal output in the final 11th plan", "coal_gw_2030": round(gw30, 2),
                 "coal_twh": c["plan11_coal_twh_2030"],
                 "running_rate": round(c["plan11_coal_twh_2030"] / (gw30 * HOURS), 3)})
    write("target_2030.csv", rows)
    print(f"\n2030: {gw30:.1f} GW of coal still open")
    for r in rows:
        print(f'  {r["basis"]:<46}{r["coal_twh"]:6.1f} TWh, rate {r["running_rate"]:.1%}')
    est = 186.4 * ef + 163.111 * (1 - 0.078) * gas_ef + (220.43 - 170.828 * ef - 163.111 * gas_ef)
    write("rough_2026.csv", [{"item": "power sector 2026, rough", "mt": round(est, 1),
                              "sector_target_2026_mt": 211.8,
                              "basis": "coal 186.4 TWh, gas 7.8% below 2025, other plants as in 2025"}])
    print(f"Rough 2026 power-sector total: {est:.0f} Mt (yearly target 211.8; sector definitions may differ)")

    def paths(v, dates=close):
        """Coal TWh by year, with the same closing dates, under four ways of running the plants."""
        now, rate = v["coal_twh_now"], v["coal_twh_now"] / (gw_now * HOURS)
        target = room["loose", "central"]
        out = {"same output": {}, "same running rate": {}, "ministry expectation": {}, "limit to 2035 target": {}}
        for y in YEARS:
            full = capacity(units, dates, y) * HOURS
            out["same output"][y] = min(now, full * v["cf_max"])
            out["same running rate"][y] = full * rate
            out["ministry expectation"][y] = full * (rate + (v["cf_after_2035"] - rate) * min(1.0, (y - 2026) / 10))
            line = now + (target - now) * (y - 2026) / 9 if y <= 2035 else target * (2040 - y) / 5
            out["limit to 2035 target"][y] = min(line, out["same output"][y])
        return out

    base, rows = paths(c), []
    for y in YEARS:
        gw = capacity(units, close, y)
        row = {"year": y, "coal_gw": round(gw, 2)}
        row.update({k.replace(" ", "_") + "_twh": round(v[y], 1) for k, v in base.items()})
        row["rate_for_same_output"] = round(base["same output"][y] / (gw * HOURS), 3)
        rows.append(row)
    write("by_year.csv", rows)
    print("\nyear    GW   same output  same rate  ministry  limit (TWh)  rate for same output")
    for r in rows:
        v = list(r.values())
        print(f"{v[0]}  {v[1]:5.1f}  {v[2]:10.1f} {v[3]:10.1f} {v[4]:9.1f} {v[5]:9.1f} {v[6]:14.1%}")

    # Table 1b. How long 2025 output stays possible, by the highest running rate the fleet can hold.
    rows = []
    for ceiling in (0.60, 0.65, 0.70, 0.74, 0.80):
        ok = [y for y in YEARS if capacity(units, close, y) * HOURS * ceiling >= c["coal_twh_now"]]
        rows.append({"highest_running_rate": ceiling, "last_year_with_2025_output": max(ok),
                     "coal_mt_2027_2040": round(ef * sum(
                         min(c["coal_twh_now"], capacity(units, close, y) * HOURS * ceiling) for y in YEARS))})
    write("ceilings.csv", rows)
    print("\nLast year 2025 output is possible, by highest running rate:",
          "; ".join(f'{r["highest_running_rate"]:.0%} {r["last_year_with_2025_output"]} ({r["coal_mt_2027_2040"]} Mt)'
                    for r in rows))

    # Table 2. Cumulative coal CO2; ranges are the extremes over all input corners.
    names = ["coal_twh_now", "coal_t_per_mwh", "cf_max", "cf_after_2035"]
    corners = [dict(c, **dict(zip(names, vals)))
               for vals in itertools.product(*[(p[n]["low"], p[n]["high"]) for n in names])]
    solved = [(v, paths(v)) for v in corners]
    rows = []
    for k in base:
        vals = [sum(q[k].values()) * v["coal_t_per_mwh"] for v, q in solved]
        rows.append({"path": k, "coal_mt_2027_2040": round(sum(base[k].values()) * ef),
                     "low": round(min(vals)), "high": round(max(vals))})
    write("cumulative.csv", rows)
    print("\nCoal CO2 2027-2040 with the same closing dates, Mt")
    for r in rows:
        print(f'  {r["path"]:<24}{r["coal_mt_2027_2040"]:6d}  ({r["low"]} to {r["high"]})')

    # Table 3. What one change moves, under each way of running the plants.
    changes = {"all 21 newer units close three years earlier": shift(units, close, "C", 3),
               "groups A and B close one year earlier": shift(units, close, "AB", 1),
               "group A closes two years later": shift(units, close, "A", -2)}
    shifted = {k: (paths(c, d), [paths(v, d) for v in corners]) for k, d in changes.items()}
    rows = []
    for reading in ("same output", "same running rate", "ministry expectation"):
        items = {k: (sum(base[reading].values()) - sum(s[0][reading].values()),
                     [sum(q[reading].values()) - sum(t[reading].values()) for (_, q), t in zip(solved, s[1])])
                 for k, s in shifted.items()}

        def over(q):
            return sum(max(0.0, q[reading][y] - q["limit to 2035 target"][y]) for y in YEARS)
        items["annual limit in line with the 2035 target"] = (over(base), [over(q) for _, q in solved])
        for name, (twh, many) in items.items():
            vals = [t * v["coal_t_per_mwh"] for t, v in zip(many, corners)]
            rows.append({"how_plants_run": reading, "change": name, "coal_twh": round(twh, 1),
                         "mt_if_replaced_by_clean": round(twh * ef, 1), "low": round(min(vals), 1),
                         "high": round(max(vals), 1), "mt_if_replaced_by_gas": round(twh * (ef - gas_ef), 1)})
    write("changes.csv", rows)
    print("\nCO2 avoided 2027-2040, Mt (negative = added)")
    for r in rows:
        print(f'  {r["how_plants_run"]:<21}{r["change"]:<46}{r["mt_if_replaced_by_clean"]:7.1f} clean '
              f'({r["low"]} to {r["high"]}) {r["mt_if_replaced_by_gas"]:7.1f} gas')

    # Table 4. The reserve after 2040, by permitted hours. 2,628 h is a 30% rate.
    last = [u for u in units if close[u["name"]] == 2041.0]
    gw_res = sum(u["gw"] for u in last)
    rows = [{"hours_per_year": h, "units": len(last), "gw": round(gw_res, 2), "twh": round(gw_res * h / 1000, 1),
             "mt_per_year": round(gw_res * h / 1000 * ef, 1)} for h in (100, 500, 1000, 2628)]
    write("reserve.csv", rows)
    print(f"\nReserve, {len(last)} units, {gw_res:.1f} GW:",
          "; ".join(f'{r["hours_per_year"]} h = {r["mt_per_year"]} Mt/yr' for r in rows))

    # Table 5. Growth in non-fossil supply needed for the weaker 2035 target.
    fossil25, fossil35 = 170.828 + 163.111, room["loose", "central"] + c["gas_twh_2035"]
    need = (708.0 - 595.649) + (fossil25 - fossil35)
    seen = ((184.693 + 68.118) - (160.184 + 36.527)) / 5
    write("clean_supply.csv", [{"need_twh_2025_2035": round(need, 1), "need_per_year": round(need / 10, 1),
                                "growth_per_year_2020_2025": round(seen, 1), "ratio": round(need / 10 / seen, 2)}])
    print(f"\nNon-fossil supply must grow {need / 10:.1f} TWh a year in 2025-2035; it grew {seen:.1f} in 2020-2025")

    # Table 6. What a yearly limit leaves for the months of highest demand.
    # Assumed peak months: December to February and July to August, 152 days.
    days, rows = 90 + 62, []
    cases = [(2030, "2030 target, other plants 15 Mt", gw30, None),
             (2030, "2030 target, other plants 5 Mt", gw30, None),
             (2035, "2035 target 88.3 Mt, gas 107 TWh", gw35, room["loose", "central"]),
             (2035, "2035 target 70.0 Mt, gas 107 TWh", gw35, room["tight", "central"])]
    for (year, name, gw, twh), level in zip(cases, ("high", "low", None, None)):
        if twh is None:
            twh = (c["power_target_2030"] - c["gas_twh_2030"] * gas_ef - p["other_power_mt_2030"][level]) / ef
        hours = twh * 1000 / gw
        rows.append({"year": year, "limit": name, "coal_gw": round(gw, 2), "coal_twh": round(twh, 1),
                     "full_output_hours": round(hours), "hours_per_peak_day": round(hours / days, 1)})
    write("peak_months.csv", rows)
    print("\nFull output of every open coal unit under a yearly limit, if used only in 152 peak-season days")
    for r in rows:
        print(f'  {r["limit"]:<36}{r["full_output_hours"]:5d} h a year = {r["hours_per_peak_day"]:4.1f} h a day')


if __name__ == "__main__":
    main()
