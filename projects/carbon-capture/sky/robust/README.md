# Does the decision survive a different inlet or a damaged bed?

[Plan](PLAN.md) · [All histories](results.csv) · [Ranges](summary.csv) · [Matched differences](comparisons.csv) · [Controller](../thermal/years.cpp)

**The two-pressure intervention still saves on the measured-duty proxy. A damaged bed can nevertheless miss product purity often.** In the reduced-capacity case 844 of 57,027 discharges on A split fail dry purity. The unaltered bed under the same 420 ppm conditions has no such event on the split. Keep an independent product assay and do not let annual averages overrule off-specification gas.

## Perturb one assumption at a time

1. Replace 420 ppm dry in the air parcel with 400 ppm. All inlet, outlet, exposure, fan and production histories are recalculated. This matches only the feed concentration in [the reference](../physics/README.md).
2. At 420 ppm retain 70% of initial carbon sites for the entire year. Recompute equilibria, binding energies, transient transfer and cycle lengths. Keep all affinities, rate parameters and separate water sites. On A, the associated water follows carbon occupancy. The initial A lean value remains 0.064 mol/kg with the usual inventory debit. Hypothetical initial conditions use the adjusted equilibrium formula. The perturbation is a static capacity sensitivity, without a decay law. Never infer calendar life or cost of damaged media from it.

Hold controls fixed at the [chosen pressures](../choice/README.md). Each arm sees eight hourly weather years and two release rates. The original, 400 ppm and impaired panels have 64 records each. All qualify under the annual gas-credit convention. The [assembled challenge](../assembled/README.md) is separate. These internal scenarios are not held-out site trials.

## Existing resin A

| Inlet and capacity | Split range, USD/t | O minus H, USD/t | Rejected discharges O / H | Median split productivity change |
|---|---:|---:|---:|---:|
| 420 ppm, full | 70.22–98.54 | 1.80–4.26 | 24 / 0 | reference |
| 400 ppm, full | 71.40–100.76 | 1.74–4.26 | 33 / 0 | −3.59% |
| 420 ppm, 70% | 90.51–120.55 | 1.83–5.60 | 1,214 / 844 | −13.20% |

The impaired O and H cases each have six annual records with at least one rejection. The worst H year rejects 4.70% of discharges, and the least dry quality observed is 99.420%. Use 99.5% as a necessary dry screen for **each** credited discharge. Count work, feed and time without delivering off-spec gas. Annual H recovery remains at least 75.38%. The [controlled protocol](../proposal/PLAN.md) would hold a campaign after even one such failure. Cost rankings alone are insufficient.

## Prospective material responses

At $12/MWh, $0.30/kg for five years, $5/m² and the original 6/1.5 kPa tracked heating program, no store. The tariff is the highest common one compatible with a $5/t subtotal before omitted equipment.

| Response | Condition | Median / highest USD/t | Median output change | Tariff, USD/MWh |
|---|---|---:|---:|---:|
| 7269 | 420 ppm | 8.28 / 8.80 | reference | 6.02 |
| 7269 | 400 ppm | 8.35 / 8.88 | −3.97% | 5.92 |
| 7269 | 70% capacity | 9.11 / 9.62 | −7.73% | 5.37 |
| 218 | 420 ppm | 8.86 / 9.57 | reference | 5.63 |
| 218 | 400 ppm | 8.92 / 9.65 | −3.57% | 5.56 |
| 218 | 70% capacity | 10.14 / 11.09 | −11.97% | 4.90 |

The selected synthetic curves have zero rejected discharges in these runs. That is a model result. Higher productivity in some weather compensates partly for impaired capacity by reaching the termination rule earlier. At low ownership cost 7269 is cheaper in every comparison. At $7.64/kg, two years, $30/m² and $12/MWh, 218 is cheaper throughout. At the higher ownership prices and $30/MWh 218 wins all sixteen in either fresh panel but only ten of sixteen in the impaired panel. Do not guarantee its ranking without measuring degraded yield and energy together.

## Reproduce

Run here with an absolute scratch directory R. The last command alone uses the archived [400 ppm](matched.csv) and [impaired](impaired.csv) histories.

```sh
python3 -B series.py > "$R/robust"
c++ -O3 -std=c++17 -DDAC_INLET_PPM=400 ../thermal/years.cpp -o "$R/common"
"$R/common" ../relay/validation.csv early choose store material < "$R/robust" > matched.csv
c++ -O3 -std=c++17 -DRETAIN_CARBON=0.70 ../thermal/years.cpp -o "$R/impaired"
"$R/impaired" ../relay/validation.csv early choose store material < "$R/robust" > impaired.csv
python3 -B score_robust.py
```
