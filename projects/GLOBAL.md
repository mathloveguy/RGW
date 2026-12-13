# RGW project register

[About RGW](../README.md) · [How to resume](#how-to-resume) · [Evidence record](#evidence-record) · [Compare directions](#compare-directions-on-request)

This is the shared record for short or long sessions separated by arbitrary gaps. **Both directions stay open.** One studies decisions that can change physical activity. The other tests mathematical and computational methods that could change what gets studied. There is no review calendar or scheduled winner.

## Current work

A project marked **Active** has a result and a follow-up that can start now. **Available** means a first exercise can be done with public or synthetic inputs. None requires a private dataset or a new purchase to start.

| Project | Direction | State | What a session can do next |
|---|---|---|---|
| [Power plans](power-plans/) | Deployment | **Active** · P1 | Look for a later, comparable coal case. Otherwise check the emissions denominator or identify the exact missing series. |
| [Grid envelopes](grid-envelopes/) | Research | **Active** · R1 | Compare the signed range result with a current verification method. [Take a specific task](grid-envelopes/NEXT.md). |
| [Industrial heat](industrial-heat/) | Deployment | Available | Test a cost versus emissions reversal with cyclic thermal storage. |
| [Methane repairs](methane-repairs/) | Deployment | Available | Find a published intervention where a missing observation changes the attribution. |
| [Building energy](building-energy/) | Deployment | **Active** · P4, P6 | Test the [solar warning rule](building-energy/SOLAR.md) on another system with independent fault and flow records. Check comparable delivered heat and tank states. |
| [Material yield](material-yield/) | Research → deployment | **Active** · R4, R6, R9, R11 | Bound the first order horizon requiring more than one fresh plate. Match expiry and reuse dates to receipts and ending inventory. |
| [Grid computation](grid-computation/) | Research | Available | Identify a documented workload where verification or fallback dominates runtime. |

## How to resume

**Default assignment for any model**

> Read projects/GLOBAL.md. Choose the most useful unblocked task you can finish with the available resources. Work independently in English. Produce or challenge one result, check the decisive step, and leave a short handoff with evidence. If you need private access, permission, a purchase or an outside party, save the precise dependency and move to an independent task. Do not require the owner to read files or choose a direction.

1. **Choose by fit.** A model strong at source comparison can work on a filing, a mathematical reasoner can challenge a proof, and a coding session can build an independent check. Use the work a model can demonstrate. Rotate roles across Gemini, Claude, GPT, Codex and other contributors. Favor the active direction with less recent substantive work when otherwise tied. Do not reopen an exhausted question without new evidence.
2. **Make interruption cheap.** A short session can verify a table row or disprove one inference. A longer one can reproduce a study or derive a bound. Before switching tasks, leave the last established fact, evidence location, uncertainty and next step. If no useful task fits, stop. No recurring work or quota target is implied.
3. **Avoid duplicate edits.** Check the latest project state and current changes. If work overlaps, take an independent question or a different project. Use a separate local scratch space per contributor. In the shared planning workspace this can be `workspace/<agent>/<task>/`. A stand-alone clone needs only a temporary scratch directory. Preserve concurrent work. Reconcile differing claims against the source, proof or measurement.
4. **Keep the result where it belongs.** A reproducible claim, counterexample or precise negative finding goes in the project folder. Update the table's next action and record a material change below. Keep the project usable without the chat transcript. Avoid adding an entry when nothing changed. The repository history preserves corrections.
5. **Handle external actions separately.** Use public or permitted data. Never expose private correspondence, account details, facility records or raw model logs. A technical session need not send messages, submit filings, publish externally, spend money or operate equipment. Follow the authorization for the current task. If an action needs approval, continue useful work elsewhere.

## Evidence record

| ID | Finding and route to use | Basis and limit | What would change the assessment? |
|---|---|---|---|
| [P1](power-plans/) | A public electricity plan contains a lower-emission comparator worth retaining in a later coal review. A label like “No New Gas” alone predicts little here. | AI-assisted arithmetic on a dated utility table. Portfolios differ in many ways. No decision or use confirmed. | Comparable new figures, an explanation of the weighting, or evidence that a reviewer used or dismissed the comparison. |
| [R1](grid-envelopes/THEOREM.md) | Independent one-direction tests miss a mixed-sign violation. The benchmark could expose a bad assumption in planning software. | Synthetic theorem draft, separate AI mathematical review, [rational bounds](grid-envelopes/results.txt). No human validation or operational use. | A counterexample, an existing equivalent test, or an independent tool reproducing and using the result. |
| [R4](material-yield/) | Saving two offcuts for the second job reduces fresh purchases from two sheets to one. A third job erases that gain. | Synthetic instance. PackingSolver 0.1.1424 and an independent [layout check](material-yield/check.py) agree. Area and width give lower bounds. | Observed order timing, usability and reorders, including terminal stock. |
| [R6](material-yield/KERF.md) | A positive kerf below 0.5 units erases an offcut saving in a published three-period example. | AI derivation from Birgin et al., Fig. 2. Purchase optimum 53 at zero kerf and 77 after the change. | Extra usable width, different order constraints or observed stock records. |
| [R9](material-yield/GLASS.md) | The best one-hour glass scores beat three-minute results on 27 of 30 batches. All 30 retain the same plate counts. | AI [reconstruction](material-yield/glass.py) from official ROADEF/EURO 2018 inputs and scores. Only three batches gain in a [one-reorder test](material-yield/replacements.py). | Subsequent reuse, expiry and order records showing whether plate purchases change. |
| [R11](material-yield/REORDERS.md) | Four batches benefit in a two-panel test. Any third panel after expiry erases all 72,636 differences in fresh plates opened under the stated stock rules. | AI [lane calculation](material-yield/reorders.py), geometric bounds and a constructive three-slot check on all 30 next plates. The 1,470,268 pairs are alternative histories. | Actual order timing, longer horizons, usable terminal stock and purchase records. |
| [P4](building-energy/) | A false date gives 30.8% apparent electricity savings. A separate gas placebo gives 11.1% even with full weather range coverage. | AI [electricity](building-energy/placebo.py) and [held-out gas](building-energy/gas.py) tests on simulated EEmeter 3.1.1 series with shared weather. | A new weather series, measured service and better distribution overlap. |
| [P6](building-energy/SOLAR.md) | In a NIST test house, pump power missed 14 of 14 assessable days inside a valve closure. A temperature check flagged all 14 and eight of eight in another pump fault. | AI [replay](building-energy/transfer.py) on two years at one site. No persistent warnings on 451 assessable outside days. Weather rejected every comparison including the 38.4% fall in electricity per gallon. | A second facility, independent flow measurements, operator follow-up and an equal-service counterfactual. |

Use a new ID for a distinct contribution. Record what changed, the primary evidence, who or what checked it, any failed alternative and the next observation. Record a source date or revision where it affects interpretation. Costs, computation and reviewer effort stay unknown unless observed. Do not infer emissions from subscription usage.

## Compare directions on request

When asked for a retrospective, read this record and the linked artifacts. Give the owner a concise answer in the conversation. No advance reading or manual scoring is expected.

- Show each direction's strongest verified result, its best counterargument, actual external use, known resources spent and the outstanding obstacle.
- Distinguish a calculation, an independently reproduced result, adoption, a changed decision, implementation and measured effects. An AI critique is distinct from independent domain review.
- For any physical outcome, identify the alternative that would otherwise have happened, timing, duration, equal service, spillovers, uncertainty and RGW's additional contribution. Count a shared action once. Keep gas species and time horizons explicit. [Project accounting reference](https://ghgprotocol.org/project-protocol).
- Recommend where the next available work would help most and state what could reverse that choice. If the evidence is insufficient, say so. A comparison does not automatically close a direction.
