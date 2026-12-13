"""Print the Markdown tables of README.md from the saved result files.

Run from the repository root: python3 projects/industrial-heat/marginal/summarize.py
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = ("srmer_co2e", "lrmer_co2e", "aer_load_co2e")
NAME = dict(zip(KEYS, ("SRMER", "LRMER", "AER")))


def read(name):
    data = defaultdict(dict)
    with (HERE / name).open() as f:
        for r in csv.DictReader(f):
            data[(r["region"], int(r["year"]), r["plant"])][int(r["storage"])] = r
    return data


def mid(r, k):
    return (float(r[k + "_lo"]) + float(r[k + "_hi"])) / 2


def change(v, k):
    """% change from storage as (low, high) over cost-tied dispatches."""
    off, on = v[0], v[1]
    base = mid(off, k)
    return ((float(on[k + "_lo"]) - float(off[k + "_hi"])) / base * 100,
            (float(on[k + "_hi"]) - float(off[k + "_lo"])) / base * 100)


def sign(lo, hi):
    return "up" if lo > 0 else "down" if hi < 0 else "tie"


def heat_pump_table(main, sens):
    be = {(r["region"], int(r["year"])): r for r in sens}
    print("| Region | 2025 SRMER | 2025 LRMER | 2025 AER | 2030 SRMER | 2035 SRMER "
          "| Cost saved, 2025 | Break-even $/t, 2025 SRMER / LRMER |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    width = 0.0
    for reg in dict.fromkeys(k[0] for k in main):
        cells = []
        for y, k in ((2025, KEYS[0]), (2025, KEYS[1]), (2025, KEYS[2]),
                     (2030, KEYS[0]), (2035, KEYS[0])):
            lo, hi = change(main[(reg, y, "E")], k)
            width = max(width, hi - lo)
            cells.append(f"{(lo + hi) / 2:+.1f}%" + ("" if sign(lo, hi) != "tie" else " (tie)"))
        v = main[(reg, 2025, "E")]
        saved = (1 - float(v[1]["cost"]) / float(v[0]["cost"])) * 100
        b = be[(reg, 2025)]
        cost = [float(b[f"breakeven {k} $/t"]) for k in KEYS[:2]]
        cells += [f"{saved:.1f}%", " / ".join("0" if c == 0 else f"≤{c:.0f}" for c in cost)]
        print(f"| {reg} | " + " | ".join(cells) + " |")
    return width


def sign_table(files):
    print("| Plant | Gas $/MMBtu | Year | SRMER up / down | LRMER up / down "
          "| Worse than gas only with storage, SRMER / LRMER |")
    print("|---|---:|---:|---:|---:|---:|")
    for i, name in enumerate(files):
        data = read(name)
        years = sorted({k[1] for k in data})
        for plant in ("E", "H", "B") if i == 0 else ("H", "B"):
            for y in years:
                cells = []
                for k in KEYS[:2]:
                    s = [sign(*change(v, k)) for (r, yy, p), v in data.items()
                         if yy == y and p == plant]
                    cells.append(f"{s.count('up')} / {s.count('down')}"
                                 + (f" ({s.count('tie')} tie)" if 'tie' in s else ""))
                if plant == "E":
                    cells.append("–")
                else:
                    w = [sum(mid(v[1], k) > float(v[1]["gas_only_co2e"])
                             for (r, yy, p), v in data.items()
                             if yy == y and p == plant) for k in KEYS[:2]]
                    cells.append(f"{w[0]} / {w[1]}")
                gas = next(v[0]["gas_usd_mmbtu"] for v in data.values())
                gas = "–" if plant == "E" else f"{float(gas):g}"
                print(f"| {plant} | {gas} | {y} | " + " | ".join(cells) + " |")


def variant_table(sens):
    names = [c[:-len(" srmer_co2e lo%")] for c in sens[0] if c.endswith(" srmer_co2e lo%")]
    print("| Storage variant, heat pump | 2025 regions up, SRMER / LRMER | 2035 regions up, SRMER / LRMER |")
    print("|---|---:|---:|")
    for n in names:
        cells = []
        for y in ("2025", "2035"):
            up = [sum(float(r[f"{n} {k} lo%"]) > 0 for r in sens if r["year"] == y)
                  for k in KEYS[:2]]
            cells.append(f"{up[0]} / {up[1]}")
        print(f"| {n} | " + " | ".join(cells) + " |")
    always = None
    for n in names:
        up = {r["region"] for r in sens if r["year"] == "2025"
              and float(r[f"{n} srmer_co2e lo%"]) > 0}
        always = up if always is None else always & up
    print(f"\nSRMER rises in 2025 under every variant in: {', '.join(sorted(always))}.")


def main():
    main_rows = read("cambium_results.csv")
    with (HERE / "sensitivity_results.csv").open() as f:
        sens = list(csv.DictReader(f))
    width = heat_pump_table(main_rows, sens)
    print(f"\nWidest range over cost-tied dispatches in this table: {width:.2f} points.\n")
    sign_table(["cambium_results.csv", "gas3_2025.csv", "gas8_2025.csv",
                "gas8_2030_2035.csv"])
    print()
    variant_table(sens)


if __name__ == "__main__":
    main()
