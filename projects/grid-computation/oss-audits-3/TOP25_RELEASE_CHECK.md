# Do the Top 25 triage candidates hold in released software?

21 December 2026 · Release check of the [25 cases](OWNER_TRIAGE_PACK.md) ranked for owner triage from batches 1–3

**21 of the 22 cases run here reproduce on the current PyPI release of their package. PP-09 does not.** pandapower 3.5.6 already contains the fix that PP-09 says the development branch lost, so PP-09 is a development-branch regression, not a defect in the release. The other three cases were already checked on releases: PP-08 in the [random sample](RELEASE_SAMPLE.md), and FLORIS-01 and FLORIS-02 in the [batch 2 review](../oss-audits-2/REVIEW.md).

A reproduction is not maintainer review. It does not establish novelty, and it says nothing about adoption or emissions.

## Results

Each package was installed from PyPI into a clean Python 3.12 environment. On 21 December 2026 every version below was the latest on PyPI. Batch 3 scripts exit 1 when the recorded behaviour is present. Every exit 1 below was read to confirm it came from the recorded check, not an unrelated error.

| Case | Release (published) | How run | Result on the release |
|---|---|---|---|
| OSCM-01 | openscm-units 0.6.3 (17 Oct 2024) | Unchanged | 236 conversions silently give NaN CO₂e; the GWP tables hold 268 NaN cells. |
| PVDEG-01 | pvdeg 0.7.6 (17 Nov 2026) | Unchanged | Degradation at 25 °C is 1.961e-96 times the kelvin Arrhenius value. It is 0 at 0 °C and inf at −5 °C. |
| HOPP-01 | hopp 3.4.2 (9 Feb 2026) | Unchanged | A clamped state of charge breaks `soc_inventory` by 0.3752. With a 2 h step after a 0.5 h step, `soc[1]` is 0.617263 against 0.9. See the repro note below. |
| DEMAND-02 | oemof.demand 0.2.3a3 (20 Oct 2026; only pre-releases exist) | Path argument pointing nowhere, so the installed package loads | At 15-minute resolution the day-6 weighted temperature ranges from 5.33 to 10.0 °C, against a constant 5.33 °C. Day-6 heat demand is 709.93 kWh against 970.37 kWh at 1 h (−26.8%). |
| OEMOF-03 | oemof.solph 0.6.7 (20 Nov 2026) | Unchanged | Same storage, same data: `GenericStorage` gives 0.460800, `GenericInvestmentStorage` 0.262144 (−43.11%). |
| OEMOF-07 | oemof.solph 0.6.7 | Unchanged | The TSAM-weighted emission total is 120.00 against a limit of 40.00 (3.00×). |
| OEMOF-08 | oemof.solph 0.6.7 | Unchanged | `IndexError` (index 4, size 4) when the period order is longer than the cluster count. Otherwise the loss used is 0.98 against 0.80. |
| RDTOOLS-04 | rdtools 3.2.1 (8 Jul 2026) | Unchanged | `aggregation_insol` 0.750000 against 1.000000. |
| RDTOOLS-05 | rdtools 3.2.1 | Unchanged | With `small_soiling_signal=True`, the soiling loss is 0.007373 against 0.737299% (100×). |
| TESPY-03 | tespy 0.12.3.post1 (20 Dec 2026) | Unchanged | `P_irr` −69,751.22 W against +69,751.22 W. The Second Law balance is off by +1,307.80 W/K. |
| CALLIOPE-05 | calliope 0.7.0 (1 Sep 2026) | Unchanged | `total_curtailment` 0.416667 against a weighted 0.490196 (−7.35 pp). |
| FOXES-02 | foxes 1.10.4 (15 Dec 2026) | Unchanged | Potential-core length x0/D is 6.4065 against 5.0419 (+27.06%). Downstream power at 5D is 352.72 against 473.80 kW. `Bastankhah2016Deflection` defaults to β = 0.07, not 0.077. |
| FINE-03 | fine 2.7.1 (24 Aug 2026) | Lowercase alias, as in the [random sample](RELEASE_SAMPLE.md) | The wrapped up-time constraint has 3 start terms where the unwrapped one has 2. Cost is 35,040 against 26,280 EUR. |
| PP-05 | pandapower 3.5.6 (7 Oct 2026) | Constructors adapted | At 1.04 pu the deadband droop injects +2.00 Mvar against −2.00. Without a deadband: `TypeError` (`None + float`). |
| PP-09 | pandapower 3.5.6 | Constructors adapted | **Passes.** `rundcpp` 10.0000 MW and `runpp` 10.000147 MW, as expected. pandapower 3.3.3 (13 Mar 2026) fails: NaN and 1,001.47 MW. |
| PANDAPIPES-03 | pandapipes 0.18.0 (16 Nov 2026) | Reference formula adapted | Mean gas velocity 8.1967% off. `IndexError` (index 9, size 9) on the second network. |
| OPENOA-03 | openoa 3.3.1 (18 Dec 2026) | Unchanged | A valid 1.0 m/s reading becomes NaN. Row 0 is +41.42%. |
| CYDETS-01 | cydets 2.0 (17 Dec 2026) | Path argument pointing nowhere | The first cycle starts at t = 0 with depth 0.2, against t = 1 and 0.8. A spurious zero-depth row is emitted. Depths of a series and its reversal differ. |
| OCHRE-03 | ochre-nrel 0.9.2 (1 Dec 2025) | Unchanged, with a `tkinter` stub | `EBM Baseline Power (kW)` holds 3000.0 against 0.9 (3,333.3×). |
| egret_03 | gridx-egret 0.6.2 (29 May 2026) | Instance path adapted, minimal instance | With 30-minute periods the initial shutdown sits at period 0, not −1. The 2-period hot-start arc (2, 4) is missing. |
| gridstatus_02 | gridstatus 0.37.0 (23 Oct 2026) | Unchanged | On the fall-back day the repeated 1–2 AM loads come out as 2400, 1600, against 1600, 2400. |
| FAIR-03 | fair 2.2.5 (15 Oct 2026) | Unchanged | At dt = 0.5 the filtered forcing is 0.864665 against an analytic 0.632121 (+36.79%). At dt = 0.1 the error grows to +58.19%. |

