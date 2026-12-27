# Can the 66 bar beds afford a separate pressure shell?

**The favorable shell estimate alone raises $5.537/t to $6.713/t before switching.** The earlier $5.787/t included $0.25/t for open items. Remove that allowance before adding hardware. This leaves $0.30271/t for all open costs, or $2.417m installed if none is needed for other operating costs. At 387,145 kg and 320 kg/m³, the 1,210 m³ bed can afford at most $1,998 per active m³.

[Calculation](model/vessel.py) · [Pressure, geometry and price cases](results/vessel.csv). Run `python3 -B model/vessel.py > results/vessel.csv`. Costs are November 2022 USD per tonne of original kiln CO₂ captured. Apply the same 8.84% fixed charge and 3.106% annual equipment burden to installed dollars at 954,035 t/y. Each additional $1m costs $0.12522/t.

## Separate outer vessels

Assume 24 vertical modules, each with all 12 sections inside one envelope. Give all cylindrical volume to the active bed. Count heads, omit extra volume for thermal surfaces and distributors. Add only 18% for setting, an optimistic transfer from the heat exchanger calculation. Exclude platforms, mechanical internals, isolation and switching hardware, instrumentation and fatigue qualification. If the thermal surface itself contains pressure, price that assembly once instead of adding this separate boundary.

| Absolute bar | Installed $m | Installed $/active m³ | Shell $/t |
|---:|---:|---:|---:|
| 15 | 3.28 | 2,708 | 0.410 |
| 25 | 4.67 | 3,863 | 0.585 |
| 35 | 5.93 | 4,900 | 0.742 |
| 45 | 7.10 | 5,867 | 0.889 |
| 55 | 8.21 | 6,789 | 1.028 |
| 66 | 9.39 | 7,764 | 1.176 |
| 70 | 9.81 | 8,111 | 1.229 |

This table holds inventory fixed. At 66 bar, purchase is $7.960m and setting $1.433m, costing $0.870/t capital and $0.306/t upkeep. Eight modules reduce the shell charge to $0.883/t. Forty-eight raise it to $1.450/t. An additional 6.9242% radial plenum volume at unchanged length gives $1.240/t. Only 80% active volume gives $1.381/t at the original aspect ratio.

## Check the mass and price

Use an optimistic 140 MPa effective stress index for an economic sensitivity. No allowable stress, construction dimensions or qualified design are inferred. Let h be differential pressure in MPa divided by this index. A longitudinal force balance on the pressurized cylinder requires at least 2 h times active volume in barrel metal under this cap. Apply the [IDAES SSLW vertical vessel model](https://idaes-pse.readthedocs.io/en/latest/_modules/idaes/models/costing/SSLW.html#SSLWCostingData.cost_vessel), option 1. Its mass proxy for each cylinder of volume V and length-to-diameter ratio A is 2 h V ρ (1 + h/2)(1 + 0.8/A). Set A = 3. For carbon steel at 0.284 lb/in³ the result is 105,141 lb per module. At 100 MPa, cost rises to $1.509/t.

With x = ln(weight in lb), purchase is exp(7.0132 + 0.18255 x + 0.02297 x²) times 1.67648. This converts CEPCI 500 to [annual 2022 index 816, Table 12](https://www.osti.gov/pages/servlets/purl/2566240#page=19), then adjusts by November / annual [BLS metal tank PPI](https://fred.stlouisfed.org/data/WPU1072), 317.907 / 309.472.

**Module count cannot rescue the reference curve at 66 bar.** Its log slope is below one over 1,000–920,000 lb. The cheapest pound therefore costs $1.889 at 920,000 lb. Even dropping heads and installation, the 883 t barrel minimum costs at least $3.678m or $0.461/t. The total reaches $5.998/t. This conditional bound excludes other cost curves, non-cylindrical enclosures and processes pressurizing less bed volume.

## Challenge with other prices

* [DOE Nexant, §2.2.3.2](https://www1.eere.energy.gov/hydrogenandfuelcells/pdfs/delivery_infrastructure_analysis.pdf#page=238) estimated $70,600 for 36,900 lb of fabricated SA516 steel in Q1 2006. Transfer its 120.7 MPa assumption, reprice by 317.907 / 165.633 and add 18% setting. This gives $1.594/t. A seamless high-strength alternative using 275.9 MPa and $2.75/lb gives $0.987/t even overlooking the original small-tube size restriction. Both are hydrogen storage analogies.
* [NREL 39943, Table 3-4, 101D](https://www.nrel.gov/docs/fy06osti/39943.pdf#page=44) lists two 1,100 psig, 600 °F design molecular sieve dryers for $51,375 total uninstalled. Their 66-inch diameter and 26-foot length imply 17.49 m³ each. Even 70 unchanged units add $0.522/t after repricing and setting. The heading gives 2002 costs but the text on p. 3-9 reports a 2005 update. Use both annual PPIs, 130.65 and 161.908.
* For an aggressive discount, take 2005 and the listed 52,000 lb as **each** vessel's weight. Normalize the mass curve at this price and weight, multiplying by 0.24851. Twenty-four larger shells now add $0.2923/t, leaving **$83,212 installed for every other item**. Taking the 2002 date or 52,000 lb as pair weight raises the charge to $0.362–0.575/t. Scope and cyclic duty are unverified. This low case is a stress test.

## Cycle demand and heat

At 23,191 cycles/year the 30-year vessel would see about **695,741 cycles**. Replacing the sorbent does not reset that count. [EIGA 210/23 §§6–7, 9](https://www.eiga.eu/uploads/documents/DOC210.pdf#page=13) describes 50,000–100,000 annual cycles for hydrogen adsorbers and addresses weld fatigue, corrosion and cyclic service analysis. It supplies no lifetime rating for this wet thermal duty.

The price screen assumes a thermally isolated shell. For a sensitivity, integrate [NIST TN 1681 Eq. 5.6a](https://nvlpubs.nist.gov/nistpubs/technicalnotes/nist.tn.1681.pdf#page=144) for structural steel from 34 to 145 °C. If the full 1,145 t followed the bed, 53.4 kJ/kg per cycle adds 1.486 GJ/t, or 0.0777 GJ/t with the same 94.77% recovery. That adds $0.339/t of heat alone and exceeds the existing direct-emission heat allowance at unchanged settings. Measure the actual shell temperature history and obtain a cyclic service assessment before relying on either extreme.
