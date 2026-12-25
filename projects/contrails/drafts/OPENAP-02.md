<!-- DRAFT, 25 December 2026. Not posted. Target: https://github.com/junzis/openap-top/issues. Repository has AGENTS.md (development guidance), no rule on AI-assisted reports. No duplicate found. -->

# Climate objectives apply per-kg-N NOx metrics to NOx mass given as NO2 (factor 3.28)

`obj_climate` (`opentop/_objectives.py`) adds `c_nox * nox`. The coefficients equal Table 5 of Lee et al. (2021), https://doi.org/10.1016/j.atmosenv.2020.117834 (619, 205, 114, -222, -69, 13). `openap.Emission.nox` returns NOx as NO2, the ICAO databank convention ("calculated as if the nitric oxide were in the form of nitrogen dioxide").

Table 5 does not print the unit on the NOx row, but the paper fixes it: its 2018 NOx CO2-equivalents divided by the metrics give 1.43 Tg of NOx (887/619, 293/205, 163/114). With about 327 Tg of fuel (1034 Tg CO2 / 3.16) this is 4.4 g/kg if it were NO2, against the 15.14 g/kg in the paper's Table 1; as nitrogen it is 14.4 g NO2/kg. The paper's NOx sensitivities are also given per Tg(N). So the NOx term is 46.0/14.0 = 3.28 times too large.

Effect, A320 cruise Amsterdam-Madrid (`Cruise`, `m0=0.85`), released -> corrected: `gwp20` FL372, M0.770, 4628 kg -> FL380, M0.778, 4586 kg; `gwp100` FL386, 4565 kg -> FL396, 4546 kg; `gtp20` FL150-274, 10271 kg -> FL401-408, 4571 kg (all solves report success).

## Reproducer

```python
from opentop._objectives import obj_climate

one_g_nox = lambda x, u, **kw: (0.0, 0.0, 0.0, 0.0, 1.0)   # (co2, h2o, sox, soot, nox) in g/s
print(obj_climate(None, None, 1.0, metric="gwp100", calc_emission=one_g_nox))   # g CO2-eq per g NOx (as NO2)
```

**Expected:** about `34.7` (114 x 14.007/46.0055).

**Actual:** `114.0`.

## Proposed fix

Convert NOx to mass of N before applying the coefficients. With the change the full test suite gives 523 passed, 58 skipped.

```diff
diff --git a/opentop/_objectives.py b/opentop/_objectives.py
index 8ebcd35..e9cfa89 100644
--- a/opentop/_objectives.py
+++ b/opentop/_objectives.py
@@ -125,6 +125,8 @@ def obj_ci(
 # Grewe & Stenke (2008) and Grewe et al. (2014) for the source derivations.
 # These coefficients are for *cruise-phase* emissions.
 # Tuple layout: (h2o, nox, sox, soot). CO2 coefficient is always 1.
+# The NOx values are those of Lee et al. (2021), Table 5, and are per mass of
+# nitrogen (N). OpenAP gives NOx as mass of NO2; see _NO2_TO_N.
 _CLIMATE_COEFF: dict[str, tuple] = {
     "gwp20": (0.22, 619, -832, 4288),
     "gwp50": (0.1, 205, -392, 2018),
@@ -134,6 +136,9 @@ _CLIMATE_COEFF: dict[str, tuple] = {
     "gtp100": (0.008, 13, -31, 161),
 }
 
+# Mass of N per mass of NO2
+_NO2_TO_N = 14.007 / 46.0055
+
 
 def obj_climate(
     x: Symbolic,
@@ -159,7 +164,7 @@ def obj_climate(
     emit_kwargs = {k: v for k, v in kwargs.items() if k in ("symbolic",)}
     co2, h2o, sox, soot, nox = calc_emission(x, u, **emit_kwargs)
     c_h2o, c_nox, c_sox, c_soot = _CLIMATE_COEFF[metric]
-    cost = co2 + c_h2o * h2o + c_nox * nox + c_sox * sox + c_soot * soot
+    cost = co2 + c_h2o * h2o + c_nox * _NO2_TO_N * nox + c_sox * sox + c_soot * soot
     return cost * dt  # type: ignore[return-value]  # arithmetic on Symbolic yields MX at NLP time
```

## Environment

Linux, Python 3.13.18, opentop 2.11 (commit b1d306c), openap 2.6.2, casadi 3.8.2.

*This analysis was AI-assisted. It was re-run independently in a second AI session, from a fresh clone and virtual environment. No domain expert has reviewed it.*
