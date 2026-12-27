# Water removal and finite step widths at 66 bar

The nominal 12-section budget requires a steady transfer of 0.0352 mol water per mol CO₂. That is 0.0852 mol water/kg at 2.42 mol CO₂/kg. **Independent water sites at 47 kJ/mol fail this test.** Stronger sites could improve release on heating if cold affinity is held fixed. They also consume heat. A separate water drain or coupled adsorption mechanism would require a new balance.

## Water lift

Take 34 and 145 °C, L = R/(1/Tcold − 1/Thot) = 9.6204 kJ/mol and a hot water fugacity of 1.7839 bar at the design composition. At a common water loading, constant differential heat H requires

    H ≥ L ln(fW,hot / pW,cold).

At the cold inlet pW = 0.012191 bar, so H ≥ 47.97 kJ/mol. At the final exhaust pW = 0.002 bar, H ≥ 65.36. The [measured unary value for dmpn, Fig. S30](https://ndownloader.figshare.com/files/9320071#page=31), is 47 ± 1 kJ/mol at 25–40 °C. Applying it to the full temperature interval and every section is a hypothesis.

If each section transfers water in proportion to capture, the respective inlet and outlet weighted H requirements are 52.58 and 53.88 kJ/mol water. Applying the CO₂ design's 0.8 pressure factor at both ends increases them to 56.88 and 58.17. The costs below use section outlet values. These thresholds specify a family of hypothetical water sites. They do not prove enough sites or fast water transport.

**Allow each section to release a different gas composition.** Consider lumped sections at steady flow with monotonically decreasing gas inventories along the cold path, no transient concentration pulses and direct equilibrium release to 66 bar. Let w be inlet water, d the outlet dry gas and c captured CO₂ per mole of raw gas. Even allowing all CO₂ to leave the cold gas before water, pW ≤ w/d bar. For zᵢ mol water per mol CO₂ in hot gas, assume fW ≥ F zᵢ. Then

    zᵢ ≤ (w/d) exp(H/L) / F
    wnext ≥ w max[0, 1 − c exp(H/L)/(d F)].

Here F is a numerical value in bar. At 145 °C and 66 bar the CoolProp 7.2.0 HEOS imposed gas branch gave a sampled minimum fW/zᵢ = 46.11 bar over 0.0001–0.1000 in 0.0001 steps. Use F = 45 as an assumption for this range. Applying the recurrence over the original sections gives **at least 5,476 ppmv water in the exhaust** at H = 47, instead of 2,000, and at most 0.02745 mol water/mol CO₂ removed. Even F = 40 gives 4,683 ppmv. At F = 45 meeting 2,000 would need H ≥ 52.50 before driving margins. This bound excludes entrained liquid, operating the bed against a lower pressure, assisted water removal, cooperative water chemistry and transient redistribution.

## Finite CO₂ transitions

Test a Hill isotherm with saturation loading 3 mol/kg and fractional loading 1/[1+(fstep/f)ⁿ]. Let r ≥ 1 be the ratio of uptake to release step fugacity at the hot temperature. When H is the reversible uptake isostere magnitude, the available log-pressure range after allowing for hysteresis is

    B = H/L − ln(fhot / pcold,out) − ln r.

Use the same B across the sections, adjusting H at each cut. Centering each step so the two log driving forces are B/2 maximizes the equilibrium swing at **3 tanh(nB/4)**. This follows by differentiating the difference of the two logistic loadings. It assumes the same shape at both temperatures. In a flow bed different elements see different cold pressures. Using the section exit throughout is a design convention.

At the original dry sizing, B = −2 ln(0.8), requiring n > 10.015 for finite-time delivery of 2.42 mol/kg. At n = 12 the equilibrium swing is 2.614. Even allowing perfect sensible recovery, no gas reloading and 47 kJ/mol for water, the heat cap allows mean CO₂ H of only 65.45 kJ/mol. At the wet fugacity this leaves B ≤ 0.8543 and requires n > 5.23 at r = 1. A cold rise of just 2.2 K consumes the final section's cold pressure margin in the original design.

**Empirical shape test without a Hill fit.** Keep the dry 40 °C shape from [Milner SI Fig. S7](https://ndownloader.figshare.com/files/9320071#page=11), allowing each section to translate it arbitrarily along log pressure. Compare two loadings separated by B on that axis within the measured range. Read 30 points on the authors' fitted line and allow ±4 horizontal pixels (about ±5.5% pressure) and ±0.10 mol/kg vertically. For each possible rich interval, bound the rich loading above by its next marker. Bound the lean loading below by the highest marker guaranteed below the lean pressure. Monotonicity then gives a maximum swing of **at most 1.88 mol/kg at the original B and 2.17 at the heat limit**. Reaching 2.42 needs B of at least 1.089 and mean H of at least 67.71 kJ/mol within this family. The plot tolerances are sensitivity assumptions. A shape that changes with temperature, hydration or chemistry needs its own test.

For costs use the previous shared-cooling model at $300 per installed kW/K and $6/kg media renewed every ten years. Keep the 12 original cuts, no hot void reload, free 20 °C cooling supply, spare cooling equipment and ideal gas-side transfer. Recompute linear driving force contact times using 2.42 divided by the equilibrium swing. Optimize mean heat and sensible recovery while retaining both pressure margins. Use 57.66 bar CO₂ fugacity and the 58.17 kJ/mol mean water requirement. Use 100 as a numerically sharp limit. No tested material is assigned these shapes or lifetimes.

| n | r | s/cycle | t active | Subtotal, $/t | Left for all missing items |
|---:|---:|---:|---:|---:|---:|
| 100 | 1.00 | 1,163 | 389 | 5.546 | 0.294 |
| 20 | 1.00 | 1,202 | 402 | 5.558 | 0.282 |
| 12 | 1.00 | 1,514 | 507 | 5.649 | 0.191 |
| 12 | 1.10 | 1,654 | 554 | 5.825 | 0.015 |
| 10 | 1.10 | 2,047 | 686 | 6.006 | −0.166 |

These values **exclude** the earlier $0.25/t placeholder for vessels, switches and other gaps. As a control, retaining the old dry sizing, 47 kJ/mol water and the placeholder reproduces $5.787/t for a sharp step. Finite n = 12 alone gives $5.890/t with the dry gas proxy or $5.864/t with the reduced CO₂ fugacity at fixed step locations. The cost model omits any additional heat dissipation from hysteresis.

## Test the dryer assumption

At the cooled product dryer the assumed saturation enhancement E = yW P / psat was 1.4. [Meyer and Harvey, Tables 2 and 5](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=917841) measured **1.7705 at 30 °C and 50.055 bar** with 0.75% expanded relative uncertainty for that isotherm. Their data end near 50 bar. At the same point [Spycher et al., Tables 1–2 and Appendix B](https://doi.org/10.1016/S0016-7037%2803%2900273-4) give 1.640 in this calculation. A forced gas reciprocal water fugacity coefficient gives 2.008, which omits liquid corrections and is only a proxy.

At 66 bar the Spycher model gives 1,381 ppmv saturated water, E = 2.147, and 1.285 mol dissolved CO₂/kg condensate. Use that at the condenser, varying the exhaust sweep from 2,000 ppmv in 200 ppmv steps. Preserve the earlier approximate membrane driving pressure pW/E. The 200 ppmv dry product target permits sweep water below 13,200/E ppmv. Optimize the sharp case first and report n = 20 at the selected sweep. Costs exclude pressure equipment and all other missing items as above.

| Dryer case | Added water resistance, s/m | Sweep ppmv | Product area, m² | Sharp $/t | n = 20 $/t |
|---|---:|---:|---:|---:|---:|
| Previous E = 1.4 | 0 | 2,000 | 72 | 5.546 | 5.558 |
| Previous E = 1.4 | 0 | 8,200 | 160 | 5.507 | 5.518 |
| Spycher | 0 | 2,000 | 163 | 5.563 | 5.575 |
| Spycher | 0 | 4,400 | 231 | 5.553 | 5.564 |
| Spycher | 500 | 2,000 | 938 | 5.836 | 5.847 |
| E = 2.8 stress | 500 | 2,000 | 1,475 | 6.223 | 6.235 |

Only the Spycher cases adjust dissolved CO₂ in the high-pressure drain. The 2.8 stress reflects the reciprocal water fugacity coefficient at 200 ppmv under imposed gas conditions. The 500 s/m example is a sensitivity. [Shamu et al., Figs. 6–7](https://pure.tue.nl/ws/portalfiles/portal/144699979/1_s2.0_S2212982019301258_main.pdf#page=7) measured a much larger resistance in a different geometry. Relaxing sweep dryness saves about one cent per tonne in the resistance-free Spycher case. At 500 s/m the remaining sharp-step budget falls to **$0.004/t** before vessels or switching.

For n = 20 with 2,000 ppmv sweep and the Spycher assumptions, the subtotal crosses $5.84/t between **490 and 491 s/m**. Reserving the earlier $0.25/t for all gaps moves that crossing to **39–40 s/m**. Both brackets hold at 1,024 and 4,096 integration intervals. These are numerical thresholds under the assumed membrane selectivity. Measure water permeance, CO₂ loss and dew point together at the proposed pressure.

Run `python3 -B model/sorbate.py`, `python3 -B model/steepness.py` and `python3 -B model/dryer.py` in this directory with Python 3.10+. The first and third also accept `--heos` with CoolProp 7.2.0. The dryer script selects sweep settings using 128 integration intervals and recomputes the reported rows at 1,024. The scripts reuse the repository's humid model without changing it.
