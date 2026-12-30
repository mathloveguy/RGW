# Can learning-by-doing take air removal to $5 per net tonne?

AI desk study, 31 December 2026. No measurement, no expert review. `python3 learning.py` rebuilds every number and CSV below. Tags: [S] read in an opened source (links in `sources.csv`), [D] derived in the script, [A] assumed, [U] unverified.

## Answer

**No. Learning alone does not get any route studied here to $5 on present evidence.** Two things stop it.

1. **Rates.** A curve with no floor reaches $5 within a plausible total only if the *whole* cost keeps falling 20% or more per doubling for about 20 doublings. Published rates for a whole air-capture system are 7–10% at first, then 5–7% [S, sievert_full].
2. **Floors.** Some lines hardly learn. Compressed CO2 with a real compressor costs at least $5.2 **even if all energy is free**, before any capture equipment (7.5% capital charge, lowest current storage estimate) [D]. In-place storage is different: monitoring at published registry prices costs $2.5–5.8, so it takes half or more of the $5 but does not always forbid it [D]. There the limits are the field work and the tonnes required.

## Starting point

- Price: $516/t, the CDR.fyi average of disclosed prices for direct air capture with storage (DACCS) [S, cdrfyi]. It is a price for mostly future delivery, not a measured cost. Modeled first solid-sorbent plant: $1,282; liquid solvent $670 [S, sievert_full].
- **Credits delivered:** 1,186 t by mid-2025, from six suppliers, of 2.47 Mt contracted [S, cdrfyi_dac, primary].
- **CO2 captured** is a different, larger quantity. Climeworks had just over 2,400 units in Iceland from 2021 to May 2025 [S, heimildin, press]. Mammoth netted 675 t in the first half of 2026, and Stratos took over 2,000 t in commissioning [S, claims]. That is roughly 5,000 t, mixing net and gross and leaving out other plants and periods [D].
- Model start: Q0 = 10,000 t [A], the right order for captured tonnes.

## Learning rates

| Technology | Cost fall per doubling | Source |
|---|---|---|
| Solar modules 1976–2025 | 27% (22% for 1976–2010) | own endpoint fit on [S, owid], [D] |
| Solar electricity; Li-ion; wind electricity; PEM electrolyzers | 20%; 21%; 13%; 9% | exponents in Way et al. 2022 [S], converted [D] |
| Solar and onshore wind installed cost, 2010–2023 | 33%; 23% (wind 9% since 1984) | [S, irena] p.51 |
| Flue-gas desulfurization; NOx scrubbing | 11%; 12%, from only five data points (another study found a rising, not significant, cost trend) | [S, iiasa_fgd], quoting Rubin 2004; original timed out |
| Pulverized coal plant; nuclear | 8% (6–12%); negative to 6% | [S, rubin] Table 1 |
| Coal or gas plant with carbon capture | projections only: 1–10%, 2–7% | [S, rubin] Table 1 |
| Large field-built process plant | heuristic 10–15% | [S, young] p.912, quoting cost guidance |
| DAC component types: simple and standard / design-intensive / complex | 22% / 13% / 5% | [S, sievert_full] Fig. 1, after Malhotra & Schmidt 2020 |

## What the two DAC studies assume

- **Young et al. 2023** [S]: capital learning of 5–15% (liquid KOH), 10–19% (electrochemical KOH), 10–18% (solid sorbent), 5–15% (MgO). Variable operating cost learns 0–5% (median 2.5%), with energy limited to 20% second-law efficiency. At Gt/y: $100–440, $450–1,350, $170–730, $100–540 per net tonne.
- **Sievert et al. 2024** [S]: ordinary parts (compressors, pipelines and so on) and variable operating cost learn 2.5% (0–5%); only novel parts learn fast. For solid sorbent, 9% of first-plant cost is novel (14–27%) and 91% learns 13.5% or less. For liquid solvent, 89% learns 2–8%. At 1 Gt/y capacity: $341, $374, $371 (liquid, solid, CaO). Their single-rate curves reach $16–165, which they show in order to reject them.

## Single power law, no floor (the best case)

Start $516, Q0 = 10,000 t. "Spend above target" is total purchases minus the target price times tonnes, the learning investment. All [D].

| Rate | Target | Doublings | Cumulative t | Spend above target | Year, doubling every 1 / 3 years |
|---|---|---|---|---|---|
| 10% | $100 | 15.6 | 0.49 Gt | $8.7 billion | 2042 / 2073 |
| 10% | $5 | 44.0 | 1.8×10^8 Gt | $1.6×10^17 | 2070 / 2158 |
| 15% | $100 | 10.1 | 0.011 Gt | $0.33 billion | 2036 / 2056 |
| 15% | $5 | 28.5 | 3,900 Gt | $5.9 trillion | 2055 / 2112 |
| 20% | $100 | 7.4 | 1.6 Mt | $71 million | 2033 / 2048 |
| 20% | $20 | 14.6 | 0.24 Gt | $2.3 billion | 2041 / 2070 |
| 20% | $5 | 20.8 | 18 Gt | $43 billion | 2047 / 2088 |
| 25% | $5 | 16.1 | 0.71 Gt | $2.5 billion | 2042 / 2074 |

