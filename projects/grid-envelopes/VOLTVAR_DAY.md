# R17 · Five-minute means can conceal the feeder's limiting minute

On the [IEEE European LV feeder](https://ieee-pes-data-sharing.org/datasets/detail/4e38bf3e-d4b3-480c-83e4-167b7bf5dece), **a 3 kW net export limit at every home fails at five of 1,440 minutes**. It passes on all 1,436 overlapping five-minute mean demand profiles, for every allowed dispatch at those means. All 55 inverters producing their allowed maxima together pass at every minute. A partial combination drives a different phase below 207 V.

The largest uniform net export limit for the entire benchmark day lies between **1,874.12 and 1,874.13 W per home**. With a common limit on gross inverter output instead it lies between **2,108.44 and 2,108.45 W**. The lower endpoints pass and the upper endpoints fail. [Changing only five customer limits](VOLTVAR_ALLOCATION.md) preserves more of the original allowance.

The [additional heat-pump test](OCHRE_ADDITIONAL.md) also finds a missed low voltage at 09:28 with 1 kW of additional demand per home, under a separate source and voltage band.

## The missed minutes

Use the source's one-based minute labels, 00:01 through 24:00. On all 21 A homes plus LOAD18 and LOAD33 on C, use the maximum output allowed at that minute. Let the other 32 homes produce zero real power. These example voltages need not be the worst possible. All bounds below are rounded outward.

| Minute | Time | Total load (kW) | Observation | Enclosed voltage (V) | Tested uniform net limit passing all choices (W) |
|---:|---|---:|---|---|---:|
| 567 | 09:27 | 44.963 | 639B | 205.7470273–205.7470274 | 2,500 |
| 568 | 09:28 | 48.070 | 639B | 203.3218413–203.3218415 | 1,874.12 |
| 620 | 10:20 | 36.349 | 899B | 206.1270231–206.1270233 | 2,500 |
| 621 | 10:21 | 34.453 | 899B | 206.7933038–206.7933039 | 2,500 |
| 622 | 10:22 | 34.563 | 899B | 206.8415444–206.8415445 | 2,500 |

At 09:28, phase B draws 35.822 kW of the 48.070 kW. The total demand peak of 57.358 kW at 09:26 passes at 3 kW. Checking only the peak would miss the limiting imbalance.

With only A generating at maximum, the first three minutes in the table still fail. At 10:21 and 10:22, all eight patterns turning whole phases on or off pass, with minima above 207.1145 and 207.1598 V. Turning on just the two additional C homes is enough to cross the lower limit.

## What averaging changes

At 09:26–09:30 give each of the same 23 homes its **smallest** allowed generation across those five minutes. Hold that wattage constant throughout. The other homes stay idle. At 639B the five voltages round to 208.375, 205.820, **203.397**, 207.977 and 210.926 V. Solving with the same generation and mean household demands gives **207.400 V**. The net cap is respected at every minute. The discrepancy requires no change in generation.

If the same homes instead track their individual maxima each minute, using both the mean generation and mean demand gives 207.2426364–207.2426365 V. Averaging the inputs preserves customer energy over the window while losing the extremes. This is a comparison of steady-state solves at different input resolutions. It says nothing about a protection device or a voltage standard's own averaging convention.

| Window width | Profiles tested | Start minutes admitting a violation at 3 kW |
|---|---:|---|
| 1 minute | 1,440 | 567, 568, 620, 621, 622 |
| 2 minutes | 1,439 | 566, 567, 568, 620, 621 |
| 3 minutes | 1,438 | 566, 567, 620 |
| 4 minutes | 1,437 | 566, 567 |
| 5 minutes | 1,436 | None |
| 15 minutes, aligned | 96 | None |

For widths one through five use every contiguous window without wrapping. Quarter hours start at minutes 1, 16, 31 and so on. Apply the 23-home example at the **mean loads** for each failure, adding LOAD19 at maximum for four minutes starting at 567, where 639B is only 206.9969867–206.9969869 V. Five minutes is the first width with no failing window here. No monotonicity across widths is assumed.

## Model and thresholds

Use the archive's single day of 55 household active demands, with lagging power factor 0.95 and constant complex power. Replace the source setting by a modeled 230 V open-circuit magnitude. Check 207–253 V instantaneously on all 906 buses and three phases. Keep the [zero-demand experiment's](VOLTVAR_GLOBAL.md) active rating $E=3{,}629.17$ W fixed while changing limits. The inverters remain connected and control reactive power even at zero generation. The largest modeled apparent power is below 4.04 kVA. This assumes sufficient capability, with no apparent-power clipping.

