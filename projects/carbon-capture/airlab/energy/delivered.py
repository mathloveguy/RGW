"""2025 mainland Korea tariff example and U.S. industrial retail comparisons.

Annual price scenarios only. Sources, contract assumptions, and units in README.md.
Run with python3 -B delivered.py. Outputs are written beside this file.
"""
from calendar import monthrange
import csv
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEAR = 2025
FX = 1421.3963             # KRW per USD
KW = 50_000                # Billed monthly maximum and instantaneous load while on
ADDER = 9.0 + 5.0          # Climate/environment and fuel, KRW/kWh
VAT = 0.10
LEVY = {m: 0.032 if m <= 6 else 0.027 for m in range(1, 13)}
# Industrial Eul, high voltage B at 154 kV. Monthly KRW/kW, then KRW/kWh
# per off-peak, intermediate, peak for summer, shoulder, winter respectively.
SCHEDULES = {
    "I": (6630, (126.3, 178.6, 259.8), (126.3, 148.6, 178.9), (133.3, 178.6, 234.8)),
    "II": (7380, (122.5, 174.8, 256.0), (122.5, 144.8, 175.1), (129.5, 174.8, 231.0)),
    "III": (8190, (120.8, 173.1, 254.4), (120.8, 143.2, 173.5), (127.9, 173.1, 229.3)),
}
# KASI ordinary calendar excluding temporary holidays. Sundays added below.
HOLIDAYS = {101, 128, 129, 130, 301, 303, 505, 506, 606, 815, 1003, 1005,
            1006, 1007, 1008, 1009, 1225}


def band(month, day, hour):
    """Index 0,1,2 for a local hour beginning at hour."""
    w = date(YEAR, month, day).weekday()
    if w == 6 or 100 * month + day in HOLIDAYS or hour < 8 or hour >= 22:
        return 0
    if w == 5:
        return 1
    if month in (11, 12, 1, 2):
        return 2 if 9 <= hour < 12 or 16 <= hour < 19 else 1
    return 2 if hour == 11 or 13 <= hour < 18 else 1


def month_bins(option):
    for m in range(1, 13):
        season = 1 if 6 <= m <= 8 else 2 if 3 <= m <= 10 else 3
        bills = SCHEDULES[option][season]
        count = [0, 0, 0]
        for d in range(1, monthrange(YEAR, m)[1] + 1):
            for h in range(24):
                count[band(m, d, h)] += 1
        for b, n in enumerate(count):
            yield (m, b), n, bills[b]


def bill(option, case):
    bins = list(month_bins(option))
    assert sum(n for _, n, _ in bins) == 8760
    assert sum(n for (_, b), n, _ in bins if b == 0) == 68 * 24 + (365 - 68) * 10
    if case == "cheapest90":
        # Fractional knapsack with identical hourly capacity. Demand held fixed.
        remain = 7884
        hours = {}
        def rank(p):
            (m, _), _, price = p
            return (price + ADDER) * (1 + LEVY[m])
        for slot, count, _ in sorted(bins, key=rank):
            hours[slot] = min(count, remain)
            remain -= hours[slot]
        assert not remain
    else:
        share = {"flat90": 0.90, "flat100": 1.}[case]
        hours = {slot: n * share for slot, n, _ in bins}
    for m in range(1, 13):
        grouped = [r for r in bins if r[0][0] == m]
        counts = [hours[slot] for slot, _, _ in grouped]
        assert sum(counts[1:]) > 0       # peak/intermediate demand can still reach KW
        volume = KW * sum(counts)
        base = KW * SCHEDULES[option][0]
        energy = KW * sum(hours[slot] * price for slot, _, price in grouped)
        supply = energy + volume * ADDER + base
        yield dict(plan=option, case=case, month=m, off_h=counts[0], mid_h=counts[1],
                   peak_h=counts[2], kWh=volume, demand_KRW=base, energy_KRW=energy,
                   adder_KRW=volume * ADDER, supply_KRW=supply, levy_KRW=LEVY[m] * supply,
                   VAT_KRW=VAT * supply)


def summary(months):
    row = {k: sum(x[k] for x in months) for k in list(months[0])[3:]}
    k = row["kWh"]
    s = row["supply_KRW"] / k
    net = s + row["levy_KRW"] / k
    cash = net + row["VAT_KRW"] / k
    return dict(plan=months[0]["plan"], case=months[0]["case"], **row,
                supply_KRW_kWh=s, net_KRW_kWh=net, cash_KRW_kWh=cash,
                net_USD_MWh=1000 * net / FX, cash_USD_MWh=1000 * cash / FX)


def save(name, rows):
    with (HERE / name).open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        for r in rows:
            out.writerow({k: format(v, ".12g") if isinstance(v, float) else v for k,v in r.items()})


