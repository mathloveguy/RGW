# Which queued findings should be reported first?

22 December 2026 · Review of the 37 findings in the [owner triage pack](OWNER_TRIAGE_PACK.md)

**Start with PUDL and silicone.** Both problems are visible without any synthetic benchmark: PUDL's in its own published tables, silicone's in a fresh `pip install`. Of the 37 findings, 26 are ready for human review, three need their claim rewritten, seven are too narrow to lead with, and one is withdrawn because someone else reported it on 21 December. Where this page and the pack disagree, use this page. Nothing has been submitted.

**Released software.** A separate session on 21 December reproduced 35 of the 37 on the current PyPI releases ([Top 25](TOP25_RELEASE_CHECK.md), [batch 4](../oss-audits-4/RELEASE_CHECK.md)). PP-09 is already fixed in pandapower 3.5.6, and OGE-01 has no release. The fixes also work on copies of the releases, some after small edits. Two packages have released since, tespy 0.12.4 and pandapipes 0.19.0, and [neither fixes its finding](TOP25_RELEASE_CHECK.md). Whether a finding reproduces does not settle whether it is worth reporting, so the decisions below stand.

## Report first

1. **PUDL-01 · cooling-water rates are about 449 times too high for 2008 and 2009.** The transform [converts cubic feet per second to gallons per minute twice](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia923.py#L1404-L1424). In the published nightly table, the 2009 annual rate divided by the same system's 2010 monthly mean has a median of **448.83** for consumption (569 systems), discharge (821) and withdrawal (984). That is exactly the conversion factor. It affects 2,446 of 259,103 rows. Later years are correct. The table name starts with an underscore, which PUDL uses for internal tables, but the file is public.
2. **PUDL-02 · fuel-cost source labels say "mixed" when there is only one source.** This was not in the pack. [The helper](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/helpers.py#L1531) counts records instead of distinct sources. In the published tables, 88,802 of 88,893 monthly "mixed" labels and 22,587 of 26,360 yearly ones come from a single source, ignoring receipts with no source as the helper does. The prices themselves are unaffected.
3. **SIL-03 · silicone's `TimeDepRatio` fails on ordinary input with pandas 3.** This was not in the pack. The release check [saw the same failure](../oss-audits-4/RELEASE_CHECK.md) separately. [Three chained assignments](https://github.com/GranthamImperial/silicone/blob/bdf982f527373558dc8f91a38dd1b7cee023b957/src/silicone/database_crunchers/time_dep_ratio.py#L142-L151) do nothing under pandas 3, so every ratio stays empty. On 22 December `pip install silicone` selected silicone 1.3.0 with pandas 3.1.2, and a two-row positive example raised `ValueError`. Report it before SIL-01, which is in the same function. The [patch](triage-review/SIL-03.patch) also fixes the same pattern in five test lines. Related tests under pandas 3 go from 35 failures to 3. Two of those 3 also fail under pandas 2 without the patch. The third, `test_relationship_negative_specific[False]`, divides by a zero mean and is not resolved.
4. **BIOSTEAM-01 and -02 · compressor steam use and work.** [Power in kW is passed where kJ/hr is expected](https://github.com/BioSTEAMDevelopmentGroup/biosteam/blob/6424029f2cffdcc7c5de788394ed9fbb2cbb04b2/biosteam/units/compressor.py#L212), so steam duty is 3,600 times too low for the default centrifugal driver. Separately, [polytropic work](https://github.com/BioSTEAMDevelopmentGroup/biosteam/blob/6424029f2cffdcc7c5de788394ed9fbb2cbb04b2/biosteam/units/compressor.py#L745) scales with flow squared. The original BIOSTEAM-01 patch would have broken two upstream doctests. It now updates them.
5. **ELZ-02 and -03 · electrolyzer stack life.** On `main`, an alkaline stack cannot be created at all, because [end-of-life voltage](https://github.com/NatLabRockies/electrolyzer/blob/e91e9198215ac3ee75cd9997159491d55073a17d/electrolyzer/simulation/stack.py#L622-L630) reads attributes that only PEM cells have. PEM is correct at the default one-second step. The [replacement schedule](https://github.com/NatLabRockies/electrolyzer/blob/e91e9198215ac3ee75cd9997159491d55073a17d/electrolyzer/tools/analysis/lcoh.py#L250-L251) gives 10 replacements in 25 years for a 10-year stack instead of 2. Both bugs are also on `develop`, where a refactor is under way, so ask which branch to target.

A later [check of PUDL's published tables](../pudl-units/) found six more unit problems, PUDL-05 to PUDL-10, an empty price column, PUDL-13, and 40 GW of wind and solar plants missing from the 2025 tables, PUDL-14. It has tested patches for PUDL-05 to PUDL-09 and PUDL-13, and a warning patch for PUDL-14. Report them with PUDL-01 and PUDL-02. The patches work together, and PUDL-01 is now confirmed on the original 2009 and 2010 files.

Next in line: THERMO-01, TESPY-03, CALLIOPE-05, CYDETS-01 and RDTOOLS-05.

Reproduce the PUDL figures with [pudl_public_data_check.py](triage-review/pudl_public_data_check.py) and the silicone failure with [silicone_pandas3_check.py](triage-review/silicone_pandas3_check.py).

## Decisions by case

| ID | Decision | Scope or remaining check |
|---|---|---|
| PUDL-01 | Review | See above. PUDL requires a human summary and disclosure of AI use. |
| BIOSTEAM-01 | Review | See above. |
| BIOSTEAM-02 | Review | See above. Upstream tests miss it because they use 1 kmol/hr. |
| ELZ-02 | Review | See above. The pack understates it. |
| ELZ-03 | Review | See above. |
| SIL-01 | Review | Confirmed under pandas 2.3.3. Send after SIL-03. |
| THERMO-01 | Review | Heat-capacity integrals lose precision over small temperature steps. The patch's 1e7 threshold is a heuristic. |
| TESPY-03 | Review | The combustion balances in the same area were fixed on 17 December. The exergy tests were not run. |
| CALLIOPE-05 | Review | Mention open [issue 914](https://github.com/calliope-project/calliope/issues/914), a related weighting error. |
| CYDETS-01 | Review | The trace 0.2, 0.8, 0, 1, 0.5, 1 gives a depth of 0.2 instead of 0.8. The effect on a full year is tiny. |
| RDTOOLS-05 | Review | A factor of 100 in an experimental module. |
| OEMOF-03 | Review | A constant 1%/h loss with segments of 1 and 3 hours gives a 2% error. Equal segments with constant loss give none. The +110.88% case needs a varying loss rate. |
| OEMOF-07 | Review | Mention open [PR 1379](https://github.com/oemof/oemof-solph/pull/1379), which fixes a similar missing weight. |
| OEMOF-08 | Review | Ask whether the indexing is intended. |
| PANDAPIPES-03 | Review | Open [PR 894](https://github.com/e2nIEE/pandapipes/pull/894) rewrites this function and keeps the wrong index. A note there fits better than a separate patch. |
| OCHRE-03 | Review | The missing division by 1,000 is certain. Whether the baseline should be thermal or electric is a question for the maintainers. This output is off by default. |
| EGRET-03 | Review | Only the `pochet_wolsey_startup_costs` formulation at sub-hourly steps. |
| gridstatus_02 | Review | Check the row order in a real ERCOT autumn clock-change file first. |
| GRIDPATH-02 | Review | Ask whether the limit is meant in MW. No effect with hourly steps. |
| FOXES-02 | Review | Check Eq. 7.3 of the 2016 paper first. |
| FINE-03 | Review | Only when the cyclic up-time or down-time limit binds. |
| FLUIDS-02 | Review | Heating and cooling degree days are swapped, also in the docs and tests. The fix reverses results for current users, so raise it as a question about the convention. |
| OPENOA-03 | Review | Only the optional reference wind speed. The shear coefficient is unaffected. |
| PVDEG-01 | Review | Only when `Ea` is nonzero. The default is 0. |
| DEMAND-02 | Review | The docs specify hourly temperature. Propose sub-hourly support or an error. |
| PP-08 | Review | The equivalent matches in the base case and drifts as boundary voltage changes. This is not a power-flow error. |
| PP-09 | Rewrite | [PR 3175](https://github.com/e2nIEE/pandapower/pull/3175) fixed this on `master` and in 3.5.6. The fix is missing from `develop` and `release/v4.0.0`. Report a missing forward-port, not a regression. |
| PP-05 | Rewrite | The undervoltage sign was changed, together with its tests, in [PR 2856](https://github.com/e2nIEE/pandapower/pull/2856). The loop still raises reactive power on both sides of the setpoint. Ask about the intended sign, and mention open [PR 3057](https://github.com/e2nIEE/pandapower/pull/3057), which rewrites the controller and keeps these lines. |
| OSCM-01 | Rewrite | The 236 `NaN` conversions are real, but no factor exists for those pairs. The patch raises an error. It does not restore a value. |
| HOPP-01 | Hold | HOPP always sets one-hour steps, so the 80% headline cannot occur. PySAM also limits the delivered power. Planning diagnostics may still be wrong. |
| RDTOOLS-04 | Hold | The default filter removes the missing rows first. Only direct calls to the function are affected. |
| OGE-01 | Hold | Missing inputs become zero before solving. Only hours the solver cannot handle are affected, which a code comment places at the start and end of the year. The −25% case assumed a quarter of hours unsolved. |
| FLUIDS-01 | Hold | The [docstring](https://github.com/CalebBell/fluids/blob/7737f7051109d4de62cfccfc38af37a9214c3103/fluids/open_flow.py#L363) already says "DO NOT USE". Open [PR 116](https://github.com/CalebBell/fluids/pull/116) fixes the sibling function. |
| FLORIS-01 | Hold | Matters above a thrust coefficient of 0.96. Among the bundled turbines only the NREL 5 MW exceeds that, at 3 and 4 m/s. |
| FLORIS-02 | Hold | Two unrelated defects. `NaN` needs a setpoint of exactly 0. The −12.15% case needs a non-default averaging method. |
| TEASER-01 | Hold | Repeated calls inflate one figure in the model report. Exported simulations do not use it. |
| FAIR-03 | Withdraw | [Issue 199](https://github.com/OMS-NetZero/FAIR/issues/199) and [PR 200](https://github.com/OMS-NetZero/FAIR/pull/200) of 21 December cover the main error with a better method. PR 200 does not rescale ocean heat capacity when `add_forcing` changes the timestep. That could be one review comment. |

## Two other PUDL findings

PUDL-03 changes nothing in the current yearly table: all 1,558 nuclear rows report zero fuel units. PUDL-04 could affect at most 24 rows, all from plant 58585. Leave both out of a first report.

## Limits

This is an AI review of AI findings. All 37 patches still apply to the upstream default or target branches fetched on 22 December. The decisive step was checked by running the code or reading the source and its tests, but full upstream suites were not run. The PUDL counts come from the 21 December nightly tables and will drift. EIA's raw forms, ERCOT files and the cited papers could not be reached from this session. Searches for duplicates covered issues and pull requests since 8 December plus terms for each finding, and can miss related work. Recheck before posting. No result here shows maintainer acceptance, use or avoided emissions.
