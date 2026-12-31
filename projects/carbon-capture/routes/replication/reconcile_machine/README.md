# The hydroxide and kiln machine: why two models disagree, and what to quote

31 December 2026. **AI reconciliation of two AI models' desk estimates, then checked by a second AI session. Not an engineering estimate; no engineer or vendor has reviewed it.**

Costs are 2025 US dollars per net tonne of CO2, at a 7.5% yearly capital charge [A]. Tags: [S] read in an opened source, [N] from a sibling note, [D] computed by [`reconcile.py`](reconcile.py), [A] assumed.

## Findings

1. **Both models were too low.** The reconciled central figure for capture alone is **$191** [D], against the study's 142 and the replication's 162 [N].
2. **Two equipment gaps are about equal.** The study left out "other equipment", buildings and the transformer, $99.5M of $510M direct cost [S]; restoring what belongs to this plant adds $13. The fan contactor adds $13 [D].
3. **The replication left out property tax, insurance and construction interest,** and used an assumed inflation factor (1.33) below the plant-cost index (1.49) [N; its 2025 value is partly assumed].
4. **With compression, storage and the other lines, the machine costs about $390 / 250 / 185** (documented / central / best) [D], not 267 / 198 / 150 [N].
5. **The $5 answer does not change** [D].

## The bridge

Study to replication, $ per net tonne [D from N and S]. Rows sum to the gap; [bridge.csv](bridge.csv) splits them further and gives sources.

| Difference | Central: study | replication | gap | **ruled** | Best: study | replication | gap | **ruled** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Contactor capital | 15.9 | 28.6 | +12.7 | **28.6** | 13.0 | 26.5 | +13.5 | **13.0** |
| Kiln, pellet reactor, oxygen, filter | 49.5 | 49.5 | 0.0 | **49.5** | 45.9 | 45.9 | 0.0 | **45.9** |
| Other equipment, buildings, transformer, turbine | 1.3 | 21.4 | +20.2 | **14.4** | 1.2 | 19.9 | +18.7 | **13.4** |
| Gas and power | 21.9 | 29.0 | +7.1 | **26.9** | 20.3 | 24.4 | +4.1 | **20.3** |
| Labor, upkeep, sorbent, water, land | 31.3 | 43.7 | +12.4 | **39.0** | 23.9 | 31.1 | +7.3 | **34.3** |
| Property tax and insurance | 13.5 | 0 | -13.5 | **24.7** | 3.1 | 0 | -3.1 | **4.8** |
| Construction interest | 8.7 | 0 | -8.7 | **7.8** | 7.4 | 0 | -7.4 | **6.1** |
| Price year | 0 | -10.2 | -10.2 | **0** | 0 | -16.4 | -16.4 | **0** |
| Net tonnes per gross tonne | 0 | 0 | 0 | **0** | 0 | 2.8 | +2.8 | **4.4** |
| **Capture only** | **142.1** | **162.0** | **+20.0** | **190.9** | **114.8** | **134.2** | **+19.4** | **142.2** |

Capital charge, plant use (90%) and scale (1 Mt/y) match [N].

## Rulings

The published design is [Keith et al. 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf). Central here is its plant C: gas kiln, purchased power, and (inferred from its capital [D]) mature-plant costs.

- **Contactor: replication for central.** Its cost rests on an estimate from the cooling-tower maker SPX, with fans and field installation [S]. The study's wind-driven cassettes ($2.31 per m² of surface before escalation [N]) have never been built [A], so they belong only in best.
- **Fan and pump power: neither.** The paper gives 61 + 21 = 82 kWh/t [S].
- **Other equipment: include it.** The paper prints $694 per t/yr for plant C [S]. After compressor, contactor and loop equipment, that leaves $14 for this row, not $21 [D].
- **Other power: study.** The compressor uses 132 kWh for each of 1.30 tonnes handled [S], or 172 kWh [D]. The replication took off 110 [N].
- **Gas: $3.5/GJ in central,** the paper's price [S]; the study's $3.0 in best [A].
- **Labor and upkeep: neither.** The paper gives $26 for plant C, including water and make-up chemicals [S]. The study took 46% of it and added its own items; the replication used rows for other plants [N].
- **Tax and insurance: include, on the whole plant [A].** The paper names neither as operating cost; its construction insurance and project taxes sit in capital, and it says labor dominates fixed cost [S]. The US laboratory study charges them separately, at 2% of plant cost [S].
- **Net factor: 0.90 central, 0.94 best.** The paper reports 0.9 for its all-gas plant [S]. Scaled to plant C's gas use that is 0.94 [D], so 0.95 and 0.97 are too favorable.

## Reconciled figures

