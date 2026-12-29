# Count both sorbate species per finished kilogram

[Mass ledger](grafts.csv) · [Screen](limits.csv) · [Hydration bounds](hydration.csv) · [Wall thickness](diffusion.csv) · [Reproduce](design.py) · [Proposed experiments](LAB.md)

## Two previous targets

Use the [original humid targets](../../sky/materials/joint.csv) on a dry finished-medium basis. The gas at 298.15 K and 100 kPa has 420 ppm CO₂ on a dry basis and 80% relative humidity. The partial pressures are **40.935 Pa CO₂ and 2,535.94 Pa water**. Set a matched dry test to 409.35 ppm at 100 kPa. Keeping 420 ppm in the dry test gives a small spurious advantage to the dry material.

| Response | Min CO₂, mol/kg | Max total water, mol/kg | Max intrinsic CO₂ half-time, min | Original half pressure, Pa | Heat magnitude, kJ/mol | Hot setting, °C |
|---|---:|---:|---:|---:|---:|---:|
| 7269 | 2.51146 | 0.47990 | 5.295 | 6.973 | 107.15 | 89.60 |
| 218 | 2.36134 | 1.61698 | 9.453 | 9.708 | 114.51 | 85.70 |

These are modeled design points. Retaining the original carbon Langmuir half pressure as well as the loading requires at least 2.939 or 2.921 mol usable sites/kg respectively. Matching the first four columns alone permits different regeneration and cycle costs. Test the original half pressure, temperature dependence, reverse branch, gas purity and hot residual separately. Water held permanently at both endpoints can save desorption heat at the expense of mass and site access. Report that branch separately from a claim to meet either total-water target.

## A dry experiment can rule out a humid mechanism

Let D and C be equilibrium dry and wet carbon capacities at the **same CO₂ partial pressure and temperature**, W the equilibrium wet water uptake, all in mol/kg. Correct for unadsorbed gas. Consider local units each able to bind at most one CO₂. Within each unit allow any positive statistical weights for 0, 1, 2, … waters, with or without carbon. Assume conditioning the wet unit on zero associated water returns the dry distribution. A fixed independent-site grand partition function has this property.

For a site i with dry carbon probability dᵢ, probability hᵢ of any water and carbon probability eᵢ given hydration, the wet carbon probability is

    cᵢ = (1−hᵢ)dᵢ + hᵢ eᵢ ≤ dᵢ + (1−dᵢ)hᵢ.

Each hydrated unit uses at least one water. Integrate over site populations. For arbitrary heterogeneity **D ≥ C−W**. This is sharp in the limit of disjoint always-loaded and water-activated populations. For uniform d and M mol sites/kg,

    C ≤ D + (1−D/M) W
    D ≥ M(C−W)/(M−W)             when 0 ≤ W < C ≤ M.

Equality needs exactly one water per hydrated unit, all hydrated units loaded with carbon, and no background water. The wet/dry **odds** ratio is at most C/(C−W) for 0 < C < M. For heterogeneous sites use the weaker mass bound, without transferring the uniform odds bound. These inequalities hold with measured C at least the target and W at most the ceiling by monotonicity.

| Target | Dry floor for heterogeneous sites | Largest uniform odds gain | Largest uniform favorable free-energy shift |
|---|---:|---:|---:|
| 7269 | 2.032 mol/kg | 1.236× | 0.526 kJ/mol |
| 218 | 0.744 mol/kg | 3.172× | 2.862 kJ/mol |

A dry failure can thus be much more informative for 7269. If one water can switch a local cluster hosting b carbons, repeat the proof on clusters to obtain D ≥ C−bW. For example D = 1.00 mol/kg requires b ≥ 4 for 7269. A water-mediated kinetic effect might improve rate without changing equilibrium. Swelling, solvent-mediated field changes, shared water, deliquescence and long cooperative chains can invalidate the assumed locality. Test these possibilities before using a failed inequality to discard a chemistry. The numerical bounds are independent of the choice of electronic structure method.

## Proposed structure and material balance

