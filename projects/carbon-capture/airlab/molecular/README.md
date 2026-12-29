# A methyl-capped diamine is insufficient in this model

**Do not assign the hypothetical 218 performance to the cheapest E graft.** In an isolated-site calculation that includes the entropy cost of removing CO₂ from a 420 ppm dry air stream, E misses the wet carbon loading requirement by **45–49 kJ/mol** of extra stabilization depending on the low-frequency entropy convention. The more shielded G variant binds CO₂ more strongly on the primary branch in the electronic calculation, but its free sites still attract water. This is a test of local chemistry. It cannot predict the actual capacities of a packed polymer, where intermolecular proton acceptance, hydrogen bonds, water networks, confinement and dielectric response can change the sign of binding free energies.

[Prior question](PLAN.md) · [1,732 starts](search.csv) · [DFT structures and energies](levels.csv) · [Association cycles](association.csv) · [Signed modes](modes.csv) · [Thermal estimates](thermal.csv) · [Loading diagnostic](weights.csv) · [Coordinates](xyz/) · [Coupled tethers](../neighborhood/README.md)

## What changed chemically?

After benzyl substitution the proposed tethers can accept a proton near the terminal primary amine. E has an ethylene spacer, P a trimethylene spacer and G a central geminal dimethyl group on P. T is a tertiary acceptor analogue. In the smaller calculation a methyl group replaces the benzyl group. Prefix B indicates the separate benzyl-capped check. Neither cap represents the full polymer. See [construction and mass balance](../sites/README.md) and a [mechanistic study of supported amines](https://pmc.ncbi.nlm.nih.gov/articles/PMC5678289/).

Give each structure a free state B, or a CO₂ attached to a terminal primary (A) or tethered secondary (I) amine, with a further start from the corresponding proton transfer state (Z or J). T has no neutral secondary branch. Test each with zero or one water. Release the starting proton arrangement in the optimization. Reject changes in the intended heavy-atom connectivity, hydrogens with no close heavy atom and water that is no longer identifiable and bound by the geometric screen. The code keeps the actual hydrogen counts. The geometric test alone does not assign spectroscopic species.

[Generate](geometry.py) 12 candidate conformations per state from seeded [RDKit ETKDGv3](https://www.rdkit.org/docs/RDKit_Book.html#conformer-generation) and MMFF ranking, adding water near different heteroatoms. Run [GFN2-xTB](https://doi.org/10.1021/acs.jctc.8b01176) via [tblite](https://tblite.readthedocs.io/en/latest/users/ase.html) both in vacuum and with an ALPB toluene environment. Of 1,732 starts including reference gases, 1,639 reached the optimizer criterion and 1,612 passed the joint geometry check. Results come from finite searches. A continuum calculation here is a polarity sensitivity, with both free species also in that continuum. Do not treat it as uptake from gas.

Select the lowest qualifying vacuum energy within each position and hydration class. Keep the 46 [initial geometries](xyz/initial/) for independent calculation. Of those, optimize all 24 methyl and gas-reference geometries with [r²SCAN-D4](https://pubmed.ncbi.nlm.nih.gov/33588552/) in [PySCF](https://pyscf.org/user/dft.html) plus the D4 library. Use restricted singlets, density fitting with def2-universal-jfit, def2-SVP, grid level 1 with response, and BFGS with a GFN2 curvature preconditioner. Stop at maximum atomic force 0.014 eV/Å or 65 steps. T_B_1 required a continuation. Calculate separate def2-TZVP single-point energies at grid level 2 on the retained geometries. Energy convergence and harmonic stability are distinct checks.
## Four linked energies

For the empty, carbonated, hydrated and doubly occupied geometries call the energies B, C, W and X. Subtract isolated CO₂ and H₂O consistently. Then (C−B−CO₂) + (X−C−H₂O) = (W−B−H₂O) + (X−W−CO₂). The mixed difference X+B−C−W measures the energetic coupling. For water association the counterpoise estimate adds the electronic energy difference between each frozen fragment in its own basis and in the full basis with ghost functions. D4 requires no ghost correction. Do not split a covalent adduct into arbitrary charged CP fragments. Residual basis dependence therefore remains, especially for CO₂.

| Tether and site | Dry CO₂ | Water on free tether | Water on loaded tether | CO₂ on hydrated tether |
|---|---:|---:|---:|---:|
| E primary | −28.98 | −38.02 | −45.91 | −36.87 |
| E secondary | −30.70 | −38.02 | −51.82 | −44.50 |
| P primary | −35.53 | −45.01 | −50.03 | −40.55 |
| G primary | −38.76 | −36.31 | −39.13 | −41.58 |
| G secondary | −31.84 | −36.31 | −28.63 | −24.16 |
| T primary | −38.46 | −31.84 | −41.49 | −48.12 |

These are **electronic** kJ/mol from selected local structures. E uses the corrected hydrated reference below (TZVP_min_CP). The other entries are TZVP_CP, without a complete frequency validation for both branches. Water CP corrections are several kJ/mol. The G primary result has weaker first-water binding than P on both sides of carbonation. T attracts more water when carbonated. A dry hydrophobicity ranking is insufficient. None of these geometries measures the total condensed water in a real support.

## A failed frequency check changed the result

* Level 0 in [modes.csv](modes.csv) denotes GFN2 finite differences. Level 3 denotes a density-fitted analytical Hessian plus numerical D4 curvature. Grid motion is disabled in the analytical electronic Hessian. Ten of fourteen such structures have a negative lowest frequency. Use them only to diagnose numerical sensitivity.
* Level **12** denotes central differences of fully grid-responsive def2-SVP gradients evaluated at **grid level 2**. The tag 12 distinguishes this algorithm from the analytical one. Use ±0.005 Å, SCF energy tolerance 2 × 10⁻¹⁰ hartree, symmetrize, mass-weight, and project out five or six external modes. Retain maximum Hessian asymmetry and energy-curvature and slope consistency errors in atomic units. For the E secondary dry adduct, a −217 cm⁻¹ analytical mode becomes +56 cm⁻¹. These gradients were calculated on stationary candidates originally optimized on a different grid.
* The free hydrated E geometry retained a −84 cm⁻¹ mode even with grid response. [Moving both ways](branches.csv) along this mode lowered the energy by 1.21 and 6.03 kJ/mol. The latter failed the first 50-step force cutoff. [Restarting](refined.csv) it with a fresh preconditioner gave 0.0028 eV/Å and a lowest finite frequency of **+63.7 cm⁻¹**. This changes water association from −34.19 to −38.02 kJ/mol at TZVP with CP. The old result stays visible for provenance. All E and reference modes used in TZVP_min_CP are positive. This rules out one saddle, without proving a global minimum.

## From electronic energies to an air loading diagnostic

Use a 1 bar standard gas at 298.15 K. Add internal harmonic zero-point and thermal energies. Add 3.5 RT to free linear CO₂ and 4 RT to free water for ideal gas translation, rotation and pressure-volume work. For gases take total molar entropies 213.785 and 188.835 J/mol/K from NIST [CO₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=1) and [water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1). For bound clusters omit free translation and rotation, and use internal oscillator entropy with an entropy-only frequency floor of 30, 60, 100 or 150 cm⁻¹. This is an anchored-site approximation, with no calibration to polymer vibrational or configurational entropy. The diagnostic tables flag imaginary modes and use absolute frequencies to expose the size of a failed approximation. We exclude combinations with modes below −30 cm⁻¹ from weights and use only positive spectra for the main E conclusion.

For a single representative of each channel, use weights 1, C, W, X where C sums exp(−ΔG°/RT) pC/p° over carbon channels, W uses pW/p°, and X uses the two-gas product of activities with the total association free energy. Count the hydrated empty tether **once**. Divide C+X and W+X by the total weight and multiply by accessible mol/kg. Use the [same wet partial pressures](../sites/README.md) throughout. No multiplicity factor beyond the two attachment sites is fitted. With N accessible sites and desired loading Q, the extra favorable energy to be added equally to the carbonated states is

    RT ln{[Q/(N−Q)] × (1+W)/(C+X)}.

At the 100 cm⁻¹ entropy floor and N = 3.939, E requires 47.06 kJ/mol for 218, a very large failure even allowing for entropy uncertainty. Small predicted water loading in this limit is unsurprising because the carbonated states are exceptionally rare. Even a model producing negligible water can be useless for air capture. Look for a missing cooperative or ionic mechanism before targeting faster kinetics.
## Reproduction

Run `python3 analysis.py` here with the exported CSV files for an offline analysis. For a full calculation use a separate directory and the [environment versions](requirements.txt). A full run consumes many CPU hours. Repeat choices may differ with numerical libraries and optimizer ties. Save intermediates. Below, W is an existing writable working directory outside this report.

```sh
python geometry.py "$W/molecules" 12 1 reference E P G T BE BP BG BT
python select_starts.py "$W/molecules" "$W/picked" "$W/modes" reference E P G T BE BP BG BT
python relax.py "$W/molecules" "$W/density" 1 reference E P G T
python extend.py "$W/molecules" "$W/density" T
python points.py "$W/density" "$W/points" full,core,guest reference E P G T
python modes.py "$W/density" "$W/modes" 3 reference E P
python moving_grid.py "$W/density" "$W/modes" reference E G_B_0 G_A_0 G_B_1 G_A_1
python follow.py "$W" E_B_1_gas_11
python refine.py "$W" E_B_1_gas_11u
python collect.py "$W"
python analysis.py
```

Use the archived candidate keys when replicating the displaced geometry. Check the negative mode and the recorded branch before using a new optimization. [The pair calculation](../neighborhood/README.md) uses the same reference molecules.
