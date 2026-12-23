# R12 and R13 · Which customers have to be checked together?

[Grid studies](README.md) · [Derivation and numerical bounds](EU_PROOF.md) · [Reproduction](#reproduce)

**Seven phase patterns suffice for two voltage bands on a particular IEEE benchmark. Changing one customer's power factor breaks that shortcut.** In the modified case, even checking every common fraction per phase can accept an allowance that fails under individual choices. A single extra pattern settles the decision in the range studied.

There is a second pitfall. Two public representations of the same loads give materially different answers. Which representation permits a larger allowance depends on the voltage limits. Both can pass the usual test of turning everything on.

The day-long tests use a different voltage convention. [R17](VOLTVAR_DAY.md) checks all 1,440 minute loads, [R18](VOLTVAR_ALLOCATION.md) optimizes unequal export limits, [R19](VOLTVAR_SOURCE.md) selects one source magnitude, and [R20](VOLTVAR_RESPONSE.md) tests independent inverter participation. They use an instantaneous 207–253 V band.

## Decision and scope

Use minute 566 (09:26) of the [IEEE European LV Test Feeder v2](https://cmte.ieee.org/pes-testfeeders/wp-content/uploads/sites/167/2017/08/European_LV_Test_Feeder_v2.zip). Give each of the 55 customers an import allowance of $\lambda$ times its own demand at that minute. Each independently chooses any fraction from zero to one, keeping its own ratio of reactive to real power fixed. The aggregate real demand at full use is $57.358\lambda$ kW using the IEEE data. No exports or fixed background loads.

Check every phase at all 906 low-voltage buses against one of two illustrative bands. Per unit here uses $416/\sqrt{3}$ V phase to neutral. The 230 V load setting is a separate parameter. A **pass** requires an acceptable steady-state solution for every permitted choice. A **failure** requires just one choice with no acceptable solution.

The [seven-pattern comparison](GROUPS.md) turns each phase fully on or off, excluding the trivial all-off state. A common fraction allows, for example, every customer on A to use 20% while all of B use 100% and C is idle. Both restrictions exclude individual decisions within a phase. We study verification of a proposed allocation, without optimizing a utility's dispatch.

## R12 · A benchmark input changes the limiting voltage

Use the **same IEEE circuit** for both columns. The packaged column substitutes only the load data from pandapower 3.5.6. We enclose the small active-power rounding differences in both cases. The first endpoint passes and the second fails. The maximum feasible multiplier lies between them.

| Voltage band (pu) | IEEE, 0.95 power factor | Packaged loads | What fails first |
|---|---:|---:|---|
| 0.95–1.10 | 1.5266–1.5269 | 1.6277–1.6281 | Low voltage at 639B with B alone, both cases |
| 0.90–1.10 | 2.1800–2.1810 | 1.9564–1.9568 | IEEE low at 639B with B alone. Packaged high at 604C and six other C buses with A and B on |

With the tighter floor the packaged data raise the allowable multiplier by about **6.6%**. With the lower floor they reduce it by about **10.3%**. In the second comparison an idle phase becomes the constraint. A fixed safety adjustment in one direction would miss one of these effects.

**For each row and load assignment, over $0\leq\lambda\leq2.20$, the seven-pattern test and the independent test give the same pass or fail answer.** This is a statement about these bands. Thousands of individual voltage effects have uncertain signs in the first enclosure. The [proof](EU_PROOF.md) bounds their aggregate effect and resolves the few that can affect the decision. It does not assume that extrema of a nonlinear function always occur at corners.

### Two useful regression cases

Every all-on voltage range below is rounded outward to six decimal places. The pass bounds cover the entire independent range. A failure shows one violating dispatch.

| Band and multiplier | Loads | All on (pu) | Independent choices |
|---|---|---|---|
| 0.95–1.10 at 1.60 | IEEE | 0.954691–1.067307 | **Fail**. B alone gives 639B below 0.944664 |
| 0.95–1.10 at 1.60 | Packaged | 0.960561–1.079026 | **Pass**. All within 0.951889–1.090751 |
| 0.90–1.10 at 2.00 | IEEE | 0.927758–1.071964 | **Pass**. All within 0.914362–1.093242 |
| 0.90–1.10 at 2.00 | Packaged | 0.935582–1.086581 | **Fail**. A and B give 604C above 1.101130 |

## What differs in the input?

[Karelix reported a related discrepancy in 2024](https://github.com/e2nIEE/pandapower/issues/2218). We compared each of the [three packaged scenarios](https://pandapower.readthedocs.io/en/v3.3.2/networks/3phase_grids.html) to the IEEE load definitions, profiles and snapshot workbooks. This is an input comparison. We draw no conclusion about the cause of the discrepancy or a defect in a power-flow algorithm.

The IEEE files specify single-phase wye, constant power and a lagging power factor of 0.95. This means $Q/P=\sqrt{39}/19$. In the [3.5.6 wheel](https://pypi.org/project/pandapower/3.5.6/#files), phase A follows that ratio. **On B and C the ratio is about one thousandth as large.** The same scale pattern occurs in the 3.3.2 wheel. The active powers agree within a relative $10^{-7}$ for all 165 matched customer-snapshot records. Compare both [MW and MVAr fields](https://pandapower.readthedocs.io/en/stable/elements/asymmetric_load.html) in the same units.

| Minute | IEEE kW | IEEE kvar | Packaged kvar |
|---|---:|---:|---:|
| 1 | 2.797 | 0.919329 | 0.347663 |
| 566 | 57.358 | 18.852663 | 5.744058 |
| 1440 | 9.698 | 3.187578 | 1.221058 |

For example, LOAD26 on 522B at the peak has 12.659 kW and about 4.161 kvar. The IEEE power sheet displays 12.7 and 4.2. The package gives about 0.004161 kvar. For small loads the sheet can round to zero. The [audit](eu_case.py) therefore also checks the voltage and current sheets. For all 165 observations the relative error in $0.95|V||I|$ versus the profile watts is below 0.00005, and the phase-angle difference agrees with $\arccos(0.95)$ within 0.05°.

## R13 · One change separates the tests

Keep the IEEE loads and change **only LOAD29** at bus 562 on phase A, from power factor 0.95 to **0.80 lagging**, so $Q/P=0.75$. Its peak real power stays 10.471 kW. This is a deliberate stress case. The band is 0.95–1.10 pu.

| Multiplier | What passes | A choice that fails | 639B enclosure (pu) |
|---|---|---|---|
| 1.515 | Every common A fraction, even with independent B and C customers | All B and only LOAD29 on A, at full allowance. Everyone else idle | 0.949266294–0.949266845 |
| 1.5265 | All eight on/off phase patterns, minimum at least 0.950018469 | All A at 20%, B at 100%, C idle | 0.949965150–0.949965677 |

In the first row, increasing most A loads helps the critical B voltages. LOAD29 can move them the other way. Grouping the customers conceals that choice. In the second row, the violation is small enough that reproducing the exact model and voltage base matters.

**A specific repair.** Test all B plus LOAD29 at full allowance with every other load idle. This one pattern alone decides independent feasibility in the modified case for $0\leq\lambda\leq1.527$. The limiting multiplier is between **1.5048** and **1.5050**. The [mixed-case check](eu_mixed.py) proves why this pattern suffices here. A different feeder or power factor needs a fresh argument.

## Solver comparisons

The [DSS-Extensions replay](eu_dss.py) builds lines from the sequence codes and inserts the source and transformer explicitly. Constant power is retained over the test voltages. At the unscaled peak, the largest absolute error against the IEEE OpenDSS snapshot across 2,718 magnitudes is **0.00172 V** with the IEEE loads and **1.77140 V** with the packaged loads, rounded to five decimals.

| Single dispatch | IEEE loads (pu) | Packaged loads (pu) |
|---|---:|---:|
| 1.60, B only, bus 639B | 0.944663556 | 0.951896898 |
| 2.00, A and B, bus 604C | 1.087788716 | 1.101131223 |

The two R13 dispatches gave **0.949266558** and **0.949965402** at 639B, inside the bounds above.

A [separate comparison](eu_pandapower.py) loads the package's own network, runs `runpp_3ph`, then repeats on a fresh in-memory copy with all active-phase MVAr set to MW times $\sqrt{39}/19$. At 1.60 with B alone, the LV minimum changes from 0.952685 to 0.946513. At 2.00 with A and B, the maximum changes from 1.101105 to 1.087715. These are point results on a different network representation, including a different source strength. Neither solver replay proves continuous coverage.

## Independent replay, 14 December 2026

[`eu_replay.py`](eu_replay.py) shares no code with the audit or the proofs. It parses the IEEE CSV files itself, builds each bus's path impedance and solves the 55 constant-power loads in volts and amperes in floating point. The source and transformer follow [§1 of the derivation](EU_PROOF.md#1-circuit-and-normalization). The packaged column divides the B and C reactive ratios by 1,000 as there. The run takes under a minute.

- **IEEE's own solution.** At the unscaled peak the replay differs from the IEEE OpenDSS snapshot by at most 0.00172 V across 2,718 magnitudes, at bus 780B, with a mean of +0.00022 V. The DSS-Extensions replay above has the same largest error. Two separate builds agreeing to that size suggests that the residual is in the snapshot itself, probably its solution tolerance.
- **Point values.** All four DSS single dispatches agree to nine decimals, both IEEE and packaged. The IEEE all-on ranges at 1.60 and 2.00 fall inside the published outward-rounded ranges.
- **Pattern thresholds.** Bisection on the seven patterns gives 1.526758 and 2.180290 with the IEEE loads, and 1.627942 and 1.956573 with the packaged loads, each inside its bracket.
- **Adversarial search.** At each of the four lower bracket ends it tried 20,000 random on/off choices, 6,666 random interior points and coordinate descent from each pattern over five values per customer. It found nothing beyond the pattern extremes and no voltage outside the band. The binding choices were B alone at 639B, and for the packaged loads with the 0.90 floor A and B at 604C, 1.099995 pu. At 1.60 the packaged search range 0.951897–1.090750 lies inside the proved 0.951889–1.090751.
- **R13.** All B plus LOAD29 gives 0.949266558 at 1.515, 0.950005359 at 1.5048 and 0.949990882 at 1.5050, each inside its enclosure. Common A fractions at 1.515 never fall below 0.950796559, above the proved bound 0.950180374. At 1.5265 the seven patterns stay at or above 0.950018696, and A at 20% with B gives 0.949965402 at 639B. A search at 1.5048 found no choice below the LOAD29 witness.

This independently reproduces the circuit construction and the decisive values. A search cannot replace the interval proof. The source and transformer specification reproduces IEEE's published solution at the unscaled peak, but neither replay tests it at the higher multipliers where the claims bind. No human engineering review has been made.

## R15 · What if customers also choose reactive power?

R12 fixes every customer at 0.95 lagging. Now let each customer also choose its ratio of reactive to real power independently, from 0.95 lagging to unity, or from 0.95 lagging to 0.95 leading. [`eu_reactive.py`](eu_reactive.py) uses the replay's solver on the IEEE loads. It compares the seven fixed-ratio patterns, 26 phase patterns that also set each active phase's ratio to an endpoint, and a search over individual choices. The search uses 20,000 random on/off choices with random ratios, 5,000 random interior points and coordinate descent over up to 25 combinations of power and ratio per customer.

| Band (pu) | Seven fixed-ratio patterns | 26 patterns, 0.95 lagging to unity | 26 patterns, 0.95 lagging to 0.95 leading |
|---|---:|---:|---:|
| 0.95–1.10 | 1.526758 | 1.526758 | 1.526758 |
| 0.90–1.10 | 2.180290 | **1.956064** | **1.547579** |

Each entry is the multiplier at which the patterns first fail.

- **The tighter floor is unaffected.** Low voltage at 639B binds with B alone at full lag in all three columns.
- **With the 0.90 floor the fixed-ratio test overstates the allowance.** Phase A at full lag with B at unity raises 604C above 1.10 pu from 1.956. That is 10.3% below the fixed-ratio threshold. With B leading instead, the failure starts at 1.548, 29.0% below. At 2.07 the first pattern gives 1.102970896 pu at 604C, and at 1.86 the second gives 1.110254812, while the seven fixed-ratio patterns still pass. Both values come from a 40-digit fixed-point solve.
- **The packaged-load reversal is one instance.** The packaged B and C loads are almost at unity. Their high-voltage threshold of 1.956573 at 604C is close to the 1.956064 here.
- **No individual choice beat the 26 patterns.** At each 26-pattern threshold the search's smallest margin stayed positive, between 7 × 10⁻¹³ and 5 × 10⁻¹¹ pu, at the same binding rows.
- **The signs explain why.** Finite differences at 300 random choices per case, at both thresholds for 604C and at 2.18 for 639B, gave every customer's power and ratio one sign on that row. For 604C, A raises the voltage with more power and more lag. B raises it with more power and less lag, and C lowers it. Each phase therefore shares the worst endpoint. The interval proof below confirms this.
- **An interval proof settles both bands.** [`eu_reactive_proof.py`](eu_reactive_proof.py) extends [R12's integer interval argument](EU_PROOF.md#5-r15--independent-reactive-ratios) to the ratio choices. Up to 2.00 times the peak with lagging choices only, and up to 1.60 with leading allowed, one phase pattern decides each band. In the 0.95–1.10 pu band every choice passes at 1.5266, and B alone at 0.95 lagging fails at 1.5269, as in R12. In the 0.90–1.10 pu band every choice passes at 1.9560, or 1.5475 with leading. A at 0.95 lagging with B at unity, or B at 0.95 leading, fails at 1.9561, or 1.5476, at 604C and six phase-C buses beyond it. Between those multipliers no other row can fail and that pattern decides these rows. Above them it keeps failing up to the cap.
- **Faces did what a wider interval could not.** Widening the ratio inside [`eu_box.py`](eu_box.py) leaves 27% and 56% of the power-derivative signs unresolved on every row ([`eu_reactive_box.py`](eu_reactive_box.py)). The proof keeps the ratio interval only in the coupling between customers. Each customer's own direct term stays at a ratio endpoint, because its power sensitivity is affine in its own ratio. That alone still leaves 22% and 42% unresolved. The 1–160 rows per bracket end that then fail the allowance are re-enclosed one at a time. Any coordinate with a definite sign moves to its favourable endpoint, and the rest are bounded again on the smaller face. Every such row then passes or is one of the listed failures.
- **Checks.** Floating-point derivatives from the [replay solver](eu_replay.py), for all 55 customers on all 2,718 rows at 20 random choices per ratio range, lie inside the whole-box enclosures. So do 40 points on each decisive face. Deliberately wrong enclosures fail the same test, using one ratio endpoint only or the reactive derivative with its sign reversed. The replay's pattern voltages fall inside every bracket enclosure, for example 1.099998333 pu at 604C at 1.9560, inside [1.099997951, 1.099998762]. A [floating-point preview](eu_reactive_scope.py) had anticipated the result.

The witnesses are definite failures of this model. Up to the stated caps the equivalence with one pattern per band is now an AI-checked interval proof; above them it rests on the search. Customers' actual reactive behaviour and inverter limits are not modeled. Voltage-dependent loads are tested next.

### Voltage-dependent loads

[`eu_zip.py`](eu_zip.py) lets each customer draw its chosen real and reactive power times $(|V|/V_\text{base})^\alpha$, rated at 1.0 pu. The exponent is 0 for constant power, as above, 1 for constant current and 2 for constant impedance, and applies to both powers.

| Band and ratio range | Constant power | Constant current | Constant impedance | Deciding pattern |
|---|---:|---:|---:|---|
| 0.95–1.10, to unity | 1.526758 | 1.592734 | 1.661671 | B alone at 0.95 lagging, low at 639B |
| 0.95–1.10, to 0.95 leading | 1.526758 | **1.575459** | **1.603540** | As above for constant power. Otherwise A 0.95 lagging with B 0.95 leading, high at 604C |
| 0.90–1.10, seven fixed-ratio patterns | 2.180290 | 2.388495 | 2.617018 | B alone, low at 639B |
| 0.90–1.10, to unity | 1.956064 | 2.019787 | 2.084659 | A 0.95 lagging with B at unity, high at 604C |
| 0.90–1.10, to 0.95 leading | 1.547579 | 1.575459 | 1.603540 | A 0.95 lagging with B 0.95 leading, high at 604C |

Each entry is the multiplier, rounded to six decimals, at which the patterns first fail. In the 0.95–1.10 pu band the seven fixed-ratio patterns give the first row.

- **One pattern per band still decides.** At every threshold the search above, with 20,000 random on/off starts and coordinate descent, found nothing beyond the 26 patterns. Its smallest margin stayed between +4 × 10⁻¹² and +8 × 10⁻¹¹ pu.
- **Which pattern decides depends on the load model.** With leading allowed, B alone at full lag decides the 0.95–1.10 pu band for constant-power loads. With current or impedance loads that low-voltage threshold rises faster than the high-voltage one, so A lagging with B leading decides it at 604C. The seven fixed-ratio patterns then overstate even this band, by 1.1% and 3.5%.
- **The fixed-ratio error grows.** In the 0.90–1.10 pu band the 26-pattern threshold lies 10.3%, 15.4% and 20.3% below the fixed-ratio one with ratios to unity, and 29.0%, 34.0% and 38.7% with leading allowed, for constant power, current and impedance.
- **Whether constant power is conservative depends on the rating voltage.** With ratings at 1.0 pu, current and impedance loads raise the 26-pattern thresholds by 1.8–8.8% and the fixed-ratio ones by up to 20%. Rated at 0.95 pu instead, the current and impedance thresholds are multiplied by 0.95 and 0.9025, and every 26-pattern threshold then falls below constant power's. The deciding pattern and the ratios between thresholds do not depend on this choice.
- **Checks.** With exponent 0 the script reproduces the four constant-power thresholds above. A separate 40-digit fixed-point solve of each deciding pattern passes at the six-decimal multiplier just below each threshold and fails 10⁻⁶ above it. Constant-impedance loads make the network linear. A direct linear solve agrees with the iteration to 4 × 10⁻¹⁶ pu and confirms the same brackets.

**Separate real and reactive exponents.** With `--pairs`, real power follows $(|V|/V_\text{base})^\alpha$ and reactive power $(|V|/V_\text{base})^\beta$, for $\alpha$ = 0, 1 and 2 and $\beta$ from 0 to 4, again rated at 1.0 pu. All 15 pairs keep the same two deciding patterns as the table above.

| Band and ratio range | Constant power, $\alpha = \beta = 0$ | $\beta$ = 4 only | $\alpha$ = 2 only | $\alpha$ = 2, $\beta$ = 4 |
|---|---:|---:|---:|---:|
| 0.95–1.10, to unity | 1.526758 | 1.541682 | 1.652438 | 1.670096 |
| 0.95–1.10, to 0.95 leading | 1.526758 | 1.541682 | 1.580758 | 1.627875 |
| 0.90–1.10, to unity | 1.956064 | 1.974960 | 2.069000 | 2.100263 |
| 0.90–1.10, to 0.95 leading | 1.547579 | 1.591583 | 1.580758 | 1.627875 |

- **Every threshold rises with either exponent.** Across the grid, each of the four thresholds increases with every step in $\alpha$ and every step in $\beta$. At 1.0 pu ratings, constant power is therefore the lowest threshold of the 15 pairs in every band, by up to 9.4%.
- **The reactive exponent matters most where leading power decides.** Raising $\beta$ from 0 to 4 adds 1.0% to the three thresholds decided by B lagging or by B at unity, but 2.8% to the 0.90–1.10 pu threshold decided by B leading, more than raising $\alpha$ to 2 adds there (2.1%).
- **Where the 0.95–1.10 pu band switches.** With leading allowed, the low-voltage pattern at 639B decides this band whenever $\alpha$ = 0 and at $\alpha$ = 1, $\beta$ = 4. In the other nine pairs A lagging with B leading decides it at 604C.
- **Checks.** The three pairs with $\alpha = \beta$ reproduce the table above. Every one of the 60 thresholds passed the 20,000-start search, with margins from +5.5 × 10⁻¹³ to +4.2 × 10⁻¹¹ pu, and the 40-digit bracket.

This is a floating-point search at grid points, not an interval proof, and the rise between grid points is not checked.

**Polynomial loads.** Real loads mix the three types. With `--mix`, real and reactive power each follow $w_P + w_I m + w_Z m^2$ in $m = |V|/V_\text{base}$, with shares of 0, ½ or 1 summing to one, chosen separately for the two powers. That gives 36 combinations, again rated at 1.0 pu. The nine pure combinations reproduce the exponent pairs above.

- **A mix behaves like its share-weighted exponent.** Every mixed threshold lies between those of its pure components. Half constant power and half constant impedance gives the constant-current thresholds to within 0.1%, as expected near 1 pu, where $w_P + w_I m + w_Z m^2 \approx 1 + (w_I + 2w_Z)(m-1)$. Weighting the nine pure thresholds by the shares predicts each mixed one to within 0.2% in three of the four columns. In the 0.95–1.10 pu band with leading allowed, where the deciding pattern switches, the error reaches 1.1%.
- **Nothing new decides.** The same patterns decide each band as with single exponents, and constant power remains the lowest threshold in every band.
- **Checks.** All 144 thresholds passed the 20,000-start search, with margins from +6.8 × 10⁻¹⁴ to +4.5 × 10⁻¹¹ pu, and the 40-digit bracket. Rerun after the change, the default mode reproduced every threshold, margin and bracket.

**Non-convex mixes.** Measured ZIP coefficients can be negative or exceed one. With `--nonconvex`, four mixes with a negative share apply to both powers: P/I/Z 1.5/−1/0.5 and 0.5/−1/1.5, whose slopes $w_I+2w_Z$ at 1 pu are 0 and 2, −0.5/1/0.5 with slope 2, and −1/1/1 with slope 3, outside the convex range.

- **The same patterns decide.** Each mix is decided by the same pattern in every band as the pure type with its slope, constant impedance for slope 3. All 16 thresholds passed the 20,000-start search, with margins from +3.3 × 10⁻¹² to +1.5 × 10⁻¹¹ pu, and the 40-digit bracket.
- **The slope sets the threshold.** The three mixes with slope 0 or 2 lie within 0.11% of the pure type with that slope. The slope-3 mix lies 0.1–0.6% above a linear extrapolation from constant current and impedance.
- **Constant power is no longer the lowest.** The mix 1.5/−1/0.5 draws $1+(m-1)^2/2\ge1$ times its rating at any voltage. Its thresholds are 0.02–0.09% below constant power's, 1.525 against 1.527 in the 0.95–1.10 pu band.

This is again a floating-point search at grid points, with four non-convex mixes chosen to bracket slopes rather than measured.

### Measured residential ZIP and customer power factors

[The PF 0.84 heat-pump extension](OCHRE_FEEDER.md) separates the published coefficients used here from the OCHRE implementation. It certifies all 55 independent fractions and a case in which every binary corner misses an undervoltage.

[`eu_measured.py`](eu_measured.py) tests R12 and R15 using published measured residential ZIP models and power factors from [NREL OCHRE](https://github.com/NatLabRockies/OCHRE) (`ochre/defaults/ZIP Parameters.csv`) and [Bokhari et al. (2014)](https://doi.org/10.1109/TPWRD.2013.2285096) — covering appliances from Bokhari et al. (2014), [Hajagos & Danai (1998)](https://doi.org/10.1109/59.667386) (ASHP Heater, NREL OCHRE's default residential heat pump, with steep reactive ZIP $Q(m)=14.78m^2-23.71m+9.93$ and PF 0.84) and [Arif et al. (2018)](https://doi.org/10.1109/TSG.2017.2700436) (Clothes Washer, PF 0.65), plus Bokhari's six Summer residential load strata A–F (PF 0.868–0.937). All loads remain rated at 1.0 pu ($416/\sqrt{3}$ V), and every violating witness is re-verified with a 40-digit fixed-point solve.

- **Measured ZIP breaks R15's 26 patterns even at uniform 0.95 rated PF.** Applying eight uniform measured residential ZIP models across all 55 customers under R15's reactive ranges (0.95 lagging to unity or 0.95 leading) keeps the 26 patterns intact on seven models, but **fails on Hajagos & Danai's ASHP Heater**. At the 26-pattern threshold $\lambda=1.573928$ on 0.95–1.10 pu, both all 26 phase patterns and all common phase fractions pass (B alone gives `639B = 0.950000026 pu`), yet turning on only `LOAD1` (bus 34) and `LOAD3` (bus 70) on phase A alongside phase B drops `639B` to **0.949999551 pu** (40-digit residual 0.0 V). Those two loads sit near 1.055 pu, where the ASHP's reactive ZIP raises $Q/P$ by $1.337\times$ (effective PF 0.915), flipping their sensitivity sign on `639B` while the other 19 phase-A loads still help it.
- **Uniform measured residential PF breaks R12's seven phase patterns without customer heterogeneity.** Holding all 55 customers identical at published residential power factors breaks the seven on/off patterns whenever phase A's aggregate reactive drop makes a partial phase-A load worse for `639B` than either B alone or A+B. On 0.95–1.10 pu, individual witnesses undercut the seven-pattern threshold by **0.24%** for Bokhari Summer Stratum A (PF 0.868, ZIP: 1.491508 vs 1.495162), **0.70%** for Bokhari Refrigerator (PF 0.80, ZIP: 1.467646 vs 1.478062), **1.46%** for Hajagos ASHP (PF 0.84, ZIP: 1.459975 vs 1.481542; **1.64%** on 0.90–1.10 pu, 2.180039 vs 2.216310), and **0.26%** even for constant-power loads at uniform PF 0.84 (1.425281 vs 1.428941). Common phase fractions still catch these uniform-PF failures (negative common-fraction margin at each midpoint), because a uniform partial fraction of phase A already fails.
- **Heterogeneous customer-specific PFs and ZIPs break both seven patterns and common phase fractions.** Assigning Bokhari Summer strata A–F by customer peak load, and drawing three deterministic customer mixes from NREL OCHRE's residential equipment pool (PF 0.65–1.00, tested with both measured ZIP and constant power), breaks the seven patterns in all **16 of 16** tested cases — and passes common phase fractions at the midpoint while failing individual choices in **15 of 16** cases (only `Bokhari Summer A-F (constP)` at 0.95–1.10 pu also shows a $-9.2\times 10^{-8}$ pu common-fraction dip).

| Heterogeneous assignment (55 customers) | Band (pu) | 7-pattern threshold | Individual witness | Gap vs 7-pat | Binding bus & active loads (A, B, C) | Common-fraction margin at midpoint |
|---|---:|---:|---:|---:|---|---:|
| Bokhari Summer A–F (ZIP) | 0.95–1.10 | 1.554917 | 1.554781 | −0.01% | low at 639B (5, 19, 0) | +4.5 × 10⁻⁶ |
| OCHRE mix seed 101 (ZIP) | 0.95–1.10 | 1.463829 | 1.436966 | **−1.84%** | low at 639B (10, 19, 0) | +8.7 × 10⁻⁴ |
| OCHRE mix seed 101 (const P) | 0.90–1.10 | 1.899467 | 1.804714 | **−4.99%** | high at 604C (21, 13, 0) | +1.3 × 10⁻³ |
| OCHRE mix seed 102 (ZIP) | 0.95–1.10 | 1.645235 | 1.621637 | **−1.43%** | low at 899B (10, 19, 0) | +6.9 × 10⁻⁴ |
| OCHRE mix seed 103 (ZIP) | 0.95–1.10 | 1.580001 | 1.558171 | **−1.38%** | low at 639B (9, 19, 0) | +7.0 × 10⁻⁴ |
| OCHRE mix seed 103 (ZIP) | 0.90–1.10 | 2.340970 | 2.309994 | **−1.32%** | low at 639B (9, 19, 0) | +1.1 × 10⁻³ |

The high-voltage failure in `OCHRE mix seed 101 (const P)` at 0.90–1.10 pu (−4.99%) arises from a distinct mechanism from R13: turning on all 21 phase-A loads plus only the 13 high-PF loads on phase B (leaving B's 6 low-PF loads idle) raises `604C` above 1.10 pu while both the seven patterns and common phase fractions pass. These runs are floating-point searches with 40-digit verified failure witnesses, not lower-bound proofs; the true worst individual thresholds may lie slightly lower still.

### Sensitivity-grouped screens and continuous certificates

[`eu_screen.py`](eu_screen.py) tests whether sensitivity-grouped customer subsets recover a compact, exact screen when phase patterns fail, and extends the [scaled-integer continuous proof](EU_PROOF.md#7-sensitivity-grouped-certificates-for-heterogeneous-power-factors) to all eight heterogeneous constant-power cases above.

- **Continuous certificates settle all eight heterogeneous constant-power brackets (and expose a realistic partial-use interior failure).** Generalizing `eu_box.py`'s contraction ball to radius 0.33 (with row-wise iterative face reduction over the union bracket $[L, U]$, 4-segment sub-face splitting when one razor-thin customer straddles zero, and weighted ray monotonicity up to each cap) proves continuously over $[0,\lambda P_j]^{55}$ that **one sensitivity-grouped customer pattern** strictly decides six of eight cases across $[L, U]$ — including the −4.99% `OCHRE mix seed 101` high-voltage failure at `604C` (`[21, 13, 0]` active loads on A/B/C, `[1.8045, 1.8049]`, 89/89 reduced faces) — and certifies continuous `[L, U]` brackets for the remaining two via 4-segment splitting of a single customer (`LOAD48` or `LOAD31`). Notably, a separate AI audit (15 December 2026) discovered that on `OCHRE mix seed 103 (const P) 0.90–1.10 pu`, `LOAD31` genuinely flips sign inside $(0, 1)$, producing a **40-digit partial-use interior failure beating all $2^{55}$ binary corners** (mirroring R13's synthetic `LOAD29` example, here arising from unperturbed NREL OCHRE residential PFs): at $\lambda = 2.1613415884 \in [2.1612, 2.1616]$ (where union-bracket face reduction fixes all 54 other coordinates), both `LOAD31 = 0` (`639B = 0.90003968 pu`) and `LOAD31 = 1` (`0.90000190 pu`) strictly pass, whereas `LOAD31 = 0.77` fails (`0.89999810 pu`, 40-digit residual `0.0 V`; corner threshold `2.161365` vs interior `2.161318`, $-4.7\times 10^{-5}$):

| Heterogeneous case (const P) | Band (pu) | Proof cap ($R$) | Certified bracket $[L,U]$ | Active loads (A, B, C) | Binding row(s) | Reduction |
|---|---:|---:|---|---:|---|---|
| Bokhari Summer A–F | 0.95–1.10 | 1.60 (0.1466) | [1.5108, 1.5110] | (1, 19, 0) | 639B | exact 1-pattern |
| Bokhari Summer A–F | 0.90–1.10 | 2.18 (0.1997) | [2.1569, 2.1572] | (1, 19, 0) | 639B | exact 1-pattern |
| OCHRE mix seed 101 | 0.95–1.10 | 1.50 (0.1768) | [1.3751, 1.3754] | (7, 19, 0) | 639B | 1-split (`LOAD48`) |
| OCHRE mix seed 101 | 0.90–1.10 | 1.82 (0.2146) | [1.8045, 1.8049] | (21, 13, 0) | 604C–639C (7 rows) | exact 1-pattern |
| OCHRE mix seed 102 | 0.95–1.10 | 1.60 (0.1443) | [1.5400, 1.5403] | (10, 19, 0) | 639B | exact 1-pattern |
| OCHRE mix seed 102 | 0.90–1.10 | 2.22 (0.2002) | [2.2013, 2.2018] | (10, 19, 0) | 639B | exact 1-pattern |
| OCHRE mix seed 103 | 0.95–1.10 | 1.60 (0.1539) | [1.5124, 1.5127] | (9, 19, 0) | 639B | exact 1-pattern |
| OCHRE mix seed 103 | 0.90–1.10 | 2.18 (0.2097) | [2.1612, 2.1616] | (9, 19, 0) | 639B | 1-split (`LOAD31`) |

- **A 6–8 pattern operating-point screen matches fine continuous search on 16/17 measured cases (and stays within 0.002% on the 17th).** Seeding from six unloaded linear-sensitivity patterns (one low-voltage and one high-voltage critical bus per phase) plus the seven phase patterns, then iterating operating-point Jacobian sign updates to convergence, yields **6 to 8 unique patterns** that match adversarial and fine 1-D continuous search on **16 of 17** measured cases (margins $+4.4\times 10^{-16}$ to $+8.5\times 10^{-13}$ pu), with only `OCHRE mix seed 103 (const P) 0.90–1.10 pu` exhibiting the tiny $-4.7\times 10^{-5}$ (`0.002%`) interior partial-use dip at `LOAD31 = 0.77` noted above (strictly inside its certified `[2.1612, 2.1616]` bracket). Grouping customers by operating-point voltage sensitivity — rather than by phase — thus restores a compact screen to within 0.002% under diverse residential ZIP and power-factor mixes.

### European EN 50160 (230 V ± 10%) tap settings and Volt-VAR controls

[`eu_screen.py`](eu_screen.py) also re-evaluates the IEEE European LV feeder on the explicit European **EN 50160** voltage band (**207–253 V**, 230 V ± 10%) across transformer secondary taps, pure imports, symmetric PV exports, bidirectional (1× peak import + symmetric export) hosting, and EN 50549 / IEEE 1547 Cat B Volt-VAR droop ($Q/S_{\max} = \pm 0.44$ linearly over 234.6–248.4 V and 211.6–225.4 V, $S_{\max} = E/0.9$).

| Secondary tap (unloaded) | Unscaled peak range (V) | 7-pat import $\lambda$ | Export unity PF (kW/cust) | Export auto Volt-VAR (kW/cust) | Bidir 1× imp + exp unity / Volt-VAR (kW/cust) |
|---|---:|---:|---:|---:|---:|
| 252.19 V (IEEE default 1.05×416/√3) | 238.37–254.73 | 0.1730 | — | — | — |
| 240.18 V (+4.4% above 230 V) | 225.59–242.86 | 1.9218 | 1.7113 | 2.0301* | 1.0320 / 1.2720 |
| 235.75 V (+2.5% above 230 V) | 220.85–238.48 | 1.6625 | 2.2985 | 2.6261 | 1.6067 / 2.0999 |
| 230.00 V (nominal) | 214.68–232.81 | 1.3270 | 3.0581 | 3.6460 | 1.8484 / 2.2322 |

\*Phase-pattern export threshold; autonomous Volt-VAR fails below it under individual exports (see below).

- **Tap setting dominates the import-export trade-off.** At the IEEE benchmark's default 1.05 pu secondary tap (252.19 V unloaded), the unscaled peak already reaches 254.73 V (above 253 V) and the 7-pattern import allowance collapses to $\lambda = 0.1730$. Lowering the tap from 240.18 V to 230.00 V trades 31% of import headroom (1.92 to 1.33× peak) for 79% more unity-PF export capacity (1.71 to 3.06 kW/customer, or 1.03 to 1.85 kW/customer bidirectionally alongside 1× peak imports).
- **Autonomous Volt-VAR breaks phase patterns and common phase fractions even on 55 identical symmetric PV inverters.** At the 240.18 V (+4.4%) tap under continuous autonomous Volt-VAR (where idle inverters stay connected and regulate $Q(V)$), all seven on/off phase patterns and all common phase fractions pass at **2.0300 kW/customer** (maximum 252.999660 V at `906A`, 40-digit residual $3.6\times 10^{-38}$ V). Yet exporting at 2.0300 kW on all 21 phase-A homes plus **11 specific phase-B homes** (`LOAD2, 6, 7, 10, 11, 13, 15, 23, 35, 36, 37`) pushes those phase-B buses further above the 234.6 V deadband into steeper lagging reactive absorption, which via cross-phase mutual coupling lifts `906A` to **253.171911 V** (+0.172 V, 40-digit residual $2.5\times 10^{-38}$ V). That witness remains above 253 V down to **2.0023 kW/customer** (**−1.37%** below the phase-pattern limit; `906A` = 253.000148 V, residual $2.3\times 10^{-38}$ V). A smaller breakdown (−0.046%, A plus 6 B homes `LOAD6, 7, 10, 11, 13, 15`: `906A` = 253.008636 V at 3.6460 kW, 40-digit residual $7.3\times 10^{-38}$ V) also occurs at 230.00 V. Voltage-dependent inverter droop thus turns identical customers at different lateral locations into effectively heterogeneous reactive loads, breaking phase-level screening without any customer diversity.

### Continuous nonlinear ZIP certificates and Clarke-Krawczyk Volt-VAR analysis

[`eu_nonlinear_cert.py`](eu_nonlinear_cert.py) independently audits `eu_screen.py` (5,000 random radius-0.33 complex boxes = 25,000 50-digit checks of `reciprocal_r`, plus 2,989,800 analytic $110\times 110$ Jacobian entries against `derivatives_r` — **0 violations**), audits its own `verifylss`, fused `verifylss_fused` (200 systems = 18,000 50-digit entries) and gap-free 2-D bus-subdivision enclosure `eval_subdiv_all` (50 random boxes = 11,000 50-digit checks — **0 violations**), and certifies **all 10 of 10 measured residential ZIP cases continuously over $[0, 1]^{55}$** across both voltage bands (`0.95–1.10 pu` and `0.90–1.10 pu`) on the single unpartitioned $[0, 1]^{55}$ root hypercube via preconditioned Picard (`T(x,f) = C·1 - (CM)h(x,f) + E·x`) + gap-free bus-wise 2-D subdivision + fused Perron-Frobenius Krawczyk/Rump `verifylss_fused` ([proof details](EU_PROOF.md#8-continuous-nonlinear-zip-certificates-and-clarke-krawczyk-volt-var-analysis)):

| Measured ZIP model | Band (pu) | Certified bracket $[L, U]$ | Root $\theta_0$ | Faces / pts | Outward certified $[0,1]^{55}$ band at $L$ | 40-digit fail witness at $U$ (resid) |
|---|---|---|---:|---:|---|---|
| Bokhari Summer A–F (ZIP) | 0.95–1.10 | [1.5545, 1.5550] | 0.137 | 4 / 0 | [0.950018, 1.096169] | 0.94998534 ($1.8\times 10^{-38}$) |
| OCHRE mix seed 101 (ZIP) | 0.95–1.10 | [1.4367, 1.4372] | 0.222 | 8 / 1 | [0.950011, 1.099888] | 0.94998436 ($6.6\times 10^{-39}$) |
| OCHRE mix seed 102 (ZIP) | 0.95–1.10 | [1.6214, 1.6219] | 0.153 | 7 / 0 | [0.950014, 1.097171] | 0.94998433 ($7.2\times 10^{-39}$) |
| OCHRE mix seed 103 (ZIP) | 0.95–1.10 | [1.5579, 1.5584] | 0.173 | 6 / 0 | [0.950017, 1.093027] | 0.94998507 ($1.2\times 10^{-38}$) |
| Hajagos ASHP (unif PF 0.95, ZIP) | 0.95–1.10 | [1.5737, 1.5742] | 0.194 | 5 / 0 | [0.950001, 1.098887] | 0.94998168 ($2.1\times 10^{-38}$) |
| Bokhari Summer A–F (ZIP) | 0.90–1.10 | [2.2813, 2.2818] | 0.233 | 10 / 4 | [0.900015, 1.099993] | 0.89997999 ($6.2\times 10^{-38}$) |
| OCHRE mix seed 101 (ZIP) | 0.90–1.10 | [1.7907, 1.7912] | 0.284 | 43 / 6 | [0.900796, 1.100000] | 1.1000082 ($1.2\times 10^{-38}$) |
| OCHRE mix seed 102 (ZIP) | 0.90–1.10 | [2.4666, 2.4671] | 0.251 | 43 / 2 | [0.900012, 1.099965] | 0.89998353 ($6.2\times 10^{-39}$) |
| OCHRE mix seed 103 (ZIP) | 0.90–1.10 | [2.3097, 2.3102] | 0.283 | 40 / 2 | [0.900020, 1.099988] | 0.8999859 ($3.9\times 10^{-38}$) |
| Hajagos ASHP (unif PF 0.95, ZIP) | 0.90–1.10 | [2.3119, 2.3124] | 0.321 | 59 / 5 | [0.900004, 1.099999] | 0.89998587 ($7.1\times 10^{-38}$) |

- **All ten measured residential ZIP cases (5/5 on 0.95–1.10 pu and 5/5 on 0.90–1.10 pu) are continuously certified over $[0, 1]^{55}$ without root splitting.** Preconditioned Picard with gap-free bus-wise 2-D subdivision and fused `C @ M` multiplication eliminates the `C @ (M @ J)` wrapping effect that previously blocked the heavy `0.90–1.10 pu` models (where steep reactive ZIP polynomials have $Z_q$ up to 17.4), dropping root contraction to $\theta_0 \in [0.137, 0.321]$ across all ten cases (only 4–8 faces on 0.95–1.10 pu and 10–59 faces on 0.90–1.10 pu, certifying all 10 cases + 40-digit fail witnesses in ~33 s). Every case verifies no-load branch containment ($x = \mathbf{1} \in X_{\text{root}}$, with every sub-face $X_{\text{sub}} \subseteq X_{\text{root}}$ and every outward-rounded anchor box inside $X_{\text{root}}$), proving `eu_screen.py`'s 6–8 pattern screen attains the true continuous optimum to within 0.0005 on every tested measured ZIP model and band — including both `Hajagos ASHP` and the high-voltage `OCHRE mix seed 101` 0.90–1.10 pu case (`604C` hitting 1.1000082 pu at $U = 1.7912$).
- **Global continuous $[0, 1]^{55}$ certification of 240.18 V autonomous Volt-VAR (`[2.0022, 2.0023]` kW/cust, `0.1 W` precision).** Extending preconditioned Picard + gap-free bus-subdivision with a **fused Clarke sensitivity formula** ($G_o = -(M_{\text{all}} - M_{\text{all}} J_{\text{mid}} C_g M_{\text{bus}})(\partial_f I + \Delta J\, G) - (M_{\text{all}} J_{\text{mid}} E_g) G$, which algebraically cancels $J_{\text{mid}} G$ so non-kink inverters contribute zero Jacobian width; audited across 30 upper- and lower-kink boxes with 6,600 50-digit $h_j$, 3,300 float64 and 6 50-digit $G_o$ checks, 0 violations) overcomes the kink obstruction at 240.18 V:
  - At **$E = 2.0022$ kW/customer**, the engine certifies a unique global fixed point on $[0, 1]^{55}$ ($\theta_0 = 0.4976 < 1$, with the no-load autonomous equilibrium $x^*(0) \in X_{\text{root}}$ and every sub-face $X_{\text{sub}} \subseteq X_{\text{root}}$) and proves **all 2,718 bus-phases stay within $[232.336293, 252.999528]$ V $\subset [207, 253]$ V** (outward 6-decimal rounding) in **31 faces and 0 splits**.
  - On `906A`, **8 pure Lebourg Clarke face-reduction steps** collapse all 55 free coordinates to **0 free coordinates with zero branching**, proving that `A(21/21) + 11 B homes` (`LOAD2, 6, 7, 10, 11, 13, 15, 23, 35, 36, 37`) is the **exact unique global maximizer** of `906A` over all $2^{55} \approx 3.6\times 10^{16}$ dispatch corners and all continuous partial exports $f \in [0, 1]^{55}$ (for the float64-instantiated feeder parameters).
  - At **$E = 2.0023$ kW/customer**, a 40-digit `mpmath` solve confirms `A + 11 B homes` violates 253 V (`906A` = 253.000148 V, residual $2.3\times 10^{-38}$ V), closing the global continuous hosting bracket to **0.1 W/customer**. At 2.0300 kW/cust (where all seven phase patterns pass), a single closed-loop sensitivity step from the A-only phase pattern ($\theta = 5.47\times 10^{-13}$) directly recovers `f_star` (`253.171911` V, residual $2.5\times 10^{-38}$ V).
- **Global continuous $[0, 1]^{55}$ certification of 235.75 V (+2.5% tap) autonomous Volt-VAR (`[2.6260, 2.6262]` kW/cust, `0.2 W` precision).** At 235.75 V, unloaded voltages start just above the 234.6 V deadband and the 55-D dispatch landscape is non-convex (coordinate ascent from random starts routinely traps in a false local maximum `A + 14 B` at 252.214 V vs `A-only` at 252.9993 V). Partitioning $[0, 1]^{55}$ via a **3-D octree over exact `Fraction`-normalized electrical-distance phase totals $(w_A, w_B, w_C) \in [0, 1]^3$** with exact affine centered envelopes and unconditionally sound Lagrangian-dual slab enclosures (`dual_weighted_slab_centered`, audited to 50 digits with 0 violations across 1,920 checks + 2,000 block-diagonal checks) certifies a unique global fixed-point branch at $E = 2.6260$ kW/cust ($\theta_0 = 0.8100 < 1$, no-load $x^*(0) \in X_{\text{root}}$, every leaf $X_{\text{leaf}} \subseteq X_{\text{root}}$) and proves **all 2,718 bus-phases stay within $[225.218804, 252.999308]$ V $\subset [207, 253]$ V** across **488 leaves** (1 Lebourg corner-dominance leaf at `A-only`, 84 s). Paired with a 40-digit `mpmath` fail witness at $2.6262$ kW/cust (`A-only`, `906A` = 253.000488 V, residual $3.7\times 10^{-38}$ V), this proves that — unlike 240.18 V (−1.37%) and 230.00 V (−0.046%) — the phase-pattern corner `A-only` attains the true global continuous hosting limit at 235.75 V. The [230 V global proof](VOLTVAR_GLOBAL.md) now separates the continuous and binary thresholds by 0.67–0.69 W per home. With household demand and fixed inverter ratings, [the minute limits](VOLTVAR_DAY.md) and [the unequal allocation](VOLTVAR_ALLOCATION.md) answer a different operating question.
- **Independent AI adversarial audits (15 December 2026)** independently replayed and stress-tested both the ZIP + 240.18 V engine (catching six soundness/hardening bugs, all fixed and verified at 0 violations) and the 235.75 V Lagrangian-dual weighted-slab octree (0 critical soundness bugs across 282 adversarial LP-extremizer 50-digit tests, 315 point/neighbor checks, and a bit-identical fresh replay; [audit details](EU_PROOF.md#8-continuous-nonlinear-zip-certificates-and-clarke-krawczyk-volt-var-analysis)).

## Reproduce

From the repository root, with the original [IEEE ZIP](https://cmte.ieee.org/pes-testfeeders/wp-content/uploads/sites/167/2017/08/European_LV_Test_Feeder_v2.zip) and [wheel](https://pypi.org/project/pandapower/3.5.6/#files) in the current directory, use Python 3.10 or newer. The audit uses the standard library. The proofs require NumPy (tested with 2.4.4) and only the ZIP. `eu_measured.py` also requires `mpmath`. They verify a proposed bracket and stop on an unresolved decisive inequality. The inputs remain external.

~~~sh
d=projects/grid-envelopes
z=European_LV_Test_Feeder_v2.zip
w=pandapower-3.5.6-py3-none-any.whl
python3 "$d/eu_case.py" "$z" "$w"
python3 "$d/eu_box.py" "$z"
python3 "$d/eu_mixed.py" "$z"
python3 "$d/eu_replay.py" "$z"
python3 "$d/eu_reactive.py" "$z"
python3 "$d/eu_reactive_scope.py" "$z"
python3 "$d/eu_reactive_box.py" "$z"
python3 "$d/eu_reactive_proof.py" "$z"
python3 "$d/eu_zip.py" "$z"
python3 "$d/eu_zip.py" "$z" --pairs
python3 "$d/eu_zip.py" "$z" --mix
python3 "$d/eu_zip.py" "$z" --nonconvex
python3 "$d/eu_measured.py" "$z"
python3 "$d/eu_screen.py" "$z"
python3 "$d/eu_nonlinear_cert.py" "$z"
~~~

The audit checks SHA-256 before reading the inputs. The archive digest is `47fcb8188d958426cdeae225e3b82591c55a97e70e0e65dc6b7ce8e560446ddc`. The wheel digest is `b6d15d0d506136fd0b8d58a18c2e05ad4947fe1c8d5db2b74c9615cbb473c877`. For the optional replays use separate environments with DSS-Python 0.15.7 (DSS C-API 0.14.5) and pandapower 3.5.6 respectively.

~~~sh
python3 "$d/eu_dss.py" "$z" "$w"
python3 "$d/eu_pandapower.py" "$z"
~~~

**Limits and next evidence.** AI derivation, implementation, solver comparisons, a [separate AI proof and model audit](EU_PROOF.md#6-independent-ai-review-15-december-2026) (which also checks the circuit against IEEE's GridLAB-D peak snapshot to 0.000034 V), continuous sensitivity-grouped certificates for all 8 heterogeneous constant-power mixes (`eu_screen.py`, primitives audited to 50 digits with 0 violations), continuous $[0, 1]^{55}$ preconditioned Picard + fused Perron-Frobenius Krawczyk certificates for **all 10/10 measured residential ZIP cases** across both 0.95–1.10 pu and 0.90–1.10 pu bands, and **global $[0, 1]^{55}$ continuous autonomous Volt-VAR certificates at both 240.18 V (`[2.0022, 2.0023]` kW/cust, 31 faces / 0 splits, uniquely proving `A + 11 B homes`) and 235.75 V (`[2.6260, 2.6262]` kW/cust, 488 weighted-slab octree leaves, proving `A-only` attains the global continuous limit)** (`eu_nonlinear_cert.py`, separately AI-audited and hardened on 15 December 2026). Human mathematical and distribution-engineering review remain open. Exact-rational CSV input enclosures for the earlier ZIP and higher-tap tests, thermal limits, time-series state (storage/thermal inertia), volt-watt curtailment and operator policies remain open. No feeder setting, physical capacity gain or emissions effect follows. Useful next tests are adding household demand at 230 V and testing whether an external continuous solver reproduces these limits.