Start from the B90 porous styrenic precursor in [Polymers 13, 2721, Tables 1–2](https://www.mdpi.com/2073-4360/13/16/2721) ([p. 6](https://pdfs.semanticscholar.org/b5a6/c4ffbc2ff1045d53d92c83bfdd02bc5417e4.pdf#page=6)). Its monomer mix uses 90 mol% vinylbenzyl chloride, 5% divinylbenzene and 5% styrene. Measured Cl is 21.30 ± 0.60 wt%. Replace a pendant benzyl chloride with one attached diamine. The chain separates a tethered secondary or tertiary amine from a terminal primary amine. Test whether local proton acceptance can replace some functions of water. Countervailing risks include water binding to the acid/base product, loop closure, multiple alkylation and slow diffusion in the dry wall.

| Code | Intended side group on phenyl | Reason for contrast | Modeled M | Dry min 7269 / 218 if uniform | Required 7269 CO₂ per total N |
|---|---|---|---:|---:|---:|
| E | –CH₂NH(CH₂)₂NH₂ | Short, light control | 3.939 | 2.313 / 1.263 | 0.264 |
| P | –CH₂NH(CH₂)₃NH₂ | Extra methylene for pair closure | 3.682 | 2.336 / 1.327 | 0.282 |
| G | –CH₂NHCH₂C(CH₃)₂CH₂NH₂ | Geminal dimethyl substitution tests steric shielding and preorganization | 3.258 | 2.382 / 1.478 | 0.319 |
| T | –CH₂N(CH₃)(CH₂)₃NH₂ | Remove the tethered NH donor and its acid channel | 3.457 | 2.359 / 1.398 | 0.300 |

M and dry minima in mol/kg. Six significant digits in the files permit reproduction of conditional calculations. The carrier tolerances and proposed conversions do not support that precision in a material.

Per 1 kg B90 use **at most** F = 0.213/0.03545 = 6.008 mol handle equivalents. The proposal allocates 0.90F single substitutions, 0.05F ends of bridges and 0.05F hydrolyzed groups. The balances assume no residual Cl, all HCl equivalents neutralized by NaOH, clean removal of salts, no oligomer loss and one diamine per bridge. The proposal assigns 96% of dry finished mass to this polymer and 85% accessibility to singly grafted pairs. These fractions are engineering hypotheses. Count bridges in mass and elemental N but credit them with zero accessible pairs. For T the structural bookkeeping uses the deprotected equivalent. A protected route incurs additional inputs, waste and possible quaternization.

    L = (0.90 + 0.05/2) F mol diamine
    m = [1 + L MW(amine) + 0.05 F MW(water) − F MW(HCl)] / 0.96
    M = 0.85 × 0.90 F / m

Use kg/mol. E yields 1.167 kg dry medium including 46.7 g frame. Stoichiometric inputs per kg original carrier are 334 g diamine and 240 g NaOH, producing 351 g salt and 103 g water. These are net equivalents. Excess reagent, wash, purification, solvent recovery, rejected lots and forming must still be paid for. The [ledger](grafts.csv) includes an all-accessible limit and a difficult scenario with 70% single substitution, 20% bridge ends, 90% polymer and 65% accessibility. The lower and upper columns change only reported chlorine content.

**Do not combine the BET area of a crosslinked derivative with the Cl content of its parent.** B90 has only 4.4 m²/g dry BET area, corresponding to 822 nominal handles/nm² if projected onto that area. The sites must use the polymer volume or create new accessible area. B90H has 585 m²/g but 7.50 ± 0.40 wt% Cl. Even perfect single substitution by E at the central value allows just 2.015 mol pairs/kg before forming losses. Hypercrosslinking to that endpoint sacrifices the required handles for both targets under one carbon per pair.

## Where the water goes

For a uniform four-state model use weights 1, x, y, ρxy for empty, carbon, water and both. Write h₀ = y/(1+y), h₁ = ρy/(1+ρy) for the two conditional hydration probabilities. The carbon odds multiplier is (1−h₀)/(1−h₁). At the specified C the ceiling on h₁ is

    u = [W − W_background − (M−C)h₀]/C.

Negative u means the background together with the empty sites already exceeds the allowance at that C. For 0 < u < 1, a 1 bar ideal-gas standard state gives ΔG° for water association on a loaded site ≥ −RT ln[(u/(1−u)) × 100000/pW]. Even assigning all water to loaded sites requires ≥ −5.53 and ≥ −11.03 kJ/mol respectively. For E, 0.10 mol/kg background water and h₀ = 5%, 7269 leaves h₁ ≤ 12.29%, ΔG° ≥ −4.24 kJ/mol and dry C ≥ 2.438. In the same units carbon must bind favorably enough, e.g. effective wet ΔG° ≤ −20.74 kJ/mol for E at 7269. These are standard free energies at a particular state. Neither the electronic binding energy nor a calorimetric heat can be substituted into them.

For more than one associated water, use the probability of *any* hydrated state for the odds identity. The inequality on that probability remains necessary. Interpreting it as a unique first-water equilibrium constant loses information on higher states. The [allocation table](hydration.csv) is evaluated at C exactly. Repeat it at the observed loading when hydration disfavors carbon.

## Transport condition

For a plane wall of half-thickness L exposed on both faces, uniform initial loading, constant effective diffusivity and a fixed step at the surface, the fraction taken up is

    1 − (8/π²) Σ_{j odd ≥ 1} exp(−j²π²Dt/(4L²)) / j².

The dimensionless time D t½/L² is 0.19673. A 10 μm half-wall requires at least 6.19×10⁻¹⁴ m²/s at 7269 and 3.47×10⁻¹⁴ at 218. Surface reaction and film resistance consume part of that time. Thickness is a measured wall dimension, distinct from an open-cell diameter or a cartridge thickness. Test thickness variation before transferring powder kinetics to a monolith.

Run `python3 design.py` with the standard library to regenerate the four tables. See [the molecular screen](../molecular/PLAN.md) for the separate question of relative local binding.
