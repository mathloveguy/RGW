# Can a thin, seeded triamine layer keep carbon while shedding water?

[Primary measurements and comparisons](PRIMARY.md) · [Fabrication and replacement economics](MAKING.md) · [Arithmetic](trih.py) · [Results](audit.csv)

**Decision — test the hydrated phase first.** The molecular solid 1,3,5-tris(aminomethyl)benzene (TriH) has enough sites to carry a substantial support. Wetting, loss of the amine during regeneration and retained carbon can each eliminate that advantage. The most informative experiment measures the water inventory of the air-grown carbamate at 25 °C, including any liquid between crystallites. If that inventory is too high at equilibrium, faster nucleation alone cannot rescue this design.

Here **218** and **7269** are two numerical comparison cases, both at 25 °C, 100 kPa, 420 ppm CO₂ on a dry basis and 80% RH in oxygenated air. Quantities apply to the **whole dry medium**, including retained seed carbon. The project screen uses equilibrium loadings and an intrinsic half-time. Any phase-changing material would need its own rate law, heat balance, reverse isotherm, pressure drop and life model. No specimen here has passed that screen. There has been no fabrication, field deployment or measured removal in this work.

| Case | Minimum CO₂, mol/kg | Maximum H₂O, mol/kg | Maximum half-time, min | Maximum H₂O/CO₂, mol/mol |
|---|---:|---:|---:|---:|
| 218 | 2.3613 | 1.6170 | 9.453 | 0.6848 |
| 7269 | 2.5115 | 0.4799 | 5.295 | 0.1911 |

## Evidence for a narrow design window

