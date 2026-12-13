# RGW grid computation — 08:03 KST checkpoint

13 December2026. Work remains active through10:00 KST. This report records the completed findings at08:03; later integration reviews and archives are separate editions.

## Main result

The method now has a separately reviewed **full100-parameter physical-feasibility certificate for one118-bus outage policy**. The parameters are a0–20 MW zero-reactive-power injection and99 independently varying source-bus demand pairs, each within±0.1%. Every combination is covered, including correlations that defeat the earlier common-demand policy. A single fixed voltage-setpoint adjustment was used; no additional physical-capability change was introduced for this extension.

The same method has then passed all177 additional prescribed case runs. Those runs, together with the separately reviewed outage7, form the intended178-case inventory. At this checkpoint, the new177-case wrapper and the combined coverage/binding are undergoing independent review. The completed single-case proof and the authored177-case expansion must not be collapsed into an already reviewed178-case independent-demand theorem.

The chosen direction remains independently checkable grid analysis and narrow software repairs. The prospective climate mechanism is reusable software or verified analysis helping real decisions. No adoption, changed engineering decision, delivered clean energy or avoided emissions has yet been demonstrated.

## Claim ledger

| Result | Domain and source | Status at this checkpoint |
|---|---|---|
| Original complete classification | Standard PGLib118,0–20 MW injection and±0.1% common demand | Reviewed:175 full rectangles feasible, three connected outages impossible throughout the rectangle under all permitted controls |
| Simple conditional repair | Same common-demand domain; bus76 Qmax33 and two line-rating increases totaling60.2 MVA | Reviewed: all178 declared static scenarios feasible |
| Tighter retained construction | Same common-demand domain, total rating increments60.112019827 MVA | Reviewed; this figure is not automatically transferred to the independent-demand result |
| Necessary rating bound | Fixed bus76 Qmax33, otherwise original source limits, arbitrary controls | Reviewed exact complete-cover bound: at least41.19294172 MVA, conservatively rounded down |
| Old-policy independent-demand adverse point | Outage7, same simple repaired physical source, unchanged old controls | Reviewed locally unique root has Q92>9.01934557 MVAr against a9-MVAr limit |
| New fixed-policy100-parameter proof | Outage7, same physical source, only fixed VG92 lowered0.0005 pu | Both equation/kernel and signed-generator-output reviews pass; every physical limit covered |
| Remaining177 scenarios | Same full100-parameter domain, same global physical repair, prior per-case controls unchanged | Every prescribed run passed; new wrapper/integration review in progress |

The panel is the base case plus177 connected single-branch removals. The nine explicitly excluded islanding removals are stored row identifiers6,8,112,132,133,175,176,182,183. These identifiers and the branch/gen row numbers below are zero-based data indices. Static scenario coverage does not establish complete operational N−1 security, dynamic stability, corrective-control reachability or ramp feasibility.

## Physical contract

The standard source is pinned by SHA256 b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78. The ideal global repair changes exactly these physical limits:

| Item | Original | Changed |
|---|---:|---:|
| Existing generator row34, bus76, Qmax |23 MVAr|33 MVAr|
| Branch row20, buses15–17, RATE_A |151 MVA|205.8 MVA|
| Branch row21, buses16–17, RATE_A |158 MVA|163.4 MVA|

All other source ratings, impedances, taps, charging, shunts, generator capability limits, voltage limits and angle limits remain original. Each contingency additionally changes the status of its own removed branch. Branch apparent-power limits are checked at both ends. This is an ideal benchmark modification, without an equipment design or cost model.

Each scenario has its own previously declared fixed non-slack active-generation and controlled-voltage policy. Slack active generation and generator reactive outputs are recovered from balance. The independent-demand extension leaves those per-case numeric controls unchanged except at outage7: bus92 VG decreases exactly from1.04891388127078 to1.04841388127078 pu. This statement is relative to the prior per-case policies, not a claim that every generator uses its original nominal PGLib dispatch.

