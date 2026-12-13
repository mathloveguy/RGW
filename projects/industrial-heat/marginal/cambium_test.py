"""Does price-driven heat storage raise CO2e under Cambium 2023 hourly data?

For each of 18 regions and solve years 2025, 2030 and 2035 (Mid-case), a
1 MW_th flat process load is served for a cyclic year. Prices are Cambium's
end-use marginal energy cost. Emissions use SRMER, LRMER and AER (load), all
CO2e with precombustion. Three plants, each run with and without storage:

  E  heat pump only, COP 2.5, 2 MW_th of electric heat, no gas, and 12 MWh_th
     of storage (1 MW_th in and out, 98% each way, 0.1% standing loss per
     hour). The relative change from storage does not depend on a constant COP.
  H  the same heat pump and storage with a gas boiler (90%) as an alternative.
  B  electric boiler (99%) plus thermal battery with a gas boiler: 4 MW_th of
     electric heat, 24 MWh_th stored, 3 MW_th in and 1 MW_th out, 99% in,
     95% out, 0.05% per hour standing loss. Synthetic, not a product.

Dispatch minimizes energy cost only. Each emissions figure is the exact range
over all dispatches within 1e-7 of minimum cost. Gas price is $5/MMBtu
(synthetic, swept in --gas). Gas CO2e uses Cambium Table 5 power-plant fuel
factors at AR6 GWP100 (1, 29.8, 273).

Run from the repository root after fetch_cambium.py:
    python3 projects/industrial-heat/marginal/cambium_test.py --cache DIR
"""
import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import MID, REGIONS, YEARS, load  # noqa: E402
from storage import Plant, Model, check, dispatch, replace  # noqa: E402

MMBTU = 0.29307107  # MWh per MMBtu
RATES = ("srmer_co2e", "lrmer_co2e", "aer_load_co2e")


def gas_ef(year):
    """kg CO2e per MWh of gas fuel, Cambium Table 5, power-plant values."""
    ch4_pre = 571.6 + (400.2 - 571.6) * min(max(year - 2022, 0), 8) / 8
    per_mmbtu = (53.06 + 1.00e-3 * 29.8 + 0.10e-3 * 273     # combustion
                 + 6.27 + ch4_pre * 1e-3 * 29.8 + 0.02e-3 * 273)  # upstream
    return per_mmbtu / MMBTU


def plants(year, gas_usd_mmbtu):
    gas = dict(gas=True, gas_eff=0.90, gas_price=gas_usd_mmbtu / MMBTU,
               gas_ef=gas_ef(year))
    hp = Plant(cop=2.5, import_cap=2.0 / 2.5, store=12.0)
    boiler = Plant(cop=0.99, import_cap=4.0 / 0.99, store=24.0, charge=3.0,
                   eta_c=0.99, eta_d=0.95, retention=0.9995, **gas)
    return {"E": hp, "H": replace(hp, **gas), "B": boiler}


def gas_only(year, gas_usd_mmbtu, hours=8760):
    fuel = hours / 0.90
    return fuel * gas_usd_mmbtu / MMBTU, fuel * gas_ef(year)


def run_case(plant, price, rates):
    out = dispatch(plant, price, rates)
    x, bl = out["x"], out["model"].blocks
    row = dict(cost=out["cost"], gap=out["gap"],
               elec_heat=float(out["model"].cop @ x[bl["e"]]),
               gas_heat=float(plant.gas_eff * x[bl["g"]].sum()),
               cycled=float(x[bl["d"]].sum()))
    for k, (lo, hi) in out["ranges"].items():
        row[k + "_lo"], row[k + "_hi"] = lo, hi
    return row, out


def budget_min(plant, price, rate, budget):
    """Lowest emissions with storage at a cost no higher than budget."""
    m = Model(plant, len(price))
    cv, ev = m.cost_vector(price), m.emission_vector(rate)
    x, cert = m.solve(ev, A_ub=cv[None, :], b_ub=[budget])
    check(cert, abs(cert["primal"]))
    return float(ev @ x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--gas", type=float, default=5.0, help="$/MMBtu")
    ap.add_argument("--out", default=str(Path(__file__).with_name(
        "cambium_results.csv")))
    ap.add_argument("--regions", nargs="*", default=list(REGIONS))
    ap.add_argument("--years", nargs="*", type=int, default=list(YEARS))
    ap.add_argument("--scenario", default=MID)
    ap.add_argument("--rates", nargs="*", default=list(RATES))
    ap.add_argument("--plants", nargs="*", default=["E", "H", "B"])
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for region in a.regions:
        for year in a.years:
            price = np.array(load(a.cache, region, year, "energy_cost_enduse",
                                  a.scenario))
            rates = {k: np.array(load(a.cache, region, year, k, a.scenario))
                     for k in a.rates}
            gcost, gem = gas_only(year, a.gas)
            base = dict(region=region, year=year, scenario=a.scenario,
                        gas_usd_mmbtu=a.gas,
                        corr_price_srmer=float(np.corrcoef(
                            price, rates["srmer_co2e"])[0, 1]),
                        mean_price=float(price.mean()),
                        zero_price_hours=int((price == 0).sum()),
                        gas_only_cost=gcost, gas_only_co2e=gem)
            for name, plant in plants(year, a.gas).items():
                if name not in a.plants:
                    continue
                for store in (False, True):
                    p = plant if store else replace(plant, store=0.0)
                    row, _ = run_case(p, price, rates)
                    row.update(base, plant=name, storage=int(store))
                    if store and name == "E":
                        nostore = rows[-1]
                        for k in ("srmer_co2e", "lrmer_co2e"):
                            if k not in rates:
                                continue
                            row[k + "_budget_min"] = budget_min(
                                p, price, rates[k], nostore["cost"])
                    rows.append(row)
            print(f"{region} {year} done, {time.time() - t0:.0f}s",
                  flush=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.9g}" if isinstance(v, float) else v)
                        for k, v in r.items()})
    print(f"wrote {len(rows)} rows to {a.out}")


if __name__ == "__main__":
    main()
