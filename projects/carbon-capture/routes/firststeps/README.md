# First steps: what to find out before anything else

**Needs re-verification:** rewritten after a red team changed the underlying notes. AI desk work, 2 January 2027. Nothing built or measured, no expert review, nobody contacted.

## The target

The study asks what it costs to take a tonne of carbon dioxide (CO2) out of ordinary air and store it. The target: once a method is running normally, its expected cost should be **at most one fifth (20 %)** of what a capture machine costs today in the same place. No design passes.

## Where the closest cases stand

- **Mine waste at the unbuilt Dumont nickel mine, Quebec:** thin layers of waste, turned over, take up CO2. **It misses on every carried reading: $267-355 a tonne against $202** at an assumed 2 % brucite, a reactive magnesium mineral ([note](../newmine_s20/README.md)). An earlier version of this page gave thresholds for a partial pass; that has been withdrawn. The gain from thin layers had come from a source that needs about twice the tailings area, which the design did not pay for.
- **A capture machine in Iceland:** $242 against $184 ([note](../iceland4_s20/README.md)). No pilot of this kind of solvent on ordinary air and no loss per tonne was found.

## The first five steps

Ordered by judgment: what decides most for the effort. [All steps](steps.csv). The study contacts nobody; approaching anyone is up to the owner.

**1. Find Dumont's brucite content.** This is the one cheap measurement that can rule the case out. It cannot rule it in. No page opened gives a deposit average; the owners hold mineral scans, or pilot-plant tailings can be assayed.

- **Below about 2.8 %:** no case at the carried turning gains (3.2 and 7.9 tonnes of CO2 a hectare a year) reaches $202 ([thresholds](../newmine_s20/checks.csv)).
- **Above about 3.2 % (reacting April to October) or 3.8 % (May to October):** the model falls below $202 on the shares of reacting brucite that sources state, 40-55 %. These edges are optimistic: the model lets the thin-layer gain grow with brucite, which nobody has tested.
- On this study's pessimistic share of a quarter, the edge is about 5 % in the shorter season, and none up to 10 % in the longer.
- One sample suggests 3-10 % by this study's own arithmetic. That is not a deposit average and settles nothing.

**2. Test what thin layers gain on the same area,** in field cells with Dumont material at Dumont's deposition rate. This carries most of the tonnes, and no field test of it was found.

- The model uses 11,000 tonnes a year (scaled to Mount Keith's tonnage). At 2 % brucite, $202 needs about **15,600-18,300** in the shorter season and **18,300-23,000** in the longer, on the stated shares ([same-area model](../minerals/deposition/README.md)).
- At the model's figure, thin layers without turning cost $274-322: a miss.
- A gain measured on a doubled area does not count unless that area is paid for: with it, Dumont costs $708-943.

**3. Keep those cells through two winters** and measure how much uptake happens in frozen months. No page measures it.

- At 2 % brucite both seasons miss: $267-311 and $304-355.
- The season matters between about 2.8 and 3.8 % brucite. If only 45 % of the year reacts, even 2 % figures rise to about $338 or more.

Turning gain is measured in the same cells but decides less now: at 2 % brucite it would take 18-25 tonnes a hectare a year, far above what small test cells support (3.2-7.9). Notes assume $3 million for a field test; none prices these cells or an assay.

**4. Bench-test the Iceland solvent on real air:** kilograms lost and heat needed per tonne. It can close the case, but not pass it alone.

| Change to the Iceland design, from the [note](../iceland4_s20/README.md) | Cost (target $184) |
|---|---:|
| As carried (loss 5 kg and heat 4.0 MWh central) | $242 |
| Solvent loss 1 kg | $217 |
| Heat 2 MWh | $211 |
| Both | $186 |
| Half-price release plant, 0.5 Mt a year, no fee to the host | $213 |
| After 10,000 plants instead of 100 | $208 |

Even the best row is short. Loss of 1 kg is judged optimistic, and 2 MWh lies below the carried range (2.86-8.57). The test would have to find both, and something else would still have to improve; the note shows no tested combination that reaches $184.

**5. Only if step 4 comes out far better than expected, pilot the Iceland machine** for two winters: loss, droplets carried off, heat and output. With an ordinary droplet eliminator the cost would be $429. Assumed cost: $100 million.

## What not to do first

- **The Iceland pilot before the bench test.**
- **District heat, wells, permits.** Needed, but none closes the gap. Only 15,000 tonnes a year of the Hellisheidi draft permit is open; a unit that size costs $404.
- **Anything at Mount Keith, Australia.** The design there costs $248-362 against $121; even the highest turning gain tried gives $148 as a retrofit ([note](../newmine_s20/README.md)).
- **Kenya:** $313 against $180.
- **Fermentation CO2.** Texas, about $77 against $123 for a planned, unpermitted 0.35 Mt a year ([note](../biogenic_s20/README.md)). Plants took that CO2 from the air, so it is outside the subject and not a pass. Whether it counts is the owner's decision.

## If every step comes out well

That would still be a model result. Dumont is not built, and counting the road there it misses ($443-598 as carried). Iceland's expected cost still has no tested route to the target.

## Independent check (2 January 2027, second AI session, after the source audits)

**This covers an earlier version, not the text above, which needs re-verification.**

**Verified:** every figure against the notes' current tables. The Dumont edges, the Mount Keith gain and all Iceland reruns were reproduced with scratch copies of the current scripts.

**Changed:** 2.41 % is shown as an edge with no margin, and what it depends on is stated; winter edges added; the 1 % range now covers only stated shares; Mount Keith moved from 20 to about 21 tonnes and to the revised $179-256. Order kept: brucite is one request and moves the verdict most; winter and turning share the same plots; the Iceland test can end its case but hardly pass it.
