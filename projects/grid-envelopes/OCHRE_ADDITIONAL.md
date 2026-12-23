# R21 · How much pump demand can each home add?

**827.0 W per home passes the entire IEEE day.** At 827.1 W, a combination of pumps can take bus 639B below 0.95 pu at 09:28. All 55 ordinary loads stay at their original one-minute values. Using five-minute averages instead would approve at least **1,200 W per home**, overstating this model's allowance by more than 45%.

The [IEEE European LV benchmark](EUROPEAN.md) uses a 1.05 pu source and a nominal phase voltage of 416/√3 V. Keep the 0.95–1.10 pu band. Each household can add any draw from zero to the same cap, independently of all other households, at every minute. The cap measures **electrical watts at rated voltage**. Actual pump demand depends on local voltage in the labeled and swapped models. Ordinary demand is constant power at 0.95 lagging power factor. The [pump response curves](OCHRE_FEEDER.md#controlled-comparison) all use 0.84 lagging power factor at rated voltage.

| Pump response | All choices pass through (W/home) | A choice fails at (W/home) | Failing 639B (pu) |
|---|---:|---:|---:|
| Labeled | **827.0** | 827.1 | 0.949998563853 |
| Nominal | 841.7 | 841.8 | 0.949999119705 |
| Swapped | 1,015.4 | 1,015.5 | 0.949997802659 |

At 09:28 for labeled and nominal, run all A and B pumps at the cap and turn off C pumps. For swapped, run all B pumps and only LOAD1 and LOAD3 on A. Leave the other pumps off. Keep **all** background loads, including C. Each bracket leaves 0.1 W unresolved.

Omitting voltage dependence overstates the allowance by 1.78%. Exchanging the curves overstates it by 22.78%. Both errors point in the same direction as the [shared cap at a fixed multiplier](OCHRE_DAY.md#shared-pump-cap-at-a-fixed-multiplier), though the sizes differ. The shared cap applies to the sum of pump demand and permits displacement of ordinary demand. The limits here apply separately to each home and retain its ordinary demand.

## Two ways to miss the low voltage

**The feeder passes at every minute with all 55 pumps set to 1,000 W each at rated voltage.** The all-off case also passes, since the 827.0 W certificate includes zero. At 09:28, 639B is at **0.955520 pu** with all pumps on. Turning off just the 15 pumps on C leaves 40 pumps on A and B and drops 639B to **0.943669 pu**, below the 0.95 floor. Lower total load can worsen the voltage on this unbalanced feeder.

Averaging the ordinary demand also obscures the problem. For the labeled model, test the full set of independent pump draws in each row.

| Background demand input | Pump allowance per home | Result |
|---|---:|---|
| Original minute profiles | 1,000 W | 1,439 minutes pass. At 09:28 the A and B pattern gives 0.943669128485 pu. |
| Every rolling five-minute mean | 1,200 W | All 1,436 windows pass, including every window containing 09:28. |

For each customer, average only the five nominal background draws in a window. Advance one minute at a time without wrapping at midnight. Solve a fresh nonlinear voltage problem for each averaged profile. No averaging of computed voltages enters the test. Since the admissible pump sets are nested, 1,000 W also passes all five-minute windows. The 1,200 W test is a lower bound on the averaged-profile allowance. The [PV export study](VOLTVAR_DAY.md) tests the same sampling issue in a different voltage and control regime.

[Targeted limits](OCHRE_RELIEF.md) restore the full-day guarantee by reducing the caps at just two homes during 09:28.

## Reproduce

[Checker](ochre_additional.py) · [Network and local bounds](OCHRE_SINGLE.md#how-the-continuous-check-works) · [Archive and dependencies](VOLTVAR_GLOBAL.md#reproduce). Also install mpmath. From the repository root run

~~~sh
python3 projects/grid-envelopes/ochre_additional.py "$IEEE" --crosscheck
python3 projects/grid-envelopes/ochre_additional.py "$IEEE" --rolling --crosscheck
~~~

For each block of profiles the checker first encloses a solution branch from zero to the maximum background at each site, with independent pump allowances. It then shrinks each customer's background range to the minimum and maximum observed in that block. Keeping all combinations enlarges the true set. Split an inconclusive block and check both halves. At individual minutes the [conditional bounds](OCHRE_FEEDER.md#how-to-verify-the-ranges) exclude any remaining possible violations. The three runs cover all 2,718 bus phases in 56, 56 and 58 blocks respectively, with contraction bounds at most 0.183617.

The `--rolling` run first pins all pumps at 1,000 W and verifies all 1,440 minutes in 56 blocks. It then checks both 09:28 dispatches, the 1,439 remaining minutes with unrestricted pump draws up to 1,000 W and all 1,436 rolling windows up to 1,200 W.

The second calculation compares all 79,200 source values using another CSV reader. At the point dispatches it combines ordinary and pump curves with separate real and reactive weights and iterates the physical-voltage network at 40 digits. All eight point comparisons agreed with the integer enclosures, including the 1,000 W violation.

This is one simulated day with independent electrical draws. The experiment does not establish a safe equipment rating, delivered heat, household coincidence, adoption or avoided emissions. AI checks on 22 December 2026.
