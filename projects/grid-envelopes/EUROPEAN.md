# R12 and R13 · Which customers have to be checked together?

[Grid studies](README.md) · [Derivation and numerical bounds](EU_PROOF.md) · [Reproduction](#reproduce)

**Seven phase patterns suffice for two voltage bands on a particular IEEE benchmark. Changing one customer's power factor breaks that shortcut.** In the modified case, even checking every common fraction per phase can accept an allowance that fails under individual choices. A single extra pattern settles the decision in the range studied.

There is a second pitfall. Two public representations of the same loads give materially different answers. Which representation permits a larger allowance depends on the voltage limits. Both can pass the usual test of turning everything on.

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

## Reproduce

From the repository root, with the original [IEEE ZIP](https://cmte.ieee.org/pes-testfeeders/wp-content/uploads/sites/167/2017/08/European_LV_Test_Feeder_v2.zip) and [wheel](https://pypi.org/project/pandapower/3.5.6/#files) in the current directory, use Python 3.10 or newer. The audit uses the standard library. The proofs require NumPy (tested with 2.4.4) and only the ZIP. They verify a proposed bracket and stop on an unresolved decisive inequality. The inputs remain external.

~~~sh
d=projects/grid-envelopes
z=European_LV_Test_Feeder_v2.zip
w=pandapower-3.5.6-py3-none-any.whl
python3 "$d/eu_case.py" "$z" "$w"
python3 "$d/eu_box.py" "$z"
python3 "$d/eu_mixed.py" "$z"
~~~

The audit checks SHA-256 before reading the inputs. The archive digest is `47fcb8188d958426cdeae225e3b82591c55a97e70e0e65dc6b7ce8e560446ddc`. The wheel digest is `b6d15d0d506136fd0b8d58a18c2e05ad4947fe1c8d5db2b74c9615cbb473c877`. For the optional replays use separate environments with DSS-Python 0.15.7 (DSS C-API 0.14.5) and pandapower 3.5.6 respectively.

~~~sh
python3 "$d/eu_dss.py" "$z" "$w"
python3 "$d/eu_pandapower.py" "$z"
~~~

**Limits and next evidence.** AI derivation, implementation and solver comparisons. Independent mathematical and engineering review remain open. The benchmark has fixed controls, series impedances and static paired demands. It omits thermal limits, time dependence, flexible reactive controls and operator policies. No feeder setting, physical capacity gain or emissions effect follows. A useful next test would supply measured customer-specific power factors and an independently specified voltage base, then check whether a small set of patterns still suffices.
