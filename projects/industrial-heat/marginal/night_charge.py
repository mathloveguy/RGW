"""Night-charging demand cost in published US industrial tariffs.

night_charge.csv holds one row per utility. Seasonal charges are already
averaged over twelve months. This script recomputes two derived columns:

  night_cost_usd_kw_month  charge on maximum demand in any hour plus charge on
                           off-peak (excess) demand, $/kW-month
  demand_adder_usd_mwh     that cost spread over 8 hours a night, 243.3 h/month

and stops if the file disagrees. It then prints the table with the cost of
heat from an electric boiler (98% efficient) on off-peak energy, before and
after the demand cost, next to gas heat at $4-8 per MMBtu. Riders that were
not read are named in the note column and are missing, not zero.

Run from the repository root:
    python3 projects/industrial-heat/marginal/night_charge.py
"""
import csv
from pathlib import Path

HOURS = 8 * 365 / 12          # charging hours a month
BOILER = 0.98                 # electric boiler efficiency
MWH_PER_MMBTU = 0.293071


def main():
    path = Path(__file__).with_name("night_charge.csv")
    rows = list(csv.DictReader(path.open(newline="")))
    print(f"{'utility':40s}{'$/kW-mo':>8s}{'$/MWh':>8s}{'energy':>8s}{'heat, energy only':>19s}{'heat, both':>12s}  fuel")
    costs = []
    for r in sorted(rows, key=lambda r: float(r["night_cost_usd_kw_month"])):
        night = float(r["max_demand_usd_kw"]) + float(r["offpeak_excess_usd_kw"])
        adder = 1000 * night / HOURS
        for name, value in (("night_cost_usd_kw_month", night), ("demand_adder_usd_mwh", adder)):
            if abs(value - float(r[name])) > 0.011:
                raise SystemExit(f"{r['utility']}: {name} is {r[name]}, recomputed {value:.2f}")
        costs.append(night)
        e = r["offpeak_energy_usd_mwh"]
        heat = (f"{float(e):8.2f}{float(e) / BOILER:19.1f}{(float(e) + adder) / BOILER:12.1f}"
                if e else f"{'hourly':>8s}{'-':>19s}{'-':>12s}")
        print(f"{r['utility'][:39]:40s}{night:8.2f}{adder:8.2f}{heat}  {r['fuel_included']}")
    print(f"\n{len(rows)} utilities: {sum(c < 2 for c in costs)} under $2, "
          f"{sum(2 <= c <= 10 for c in costs)} from $2 to $10, {sum(c > 10 for c in costs)} over $10 per kW-month")
    low, high = 4 / MWH_PER_MMBTU / 0.85, 8 / MWH_PER_MMBTU / 0.80
    print(f"Gas heat: ${low:.0f}/MWh ($4, 85% boiler) to ${high:.0f}/MWh ($8, 80% boiler)")


if __name__ == "__main__":
    main()