The new domain uses every original bus with nonzero P or Q demand. At each such bus, P and Q share one multiplier1+delta_i with delta_i in[-1/1000,1/1000]. Multipliers at different buses are independent. Bus78's separate0–20 MW zero-Q injection is not scaled by those multipliers. All99 loads are retained, including loads at generator buses and signed reactive demands. The ranges are deterministic and have not been calibrated to a real forecast distribution.

MVA of line rating, MVAr of reactive capability and MW of active injection represent different quantities. None is an avoided-emissions estimate.

## Why common demand was insufficient

Under the previous outage7 policy, a prespecified independent-demand corner gives a certified local root with9.01934557<Q92<9.01934889 MVAr. A separate source-circuit calculation confirms the excess. The ordinary common-demand rectangle remains valid; the independent cube includes additional directions that it does not cover.

At20 MW output, the first-order Q92 support under common scaling is about0.02655 MVAr, while the independent-load support is about0.10639 MVAr. Effects from different buses cancel under common scaling. At PV bus92, direct local reactive demand contributes+10delta92 MVAr even though it is absent from the reduced reactive mismatch. Omitting that term would understate the selected corner by0.01 MVAr.

This is a statement about one selected fixed-control root. It is not a proof that every root or every possible operating policy fails. Sources: [adverse-point finding](INDEPENDENT_DEMAND_ADVERSE_POINT_v1.md), [separate review](INDEPENDENT_DEMAND_ADVERSE_POINT_REVIEW_v1.md), [assessment](INDEPENDENT_DEMAND_ASSESSMENT_v1.md).

## How the full-domain proof was obtained

The first attempt treated independent demand as additive forcing around a predictor depending only on output. Its correction box expanded until the prescribed guard stopped it. That was failure of a sufficient enclosure, not proof of equation infeasibility. The attempt and trace remain saved.

The successor uses an affine state predictor with100 columns. Each sparse network exponential needs only supports of a linear form over the parameter cube and a scalar exponential remainder. It avoids a100-by100 quadratic derivative tensor. The actual fixture has181 state coordinates and296 sparse exponentials. Nonzero predictor and inverse defects are retained rather than assumed to vanish.

The equation proof gives weighted contraction below0.961547 and a positive self-map margin exceeding5.1184e-12. It supplies one locally unique root within the declared affine tube for every simultaneous parameter vector. Uniform contraction yields a continuous selected static branch across this domain. This is not global AC uniqueness.

The first physical-output bound passed all voltages, branches and active-generation limits, but left Q upper bounds at buses34,36,56,77,85 inconclusive. Fifteen prespecified sensitivity-selected numerical corners passed. They did not prove the cube, but their results motivated a targeted examination of enclosure conservatism.

The root successor combines the signed incident-circuit correction gradients before taking their supports. It bounds the remaining variation with an explicit exponential integral remainder. The source, controls, predictor, inverse, radius and uncertainty set are unchanged. All54 new generator bounds then pass by themselves. The tightest of the five highlighted Q upper margins, at bus85, exceeds0.0050093 MVAr under an independently computed slightly looser remainder.

The equation/domain/kernel review and output-successor review used separate implementations. The former checked the full99-load pairing,154 reduced forcing entries,5,400 direct-Q coefficients, source-circuit probes and input guards. The latter reconstructed source pi currents and21,358 complex derivative entries, checked216 signed supports and exercised the four-input immutable-capture interface. Both preserve the original failed and inconclusive editions.

Sources: [full single-case result](INDEPENDENT_LOAD_FEASIBILITY_v2.md), [affine-kernel review](INDEPENDENT_LOAD_AFFINE_KERNEL_REVIEW_v1.md), [signed-output review](INDEPENDENT_LOAD_SIGNED_OUTPUT_REVIEW_v2.md). These use standard contraction and Taylor arguments; no mathematical novelty or speed advantage is claimed.

## Expansion and remaining integration gate

