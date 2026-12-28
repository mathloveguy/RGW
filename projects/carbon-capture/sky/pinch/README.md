# What if the recovered heat is too cold?

[Screen measured streams](MATCH.md) · [Annual run](year.csv) · [Temperature bins](heat.csv) · [Single cuts](best.csv) · [Price weights](weights.csv) · [Checked bounds](verified.csv) · [Scoring](certificate.py) · [Energy-only case](../purchase/REUSE.md)

**Measure the temperature difference needed for real heat transfer before paying for recovery.** At $4/MWh, 400 ppm, 70% carbon sites and the lighter 7269 insert, a conditional lower bound exceeds $5/t when passive transfer requires a 6 K approach. With a 3 K approach and stage outlets at most 150 °C it leaves at most $0.0073/t for all other expenses. These are calculations for one difficult year. Price and measurement uncertainty greatly exceed the last digits.

## Fixed service

Select Daejeon 2025 at 0.003/s, the limiting record of the [earlier bound](../purchase/REUSE.md). This retrospective selection tests a necessary condition for an all-record design. The [annual trajectory](../skin/skin.csv), gas path, bed, uptake, release pressures, 90% availability and other priced charges remain fixed.

- At 1.20 W/K per 10 g the surface temperature equals bed temperature plus signed heating power divided by conductance. The [thermal meter](../bank/store.hpp) uses the modeled end of each 3 s interval. Round heating temperatures down and cooling temperatures up to whole degrees to favor matching.
- Use the 51 pressure nodes and [1,275 compression edges](../recovery/README.md) from 1 atm to 15 MPa. Each edge starts and ends at 25 °C. Assign cooler heat to the **hot** endpoint of each fluid enthalpy bin. Temperatures above 131 °C merge there. Even this bin can serve all sinks because the hottest rounded demand is 104 °C. Admit one to eight pressure increases. A separate case caps stage outlets at 150 °C. The relaxed 1,000 °C cutoff admits the entire grid and conveys no equipment rating.
- Give bed cooling and compressor fluid heat free, lossless storage with no timing limit, even across the year boundary. Allow passive transfer to any sink at least Δ K colder. Exclude motor, vacuum, adsorption and other donor heat, active upgrading and outside heat. Ignore exchanger and storage costs. **Purchased heat is supplied at demand time.** A system buying heat earlier in warmer weather needs a separate comparison.
- Allow direct electric heating with zero capital or heat pumps at 60% of ideal COP capped at 5. The source is ambient minus 5 K. Each heating step receives the cheaper option. With kelvin temperatures and the [reference equipment charge](../purchase/README.md), use

      e = max(0.20, (1 − T_source/T_surface)/0.60)
      c = min(4, 4 e + 75 × 210.68 / 7,884).

  Spreading the pump duty across 7,884 full-load hours minimizes required capacity. Round c down in $0.02/MWh steps. Column vj in heat.csv holds kJ/kg dry medium at j/50 dollars per MWh. These assumptions include a specific temperature-dependent efficiency schedule. A cheaper source or more efficient machine changes the result.

## A bound that can be checked without an optimizer

Let sink j need q_j kWh/t at temperature T_j. Donor i can supply at most d_i kWh/t at S_i. Choose any nonnegative, nondecreasing function λ on the integer temperature grid, zero below it. Every feasible matching satisfies

    1,000 × purchased heat cost per tonne
        ≥ Σ_j q_j min(c_j, λ(T_j)) − Σ_i d_i λ(S_i − Δ).

Split each demand into purchases and transfers. A purchased unit pays at least the lesser of its price and its weight. For a passive unit the demand weight cannot exceed the donor weight since T_j ≤ S_i − Δ. Subtracting even unused donor weight preserves the inequality. This explains the favorable rounding above.

Place each compressor edge's negative donor term together with its electricity. Set D(0,0) = 0 and other zero-stage entries infinite. For electrical work w and rejection d in kWh per credited tonne, use

    D(k,v) = min over u < v of D(k−1,u) + 4 w_uv − Σ_i d_uv,i λ(S_uv,i − Δ).

Every path into v has a last edge. Each preceding edge returns to 25 °C, so the current pressure suffices for the fluid state. Take the least D(k,50) over k = 1,…,8. Add the demand and bed terms, divide by 1,000, then add fixed auxiliary and ownership costs. This is a lower bound for every path, including a mixture. The minimizing path need not attain the bound.

[screen.py](screen.py) checks single-step price schedules. [weights.py](weights.py) searches for stronger weights with a linear program. It adds constraints for minimizing paths as needed. [certificate.py](certificate.py) rechecks the saved monotone weights and computes the path minimum independently of the optimizer. The proof needs neither LP convergence nor optimal weights.

## Results at $4/MWh

| Minimum approach | Relaxed compressor | Outlets ≤ 150 °C | Maximum remaining at $5 with outlet limit |
|---|---:|---:|---:|
| 0 K | $4.8394 | $4.8888 | $0.1112/t |
| 3 K | $4.9424 | $4.9927 | $0.0073/t |
| 6 K | $5.0394 | $5.0908 | −$0.0908/t |

For 3 K and 150 °C add $2.02003 fixed charges, $3.28975 weighted demand and $0.43194 compressor work. Subtract $0.36638 for cooling and $0.38259 for compressor rejection. Even if all additional operating costs vanish, at most $0.097 per tonne of annual output remains for equipment at 7.5%. A lower bound below $5 cannot prove feasibility. A second AI check examined the proof and the distinction between stored donor heat and purchased heat. Independent engineering review is open.

Measure hot and cold temperatures simultaneously with signed heat, parasitic power, time and uncertainty over the whole cycle. Test the approach across the load range. Price external rails, thermal storage, exchange area, peak compression and conditioning. Changing useful release temperature, co-desorption, storage or equipment prices calls for a new calculation.

## Reproduce

Run `python3 -B certificate.py` here with the archived ledgers. To search again run `python3 -B weights.py` with NumPy and SciPy first. To regenerate the selected trajectory use a local scratch directory from here.

```sh
R="$(mktemp -d)"
python3 -B ../robust/series.py | awk 'NR==1 || ($1=="daejeon_2025" && $3==0.003 && $9==7269)' > "$R/in"
c++ -O3 -std=c++17 -DDAC_INLET_PPM=400 -DRETAIN_CARBON=0.70 -DASSEMBLED -DFOIL_33 -DLIGHT_SKIN -DPINCH_AIR ../thermal/years.cpp -o "$R/pinch"
"$R/pinch" ../relay/validation.csv early choose store material < "$R/in" > year.csv 2> heat.csv
python3 -B screen.py
python3 -B certificate.py
```

Use the same floating point build for screen.py's exact comparison with the original row. Reconcile compiler differences independently. Step size, quantization and the assumed operating law are part of this model.
