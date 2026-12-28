"""Pressure-resolved withdrawal from moisture-swing media. See README.md."""
import csv
from itertools import combinations
from math import exp, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = 298.15
PS = 100*10**(5.40221-1838.675/(T-31.737))  # NIST water, kPa
K = 8.314462618*T/(.0440095*3600)           # kWh per t CO2
PRICE, TARGET = .03, 1.13
MW = 18.01528/44.0095


def interpolate(curve, x):
    for (a, u), (b, v) in zip(curve, curve[1:]):
        if a <= x <= b:
            return u+(v-u)*(x-a)/(b-a)
    raise ValueError("Outside measured interval")


def evaluate(curve, rich, activity, outlets):
    # Withdrawal with no air, no retained gas or leaks. Curve in kPa and mol/kg
    # or fractional saturation, depending on the material.
    start = rich
    work = vapor = dry = 0.
    for p in outlets:
        end = curve[p]
        dq = start-end
        assert dq > 0
        r = activity*PS/p
        dry += dq*K*log(100/p)
        work += dq*K*(log(100/p)+r*log(1/activity))
        vapor += dq*r
        start = end
    delivered = rich-start
    return (work/delivered, dry/delivered, vapor*MW/delivered,
            delivered, delivered/rich, 100*delivered/(delivered+vapor))


def screen(name, rich, curve, activity, cut, unit):
    options = sorted((p for p in curve if p > cut and curve[p] < rich), reverse=True)
    for n in sorted({0, min(1, len(options)), len(options)}):
        # Always end at the same residual loading for this cut.
        scores = [(evaluate(curve, rich, activity, s+(cut,)), s+(cut,))
                  for s in combinations(options, n)]
        (kwh, dry, steam, q, fraction, wet), ports = min(scores)
        yield [name, unit, n+1, " ".join(f"{p:g}" for p in ports),
               *(round(v, 5) for v in (rich, q, fraction, wet, steam, dry, kwh, kwh*PRICE))]


def run():
    with (HERE/"fiban.csv").open() as f:
        table = list(csv.DictReader(f))
    dry, wet = [], {}
    for r in table:
        if r["temperature_C"] != "25":
            continue
        ppm, q = float(r["CO2_ppm"]), float(r["CO2_mol_kg"])
        if r["nominal_RH_pct"] == "15":
            dry.append((ppm, q))
        else:
            wet[ppm/10000] = q  # Normalize all ppm measurements to 100 kPa.
    rich = interpolate(dry, 420)
    # Tao Wang, ECS 2011, Fig. 2. Approximate plotted wet desorption points.
    iem = {.08: .41, .35: .67, .88: .80, 1.40: .87, 2.02: .91, 2.86: .93, 4.38: .96}
    # Wang et al., ACS 2025, Fig. 3b, chart readings except the reported 1% value.
    ira_rich = interpolate([(400, 1.88), (1000, 2.04)], 420)
    ira = {.01: .61, .02: .70, .04: 1.00, .1: 1.52, 1.: 2.17}
    rows = []
    for key, q, data, a, cuts, unit in (
        ("Fiban_A1", rich, wet, .80, (5.7527, .1119), "mol/kg"),
        ("IRA900C", ira_rich, ira, .83, (.10,), "mol/kg"),
        ("IEM", 1., iem, 1., (4.38, .35), "fraction_of_saturation"),
    ):
        for cut in cuts:
            rows.extend(screen(key, q, data, a, cut, unit))
    with (HERE/"withdrawal.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["material", "loading_unit", "ports", "CO2_kPa_descending",
                      "rich", "released", "released_over_rich", "wet_CO2_pct",
                      "overhead_H2O_t_t", "selective_kWh_t", "wet_kWh_t", "wet_USD_t"])
        out.writerows(rows)
    print("Water saturation kPa, dry compressor threshold kPa", PS, 100*exp(-TARGET/PRICE/K))
    print("Fiban maximum observed wet pressure, kPa", max(wet))
    print("Water/CO2 minimum molar ratio for 0.042 to 5.7527 kPa",
          log(max(wet)/.042)/log(.80/.15))
    print("Ideal outlet ppm at 74.5% single-pass recovery", 420*.255/(1-.000420*.745))


if __name__ == "__main__":
    run()
