# P6 · Can metering distinguish a solar hot-water fault from changing weather?

**Pump power alone missed the entire observable part of a valve closure.** On 14 sufficiently sunny days inside the incident, the solar system drew power but the exchanger showed little evidence of heat transfer. A rule using both fluid temperatures flagged all 14. It also flagged all eight qualifying days during a separate pump failure in an earlier year. Persistent warnings occurred only inside the two logged incidents.

The electricity comparison is less decisive. Per gallon, measured electricity fell **38.4%** across the valve repair. The weather screen rejected this comparison and every placebo date. A drop on the meter alone cannot quantify savings from this repair.

## Site and evidence

NIST ran a real, instrumented house in Gaithersburg, Maryland with simulated household activity. Solar collectors supply a glycol loop. An exchanger heats water in a preheat tank upstream of a heat pump water heater. The [equipment description and incident notes](https://pmc.ncbi.nlm.nih.gov/articles/PMC5865221/) and the two [NIST logs](https://pages.nist.gov/netzero/data.html#known-data-gaps-and-issues) identify a pump electrical failure on 24 August–3 September 2013 and a closed solar heat exchanger valve on 19 February–17 March 2015. The endpoints can include partial days.

The tests use Healy et al., [Year 1](https://doi.org/10.18434/T4/1503134) and [Year 2](https://doi.org/10.18434/T46W2X), with [data documentation](https://doi.org/10.6028/jres.122.014). The two releases cover different years at one site. Equipment and operating details changed between them.

## What would have warned an analyst?

Use hourly averages. Require 24 distinct local hours with complete irradiance and at least two bright hours, defined by collector-plane irradiance of at least 500 W/m². In **every** bright hour require nonnegative pump power, water temperatures in 0–100 °C and glycol temperatures in −40–150 °C. Mark other days unassessed. The same days are available to both rules.

- **Power** flags a day when no bright hour has at least 100 W of solar pump power.
- **Transfer** requires at least one bright hour meeting that power threshold with both a potable water temperature rise and a glycol temperature drop across the exchanger of at least 0.3 °C. Flag when no such hour exists.
- **Persistence** requires flags on consecutive assessed days at most seven calendar days apart. Count the second and each subsequent qualifying day. A cloudy or missing day supplies no vote.

The 2015 episode informed the rule. Thresholds were fixed before downloading the 2013–14 readings. The earlier incident type and dates were known. For the following scores, exclude both boundary dates and restart the sequence in each period.

| Period | Assessed / calendar days | Power flags | Transfer flags | Persistent transfer days |
|---|---:|---:|---:|---:|
| Year 1, strictly inside pump incident | 8 / 9 | 8 | 8 | 7 |
| Year 1, outside | 229 / 354 | 1 | 2 | 0 |
| Year 2, strictly inside valve incident | 14 / 25 | 0 | 14 | 13 |
| Year 2, outside | 222 / 338 | 1 | 1 | 0 |

[Chronological replay](transfer.py) also processes every day **without the incident dates**. Both first boundary dates flag, bringing the first persistent transfer warnings forward to **25 August 2013** and **20 February 2015**. This gives eight and fourteen persistent days, respectively. No persistent warning fell outside the episodes. Power alone still missed the valve incident. Of three isolated transfer flags outside the incidents, 18 July and 26 September 2013 coincide with logged sensor or plumbing work. The 28 May 2015 flag remains unexplained. Only 451 of 692 outside days were assessable. Unlogged issues are possible.

The check has a physical reason. In the paired windows below, 25 bright powered hours before restoration had a median water rise of 0.093 °C and median glycol inlet minus outlet of −20.949 °C. The 41 such hours after had medians of 1.633 and 4.864 °C. The internal potable-water volume channel was positive on eight of twelve pre days. Powered equipment and water movement can coexist with failed solar heat exchange. With a blocked loop a probe can read stagnant fluid. Differences alone do not measure heat flow. The independent Coriolis rate channels begin in June, after this incident.

## What would a bill comparison show?

[The fixed comparison](solar.py) uses 14 days each side of a seven-day exclusion, pairing days 21 days apart. For 17 March 2015 the windows are 28 February–13 March and 21 March–3 April. Drop the whole pair if either day is excluded. This removes 8 March (23 local hours with a counter reset) and 12 March (another valve event), together with 29 March and 2 April. No imputation.

| Retained service and weather | Before | After |
|---|---:|---:|
| Matched days | 12 | 12 |
| Hot manifold volume, US gallons | 817.54 | 816.46 |
| Heat pump water heater, kWh | 71.93 | 39.29 |
| Solar pumps including standby, kWh | 9.31 | 10.69 |
| Combined electricity, kWh | 81.24 | 49.98 |
| Mean daily collector-plane irradiation, kWh/m² | 3.04 | 4.43 |
| Mean outdoor temperature, °C | 1.33 | 7.45 |

Use each day's last cumulative counters. The apparent reduction is one minus the ratio of post to pre kWh per gallon. Summing the separate hourly average powers instead gives **38.56%**, close to **38.40%** from the counters. Both are based on the same instrumentation.

The [minute replay](service.py) matches all 24 end-of-day volumes and both electrical counters. Weight the manifold hot and cold temperatures by each increment of hot volume. The hot mean goes from 51.04 to 50.57 °C and the cold mean from 11.57 to 12.95 °C. Electricity per gallon-degree of temperature difference falls **35.39%**. Using the previous sample's temperatures gives **35.63%**. This service proxy cannot resolve within-minute variation, stagnant cold plumbing, end-use mixing or stored heat. It does not establish equal delivered service.

### Can a weather distribution rule rescue short comparisons?

We fixed the screen and dates after reading metadata and logs, before downloading meter values. Use 20 sham dates beginning 21 April 2015, stepping by 14 days while the windows fit. The same test applies to the real event. Require at least ten pairs and total volume within 5% of baseline. Then add a maximum absolute distance of 0.25 between the two empirical distributions of daily irradiation. Finally impose the same limit separately on daily mean air temperature. Use all retained days, with each day weighted equally in the distributions. The threshold is a screening choice.

| Screen | Sham dates retained | Absolute change ≥10% | Largest absolute change | Restoration retained |
|---|---:|---:|---:|---|
| Volume and day count | 20 | 12 | 83.67% | Yes |
| Also irradiation | 4 | 2 | 83.67% | No |
| Also air temperature | 0 | 0 | Undefined | No |

The **12 January 2016** placebo passes the solar-only addition exactly at 0.25. Mean irradiation is 2.16 versus 2.13 kWh/m² per day. Outdoor temperature falls from 5.99 to −2.40 °C and electricity per gallon rises 83.67%. On **21 April 2015**, volume alone would retain a 23.36% apparent saving. The windows overlap. These are real changes without the nominated repair, and cannot estimate an error rate. At the restoration itself the two distances are 0.417 and 0.500. Rejecting everything supplies no estimate of accuracy.

Across the whole second year the analysis excludes nine logged days (12 March, 30 May–1 June, 24 and 26 August, 20–22 October), two clock changes and two more incomplete days on 25–26 January 2016. The fault test uses its own observable-channel criteria to avoid excluding the very equipment events it examines.

## Reproduce

Download unmodified files into separate directories. Retain NIST's filenames. The scripts require Python 3.10+ and check input hashes.

| Directory | Files |
|---|---|
| year1 | [DHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2014-data-files/DHW-hour.csv), [SHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2014-data-files/SHW-hour.csv), [event log](https://s3.amazonaws.com/nist-netzero/Log_NZERTF_Year1_ForDataRelease.xlsx) |
| year2 | [DHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/DHW-hour.csv), [SHW-hour.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/SHW-hour.csv), [OutEnv-hour.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/OutEnv-hour.csv), [event log](https://s3.amazonaws.com/nist-netzero/Log_NZERTF_Year2_ForDataRelease.xls) |
| year2, optional service check | [DHW-minute.csv](https://s3.amazonaws.com/nist-netzero/2015-data-files/DHW-minute.csv), full file or byte range 0–75497471 |

From the repository root, with the directories above available, run

```sh
python3 projects/building-energy/solar.py year2
python3 projects/building-energy/transfer.py year1 year2
python3 projects/building-energy/service.py year2 year2/DHW-minute.csv
```

The logs are for inspection. The date lists are explicit in the scripts. Year 1 has an extra midnight row on 1 July 2014, outside its stated year. The replay omits that row. This AI analysis has no operator validation or measured impact. Two incidents on one apparatus cannot establish sensitivity, specificity or the suitability of the cutoffs elsewhere.

**Next test.** Freeze the warning rule on a second system with independently labeled incidents and normal pump cycling. Report missing coverage, delay and nonincident warnings. For attribution, obtain synchronized flow and temperature measurements on both sides and comparable tank states across the measurement boundary.

**PaSTS v2 adapted second-site check (`pasts_check.py`, 20 December 2026).** A `83.1 KiB` HTTP Range probe of Zenodo **version 2 (`10.5281/zenodo.25322190`, published 17 December 2026, CC BY 4.0)** found it keeps the `1,504,241,270 B` `PaSTS.zip` (`173` entries, `171` data files, `STORE`/`DEFLATE`, median compressed `4.72 MB`) unchanged while adding **`reannotations.csv` (`977,272 B`, MD5 `a8648ac4…b2d17`)**: `39,878` system-days across `83` systems (`train=30`, `validation=9`, `test=44`), with `35,585` fault-free `(0,0)`, `2,123` controller-flagged `(1,1)`, and **`2,170` engineer-relabelled missed-fault `(0,1)` days across `29` `test` systems** (`1→0`: `0`; only previously fault-free days were revisited, so missing labels remain).

Because PaSTS lacks irradiance and an evident water-side exchanger pair, the **unchanged NIST rule cannot run**. [`pasts_check.py`](pasts_check.py) instead freezes an **explicitly adapted physical rule** using PaSTS's own columns (`pwm`, `VF`, `TSV`, `TSE`, `TW`, `GE`, `datetime`; never reading `sto`/`diag`/`fst`/`Stat`/`Merk`/`reannotations`, checked against healthy `train` control `sys035` [`216 d`, `0` flags] — zero tuning on test systems) across **5 rule-selected systems** (`25.24 MB` compressed HTTP-Range-extracted, CRC-32 verified; `26.4 MB` total incl. probes/`reannotations.csv`; duplicate-summary `sys068` excluded): `sys035` (`train` clean control), `sys036`, `sys027`, `sys005`, and `sys037` (the 4 `test` systems hold `571 / 2,170 = 26.3%` of all engineer-missed `(0,1)` days, `390` original `(1,1)` days, and `390` fault-free days):

| System `[split]` (`ok / orig / miss`) | Rule 1: `flow` only (`P(VF≤0.1\|pwm>0)≥0.25`) `FA / orig / miss` | Rule 2: adapted (`flow ∨ night≥120m ∨ dT<0 ∨ TW∉(2,110)`) `FA / orig / miss` | Rule 2 delay (`all` / `miss` runs) |
|---|---|---|---|
| `sys035` `[train]` (`216 / 0 / 0`) | `0/144 (0.0%, un=72)` / `NA` / `NA` | `0/216 (0.0%)` / `NA` / `NA` | — |
| `sys036` `[test]` (`117 / 2 / 10`) | `0/100 (0.0%, un=17)` / `0/2` / `0/8 (un=2)` | `4/117 (3.4%)` / `0/2 (0.0%)` / **`0/10 (0.0%)`** | `0/6` / `0/7` |
| `sys027` `[test]` (`249 / 14 / 7`) | `0/236 (0.0%, un=13)` / `0/14` / `0/7` | `0/249 (0.0%)` / `0/14 (0.0%)` / **`0/7 (0.0%)`** | `0/10` / `0/5` |
| `sys005` `[test]` (`24 / 193 / 149`) | `0/13 (0.0%, un=11)` / `2/183 (1.1%, un=10)` / `0/146 (un=3)` | `1/24 (4.2%)` / **`141/193 (73.1%)`** / **`124/149 (83.2%)`** | `10/10` (`med 0d, max 2d`) / `23/25` (`0d, 2d`) |
| `sys037` `[test]` (`0 / 181 / 405`) | `NA` / `0/181 (0.0%)` / `0/405 (0.0%)` | `NA` / **`181/181 (100.0%)`** / **`405/405 (100.0%)`** | `1/1` (`0d, 0d`) / `31/31` (`0d, 0d`) |
| **Pooled 4 `test`** (`390 / 390 / 571`) | `0/349 (0.0%, un=41)` / `2/380 (0.5%)` / **`0/566 (0.0%)`** | **`5/390 (1.3%)`** / **`322/390 (82.6%)`** / **`529/571 (92.6%)`** | All `851/961 (88.6%)` vs Ctrl `390/961 (40.6%)` |

*(Adding `ΔGE ≤ 0` as `Rule 2b` yields `FA 6/390 (1.5%)`, `orig 323/390 (82.8%)`, `miss 529/571 (92.6%)`; pooling `sys035` gives `Rule 2 FA 5/606 (0.8%)`.)*

- **Parallel to NIST NZERTF:** just as pump power alone missed the NIST valve closure, `Rule 1` (`flow` only) misses **`100%` of engineer-missed days (`0/566`)** and **`99.5%` of original faults (`2/380`)**. Adding collector-loop thermal/runtime/sensor checks (`night_pwm`: `401/405` on `sys037`, `75/149` on `sys005`; `neg_dT = TSV−TSE < 0 °C`: `119/143` on `sys005`, `59/405` on `sys037`; `tw_bound`: `405/405` dead `TW = 0 °C` on `sys037`) lifts pooled `test` recall to **`88.6%` (`851/961`, `0 d` median delay)** vs the controller's **`40.6%` (`390/961`)**, with **`1.3%` (`5/390`)** test non-incident warnings.
- **Limits (no overclaiming):** pooled recall comes entirely from the **2 persistent-fault systems** (`sys037`, `sys005`); `Rule 2` catches **`0/10`** missed days on `sys036` (and raises `4` `neg_dT` warnings on unrevised days) and **`0/7`** on `sys027` (`0` warnings). Single manufacturer (`Ritter Energie / Paradigma`), non-independent controller base labels, `0→1`-only reannotation (false positives may include unrevisited true faults), **adapted** rule (not the unchanged NIST exchanger rule), AI check (not expert review or field validation). Run `python3 -B projects/building-energy/pasts_check.py --data-dir PASTS_SAMPLE_DIR` (`~6 s` offline).

**Out-of-sample validation of frozen `Rule 2` (`pasts_oos.py`, 20 December 2026).** With **zero threshold tuning** (importing `pasts_check.score_system` verbatim), we HTTP-Range-extracted the **12 strictly smallest non-duplicate** remaining relabelled `test` systems (`39,091,144 B = 39.09 MB` transferred incl. headers; `39,085,000 B` compressed payload `≤ 70 MB` cap; duplicate-summary `sys068 [=sys005]` and `sys065 [=sys054]` excluded; raw CSVs CRC-32 & SHA-256 verified, scored to compact JSON, and immediately deleted): `sys044`, `sys064`, `sys149`, `sys179`, `sys061`, `sys158`, `sys903`, `sys051`, `sys045`, `sys048`, `sys059`, and `sys007` (`2,362` days: `1,985 ok / 308 orig / 69 miss`). `sys045` is the **only** system among all 17 inspected (`16 test + 1 train`) with `TE` populated (`401,760` rows).

| Cohort (`systems`, `ok / orig / miss`) | `Rule 1` (`flow`) `FA / orig / miss` | Frozen `Rule 2` `FA / orig / miss` (`ALL`, macro `FA / orig / miss`) | `Rule 2` runs (`all` / `miss`) |
|---|---|---|---|
| **OOS-12** (`12`, `1,985 / 308 / 69`) | `3/1,656 (0.2%, un=329)` / **`169/299 (56.5%, un=9)`** / `4/68 (5.9%, un=1)` | **`148/1,985 (7.5%)`** / `211/308 (68.5%)` / **`17/69 (24.6%)`** (`228/377 = 60.5%`; macro `4.5% / 39.7% / 35.1%`) | `19/49 (38.8%, med 0d, max 20d)` / `12/40 (30.0%, med 0d, max 4d)` |
| **OOS-11** (excl. `sys007`, `1,550 / 261 / 35`) | `2/1,334 (0.1%, un=216)` / **`169/255 (66.3%, un=6)`** / `3/34 (8.8%, un=1)` | **`9/1,550 (0.6%)`** / `176/261 (67.4%)` / **`8/35 (22.9%)`** (`184/296 = 62.2%`; macro `2.0% / 36.5% / 35.9%`) | `17/46 (37.0%)` / `7/26 (26.9%, 0d)` |
| Wave 3b `ORIG-4` (`4`, `390 / 390 / 571`) | `0/349 (0.0%, un=41)` / `2/380 (0.5%, un=10)` / `0/566 (0.0%, un=5)` | `5/390 (1.3%)` / `322/390 (82.6%)` / `529/571 (92.6%)` (`851/961 = 88.6%`; macro `2.5% / 43.3% / 45.8%`) | `11/27 (40.7%)` / `54/68 (79.4%)` |
| **Pooled 16** (`16`, `2,375 / 698 / 640`, `29.5%` of `2,170`) | `3/2,005 (0.1%, un=370)` / `171/679 (25.2%, un=19)` / `4/634 (0.6%, un=6)` | `153/2,375 (6.4%)` / `533/698 (76.4%)` / `546/640 (85.3%)` (`1,079/1,338 = 80.6%`; macro `4.1% / 40.6% / 37.8%`) | `30/76 (39.5%)` / `66/108 (61.1%)` |

*(On `OOS-12`, the controller catches `308/377 = 81.7%` of `ALL` fault days vs `Rule 2` `228/377 = 60.5%`, and `Rule 2b (+zy)` adds `0` hits and `0` FAs while `zy` is unassessed on `601/1,985` ok days. Composite `Rule 2` has `un=0` everywhere, but individual sub-rules carry substantial unassessed coverage: in `OOS-12`, `flow` `un=329/1,985` ok and `neg_dt` `un=421/1,985` ok, `171/308` orig, `29/69` miss.)*

- **Three reversals exposed by out-of-sample testing:**
  1. **Wave 3b's `92.6%` missed-fault recall did not generalize:** on `OOS-12`, frozen `Rule 2` drops to **`17/69 (24.6%)`** missed `(0,1)` days (`8/35 = 22.9%` excl. `sys007`; `30.0%` of missed runs).
  2. **`Rule 1 (flow)` was NOT unimportant:** while `ORIG-4` had almost no flow faults (`0.5%` orig), on `OOS-12` **`flow` alone catches `169/299 (56.5%)` of `orig(1,1)` faults** (`sys059`: `142/194`; `sys045`: `23/29`) at `3/1,656 (0.2%)` FA; dropping `flow` (`R2-flow`) collapses `OOS-12` `orig` recall from **`68.5%` → `14.6%`** (`OOS-11`: `67.4%` → `3.8%`).
  3. **Uncalibrated `neg_dt < 0` breaks on baseline-offset systems:** **`sys007` produces `139/148 (93.9%)` of `OOS-12` false alarms** (`138` `neg_dt`, `1` `flow`; `32.0%` FA), because its daytime `med_day_dt` is chronically negative (`[p10, med, p90] = [−4.22, −2.55, −0.50] °C` on FA days even while `GE > 0` on `138/139` days). Dropping `neg_dt` (`R2-neg_dt`) cuts `OOS-12` FA from **`7.5%` → `0.4%` (`8/1,985`)**, while `OOS-11` sits at **`0.6%` (`9/1,550`)**.
- **What frozen `Rule 2` misses (post-hoc descriptive taxonomy; `sto`/`diag`/`fst`/`Stat`/`Merk` never used for prediction, numeric codes unnamed in PaSTS metadata):** across `52` missed `OOS-12 (0,1)` days (`94` pooled), non-exclusive modes are: low-duty-cycle pumping (`day_pumped < 30`, `neg_dt` silently unassessed: **`26/52 = 50.0%`**, `34/94 = 36.2%` pooled), sub-threshold no-flow (`5%–24.9%`: **`21/52 = 40.4%`**), sub-threshold `night_pwm` (`30–119 min`: **`18/52 = 34.6%`**), transient negative-`dT` spikes masked by the daily median (`med ≥ 0, min < −10 °C`: **`10/52 = 19.2%`**, and **`37/97 = 38.1%`** of missed `OOS-12` `orig` days / **`74/165 = 44.8%`** pooled), collector overheating (`TSA1 > 120 °C`, unchecked by `Rule 2`: **`4/52 = 7.7%`**, `13/97 = 13.4%` missed `OOS-12` `orig`), and days silent across all 6 physical indicators (**`10/52 = 19.2%`**, `35/97 = 36.1%` missed `OOS-12` `orig`; top unnamed `diag` codes on missed `OOS-12 (0,1)`: `'14'` [`30`], `'4'` [`26`], `'7'` [`24`], `'10'` [`5`]; `13/52` empty `diag`). Run `python3 -B projects/building-energy/pasts_oos.py --oos-json ... --orig-json ... --reann ...` (`~0.13 s` offline, byte-identical).