def policy_sensitivity(flat90, relief_KRW_kWh):
    """Overlay the announced time-price changes on the *2025* flat profile.

    A shift of three peak hours between day and evening cancels for uniform
    within-band utilization. Discounts apply to the energy term only.
    """
    total = 0.
    for (month, b), n, price in month_bins("III"):
        shoulder = month in (3, 4, 5, 9, 10)
        delta = (5.1, 0., -13.2 if shoulder else -16.9)[b]
        discounted = 0
        if shoulder:
            for d in range(1, monthrange(YEAR, month)[1]+1):
                # No Saturday or holiday has an 11:00 peak. On a normal
                # weekday 11:00 is peak before the shift, so skip these days.
                weekend = date(YEAR, month, d).weekday() >= 5
                if weekend or month * 100 + d in HOLIDAYS:
                    if band(month, d, 11) == b:
                        discounted += 3
        delta_sum = n * (delta - relief_KRW_kWh) - discounted * 0.5 * (price + delta)
        total += delta_sum * (1 + LEVY[month])
    return flat90 + 1000 * total / (8760 * FX)


def policy_lower_bounds():
    """Time-shifting floors with full central-region relief and zero demand cost."""
    months = (3, 4, 5, 9, 10)
    special_hours = 3 * sum(
        date(YEAR, m, d).weekday() >= 5 or m * 100 + d in HOLIDAYS
        for m in months for d in range(1, monthrange(YEAR, m)[1] + 1)
    )
    # Bound over all B options, seasons and bands after time-price adjustments.
    lowest = min(r + (5.1, 0., -13.2 if s == 2 else -16.9)[b]
                 for plan in SCHEDULES.values()
                 for s, rates in enumerate(plan[1:], start=1)
                 for b, r in enumerate(rates))
    def price(fraction):
        return (lowest * fraction + ADDER - 15) * (1 + min(LEVY.values())) * 1000 / FX
    hours = 7884
    assert special_hours == 153 and abs(lowest - 125.9) < 1e-9
    bound = (special_hours * price(.5) + (hours - special_hours) * price(1.)) / hours
    return price(.5), bound


def thermal_and_emissions():
    """Gas is fuel only. Emissions are operational screening values."""
    GJ_PER_MMBTU = 1.055056
    eta = 0.85
    gas_kg_CO2e_GJ = (53.06 + 0.001 * 28 + 0.0001 * 265) / GJ_PER_MMBTU
    fuel = {
        "US_industrial_2025": 5.00 / (1.037 * GJ_PER_MMBTU),
        "Seoul_industrial_2025p": 19.2 * 1000 / FX,
        "Daejeon_industrial_Apr01_2025": 21.9450 * 1000 / FX,
    }
    save("heat.csv", [dict(series=label, USD_GJ_HHV=p, efficiency_HHV=eta,
                           USD_GJ_heat=p/eta, USD_MWh_heat=p*3.6/eta,
                           combustion_kgCO2e_GJ_heat=gas_kg_CO2e_GJ/eta,
                           combustion_kgCO2e_MWh_heat=gas_kg_CO2e_GJ*3.6/eta)
                      for label, p in fuel.items()])
    grid = {"US_2023": 770.9 * 0.45359237 / (1 - 0.042), "Korea_2023": 417.3}
    save("grid.csv", [dict(series=label, kgCO2e_MWh_delivered=e)
                      for label, e in grid.items()])


def main():
    monthly, annual = [], []
    for case in ("flat90", "flat100", "cheapest90"):
        for option in SCHEDULES:
            rows = list(bill(option, case))
            monthly.extend(rows)
            annual.append(summary(rows))
    save("korea_months.csv", monthly)
    save("korea_bills.csv", annual)
    plans = {r["case"]: r for r in annual if r["plan"] == "III"}
    prices = {
        "US_industrial": 85.10,
        "New_Mexico_industrial": 58.50,
        "Korea_industrial_sales": 181.90 * 1000 / FX,
        "Korea_B_III_flat90": plans["flat90"]["net_USD_MWh"],
        "Korea_B_III_with_VAT": plans["flat90"]["cash_USD_MWh"],
        "Korea_B_III_cheapest90": plans["cheapest90"]["net_USD_MWh"],
        "Korea_B_III_energy_only_min": (120.8 + ADDER) * (1 + min(LEVY.values())) * 1000 / FX,
    }
    thermal_and_emissions()
    flat90 = plans["flat90"]["net_USD_MWh"]
    prices["Korea_B_III_flat90_TOU_overlay"] = policy_sensitivity(flat90, 0.)
    prices["Korea_B_III_flat90_TOU_overlay_minus15"] = policy_sensitivity(flat90, 15.)
    single_hour, any_90 = policy_lower_bounds()
    prices["B_overlay_minus15_energy_only_floor_any_hour"] = single_hour
    prices["B_overlay_minus15_energy_only_floor_90pct"] = any_90
    save("prices.csv", [dict(series=label, USD_MWh=p, kWh_t_at_5=5000 / p,
                             compression_USD_t=61.99102695 * p / 1000,
                             ideal_air_USD_t=191.9732102698 * p / 1000)
                        for label, p in prices.items()])


if __name__ == "__main__":
    main()
