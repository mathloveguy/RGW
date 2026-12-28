"""Read the 25 C, 80% RH target and compare measured paired loads in mmol/g."""
import csv
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
with (root / "../target/spec.csv").open() as f:
    ref = next(r for r in csv.DictReader(f)
               if float(r["T_C"]) == 25 and float(r["a"]) == .8)
carbon = float(ref["carbon_mol_kg"])
water = float(ref["water_mol_kg"])

# See README.md for measurement bases. TriH water is measured on desorption.
cases = [
    ("Song TEPA50 Fig2+4", 25, 70, 3.9, 15.3),
    ("Song PEI30 Fig5", 25, 70, .94, 41.7),
    ("Song PEI30 glycerin Fig5", 25, 70, .56, 26),
    ("Huang TriH S3 50 sccm", 20, 80, 6.4, 12.7),
    ("Huang TriH S5 50 sccm", 20, 80, 6.4, 13.3),
    ("Huang TriH S5 100 sccm", 20, 80, 8.3, 17.6),
    ("Huang TriH S5 200 sccm", 20, 80, 8.9, 22.7),
]
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(("test", "Celsius", "RH_pct", "CO2_mmol_g", "H2O_mmol_g",
                 "mol_CO2_per_mol_water", "target_ratio_multiple",
                 "active_min_for_CO2", "active_max_for_water"))
for name, t, h, c, w in cases:
    writer.writerow((name, t, h, c, w, *[round(v, 4) for v in
                         (c/w, (carbon/water)/(c/w), carbon/c, water/w)]))
