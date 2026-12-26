# Did additional capture generate cash and cut emissions?

Use existing landfill electricity records to decide whether to repeat a retrofit trial. A project can sell more electricity while emitting more methane. This screen tests **collection, whole-site emissions, paid power and operating surplus together**. It does not certify avoided tonnes, attribution, investment returns or safety.

## Try it locally

Python 3.10+, standard library. Run here with fresh output paths.

```sh
python3 validate.py prepare example_plan.json frozen
python3 validate.py score example_plan.json frozen/fingerprint.txt synthetic.csv run1
python3 validate.py score example_plan.json frozen/fingerprint.txt synthetic_hold.csv run2
python3 -B -m unittest -q
```

| Constructed records | Pairs clearing all hurdles | Mean screened surplus per trial site | Decision |
|---|---:|---:|---|
| [All improve](synthetic.csv) | 8/8 | $4.06/hour | Review for replication |
| [One site gets worse](synthetic_hold.csv) | 7/8 | $4.06/hour | Hold |

Open `pairs.csv` for the exceptions first and `summary.json` for the group screen. In the second example, P3's emissions fall 9 kg CH₄/h but the comparison site's fall 12. The adjusted result is **3 kg/h more emissions**, despite 69 kg/h extra collection and 276 kW more paid output. One unresolved methane increase blocks expansion. All inputs are illustrative. [examples.py](examples.py) regenerates both fixtures from the [blank sheet](blank.csv).

## Lock the comparison first

1. Copy [example_plan.json](example_plan.json), set label to FIELD and replace every assumption. Each entry lists a pair ID, trial site and comparison site, in that order. Match sites on pre-trial performance and trend, weather, throughput, age, obligations, remaining capacity and power market. Use similar scale and one defensible common price. Compare against ordinary maintenance, committed upgrades and feasible use of gas already flared. Keep the pre-existing portfolio in both arms. Do not claim extra recovery after the comparison would catch up.
2. Use one pair per independent cluster. Shared meters, gas systems, contracts, operators or common shocks may tie sites together. Never count readings, repeated windows or multiple wells at one facility as independent sites. For a prospective study, use independently assigned early and later rollout within eligible pairs where feasible. Archive allocation, eligibility, exclusions, pre-trend evidence, confounder review and decision date **before seeing results**. The software does not establish independence or execute a rollout.
3. Set the common UTC start dates and equal whole-day durations. Choose windows that include outages and comparable service. Precommit the fixed annual cost per trial site including financing at the buyer's hurdle, equipment, measurement, insurance and incremental fixed service. Record real, consistent dollars and the energy-only contract price per net kWh. Exclude public support, certificates and carbon payments. Set a documented upper bound on net kWh per kg of CH₄ and hard absolute rate error allowances **per site-window**, including sampling uncertainty. If these cannot be bounded, leave the affected records unverified.
4. Run `prepare` on this plan and archive the original bytes and fingerprint outside the analysis folder. Retain the original independently dated commitment. A hash detects changes relative to that copy and cannot prove when it was made. Fill a copy of its measurements.csv. Use `score` with that same plan and archived fingerprint. Keep raw ledgers, proof of prices and sensitive site records local.

## What to enter

Each row covers one entire window. Keep the first five columns unchanged. Use actual totals, never nameplate power, flow snapshots or best operating hours.

| Column | Full-window evidence |
|---|---|
| review | Enter OK only after independent reconciliation. Otherwise enter GAP. Missing rows, duplicate records, changed dates, energy beyond the declared gas limit or unverified entries block a decision. |
| collected_kg | Total metered methane mass entering collection, including gas sent to flare. Exclude purchased and non-waste fuels. |
| emitted_kg | Independent total methane to atmosphere in the common boundary, including fugitive, vented, engine, flare and downstream losses once. Document inventories, displacement and other uses. Avoid adding stack losses twice. |
| paid_kWh | Net landfill electricity paid for or verifiably displacing purchases at the frozen rate. Deduct parasitic use. Exclude unsupported exports and fuel used elsewhere. Reconcile stored gas across windows. |
| variable_USD | Variable expenses and lost contribution from other uses. Exclude items already deducted from net power or covered by annual charges. |

## Decision rule

For each series take (trial after − trial before) − (comparison after − comparison before), divided by common hours. Reverse the emissions sign so positive means avoided. Raw surplus per hour equals the paid power change times price, less the variable expense change and annual charges divided by 8,760. The last term allocates cost to calendar hours. **No short-window effect is multiplied into annual savings.**

For a lower screen, subtract four times each per-reading rate error from the corresponding benefit, and add four cost errors to expense. This follows the triangle inequality for four readings. Cap positive methane credit at positive corrected collection gain. Cap positive paid power at that same mass rate times the net conversion bound. Keep adverse changes. Corrected surplus uses the capped power and the higher cost. This screen cannot separate rerouting and new gas without reconciled source and delivery ledgers.

A win requires all four corrected benefits above zero. For n independent pairs with k wins, the one-sided tail under a win chance of at most half for each pair is bounded by the sum of n-choose-j for j from k to n divided by 2ⁿ. At eight pairs, seven wins give 9/256. Four pairs can never clear 5%, even with four wins. A single site can check arithmetic only. At a hypothetical independent 80% chance of a win, the count rule alone succeeds 50.3% of the time at eight pairs and 86.7% at eighteen. The additional gates reduce those rates.

Require a complete cohort, tail ≤5%, positive equal-pair means for all four corrected benefits and strictly positive corrected avoided methane in **every** pair. Use a single prespecified analysis. Without independent pairs and a credible common counterfactual, treat the results as descriptive only. Measurement allowances are deterministic sensitivities, not confidence intervals. Investigate adverse findings and require an independent repeat in another season before considering expansion.
