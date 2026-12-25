"""NEATS-03: on `dev`, soot from unmixed engines is diluted with bypass air.

pyNEATS `dev` takes nvPM from smoke numbers (pycontrails SCOPE11) for engines
without measured nvPM. In an engine with separate exhaust flows (EDB type "TF")
the smoke probe sees core gas only, so the estimate must not depend on the
bypass ratio. This is defect PYC-01 of the pycontrails audit, seen from pyNEATS.

Test: run the pyNEATS emissions step for the default A330 engine (4PW067, TF)
with its real bypass ratio and with zero. The two results must agree.
A mixed-flow engine (2CM015, MTF) is shown for comparison; it may differ.

Exit 1 with the defect, 0 after the patch (which is applied to pycontrails).
On `main` (pycontrails 0.60.2) this path is not used and the exit code is 0.
"""
from __future__ import annotations

import dataclasses
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

from pycontrails import Flight  # noqa: E402

import pyneats.steps.emissions.pycontrails_emissions as pe  # noqa: E402

# The test flight has no BADA columns: skip the column check
pe.FlightWithEmissions.from_flight = classmethod(lambda cls, f: f)


def run(uid: str, zero_bypass: bool) -> tuple[float, str]:
    model = pe.PyContrailsEmissionModel()
    if zero_bypass:
        edb = dict(model._impl.edb_engine_gaseous)
        edb[uid] = dataclasses.replace(edb[uid], bypass_ratio=0.0)
        model._impl.edb_engine_gaseous = edb
    n = 10
    data = pd.DataFrame(
        {
            "longitude": np.linspace(0.0, 1.0, n),
            "latitude": 50.0,
            "altitude": 10900.0,
            "time": pd.date_range("2025-07-09", periods=n, freq="1min"),
            "fuel_flow": 3.1 if uid == "4PW067" else 0.68,
            "true_airspeed": 238.0,
            "air_temperature": 218.0,
            "specific_humidity": 5e-5,
        }
    )
    out = model.run(Flight(data, engine_uid=uid, n_engine=2, aircraft_type="A333", flight_id="x"))
    return float(np.mean(out["nvpm_ei_n"])), out.attrs["nvpm_data_source"]


def main() -> int:
    bad = False
    for uid, typ in (("4PW067", "TF"), ("2CM015", "MTF")):
        a, src = run(uid, False)
        b, _ = run(uid, True)
        print(f"{uid} {typ:4s} {src}: {a:.2e} per kg fuel; with bypass ratio 0: {b:.2e}; ratio {a / b:.2f}")
        bad |= typ == "TF" and abs(a / b - 1) > 0.01
    print("DEFECT: core soot depends on the bypass ratio" if bad else "no defect")
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
