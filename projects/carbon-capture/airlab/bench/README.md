# A ten-minute rejection test for graft E

[Sample preparation](../sites/LAB.md) · [218 target](../../sky/materials/joint.csv) · [Calculator](screen.py) · [Synthetic decisions](synthetic/results.csv) · [Error budget](synthetic/budget.csv)

**An intrinsic 218 response on 50.00 mg needs at least 59.034 µmol CO₂ by 567.18 s after a clean, monotone step from zero.** The modeled 218 response needs equilibrium CO₂ ≥ 2.361344975 mol/kg, total H₂O ≤ 1.616980805 mol/kg and intrinsic CO₂ half-time ≤ 9.452968174 min. If uptake by that time is below half the minimum equilibrium amount even after uncertainty, at least one carbon requirement fails. No exponential fit or equilibrium extrapolation is needed for this rejection. A slow apparatus can mimic a slow material.

## One specimen and two stopping points

1. After [chemical identification and dry screening](../sites/LAB.md), take an intact washed E wall targeting 200 µm dry thickness, made by grafting ethylenediamine on [B90 precursor, Tables 1–2](https://www.mdpi.com/2073-4360/13/16/2721). This graft is proposed. Weigh the complete dry specimen including permanent supports. Bound residual carbon, moisture, counterions and free amine. Follow the lab review and containment conditions in that protocol. Keep hydrolyzed precursor as a material control. Charge all its uptake to the medium if present in E.
2. Establish carbon-free, oxygenated air at 25 °C, 100 kPa and 80% RH. Precondition the wall to stable hydration. Step to 420 ppm CO₂ **dry basis** at the same humidity and temperature. Water already present counts. Use 8 actual L/min along both faces as a starting point. The [ideal gas calculation](../../sky/assay/sizing.py) gives 132.10 µmol CO₂/min entering. At the target exponential rate, initial removal is 8.66 µmol/min or 6.55%.
3. Bracket the step with synchronized bypass and inert displacement blanks through the complete train. Independently inject a known deficit near 59 µmol over the timing window (19.85 ppm mean at this flow) and check recovery. Retain raw wet and dry flows, gas compositions, wall temperatures, pressure, timestamps and pre-step baselines. Use a tracer to measure separate line delays and dispersion. Require dense sampling across the switch. The calculator starts at the corrected inlet step.
4. **EARLY** can stop after 10 minutes if the time bracket fits. Set `timing_ok=YES` only with a defensible bound on the difference between corrected cumulative wall uptake and intrinsic uptake at 567.18 s. Check monotonicity, actual peak depletion ≤ 10%, heat and [transport](../compact/TRANSPORT.md). Compare a higher flow and separately a thinner wall if needed. Bound remaining bias including internal diffusion. Without that evidence, continue directly to the endpoint. An apparent delay alone cannot reject intrinsic kinetics.
5. **FULL** continues to a supported plateau. Bound remaining change by longer holds and approach from the other direction. Weigh the corrected in-place gain from the original **dry** state. At a predeclared operational release endpoint, measure net carbon in the selected cut and diverted streams and all released water including condensate. Independently quantify both species remaining on the specimen by diagnostic recovery and residual assay. Correct purge input, free gas, transfers, buoyancy, entrainment, leaks and sample loss. Challenge recovery with known inventories near 118.07 µmol C and 80.85 µmol W on a blank train. The wet targets correspond to 5.196 and 1.457 mg. Measuring ±2 µmol water from *uptake flow subtraction* over 90 min would require resolving 2.7 parts per million of 0.737 mol incoming water. Recovery avoids that large subtraction.

## Record one row per specimen

Copy the headers [records.csv](records.csv) and [trace.csv](trace.csv) to a run folder. Join on `source,id`. Use `MEASURED` or `SYNTHETIC`, one unique ID and stage `EARLY` or `FULL`. Keep a separate [audit record](audit.csv) with conditioning history, tolerances, calibrations and release settings. All errors are simultaneous absolute bounds except the fractional gain term. The following are design allowances, **not achieved instrument performance**.

| Fields | Units and proposed bounds |
|---|---|
| `sec,dry_mol_min` | Increasing seconds from 0 through at least 567.18 s plus clock error, measured dry inlet mol/min |
| `loaded_umol_min,blank_umol_min` | Separate signed CO₂ deficits, each inlet dry mol/min × inlet dry ppm minus outlet dry mol/min × outlet dry ppm after delay correction. Align on the same time grid. |
| `mass_mg,mass_err_mg` | 50.00 ± 0.05 mg whole dry wall |
| `zero_ppm,gain_frac,fixed_umol` | ±0.10 ppm combined drift on dry feed, ±0.005 relative error on corrected differential, ±0.20 µmol total remaining integration error at any cutoff including sampling, baseline and unmatched hold-up |
| `clock_s,transport_umol` | ±2 s common origin, [±3.60 µmol transport allowance](TRANSFER.md). Leave both empty if timing is unreviewed. |
| `gain_mg,grav_err_mg` | Corrected in-place wet gain ±0.020 mg, including uncertainty in the dry reference |
| `C_cut,C_divert,C_left,err_C_each` | µmol CO₂, each channel ±0.25 µmol |
| `W_out,W_left,err_W_each` | µmol water, each channel ±1.0 µmol |
| `eq_C,eq_W` | Further endpoint-to-equilibrium uncertainty including tail and condition mismatch, ±0.50 µmol each |

Use YES or NO for `common_ok` (identity, mass, conditions, blank and gas balance reviewed), `timing_ok` (step 4), `endpoint_ok` (step 5 including complete species recovery). Leave `endpoint_ok` and every field from `gain_mg` onward empty for EARLY. Missing evidence means NO. The script checks input structure and sampled depletion. Incomplete mandatory numeric fields invalidate a run. It cannot verify a review. Keep synthetic and measured files separate.

```sh
python3 -B virtual.py new_examples
python3 -B screen.py new_examples/records.csv new_examples/trace.csv > replay.csv
python3 -B screen.py run/records.csv run/trace.csv > run/results.csv
```

## How to read a result

Integrate loaded minus blank flux r by trapezoids, interpolating the final segment. Time is in minutes. Bound error in µmol by zero_ppm × integrated dry moles + gain_frac × trapezoids of |r| + fixed_umol. `A_lo,A_hi` use the earlier and later cutoff allowed by the clock, then widen by transport_umol. `gas_lo,gas_hi` and `blank_umol` cover the full recorded period. For EARLY, reject if 2 A_hi < 2.361344975 × lower mass in mg. Otherwise hold.

For FULL, intersect gas CO₂ with the sum of three carbon channels. Sum both water channels. Project the intervals through the measured mass constraint, gain in µg = 44.0095 C + 18.01528 W with amounts in µmol. Empty intersection means **indeterminate**. Expand the surviving amounts by equilibrium uncertainty. Divide by the same dry mass interval to obtain `C,W` in mol/kg. `C_out,W_out` are operational releases, `C_cut` the selected portion. They estimate working and useful amounts only if repeated endpoints, losses and purity support those interpretations.

* **REJECT** if no simultaneous match exists in these bounds. Rate alone fails when 2 A_hi is below even the lower equilibrium carbon amount. Without timing review only the equilibrium pair can reject. For the joint check cap equilibrium carbon at 2 A_hi when valid. The highest compatible recorded carbon minimizes the water required by the gain. Even this favorable pair needs a common dry mass ≥ minimum equilibrium water / 1.616980805 and ≤ maximum equilibrium carbon / 2.361344975.
* **PASS_SCREEN** requires every retained bound to clear the three thresholds, including 2 A_lo ≥ upper equilibrium carbon amount. All other cases remain **INDETERMINATE**. Compare unrounded values.

## Virtual checks only

[Generator](virtual.py) uses exponential responses with a decaying plus constant blank sampled every 30 s. The 90 min endpoints serve only these synthetic cases. For the timing error the budget uses the steepest exponential slope in the clock bracket. At the target rate the [nominal budget](synthetic/budget.csv) gives ±4.54 µmol near 567 s, so a central reading below about 54.44 µmol could reject. Use the actual integrated bounds for decisions. A **relative** three-second blank mismatch costs 6.61 µmol at full inlet concentration. The synthetic mismatch gives A_hi = 63.55 with that allowance and would falsely reject at 56.94 without it. Spending the entire 0.20 µmol fixed budget on unmatched delay permits only 0.091 s.

In the [examples](synthetic/results.csv), the slow ten-minute trace rejects at A_hi = 56.70 µmol and becomes indeterminate without transport review. The fast specimen passes with 2.49–2.55 mol/kg equilibrium carbon but releases only 1.95–1.98 mol/kg operationally. Its wetter twin releases the same 0.38–0.42 mol/kg water yet fails at 2.00–2.10 total. A 0.35 mg closure error holds the test. The mass conflict case requires ≤ 49.98 mg for carbon and ≥ 50.02 mg for water.

A pass justifies [independent lots and response fitting](../sites/LAB.md). It cannot establish cyclic working capacity, product quality, lifetime or cost. A miss applies to this specimen and the specified 218 response.
