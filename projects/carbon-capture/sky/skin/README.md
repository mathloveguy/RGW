# Reducing the heated mass of the enclosure

[Decision plan](PLAN.md) · [Annual model](skin.csv) · [Repricing](ledger.csv) · [Extrema](bounds.csv) · [Equipment prices](../purchase/README.md) · [Recovery constraint](../purchase/REUSE.md)

**A lighter insert and a higher heat-pump efficiency together reduce the stressed 7269 subtotal from $7.18/t to $6.50/t at $4/MWh with an illustrative equipment charge.** These are maxima across 16 modeled histories. This comparison changes the compressor accounting as well. It assumes a hypothetical material, an exceptionally cheap face, five years of no further decay and electricity available at the quoted price throughout operation. A real vacuum vessel or heater is still unpriced beyond the limited allowances below.

## Isolate each effect

Keep the [joint 400 ppm, 70% carbon-site challenge](../foil/README.md) and 33 µm metal heat capacity. Sweep only 600 J/(m² K) of wall per active projected area, compared with the earlier 2,400. An insulated insert might heat separately from its structural shell. The lower swept mass is an engineering target. The shell remains necessary. No additional heat leak, extra void, condensation or pressure loss is modeled. Demand is capped at 7 W per 10 g with thermal conductance set to 0.20 W/K for the duty and 1.20 W/K for the heating surface. The 30-second switching allowance, cold purge and plate cost treatment remain.

All 32 runs finish with the required annual gas recovery, no rejected discharge and no thermal fault. Comparing like for like at half of ideal efficiency with the original compression proxy, the lighter wall alone saves $0.132–0.188/t on 7269 and $0.159–0.253/t on 218 at $4/MWh. Credited output changes by −0.02 to +0.33% and +0.03 to +0.96% respectively. The main effect is the heat duty. No free heat is credited.

On each thermal time step with positive duty dQ, the surface temperature in kelvin is the bed temperature plus power divided by installed conductance. Take the source as ambient minus 5 K. The [meter](../bank/store.hpp) charges dQ times the larger of the inverse COP cap and (1 − T_source/T_surface) divided by the assumed efficiency fraction, with the original meter limited to unit input per heat. Annual COP is total heat divided by total work. These are four accounting rules on the same trajectory. No additional independent weather observations result. The columns below replace the original 82.65 kWh/t compression proxy with the [eight-stage, no-recovery calculation](../recovery/README.md) at 89.70 kWh per delivered tonne.

| Response | Heat pump fraction / COP cap | Annual COP | Cases ≤ $4 before pump purchase | Highest at $4/MWh | With foil every 5 y | At $12/MWh | At $4/MWh with pump capital |
|---|---|---:|---:|---:|---:|---:|---:|
| 7269 | 50%, uncapped | 3.08–3.19 | 15/16 | $4.09 | $4.34 | $9.31 | $6.72 |
| 7269 | 50%, 5 | 3.01–3.12 | 15/16 | $4.13 | $4.38 | $9.44 | $6.77 |
| 7269 | 60%, 4 | 3.41–3.52 | 16/16 | $3.92 | $4.17 | $8.82 | $6.56 |
| 7269 | 60%, 5 | 3.55–3.67 | 16/16 | $3.86 | $4.12 | $8.64 | $6.50 |
| 218 | 50%, uncapped | 3.13–3.47 | 13/16 | $4.22 | $4.42 | $10.43 | $7.57 |
| 218 | 50%, 5 | 3.07–3.38 | 10/16 | $4.26 | $4.46 | $10.59 | $7.62 |
| 218 | 60%, 4 | 3.50–3.74 | 15/16 | $4.02 | $4.22 | $9.83 | $7.37 |
| 218 | 60%, 5 | 3.63–3.96 | 16/16 | $3.96 | $4.15 | $9.58 | $7.29 |

The last column annualizes the reference $210.68 per kW thermal over 7,884 full-load hours and uses the original foil charge, as in the fourth numeric column. All other columns exclude heating equipment capital. Ownership assumes media at $0.30/kg replaced every five years, a $5/m² external face and index-value metal annualized at 7.5%. Intermediate figures are rounded. At $7.64/kg for two years and $30/m², the highest pre-purchase $12/MWh figures in the 60%, COP 5 rows rise to $43.51 and $36.98/t.

## A falsifiable coupon requirement

Hold $1/t out of $5 for unpriced services. In the 60%, COP 5 case **before pump purchase**, the remaining all-record allowance on 7269 is only $0.137/t. If spent entirely on one burden, it buys 4.78 mW of continuous standby per 10 g, or an effective loss coefficient of 0.339 W/(m² K), or pump equipment at $10.92/kW. For 218 the corresponding limits are 1.97 mW, 0.093 W/(m² K) and $2.91/kW. These alternatives compete for the same money.

Integrate positive bed temperature above ambient over the three thermal windows to obtain D in K s. With projected area A per dry kg and credited kg of carbon dioxide per dry kg m, the extra direct electricity is U A D / (3,600 m) kWh/t for loss coefficient U. A continuously powered 10 g module producing M kg per dry kg per year needs 8760/(10 M) kWh/t per mW. These are sensitivities at unchanged duty. Test temperature, surface power, condensation and isolation under actual cyclic pressure. If an actuator saturates, the production trajectory must be recomputed.

## Reproduce

The archived files suffice for repricing. From this directory run `python3 -B response_skin.py` and `python3 -B ../purchase/allowance.py`. To regenerate the 32 simulated years first, use a local scratch directory.

```sh
R="$(mktemp -d)"
python3 -B ../robust/series.py | awk 'NR==1 || $2==1' > "$R/foil.in"
c++ -O3 -std=c++17 -DDAC_INLET_PPM=400 -DRETAIN_CARBON=0.70 -DASSEMBLED -DFOIL_33 -DLIGHT_SKIN ../thermal/years.cpp -o "$R/skin"
"$R/skin" ../relay/validation.csv early choose store material < "$R/foil.in" > skin.csv
python3 -B response_skin.py
python3 -B ../purchase/allowance.py
```