At 5%, even $100 needs 43,000 Gt [D]. The $50 and $20 rows, two-year doubling and total spend are in `curves.csv`.

Tonnes and spending scale with Q0. For $5 at 20%, Q0 = 1,186 t gives 2.1 Gt and $5 billion; Q0 = 100,000 t gives 180 Gt and $430 billion [D]. The dates assume unbroken doubling every year or every three years from 2026. They are arithmetic, not forecasts. From $1,282, $5 needs 300 Gt at 20% [D].

## With floors

Capture hardware capital is left out of every floor, so real floors are higher. Reversible work is 122 kWh/t to capture CO2 at 1 bar and 78 kWh/t to compress it to 15 MPa [D]. Storage figures come from [`../../ancillary/`](../../ancillary/README.md), monitoring from [`../../mrv/`](../../mrv/README.md); net factor 0.97.

| Floor case | $/net t | $20 at 20% needs | $5 at 20% needs |
|---|---|---|---|
| None | 0 | 0.24 Gt | 18 Gt |
| In place, $0.50 monitoring (nobody has shown it) [A] | 0.75 | 0.27 Gt | 30 Gt |
| In place, metered reactor, Puro list fee, 1 Mt/y | 2.5 | 0.36 Gt | 152 Gt |
| Same, Isometric list fee | 4.3 | 0.50 Gt | 7,800 Gt |
| Tailings surface, Isometric list fee | 5.8 | 0.69 Gt | **never** |
| Tailings: field work about $4 at central inputs, Puro list fee | 8.1 | 1.2 Gt | **never** |
| Compressed, reversible work at $0.02/kWh, 2005 storage cost (unbuildable) | 5.4 | 0.63 Gt | **never** above $0.018/kWh |
| Compressed, free energy, real compressor at 10 Mt/y, lowest current storage | 5.2 | 0.60 Gt | **never** |
| Compressed, favourable (40% efficiency, $0.02) | 15.7 | 26 Gt | **never** |
| Compressed, documented (20% efficiency, $0.03) | 33.7 | **never** | **never** |

**Unreachable at any deployment:** $5 for compressed CO2 with real equipment and current storage costs; $20 only in the documented compressed case. The compressed verdict is close only when energy is free: a 5% capital charge gives $4.6 and the IPCC's 2005 storage figure $4.2, both still without capture equipment. NETL's best site alone is $6.7 [D]. Energy is not a true floor: solar power itself learns at 20%.

Sibling cyclic-plant designs sit at $82–135 documented and $7–20 favourable ([`../../cycle/`](../../cycle/README.md)).

## Is the needed deployment bigger than the problem?

Anchors: about 40 Gt CO2 emitted a year [A, as set in the brief]; 2,400 ± 240 Gt emitted 1850–2019 [S, spm B.1.3]. Removal by **all** methods, forests included, is 7–9 Gt/y in 2050 in sustainability-limited Paris scenarios [S, socdr8] and 8.75 Gt/y in the highest-ambition 2026 scenarios; novel methods together reach over 3.5 Gt/y [S, socdr26]. Cumulative DACCS 2020–2100 in 1.5 °C pathways is 0–310 Gt [S, spm C.3.5].

- **At 10%: yes, absurdly.** $5 needs about 70,000 times all CO2 ever emitted.
- **At 15%: yes.** 3,900 Gt exceeds all historical emissions and is 13 times the largest DACCS total.
- **At 20% or more, with no floor: no.** 18 Gt is about five years of all novel removal at the 2050 rate, and within the DACCS range. It needs every cost line, energy and storage included, to fall 103-fold.
- Reaching $5 within 310 Gt needs at least 17% on every line from $516; within 1 Gt, 24% [D].

**Has anything fallen 100-fold?** Yes: solar modules went from $132/W in 1975 to $1.11/W in 2012, 119-fold in 17.5 doublings and 37 years, and over 800-fold from 1976 to 2025 [S/D, owid]. DAC at a 20% rate and that pace (2.1 years per doubling) would reach $5 around 2070 with no floor [D]. But a module is one factory product. A DAC plant also buys steel, heat, land, wells and audits. Other technologies were not searched.

## Which method has the best learning case?

Doublings needed for $5 with no floor, from CDR.fyi average prices [S, claims; doublings D]:

| Method | Price | Doublings at 10 / 15 / 20% | What does not learn |
|---|---|---|---|
| Biomass direct storage | $61 | 24 / 15 / 11 | biomass supply, haulage, vault or well; land |
| Biomass with capture (BECCS) | $220 | 36 / 23 / 17 | fuel, large field-built plant, pipelines, storage |
| Mineralization | $392 | 41 / 27 / 20 | moving rock, field work, monitoring |
| Enhanced weathering | $352 | 40 / 26 / 19 | rock, grinding power, haulage, spreading; reaction rate set by geology and climate |
| Alkalinity enhancement | $395 | 41 / 27 / 20 | alkalinity supply, power, monitoring |
| DAC | $516 | 44 / 29 / 21 | energy, compression, wells, contingency, labour |

