<!-- Unsent draft. Target: github.com/eurocontrol-asu/PyNeats/issues (no template). Post only after PYC-01.md has been reported to pycontrails, and link to it. Search for duplicates first. -->

# `dev`: nvPM number is about 2 times too high for unmixed engines without measured nvPM (upstream issue in pycontrails)

**Description**

Since the move to pycontrails 0.65, engines without nvPM data in the ICAO databank get nvPM from smoke numbers (SCOPE11). pycontrails passes the engine bypass ratio to SCOPE11 for every engine. That term describes bypass air in the sampled exhaust, so it applies only to mixed-flow engines (databank type `MTF`). An EASA report on SCOPE11 ([D6, section 4.3](https://www.easa.europa.eu/en/downloads/140470/en)) says: "This parameter is set to 0 for unmixed exhaust samples." For engines of type `TF`, soot is therefore overestimated.

The fix belongs in pycontrails (link to the issue there). This note is to tell you that it reaches PyNEATS `dev` in the default configuration. `main` uses pycontrails 0.60.2 and is not affected.

**Reproducer** (no BADA or weather data)

```python
import dataclasses
import numpy as np, pandas as pd
from pycontrails import Flight
import pyneats.steps.emissions.pycontrails_emissions as pe

pe.FlightWithEmissions.from_flight = classmethod(lambda cls, f: f)  # skip the column check

def ei_n(uid, bypass=None):
    model = pe.PyContrailsEmissionModel()
    if bypass is not None:
        edb = dict(model._impl.edb_engine_gaseous)
        edb[uid] = dataclasses.replace(edb[uid], bypass_ratio=bypass)
        model._impl.edb_engine_gaseous = edb
    df = pd.DataFrame({
        "longitude": np.linspace(0, 1, 10), "latitude": 50.0, "altitude": 10900.0,
        "time": pd.date_range("2025-07-09", periods=10, freq="1min"), "fuel_flow": 3.1,
        "true_airspeed": 238.0, "air_temperature": 218.0, "specific_humidity": 5e-5})
    out = model.run(Flight(df, engine_uid=uid, n_engine=2, aircraft_type="A333", flight_id="x"))
    return out["nvpm_ei_n"].mean(), out.attrs["nvpm_data_source"]

print(ei_n("4PW067"))                # default engine of A332 and A333, databank type TF
print(ei_n("4PW067", bypass=0.0))    # core exhaust only
```

Actual: 8.63e14 per kg of fuel, against 4.05e14 with no bypass air. Expected: for a `TF` engine the result does not depend on the bypass ratio.

**Which defaults are affected.** 25 of the 118 types in `MRR_conservative_mapping.csv` get such an engine: A30B, A318, A332, A333, A346, A388, A3ST, B463, B733, B734, B735, B736, B739, B748, B763, B764, B772, B773, BCS1, BCS3, CL60, E190, E195, MD11, RJ85. Their nvPM number is 2.0 to 2.8 times the value without the bypass term. It may explain part of the +46.8% in contrail CO2e that the changelog reports for the pycontrails upgrade. We cannot say how much.

**How good is the fix?** We compared the smoke-number route with measured databank values for 134 `TF` engines that have both, in the PyNEATS emissions step (MEEM2, 30% of take-off fuel flow, lean-burn engines excluded):

| Engines | Current / measured | Without bypass term / measured |
|---|---|---|
| All 134, median | 2.73 | 1.02 |
| All 134, typical error factor (RMS of the logarithm) | 3.0 | 1.9 |
| CF34-10E2A1 | 1.17 | 0.58 |

The CF34-10E2A1 is the closest measured relative of the default engine of E190, E195 and CL60 (`10GE130`). **For these three types the fix probably makes the result less accurate.**

**What it would mean for PyNEATS**

1. Take a pycontrails version with the fix when there is one.
2. Eight cases in `tests/test_emissions_nan_nvpm.py` then fail, because the four engines without a bypass ratio (`5PW076`, `8PW086`, `8PW087`, `8PW088`) are type `TF` and get a finite value. The constant fallback would no longer be used for them.

Question: would you prefer a temporary workaround in `PyContrailsEmissionModel`, or to wait for pycontrails?

**Environment:** `dev` at 681829f3, pycontrails 0.65.0, Python 3.12.3, numpy 2.5.5, Ubuntu 24.04.

This analysis was AI-assisted. A second AI session re-ran the reproducer and the fix independently in a fresh environment. No domain expert has reviewed it.
