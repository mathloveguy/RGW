# R21 · How many pumps can run together?

For the [IEEE day with additional heat pumps](OCHRE_ADDITIONAL.md), **14.825 kW of total pump draw passes for every allocation** with each home limited to 1 kW. At **14.830 kW** one placement fails. The unresolved interval is 5 W wide. All quantities are electrical inputs at rated voltage.

This answers a different control question from the [53.311 kW sum of targeted caps](OCHRE_RELIEF.md). That allocation restricts particular sites. A single aggregate cap must protect against concentration at any sites. At the binding minute, checking all 55 pumps at 1 kW each would miss the violation.

## A fifteen-pump witness

At 09:28, set LOAD35, 37, 36, 23, 53, 50, 26, 45, 41, 40, 44, 38, 15 and 13 to 1 kW each. Add 830 W at LOAD11 and leave all other pumps off. These fifteen sites are on B. Keep every background load on its original profile. Bus 639B drops to 0.949997449445 pu against a 0.95 pu floor. With all fifteen at 1 kW it drops to 0.94978422 pu. The independent physical-voltage calculation at 40 digits agrees with both integer enclosures.

Thus any 14 pumps can run up to 1 kW each. Fifteen running together can fail. A count of fifteen alone cannot predict failure without knowing their locations and load levels.

## Why the aggregate guarantee holds

The [targeted checker](ochre_relief.py) already covers the other 1,439 minutes without any aggregate restriction. For 09:28 the [aggregate checker](ochre_coincidence.py) uses the same contraction and endpoint bounds, this time interpolating each pump from zero to 1 kW.

1. Enclose the full independent box, then bound each remaining low-voltage candidate's negative real component as an affine function of the 55 pump fractions. For a sum at most 14.825, its maximum uses the largest positive coefficients first. Only 639B remains unresolved.
2. Choose a tangent to the lower voltage circle near the trial dispatch. A true low voltage must lie on the low side of this tangent. Let the affine bound on the excess across this plane be G. A violation requires G ≥ 0.
3. For any upper bound F on a signed voltage coordinate, F + λG is still an upper bound at every violation for λ ≥ 0. Maximize each such affine expression under the same budget, taking the tightest bound across trial λ values. Intersect both signs of every coordinate with the old enclosure. After one contraction, the largest possible G is below −0.000002. This excludes the last candidate.

The tangent and multipliers are proposals. Integer support inequalities, including rounding allowances, decide the results. The calculation uses the original feeder, labeled voltage dependence and static one-minute power flows. It omits duration, electrical protection, rebound and the effect of control on comfort.

## Can measured schedules supply the fifteen-pump pattern?

Use the one-minute WPuQ records as **limits on requests** in this synthetic experiment. For each 2020 date, align 09:28 in Germany with the same 09:28 IEEE background. Treat each of the 36 available pump channels as one distinct single-phase customer and assume no pumps at the other 19 homes. A draw may be anywhere from zero to the lesser of its recorded watts and 1,000 W. Clip negative readings to zero. This translates three-phase meter totals into hypothetical rated-power caps. It does not replay the German wiring, actual power factors or measured voltages.

| Selection | Samples | All placements pass | A failure is possible | Unresolved |
|---|---:|---:|---:|---:|
| 09:28 Europe/Berlin, including summer time | 366 | 272 | 16 | 78 |
| 09:28 UTC instead | 366 | 277 | 17 | 72 |
| Every minute independently moved to the critical IEEE minute | 527,040 | 421,715 | 12,091 | 93,234 |

Only 28–33 channels have finite readings in a given minute. For the pass test, let each missing channel draw the full 1,000 W and round observed caps up to milliwatts. If the sum stays at or below 14,825 W, **every** assignment and permitted dispatch passes. For the failure test, use only present values. Fourteen readings of at least 1,000 W plus one more of at least 830 W suffice to place those homes at the fifteen sites above. Other pumps may stay idle. Rows between these tests are undecided.

All 16 local-time witnesses fall in January, February, November or December. The maximizing assignment can change each day. Of those 16 dates, two **pairs of dates** share enough of the same channels for this exact dispatch at the same sites. No triple does. This follows by taking channel-wise minima within every pair and triple and repeating the count test. Different violating dispatches on the same wiring remain possible. The counts are not a failure probability or evidence of actual curtailment.

[WPuQ v2.0](https://doi.org/10.5281/zenodo.5642902), Marlon Schlemminger, Tobias Ohrdes, Elisabeth Schneider and Michael Knoop, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [data paper](https://doi.org/10.1038/s41597-022-01156-1) describes 38 households, aggregation of ten-second readings and interpolation across gaps of up to a day. The 2020 minute archive contains 36 pump tables. Present samples can include interpolations. The [derived monthly counts](wpuq.csv) use all those tables and exclude the household and transformer channels.

## Reproduce

Use the [IEEE archive and dependencies](VOLTVAR_GLOBAL.md#reproduce) plus mpmath. From this directory run

~~~sh
python3 ochre_relief.py "$IEEE" --day
python3 ochre_coincidence.py "$IEEE" --crosscheck
~~~

For the [coincidence calculation](wpuq.py) download [2020_data_1min.zip](https://zenodo.org/records/5642902/files/2020_data_1min.zip?download=1) (2.58 GB, published MD5 `50314d55982ea7fb49f700184fc0cfb3`), extract it outside the repository and use Python with NumPy, h5py and time zone data. The script checks all Unix timestamps against the 2020 minute grid. It uses the HEATPUMP table's P_TOT in watts.

~~~sh
python3 wpuq.py /path/to/2020_data_1min.hdf5 | cmp - wpuq.csv
~~~

AI checks on 23 December 2026. A second extraction using HDF5 traversal, UTC-to-local conversion and sorted readings reproduced the two daily counts. Next test fixed wiring with simultaneous per-phase loads and a sustained control interval.
