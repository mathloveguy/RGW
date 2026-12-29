# Can a shared ring make two CO₂ sites cooperate?

**Keep the E fragment as a molecular control. Defer a BCMS-rich capture sheet.** A shared ring holds two benzylic carbons close to 5 Å without restraints. The two arms can still rearrange. In the gas-phase calculation the second CO₂ binds more strongly than the first for E and more weakly for G. Under the [favorable factory assumptions](../factory/README.md), even a free monomer leaves both media above the entire $5/t budget at 16,000 cycles.

[Design](PLAN.md) · [Precursor evidence and linkage assay](SUPPORT.md) · [All starts](attempts.csv) · [Selected structures](selected.csv) · [Coordinates](xyz/) · [Energies](association.csv) · [Price limits](manufacture.csv)

## Replace two pins with one chemical structure

Use 3,5-bis(chloromethyl)styrene (BCMS). Model a polymerized unit by an isopropyl-substituted ring with two benzyl-bound ethylenediamine (E) or 2,2-dimethylpropane-1,3-diamine (G) arms. Both arms belong to the same repeat. Neighboring repeats, crosslink strain, bulk water and pores are absent. The [separate-tether calculation](../neighborhood/revised.csv) instead fixes the separation of two methyl caps. Its 5 Å results favor a stronger second binding step for G and a weaker one for E. The choice of support changes that ranking.

[branches.py](branches.py) embeds 48 conformers per initial graph with ETKDGv3, relaxes with MMFF and includes a close approach among the lower-energy starts. Each arm starts bare (B), carbonated at its primary (A) or secondary (I) nitrogen, or with proton transfer (Z or J). Relax in gas-phase GFN2-xTB, with zero or one explicit H₂O. Of 180 starts, eight failed convergence and three failed the water test. [parents.py](parents.py) adds 18 usable relaxations by deleting CO₂ or H₂O from selected adducts. Keep the lowest converged, connected structure with retained water when requested in each of 12 composition classes.

For electronic energies E₀, E₁, E₂ at fixed water count, subtract the free gas CO₂ energy from each successive increment. The difference between increments is E₂ − 2E₁ + E₀. A negative value favors the second step. Values below are kJ/mol of CO₂. The last two columns show sensitivity to including the deletion starts.

| Arms | H₂O | First | Second | Difference before | Difference after |
|---|---:|---:|---:|---:|---:|
| E | 0 | −57.54 | −83.28 | −30.65 | −25.74 |
| E | 1 | −53.74 | −71.33 | −15.15 | −17.59 |
| G | 0 | −72.70 | −61.54 | +6.98 | +11.16 |
| G | 1 | −86.39 | −58.49 | +27.90 | +27.90 |

Across the selected geometries the benzylic gap spans **4.977–5.040 Å**, while terminal N–N separations span **3.18–10.09 Å**. Using zero-based XYZ atom indices, [dry E with two CO₂](xyz/E_AI_0_0.xyz) has an inter-arm O–H···O contact (13, 41, 19) with a 2.675 Å O–O distance and 163° angle. [Dry G with two CO₂](xyz/G_JJ_2_0.xyz) has two O–H···N contacts (10, 68, 29 and 23, 52, 16) at 2.675 and 2.681 Å. The SMILES describe starting graphs. Inspect final H positions, particularly for G where the JJ start relaxed to two carbamic acids. These contacts suggest geometries to test. They cannot isolate the energy of a hydrogen bond.

The largest energy improvement from deletion was 21.81 kJ/mol for empty hydrated E. Conformational coverage is limited. The mean energy shift relative to a methyl-capped single arm also includes changing the chemical anchor. One water molecule supplies no humidity isotherm. No binding entropy, stationary-point guarantee, atmospheric loading, release kinetics or lifetime follows from this calculation.

## Can enough pairs fit and can they be bought?

