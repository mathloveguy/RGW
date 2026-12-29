"""Units and public reference values for the ordinary-air resource screens."""
import csv
from pathlib import Path
from math import log

HERE = Path(__file__).resolve().parent
MC = 0.0440095      # kg per mol CO2
MW = 0.01801528     # kg per mol water
T = 298.15          # K
R = 8.314462618
K = R * T / (3600 * MC)       # kWh/t per unit of ln fugacity ratio
P_ATM = 101325.
G = 61.99102695     # kWh/t CO2, pure fluid, 1 atm to 15 MPa at 25 C
B = 5.
TARIFFS = (58.5, 85.10, 127.59693)  # USD/MWh electricity
X = 420.e-6
CAPTURE = .745
FINANCE = .075      # deliberately favorable marginal annualization

def mix(x):
    return x * log(x) + (1 - x) * log(1 - x) if 0 < x < 1 else 0.

def gas(x=X, r=CAPTURE):
    """Reversible dry separation reference. Pure gas at 1 atm."""
    feed = 1 / (x * r)
    reject_x = (1 / r - 1) / (feed - 1)
    return K * ((feed - 1) * mix(reject_x) - feed * mix(x))

def write(name, rows):
    rows = list(rows)
    with (HERE / name).open('w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: (format(v, '.10g') if isinstance(v, float) else v)
                        for k, v in row.items()})
