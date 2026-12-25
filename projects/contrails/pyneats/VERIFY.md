# The reported doubling of ozone, methane and water vapour in pyNEATS is not a defect; the two contrail findings hold

25 December 2026. This is a second AI check of the [first AI audit](FINDINGS.md), made to break it. No independent expert has reviewed either one. Nothing has been sent to EUROCONTROL, DLR or anyone else.

| ID | Verdict | What changed |
|---|---|---|
| NEATS-01 | **Not a defect** as claimed | The disputed division converts between an old and a new temperature response. The calibration does not already contain it. One question remains: where the exact factors come from |
| NEATS-02 | **Confirmed, narrower claim** | The code does this on both branches. Whether it affects real results depends on a weather store nobody outside can see |
| NEATS-03 | **Confirmed, narrower claim** (`dev` only) | The fix helps overall, but probably makes the E190, E195 and CL60 defaults less accurate |

Commits: `dev` at `681829f3`, `main` at `f7502fe6`, in new clones and new environments. These are model results. They show no measured effect on climate and no avoided emissions.

## NEATS-01: ozone, methane and water vapour

**Would I report it as a defect? No. The [patch](patches/NEATS-01.patch) should not be proposed.**

### What the first audit got right

The arithmetic is correct. Annex A of [Matthes et al.](https://gmd.copernicus.org/preprints/gmd-2023-92/) multiplies the V1.0 formulas of [Yin et al. 2023](https://doi.org/10.5194/gmd-16-3313-2023) by 0.179, 0.058 and 0.641. pyNEATS applies the same numbers to formulas that are 1.97, 2.03 and 1.92 times larger. In kelvin, its result is not V1.0A as published.

### Why that is not an error

**V1.0A is a temperature change, and pyNEATS needs a radiative forcing.** It gets there by dividing by a conversion factor in K per W/m². The result is right only if that factor is the one V1.0A was made with. It is not: pyNEATS uses the newer table of Dahlmann et al. (2025). The division by 0.508, 0.492 or 0.52 corrects for the difference.

The first audit argued that calibrating to the AirClim model already absorbs any such factor. **The authors of the calibration say otherwise.** Their [reply to referee 2](https://doi.org/10.5194/gmd-2023-92-AC2) says of the temperature response: "what is important for this study is that both models apply identical Green Functions, in order to avoid any influence on the alignment factors here." So the calibration factors carry no information about the temperature response, and both sides of the comparison are in the old one. The same reply says the response used there, Hasselmann et al. (1997), differs from Boucher and Reddy (2008). The 2025 table follows the latter: we reproduce its water vapour value, 0.0320, exactly from that response.

**Three tests of the size.** The question is how large the old response is compared with the 2025 table.

| Test | Old | 2025 table | Old ÷ new |
|---|---|---|---|
| CO₂, 20-year mean warming per kg of fuel, Matthes et al. Table 1 | 7.46 × 10⁻¹⁶ K | 1.75 × 10⁻¹⁵ K | **0.43** |
| Contrails, K per W/m², Yin et al. | 0.0151 | 0.031–0.032 | **0.47–0.49** |
| Short-lived forcing, our own calculation from the published AirClim equations | 0.0127–0.0131 | 0.0320 | **0.40–0.41** |
| *Factor in pyNEATS* | | | *0.49–0.52* |

The CO₂ test matters most. It uses the same table that the calibration comes from, for the gas whose forcing is least in doubt. Size and direction agree with the division. Leaving it out would be wrong by about a factor of two.

**Independent support.** The [published code](https://github.com/codecheckers/jecats-paper-climate-mitigation) of a TU Delft and DLR study, whose authors include Dahlmann, Yin and Grewe, divides by the same factors (`src/cane/metrics/metrics.py`). It does so for both V1.0 and V1.0A, but not for the older 2019 formulas. It also has a factor for contrails, 0.509. V1.0 did not rescale contrails, so these factors cannot be only a leftover of the V1.0 rescaling.

**Why the coincidence looked suspicious.** pyNEATS says the factor is about 1 over the V1.0 scaling (1.97, 2.03, 1.92). That fits: Yin et al. changed the conversion to temperature when they made V1.0, and the division changes it back.

### The first audit's outside checks do not support it

- **AirClim.** The 9.68 × 10⁻⁷ K target is in the old response, so matching it in kelvin says nothing about forcing.
- **[Lee et al. 2021](https://doi.org/10.1016/j.atmosenv.2020.117834).** The match (34 against 34.4 mW/m² per Tg of nitrogen a year) came from dividing old kelvin by the new factor. Done consistently, the AirClim sample gives about 62–67. That is a known difference between models. The developers' provisional table multiplies their second method by 0.60 for the same reason.

### Strongest argument that something is still wrong

**The exact factors have no citable source in the repository, and we could not reproduce them to better than 5–25%** (more for methane, where our calculation gives 0.36 against 0.49). The published contrail constant implies 0.47–0.49, not 0.509. With 0.47, ozone would be about 8% higher than now. The specification names Yin et al. and Dietmüller et al. as the source, but neither paper gives these numbers.

**What would settle it** is one sentence from Dahlmann, Matthes or Grewe: that the AirClim V2.0 values in Matthes et al. Table 1 use the temperature response of V1.0, and that 0.508, 0.492 and 0.520 are that response divided by the one in Dahlmann et al. (2025).

### What the developers already know

**Nearly all of it.**

- **The division is deliberate.** It arrived in commit `bf09bc2` (11 December 2025, "adding new DLR factors") with a comment that gives this reasoning. The specification (section 3.6) and the units audit (item O16) repeat it.
- **They know the default is not aligned with Lee et al.** On 26–27 November 2026 they added an optional scaling, `scaling_to_baseline_2026`, on `dev` only.
- **Its numbers are not final.** The code says "PROVISIONAL inputs, not for results", given by "Philippe" on 27 November 2026. The first set comes from Bruder et al., the second from a sample of their own runs. The default is unchanged.

### Net effect of nitrogen oxides

Effect per Tg of nitrogen, W/m² summed over 100 years, in mW/m² (ozone + methane + methane-induced ozone). Lee et al. give a forcing per yearly emission, which is comparable at a long horizon.

| Version | Ozone | Methane | Methane-induced ozone | **Net** |
|---|---|---|---|---|
| Default | 53.3 | −7.3 | −2.1 | **+43.9** |
| With the NEATS-01 patch | 27.1 | −3.6 | −1.0 | **+22.4** |
| Provisional 2026 scaling | 28.4 | −18.0 | −8.8 | **+1.6** |
| Lee et al. 2021 (±1 SD: 9.9, 6.9, 3.4) | 34.4 | −18.7 | −9.3 | **+6.4** |

The first three rows are the developers' five reference flights, above 400 hPa. Lee et al. is a global mean; its published net, +5.5 ± 8.1, also has a small water vapour term. At 20 years the three nets are +45.8, +23.4 and +7.1.

- **The default gives several times the net warming of Lee et al. for these flights.** Most of the gap comes from ozone that is too high and cooling terms that are too low, which the developers' table already addresses.
- **The patch would bring ozone close for the wrong reason.** It halves everything, so methane moves further from Lee et al.
- **For the five flights together,** the provisional scaling lowers the non-CO₂ total by 33%, 37% and 37% at 20, 50 and 100 years. The patch would lower it by 26%, 25% and 25%.

**A warning about combining the provisional ratios.** It is tempting to multiply them and say that default methane is 2.5 times and water vapour 3.5 times below Lee et al. The specification says one ratio is for a global inventory and the other for the reporting region. For water vapour this matters. On the five flights the default gives 0.017 mW/m² per Tg of water, already 3.2 times Lee's global mean of 0.0052. The provisional scaling gives 0.060, about 11 times. High flights near the stratosphere should be above a global mean, but we could not tell whether 11 times is intended.

### Which versions and years

- **Default with the division:** every release from v0.4.0 (11 December 2025) to v1.0.1 (26 May 2026, the latest).
- **Water vapour scale:** 1 up to v1.0.0 and 3 in v1.0.1, so water vapour fell by a factor of three between them. v1.0.1 also has the unit error described in [USE.md](../climaccf-openap/USE.md).
- **Provisional scaling:** not in any release.
- **Monitoring year 2025:** the repository does not say which version or scaling produced the reported results.

## NEATS-02: weather ends before 180°

**Would I report it? Yes, as a question with a fix attached.**

- **Reproduced** on both branches. The flight across 180° gives 0.64 of the forcing of its twin across 0°, and 0.99 with the patch.
- **pycontrails does not close the circle by itself.** `wrap_longitude` defaults to `False`, and pyNEATS never sets it. A smaller test, now in the [draft](../drafts/NEATS-02.md), returns no value at 179.9° E on a 0.25° grid.
- **Tests:** no change on either branch (`dev` 846 passed, `main` 150 passed). None covers this case.

**What we narrowed**

- **The store is not public.** Nothing in the repository says that it is global or that it ends at 179.75°. The reference flights show only that it covers 90° W to 57° E. If it is regional, or already contains 180°, nothing is lost.
- **The 36% is not an average.** It comes from one made-up case: a 28° long track centred on 180°, 25 m/s wind and a humid layer everywhere.
- **Today's exposure is probably zero.** Reporting for 2025 and 2026 covers routes within the European Economic Area (read only in search results). None of these comes near 180°. Routes such as Europe to Japan or Korea over the Bering Sea would matter once flights to third countries are included.

**Not tested:** memory use of the patched reader on a full-size store.

## NEATS-03: soot of older engines

**Would I report it? Yes, to pycontrails. It is [PYC-01](../pycontrails-core/VERIFY.md), so pyNEATS needs only a note.**

- **Reproduced.** On `dev`, the default engine of the A332 and A333 gets 2.13 times the soot number it should. `main` uses another method and is not affected.
- **Types.** 25 of the 118 types in the default engine table get such an engine: A30B, A318, A332, A333, A346, A388, A3ST, B463, B733, B734, B735, B736, B739, B748, B763, B764, B772, B773, BCS1, BCS3, CL60, E190, E195, MD11 and RJ85. The released values are 2.0–2.8 times the fixed ones.
- **Tests.** With the pycontrails patch, eight pyNEATS tests fail. They expect no soot value for four engines without a bypass ratio (PW4098 and three JT9D). The patch gives them one, so the constant fallback is no longer used there. The tests need updating.

**Does the fix make some engines worse? Yes, a few.** For engines that have measured soot, we made pyNEATS use the smoke-number route anyway and compared the result with the measured one at cruise.

| Engine family | Default types | Now ÷ measured | Fixed ÷ measured |
|---|---|---|---|
| All 134 unmixed engines | – | 2.73 (median) | 1.02 |
| CFM56-5B, CFM56-7 | A318, B736, B739 | 3.6–3.9 | 1.7–1.8 |
| CF6-80C2 | A3ST | 2.8 | 1.4 |
| GE90 | B772 | 2.0 | 0.9 |
| PW1500G | BCS1, BCS3 | 3.9 | 1.4 |
| **CF34-10E2A1** | **E190, E195, CL60** | **1.17** | **0.58** |

- The typical error falls from a factor of 3.0 to 1.9, and 87% of the engines get closer. This excludes 25 lean-burn engines, for which the smoke-number route is useless either way.
- **Three of the 25 types share the CF34-10E engine and probably get less accurate.** That rests on one measured relative.
- Trent engines (A346, B773) go from 2.1–2.8 to 0.8–1.0, judged by later members of the family. We found no measured relative for the engines of the A30B, A332, A333, A388, B463, B733–B735, B763, B764, MD11 and RJ85. B748 gets a lean-burn engine, so neither version is credible there.

**Effect on warming.** We recomputed the first audit's totals from its stored results: 1.7 times the patched forcing over 36 made-up cases, higher in 24 and lower in 12. Real weather was not run through pyNEATS. The second check of PYC-01 found about 1.5 times for four aircraft types on real weather.

## Rules for reporting

- [README](https://github.com/eurocontrol-asu/PyNeats): questions and bug reports go to GitHub issues.
- `CONTRIBUTING.md` asks for a fork, pre-commit checks and Conventional Commits. It does not mention AI-assisted work.
- There is no security policy and no issue template. None of the findings is a security matter.
- Drafts: [NEATS-01](../drafts/NEATS-01.md) (a question), [NEATS-02](../drafts/NEATS-02.md), [NEATS-03](../drafts/NEATS-03.md). GitHub's issue pages were not searched, so **someone should check for duplicates before posting.**

## How it was checked

- **Run:** each reproduction before and after its patch, on both branches where it applies; the full test suites in both states. On `dev`, 846 tests pass, 150 are skipped for lack of BADA or weather data, and one file does not load because of a library version, with or without the patches.
- **Read in the original:** the aCCF sections of Yin, Matthes and Dietmüller et al.; Matthes et al.'s replies to referees 2 and 3; Yin et al.'s reply; the AirClim equations in [Grewe and Stenke 2008](https://doi.org/10.5194/acp-8-4621-2008); the forcing tables and Appendix D of Lee et al. (full text through PubMed Central); pyNEATS code, specification, changelog and commit history.
- **Not read in the original:** Dahlmann et al. (2025), a [preprint](https://doi.org/10.5281/zenodo.16355781) now published in [Meteorologische Zeitschrift](https://doi.org/10.1127/metz/1288). Zenodo refused access. Its numbers come from the table in the TU Delft code and agree with a search excerpt. We assume this preprint is the source pyNEATS cites.
- **Taken from another check in this repository:** the EASA wording on unmixed exhaust quoted in the NEATS-03 draft ([PYC-01](../pycontrails-core/VERIFY.md)).
- **Read only in search results:** the 2025–2026 reporting scope, the existence of a Commission technical reference for these calculations, and the published version of Dahlmann et al.
- **Calculated:** the temperature-response tests (assuming 3.71 W/m² for a doubling of CO₂), the nitrogen oxide table and the five-flight totals, which agree with the first audit.
- **Unknown:** the deployed NEATS version, the layout of its weather store, and the derivation of the three backward factors.
