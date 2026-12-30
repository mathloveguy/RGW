# How much CO2 does the sea take up when the alkalinity already carries carbon?

31 December 2026. AI calculation with [`carbonate.py`](carbonate.py), not expert-reviewed. Tags as in the parent notes.

**A model's "realized efficiency" multiplies the net air-sea exchange, after the material's own carbon is subtracted.** The [hybrids note](../../hybrids/README.md) already did this. The [waters note](../README.md) said costs rise "more for carbonates" when uptake is incomplete, which is wrong: gross cost rises by the same factor for every material.

## Derivation

Add alkalinity A that carries dissolved inorganic carbon C to surface seawater that is in balance with the air.

1. At constant pCO2, seawater holds `eta = dDIC/dTA` more carbon per unit of alkalinity (0.847 at 18 C). The final extra carbon is `eta*A`, of which C came with the material, so **equilibrium uptake from air = eta*A - C**.
2. That quantity is also the carbon deficit D on day one. Gas exchange is driven by D, and mixing carries D away from the surface. Neither depends on whether D came from much alkalinity with some carbon or little alkalinity with none. So for small additions **uptake(t) = f(t) * (eta*A - C)**, with the same f for every material.
3. Ocean models add carbon-free alkalinity, so their efficiency is `eta_model = f*eta`. Hence **f = eta_model / eta**, and uptake = `(eta_model/eta) * (eta*A - C)`. Writing `eta_model*A - C` is wrong: it assumes that all of C outgasses even from water that has sunk.

**What the sources say.**