[Huang and colleagues](https://doi.org/10.1021/jacs.4c18643) measured high carbon uptake on TriH but also observed deliquescence. We propose spreading it over a low-mass polypropylene web and depositing small crystals of the already charged product on the cooled layer. The aim is to shorten the time spent as a water-rich liquid by nucleating the product early. The web distributes a mobile phase. It cannot block water vapor at equilibrium. Seeds may dissolve, retain too much water or inhibit access.

First test simple dilution. For each fresh-powder run use c = lesser of absorbed and released CO₂ and w = released H₂O per kg TriH. If an inert carrier contributes nothing, a candidate active mass fraction f needs both f ≥ C*/c and f ≤ W*/w, where stars denote the screen. This is a **release-based diagnostic**. Only a paired absolute inventory can qualify a specimen.

The table intersects those inequalities over the three separate flows at each temperature in [Table S5](https://api.figshare.com/v2/file/download/52954601#page=158). Each measurement used 400 ppm in N₂ at 80% RH with 1,000 min contact. The lower and upper limits are requirements across all flows. Each individual 20 °C run also fails the ratio test on its own.

| Temperature | Target | Carbon requires f ≥ | Water requires f ≤ | Overlap |
|---|---|---:|---:|---|
| 20 °C | 218 | 0.369 | 0.071 | None |
| 20 °C | 7269 | 0.392 | 0.021 | None |
| 40 °C | 218 | 0.328 | 0.437 | Possible for these two proxies |
| 40 °C | 7269 | 0.349 | 0.130 | None |

**A 40 °C result cannot be transferred to 25 °C.** Heating the specified 25 °C air to 40 °C without adding water would yield about 34% RH at fixed pressure, from the [Buck liquid-water vapor pressure relation](https://www.hygrometers.com/wp-content/uploads/1011C-users-manual-2009-12.pdf#page=43). The 40 °C measurements used 80% RH. No interpolation through a phase transition is justified. The favorable case supplies a falsifiable target composition. No air preheating or free conditioning is assumed.

## Proposed composition and the water test

Use C₉H₁₅N₃, molar mass M = 0.16524 kg/mol. Three primary amines permit 1.5 CO₂ per molecule in the observed ammonium carbamate structure, equivalent to 9.078 mol/kg of free base. This direct formula calculation is slightly below the [article's stated theoretical 9.14](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=958798#page=6). Count all dry CO₂ already incorporated in the seed in the installed mass and give it zero capture credit. Water remains in the water account. Per dry kg define

    f   = kg free-base equivalent including seeds
    s   = fraction of all TriH molecules deliberately retained as seeds
    b   = kg support = 1 − f(1 + 1.5 s M_CO₂/M)
    a   = kg reactive free base = f(1 − s)
    n   = mol charged seed = fs/M
    C   = a η c
    W   = a w + n X + b B

Here M_CO₂ = 0.0440095 kg/mol, η is retained carbon performance upon shaping, X is water per seed molecule and B is water per kg support. The last two equations define a trial model. Using desorption integrals for w is optimistic if water remains in the specimen or escapes the balance. Interactions between components may invalidate additivity.

Select **s = 0.025**, η = 0.90, X = 1 and B = 0.20 mol/kg as explicit test assumptions. For 218 the common 40 °C proxy interval contracts to **0.37375 ≤ f ≤ 0.39839**. At fixed s, η, X and B the fractional carbon margin C/C* − 1 increases linearly with f and the water margin 1 − W/W* decreases. Equalizing the two worst margins gives f = 0.38487. Round to **0.385**, giving a = 0.375375 and b = 0.61115. Full conversion of the reactive fraction would yield 3.408 mol/kg.

* The warm proxy then gives at least 2.432 CO₂ and at most 1.569 water in mol/kg of sheet. The slender water margin corresponds to **43 µg on 50 mg**. Water omitted from a balance, extra wetting of the support or unresolved residual liquid can consume it.
* Applying exactly the same arithmetic to the 20 °C, 200 sccm run gives 3.007 CO₂ and **8.701 water**. The reactive material would need to shed 83.1% of its released water burden at that reference point to fit 218. No such effect has been measured.
* The ten oxygen-containing cycles give only **1.273 mol/kg/cycle released CO₂** and **4.816 water** when scaled by a alone. Their unresolved carbon inventory, disputed RH, N₂ dilution and timing are documented in [the measurement audit](PRIMARY.md). These are separate checks, with no transfer of lifetime or kinetics between protocols.

### A phase-specific rejection criterion

Assume all newly captured carbon occupies the 1.5:1 phase. Its minimum abundance is C*/1.5 mol per dry kg. If x is the number of water molecules per newly carbonated TriH, the total rich water must satisfy

    W ≥ x C*/1.5 + n X + b B.

Any separate liquid makes this a stricter constraint. Test the following numbers at the same temperature and partial pressures used for the screen.

| Target | CO₂ required per kg reactive TriH | Fraction of 1.5 sites | Maximum total water per kg reactive TriH | Maximum x at X = 1, B = 0.20 | Maximum x if all other water vanishes |
|---|---:|---:|---:|---:|---:|
| 218 | 6.291 | 69.3% | 3.827 | **0.913** | 1.027 |
| 7269 | 6.691 | 73.7% | 0.798 | **0.179** | 0.287 |

These are necessary conditions. At higher carbon loading the allowable x decreases. If seeds and new crystals have identical hydration, replace the ceiling by (W* − bB)/(C*/1.5 + n), giving 0.916 or 0.206 respectively. Use measured blank and residual values to update the limits. Dividing total water release by carbon and multiplying by 1.5 gives an *apparent* x. It includes mobile water and cannot resolve lattice occupancy.

**Alternative phase check.** Suppose, favorably, the remainder of carbon binds as a dry 1:1 phase. Let z be the fraction of new CO₂ in the 1.5:1 phase. The required amine inventory is C(1 − z/3) ≤ a/M. Thus z ≥ 3(1 − a/(M C*)) while the water budget limits zx to the fourth numeric column above. If x = 3, 218 allows only 0.114 ≤ z ≤ 0.304, requiring most CO₂ in a dry phase. For 7269, z ≥ 0.286 conflicts with z ≤ 0.060. The reported 1:1 crystal was obtained under hot dry CO₂. Its availability in wet ambient air remains unproved. Quantify phases before assigning this mechanism.

## A discriminating experiment on the same coupon

1. **Start with phase and blank.** Use a qualified contained apparatus. Compare a blank web, air-grown product, free powder and an unseeded supported film. Track the 25 °C approach to 80% RH and reversal with dry CO₂ fixed at 420 ppm in oxygenated air. Collect synchronized powder diffraction, independent flow-corrected H₂O and CO₂ inventories, mass, specimen temperature, entrainment and retained amine. Include condensate, transfer losses and the initial seed inventory. Quantify phase abundance or report the phase result as unresolved. Reject a pure 1.5:1 mechanism if the lower bound on phase hydration alone exceeds its allowable x. A water-rich transient also matters for flooding even if the final balance closes.
2. **Test nucleation.** Compare independently prepared sheets with no seed, 5 µm seed and coarse seed at equal free-base mass and identical histories. Keep the seed free-base fraction fixed between seeded arms. Confirm particle size, distribution and crystallinity after deposition. Check whether liquid disappears earlier, newly grown product increases and water decreases at matched carbon loading. Reject the seed hypothesis if the seeds dissolve before growth, or if the endpoint retains excess water. A shorter induction time alone earns no equilibrium credit.
3. **Distinguish supply, diffusion and growth.** On 50 mg, a first-order step with ≤10% initial depletion would require at least 5.24 or 9.96 actual L/min for the two target cases. Over five half-times at the first flow, the entire 43 µg water margin corresponds to only 0.24 ppm of integrated wet feed. Vary flow and mass, resolve analyzer delay and repeat on thinner films. Extend the equilibrium determination beyond the rate window. At a 15 µm one-sided path, the ideal constant-surface-concentration slab requires effective diffusivity of at least 7.8 × 10⁻¹⁴ or 1.39 × 10⁻¹³ m²/s respectively if diffusion sets the half-time. These numbers follow from the 50% solution Dt/L² = 0.1967 for a slab with an impermeable back. Reaction, heating and partial wetting can slow the response further.
4. **Challenge release only after containment review.** Quantify amine escape and retained carbon through the intended pressure and temperature path. Check whether charged seeds survive the lean state. If replenishment is required, count new material and preloaded carbon every cycle. Measure actual wet withdrawal, dry purity, collected carbon, power and pressure loss. No gas passing through a guard or condensate stream disappears from the balance. Require independent repeat preparations and uncertainty intervals spanning the whole history before fitting a cyclic model.

### Prediction that separates nucleation from simple dilution

Fix the wettable area at 2.4 m² per projected m² for a design calculation. Suppose spherical seeds of radius r are randomly placed on a plane with number density λ. Their product volume comes from the [unit-cell calculation](MAKING.md). A point initially outside the seeds remains untransformed at time t if the surrounding annulus from r to r + vt contains no seed center. Under Poisson placement and constant radial growth speed v this probability is

    exp{−π λ [(r + vt)² − r²]}.

Approximate uptake as proportional to transformed projected area. These are lower speeds needed **within this model**, with zero induction and negligible transport delay.

| Seed diameter | Equivalent pitch 1/√λ | Advance for half coverage | Required v for 218 | Required v for 7269 | Predicted t₈₀/t₅₀ |
|---|---:|---:|---:|---:|---:|
| 5 µm | 16.8 µm | 5.78 µm | 0.611 µm/min | 1.09 µm/min | 1.69 |
| 25 µm | 188 µm | 76.6 µm | 8.10 µm/min | 14.47 µm/min | 1.60 |

The coarse scale comes from [Fig. S26](https://api.figshare.com/v2/file/download/52954601#page=44). The finer size is a manufacturing target. At equal v the predicted half-times differ by a factor of 13.3. Similar corrected half-times despite retained size separation would challenge seed-controlled growth. Test the predicted shape against both the time course of crystallinity and uptake. Three-dimensional growth, nonrandom clustering, spontaneous nucleation and rate-limiting gas or liquid transport all violate the model.

Run `python3 -B trih.py` here to print the [numeric audit](audit.csv) with the Python standard library. The inputs are literature observations, the two historical cases in `sky/materials/picks.csv` and explicit design choices. The gas supply calculation uses the 25 °C inlet in `sky/assay/limits.csv`, 0.0165129684 mmol CO₂ per actual litre. The output contains no fitted wet-air performance.