Every one of the 21 gives a wrong value without an error on at least one input. OEMOF-08, PANDAPIPES-03 and PP-05 also raise errors on other inputs.

**Adaptations.** [`top25_release_check.py`](top25_release_check.py) writes every adapted file. Each changes only an import, a constructor, a path or a reference expression:

- **PP-05 and PP-09.** The scripts use development-branch constructors. The adapted copies use the top-level pandapower 3.5.6 API.
- **PANDAPIPES-03.** The script's expected value calls `fluid.get_normal_compressibility()`, which 0.18.0 lacks. The adapted copy uses the release's own normalisation. Line 344 of the release indexes `node_pit` with the pipe-segment indices `m_nodes`, as recorded.
- **egret_03.** The script reads `tiny_uc_1.json` from the installed package, but neither the gridx-egret wheel nor its sdist ships test instances. A one-bus instance with the same generator fields was used instead. With the release's three unscaled lines (742, 757 and 831) changed as the audit proposes, the same script passes.
- **Path arguments.** DEMAND-02 and CYDETS-01 take a clone path, and a path pointing nowhere makes them load the installed package.
- **FINE and OCHRE.** FINE-03 needs the lowercase `fine` link described in the random sample. OCHRE imports `tkinter`, which this container's Python lacks, so a stub was supplied; the GUI is never used.

## What changes for reporting

- **PP-09.** Report it as a regression on `develop` to fix before the next release, not as a release bug. The release ships the fix, so the "100×" figures describe development code only. Release 3.3.3, from before the fix, shows the original bug: NaN from `rundcpp` and 100.1× from `runpp`.
- **HOPP-01 repro script (fixed 21 December 2026).** Its first assertion ran only after the second scenario had replaced the state it tests, so it passed even with the bug present. 0.617263 is 0.5 + 0.5 h × 93.81% × 2.5 MW / 10 MWh, so the first step's 0.5 h was used for the 2 h step; the release's `update_soc` reads `time_duration[0]`. With 2 h the state of charge would reach the 0.9 cap. The script now stores `soc[1]` before the second scenario and asserts on it. It fails on the release at that check and passes on the fixed copy below. The results table above was produced before this change.
- **FOXES-02** holds two claims: the missing factor of 2 on β in x0 and the deflection default β. FLORIS 4.7 implements the same Bastankhah–Porté-Agel model with `2 * beta` and β = 0.077 in both its velocity and deflection models. This independent implementation agrees with the audit.