- [He & Tyka 2023](https://bg.copernicus.org/articles/20/27/2023/bg-20-27-2023.pdf), Eq. 1, define efficiency as the DIC gained at time t divided by the alkalinity added. It is a "unitless molar ratio" measured against a reference run without the addition. They add "pure alkalinity", such as an NaOH solution. Most sites plateau at 0.6-0.8 after 3-4 years; at 10 years most lie at 0.65-0.80 [S].
- [Tyka et al. 2026](https://bg.copernicus.org/articles/23/4943/2026/bg-23-4943-2026.pdf), Eqs. 7-11, treat alkalinity additions as equivalent to DIC removals, with a deficit that decays in proportion to itself [S]. Step 2 follows from this. Neither paper simulates a carbonate feedstock; that extension is ours [D].

**Numerical check.** A nonlinear mixed-layer model with permanent sinking, tuned so NaOH realizes 0.65, gives shares f of 0.768 (NaOH), 0.767 (Na2CO3), 0.775 (NaHCO3) and 0.765 (trona) [D].

## Equilibrium uptake, mol CO2 per mol

S = 35, pCO2 = 420 uatm, alkalinity 2,300 umol/kg [D]. Negative means release to air.

| Material | 5 C | 11 C | 18 C | 25 C | t/t at 18 C |
|---|---:|---:|---:|---:|---:|
| NaOH | 0.896 | 0.874 | 0.847 | 0.819 | 0.932 |
| Ca(OH)2 | 1.791 | 1.747 | 1.693 | 1.637 | 1.007 |
| Mg(OH)2 | 1.791 | 1.747 | 1.693 | 1.637 | 1.279 |
| CaO | 1.791 | 1.747 | 1.693 | 1.637 | 1.330 |
| Na2CO3 | 0.791 | 0.747 | 0.693 | 0.637 | 0.288 |
| NaHCO3 | -0.104 | -0.126 | -0.153 | -0.181 | -0.080 |
| Trona | 0.687 | 0.621 | 0.540 | 0.456 | 0.106 |
| CaCO3, if it dissolves | 0.791 | 0.747 | 0.693 | 0.637 | 0.305 |
| Ca(HCO3)2 | -0.209 | -0.253 | -0.307 | -0.363 | -0.083 |
| Olivine (Mg2SiO4) | 3.583 | 3.495 | 3.386 | 3.275 | 1.060 |

**Constants.** Mole columns: Mehrbach K1 and K2 refitted by Dickson and Millero 1987, Lee 2010 boron. Tonne column and check: Lueker 2000, Uppstrom 1974 boron, as in both parent scripts. Both: Weiss 1974 K0, Dickson 1990 KB, DOE 1994 KW. Coefficients were typed from memory [U]; the two sets agree within 0.001 per equivalent. They rest on the same Mehrbach measurements, so this checks the code more than the data.

**Comparisons.**

- Both notes' yields per tonne are confirmed.
- [Campbell et al. 2026](https://eartharxiv.org/repository/view/12053/), Table 1, at 11 C: NaOH 0.870, Na2CO3 0.740, NaHCO3 -0.130 [S] match ours. Trona 0.770 does not (ours 0.621). It exceeds the soda value even though the added bicarbonate is negative. Their own parts sum to 0.610 mol, or 0.119 t/t. The printed 0.156 t/t also disagrees with 0.770 mol, which is 0.150 t/t [D].
- Renforth & Henderson 2017: could not open (403).

## Effect on costs

Hybrids, soda brine best case [D]:

| Treatment | $/net t | with arsenic treatment |
|---|---:|---:|
| f = 0.80 (hybrids ledger) | 8.3 | 34 |
| f = 0.71 to 0.94 (plateau 0.6 to 0.8) | 9.0-7.3 | 38-29 |
| f = 0.80, sea at 25 C | 8.9 | 37 |
| Wrong rule, 0.65 on alkalinity only | 16.3 | 77 |

Waters: its rows assumed full equilibration and never used the wrong rule. At f = 0.80 the alkaline effluent goes from $6-25 to $8-31, slag from $7-31 to $9-40, and purchased soda ash from $720-890 to $995-1,354.

**Limestone in rivers is different.** If its CO2 is taken up in the river, only later outgassing at sea depends on f. The net is 0.695 mol per mol at full equilibration and 0.756 at f = 0.80, so incomplete exchange does not raise its cost. This holds only if the river CO2 would otherwise have reached the air.

## Limits

- f = 0.80 is an assumption within the modeled range, not a measurement. If a site's low plateau comes from warm water (low eta) rather than sinking, f is higher but `eta*A - C` is smaller; carbonates then lose more than NaOH. The 25 C row shows the size.
- Over centuries sunken water resurfaces and f moves toward 1.
- Linearity weakens for large local doses: eta is 0.840 for +425 umol/kg. Carbonate precipitation is not included.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Slag costs quoted from the waters note.** The $7-31 ($9-40 at 0.80) is superseded. Ground slag in a power-station or steelworks outfall is now rebuilt at about $168 central (range 122-332; $191 with the time charge) and $39 favorable (33-83; $44), not $86 and $32 ([cooling-water variant](../../replication/reconcile_slag/README.md#the-cooling-water-variant)).
- **Costs quoted from the waters note.** The effluent cost ($6-25, or $8-31 at 0.80) is replaced by central / best $68 / 31 at 20,000 t a year, $19 / 10 at 100,000 and $6.4 / 3.6 at 500,000 ([effluent rebuild](../../replication/effluent/README.md)).
- **The counting rule holds.** The [river-fines rebuild](../../replication/riverfines/README.md) confirms 0.68-0.695 mol of CO2 per mole of limestone dissolved, on the reading that counts CO2 kept from leaving the river. Counting only CO2 that crosses from air to water, the figure is zero in a river that stays supersaturated.
- **Soda-brine costs.** The table takes $8.3 from the hybrids ledger, which assumes $2 per tonne for monitoring. Published prices give $3.2-5.1 at 1 Mt/y ([mrv](../../mrv/README.md)), so each row without arsenic treatment rises by about $1.4-3.5 [D]. The accounting rule and the ratios between rows do not change materially.
- **No site.** The $8.3 brine case has no known location ([soda_lakes](../../evidence/soda_lakes/README.md)); the cheapest large source on paper is $30. The accounting rule here is unaffected.
