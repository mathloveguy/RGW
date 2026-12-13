# Independent review: conditional capability and shared ratings

## Result

The frozen v3 export and v4 four-cell proofs pass the independent checks below. They establish **static feasibility throughout each of the three previously impossible connected-outage rectangles**, conditional on the declared source changes and the exported per-outage controls. The physical domain is bus 78 zero-reactive injection from 0 to 20 MW, crossed independently with a common original active/reactive demand fraction from −0.001 to +0.001.

The three new policies share exactly **60.112019827 MVA of total RATE_A increase**. The sole non-rating engineering change is original generator row 34, bus 76: Qmax rises from 23 to 33 MVAr. The original source is the pinned **standard PGLib118 case**, not the differently scaled PGLib118 API case. All other source coefficients and bounds remain identical. The control choices are original non-slack PG and PV/slack voltage setpoints, held fixed over the whole rectangle within each outage; they may differ across outages. The slack balances actual active power and every generator's reactive output is recovered from the equations.

**This review does not turn the failed numerical solve into a successful solve.** The one v2 attempt remains `ALMOST_LOCALLY_SOLVED`, with residual 7.159598681139023e−7 against its declared 1e−7 gate. It remains unqualified. V3 uses that saved iterate solely to propose exact controls and ratings, and the separate source-exact interval certificates establish the accepted mathematics. Neither this review nor v3/v4 calls an optimizer.

The separate integration wrapper also passes independent review. The completed author replay verifies **all 178 declared cases: the base case and every 177 connected single-branch outage**, with nine source-derived islanding outages explicitly excluded. The 175 earlier positive certificates transfer monotonically, and the three new contingencies use six new proof regions. This is a constructive upper bound for the stated ideal static benchmark problem, without a global optimality claim.

## Exact export and physical contract

`audit_v3.py` uses the previously reviewed strict, data-only literal parser and independent Fraction/Decimal arithmetic. It compares **14,613 numeric source tokens** across the three new source files. In each file the only 188 changed tokens are one Qmax, the declared outage's status, and 186 RATE_A entries. Original demands, shunts, impedances, taps, phase shifts, other generator fields, P/V/Q/angle limits, RATE_B/C, statuses of other branches, costs, and base MVA are preserved. Parallel branches remain distinct source rows.

All **186 increments are positive**; 184 are below one micro-MVA. They are not silently discarded. Row 20, buses 15–17, increases by 54.746609076 MVA; row 21, buses 16–17, by 5.365410197 MVA; and the other 184 sum exactly to 0.000000554 MVA. The total is the rational number `60112019827/1000000000`. It is a sum of rating increments, not MW of delivered generation, capital cost, or equipment capacity that has been shown to be buildable.

For every row I independently recomputed the upward rounding to 1e−9 MVA from the exact binary64 proposal. Each final increment dominates both the saved MVA float and exactly 100 times the saved per-unit float. The upward adjustment from the nonnegative MVA float is below one tick, all source-rating additions agree exactly, and the declared per-line and total proposal caps remain satisfied. Six deliberately undeclared source edits fail the independent physical-contract check.

The **648 exact control checks** cover generator identity and status, decimal export rounding, original P bounds, voltage bounds, and controlled-bus types. Fixed-P generators use the exact source value, including all fixed-zero-P rows. All three copies preserve the same fixed-point commands throughout their respective domains. The exported slack PG is a nominal proposal field; the verifier derives actual slack generation from balance. Rounding does not itself transfer feasibility from the numerical iterate; the proof is for the resulting exact decimal controls.

V3 captures and parses its proposal inputs from immutable bytes, checks the frozen historical hashes, and compares final bytes. Each proof uses the previously reviewed immutable source/control/box/NPZ snapshot verifier. I matched the proof input hashes and the complete declared implementation closure against captured files before replay and checked those files again afterward.

## Seven matched 256-bit replays

I replayed the three original v3 rectangles and four new v4 cells on CPU 8 at 256-bit precision. Mathematical outputs, inputs, source/control metadata, and implementation hashes match the frozen reports exactly; elapsed times are not compared.

V3 outages 50 and 184 pass equations and all listed source limits. V3 outage 7 passes its whole-domain equation proof, but its Q92 upper enclosure is 9.008191723907... MVAr against Qmax 9. That result is correctly **inconclusive**, not a certified violation. The saved official floating roots are supplementary checks only.

V4 leaves all three source files, controls, rating declarations, and inherited proposals byte-identical to v3. It partitions only the verification domain for outage 7 into the four closed products of `[0,10]` and `[10,20]` MW with `[-1/1000,0]` and `[0,1/1000]`. These four sets have exact union equal to the original rectangle. No operating range is removed. All four equation-and-limit proofs pass:

| Injection interval (MW) | Demand fraction | Q92 upper enclosure (MVAr, approximate) | Q92 upper-limit margin (MVAr, approximate) |
| --- | --- | ---: | ---: |
| 0–10 | −0.001–0 | 8.922311806 | 0.077688195 |
| 0–10 | 0–0.001 | 8.948920479 | 0.051079521 |
| 10–20 | −0.001–0 | 8.929929632 | 0.070070368 |
| 10–20 | 0–0.001 | 8.956540683 | 0.043459317 |