For demand $L_i$, net allowance $C$ means $0\le P_i\le\min(E,L_i+C)$. A gross limit $G$ gives $0\le P_i\le\min(E,G)$. Choices are independent. For a mean demand, the same net formula contains every feasible mean output because the minimum of a constant and an affine function is concave. No solar availability, ramping, switching delay, current limits or forecast error are modeled.

At minute 568, the 23-home pattern at the corresponding upper limits with partial LOAD19 gives both strict failures.

| Limit (W) | Gross LOAD19 generation (W) | 639B voltage (V) |
|---|---:|---|
| 1,874.13 net | 646.42 | 206.9999855–206.9999856 |
| 2,108.45 gross | 851.18 | 206.9999941–206.9999943 |

The lower endpoints pass continuously at minute 568. All other minutes pass with a net limit of at least 2,500 W, which also covers every output under 2,108.44 W gross. These are nested boxes at fixed rating, so the witnesses exclude all larger limits of the corresponding type.

## Verification

Use the [global proof's](VOLTVAR_GLOBAL.md) rotated voltages, source matrix and local convex hulls. Replace the scale by $H=15{,}000$ VA. With $z_i=r_i e_i$, lagging load ratio $h=\sqrt{39}/19$ and the same signed reactive absorption curve $q$,

$$
j_i=\big[(P_i-L_i)+\mathrm i(hL_i+E q(r_i))\big]\,e_i/(H r_i).
$$

Scale the matrix by $H/230^2$. The derivative formula uses $(P_i-L_i)/H$, $(hL_i+Eq)/H$ and $E q'/H$ in place of $f,q,k$. Include both endpoints of an outward interval for $h$. The existence and uniqueness check covers the whole 3 kW box before reducing any limits or enclosing a particular dispatch. Only the high-voltage solution in the certified box is claimed.

* At the reciprocal tangent vertex for $[a,b]$, the reactive droop term is $(q(a)+q(b))/(a+b)$. Across the allowed domain the normalized active magnitude is at most 1, reactive magnitude below 0.448, reciprocal radius at most $1/0.7$ and direction norm below 1.078. Current components remain below two. The 32-unit rounding pad covers direction error, the one-unit power factor ratio interval and integer division.
* A violation $|z|\le0.9$ requires $\Re z+t\,\Im z\le0.9\sqrt{1+t^2}$ for any chosen $t$. The code tries a slope from a candidate dispatch, rounds the right side up and checks the linear inequality with the same three-unit coefficient allowance as the upper chord. The integer dual support test either excludes the violation or tightens the conditional port bounds. HiGHS and floating-point approximations only suggest multipliers.
* Load arithmetic uses integer centiwatts. Window sums multiply rating, cap and scale by the window width, so the mean involves no rounding. The script checks the original archive hash. A separate AI review used the [independent network parser](eu_replay.py) and a root solve in volts and amperes to reproduce the critical failures and both five-minute comparisons. It checked 275 local derivatives across all droop pieces. It did not repeat the universal sweeps.

## Reproduce

Use the [pinned IEEE v2 ZIP](EUROPEAN.md) and the [global proof dependencies](VOLTVAR_GLOBAL.md#reproduce). Set IEEE to the archive path. From the repository root, the first command checks all listed failures, the phase patterns, both critical passing endpoints and the tight five-minute case. The second checks the full table, including every passing box. Numbered modes run the passing cases at just that width. The full check takes roughly two CPU hours on the test machine.

~~~sh
python3 projects/grid-envelopes/voltvar_day.py "$IEEE"
python3 projects/grid-envelopes/voltvar_day.py "$IEEE" --mode all
~~~

[Source](voltvar_day.py) · [Integer kernel](voltvar_support.cpp) · [Allocation study](VOLTVAR_ALLOCATION.md) · [Source choice](VOLTVAR_SOURCE.md) · [Mixed response](VOLTVAR_RESPONSE.md). These are model and AI verification results. A real feeder would need matched loads, inverter settings and voltage observations. No safe operating instruction, adopted limit or emissions change follows from this test.
