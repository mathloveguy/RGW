# RGW grid computation — 07:00 KST checkpoint

13 December 2026. Prepared shortly after 07:00 KST; work remains active through 10:00.

## Main result

The full **178-scenario static panel passes under an explicit conditional repair**, and its final integration has passed separate review. The original standard-PGLib118 model remains classified as 175 feasible scenarios and three connected outages impossible throughout the operating rectangle. The changed model has a checked feasible solution for every declared scenario and parameter pair.

The operating range stays unchanged: zero-Q injection of 0–20 MW at bus 78, independently crossed with ±0.1% common original P/Q demand. The panel is the base plus all 177 connected single-line removals. Nine islanding removals remain excluded.

| Source item | Original | Changed |
|---|---:|---:|
| Generator row 34, bus 76, Qmax | 23 MVAr | 33 MVAr |
| Branch row 20, buses 15–17, RATE_A | 151 MVA | 205.746609076 MVA |
| Branch row 21, buses 16–17, RATE_A | 158 MVA | 163.365410197 MVA |
| Other 184 branches | Original ratings | Tiny positive increments totaling 0.000000554 MVA |

The exact total rating increase is **60.112019827 MVA**. Every tiny addition remains declared; all other source numerical fields remain original except the declared outage. This is a mathematical repair of an ideal historical benchmark, not evidence of buildable equipment, operational security, investment value or avoided emissions.

Independent integration review: `grid_validation/capability_rating_review/REVIEW.md`, evidence SHA256 `b9e0b560aef70eefc9c9dc8d8d57af5ca5ddf5acb3a67a4f3f948d50c4d85af4`. A second logic review is `grid_theory/conditional_panel_review/INTEGRATION_LOGIC_REVIEW.md`, manifest SHA256 `153c1cda5e8b5e0a1a1527ce966dcbb23383b2064f0dd98adec27b47d613d3d4`.

## Frozen panel theorem and its original scope

The following theorem text describes the frozen integration. Later extensions are recorded after it and do not rewrite its earlier failed tests.


The final fresh replay returns `conditional_static_panel_verified`: 175 original positive scenarios transfer by exact monotone source equivalence, and six fresh proof regions cover the three remaining contingencies. The panel has 178 scenarios: base plus all 177 connected branch removals. Nine source-derived islanding removals remain excluded.

For each declared contingency and each point of zero-Q injection 0–20 MW at original PQ bus 78 crossed with common original P/Q demand fraction [-1/1000,1/1000], at least one static AC root obeys the declared fixed contingency controls and all conditional source limits. Original non-slack PG and original PV/slack Vm are fixed within each contingency; a single slack balances active power. Policies may differ between contingencies.

The conditional source changes existing generator row 34 at bus 76 from Qmax 23 to 33 MVAr and increases RATE_A by the exact shared nonnegative increments. The total rating increment is 60112019827/1000000000 MVA. Every other numerical token remains original except the declared branch outage status.

## Monotone transfer

Qmax and RATE_A enter the checked inequalities, not the AC equations or fixed-PV/PQ controller equations. The same earlier roots and fixed controls therefore remain feasible when those upper bounds increase. Every original RATE_A in this source is positive, so no zero/unbounded limit is converted to a finite restriction. The wrapper freshly reruns the 175 original positive inputs and compares each inner proof's consumed hashes with the frozen input map; stored optimizer success is never an acceptance criterion.

## Coverage of outage 7

The four closed products of [0,10],[10,20] and [-1/1000,0],[0,1/1000] have union exactly the unchanged full rectangle. Each cell uses the identical outage 7 source, ratings and fixed controls. Each cell's source-exact 256-bit equation and engineering-limit proof passes. The cell overlap is confined to shared boundaries and introduces no coverage gap.

Exact containment of the child root tubes into the earlier parent equation tube did not pass. Those failures are retained. The accepted conclusion is static existence at every parameter point; common selected-root identity, continuity across cell boundaries and a physical transition are not asserted.

## Input identity

The wrapper captures source, control, domain, candidate and manifest bytes, verifies the inherited cell packet and every member, and checks nested proof hashes against the outer identity. Both private-copy A→B→A probes use the real interval kernel: B is read and reported, the file returns to A, and the outer guard still rejects. Source-token checks allow only the declared outage, single Qmax cell and shared RATE_A edits.

The historical v2 optimizer remains unqualified: its 7.1596e-7 residual exceeded the declared 1e-7 gate. V3/v4 treat its values only as an untrusted proposal and perform no additional optimization. Fifteen malformed-input checks and both snapshot probes pass. A superseded wrapper run was interrupted during review and is retained separately; only `fresh_panel_replay/REPORT.json` is the completed integration.

## Reporting limits

The positive conditional checker does not independently prove original-limit infeasibility. Its `original_full_panel_feasible=False` field is inherited context from the separately reviewed `results/connected_outage_classification_v1/MANIFEST.json` and its negative certificates, not an additional theorem computed by this wrapper.

