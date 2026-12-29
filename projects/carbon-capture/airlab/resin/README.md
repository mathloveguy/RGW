# Can a porous styrenic resin meet the humid-air targets?

**Lead experiment.** Compare a lightly grafted styrene bead with a crosslinked amine film at the same final nitrogen inventory. The graft uses the bead itself to immobilize a branched polyamine. In the mass balance it leaves more pore volume and avoids the extra hydroxyl groups produced by epoxide curing. Neither the water benefit nor the working capacity has been measured. A commercial benzylamine resin and an unmodified film are essential controls.

**Investment decision.** A small comparative test can address water uptake and leaching. The calculation does not justify a pilot at $5/t. At the illustrative manufacturing prices, even granting 218 performance to the better bead gives a conditional **$6.67/t lower bound for medium and fan alone**. At $85.10/MWh, 76.5% air capture and a 16,000-cycle replacement limit, [the same partial test](methods.md) gives **$10.61/t** for A. The 218 geometry caps the affordable media price at $7.13/kg, requiring PEI at or below $3.91/kg for A with all other illustrative terms held fixed. The [supplier listing](evidence.md) is $22/kg. This excludes all purchased regeneration energy, vacuum, product compression, plant, labor, maintenance, storage and financing. A speculative price cut can clear this partial test. Use the whole-system analysis for the $5 decision.

[Water consistency test](water.md) · [Primary evidence](evidence.md) · [Derivations and cost boundaries](methods.md) · [Inventory](sites.csv) · [Joint feasibility](cost_window.csv)

## Specify the result before making the material

Basis from the earlier `sky/materials/picks.csv` screen. Feed contains 420 ppm CO₂ on a dry basis, at 25 °C, 100 kPa and 80% RH. CO₂ partial pressure is approximately 40.94 Pa. Both species must be measured together in mol/kg dry finished medium, after conditioning, including every support, binder and additive.

| Hypothetical response | Minimum CO₂ | Maximum water | Intrinsic half-time at most | CO₂ half-loading pressure | Binding magnitude |
|---|---:|---:|---:|---:|---:|
| 218 | 2.361 | 1.617 | 9.45 min | 9.71 Pa | 114.5 kJ/mol |
| 7269 | 2.511 | 0.480 | 5.29 min | 6.97 Pa | 107.2 kJ/mol |

Start with 218. For either candidate at 42% retained dry polyethyleneimine (PEI), 9.752 mol N/kg gives a nominal CHN target of 13.66 wt% N. The 218 test requires ≥0.242 CO₂/N and ≤0.166 water/N. For 7269 those limits become 0.258 and 0.049. Total retained water of all kinds may be at most 0.685 or 0.191 molecule per captured CO₂ respectively. Even a highly reactive site that requires one net molecule of retained water per CO₂ cannot carry the whole inventory. Water that shuttles protons and returns to the gas has a different balance.

**First discriminating measurement.** At the same CO₂ partial pressure, [the 60% RH test](water.md) requires at least 2.252 mol/kg CO₂ for 218 or 2.487 for 7269 under a common-capacity Langmuir model. A steeper humidity gain would require more water. The same note gives a model-free check using a pressure sweep.

The first target allows only 29.13 g water with 103.92 g CO₂ per kg of medium. A paired laboratory-air result on a different PEI resin, 1.43 CO₂ with 9.33 water, would require a **9.53-fold increase in CO₂/water ratio**. That is a scale comparison across conditions. The strongest cited phenyl-modification result improved selectivity by a factor of 1.68–1.89 under its own test. There is no basis for multiplying its benefit by a separate crosslinking result.

## Two alternative builds

Composition is per 1,000 g dry finished beads. These are stoichiometric targets for a qualified synthesis laboratory. The work has no experimental yield or scale-up authorization. Specify a closed, controlled process with independent assessment of polymerization and curing heat, reagent exposure, residuals, solvent recovery, emissions and waste before a trial.

| Component or observable | A — sparse benzyl graft | B — phenyl-modified, crosslinked film |
|---|---:|---:|
| Bare dry support input, ideal retained lot | 589.24 g reactive precursor | 508.72 g nonreactive polystyrene–DVB |
| Retained PEI, expressed as starting polymer | 420.00 g | 420.00 g |
| Other dry inputs, stoichiometric | 10.14 g NaOH equivalent | 45.80 g benzyloxirane, 25.48 g EGDE |
| Removed stoichiometric products | 14.82 g NaCl, 4.57 g water | none under addition-only chemistry |
| New OH per initial N from ideal reactions | 0 | 0.065 |
| Nominal free pore volume at 1.90 mL/g bare, before sorbate displacement | 1.236 mL/g precursor | 0.980 mL/g precursor |
| Same at 1.22 mL/g bare | 0.556 mL/g precursor | 0.300 mL/g precursor |

