<!-- DRAFT, not posted. Target: github.com/contrailcirrus/pycontrails/issues, bug report template, label "bug". -->

# SCOPE11 fallback applies the bypass ratio to unmixed (TF) engines, so cruise nvPM number is about 2x too high

**Description**

When an engine has smoke numbers but no nvPM data, `Emissions` passes `edb_gaseous.bypass_ratio` to `mass_ei_scope11` and `number_ei_scope11` for every engine. In SCOPE11 the `(1 + bypass ratio)` term accounts for bypass air in the sampled exhaust. It applies only to mixed-flow turbofans. The EASA SAMPLE IV report on SCOPE11 ([D6, sections 4.3 and 5.1](https://www.easa.europa.eu/en/downloads/140470/en)) says of this term: "This parameter is set to 0 for unmixed exhaust samples."

The bundled EDB file has the information in its `Eng Type` column (`TF` = turbofan, `MTF` = mixed turbofan, as defined in the [EDB workbook](https://www.easa.europa.eu/en/downloads/131424/en)), but `load_edb_gaseous_database` does not read it. Both the T4/T2 and the MEEM2 workflows are affected.

**Details**

- Version: 0.67.1.dev20, commit 33e42429 (main on 25 December 2026)
- Module: models.emissions
- OS: Ubuntu 24.04, Python 3.12.3, numpy 2.5.5, xarray 2026.12.0, pandas 3.1.2
- Reporter:

**Steps to Reproduce**

```python
import numpy as np
from pycontrails.models.emissions import emissions, nvpm

gas = emissions.load_edb_gaseous_database()
measured = emissions.load_edb_nvpm_database()
afr = np.array([106.0, 83.0, 51.0, 45.0])

for uid, kind in [("01P11CM116", "TF"), ("01P10IA021", "MTF")]:
    g, m = gas[uid], measured[uid]
    sn = np.array([g.sn_7, g.sn_30, g.sn_85, g.sn_100])
    print(uid, g.engine_name, kind, "bypass ratio", g.bypass_ratio)
    print("  measured (EDB)       ", np.round([m.nvpm_ei_m_85 * 1e6, m.nvpm_ei_m_100 * 1e6], 1))
    for b in (g.bypass_ratio, 0.0):
        ei = nvpm.mass_ei_scope11(sn, afr, b) * 1e6
        print(f"  SCOPE11, bypass={b:4.2f} ", np.round(ei[2:], 1))
```

Actual output:

```
01P11CM116 CFM56-7B26E TF bypass ratio 5.1
  measured (EDB)        [49.2 72.3]
  SCOPE11, bypass=5.10  [391.  444.1]
  SCOPE11, bypass=0.00  [67.  75.9]
01P10IA021 V2527-A5 SelectOne™ Upgrade Package MTF bypass ratio 4.8
  measured (EDB)        [376.8 262. ]
  SCOPE11, bypass=4.80  [315.2 259.7]
  SCOPE11, bypass=0.00  [57.  47.2]
```

Expected: SCOPE11 is close to the measured nvPM mass (mg/kg at climb-out and take-off, loss-corrected) for both engine types. It is, if the bypass ratio is used for `MTF` and 0 for `TF`.

**Additional Notes**

Proposed fix: read `Eng Type` and pass a bypass ratio of 0 for `TF` engines. The low-level functions do not change. The unit tests pass (1365 passed, 220 skipped, as before).

<details><summary>Patch</summary>

```diff
diff --git a/pycontrails/models/emissions/emissions.py b/pycontrails/models/emissions/emissions.py
index 868d50bb..dfca1d24 100644
--- a/pycontrails/models/emissions/emissions.py
+++ b/pycontrails/models/emissions/emissions.py
@@ -590,7 +590,7 @@ class Emissions(Model):
         thrust_setting = np.array([0.07, 0.30, 0.85, 1.00])
 
         nvpm_ei_m_scope = nvpm.mass_ei_scope11(
-            sn=smoke_number, afr=afr, bypass_ratio=edb_gaseous.bypass_ratio
+            sn=smoke_number, afr=afr, bypass_ratio=edb_gaseous.exhaust_bypass_ratio
         )
 
         average_temp = 0.5 * (edb_gaseous.temp_min + edb_gaseous.temp_max)
@@ -604,7 +604,7 @@ class Emissions(Model):
             thrust_setting=thrust_setting,
             afr=afr,
             q_fuel=JetA.q_fuel,  # q_fuel not provided in edb_gaseous, but Jet A-1 were mainly used
-            bypass_ratio=edb_gaseous.bypass_ratio,
+            bypass_ratio=edb_gaseous.exhaust_bypass_ratio,
             pressure_ratio=edb_gaseous.pressure_ratio,
         )
 
@@ -758,7 +758,7 @@ class Emissions(Model):
         thrust_setting = np.array([0.07, 0.30, 0.85, 1.00])
 
         nvpm_ei_m_scope = nvpm.mass_ei_scope11(
-            sn=smoke_number, afr=afr, bypass_ratio=edb_gaseous.bypass_ratio
+            sn=smoke_number, afr=afr, bypass_ratio=edb_gaseous.exhaust_bypass_ratio
         )
 
         average_temp = 0.5 * (edb_gaseous.temp_min + edb_gaseous.temp_max)
@@ -772,7 +772,7 @@ class Emissions(Model):
             thrust_setting=thrust_setting,
             afr=afr,
             q_fuel=JetA.q_fuel,  # q_fuel not provided in edb_gaseous, but Jet A-1 were mainly used
-            bypass_ratio=edb_gaseous.bypass_ratio,
+            bypass_ratio=edb_gaseous.exhaust_bypass_ratio,
             pressure_ratio=edb_gaseous.pressure_ratio,
         )
 
@@ -1010,6 +1010,7 @@ def load_edb_gaseous_database() -> dict[str, gaseous.EDBGaseous]:
         "Combustor Description": "combustor",
         "Data Superseded": "data_superseded",
         "Superseded by UID No": "superseded_by_engine_uid",
+        "Eng Type": "engine_type",
         "B/P Ratio": "bypass_ratio",
         "Pressure Ratio": "pressure_ratio",
         "Rated Thrust (kN)": "rated_thrust",
diff --git a/pycontrails/models/emissions/gaseous.py b/pycontrails/models/emissions/gaseous.py
index 5556a041..7ab22f83 100644
--- a/pycontrails/models/emissions/gaseous.py
+++ b/pycontrails/models/emissions/gaseous.py
@@ -46,6 +46,8 @@ class EDBGaseous:
     -------------------------------------
     ENGINE CHARACTERISTICS:
     -------------------------------------
+    engine_type: str
+        "TF" for a turbofan with separate exhaust flows, "MTF" for a mixed-flow turbofan
     bypass_ratio: float
         engine bypass ratio
     pressure_ratio: float
@@ -115,6 +117,7 @@ class EDBGaseous:
     superseded_by_engine_uid: str
 
     # Engine characteristics
+    engine_type: str
     bypass_ratio: float
     pressure_ratio: float
     rated_thrust: float
@@ -151,6 +154,15 @@ class EDBGaseous:
     sn_100: float
     sn_max: float
 
+    @property
+    def exhaust_bypass_ratio(self) -> float:
+        """Bypass ratio of the exhaust gas in which the smoke number is measured.
+
+        The bypass air dilutes the sampled exhaust only in mixed-flow turbofans ("MTF").
+        In turbofans with separate exhaust flows ("TF"), the core exhaust is sampled.
+        """
+        return self.bypass_ratio if self.engine_type == "MTF" else 0.0
+
     @property
     def has_finite_smoke_numbers(self) -> bool:
         """Check whether smoke numbers are available at all four thrust settings."""
```

</details>

How general this is: for the engines in the bundled EDB with both smoke numbers of at least 3 and measured nvPM mass at climb-out or take-off (TAPS excluded), the median ratio of SCOPE11 to measurement is about 9.8 for `TF` with the bypass term and 1.1 without it. For `MTF` it is about 1.0 with the term.

Effect: 41 of the 236 default aircraft types take this path with a `TF` engine (for example B733, B734, B764, B772, A333). Their cruise nvPM number index is 2.0 to 2.5 times too high. In our CoCiP runs with GFS weather (synthetic flights of B734, B764, B772 and A333, three days), total energy forcing was about 1.5 times the value with the fix. Engines with nvPM data in the EDB are not affected, nor are versions before 0.60.3 in the default workflow.

One question: `test_scope11_nvpm_emissions_profile` uses the PW4168A (`7PW082`, also `TF`) with its bypass ratio and says that about 428 mg/kg at climb-out is consistent with Lobo et al. (2015). With the term set to 0 the value is about 73 mg/kg. I could not access that paper. Do you know which values the comment refers to? The patch leaves this test as it is.

A known limit: the fix does not improve every family. Cruise nvPM number relative to the value from measured EDB data, released and fixed: CF6-80C2 2.1 and 1.0; CFM56-5/-7 2.2-2.4 and 1.0; Trent 900/1000/7000/XWB 3.5-7.0 and 1.3-2.6; but CF34 0.8-1.3 and 0.3-0.6. For CF34 engines (E190, E195, CRJ1) the bypass term seems to hide a separate low bias in the fallback. Over the 134 `TF` engines with both data sets, the root-mean-square error factor falls from 3.3 to 2.0.

This analysis was AI-assisted. A second AI session independently re-ran the reproducer and the proposed fix in a fresh clone. No domain expert has reviewed it. I can open a pull request if you agree with the approach.
