# Can porous polyvinylamine afford four amines per captured CO₂?

**It can supply the nitrogen. The harder question is whether adjacent groups on two chains stay close enough in humid air.** A proposed thin-walled polyvinylamine (PVAm) network contains 18.63 mol of free primary amine per dry finished kg. To reproduce either earlier equilibrium target in the model below, about **86% of opposed repeat positions** must remain geometrically usable, in addition to the assumed chemical conversion. Its illustrative medium and fan alone cost **$6.48/t** at 16,000 cycles. There is no measured $5/t result.

[Reproduce with Python 3](vinyl.py) by running `python3 -B vinyl.py`. Inputs, balances and scenario outputs are in the script. The two numbered responses below are hypothetical specifications at 25 °C, 80% RH, 100 kPa and 420 ppm dry CO₂, giving 40.935 Pa CO₂. All reported loadings here use mol per dry kg unless indicated.

## What changes relative to a grafted diamine?

[Baker et al., ACS Applied Polymer Materials 6, 14278–14282](https://doi.org/10.1021/acsapm.4c02641) report water-based preparation of crosslinked porous PVAm, stable uptake of 1.3 mmol/g at 400 ppm and low-temperature regeneration. The accessible abstract supports those points. It does not establish simultaneous humid water loading, concentrated-product pressure, a regeneration heat or a lifetime for this design. Even the reported carbon uptake reaches only 55% of 218. Its mechanism need not use four N.

Under the **conditional** four-N mechanism, each event occupies a diamine on each of two chains. The earlier [B90-E proposal](../sites/grafts.csv) offers 3.939 accessible diamines/kg, hence at most **1.969 CO₂/kg**. Even the ideal B90-E row offers only 2.631 such events/kg before allowing for incomplete equilibrium filling. Adjacent PVAm units supply a primary–primary N–C–C–C–N spacing. Tacticity and the absence of a secondary amine make direct transfer of an isolated tether's binding energy unjustified.

An inert scaffold can erase the PVAm advantage. [A grafted polyethylene film](https://doi.org/10.1021/acs.iecr.7b00862) reached 48.6 mg/g under pure CO₂ at 25 °C and 1 bar at a reported 108% graft yield. If that yield is 1.08 kg of poly(N-vinylformamide) per kg support before hydrolysis, complete conversion gives `x = 1.08/0.071078` mol repeats and `1 + 0.043069 x` kg finished film. Even perfect four-N use permits only **2.296 mol/kg**. The minimum graft levels just to inventory the requested CO₂ would be 113% and 126% for 218 and 7269, with no losses or unoccupied sites.

## Build a porous wall using the hydrolysis salt as a removable template

Test a cast network with **4 wt% frame**, graphene oxide (GO) at 3% of the dry network polymer mass and 95 mol% hydrolysis of N-vinylformamide (NVF) units. Target one trimesoyl chloride (TMC) junction per 100 original repeats, consuming three primary amines. A [PVAm–TMC membrane precedent](https://www.sciencedirect.com/science/article/pii/S0011916411010381) establishes interfacial amidation in a related copolymer. [PVAm films with GO, Figs. 8–9](https://www.mdpi.com/2077-0375/9/9/119) show micrometer-scale sodium formate inclusions and the effect of purification. Combining the two functions and preserving open channels after extraction are proposals.

Per dry kg, the ideal net feeds are **1.439 kg NVF, 0.794 kg NaOH equivalent, 53.8 g TMC, 28.0 g GO and 40.0 g frame**. Hydrolysis and neutralization remove 1.308 kg sodium formate, 35.5 g NaCl and 10.9 g reaction water. The balance assumes complete monomer incorporation, no TMC hydrolysis, no retained salts and neutral free amines. Check formamide, amidine, bound amide, free amine and ionic residues separately. Total nitrogen cannot verify this ledger.

1. Cast the partially hydrolyzed polymer with dispersed GO on a sparse rib frame. Compare retained hydrolysis salt during casting against the same polymer desalted before casting. In the first arm, seek connected salt-rich lamellae opening to both gas faces. Crosslink the polymer phase through both faces and extract salt and solubles. Compare with a GO-free porous control. Dense TMC skins, trapped salt, GO segregation, soluble interior and shrinkage are explicit failure modes. Qualify reaction heat, exposure, emissions and wash recovery separately before synthesis.
2. At an assumed 1.20 kg/L solid density and [1.92 kg/L crystalline sodium formate](https://pubchem.ncbi.nlm.nih.gov/compound/Sodium-formate), the formate could occupy 0.681 L alongside 0.800 L of polymer and GO. Complete replacement of those crystals by connected void without shrinkage gives **46.0% porosity**. In a lamellar idealization a 0.30 μm polymer ligament then needs a 0.256 μm salt gap. Micrometer-scale crystals alone do not establish this geometry. Measure wet and dry cross-sections, pore connectivity and extractable organic carbon before counting internal area.
3. Compare the controls under oxygen-containing air at fixed CO₂ pressure, including 60% and 80% RH. Measure both species simultaneously, with pressure sweeps around 7–10 Pa and 41 Pa. Use a matched patch thinner than the ligaments to test an intrinsic limitation. Extend cycling only after mass closure, acceptable water uptake and concentrated-product recovery.

## Count competing binding arrangements

A repeat is a free amine with probability `p = 0.95 − 0.03 = 0.92`. After counting the residual formamide and crosslink mass there are `n = 20.248` mol repeats/kg. Idealize opposed chains as two parallel sequences. An aligned position is usable with probability `r = g p²`, where g is the fraction with suitable geometry and exposure. Assume independent positions, fixed during equilibrium. Each carbon occupies two consecutive usable positions. Overlapping placements cannot both be occupied.

A run of k usable positions occurs with density `(1−r)² rᵏ` per position. For carbon fugacity approximated by pressure P, set `z = K P`. Either the last position is vacant or a bound carbon ends there, so

```text
Z₀ = Z₁ = 1
Zₖ = Zₖ₋₁ + z Zₖ₋₂
q(P) = (n/2) (1−r)² Σₖ rᵏ z d ln Zₖ/dz
Q = lim q(P) = (n/2) r²/(1+r)
```

The last identity sums the maximum floor(k/2) placements. Even g = 1 gives Q = 3.928, below free N divided by four (4.657). Solve the two equations `q(P_half) = Q/2` and `q(40.935 Pa) = target` for K and g. All table entries are model requirements or sensitivities.

| Target | CO₂ | Maximum water | Half-pressure | g required | K, Pa⁻¹ | Q | CO₂ at g = 0.85 / 0.50, same K |
|---|---:|---:|---:|---:|---:|---:|---:|
| 218 | 2.361 | 1.617 | 9.708 Pa | 0.856 | 0.07885 | 3.083 | 2.336 / 0.994 |
| 7269 | 2.511 | 0.480 | 6.973 Pa | 0.859 | 0.10974 | 3.097 | 2.473 / 1.056 |

These fits quantify a demanding geometry. They cannot infer how much of a polymer network actually forms the motif. Correlated defects, mobile chains and independent two-N pathways change the equations. Compare fitted pressure curves and spectroscopic species across the templated and dense controls before assigning a cooperative mechanism.

**Crosslinking has a narrow experimental range.** Compare one versus two TMC junctions per 100 repeats to test whether stronger confinement prevents swelling. At the fitted 218 affinity, doubling that dose requires g ≥ 0.936 after allowing for the extra mass and lost amines. Above **2.74 junctions per 100 repeats**, even perfect alignment misses the loading if affinity stays fixed. The corresponding 7269 figures are 0.9385 and 2.70. This is a loading-only sensitivity. A change in affinity requires a new release test.

## Water, rate and release tests

**Water.** The allowable inventory is 0.0868 or 0.0258 water per free amine, equivalent to 3.03% or 0.90% of dry nonframe mass even if the frame stays dry. In the [GO study, Fig. 9 and gas permeability section](https://www.mdpi.com/2077-0375/9/9/119), purified PVAm at 35 °C and around 60% water activity gained 21% mass in water, falling to 7.8% with 3% GO. Transferred only as a stress, 7.8% would give **4.16 mol/kg**, requiring a further 61% reduction for 218 at a higher target RH. Releasing all this water at an assumed 40 kJ/mol would add 1.60 GJ/t before heat recovery. Even 1% of the original formate remaining with one water per salt formula unit would tie up another 0.192 mol/kg relative to a salt-free reference.

If B mol/kg of persistent water each blocks a distinct randomly chosen free amine, surviving geometry is approximately `g = g_dry (1 − B/18.63)²`. To retain 218, B must be ≤1.391 even at perfect dry alignment, or **≤0.944 at 95% dry alignment**. This stricter condition applies only to long-lived inhibitory water. Separate freely exchanged, cooperative and inhibitory water by comparing CO₂ transients after different prehumidification histories at the same final gas composition.

**Rate.** That same purified GO composite reported CO₂ permeability of 1.6 and 25.1 Barrer at 75% and 93% RH. Treat these as separate sensitivities. Dilute-feed mobility, local sorption and crosslinking can change the values. Suppose transport obeys `J = −Π ∇P` with constant permeability Π, initially empty ligaments of full thickness d, both faces at feed pressure and a uniform local storage cap `u = 1200 q/0.96` mol/m³. Integrating conservation on a half-slab against distance from the face bounds the accumulated first moment by ΠPt. The least moment at half loading fills only the outer d/4, giving `t ≥ u d²/(32 Π P)`. At 1.6 Barrer the 9.453 and 5.295 min challenges require **d ≤ 0.367 and 0.266 μm** respectively. At 25.1 Barrer those limits relax to 1.45 and 1.06 μm. This wall test does not establish intrinsic rate, gas-side supply or the effect of swelling.

**Release.** Keep g fixed, set `K_hot = K exp[−H(1/T − 1/T_hot)/R]` for positive binding magnitude H, and evaluate at **1.5 kPa CO₂ partial pressure**. At 218's stipulated 114.51 kJ/mol the residual is 1.662 at 60 °C and 0.228 at 85.7 °C. Releasing 90% at 60 °C would require H of 183 kJ/mol at fixed room-temperature affinity in this model. For 7269, 107.15 kJ/mol leaves 2.061 at 60 °C and 0.339 at 89.6 °C. Low-temperature recovery under a sweep cannot establish these product-pressure results.

## What the manufacturing budget permits

For 218 take 80 μm porous walls, 0.50 mm clear gaps, 6.498 mm length and 0.09423 m/s superficial velocity. The volume estimate gives 0.605 kg/m², treating the frame as external. With air viscosity 18.5 μPa s the fully developed slit contribution is 0.63 Pa. At [US industrial power of $85.10/MWh in 2025](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_3), 65% fan efficiency and 76.5% air recovery, the core fan contributes $0.041/t. This omits entry, support and manifold losses.

Grant complete release, 1,800 s for all non-adsorption steps, 90% availability and five years. The ideal 1,200 s supply time allows 47,300 cycles. A 16,000-cycle life scenario limits the medium to **$8.25/kg** for a $5/t media-plus-fan budget. Neither life is measured.

Use $4.30/kg NVF as the lower endpoint of an [advertised $4.30–14.70/kg range](https://fr.made-in-china.com/video-channel/atomixchem_dLvpjgIGgEVT_N-Vinylformamide-CAS-13162-05-5-C3h5no-N-Ethenyl-Formamide.html). This is a procurement sensitivity. Assume $0.75/kg NaOH, $10/kg TMC, $20/kg GO, $3/kg frame, $0.10/kg dry salts disposal, $1.50/kg processing and 90% accepted yield without a salt sales credit. The result is **$10.71/kg**, requiring at least **20,775 full cycles** or NVF below **$2.76/kg** at 16,000 cycles to reach the partial budget. These allowances need plant quotes. Regeneration, vacuum, compression, contactor construction, service, financing and storage would leave less. The first decision is whether a washed thin wall can simultaneously preserve the fitted uptake and reject enough water to justify a longer test.