This is an ideal parameter change on a historical benchmark after hypothetical contingency-specific corrective action. It proves no equipment feasibility, cost, global minimum, ramp/response time, dynamics, islanded operation, generator contingency, comprehensive operational N−1 security, current-grid behavior or emissions reduction. The positive result is a mathematical feasibility upper bound in the stated MVA-sum model.


## What the independent review checked

The constructive review checked 14,613 source tokens, all 186 upward roundings, 648 exact control checks, seven matched interval replays, exact four-cell coverage and 724 containment clearances. The final integration matches 2,353 relevant fields and all 242 frozen packet members. Targeted malformed inputs and real-kernel change-and-restore probes reject as intended. Separate AI review is not external engineering approval.

The original standard source has SHA256 `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`. It differs from the heavier PGLib118_API source used for the separate capacity lower bound. The full panel manifest is `2844acff17b7d7a470c171b5e19b30a5bc3bb956ebd121795fffbb28933846e4`; the completed replay is `grid_baseline/capability_rating_v4/fresh_panel_replay/REPORT.json`.

## Diagnosis and subsequent root-identity result

A separately reviewed five-bus regional certificate shows why ratings alone cannot repair original outage 184: a necessary bus-118 voltage is below 0.937374 pu, contradicting the source minimum 0.94. The obstruction persists after removing all thermal and angle limits. The proof includes the source shunt at bus 79; the generators' 93-MVAr Qmax sum is not the region's total reactive support.

The first Qmax-33 proposal used additional 5% inward V/Q margins. The regional inequality proves those proposal margins inconsistent, even with unlimited ratings. A separately declared second proposal reduced only those additional margins to 0.5%, retaining the final physical model. The second optimizer's failed numerical gate remains false; the exact proofs accept its saved values only as untrusted candidates.

Outage 7's first whole-rectangle proof had an inconclusive Q92 upper enclosure of 9.0082 MVAr against limit 9. Its four smaller verification cells retain the entire range and identical controls; all pass, with largest Q92 upper bound about 8.95654 MVAr. This is a proof-width improvement, not a removal of operating points.

A later authored argument now resolves the selected-root question left open in the frozen panel theorem. Enlarging only radius coordinate 121, log voltage at bus 9, by a factor approximately 1.0000020847 gives a common tube with contraction below 0.509. Exact inclusion then forces every cell root to equal the whole-domain parent root. This transfers the cell limit certificates to one continuous static branch within outage 7. The original failed containments remain unchanged. This stronger result is in `grid_theory/conditional_root_identity/THEOREM.md`, manifest `b288002c4cc7a1378273d6285796c9a1c8940b4d7b91ed5301d4244ccc421562`; its separate review is pending at this checkpoint. It makes no stability, transition-time or ramp claim.

## Necessary budget versus the feasible design

Under the identical Qmax-33 physical contract, arbitrary allowed controls and nonnegative shared rating changes, a separately reviewed certificate proves a necessary total increase of **38.96140608357708… MVA**. Together with the verified 60.112019827-MVA design, this gives a model-optimum bracket with a substantial remaining gap. The objective sums MVA increases once per branch; it is neither monetary cost nor additional clean-generation MW.

The strengthening uses exact terminal-current consequences and a complete budget case split. If total upgrades are at most 61 MVA, each individual increase is at most 61, giving a valid linear upper bound on its squared rating. Exact source inequalities produce a conditional weighted lower bound L. The complementary budget case yields the unconditional bound min(L,61). No global restriction of all designs to a 61-MVA budget is assumed.

An authored voltage/current product extension reaches **40.718264433008486… MVA**, with separate review pending. A bounded finite voltage-case refinement is being investigated. No optimizer optimum or methodological novelty is claimed.

A separately reviewed lossless transport model needs zero upgrades throughout the same three rectangles. It omits Q, voltage, angle and losses and is not DC power flow or an AC result. The comparison demonstrates why electrical constraints change the planning conclusion.

## Active next steps and evidence links

A simpler successor is being checked: exactly two rating changes, 151→205.8 and 158→163.4 MVA, all other ratings original, and the same Qmax 33. Its total is 60.2 MVA. It is a new explicit design, not a silent rounding of the tighter bound above.

- [Regional voltage theorem](REGIONAL_VOLTAGE_OBSTRUCTION.md) and [separate review](REGIONAL_VOLTAGE_OBSTRUCTION_REVIEW.md).
- [Reviewed current-based repair bound](CURRENT_STRENGTHENED_REPAIR_BOUND.md) and [separate review](CURRENT_REPAIR_BOUND_REVIEW.md).
- Original complete-classification bundle (local file `rgw_complete_classification_v2.zip`), retaining the original 175-feasible/3-impossible result.
- Active workspace (held locally), including code, exact candidates, unsuccessful attempts and restoration checkpoints.

The earlier API-source capacity lower bound above 529.00004 MW, the reviewed 1,354-bus certificate, controller results and negative batch-speed result keep their original scopes. The small RustPower and PowerFlowCVXRS corrections remain the nearest route to outside adoption: matched reproductions are ready, but drafts remain unsent. Actual external expert approval, adoption, implementation and measured climate effects have not occurred.
