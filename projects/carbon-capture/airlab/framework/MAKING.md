# How to build and price the first seeded web

[Design rationale](README.md) · [Experimental sources](PRIMARY.md) · [Reproducible calculations](trih.py)

**Disposition — contained coupon only.** The triamine and its air-derived product have both been synthesized. The seeded composite below is a proposed experiment. Release of a mobile amine, especially under vacuum, could end the route before plant design. Manufacturing quantities are material balances for qualification by a specialist, with no claim of a safe operating procedure, procurement, patent clearance or installation.

## Manufacturing path

1. **Qualify the free base.** Specify 1,3,5-tris(aminomethyl)benzene, C₉H₁₅N₃, as free base. Assay actual amine equivalents, water, prebound CO₂, residual organics and catalyst metals. Compare NMR, elemental analysis and the crystalline phase with [Huang et al., supplement pp. S15–S16](https://api.figshare.com/v2/file/download/52954601#page=16). Their final laboratory isolation yielded 0.68 g at 69%. Use analyzed free-base equivalents throughout.
2. **Make the seed separately.** Expose a split of the same material to controlled humid CO₂-bearing air, account for both gases and verify the 1.5:1 phase by the reference diffraction pattern and independent carbon balance. Size-classify a fine fraction around 5 µm and keep a coarse control. Reject any fraction whose phase changed during sizing. Determine solvent and water directly. The x = 1 design allowance is a challenge condition. A crystal taken from a mixed solvent crystallization cannot be assigned that hydration without measurement.
3. **Form the layer.** Choose an uncoated spunbond polypropylene (PP) web. A [30 g/m² commercial data sheet](https://www.nonwoven.se/wp-content/uploads/2026/03/TDS-Spunbond-PP-30-gsm.pdf) establishes a plausible basis weight. Check the actual resin, finishes, blank uptake, bond integrity, thickness under compression and thermal creep. Under a reviewed closed, inert and pressure-controlled process, meter discrete deposits of free base onto fibers on both faces, using the reported 50–52 °C melting range to screen melt transfer without solvent. Cool before placing seed at the outer deposits. Compare with unseeded deposits matched for total TriH. No binder or surfactant is credited. If adhesion fails, a retaining layer would enter both the mass and pressure accounts.
4. **Check geometry under gas.** Image pooling, dry patches, crystal expansion, retained seed, blocked channels and windborne particles at each transition including heating. Verify mass and density across the sheet. Treat web distortion, uncontrolled travel of liquid across pockets, shedding or loss of active material as failures. A second, removable containment screen on a test holder is a guard. Any screen required in service adds cost, pressure loss and possibly dry mass.
5. **Separate membership in a crystal from retention in the device.** Gravimetry alone confounds amine, water and carbon. Use orthogonal assay of the sheet, a condensate collector, a particulate stage and a final analyzed vapor trap with spiked recovery and blank controls. Monitor heating and evacuation separately before combining them. Capture of a volatile amine in a laboratory trap does not establish process recovery. Require a chemical exposure and waste review before test authorization.

### Dry bill of materials per projected square metre

| Constituent | g/m² | Accounting |
|---|---:|---|
| PP web | 30.000 | Full blank mass |
| Uncharged TriH | 18.426 | Creditable sites |
| TriH within product seeds | 0.472 | Inaccessible in the design calculation |
| Seed CO₂ | 0.189 | Installed inventory with no removal credit |
| **Total dry** | **49.087** | **A 50 mg square has a side of 31.9 mm** |
| Seed H₂O at one water per molecule | 0.052 | Additional water counted in the wet inventory |

A 50 mg dry coupon carries about **0.192 mg seed CO₂**. That quantity alone is larger than the carbon mass difference between the lower warm proxy and 218, about 0.156 mg. Measure both initial and final inventories. Seed loss, isotope exchange and carbamate carried from another run can mimic uptake.

### Can the product fit?

[Table S7](https://api.figshare.com/v2/file/download/52954601#page=160) reports 100 K cell volumes 1,781.3 and 2,587.03 Å³. The free crystal has eight TriH per cell. The charged crystal has four paired formula units and thus the same number of TriH molecules. Their volume ratio is **1.452**. The implied pristine density is 1.232 g/cm³. This is a crystallographic scale estimate. Molten density, solvated phase volume and packing at 25 °C remain to be measured.

The active charge would occupy 15.34 cm³/m² in the pristine lattice and 22.27 cm³/m² in the fully converted lattice. Counting the largest observed 22.7 mol/kg water release as a separate liquid at 1 g/cm³ adds another 7.73 cm³/m². This deliberately risks double-counting pore water and still cannot bound peak deliquescent liquid. At a proposed 150 µm assembled thickness and assumed PP density 0.90 g/cm³, the geometric remaining void is about 58%. Spreading the 30.00 cm³ over 2.4 m² gives a nominal 12.5 µm film. Check a 15 µm maximum local diffusion path as a design goal. Average porosity cannot establish a connected air path, pressure drop or wet adhesion.

## A distinct scale-up route for the active molecule

The three nitrile groups of 1,3,5-tricyanobenzene require six H₂ per molecule for complete conversion to the three aminomethyl groups. [EP 0021067 B1, Reference Example 1](https://patentimages.storage.googleapis.com/9d/5a/b6/6be6a520356ffc/EP0021067B1.pdf#page=7) isolated 12.8 g of the desired aromatic triamine from 15 g trinitrile by selective hydrogenation and separation. Stop the material balance at the triamine. That is about **79.1% isolated molar yield**. [EP 0037123 A1, Example 7](https://patentimages.storage.googleapis.com/61/1f/80/f49b758c43d1b2/EP0037123A1.pdf#page=11) reports 68.5 mol% trinitrile yield from mesitylene via ammoxidation. These separate historical examples establish a possible supply chain. Their combination has no demonstrated integrated yield or adsorption-grade purity.

| Input or inventory | Per kg isolated free base | Interpretation |
|---|---:|---|
| Trinitrile | 1.172 kg | From isolation ratio |
| Mesitylene if producing that trinitrile | 1.343 kg | Assumes complete trinitrile separation and transfer |
| H₂ uptake in the reduction example | 0.093 kg | Measured uptake scaled to isolated output |
| Hydrogenation catalyst charged | 1.172 kg | Gross charge. Lifetime and recovery unknown |
| Hydrogenation solvent charged | 7.03 L | Gross charge. Recycle and separation duty unknown |

The sheet therefore requires about 0.517 kg mesitylene per dry kg if those example yields transfer without extra losses. Charge either merchant trinitrile or the upstream production train. Include ammonia, air handling, catalyst recovery, hydrogen supply, process heat, compression, solvent recovery, purification, wastewater, rejects, labor, quality control and capital in a production quote. Add seed preparation, coating yield, containment and handling to the sheet quote. Patent examples do not establish cost. A [published polyamine DAC application](https://patents.justia.com/patent/20260208103) also discusses supported configurations. No novelty or freedom-to-operate conclusion is offered here.

## Procurement test against a $5/t total budget

Assume a dry-medium price P in USD/kg, N productive cycles, q mol CO₂ desorbed per kg sheet per cycle and a credited delivery fraction y. For constant capacity, the media contribution is

    cost per t = 1000 P / (0.0440095 N y q).

With decay replace Nyq by the sum of actual credited mol/kg. A loss corrected with make-up material creates a new cost. Plant electricity, heat, compressors, replacements outside the fill, capital recovery, other maintenance, monitoring, end of life and storage must fit separately. A $1/t media allocation leaves $4/t for everything else. Spending all $5/t here provides a generous rejection threshold. Neither allocation demonstrates plant economics.

[Synwin's SW-SS034 material listing](https://www.synwinchina.com/30gsm-spunbond-non-woven-for-beddings.html) advertises an indicative FOB range of $1.60–2.50/kg for a 30 g/m² class PP fabric. That is a price signal for unloaded web, with no amine compatibility, delivery or lifetime commitment. Applied to the proposed support fraction it consumes **$0.978–1.528/kg of sheet** before TriH, coating, transport or installation.

| Conditional q at 10,000 cycles and y = 0.90 | q, mol/kg | Maximum sheet $/kg at $1/t | Maximum sheet $/kg at $5/t | Web alone, $/t |
|---|---:|---:|---:|---:|
| Complete conversion and complete regeneration of reactive sites | 3.408 | 1.350 | 6.748 | 0.72–1.13 |
| Entire 218 equilibrium loading delivered to regeneration | 2.361 | 0.935 | 4.676 | 1.05–1.63 |
| Ten-run powder release scaled to reactive fraction | 1.273 | 0.504 | 2.520 | 1.94–3.03 |
| Rich 1.5, lean 1.0 CO₂ per reactive molecule | 1.136 | 0.450 | 2.249 | 2.17–3.40 |

All four rows extrapolate beyond demonstrated life and assume an unproved concentrated product. The last row illustrates trapping of one CO₂ per molecule during regeneration. The useful swing would be only 0.5 per reactive TriH. No evidence establishes that lean phase at the proposed conditions. For comparison, granting full product credit on the ten actually reported powder releases would buy only **$0.00746/kg TriH** if those ten cycles alone paid for the fill at $5/t.

**A route worth testing only if reuse is real.** Suppose the same support survives four fills, the low FOB price applies, and coating plus service costs a hypothetical $0.25/kg sheet per fill. Under the $1/t media allocation the maximum allowable TriH price is

    [0.0440095 N y q / 1000 − 0.61115 × 1.60 / 4 − 0.25] / 0.385.

At the scaled ten-run q, this leaves **$0.025/kg active** at 10,000 cycles per fill or **$1.334/kg active** at 20,000. At the latter point even the mesitylene alone would have to cost below $0.994/kg if all subsequent conversion were free. If the entire 218 loading became a working swing, the corresponding active allowances would be $1.145/kg and $3.574/kg. No lifetime, support reuse, conversion fee or active-material quote at these terms has been verified. Four fills of 20,000 cycles require an 80,000-cycle support, with additional calendar aging. These undiscounted limits are intentionally favorable.

At the reported ten-run mean air contact of 137.9 min plus 13 min release, 80,000 cycles occupy **23.0 continuous years**. This already ignores manifold purges, changes of fill and downtime. Faster working cycles would have to demonstrate the assumed output again.

## A more stringent failure mode than product purity

At least 90% mass retention through 10,000 cycles permits constant fractional loss of at most 1 − 0.9^(1/10000), or **10.54 ppm of active mass per cycle**. That is about **203 ng per initial 50 mg coupon**. The experiment must resolve that scale or integrate losses over multiple representative cycles. Include amine remaining in collection hardware and any nonvolatile deactivation products.

At the illustrative 2.361 mol/kg swing the permitted loss is 10.4 µmol TriH per mol released CO₂. For a perfectly mixed, uncaptured ideal stream with CO₂ partial pressure near 1,500 Pa, that corresponds to a flow-weighted partial-pressure ratio equivalent to just 0.0156 Pa of TriH. It is a loss allowance, with no claim about vapor pressure. A gross carryover of 0.001 mol/mol would require at least 98.96% return of usable amine, even before other losses. Meeting 99.5% dry CO₂ purity alone is far too weak a retention test. Environmental and occupational release limits require their own assessment.

### Can unconfined free TriH reach the loss allowance?

The boiling point reported in [EP 0021067 B1, Reference Example 1](https://patentimages.storage.googleapis.com/9d/5a/b6/6be6a520356ffc/EP0021067B1.pdf#page=7) is 136–139 °C at **0.4 mmHg**, approximately 53.33 Pa. Use that one observation only as an anchor. To test the most vulnerable part of the cycle, suppose dry free liquid is exposed during withdrawal and equilibrates with a gas having 1.5 kPa CO₂ partial pressure. Let T = 358.85 K (the 218 hot setting), Tᵦ be the boiling temperature in kelvin and H a constant effective molar enthalpy of vaporization. The ideal Clausius–Clapeyron diagnostic gives

    ln[pᵦ / p(T)] = (H/R) × (1/T − 1/Tᵦ).

For the entire withdrawal to remain below 0.0156 Pa without return of amine, that model needs **H ≥ 188–197 kJ/mol** depending on Tᵦ. A smaller CO₂ partial pressure during evacuation tightens the allowance. This is a threshold for a specific exposure model.

A second diagnostic uses the late 250 min of [Huang et al., Fig. 7](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=958798#page=7). The authors attributed 0.55 mg of mass loss at 100 °C to volatilized TriH by difference. Suppose this is all molecular vapor, the 25 mL/min N₂ flow is standard at 0 °C and 1 atm, and total pressure is 1 atm. The amine corresponds to 3.33 µmol in about 279 mmol carrier, equivalent to **1.21 Pa** in the outlet. If the outlet is at or below pure-liquid saturation and H is constant across both intervals, that implies H ≤ 124–134 kJ/mol, inconsistent with the no-return threshold.

| Boiling point used | Conditional lower bound on free-liquid p at 85.7 °C | Net suppression or recovery needed | Late loss that must be molecular vapor to reach the no-return boundary |
|---|---:|---:|---:|
| 136 °C | 0.218 Pa | ≥92.8% | 16.3% |
| 139 °C | 0.245 Pa | ≥93.6% | 14.4% |

The last column solves the same equality for the molecular vapor fraction of 0.55 mg at the stated flow. These bounds are conditional. The reported mass difference does not identify vapor independently of aerosol, decomposition or instrument flow. The active phase may remain ionic during most of a short extraction, and its vapor activity can differ greatly from pure liquid. No measured vapor pressure at the project setting is inferred. Compare a free-base reference with charged and partly regenerated material, separate droplets from molecular vapor, and determine the ratio integrated across actual collected and discarded cuts.

### Does stopping regeneration early solve volatilization?

Avoiding exposure of the last free base can leave carbon and water behind. In a deliberately simplified case, all retained TriH is fully charged seed of hydration X. The warm 218 proxy requires at least f = C*/[(1 − s)ηc]. Substituting this minimum f into the water inequality gives

    [s/(1 − s)] [X/M − B(1 + β)] ≤ (W* − B)ηc/C* − w + B,
    β = 1.5 M_CO₂/M.

Use the same warm limiting pair c = 7.2 and w = 3.7 and the [trial assumptions](README.md). At X = 1, **no choice of f can accommodate more than 6.31% charged seed**. For the proposed f = 0.385 the carbon limit tightens that to 5.35%. A stress test with 14% retained as fully charged material needs f ≥ 0.424 and X ≤ 0.441, even before any extra liquid. Fourteen percent is a scenario. A fraction of unrecovered carbon in a gas experiment does not establish a fraction of fully charged molecules. Determine phase and residual water together before using early termination as an amine-loss remedy.