Assume 90 mol% BCMS, 5% divinylbenzene and 5% styrene, complete retention of both original handles per incorporated BCMS and 33.11 wt% initial chlorine. In the proposed graft balance, 90% of handles have singly attached diamines, 5% are bridge ends and 5% become alcohols. Include 4% supporting mass in finished dry medium and assume 85% of singly attached arms are accessible. The accessible single-arm fraction per handle is p = 0.765.

For R moles of BCMS repeats per finished kg, the fraction with two available arms lies between max(0, 2p − 1) and p, with p² under independence. Multiply by 2R for the two-CO₂ ceiling, assuming only paired sites contribute. [The assay](SUPPORT.md) shows how to bound actual occupancy. The single-CO₂ column uses the most favorable possible correlation.

| Arms | R, mol/kg | Two CO₂ per pair, low / independent / high | One CO₂ per pair, high | Fraction of independent ceiling required for 218 |
|---|---:|---:|---:|---:|
| E | 3.777 | 4.004 / 4.421 / 5.779 | 2.889 | 53.4% |
| G | 2.891 | 3.065 / 3.384 / 4.424 | 2.212 | 69.8% |

[Response 218](../sites/README.md) needs 2.361 mol CO₂/kg. Under independence a single CO₂ per intact pair fails for both arms. G also fails at the upper bound. With two CO₂ per pair, the difficult graft scenario leaves only 1.547 and 1.209 mol/kg under independence. Neither the high precursor loading nor pair accessibility has been demonstrated.

Grant a working yield of 75% of 218 over 16,000 cycles. The whole $5/t budget can buy **$6.235/kg** of finished sorbent. For a BCMS price P in USD/kg the modeled delivered prices are **7.735 + 0.963 P** for E and **10.651 + 0.737 P** for G. Counting just BCMS and makeup diamine would permit P up to $6.19 and $3.27 respectively. Full manufacturing leaves a negative allowable P for both. At a hypothetical $4.97/kg BCMS, material alone costs $10.04/t for E and $11.48/t for G. The price is a sensitivity borrowed from the mono-handle case. The [documented BCMS route](SUPPORT.md) establishes gram-scale access with roughly 29% compounded isolated yield. It provides no bulk price.

Before making a porous body, resolve the two-arm product against a one-diamine bridge on a soluble model. Continue only if the pair count supports the proposed mechanism and the manufacturing route or measured working life changes the above budget. Then measure [carbon and water together](../bench/README.md) on the same finished specimen.

## Reproduce

From this directory run `python3 -B result.py` to recalculate the energy and manufacturing tables from saved inputs. The [molecular environment](../molecular/README.md) is required to regenerate structures. Use empty scratch directories to avoid reusing cached starts.

```sh
scratch=$(mktemp -d)
python3 -B branches.py "$scratch/starts"
python3 -B parents.py "$scratch/starts" "$scratch/parents"
python3 -B result.py "$scratch/starts" "$scratch/parents"
```

The last command also refreshes the selected coordinates. [dft.py](dft.py) provides a separate, optional electronic check on the same geometries via `python3 -B dft.py "$scratch/points"`. It uses [free-gas energies](../neighborhood/electronic.csv) from the same electronic method.
## Electronic cross-check on the nine completed structures

[Electronic energies](points.csv) and [association differences](vertical.csv) use r²SCAN-D4/def2-SVP, grid 1, **without relaxing** the shared-ring xTB structures. Subtract the two [free gas references](../neighborhood/electronic.csv) at this same level. In kJ/mol dry CO₂ the first and second additions are −33.79 and −113.63 for E and −109.62 and −103.04 for G. The sign of the second-minus-first difference agrees with the low-cost calculation in each case. The relative magnitude and even the ordering by mean strength do not. With one water on E, the additions are −24.65 and −109.97. No wet G value is supplied. The small-basis vertical calculation omits thermal contributions and conformer averaging. The [two-pin convergence study](../neighborhood/README.md) shows why these energies cannot establish ambient uptake. In particular, a favorable second step is of little use without a route to the doubly occupied state. No measured product or price follows from these numbers.

Run `python3 -B dft.py` for the differences from serialized points. The optional computation above is restricted to the nine structures retained here.