The prespecified expansion first attempted the base case and outages50/184. All three passed, opening the gate to the remaining174 cases. All177 attempted cases passed one deterministic numerical proposal and source-exact replay each. There were no optimizer calls, policy tuning, repeated proposals or uncertainty reductions. A source-difference audit checked861,990 table tokens and9,558 unchanged numeric control records.

The frozen expansion deliberately excludes the already reviewed outage7. Its manifest SHA256 is31b5fe8b310ed98285eefa24c04b09588e0ae7097c5488a5db12d76f04a22b9f. Its result SHA256 isada347e712ce329a72f4f71962b959718041b58a4c2956cc244a58248769cf4a. The independent integration review must verify the source changes, numeric control transfer, identical full domains, complete catalog and consumed input hashes before all178 are reported as one reviewed theorem.

The new combined wrapper will freshly replay all177 cases plus the separately reviewed outage7, then produce a portable archive. It must not infer coverage from a stored success flag or count a case twice. The prior common-demand archives remain unchanged.

## Bounds and reproducible entry points

The complete voltage-case lower bound uses all possible outage7 bus17 voltages in the original[0.94,1.06] range. Three conditional certificates cover that range exactly; their minimum gives41.19294172755583… MVA. Taking the largest conditional value would be incorrect. The61-MVA proof split is not an imposed physical budget. This necessary bound concerns a contained common-demand point, so it remains necessary for any design serving the larger independent cube.

The feasible60.2-MVA construction and necessary41.19-MVA bound do not prove an optimum or an investment saving. The tighter60.112019827-MVA construction is retained with its proven common-demand scope.

| Portable artifact | Command after installing its pinned requirements | SHA256 |
|---|---|---|
| Single-case100-parameter physical proof (local file `rgw_independent_load_feasibility_v2.zip`) |python run_feasibility.py|ca084d57f27e2f2e4a83b8af580763d23c2b76e86da3bbe49cee5830c6231190|
| Adverse independent-demand point (local file `rgw_adverse_independent_demand_point_v1.zip`) |python run_point.py|5a96df9237bec4864f6110319ac5bb4cf8b9740b721cd25a87f40b570f270ad6|
| Exact41.19-MVA lower bound (local file `rgw_exact_rating_lower_bound_v7.zip`) |python run_lower_bound.py|0c173319463238aa1188afc9d88b54db5ce2684722191c8356c2d755e9bd3bca|
| Both common-demand constructive designs (local file `rgw_conditional_designs_v1.zip`) |python run_panel.py|348227569e30b09e969ebe69fdaf7858728388a3bc15049589167180841b6029|

Each listed artifact passed its actual fresh-extraction gate. The single-case packet is672,693 bytes and contains14 unchanged checker modules, the four exact inputs and both independent reviews. Its entire proof matches after only absolute provenance-path relocation. Original research-input reads and numerical-solver/network/process operations were blocked during replay; the installed Python/NumPy/Flint runtime was permitted. This is a reproducibility check, not an operating-system security claim.

## Practical next decision

The nearest route to outside use remains maintainer reproduction of the two small software corrections, followed by a genuinely matched engineering case if a reviewer needs the continuous certificate. The available PowerFlowCVXRS adapter does not directly express this particular100-coordinate box and separate zero-Q injection. That API gap does not establish a new robust-feasibility method or superiority. Its mathematical framework could be adapted with an explicit uncertainty map and box supports; an unmatched optimization run would not resolve the comparison.

[The outside-use experiment](EXTERNAL_USE_EXPERIMENT_v1.md) sets the concrete reproduction, model-contract and decision tests. The RustPower and PowerFlowCVXRS correction drafts remain unsent. No external contact, publication, purchase or grid operation occurred.

The checkpoint08 guide (local archive) restores the 07:40 snapshot on top of checkpoint07. The new signed-output successor and full177-case expansion postdate that snapshot; the single-case package is saved separately, and the next checkpoint will preserve the expansion and integration work.