The exact outward values, not these rounded display numbers, determine acceptance. Seven focused malformed-coverage cases reject, including a missing cell, duplicate domain, an exact rational gap, an enlarged endpoint, reversed endpoints, a floating endpoint and an extra unbound field.

## Quantifiers and root identity

The accepted statement is: **for every parameter pair in the declared full rectangle, there exists a static AC solution satisfying the same per-outage fixed controls and the declared conditional source limits**. Each cell has its own local contraction proof. Exact finite union gives the full-domain existence statement without requiring the solutions selected in adjacent cells to coincide.

The attempted stronger link to the v3 whole-rectangle parent root does **not** pass. I independently maximized affine-center differences over all four normalized corners and checked **724 exact rational containment clearances**. They match the author's results: each cell has at least one negative clearance. The original negative results and `same_parent_selected_root_certified=false` remain intact. This packet does not establish one selected continuous root across cell boundaries, a transition rule, ramp feasibility, recovery dynamics, or stability. Failed sufficient containment also does not prove the local roots are different.

## Evidence and limits

- V3 frozen manifest: `6f94abf8769e997635f90fd5136bbac08fdaf61b6e5a6cc91a33017fdf822771`.
- V4 cell manifest: `37271b551becfc554ca787226895a1651fb363adcfd6743e4965d99381416638`.
- Full exact export checks: `v3_audit_results.json`.
- Full cell/containment checks: `v4_audit_results.json`.
- Replays are saved separately under `v3_replay/` and `v4_replay/`. Author files remain unchanged.

The trusted arithmetic/parser/contraction kernel is inherited from its prior independent reviews; this review targets the new export, physical differences, hashes, source/control identity, and coverage. PGLib is a historical benchmark with benchmark-derived limits. This is an ideal conditional static design, not evidence of a current operating grid, realizable equipment upgrade, least-cost investment, global optimum, complete operational N−1 security, or emissions reduction.

## Full-panel integration

The frozen wrapper `verify_conditional_panel.py` (`64b99c69436abad99b9876f2812683d6dbe2b97057cb4ec257a388e8a14ba765`) and declared integration manifest (`2844acff17b7d7a470c171b5e19b30a5bc3bb956ebd121795fffbb28933846e4`) pass the bounded integration audit. An independent disjoint-set calculation recovers exactly 177 connected outages and excludes rows 6, 8, 112, 132, 133, 175, 176, 182, and 183. The original positive set and the three new cases form exactly the 178 source-derived scenarios, without duplication or omissions.

The monotone transfer is valid for this model: neither Qmax nor RATE_A enters the fixed-PG/VG AC equations. Increasing those bounds preserves every old feasible root and the full parameter domain. All original ratings are positive; no originally unbounded zero rating is replaced by a finite limit. The same source generator and both terminal rating conventions are used in all cases. No source coefficients, controls of old positive cases, or other engineering bounds change.

I independently checked all **703 bound predecessor inputs** and the **176 saved positive report objects** against the packet hash already included in the prior independent review. For the wrapper harness, the 175 expensive old leaf calculations were explicitly replaced by those previously reviewed proof objects parsed from captured immutable buffers. The actual old source/domain/coverage/binding wrapper ran, and all six new regions ran real 256-bit proofs. This is a wrapper test, not a claim to have independently rerun 175 old mathematical proofs.

Eleven focused negative cases reject. They include missing/empty coverage, an extra cell-specific control field, a missing predecessor binding, a dropped islanding exclusion, a changed capability identity, a smaller physical domain, and wrong inner hashes. In two actual ABA probes, the inner kernel read a byte-different but mathematically identical NPZ, successfully proved the equations and limits, and then the outer code saw the original bytes again. Both probes still reject because the reported inner hash differs from the declared snapshot. These tests distinguish immutable binding from only checking final paths.

During preliminary review I found that the wrapper required `cell_packet_sha256` but did not use it. A wrong all-zero hash was accepted. That was a provenance defect, not a false existence proof. The author repaired it before freeze by capturing the packet, checking its hash, and validating every member's hash and length. The original witness is retained under `pre_fix_reference_witness/`; the fixed guard rejects it. No old mathematical certificate or source/control artifact was modified.

The author's independent full fresh replay subsequently completed. Its report hash is `29c6a41699836fa4d0c174451e032f031ae47d8c25a6b898a5e33c6f5e6b68fc`, under frozen integration manifest `50d7010f569dca07d947c621f9666a40faeb5bc2b92ee833105f07a746d70a6d`. A read-only comparison matches **2,353 result fields** across all 175 old positives and six new regions. Only the exact workspace-relative versus absolute spelling of file paths is normalized; mathematical values and hashes agree. Elapsed times are excluded from equality comparisons. Details are in `panel_audit_results.json` and `completed_panel_comparison.json`.

The full positive checker does not freshly prove that the original unmodified panel is infeasible. Its `original_full_panel_feasible=false` field is inherited context from the separately reviewed three-outage obstruction packet. The positive result here establishes conditional feasibility after the stated changes. It continues to exclude a common selected continuous root across outage 7's cell boundaries, operational transitions, the nine islanding contingencies, generator outages, and actual-grid or emissions outcomes.
