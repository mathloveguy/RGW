# How much CO₂ would DTE need to transport and store?

**U-22168 · 20 December 2026 · [Decision comparison](DTE_CAPTURE.md) · [Regional storage evidence](DTE_STORAGE.md) · [Public comment draft](DTE_COMMENT.md)**

**Improving removal alone cannot reverse the filed fleet comparison at fixed dispatch.** In revised [A-15, portfolio 1](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=80) versus [proposed portfolio 2](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=87), proposed minus prior direct CO₂ is +6,749,730 tons over 2027–46. The two proposed combined cycles emit a combined 3,136,972 tons from 2035 onward. Even removing that entire residual and holding every other row fixed leaves **+3,612,758 tons**. This subtraction needs no capture assumption or conversion. Test [Blue Water](DTE_BLUE_WATER.md), annual dispatch and net purchases before claiming a system benefit. The comparison excludes upstream methane and imported-power emissions.

## A factor change in 2035

DTE describes a design above 90%. In the proposed plan, the ratio of printed CO₂ to carbon monoxide is 10,305,077 / 396 across the five operating plant-years before 2035. It is 3,136,972 / 2,411 over the next 24 plant-years. The latter ratio is 5.000% of the former. With a stable underlying CO₂/CO factor, that implies **95% modeled removal**. Shared spreadsheet assumptions can produce this result. It cannot establish actual equipment availability or geologic storage.

For each pollutant and period, intersect the intervals [(C−0.5)/(P+0.5), (C+0.5)/(P−0.5)] across individual printed CO₂ and pollutant pairs (C, P), omitting the upper bound for P = 0. Assume nearest-ton rounding and a constant ratio within each period. Divide the interval for 2035–46 by that for the earlier period. If the five other pollutants share the same change in the CO₂ factor, the common removal fraction must be within **94.9978%–95.0071%**. This is arithmetic conditional on constant factors. It has no statistical confidence interpretation.

I fitted pre-2035 CO₂-to-pollutant ratios of 15,600 (NOx), 146,250 (SO₂), 32,500 (PM), 26,000 (CO) and 58,500 (VOC) to portfolio 2. Divide the ratios by 20 starting in 2035. Dividing each printed CO₂ entry by its applicable ratio reproduces **145 of 145** pollutant entries to the nearest ton. Keeping all factors fixed gives 150/150 in portfolio 1, 90/90 in portfolio 3 and 87/90 in portfolio 4.

The three failures are localized to [high-load VOC on p. 105](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=105). The second post-credit combined-cycle row repeats fleet totals of 269, 257 and 329 tons for 2044–46 even though the other combined cycle contributes positive VOC. The factors suggest 17, 14 and 19. Retain the filed values and request the source cells. This inconsistency alone gives no evidence of a CO₂ error.

## Implications for delivery

If residual mass is 5% of gross, captured mass is 19 times residual mass. The two proposed plants would then require the following service, before any transport or storage losses. A-15 says tons. The basis is unresolved. The related [credit input on pp. 13–14](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=13) uses metric tonnes.

| Interpretation | 2035–46 captured Mt | Mean Mt/year | Lowest–highest year, Mt |
|---|---:|---:|---:|
| A-15 short tons | 54.070 | 4.506 | 4.101–4.901 |
| A-15 metric tonnes | 59.602 | 4.967 | 4.521–5.402 |

Portfolio 1 would capture 32,394,696 filed tons versus 59,602,468 in portfolio 2 at that rate. Each percentage point of lower removal in both portfolios raises their difference by 286,398 filed tons at identical fuel inputs within each plan. A shortfall confined to portfolio 2 adds 627,394 tons per point.

**If capture slips**, even an unchanged-output calculation must allow for auxiliary energy. [Stansell Q28](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=898) gives nominal net heat rate 6.50 MMBtu/MWh. [Q53–54](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=918) implies 8.42 with capture. Do not apply an additional 4% penalty to that net rate. With no capture through 2036, the published 563,955 residual tons would increase by 10.715 million tons at unchanged fuel input, or by 8.143 million at unchanged net MWh using 563,955 × (20 × 6.50 / 8.42 − 1). Extending to the end of 2039 gives 25.569 or 19.431 million additional tons. These are separate constant-input calculations. No estimate here includes changes to dispatch, imports, availability, taxes, permitting or the competing plan.

**Do not infer plant MWh from these factors.** [EIA's gas factors](https://www.eia.gov/environment/emissions/co2_vol_mass.php) of 116.65 lb or 52.91 kg/MMBtu and 8.42 at 95% would imply 9.690 or 10.681 TWh for the two units in 2045. But [A-2.5 line 20](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf#page=128) would require at least 12.844 TWh from them if the only other contributor is a continuously operating 138 MW cogenerator. This combination of assumptions fails. Obtain aligned scenario IDs, annual dispatched rates, qualifying energy definitions and conversion units. [A-2.7 p. 135](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf#page=135) distinguishes modeling cases.

## Reproduce

Run `python3 -B dte_delivery.py` with [pollutants](dte_pollutants.csv) and [filed values](dte_filed.csv). Rebuild from [the November 6 revision](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf) with `python3 -B dte_delivery.py --pdf /path/to/U-22168-0096.pdf --save /tmp/recheck`. The [script](dte_delivery.py) checks the PDF digest, invokes Poppler on pp. 80–108 and checks both main CO₂ series against the [separate extraction](dte_filed.py). An additional AI read of the four tables confirmed the factor counts, VOC exception and residual subtraction.
