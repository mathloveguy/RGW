# Second check of the self-balancing section: the formulas hold, one sentence was wrong, one claim is now more general

25 December 2026. An AI check of [one section](ALLOCATION_RULES.md#a-balance-value-computed-from-the-sectors-own-emissions-pays-a-large-plant-less), without independent expert review. Nothing has been sent.

**Derived by hand before opening the script, and held:** the zero-sum identity; 1 − s and 1 − H; the balance value and λ(2r − 1)(1 − τ); the half-circle weights, including two equal plants, a share of exactly one half and arcs that wrap; (2s − 1)/s; the output-weights formula. The adipic acid ranges are true bounds: the unknown plants were taken as one plant, then as infinitely many.

**Corrected**

- **Who bears the lost half.** The note said it came out of the other plants' allowances. It comes out of the cutting plant's own allocation; what the plant *keeps* is what the others lose. The [draft comment](industrial-n2o/outreach/COMMENT_NATIONAL.md) had the same error.
- **Plants above half.** The claim covered linear weights only. It now covers any rule with non-negative allocations. The proof lets E_j fall towards zero, so it needs no continuity and no value at zero, but balance must hold there. With a floor on E_j, the bound loosens by that floor.
- **Negative allocations escape it** with three or more plants. Example: outputs 6, 2, 2 with a weight of −½ between the small plants.
- **Conditions added:** fixed outputs, other emissions and price; groups count jointly; the lag statement needs constant outputs and the first case; the ±3% limits.
- **"Hundreds of units"** had no support in the repository and was reworded. The Fischer sentence now claims less.

**Script.** It tested the closed forms and the construction, not the necessity half, which rests on the proof. Edge cases and the negative example were added.

**Source.** The balance value's wording was re-read in the ministry's plan (printed p. 10): it is computed from the same year's verified results.

**Unchecked:** the text of Fischer 2011 (Crossref confirms title, journal and year) and other literature; plant outputs, which are capacity times reported utilisation; price and output responses.
