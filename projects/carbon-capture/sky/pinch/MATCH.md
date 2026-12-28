# A heat-matching screen for measured intervals

[Blank input](thermal.csv) · [Screen](match.py) · [Model bound](README.md) · [Laboratory scope](../proposal/REQUEST.md)

Use this small calculation to test a proposed passive recovery scheme before designing exchangers. Its result is a necessary heat balance for the streams supplied. It does not infer power savings, compressor staging or annual production. A high recovery ceiling alone is weak evidence. A low one can reject a design.

## What to record

Copy the blank table to a separate directory. Each row represents a nonnegative amount of heat on one side of the proposed exchange. Split a temperature ramp into intervals narrow enough to resolve the required approach. An integrated measurement in joules must use synchronized signed heat flow and elapsed time. Split sign changes at zero. Preserve raw synchronized readings, calibration files, initial and final inventories and the mapping of packet IDs to source channels.

| Column | Meaning |
|---|---|
| run | One common balance period and operating condition. Repeat IDs only within one pool that can exchange heat. Never mix different trials, scaling bases or hypothetical alternatives. |
| packet | Unique identifier within run. For spreadsheet use, choose plain identifiers beginning with letters. |
| side | demand for required heating or donor for heat available on cooling. Enter positive magnitudes on both sides. |
| coldest_C, hottest_C | Conservative minimum and maximum of the relevant heat exchange surface or fluid temperature in °C over the complete interval, including measurement error. |
| low_J, high_J | Conservative lower and upper joules for this interval. Use the same physical basis on both sides. |
| reviewed | YES only after independent review of channel alignment, uncertainties, stream completeness, sign, time basis and duplicate heat. A program cannot confirm the review. |

Do not count electricity twice as heating and as a recovered stream. Measure duty before internal heat returns, or reconcile those transfers to obtain the same boundary. A missing donor could falsely reject a design. Include an explicit zero-heat donor packet only after verifying there is no available donor. Resolve missing periods first. Keep measurement files away from the templates.

From this directory use Python 3.10 or newer and a new output filename.

```sh
python3 -B match.py /absolute/run/measured.csv /absolute/run/heat_limits.csv
```

## Why the bound holds

Grant lossless and unlimited storage to the listed donor streams over the selected run. At each approach Δ of 0, 3 and 6 K, put every demand at its lowest admissible temperature and heat, and every donor at its highest admissible temperature and heat. Shift donor temperatures down by Δ. For any threshold t, demands at or above t can be served only by shifted donors at or above t. Thus at least

    U = max(0, max_t [sum of lower demands ≥ t − sum of upper shifted donors ≥ t])

joules must come from elsewhere. The comparisons here refer to temperature. A descending scan evaluates this exactly for the relaxed table, including donors at equality. If quantities are divisible, use available donors from hotter levels first and pay each deficit as it occurs. A deficit already paid can cover its own shortfall at every lower cut. Cumulative purchases are the running maximum deficit. This shows sharpness for the relaxed matching problem. It does not ensure a real-time transfer.

Let actual demand be D in the positive interval [D_low,D_high] and donor upper supply be S_high. The passive share is at most the smaller of 1 − U/D_high and S_high/D_low, capped at one. Extra low-temperature demand can dilute the unmatched share, hence the first denominator uses the upper endpoint. These engineering screens use ordinary floating point. Keep conservative input margins, retain more digits than needed and hold any borderline result.

**Arithmetic illustration only.** Take 6 J required at 80 °C and 4 J at 40 °C. Supply 5 J at 84 °C and 5 J at 43 °C. At 3 K, at least 1 J of high demand is unserved. The passive fraction is at most 90%. At 6 K none of the 80 °C load is reachable, so at least 6 J is unserved. If the lower-temperature requirement could rise from 4 to 6 J, the 3 K unmatched amount remains at least 1 J and the share ceiling becomes 11/12. This is a synthetic illustration. It is not a measurement.

Compare any required useful fraction only on the same donor set, measurement period and heat-duty definition. A failure can justify measuring a new donor, changing release temperature or recomputing the gas cycle. Freeze the revised design separately. Do not use a bound on heat supplied as a measured efficiency or a net removal claim.