Use branched PEI with measured number-average mass near 10,000 and weight-average near 25,000 g/mol. Determine the distribution and amine types on the actual lot. Match retained dry mass after extraction. Quoted molecular weight alone cannot establish retention.

**A.** Specify suspension-polymerized, porogen-formed styrene/divinylbenzene (DVB)/4-vinylbenzyl chloride (VBC) beads. For the ideal precursor the incorporated monomer equivalents are 483.41, 67.14 and 38.70 g respectively, or 85.78/9.53/4.69 mol%. Measure 0.430 mmol accessible benzyl chloride/g precursor. This corresponds to 0.026 links per retained nominal N. Adjust for actual comonomer conversion, DVB purity and residual monomer. Measure porosity after porogen removal.

Do not infer accessibility from the monomer feed. If the polymer can reach only 1 nm into the pore wall, [the smooth-cylinder model](methods.md) calls for at least 17.7 mol% VBC in that layer at 1.90 mL/g and 29.5 nm. Compare uniform incorporation with a staged support formed from styrene–DVB first, followed by attachment of the VBC fraction at residual vinyl sites on accessible pore walls. Verify internal penetration. A shell confined to the bead exterior fails the intended geometry.

Distribute PEI through the pores before immobilization. The intended substitution couples benzyl chloride to PEI N–H sites, with neutralization, extraction of salt and unbound polymer, and recovery in the free-base form. A model with 60% independently placed tethers calls for 441.25 g dry PEI feed, with 21.25 g unbound. Check the balance in the wash and retained solid. Core–shell grafting, hydrolysis, amine protonation and quaternary ammonium formation can all invalidate the model. Measure total and extractable Cl, titratable N, free amine fractions and a radial N profile. A chloride balance alone cannot establish successful grafting.

**B.** Start with the same pore and size specification on a nonreactive styrene–DVB matrix. Partially modify PEI with 0.035 mol of the specified aromatic monoepoxide per nominal mol N. Target 0.015 mol ethylene glycol diglycidyl ether (EGDE) per N for in-pore crosslinking after impregnation. Measure uptake into the bead before gelation, remaining epoxide, soluble fraction after cure, and composition after washing. This route creates a network inside the support without requiring chemical bonding to the support. Network fragments can still leave. At one retained water per new hydroxyl, just 0.101 water/N remains for the rest of the 218 budget, and 7269 is already over its limit. This is a hydration sensitivity, with no assignment of one water per site in the performance model.

## What to learn in one comparison

1. **Material and controls.** Start with 1.90 mL/g bare pore volume if obtainable. Use a 1.22 mL/g grade to test transport sensitivity. Measure connected pores and gas permeation, crush strength and dry bed density on each lot. Run A and B against unmodified PEI of the same mass distribution at matched 42% loading, a blank support, and Lewatit VP OC 1065. Include precursor-only and handling blanks. If B helps, isolate the monoepoxide and EGDE effects on separate matched coupons. Keep a low-molecular-weight impregnated control to distinguish size effects.
2. **Paired mass balance.** Begin each run with the same regeneration history. Record both CO₂ and water on inlet, outlet, solid and recovered streams. Use O₂-containing air, humidity-corrected molar flow, empty-column blanks and independent calibration of both channels. Challenge at 25%, 50%, 60% and 80% RH. Randomize humidity order across separately made lots to reveal hysteresis. Recheck with ordinary outside air and log contaminants. Gravimetry alone cannot separate water, CO₂ and polymer loss.
3. **Rate and reversal.** Compare narrow 0.4 and 1.0 mm cuts at two gas velocities. Separate gas supply, film limitation, internal diffusion, heat release and intrinsic kinetics with the joint transients. Measure the 25 °C wet isotherm on both sides of 7–10 Pa and near 41 Pa. For 218 measure residual CO₂ at 85.7 °C and 6 and 1.5 kPa **CO₂ partial pressure**. The reference constant-heat Langmuir calculation gives 0.584 and 0.172 mol/kg respectively. Record wet total pressure separately. Refit the coupled cycle when the measured isotherm differs.
4. **Stop or extend.** Require replicated paired results with uncertainty on the passing side of both loadings before a lifetime campaign. If the first screen misses, identify pore loss, insufficient N utilization, excess water or poor release before changing chemistry. Track condensate, downstream particles, amine loss, oxidation products, pressure and delivered dry purity through repeated wet cycles. A ten-cycle pass permits further testing only. Even the A case counting only PEI and support needs 22,085 full 218-equivalent cycles to spend the entire $5/t on medium alone. Retaining 90% over that count implies about 4.8 parts per million relative loss per cycle for constant fractional decay.

## Reproduce

Run from this directory with Python 3 and its standard library.

```sh
python3 -B resin.py
python3 -B tether.py
python3 -B linkage.py
```

The scripts regenerate the CSVs. [Methods](methods.md) identifies each output, bound, unit and conditional assumption. They do not run weather histories or a plant simulator.
