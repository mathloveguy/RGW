# Replacing a solid plate with an edge-heated foil

[Decision plan](PLAN.md) · [Second challenge](JOINT_PLAN.md) · [Heat path](geometry.csv) · [Annual costs](quotes.csv) · [Adverse cases](joint_quotes.csv) · [Model](window.py)

**A conductivity coupon is worth testing, but the added equipment budget does not survive the combined challenge.** At $4/MWh and optimistic material and ownership charges, the highest fresh 7269 subtotal is $3.82/t when the raw metal is charged at a 7.5% annual rate. At 400 ppm with 70% carbon capacity it becomes $4.22/t. Reserving a dollar for omitted services now breaks a $5 budget. At $12/MWh the corresponding subtotals alone reach $8.81 and $9.71. There is no measured high-performance sorbent, contracted electricity price, foil assembly quote or verified removal.

## Heat and mass accounting

The assumed 100 µm plates in the [assembled case](../assembled/README.md) already cost about $0.356/m² of two-sided active surface **in primary aluminum alone**. The available allowances at the $5 / $4 / $1 comparison are $0.140/m² for 7269 and $0.033/m² for 218. At a metal price P, density ρ and thickness t, the cost per m² of two-sided surface is ρ t P/2. Support, scrap, insulation, rails, thermal expansion and seals are extra.

Use parallel strips across a 2 mm clear thermal gap s. Hold both edges of each strip at a common rail temperature. The strip runs along the air path of length L and has conductivity K. The heat to be supplied per unit one-sided sheet area is Pₕ s/V for coupon power Pₕ and active volume V. The steady one-dimensional solution under uniform consumption has center drop Pₕ s L²/(8 K t V) and mean drop two thirds as large. Add the idealized film and bed terms from the [slab calculation](../conduction/README.md).

    1/G = s²/(12 k V) + s/(2 h V) + s L²/(12 K t V) + R_joint.

The effective heat capacity of a foil is ρ c V t/s. The external face for the same active section grows by a factor 1 + t/s. Charge 2/(476 s) square metres of two-sided foil per kg. Preserve the prior 2,400 J/(m² K) active-face wall allowance and cold delays. Separate thermal sensitivity from installed price.

* [Matthey, Aluminum 1050 sheet](https://www.matthey.ch/fileadmin/user_upload/downloads/fichetechnique/EN/Al-99.5-1050_v25E.pdf#page=2) lists density 2,710 kg/m³, thermal conductivity 222 W/(m K) at 20 °C, specific heat 899 J/(kg K) at 25 °C, and a ±3 µm tolerance option around 30 µm strip. Check final temper, actual operating temperature, availability, oxidation, resistance to moisture and contact with the selected medium. This is an illustrative dimensional envelope.
* [IMF global aluminum via FRED](https://fred.stlouisfed.org/series/PALUMUSDA/) gives a 2025 average of $2,630.62308/t. The [USGS December 2025 survey](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/mis-202512-alumi.pdf#page=1) reports the annual LME ingot price as $1.19/lb. At 33 µm the index metal costs **$0.1176/m²** or $0.247 per dry kg of bed. The foil adds **0.845 J/K per 10 g**. These values do not price finished stock, conversion, lost yield, labor or a full thermal system.

At the thinnest 27 µm, k = 0.060 W/(m K) and h = 100 W/(m² K), ideal joints allow 1.216 W/K per 10 g on 7269. Against G = 1.20 the contacts, spreader, rail and fluid collectively have just **0.0112 K/W** left, equivalent to 89.4 W/K. The bed heating span before sheet variation is 2.78 K at 7 W, above the illustrative 2 K criterion. At k = 0.120 it is 1.39 K. Measure the full wetted assembly. Thin material may buckle or bridge the bed, and a three-particle gap can change both permeability and thermal contact. Do not use a free foil as a pressure boundary.

## Results at high installed conductance

Use the 0.20 W/K duty program at 7 W per 10 g with a variable heating surface at installed G = 1.20 W/K, no thermal store credit. The thickness upper endpoint is used in the thermal simulation. Carbon uptake coefficient is halved. All 64 histories pass the annual gas test without a rejected discharge. Results are maxima except where indicated. The 400 ppm and 70% changes act together only in the joint panel.

| Target | Inlet and carbon sites | Median kWh/t | Median / highest at $12 | Highest at $4 | Highest at $4 with foil every 5 y | Tariff ceiling after $1 reserve |
|---|---|---:|---:|---:|---:|---:|
| 7269 | 420 ppm, full | 610 | $8.21 / $8.81 | $3.82 | $4.04 | $4.29/MWh |
| 218 | 420 ppm, full | 664 | $8.73 / $9.43 | $3.89 | $4.07 | $4.15/MWh |
| 7269 | 400 ppm, 70% | 672 | $9.12 / $9.71 | $4.22 | $4.47 | $3.68/MWh |
| 218 | 400 ppm, 70% | 767 | $10.00 / $10.99 | $4.40 | $4.60 | $3.49/MWh |

In the limiting 7269 history, Daejeon 2025 at 0.003/s, the joint case uses 685.57 kWh/t with $0.835 face, $0.492 media and $0.152 foil per tonne. At $4/MWh, 4 of 16 histories for 7269 and 6 of 16 for 218 leave less than a dollar in a $5 budget. Even free foil does not repair the limiting joint case at that reserve. At 0.60 W/K the maximum joint subtotals rise to $4.32 and $4.52. In the fresh case the lower conductance leaves 218 just $0.0023/t over the reserve. Treat this as effectively exhausted.

At G = 1.20 and fresh 7269, $4/MWh, the limiting annual residual after reserving $1/t and buying index metal is just $0.184/t. This could cover at most **$2.45 per actual t/y** additional installed spending or **7.16 mW per 10 g** continuous extra electric load. The allowances are alternatives. Nothing covers a full set of auxiliaries unless they are specifically quoted. In the joint case the deficit motivates [recovery from compression](../recovery/README.md) and [reducing the mass cycled with the bed](../skin/README.md).

## Rebuild

From this directory with absolute scratch path R. The two scoring steps use the archived [fresh](foil.csv) and [adverse](jointfoil.csv) records. Only the scoring steps are needed to reprice.

```sh
python3 -B ../robust/series.py | awk 'NR==1||$2==1' > "$R/foil.in"
c++ -O3 -std=c++17 -DASSEMBLED -DFOIL_33 ../thermal/years.cpp -o "$R/foil"
"$R/foil" ../relay/validation.csv early choose store material < "$R/foil.in" > foil.csv
python3 -B window.py
c++ -O3 -std=c++17 -DASSEMBLED -DFOIL_33 -DDAC_INLET_PPM=400 -DRETAIN_CARBON=0.70 ../thermal/years.cpp -o "$R/jointfoil"
"$R/jointfoil" ../relay/validation.csv early choose store material < "$R/foil.in" > jointfoil.csv
python3 -B window.py joint
```
