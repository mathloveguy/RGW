# Can two neighboring diamines rescue the dry loading?

**The 5 Å pair suggests an experiment, with no basis yet for assigning it the 218 response.** Two terminal carbamic acids make short, reciprocal hydrogen bonds in the calculated geometry. The inexpensive model predicts enough CO₂ under some entropy assumptions. Repricing the two dry endpoints at a larger electronic basis reverses the prediction. Even arbitrarily strong binding of the first CO₂ cannot rescue the dry loading at that endpoint ratio. For humid air, the decisive question is whether water can enable two-carbon occupancy without exceeding its own mass limit.

[Chemistry and references](../molecular/README.md) · [Mass targets](../sites/README.md) · [Explicit shared ring](../ring/README.md) · [Computed energy and uptake table](ladder.csv) · [Coordinates](relaxed/)

## What the fixed distance represents

E is CH₃NH–CH₂–CH₂–NH₂ and G is CH₃NH–CH₂–C(CH₃)₂–CH₂–NH₂. The first carbon of each methyl cap represents the attachment position. Fix these two carbons at 5.0, 7.5 or 10.0 Å separation. The nitrogens can move. No aromatic ring, polymer strain, dielectric continuum, bulk water or competing network is present. This artificial restraint can stabilize a geometry that a real graft cannot reach. Compare the [support analysis](../ring/SUPPORT.md).

In the [dry relaxed G endpoint](relaxed/G_AA_0_5.0_0_dft.xyz), zero-based oxygen pairs (9,37) and (10,36) span 2.545 and 2.552 Å. Hydrogen 53 is 1.025 Å from O37 and 1.537 Å from O9. Hydrogen 26 is 1.016 Å from O10 and 1.544 Å from O36. The two carbamic acids retain their protons by nearest-atom assignment. The geometry is consistent with a hydrogen-bonded dimer. It gives no rate of forming or dissociating the dimer.

## What changed the prediction

All energies below are per mole of CO₂. Subtract a free CO₂ calculated at the same electronic level. For two-carbon uptake use (E₂ − E₀)/2 − Egas. The first and second entries in the first three rows use their own singly occupied structure. Negative electronic energy favors association.

| G at 5.0 Å | First | Second | Mean, kJ/mol |
|---|---:|---:|---:|
| [Initial GFN2-xTB search](cooperation.csv) | −50.23 | −100.81 | −75.52 |
| [After deleting guests and reoptimizing](revised.csv) | −59.84 | −91.20 | −75.52 |
| [Tighter GFN2 optimization](ladder.csv) | −75.54 | −75.92 | −75.73 |
| [r²SCAN-D4/def2-SVP on the deletion-screen geometries](vertical.csv) | −66.55 | −122.98 | −94.77 |
| [r²SCAN-D4/def2-SVP after relaxation](relaxed.csv) | | | −89.26 |
| [r²SCAN-D4/def2-TZVP single points on the SVP endpoints](relaxed.csv) | | | −64.48 |

The initial second-minus-first difference of −50.57 kJ/mol shrinks to −0.38 with tighter optimization. Much of that apparent cooperation came from missing a low singly occupied conformer. The mean barely moved. As a separate sensitivity, changing from the relaxed SVP result to the TZVP evaluation changes that mean by **+24.78 kJ/mol**. The numerical integration grid also changes from level 1 to 2. These calculations do not isolate basis error from all other errors or establish convergence to the basis limit. Endpoint rows deliberately omit the incremental split.

At 298.15 K, a 1 bar gas standard state and a 100 cm⁻¹ floor applied to oscillator entropy only, the [harmonic correction](../molecular/analysis.py) from the tight GFN2 structures is **+54.23 kJ/mol CO₂**. This same correction is borrowed for both DFT endpoint comparisons. It omits configurational populations and the entropy of spinning the entire pair about the line of the pins. There is no DFT frequency validation of the pair. The resulting standard dry free energies are −21.50, −35.03 and −10.25 kJ/mol CO₂ for tight GFN2, relaxed SVP and TZVP on SVP geometries respectively. The matched dry test uses the same 40.935 Pa CO₂ as 420 ppm dry air at 100 kPa and 80% RH. Dilution therefore costs another 19.34 kJ/mol CO₂.

The [ladder](ladder.py) uses one representative for each occupancy (n CO₂, w water). For GFN2 it includes n = 0, 1, 2 and w = 0, 1, and varies the statistical weight of n = 1 between 1 and 2. Each weight is multiplied by

    (pCO₂/p°)^n (pH₂O/p°)^w exp[(n δ − ΔG°(n,w))/(RT)].

Here ΔG°(n,w) denotes the standard association free energy relative to the empty dry pair and the free gases, and δ is a hypothetical uniform favorable shift per CO₂. Normalize all weights together and multiply each mean occupancy by N/2. The [B90 proposal](../sites/grafts.csv) gives N = 3.258364 mol accessible G tethers per kg of dry finished medium. Assume, very favorably, that every one has exactly one partner at this spacing. N counts whole diamines. This site density does not transfer to the shared-ring precursor.

With single-state weight 2 and δ = 0, GFN2 gives **2.527 mol/kg** dry at the 100 cm⁻¹ floor. Changing the floor to 30 or 150 gives 2.948 or 2.129. The 218 carbon target of 2.361 lies inside that range. Its one-water simulation at 100 gives only 0.000153 mol water/kg. That statistic excludes multilayer uptake, water on support and water-mediated collective changes. Using it as a total water measurement would be unjustified.

## A test independent of the unknown singly occupied energy