| $ per net tonne [D] | Documented | Central | Best on paper |
|---|---:|---:|---:|
| Capture only | 304 | 191 | 142 |
| Compression | 19 | 20 | 16 |
| Transport and storage | 24 | 12 | 3 |
| Monitoring and registry | 4 | 3 | 2 |
| Owner's costs, their interest, decommissioning | 39 | 24 | 21 |
| **All-in, class A storage** | **390** | **249** | **184** |

- **Documented** is the paper's baseline, plant A, with early-plant costs [S]. The study had used the mature plant here [N].
- **Best** assumes the untested wind contactor. With fans it is $160 for capture and $202 all-in [D].

**Disputed part** [D]: capture-only central is $191 as ruled, $166 without property tax and insurance, $158 also without construction interest, which is the paper's own scope. The study already carried $22 of these $33 [N].

**Agreement with the paper** [D from S]. Plant C's $113 per captured tonne (2016, with compression) is $177 per net tonne in 2025 dollars; the reconciliation on the same scope gives $179. Plant A gives $264 against $269. The study sat below the paper.

**Outside check.** The [US laboratory study of the same process](https://netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSolventSystem_083122.pdf) (0.9 Mt/y net, 85% use, capital ±50%) gives $277 before transport and storage, March 2020 dollars [S]. At 7.5% with construction interest, without owner's costs or compressor capital, that is about $316 [D] ($309 with $3.5 gas), near the documented 304. Same design, different estimator.

## What to quote

- **This machine:** about **$250, range $185-390** all-in [D]. Its row becomes 390 / 250 / 185.
- **The two waste-free machines together** (this one and the [solid-amine reconciliation](../reconcile_amine/README.md), done and checked), all-in [D, from that note for amine]: best about **$165-185**, central about **$250-370**, documented **$390 to $1,020**.
- **After-capture costs:** using the [checked rebuild](../ancillary/README.md) instead of the study's figures would raise the totals here by about $11 in central (range $4-11 across cases) [D].

**Conditions on the central figure.** US-priced gas, a mature 1 Mt/y plant, 90% use, and power at $30/MWh [A] carrying no more than about 100 kg CO2/MWh [D]. At 300 kg/MWh all-in is $270 [D].

**Remaining uncertainty.** All-in central runs from $205 to $338 as the capital charge goes from 5% to 12.5% [D]. With the US laboratory's capital it would be about $313 all-in [D]; that includes a gas power plant, so is somewhat high.

**Solid amine** is [reconciled separately](../reconcile_amine/README.md) [N]: all-in documented / central / best **1,020 / 371 / 165** (best $213 with gas heat), capture only 936 / 296 / 135. No waste-free machine reaches $100 on defended inputs.

## What neither model can settle

- **Installed cost of the contactor and pellet reactor.** This needs a vendor quote. The pellet reactor is $95M direct (mature) in the paper and $193M bare erected, March 2020, in the US laboratory study [S]. The paper's text gives $285 per t/yr for the contactor [S]; its table implies $207 mature or $350 early [D]. Using $285 adds $11 [D].
- **Make-up chemicals.** The US laboratory study charges $32/t for potassium hydroxide and limestone [S]; the paper puts calcium disposal and make-up at $0.22 [S].
- **Whether a wind-driven wet contactor works,** and its uptake, drift and life.
- **Actual running hours, staffing and upkeep.**

Run `python3 -B reconcile.py`. It writes [bridge.csv](bridge.csv), [quote.csv](quote.csv) and [ledger.csv](ledger.csv) (rows for the study's merged ledger). Sources are in [sources.csv](sources.csv).

## Independent check (31 Dec 2026, second AI session)

**Confirmed** [S, D]: both CSVs reproduced before editing and bridge rows sum to the gap. Table 3 (read as an image) totals $510.1M, with $77.0M, $5.8M and $16.7M in the three lines. The study's loop capital omits them, and indirects and contingency only multiply included lines, so restoring them does not double count. Table 2 cases and capital factors match. Owner's costs are counted once. The NETL conversion reproduces.

**Corrected:** best net factor 0.95 to 0.94 (capture 141 to 142, all-in 182 to 184); "$20 against $13" to $13 each; quoted low end $90 to $185, solid amine stated apart; added the paper, gas-price and power-carbon checks. The paper's $26 is 3.4% of capital a year for all non-energy items [D], so it is unlikely to hold a further 2% of tax and insurance [A].

**Not checked:** sibling figures for compression, storage, monitoring and solid amine; the price indices' sources. Compression uses 83 kWh per tonne delivered [N] against the paper's 132 [S]; the paper's figure would add about $2 [D].

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../../machines_e20/README.md)).
