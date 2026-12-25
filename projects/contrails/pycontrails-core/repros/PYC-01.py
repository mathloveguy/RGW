"""PYC-01: SCOPE11 dilutes the exhaust of unmixed turbofans with bypass air that is not there.

Uses only the ICAO databank tables shipped in the package. For every engine with BOTH smoke numbers
and measured nvPM, run ``Emissions`` twice at one cruise point: (a) as released, which uses the
measured nvPM profile, and (b) with the measured profile hidden, which forces the SCOPE11 fallback.
Exit 1 if the fallback is biased high by more than a factor of 2.5 in mass for separate-flow ("TF") engines.
"""

import csv
import pathlib
import sys
import warnings

import numpy as np

from pycontrails import Flight
from pycontrails.models.emissions import Emissions
from pycontrails.models.emissions import emissions as em

warnings.filterwarnings("ignore")

path = pathlib.Path(em.__file__).parent / "static" / "edb-gaseous-v32-engines.csv"
with path.open() as f:
    table = {row["UID No"]: row for row in csv.DictReader(f)}

model = Emissions()
measured = dict(model.edb_engine_nvpm)


def cruise(uid: str, with_measured: bool) -> tuple[float, float, str]:
    model.edb_engine_nvpm = measured if with_measured else {}
    n = 3
    fl = Flight(
        longitude=np.linspace(0, 0.4, n),
        latitude=np.full(n, 50.0),
        altitude=np.full(n, 10700.0),
        time=np.datetime64("2024-01-01T00:00", "ns") + np.arange(n) * np.timedelta64(1, "m"),
        engine_uid=uid,
        n_engine=2,
        aircraft_type="A320",
    )
    fl["air_temperature"] = np.full(n, 220.0)
    fl["specific_humidity"] = np.full(n, 5e-5)
    fl["true_airspeed"] = np.full(n, 235.0)
    # Cruise fuel flow of about 30% of the sea-level rated value
    fl["fuel_flow"] = np.full(n, 2 * 0.30 * model.edb_engine_gaseous[uid].ff_100)
    out = model.eval(fl)
    return out["nvpm_ei_m"][0], out["nvpm_ei_n"][0], out.attrs["nvpm_data_source"]


medians = {}
for kind in ("TF", "MTF"):
    rows = []
    for uid in measured:
        eng = model.edb_engine_gaseous.get(uid)
        if eng is None or not eng.has_finite_smoke_numbers or eng.data_superseded:
            continue
        if table[uid]["Eng Type"] != kind or "TAPS" in str(eng.combustor):
            continue  # lean-burn engines have smoke numbers near zero
        m0, n0, s0 = cruise(uid, True)
        m1, n1, s1 = cruise(uid, False)
        assert "SCOPE11" in s1 and "SCOPE11" not in s0, (s0, s1)
        rows.append((m1 / m0, n1 / n0, eng.bypass_ratio))
    mass, number, bpr = np.median(np.array(rows), axis=0)
    medians[kind] = mass
    print(
        f"{kind:>3}: {len(rows):3d} engines, median bypass ratio {bpr:4.1f}; "
        f"SCOPE11 / measured at cruise, median: mass {mass:5.2f}, number {number:5.2f}"
    )

if medians["TF"] > 2.5:
    print("DEFECT PRESENT: the fallback is biased high for unmixed (TF) engines only")
    sys.exit(1)
print("OK")