Write r for the weight ratio of doubly occupied to empty dry pairs and u for the corresponding single-to-empty ratio, summed over any singly occupied states. Hold r fixed at the value from the two chosen endpoints. With no extra stabilization,

    D = 2 mean_G − 2 RT ln(pCO₂/p°)
    r = exp(−D/RT)
    Cdry = (N/2) (u + 2r)/(1 + u + r).

This last ratio is a weighted average of 1 and 2r/(1+r). For r ≤ 1, **Cdry ≤ N/2 for every u ≥ 0**. At all four entropy floors D is positive for TZVP with the borrowed correction. At 100 cm⁻¹, D = +18.177 kJ/mol of pairs, so r = 0.000654. Ignoring singles gives 0.00213 mol/kg. Adding singles could raise this enormously, but the ceiling remains **1.62918 mol/kg**. This distinction matters when interpreting `single_weight=0` in [ladder.csv](ladder.csv).

For a dry target Q > N/2, the best possible single-state weight once the target is reachable is zero. A necessary shift per CO₂ to reach Q is therefore

    δ ≥ [D + RT ln(Q/(N − Q))]/2.

For Q = 2.361344975 mol/kg the TZVP result requires **10.29 kJ/mol** at 100 cm⁻¹, varying from 8.86 to 11.40 over the four floors. This is a dry comparison with the carbon component of a humid target. New double-occupancy conformers or support interactions can change r. There is no material-independent lower bound here.

### How much could local hydration help?

Suppose all pairs without bound water retain that same conditional dry ratio at the matched CO₂ pressure. Each hydrated pair may bind up to two CO₂, regardless of the number of waters, and consumes at least one water that cannot also hydrate another pair. With H mol hydrated pairs/kg and W mol total water/kg, H ≤ W. For r ≤ 1,

    C ≤ (N/2 − H) × 1 + 2H ≤ N/2 + W.

* **7269** allows W ≤ 0.479905. Its resulting carbon ceiling is 2.10909 mol/kg, below 2.51146. Even giving each water a fully loaded pair cannot meet both targets at the computed ratio.
* **218** requires W ≥ 0.73216 for C = 2.36134 under this mechanism and allows W ≤ 1.61698. There is room for a hydration mechanism. The six-state GFN2 calculation cannot establish it at the TZVP energies.

A shared water bridge across multiple pairs, long-range ordering, additional active sites or a changed dry endpoint ratio would invalidate this exclusion. Measure carbon and total water on the same finished sample. Use the [paired gas assay](../sites/LAB.md) at equal CO₂ partial pressure, with an isolated-tether control and a verified neighboring-tether specimen. Measure the number of accessible neighbors first. If humid loading exceeds the bound, investigate nonlocal hydration, the dry population model and measurement closure before extrapolating to cycles.

## Search and reproduction

* [Build starts](packed.py) from the [seeded capped structures](../molecular/geometry.py). Each of six position patterns BB, BA, BI, AA, AI and II has six placements, two hydration states, three distances and two chemistries. B is free, A is terminal attachment and I is attachment at the tethered secondary nitrogen. Include proton-transferred starts. Screen 432 relative orientations per placement for clashes and close contacts. From [432 local optimizations](attempts.csv), 339 converge and pass the geometric screen at a maximum force of 0.025 eV/Å. Compare heavy-atom adjacency at 1.85 Å, assign hydrogen to its nearest heavy atom within 1.32 Å and require identifiable water within 3.65 Å of N or another O.
* Keep the [lowest qualifying energy](local.csv) per chemistry, gap, carbon count and hydration count. [Delete](strip.py) a water or one bound CO₂ with proton return and optimize again. Of [54 starts](deleted.csv), 47 qualify, improving 9 of the [36 retained states](selected.csv) by over 0.01 kJ/mol. This is a finite search. The [vertical check](electronic.csv) includes E at 7.5 Å and G at 5 and 7.5 Å, isolated controls and free gases.
* [Tighten](soft.py) six G states at 5 Å to 0.0015 eV/Å with [restarts](refinement.csv). Compute symmetric finite-difference GFN2 force curvature at ±0.005 Å. Remove the six fixed coordinates, mass weight and project out one axial rotation. All [six spectra](modes.csv) are positive with 3A − 7 internal modes for A atoms, the softest at 2.56 cm⁻¹. The [DFT relaxations](pair_relax.py) on selected initial geometries instead use 0.019 eV/Å on movable atoms, with fixed-site forces retained. The [larger basis](basis.py) uses full-cluster energies. No counterpoise correction was applied to CO₂ addition.

For offline arithmetic run `python3 evaluate.py` and `python3 ladder.py` here with the exported CSV files and Python 3.12. For the costly molecular search use the [same environment](../molecular/requirements.txt) and [gas references](../molecular/README.md). Set W to a fresh writable directory outside the report. The last commands reproduce the dry endpoint comparison. Additional converged states, if present, can also be exported.

```sh
python packed.py "$W/pairs" E G
python report.py "$W/pairs"
python strip.py "$W/deleted"
python overlap.py "$W/pairs" "$W/deleted"
python vertical.py "$W/vpoints" E7.5 G5 G7.5
python evaluate.py "$W/vpoints"
python soft.py "$W/axes"
python soft.py "$W/tight" "$W/axes"
python soft.py "$W/retry" "$W/tight"
python soft.py "$W/focus" "$W/retry" --long
python pair_relax.py "$W/pairKS" G5:00 G5:20
python basis.py "$W/pairKS" "$W/pairTZ" --dry
python ladder.py "$W"
```