- **Lowest price:** biomass direct storage. Its cited ancillary floor is $11 before plant and markup, so it does not reach $5 ([`../../ancillary/`](../../ancillary/README.md)).
- **Best learning profile:** factory-made solid-sorbent or electrochemical modules, which end in the compressed-storage chain.
- **Rock spreading:** spreading free ground basalt costs $23–45 per tonne CO2 on its own, a mature farm operation [D, [`../../minerals/`](../../minerals/README.md)].
- **In-place tailings:** the only case where the start changes the arithmetic. From the sibling model's $19/t, $5 needs 6–13 doublings (0.6–65 Mt from 10,000 t) [D]. But $19 already assumes farm-rate tillage, which is mature; field work alone is about $4; the idea is untested; and tilled beds could supply only 0.1–1.2 Mt/y. The one contract is near $490.

No method combines a low start, a factory-made core and a low floor. A $5 attempt needs a change of design that removes whole cost lines, followed by learning on what remains.

## Is a contract price a fair start?

Only roughly. Prices include margin and first-plant risk, may be set below cost, and mostly cover undelivered tonnes, so $516 does not belong to any known Q0. The verdict does not depend on it. Starting from Keith's engineering estimate, $94–232 (2016 dollars, capture without storage, mature plant) [S, claims], $5 still needs 28–36 doublings at 10% and 13–17 at 20%. A mature-plant estimate has also already used up part of the learning.

## Limits

- A single-factor curve is a fit, not a law, and doublings from a very small base are especially uncertain.
- No DAC learning rate has been observed; all published rates are analogies or expert judgement.
- Floors use figures from sibling AI notes, at mixed dollar years. Chemical storage or free ambient energy at capture is not covered by the priced-energy floors.
- Historical rates here use different metrics (module price, installed cost, levelized cost) and are not strictly comparable.

## Independent check (31 Dec 2026, second AI session)

A different AI model, not expert review.

**Held.** Script, README and CSVs agreed. Doublings, tonnes, learning investment and dates were recomputed before reading the script, for all three Q0 values, and matched. Reopened and matching: Sievert, Young, Rubin 2015, Way, IRENA p.51, the solar series, IPCC, State of CDR, CDR.fyi prices. The main answer stands.

**Corrected (old to new).**

- Delivered-tonnes source: news site to CDR.fyi's own report. Captured tonnes (about 5,000) added as a separate quantity.
- In-place monitoring floor: $5.7 "never" (one survey answer) to $2.5–5.8 (registry list prices). In-place $5 is no longer ruled out by monitoring alone.
- Thermodynamic compressed floor: "never" to never above $0.018/kWh. Free-energy cases added ($4.2–6.2 before capture equipment).
- Scenario volumes labelled as all removal methods, not DAC.
- Scrubber rates: five-data-point warning added; the contrary trend was not significant.
- Added: 100-fold solar record, engineering-cost start, mineralization and tailings, Q0 = 1,186 t.

**Not checked.** Malhotra & Schmidt and Rubin 2004 (not opened by the first session, not retried); Climeworks' own performance page (403) and Puro audit files (404), so captured tonnes rest on press; Keith was read through the claims note. No audited industry total for captured CO2 was found.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Settled figures.** The machine starting points are now about $249 (calcium loop) and $371 (solid amine) central, all-in, and $184 and $165 best ([calcium loop](../../replication/reconcile_machine/README.md); [amine](../../replication/reconcile_amine/README.md)). The learning tables were not recomputed. A higher start needs more doublings, so the answer, no, is not weakened.
- **In-place tailings.** Field work of "about $4" and the $19 start use a farm tillage rate. At $185-230 per hectare for a dozer on tailings ([tailings](../../evidence/tailings/README.md)), field work is $16-21 and the central total $31-36 (scratch copy of `minerals.py`) [D].
- **Effect.** The tailings floor goes from $8.1 to about $21-25, so $20 also becomes unreachable there. From $31-36, $5 would need 8-9 doublings at 20 % or 17-19 at 10 %, not 6-13 [D]. The main answer, no, is strengthened.
- **Tailings start point withdrawn.** The [in-place reconciliation](../../inplace/README.md#reconciliation-with-the-minerals-note-31-dec-2026) puts tilled tailings at about $41 best and $400 central, mainly because additional uptake is about nine times lower. Use those in place of both the $19 and the $31-36 start. The answer, no, is strengthened again.
- **Dollar year.** In 2025 dollars the published forecasts are $124 (lowest) and $372-408 (medians), from $100 and $341-374 ([dollar-year audit](../../basis/README.md)). The $516 start is an average of past prices and was not converted. The learning tables were not recomputed.
