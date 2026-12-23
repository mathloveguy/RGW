# R20 · Partial inverter participation can be worse than none

At 230 V, testing the two fleet settings “all on” and “all off” would accept **1,000 W of net export per home**. A permitted mix of the same settings already fails at **704.70 W**. Even optimizing a common source for mixed participation leaves the guaranteed allowance below what full participation achieves at 230 V.

| Voltage response | Source magnitude | Passes all 1,440 minutes (W/home) | Fails (W/home) |
|---|---:|---:|---:|
| Independent fractions | 230 V | 704.69 | 704.70 |
| Full response only at positive generation | 230 V | 748.07 | 748.08 |
| All off | 230 V | 1,169.37 | 1,169.38 |
| [All on](VOLTVAR_DAY.md) | 230 V | 1,874.12 | 1,874.13 |
| Independent fractions | Best fixed setting | 1,617.73 | 1,617.74 |
| [All on](VOLTVAR_SOURCE.md) | Best fixed setting | 2,848.46 | 2,848.47 |

Use [the same benchmark day](VOLTVAR_DAY.md#model-and-thresholds), 55 independent real outputs, fixed 3,629.17 W active ratings and a 207–253 V instantaneous band at all 2,718 phase positions. At each inverter multiply the prescribed reactive power by an independent constant $g_i\in[0,1]$ for the solve. Demand and power factor are unchanged. A pass covers arbitrary such choices at each minute. It also covers any unknown participation pattern fixed for the whole day. A failure needs just one fixed pattern at one minute. The same brackets hold if gains are restricted to zero and one, since all failure examples use only these settings.

## The decisive minute

At 09:28 let every home on the listed generating phases reach its allowed maximum, including its load up to the rating. Other homes generate zero. Only the listed responding phases follow the voltage curve. At the optimized mixed setting the exact test source is 235.510970451206 V.

| Source | Generating | Responding | Position | Net caps (W) | Voltage at lower cap (V) | Voltage at upper cap (V) |
|---|---|---|---|---:|---:|---:|
| 230 V | A and C | A | 639B | 704.69 / 704.70 | 207.0000225–207.0000227 | 206.9999705–206.9999707 |
| 230 V | A and C | None | 639B | 1,169.37 / 1,169.38 | 207.0000158–207.0000159 | 206.9999841–206.9999843 |
| Optimized | A and C | A | 639B | 1,617.73 / 1,617.74 | 207.0000315–207.0000316 | 206.9999892–206.9999893 |
| Optimized | A | None | 604A | 1,617.73 / 1,617.74 | 252.9999502–252.9999504 | 253.0000168–253.0000170 |

Phase B already draws 35.822 kW of the 48.070 kW load. Reactive absorption on A can depress B through coupling. At the R17 allowance of 1,874.12 W and 230 V, let A alone generate and respond. The 639B voltage falls to **203.6568586–203.6568588 V**.

The high witness occurs **away from a customer connection**. In a separate AI reconstruction, 604A exceeded 253 V while the largest magnitude among the 55 customer ports was 252.915635 V to within one microvolt. The observation set matters even if all equipment is connected at those ports.

## Response only while producing

Suppose every inverter follows the full curve at **any positive gross generation**, including generation entirely used on site. At exactly zero generation it supplies no reactive power. The net limit improves by only 43.38 W over the arbitrary mix and remains 421.30 W below the all-off limit.

At 09:28 run all A and C homes except LOAD39, LOAD43 and LOAD47 at their maxima. The other 22 homes generate zero. These 33 responding inverters give **207.0000068–207.0000070 V** at 639B with 748.07 W of net allowance and **206.9999642–206.9999643 V** with 748.08 W. A separate power-flow reconstruction gives 207.000006894 V and 206.999964234 V. The upper example excludes every source through 230 V in 13 intervals.

The [checker](voltvar_producing.py) encloses a union at each home. One part has no generation and no response. The other has full response over the entire output interval, including zero for closure. The gain is fixed when solving for voltage. This avoids differentiating through the jump in output. Use the convex hull for each local bound. If the resulting relaxation cannot rule out a violation, repeat with a selected home fixed first to one part and then to the other. Only 09:28 needed splits, on LOAD39, LOAD43 and LOAD47. Every reused multiplier is checked again on the current set of vertices. The largest contraction bound over the 1,440 minutes was 0.590629.

## Continuous proof and checks

* In the [loaded current](VOLTVAR_DAY.md#verification) replace $E q(r)$ by $g_i E q(r)$. At fixed voltage and output the voltage-current pair is affine in the gain. Take the convex hull of the union of the two endpoint clouds at each port. This includes all independent pairs of output and gain. The derivative bounds enclose both endpoint gains on each droop piece. They bound the whole interval for each fixed choice of gains. Use the same integer self-map, uniqueness and conditional support checks for every minute. The passing claim concerns the solution in the certified box.
* When a few high-voltage possibilities remain, also bound both signs of the imaginary coordinate at each remaining wire under each possible violation. Take the union over surviving conditions before intersecting with the previous enclosure. A port angle alone can be too loose to exclude an overvoltage between homes.
* Apply [R19's all-branch source exclusion](VOLTVAR_SOURCE.md#why-no-fixed-magnitude-works-at-the-next-cent) to the upper-cap dispatches. At 230 V the first two low examples also rule out all smaller nonnegative settings in their respective models. For 1,617.74 W the low example rules out every setting through the specified source, and the high example every setting from there upward. Each example uses its own fixed mask. To pass, a single source would have to work for both. Use the actual 604A rows in the final high bound. The four proofs reject 12, 10, 12 and 12 source intervals respectively. Every larger cap includes the fixed examples.
* A separate AI audit reproduced all eight point voltages and the active-only failure with an independent network parser and root solver. It also checked the conditional wire argument and the high-side exclusion using Python integers.
* On 22 December 2026 fresh runs of the same proof code matched all 1,440 earlier rows per case after sorting by minute. The largest reported contraction bounds were 0.603363 for mixed response at 230 V, 0.546674 with response off and 0.718170 for mixed response at the best fixed source. All three maxima occurred at minute 566.

## Reproduce

Use the [pinned IEEE v2 ZIP](EUROPEAN.md#reproduce) and [global proof dependencies](VOLTVAR_GLOBAL.md#reproduce). The first command verifies the critical minute, witness enclosures and exclusions. The loop verifies the full day for mixed participation at 230 V, all off and optimized mixed participation. The final pair checks the producing-only rule. Optional `--start` and `--end` use inclusive minutes.

~~~sh
python3 projects/grid-envelopes/voltvar_response.py "$IEEE"
for mode in mixed off best; do
    python3 projects/grid-envelopes/voltvar_response.py "$IEEE" --mode "$mode"
done
python3 projects/grid-envelopes/voltvar_producing.py "$IEEE"
python3 projects/grid-envelopes/voltvar_producing.py "$IEEE" --day
~~~

[Checker](voltvar_response.py) · [Shared integer kernel](voltvar_support.cpp). This is a synthetic steady-state sensitivity test. It says nothing about actual device settings, stability during switching, accepted operating limits or avoided emissions.