**Premise checks.** Where the release can judge itself, it agrees with the audit:

- **Internal inconsistency.** In OEMOF-03 two storage classes disagree on the same system. In DEMAND-02 the same day's demand depends on resolution. In FINE-03 the wrapped and unwrapped constraints differ. In PP-05 the over- and undervoltage branches are not mirror images. In egret_03 `MLR_startup_costs`, in the same file, divides the initial state by the period length.
- **Impossible output.** OCHRE-03 puts 3000 into a column named kW for a 1.5 kW unit. PVDEG-01's Arrhenius factor is 0 at 0 °C and inf at −5 °C.
- **Error grows as the step shrinks.** In FAIR-03 the error rises as dt falls, so it is not a discretisation error.

The other cases rest on the earlier audit's reading of the intended behaviour.

## Fixes on the releases

Each audit patch was also tried on a copy of the installed release. [`top25_patch_check.py`](top25_patch_check.py) copies the package, applies the patch's non-test hunks and prints the `PYTHONPATH` to use. The wheels ship no test suites, so test hunks are skipped. **For all 21 reproducing cases, the fixed copy makes the repro exit 0 where the release exits 1.**

- **17 patches apply unchanged.** Four of them (CALLIOPE-05, DEMAND-02, OSCM-01, gridstatus_02) apply at a line offset, without fuzz.
- **FINE-03** applies once the release file, which has CRLF line endings, is converted to LF.
- **Three patches do not apply to the release text,** so the same edit was made as exact string replacements, listed in the helper:
  - OCHRE-03: the release uses different quotes.
  - PP-05: the release formats the tuple on fewer lines.
  - PANDAPIPES-03: the release has no normal compressibility, so its port keeps `NORMAL_TEMPERATURE` alone. With the fix, case 1 matches to 0.0000% and case 2 runs without `IndexError`.
- **HOPP-01's first scenario is fixed as well.** `soc[1]` becomes 0.900000, and the corrected script passes.

This shows each fix removes the behaviour its own repro tests on released code. It is not a regression test of the rest of each package.

## Limits

- **Scope.** These are 22 scripts in 18 repositories, a ranked selection, not a random sample. Upstream issues, development branches and contribution rules were not readable from this session, so neither duplicates nor the current development state was checked.
- **Benchmark figures.** The triage pack's headline figures come from separate benchmark scripts, which were not rerun. Where a repro prints the same quantity, it matches the headline. This holds for OEMOF-07, OEMOF-08, PP-05, PANDAPIPES-03, OCHRE-03, egret_03 and OSCM-01.
- **Patches.** Each fix was tested only against its own repro on the release, as described above. No bundled test suite and none of the patches' new regression tests were run, and the patches still target the development branches named in the triage pack.

**Rerun, 23 December 2026.** A separate AI session reinstalled the same versions on Python 3.12 and ran 14 of the cases that need no adapted file: OSCM-01, PVDEG-01, HOPP-01, OEMOF-03, OEMOF-07, OEMOF-08, RDTOOLS-04, RDTOOLS-05, TESPY-03, CALLIOPE-05, FOXES-02, OPENOA-03, gridstatus_02 and FAIR-03. All gave the recorded numbers. OEMOF-07 also needs `highspy`. Without that solver it exits 1 for the wrong reason, so read the output.

**Newer releases, 23 December 2026.** On PyPI, only tespy (0.12.4, 22 December) and pandapipes (0.19.0, 21 December) had moved past the versions in the table. The defects remain in both. tespy 0.12.4 gives the recorded TESPY-03 numbers, and TESPY-01 and TESPY-02 also still fail. On pandapipes 0.19.0 the original PANDAPIPES-03 script now runs unchanged, because this release added `get_normal_compressibility()`, and gives the recorded 8.1967% and `IndexError`. Do not use the copy adapted to 0.18.0 there. PANDAPIPES-04 also still fails.

Reproduce: `python top25_release_check.py DIR` writes the adapted files, and `python top25_patch_check.py CASE SITE_PACKAGES OUTDIR` builds a fixed copy of one release. Install each package version listed above in its own environment. Run each script from an empty directory with `python -I`; for FINE-03 put the `fine` link on `PYTHONPATH`, and for OCHRE-03 put `DIR/stubs`.
