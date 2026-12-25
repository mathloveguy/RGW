# pyNEATS: two contrail defects hold, but the supposed doubling of ozone, methane and water vapour is not a defect

25 December 2026. This is an AI check of open-source code. No independent expert has reviewed it, and nothing has been sent to EUROCONTROL or anyone else.

**Correction (second AI check, 25 December 2026).** [VERIFY.md](VERIFY.md) withdraws NEATS-01 as a defect: the division it disputes is a needed change of temperature response. NEATS-02 and NEATS-03 are confirmed with narrower claims. Corrections below carry the same mark. The original NEATS-01 argument is kept so that nobody repeats it.

[pyNEATS](https://github.com/eurocontrol-asu/PyNeats) is the public calculation engine of NEATS, the European Commission's tool for reporting the non-CO₂ effects of flights. We checked its hand-overs to the models it calls. The code read is `dev` at `681829f37b13165ce708de4ac73afb107b9a73a0` (21 December 2026) and `main` at `f7502fe6344e5e085df1042ac817f02a05bd100d` (16 September 2026). Line numbers are for `dev` unless stated. We do not know which commit the operating NEATS service runs.

**Two defects can change a default result.** NEATS-01 is withdrawn (second AI check, 25 December 2026).

| ID | Defect | Branch | Effect on reported CO₂e | Confidence |
|---|---|---|---|---|
| [NEATS-01](#neats-01) **withdrawn** | The published calibration of ozone, methane and water vapour is applied to numbers already about 2 times larger than the ones it was made for | `main` and `dev` | These species ×1.92–2.03. Five test flights together: non-CO₂ total falls by 25–26% when corrected, total with CO₂ by 17–23% | **Not a defect** (second AI check, 25 December 2026). The kelvin values do differ from V1.0A, on purpose |
| [NEATS-02](#neats-02) | Weather has no data between the last grid longitude and 180°, so contrails that drift there stop | `main` and `dev` | −36% contrail forcing in a test flight across 180°. No effect elsewhere | High for the code. Unknown for real results: the weather store is not public (second AI check, 25 December 2026) |
| [NEATS-03](#neats-03) | Soot of older engines with separate exhaust flows is diluted with bypass air (PYC-01 in pycontrails) | `dev` only | Soot number about 2.1 times too high; contrail forcing can go either way | High on the defect; medium on the warming effect. The fix probably makes E190, E195 and CL60 less accurate (second AI check, 25 December 2026) |

These are model results. They say nothing about measured warming, and correcting them would not itself avoid any emissions.

## NEATS-01

> **Withdrawn (second AI check, 25 December 2026).** Do not propose the patch. The statements below are wrong where they conclude that the division is an error. In short:
>
> - V1.0A is a temperature change in the older AirClim response. pyNEATS converts it to forcing with a newer table whose response is about twice as large, so it must divide by about 0.5.
> - Calibration to AirClim does **not** absorb this factor. The authors say that both models used identical response functions "in order to avoid any influence on the alignment factors" ([reply to referee 2](https://doi.org/10.5194/gmd-2023-92-AC2)).
> - For CO₂ in the same Matthes et al. table, the old value is 0.43 of the one the 2025 factors give.
> - The Lee et al. match (34 against 34.4) mixed old kelvin with the new factor. Done consistently, the AirClim sample gives 62–67.
> - The factors do appear elsewhere: a published TU Delft and DLR code uses the same ones. The "Dahlmann et al. (2025)" source is most likely [this preprint](https://doi.org/10.5281/zenodo.16355781).
> - What remains is a question about the source of the exact values. See [VERIFY.md](VERIFY.md).

*Original text of the first audit:*

**The V1.0A calibration is applied to the wrong starting numbers.** Matthes et al. define V1.0A as a calibration factor times the V1.0 formulas of Yin et al. pyNEATS applies the same factor to formulas that are already V1.0 divided by about 0.5.

**Where.** `src/pyneats/core/physics.py`, lines 166–179 (`RF_BACKWARD_FACTOR` and the Method C factor). It is used in `steps/climate_metrics/gwp.py`, line 238, on the formulas in `steps/climate_functions/local_accf.py`, lines 162, 199 and 243. On `main` the same two divisions are at `local_accf.py` lines 168, 209 and 243 and `gwp.py` line 169.

**Evidence.** The factors are the same. The formulas they multiply are not.

| Species | Published factor ([Matthes et al.](https://gmd.copernicus.org/preprints/gmd-2023-92/gmd-2023-92.pdf), Table 2) | pyNEATS factor | First coefficient the paper multiplies (Annex A) | First coefficient pyNEATS multiplies | Result / published |
|---|---|---|---|---|---|
| Ozone | 0.179 | 0.178955 | −2.64 × 10⁻¹¹ | −5.20 × 10⁻¹¹ | 1.97 |
| Methane | 0.058 | 0.058072 | −4.84 × 10⁻¹³ | −9.83 × 10⁻¹³ | 2.03 |
| Water vapour | 0.641 | 0.641026 | 2.11 × 10⁻¹⁶ | 4.05 × 10⁻¹⁶ | 1.92 |

The other coefficients have the same ratios to within rounding. The Annex A numbers equal those of V1.0 in [Yin et al. 2023](https://doi.org/10.5194/gmd-16-3313-2023), equations 1, 2 and 5. The reference library [CLIMaCCF](https://github.com/dlr-pa/climaccf) uses the larger formulas with factors 1/11, 1/35 and 1/3, which reproduces Annex A to within 0.4%. pyNEATS takes both and then divides by 0.508, 0.492 or 0.52 as well.

**Two outside checks on ozone agree with the published version.** V1.0A was set so that a year of 85 city pairs gives the same result as the AirClim model: 9.68 × 10⁻⁷ K. The pyNEATS numbers would give 1.91 × 10⁻⁶ K. Converted with the pyNEATS metric factors, V1.0A gives 34 mW/m² per Tg of nitrogen a year, against 34.4 ± 9.9 in [Lee et al. 2021](https://doi.org/10.1016/j.atmosenv.2020.117834). pyNEATS gives 67.

**Consequence.** We removed the extra division from the developers' own reference output for five flights of 9 July 2025. This is arithmetic on stored results, not a new run.

| Horizon | Non-CO₂ total, now → corrected (t CO₂e) | Change | Total with CO₂ | Range by flight, total with CO₂ |
|---|---|---|---|---|
| 20 years | 4,704 → 3,487 | −26% | −23% | −7% to −49% |
| 50 years | 2,344 → 1,749 | −25% | −20% | −7% to −39% |
| 100 years | 1,497 → 1,117 | −25% | −17% | −6% to −31% |

It affects every Method C flight that reaches 400 hPa (about 24,000 ft). The share is largest for flights without warming contrails. The methane part is cooling and also halves. Five flights are not a fleet estimate. Method D is unaffected by default.

**Do the developers know?** They know about the division and mean it. Their [specification](https://github.com/eurocontrol-asu/PyNeats/blob/681829f37b13165ce708de4ac73afb107b9a73a0/docs/explanation/mrv-specification.md) (section 3.6) says a factor hidden in V1.0 and V1.0A does not fit newer metric factors and must be "discounted". Their units audit (item O16) calls it "documented intent" and "not a discrepancy". Neither mentions that the calibration to AirClim already absorbs whatever factor V1.0 contains. The papers do not mention a "backward factor" at all.

**Strongest reason this could be wrong.** The method owners may have an unpublished reason, for example that AirClim used other temperature factors when V1.0A was calibrated. We could not find the "Dahlmann et al. (2025)" source or the requirement document. The developers' provisional 2026 comparison also does not settle it:

- For ozone, their Method D is 0.89 of the present Method C, which supports the present value. Their further alignment with Lee et al. then multiplies by 0.60. Together that is 0.53, close to removing the division.
- For methane and water vapour, the same table raises the present values by 2.5 and 3.5 times. Correcting NEATS-01 alone would move those two further from it.

The V1.0A paper is a preprint whose revision the journal did not accept. pyNEATS nevertheless names it as the method used.

[Reproduction](repros/NEATS-01.py), [patch](patches/NEATS-01.patch) (for `dev`; `main` needs the same change in other lines). The patch leaves the optional 2026 scaling unchanged, because its ratios were measured with the present factor. It updates the tests that fix the old values.

## NEATS-02

**Weather is opened as if longitude ended before 180°.** A global grid normally stops one step short: at 0.25° spacing it runs from −180° to 179.75°. pyNEATS does not repeat the first column at 180°, so any point in that last step has no weather and a contrail that enters it ends.

**Where.** `src/pyneats/steps/weather/weather_store.py`, line 110, on both branches: `MetDataset(ds)` without `wrap_longitude`. The same omission is in `weather_factory.py`, lines 343–354, which we did not patch.

**Evidence.** We gave CoCiP a made-up atmosphere that is the same at every longitude. One flight crosses 180°. An identical flight crosses 0° twelve hours later, with the sun in the same relative place. They should agree.

| Flight | Energy forcing | Mean contrail life | Waypoints without weather |
|---|---|---|---|
| Crosses 180° | 6.30 × 10¹⁴ J | 8.5 h | 1 |
| Crosses 0° | 9.89 × 10¹⁴ J | 11.9 h | 0 |
| Crosses 180°, patched | 9.79 × 10¹⁴ J | 11.9 h | 0 |

**Consequence.** In this one made-up case (not an average; second AI check, 25 December 2026) contrail CO₂e is 36% too low, with no warning. The loss covers contrails formed up to several hours of wind drift west of 180°, not only the strip itself. Only flights near 180° are affected, for example Europe–Japan over Alaska. **Almost no flight reported today is one of them,** because mandatory reporting for 2025 and 2026 covers only routes [within the European Economic Area](../climaccf-openap/USE.md).

**Do the developers know?** We found no mention. Their tests on the 180° line cover too much weather being fetched, not missing weather.

**Strongest reason this could be wrong.** The real weather store is not public. If it already holds both −180° and 180°, or covers only a region, nothing is lost and the patch does nothing. The repository does not say which (second AI check, 25 December 2026). The reference flights show only that it covers 90° W to 57° E.

[Reproduction](repros/NEATS-02.py), [patch](patches/NEATS-02.patch) (applies to both branches)

## NEATS-03

**On `dev`, pyNEATS uses the faulty pycontrails soot estimate.** For engines without measured soot, pycontrails estimates it from smoke numbers. For engines with separate exhaust flows it wrongly assumes the smoke sample was diluted with bypass air. This is [PYC-01](../pycontrails-core/FINDINGS.md); here we show it reaches pyNEATS.

**Where.** `src/pyneats/core/neats_default_parameters.py`, line 262 (`use_meem`), then `steps/emissions/pycontrails_emissions.py`, line 104, then pycontrails 0.65.0 `_nvpm_emission_indices_scope11_with_meem2`.

**Evidence and size**

- **Released engine `main`: not affected.** pycontrails 0.60.2 uses another estimate ("FA Model").
- **Which engines.** 242 engine records in pycontrails use this path and have separate flows. Removing the error multiplies the soot number by 0.35–0.51 (median 0.46).
- **Which aircraft.** Of the 118 aircraft types in pyNEATS's table of default engines, 25 get such an engine. They include A332, A333, A388, A318, B733–B735, B739, B763, B764, B772, E190, E195 and MD11. B738 and A321 are assigned mixed-flow engines, so their defaults are not affected.
- **Accuracy by family (second AI check, 25 December 2026).** Over 134 unmixed engines with measured soot, the typical error falls from a factor of 3.0 to 1.9 with the fix. For the CF34-10E, the closest relative of the E190, E195 and CL60 default engine, it goes from 1.17 to 0.58 of the measured value, so those three types probably get worse.
- **Declared engines.** An operator that declares a CFM56-5B4/P (A320) or CFM56-7B26 (B738) also gets the faulty estimate.

**Consequence.** The direction of the contrail change is not fixed. We ran three aircraft types through the pyNEATS emissions step and CoCiP in a made-up, very large humid layer: three humidities, four start times, 36 cases. The present code gave higher forcing in 24 cases, lower in 12, and the opposite sign in 4. Summed over all cases it was 1.7 times the patched value. The layer lasts far longer than usual, so this is not a fleet estimate.

**Do the developers know?** Not that we found. They report that moving to pycontrails 0.65.0 raised contrail CO₂e by 46.8% on 4,683 flights, 96% of it from engines without measured soot. That was before they adopted the MEEM2 soot method, which lowers soot number by about half. Part of the 46.8% comes from this defect, but we cannot say how much without their data.

**Strongest reason this could be wrong.** The same as for PYC-01: one pycontrails test cites agreement with a measured engine of this type.

[Reproduction](repros/NEATS-03.py), [patch](patches/NEATS-03.patch) (for pycontrails, identical to PYC-01). With it, eight pyNEATS tests fail. They expect no soot value for four engines that lack a bypass ratio, and the patch gives those engines one.

## One Method C flight from start to finish

| Step | What is passed | Where (`src/pyneats/`) | Verdict |
|---|---|---|---|
| Trajectory | Flight level → metres, UTC times | `steps/parsing/neats_parser.py:282` | Consistent |
| Resampling | One point a minute | `steps/interpolation/pycontrails_interpolation.py:106` | Drops the part-minutes at both ends: 0–0.5% of CO₂ in the five flights |
| Weather | German Weather Service ICON data, 550–140 hPa, linear interpolation, no humidity correction, read lazily from disk | `steps/weather/weather_store.py:103`, `weather_provider.py:385` | NEATS-02 |
| Fuel flow, efficiency, mass | BADA 4.2.1, else 3.16; operator values first | `steps/performance/bada_model.py` | Not run: BADA needs a licence |
| Engine | Operator's engine, else the table in the reporting rules, else the BADA mapping | `steps/performance/aircraft_resolver.py` | Works |
| NOx | BFFM2, as NO₂ | `steps/emissions/pycontrails_emissions.py:104` | Consistent with the formulas |
| Soot | `dev`: measured data, else smoke numbers, else 10¹⁵ per kg | same | NEATS-03 |
| Contrails | CoCiP: 1-minute steps, 12 h maximum life, no overlap, no volatile-particle activation | `core/neats_default_parameters.py:281–306` | Settings are choices, not defects |
| Contrail CO₂e | Forcing × 0.37 / (Earth area × seconds per year), divided by CO₂ value | `steps/climate_metrics/gwp.py:266` | Consistent |
| Ozone, methane, water vapour | V1.0A formulas above 400 hPa, × factor × metric conversion × efficacy² | `local_accf.py:162–243`, `gwp.py:238` | Formulas correct; the factor is consistent, see NEATS-01 (second AI check, 25 December 2026) |

## Do the known pycontrails and CLIMaCCF findings reach NEATS?

Checked at pycontrails 0.60.2 (`main`) and 0.65.0 (`dev`), default settings.

| Finding | Verdict | Reason |
|---|---|---|
| [PYC-01](../pycontrails-core/FINDINGS.md) soot dilution | **Reaches `dev`**, not `main` | NEATS-03 |
| PYC-02 GFS radiation | Does not | GFS is not used. The same question for ICON is open; see below |
| PYC-03 `clean_and_resample` | Does not | pyNEATS calls `resample_and_fill` |
| PYC-04 model-level ERA5 cache | Does not | That loader is never called |
| PYC-05 `HumidityScalingByLevel` | Does not | No humidity scaling |
| [COCIP-01](../pycontrails-cocip/FINDINGS.md) missing cirrus above a cut-out | Does not | Weather is lazy, so cirrus depth is computed on all stored levels first. We ran this in both versions. A user passing in-memory weather would trigger it. Cirrus above 140 hPa is not in the data in any case |
| COCIP-02 overlap | Does not | Overlap is off |
| COCIP-03 `DryAdvection` | Does not | Not used |
| COCIP-04, COCIP-05 `CocipGrid` | Do not | Not used |
| COCIP-06 `time_slice_statistics` | Does not | Not used |
| [ACCF-04](../climaccf-openap/FINDINGS.md) humidity divided twice | Does not | Only the optional CLIMaCCF route on `main`; the route is removed on `dev` |

## Open question: is ICON radiation an average?

**Unknown, and quick for the developers to settle.** pyNEATS uses the ICON fields `tsr` and `olr` as values at the stated hour (`steps/weather/weather_factory.py:257–258`) and makes no time shift. pycontrails's own ICON loader treats DWD's public radiation fields as averages over the hour before the time stamp and shifts them by 30 minutes. If the NEATS files hold hourly means, sunlight would be read half an hour late near sunrise and sunset. The five test flights show no sign of averages over many hours, but they cannot rule out hourly means. The files' metadata would answer it.

## Checked and rejected

- **MEEM2 altitude formula in pycontrails.** Its exponents 1.377 and 4.455 are 1.35 times the 1.02 and 3.3 used in the standard NOx method, as expected. All 269 measured engines gave finite, positive values. We could not read the MEEM2 paper.
- **Efficacy squared in `gwp.py`.** Correct, because the temperature factor already includes efficacy.
- **Mixed fuels and wingspans in one batch.** CoCiP receives them per flight.
- **A358 default engine is not in the engine database.** The type never entered service.
- **Lost part-minutes.** Real, but at most 0.5% of CO₂ here and no effect on non-CO₂.
- **Very low soot for lean-burn engines (B38M, A21N).** It follows the measured data. Ignoring volatile particles is a modelling choice.

## Already known to the developers

Listed in their changelog or [units audit](https://github.com/eurocontrol-asu/PyNeats/blob/681829f37b13165ce708de4ac73afb107b9a73a0/docs/internal/pyneats_units_audit.md), so not reported as ours:

- Fixed only on `dev`: water vapour used the wrong unit for potential vorticity (O1), nitrogen or NO₂ basis in Method D (O3), Method D year (O4), CO₂ constants (C.16), time offsets (D1) and partly empty columns (D4).
- Fixed only on `dev`: no soot value for engines without a bypass ratio.
- Recorded: single-flight and batch runs give different contrails (I12), species can be dropped silently (O10), low flights report zero including CO₂ (O9).

## Not covered

- Any run with real BADA or ICON data, so no complete pipeline run.
- How large NEATS-03 is on a real fleet.
- What happens when weather ends before a contrail does, beyond reading the code. A flight fails only if a required column is empty at every point; partly missing values count as zero.
- Method D beyond its units. Distances in km and NOx as NO₂ are consistent. It uses one wingspan (35 m) for all aircraft by design.

## Licence and how to report

- **Licence:** EUPL 1.2 with a EUROCONTROL amendment (names and emblems, personal data, Belgian law).
- **Contributions:** `CONTRIBUTING.md` asks for a fork, `uv`, pre-commit checks and Conventional Commits messages. We found no rule on AI-assisted work, so any report should state plainly that AI found the issue.
- **Issues:** [GitHub issues](https://github.com/eurocontrol-asu/PyNeats/issues). There is also a NEATS user group that needs a login.
- NEATS-01 is only a question about the source of three factors (second AI check, 25 December 2026). NEATS-03 belongs with pycontrails. Unsent drafts are in [`../drafts/`](../drafts/).

## How it was checked

- **Run:** the three reproductions from clean checkouts. On `dev` all three fail before and pass after the patches. On `main`, NEATS-01 and NEATS-02 fail, NEATS-03 passes, and the NEATS-02 patch works. With patches 01 and 02 together, 850 `dev` tests pass, the same as before. The 143 tests that need BADA or weather were not run.
- **Read in the original:** the pyNEATS modules named above, its units audit and changelog; the formula sections of Matthes et al. (method, Tables 1–2, Annex A), Yin et al. and Dietmüller et al.; CLIMaCCF's formulas; one table of Lee et al.
- **Read only in search results:** nothing used as evidence.
- **Calculated:** all ratios, the AirClim and Lee et al. comparisons (the latter two withdrawn; second AI check, 25 December 2026), the corrected five-flight totals, and the made-up weather cases.
- **Unknown:** the deployed NEATS version, the text of the requirement document, and the layout and averaging of the operating weather files.
