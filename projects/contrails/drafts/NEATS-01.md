<!-- Unsent draft. Target: github.com/eurocontrol-asu/PyNeats/issues (no template). This is a question, not a bug report. -->

# Question: source of `RF_BACKWARD_FACTOR`, and which non-CO2 scaling the 2025 results use

Thank you for documenting the non-CO2 scaling in section 3.6 of the MRV specification. We checked it against the papers and have three questions. We are not reporting a bug.

**1. What is the source of 0.508 (O3), 0.492 (CH4, PMO) and 0.520 (H2O)?**

We understand the purpose. aCCF V1.0A gives a P-ATR20 in an older temperature response, and the Dahlmann et al. (2025) factors use a newer one, so the older one has to be removed first. Our checks support the size:

- P-ATR20 of CO2 in Matthes et al. (2023, gmd-2023-92, Table 1) is 0.43 of the value that the 2025 factors give.
- The contrail constant of Yin et al. (2023), 0.0151 K/(W m-2), is 0.47 to 0.49 of the 2025 one.
- In reply AC2 to that preprint, the authors say that AirClim and the aCCFs used identical Green functions, so the V1.0A factors do not contain this conversion.

But the specification cites Yin et al. and Dietmüller et al. for the values, and we do not find them there. Could you add a reference, or one sentence on how they were derived? For example: "ratio of the RF to ATR20 conversion in AirClim V2.0 to the one in Dahlmann et al. (2025)".

Without this, a reader may think the default is a mistake. `ATR_20_O3 / 11` equals V1.0A as printed in Annex A of Matthes et al., while the result used is 1.97 times that:

```python
from pyneats.core.physics import (
    ACCF_V10A_SCALE, NON_CO2_FACTOR_ACCF_VERSION_METHOD_C as F)

for sp, published in {"O3": 0.179 / 1.97, "CH4": 0.058 / 2.03, "H2O": 0.641 / 1.92}.items():
    print(sp, round(F[sp], 6), round(1 / ACCF_V10A_SCALE[sp], 6), round(published, 6))
# used in pyNEATS, 1/scale, and Annex A of Matthes et al. relative to the same regression
```

**2. Which scaling was used for reported results of the 2025 monitoring year?**

From the tags we read that v0.4.0 to v1.0.1 all use what is now called `"accf_version"`, with the H2O scale changed from 1 to 3 in v1.0.1. Is that also what NEATS used for the 2025 reports?

**3. When is `"scaling_to_baseline_2026"` expected to become final and the default?**

We saw that its values are marked provisional and not for results. We ask because the choice matters for the net NOx effect. On the five golden flights (Method C, H = 100, O3 + CH4 + PMO, per Tg N above 400 hPa) we calculate:

| Scaling | O3 | CH4 | PMO | Net (mW m-2 yr per Tg N) |
|---|---|---|---|---|
| `accf_version` | 53.3 | -7.3 | -2.1 | +43.9 |
| `scaling_to_baseline_2026` | 28.4 | -18.0 | -8.8 | +1.6 |
| Lee et al. (2021), global mean | 34.4 | -18.7 | -9.3 | +6.4 |

One detail may be worth a check before it is final. For H2O, the provisional factor gives 0.060 mW m-2 yr per Tg H2O on these flights, about 11 times the global mean of Lee et al. (0.0052). The current default gives 0.017. Is that intended for high flights in the reporting region?

**Environment:** `dev` at 681829f3 and `main` at f7502fe6, Python 3.12.3, Ubuntu 24.04. The table is arithmetic on `tests/data/golden/fleet_5_flights_output.json`, not a new run.

This analysis was AI-assisted. A second AI session re-ran it independently and corrected the first one, which had wrongly treated the division as a bug. No domain expert has reviewed it. We could not open Dahlmann et al. (2025) itself and took its factors from a published code that uses them.
