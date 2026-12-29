# Can inexpensive soda ash displace a costly amine wall?

[Measured salt reference](https://ris.utwente.nl/ws/files/32523784/1_s2.0_S0009250918303427_main.pdf#page=4) · [Potassium comparator](../ambient/SALT.md) · [Mixture calculation](carbonate.py) · [Trade space](trade.csv) · [Coupon balance](recipe.csv)

**No simple carbonate substitution meets either wet-air target.** The raw soda ash costs about $0.18/kg on one large trade route. The obstacle is that forming two bicarbonates per additional CO₂ retains one water equivalent even in dry product crystals. An independent carbon-binding component can close the mass balance. At the published 8.8 wt% salt loading on activated carbon, even an optimistic combination with the project's E wall costs **$5.30/t for 218 or $5.40/t for 7269 in fill alone** under the stated lifetime and delivery assumptions.

The only suggested experiment is a separate, higher-loading salt coupon with a strict rejection test below. A successful coupon would justify a follow-up on hydration and release. The design and calculations here have not been tested in a laboratory.

## A bound that survives a change of hydrate

At 25 °C, 100 kPa, 80% RH and 420 ppm CO₂ in dry air, use the [project targets](../sites/README.md) per kg of complete dry medium. Reference the salt to anhydrous M₂CO₃ with M = Na or K. Count CO₂ relative to the carbonate already there. Count all water equivalents added above that same dry reference, including water now chemically incorporated.

    M₂CO₃ + CO₂ + H₂O → 2 MHCO₃
    M₂CO₃·hH₂O + CO₂ → 2 MHCO₃ + (h − 1) H₂O

The second line uses a signed water coefficient. With a sodium monohydrate, uptake can have zero net water exchange. With a potassium sesquihydrate it can **release** half a water. Both final states still contain one H₂O equivalent relative to dry carbonate. The same atom balance applies on reversal. A retained hydrate can reduce vapor pumping while leaving the rich inventory high. Include any starting hydrate in the water ledger, avoiding a second charge for the same water in a solution or hydrate assay.

More generally, let n, b and j be moles of original carbonate, final bicarbonate and final hydroxide. For a closed alkali inventory balanced by carbonate, bicarbonate and hydroxide, the remaining carbonate is n − (b+j)/2 by charge neutrality. Carbon added through those ions is (b−j)/2, and their hydrogen requires (b+j)/2 water equivalents. The difference is j ≥ 0. Hydrate, pore and solvent water add to that difference. This argument also covers mixed carbonate/bicarbonate double salts. It assumes no exchange of protons or charged sites with another material. Molecular CO₂ sorption, a second reactive surface, a non-water proton source or a different regenerated solid requires a separate balance.

| Screen | CO₂ min | H₂O max | Min dry Na₂CO₃ at full conversion to supply all carbon | Max fully converted Na₂CO₃ within water limit | Minimum carbon by another path, mol/kg |
|---|---:|---:|---:|---:|---:|
| 218 | 2.3613 | 1.6170 | 25.03 wt% | 17.14 wt% | 0.7444 |
| 7269 | 2.5115 | 0.4799 | 26.62 wt% | 5.09 wt% | 2.0316 |

The last column grants the second pathway zero water. Faster kinetics, pore dispersion or cheaper salt cannot erase this deficit.

## Direct-air evidence and its limits

[Rodríguez-Mosqueda, Bramer and Brem, Chemical Engineering Science 189 (2018), §§2.1, 2.6–2.7 and Figs. 3–8](https://ris.utwente.nl/ws/files/32523784/1_s2.0_S0009250918303427_main.pdf#page=4) wash-coated an activated-carbon honeycomb from water. Their more heavily loaded specimen contained 8.8 wt% anhydrous Na₂CO₃, enough for at most 0.830 mol additional CO₂/kg through bicarbonation. The study found monohydrate after preconditioning at 40 °C and 80% RH. In the lower-loading tests after exposure to 400 ppm CO₂ at 20 °C and 17 mbar water, diffraction showed both monohydrate and decahydrate alongside bicarbonate. Fig. 3 places uncoated carrier water uptake around 0.2 g/g or more toward 80% RH in humid nitrogen, roughly 11 mol/kg. That blank cannot stand in for simultaneous uptake on the coated sample.

[Figures 12–13 and §3.6](https://ris.utwente.nl/ws/files/32523784/1_s2.0_S0009250918303427_main.pdf#page=8) concern the high-loading material. After contact at 30 °C, 400 ppm CO₂, 11 mbar H₂O, the 65 °C air sweep released 0.07 or 0.10 mol/kg at 12 or 75 mbar H₂O respectively. A further 170 °C dry N₂ step completed regeneration. Greenhouse enrichment in an air sweep does not establish 74.5% integrated recovery, 99.5% dry purity or a dried 15 MPa product. Applying the generous lifetime and 75% delivery below to the two mild releases gives **$25.55 or $17.89/t** from purchased ingredients alone.

[Independent carbonate particle spectroscopy](https://www.sciencedirect.com/science/article/pii/S1001074219310897) observed monohydrate formation at 72% RH and deliquescence at 84.5% on humidification, with different transitions on drying. Those values are specific to that test. For a supported salt at 80% RH, determine phase history in both directions. [Potassium on carbon nanofibers](https://www.sciencedirect.com/science/article/pii/S2212982026003355) also suffered wet capacity loss, with solution formation and a sesquicarbonate intermediate. Neither study warrants assigning a unique hydrate to our proposed patch.

## Economic challenge with a second carbon pathway

Use China's 2025 exports to Korea for [disodium carbonate](https://wits.worldbank.org/trade/comtrade/en/country/CHN/year/2025/tradeflow/Exports/partner/ALL/product/283620) and [activated carbon](https://wits.worldbank.org/trade/comtrade/en/country/CHN/year/2025/tradeflow/Exports/partner/ALL/product/380210). Dividing value by shipment mass gives $0.183/kg and $1.018/kg, or $0.945/kg of ingredients at 8.8% salt. These are aggregate export unit values. They omit honeycomb fabrication, qualified grade, delivery and losses.

Allow physically separate zones so salt need never contact amine. Let s, a, e be the dry mass fractions of soda ash, carbon carrier and the already formed [favorable E wall](../factory/README.md), summing to one. Set r as the salt mass fraction limit within the salt/carrier zone. Let X be salt conversion and h the average hydration per unreacted carbonate. The exercise grants E all 3.93854 designated sites per kg at the [modeled $12.439/kg price](../factory/factory.csv). Its actual wet occupancy is unknown. Use zero carbon uptake by bare carrier except for the labeled sensitivity. The balances are

    s ≤ r(1 − e)
    C = s X / 0.10599 + e C_E + a C_A
    W = s [X + (1 − X)h] / 0.10599 + e W_E + a W_A
    P = 0.18284 s + 1.01803 a + 12.43931 e
    fill USD/t = 1000 P / (0.0440095 × 16000 × 0.75 × C).

W_A represents any additional water per kg of carrier in the coated zone. The 75% factor converts each cycle's loading to delivered carbon, distinct from feed recovery. Grant 16,000 equivalent cycles with no decay or salt migration. These favorable sensitivities omit all plant costs. Full conversion gives the best carbon and lowest water for any h ≥ 1. Assuming all unused salt remains dry can create an artificial price advantage from cheap ballast. The deliberately unrealistic dry-ballast rows in [the CSV](trade.csv) illustrate why the hydrate assumption matters.

For each case the code intersects the linear mass, loading and sorption limits. The objective is a ratio of affine functions with positive denominator, so a minimum occurs at a feasible vertex. The following scenarios give both carrier and E zero water unless indicated.

| Salt/carrier zone limit and state | 218 minimum fill $/t | 7269 minimum fill $/t |
|---|---:|---:|
| E only, all sites occupied | 5.98 | 5.98 |
| 8.8% salt, fully converted | 5.30 | 5.40 |
| 8.8% salt, full conversion plus 0.1 CO₂/kg carrier | 5.16 | 5.28 |
| 15% salt, fully converted | 4.19 | 5.18 |
| 15% salt, half converted and monohydrate remainder | 5.46 | 5.68 |
| 15% salt, full conversion, 10 water/kg carrier | 5.67 | 5.89 |
| No salt loading limit, full conversion | 2.43 | 5.18 |

**Independent check.** At full conversion with no water or carbon on the carrier and no water on E, let z = s/0.10599. Eliminating the mass fractions gives P = P_A + ρC − kz where ρ = (P_E−P_A)/C_E and k = ρ + 0.10599(P_A−P_s). Both water ceilings W* exceed P_A/k. Thus P/C ≥ ρ + (P_A−kW*)/C*, since z ≤ W*, C ≥ C* and the numerator of the correction is negative. The unrestricted optima attain equality. In that deliberately favorable calculation even the higher-carbon target costs $5.18/t for fill alone. Under 218 the first loading that reaches $5/t in fill alone is **10.73 wt% salt in the salt zone**. This threshold depends on the price, lifetime and saturation assumptions. If E merely attains its target loading, any positive share of a 15% patch having no extra carrier uptake brings total carbon below target.

## A constructive improvement and one inexpensive rejection test

**Try open, low-water channels with a separate salt washcoat.** Use a 40% E and 60% salt/carrier design on paper. Make only the cheaper zone first. Within that zone target 15 wt% salt by staged aqueous deposition onto an open carbon scaffold, drain the through-channels between coats and verify dry retained sodium after conditioning. Keep the two materials physically removable for separate regeneration and migration checks. Avoid estimating performance from the amount of solution charged. No support has been verified to meet the following requirements at the price used.

* The reference carrier had 0.12 mL/g of pores in the reported 2–300 nm range. At a [bicarbonate density of 2.1 g/cm³](https://chemicalsafety.ilo.org/dyn/icsc/showcard.display?p_card_id=1044&p_lang=en&p_version=2), converted 15% salt needs 0.133 mL/g carrier even with perfect packing. Select a scaffold with at least **0.266 mL/g accessible volume** to preserve half the loading volume for flow. Measure connected void, permeability, hydrate expansion and liquid migration. Crystal deposition outside those pores would require a channel-area check.
* In the proposed 9% salt, 51% carrier, 40% E assembly, full conversion still requires **3.781 mol CO₂/kg E**. Even at the E site ceiling, salt conversion must reach **92.56%** if the carrier contributes no carbon. With E holding 0.5 mol water/kg and residual monohydrate, the allowance for extra water is just **1.113 mol/kg carrier**. At 1 mol/kg extra carrier water and decahydrate remainder, the water constraint raises required conversion to **99.24%**.
* At the 218 carbon threshold the assembly costs $5.51/kg before salt-zone forming and **$4.42/t** in fill. Even granting free plant equipment, that leaves $0.58/t, enough for only 9.9 kWh/t at the [favorable $58.50/MWh electricity sensitivity](../energy/README.md). This is below the cost of even reversible compression from atmospheric pressure to the specified dense product in the same comparison. The 65 °C air sweep supplies no pressurized product.

**First test.** For a 50 mg assembly, test just 30 mg of salt/carrier containing 4.5 mg dry soda ash. Use a matched blank and the specified oxygenated air, temperature and humidity. Integrate inlet and outlet carbon and water from a traceable dry reference, include prehydration, detect carryover, and close the balance against rich mass and a separate release with residual solids assayed. Initial soda ash already contains **1.869 mg CO₂ equivalent**, larger than the required **1.729 mg new CO₂** on this patch. Net carbon gain must be distinguished from isotope exchange or decomposition of starting salt. If the upper bound on new carbon is below 1.729 mg or the lower bound on total water exceeds **1.457 mg**, reject this recipe even granting E full occupancy and zero water. An unresolved balance is inconclusive. Any survivor still needs the paired E test, intrinsic half-time at most 9.45 min for 218, repeated release, pressure drop, dry purity, integrated recovery and the [full plant boundary](../plant/README.md).

Run `python3 -B carbonate.py` for the trade table and `python3 -B carbonate.py recipe` for the coupon and analytic cross-checks. Only the Python standard library is required.
