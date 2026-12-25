<!-- DRAFT, 25 December 2026. Not posted. Target: https://github.com/junzis/openap/issues/73. ALREADY REPORTED as issue 73 (klemmeri, 14 December 2026, open). Do NOT open a new issue. If anything, post the text below as a comment there. -->

# Comment for issue 73: a tested patch for the optical-depth scaling

Confirming this report on 2.6.2, with a patch along the lines discussed above: optional `tau`/`tau_c` in `rf_longwave`, the two-argument call stays the opaque limit, `rf_net` passes both through (sphere coefficients, r_eff = 16 um, as in the shortwave term). For OLR 240 W/m2, 220 K, night: net forcing 108 W/m2 at every optical depth now; 0, 9.4 and 33 W/m2 at tau = 0, 0.1 and 0.4 with the patch. One existing test that rebuilds the old sum needs updating; the suite then gives 199 passed, 2 failed and 1 skipped, the same as without the patch (both failures are in `test_optional_plotting.py`). The coefficients were compared with the pycontrails implementation of Schumann et al. (2012), not with the paper itself.

## Reproducer

```python
from openap import contrail
for tau in (0.0, 0.1, 0.4):
    print(tau, float(contrail.rf_net(120, tau, 0.0, 240.0, 220.0)))   # night, OLR 240 W/m2, 220 K
```

**Expected:** 0 at tau = 0, increasing with tau.

**Actual:** 108.4 W/m2 for tau = 0, 0.1 and 0.4.

## Proposed fix

Patch:

```diff
diff --git a/openap/contrail.py b/openap/contrail.py
index f755b2f..6740897 100644
--- a/openap/contrail.py
+++ b/openap/contrail.py
@@ -332,7 +332,7 @@ def rf_shortwave(zenith, tau, tau_c):
     return np.where(zenith > 90, 0, rf)
 
 
-def rf_longwave(olr, temperature):
+def rf_longwave(olr, temperature, tau=None, tau_c=0):
     """Calculate longwave radiative forcing from contrails.
 
     Computes the longwave (thermal infrared) radiative forcing based on
@@ -343,6 +343,9 @@ def rf_longwave(olr, temperature):
         olr: Outgoing longwave radiation at top of atmosphere (W/m²).
             Can be obtained from satellite data or reanalysis.
         temperature: Contrail/ambient temperature (K).
+        tau: Contrail optical depth (dimensionless). If None, the forcing of
+            an opaque contrail (emissivity of 1) is returned.
+        tau_c: Background cirrus optical depth (dimensionless).
 
     Returns:
         Longwave radiative forcing (W/m²). Positive values indicate
@@ -351,7 +354,18 @@ def rf_longwave(olr, temperature):
     kt = 1.935  # Temperature sensitivity parameter
     T0 = 152  # Reference temperature (K)
 
-    return np.maximum(olr - kt * (temperature - T0), 0)
+    rf_opaque = np.maximum(olr - kt * (temperature - T0), 0)
+    if tau is None:
+        return rf_opaque
+
+    # Schumann et al. (2012), Eqs. (2)-(4), same habit as rf_shortwave
+    delta_tau = 0.941
+    delta_lr = 0.211
+    delta_lc = 0.160
+    reff = 16  # Effective particle radius (um), as in rf_shortwave
+    Flw = 1 - np.exp(-delta_lr * reff)
+    emissivity = 1 - np.exp(-delta_tau * Flw * tau)
+    return rf_opaque * emissivity * np.exp(-delta_lc * tau_c)
 
 
 def rf_net(zenith, tau, tau_c, olr, temperature):
@@ -371,7 +385,7 @@ def rf_net(zenith, tau, tau_c, olr, temperature):
         Net radiative forcing (W/m²). Positive = warming, negative = cooling.
     """
     sw = rf_shortwave(zenith, tau, tau_c)
-    lw = rf_longwave(olr, temperature)
+    lw = rf_longwave(olr, temperature, tau, tau_c)
     return sw + lw
 
 
diff --git a/tests/test_contrail.py b/tests/test_contrail.py
index e5f0925..db06399 100644
--- a/tests/test_contrail.py
+++ b/tests/test_contrail.py
@@ -295,7 +295,7 @@ class TestContrailRadiativeForcing:
 
         rf_total = contrail.rf_net(zenith, tau, tau_c, olr, temperature)
         rf_sw = contrail.rf_shortwave(zenith, tau, tau_c)
-        rf_lw = contrail.rf_longwave(olr, temperature)
+        rf_lw = contrail.rf_longwave(olr, temperature, tau, tau_c)
 
         # Net should equal SW + LW
         assert rf_total == pytest.approx(rf_sw + rf_lw, rel=RTOL)
```

## Environment

Linux, Python 3.13.18, openap 2.6.2 (commit a19a1cd), numpy 2.5.5.

*This analysis was AI-assisted. It was re-run independently in a second AI session, from a fresh clone and virtual environment. No domain expert has reviewed it.*
