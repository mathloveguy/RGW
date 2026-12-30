# How cheap can a wind-driven sheet contactor be, installed?

31 December 2026. AI calculation from published prices. No quote, prototype, structural engineer's check or measurement.

**About $0.70 per m² of exposed surface is the central estimate, but the contactor alone then costs about $6.9 per tonne.** That is at the uptake of a hydroxide film and a 7.5% yearly capital charge. It already exceeds a $5 total. Renewing the sheets costs more per tonne than building the structure.

**These figures include no sorbent and no way of regenerating it.** Wetting, enclosing, moving or taking down the sheets is not priced, so this is one part of a plant, not a capture cost. It is also not shown that closely spaced sheets stay apart in wind (section 2).

| Target, installed $/m² of surface | Reachable? | What it takes |
|---|---|---|
| 1.9 | Yes, on paper | Hanging fabric on orchard-type structures at US wages |
| 1.0 | On paper, only if the sheets stay apart | Sheets packed 10–20 mm apart in deep blocks, so one storm-rated frame carries over 100 m² per m² of front |
| 0.2 | Only with every low value at once | 50 g/m² fabric at Chinese prices lasting 10 years, machine hanging, $6/h labor, 15% overhead |

I found no built structure that demonstrates any of these for closely spaced sheets. The cheapest standing analog with a clear installed scope costs $1.35 per m² in 2016 money, about $1.6–1.8 in 2025 dollars.

"Surface" counts both faces: 1 m² of sheet is 2 m² of surface. Tags: [S] opened source, [D] derived, [A] assumed, [U] unverified.

[Script](contactor.py) · [Concept results](concepts.csv) · [Analogs](analogs.csv) · [Ledger](ledger.csv) · [Sources](sources.csv)

## Results by concept

All [D]. Total = capital charge at 7.5% + sheet renewal + maintenance. Sorbent, regeneration, land and storage are excluded.

| Concept, case | Installed $/m² | Capital charge at 5 / 7.5 / 12.5%, $/t | Total, $/t | Total at 10 / 100 µmol/m²/s, $/t |
|---|---:|---:|---:|---:|
| A. Cable-hung curtain blocks, low | 0.09 | 0.24 / 0.36 / 0.61 | 0.58 | 1.08 / 0.24 |
| A. central | 0.69 | 1.77 / 2.65 / 4.42 | 6.85 | 12.8 / 3.03 |
| A. high | 2.64 | 7.1 / 10.7 / 17.8 | 50 | 92 / 24 |
| B. Hop-yard trellis with hanging strips, low | 0.17 | 0.61 / 0.91 / 1.52 | 1.26 | 1.97 / 0.67 |
| B. central | 1.04 | 2.53 / 3.79 / 6.31 | 8.09 | 15.1 / 3.02 |
| B. high | 5.48 | 14 / 21 / 35 | 65 | 117 / 26 |
| C. Packing cassettes in a rack, low | 0.51 | 1.20 / 1.80 / 3.00 | 2.04 | 3.97 / 0.79 |
| C. central | 2.31 | 5.7 / 8.6 / 14.3 | 10.9 | 20 / 4.5 |
| C. high | 4.73 | 12 / 19 / 31 | 29 | 52 / 12 |

The main columns use the hydroxide film (22 µmol/m²/s, 31 kg/m²/yr in fresh air). The 10–100 range is from [Lackner 2009](https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf) [S]. "Low" stacks every favorable value and is not a forecast. Concept C assumes its packing lasts the plant's life, which is favorable.

## The cycle note's allowance was too generous

- It allowed $1.86/m² for $5/t. That assumes fresh air everywhere and no sheet renewal.
- In a cost-optimal block, surfaces see depleted air through a boundary layer. Uptake is **70%** of the fresh-air value [D].
- With renewal and maintenance, the central yearly cost is 19% of installed cost, not 7.5% [D].
- For the central case, $5/t therefore allows only **$0.50/m²**, and a $1/t contactor budget allows **$0.10/m²** [D].
- These two figures assume the central mix of renewed and permanent parts. At 5 / 12.5% capital, $5/t allows $0.58 / $0.40. If sheets never needed renewal, it would allow $1.02/m².
- At 10 and 100 µmol/m²/s the $5/t allowance is $0.27 and $1.19/m².

## 1. Air: pack densely, about 1.5 m deep

I assume laminar channels, a Rayleigh wind averaging 5 m/s at 5 m height, wind aligned with the gaps, and 90% uptime [A].

- A 10 mm gap and 1 m depth give 23.8 kg/m²/yr before downtime. A 5 mm gap and 5 m depth give only 4.6, because the wind goes around.
- The cost optimum is a gap at the practical minimum (10–20 mm [A]) and a depth of 1–2 m. That puts 130–400 m² of surface behind each m² of front, within Lackner's 50–500 [S].
- Wind speed matters little: moving from 3.5 to 7.7 m/s changes the total from $7.1 to $6.6/t.
- Wind direction matters more. If the wind suits the gaps only 70% of the time, the central total becomes $9.8/t.
- Depletion along a single block is not the limit: a block takes only 4–8% of the CO₂ passing through it at 5–10 m/s [D]. The 36–44% [ceiling in the cycle note](../../cycle/README.md) is not binding here. Depletion between rows is handled only by the land estimate in section 6.
- Holding the gap wider costs more. Central totals at fixed gaps of 20, 30, 50 and 100 mm are $7.3, $8.3, $10.4 and $16.7/t [D].

## 2. Storms do not set the floor for dense blocks

- A 45 m/s gust gives about 1.0 kPa on a block front [D], using the [ASCE 7 form](https://skyciv.com/docs/load-generator/wind/asce-7-wind-load-calculations-open-signs-frames/) (secondary source) and assumed exposure and shape factors.
- Resisting that with posts, guys, cables and anchors costs about $20 per m² of front before overhead. Posts and anchors are the largest items. Spread over 270 m² of surface, it is **$0.11/m², or 16% of the total**.
- The check found the hop-yard pole too weak for an 8 m bay (bending about 13 kNm at the gust, against about 10 kNm strength for an assumed 127 mm pole). Post cost is now 1.6 times higher in the central case [D, A]. Strand size is in range. The anchor price ($4 per kN) is at the low end [A].
- Furling at 25 m/s would save only $0.05/m². Design the frame for the full load.
- Losing every sheet once costs $0.54/m². One such loss in 20 years adds about $1.4/t. The outermost sheets are the obvious sacrificial part.
- A wide, low canopy is sheltered. Its interior sees roughly 36 Pa, about 28 times less than a block front [D, A]. Its edges still take full load.
- Ice is different. A 5 mm layer on each face weighs 9 kg/m², 92 times the fabric. This design needs a frost-free site.
- **Not resolved, and probably decisive:** flutter, fatigue and sheets sticking together. At 5 m/s free wind the flow between sheets is about 3 m/s. With supports every metre and 83 N/m of tension, neighbouring sheets are predicted to bow into each other above about 1.6 m/s [D, a rough inviscid estimate, not a measurement]. Staying apart in 10 m/s wind needs about 1,400 N/m, or supports every 0.24 m. The extra frame tension alone would add about $3/t.
- Once wet sheets touch, a 50 µm water film holds them with about 3 kPa, against about 15 Pa of wind pressure [D, A]. Expect them to stay stuck.
- So treat 10–20 mm spacing of free-hanging fabric as implausible until tested. Rigid, frequently supported packing (concept C, $10.9/t central) is the safer design assumption. Cooling-tower fill uses formed rigid sheets, typically about 19 mm apart [U].

## 3. What outdoor structures cost

| Structure | $/m² of ground | $/m² of exposed surface |
|---|---:|---:|
| Drape hail net, material only ([Minnesota](https://www.frontiersin.org/journals/insect-science/articles/10.3389/finsc.2023.1266426/pdf)) | | 0.30 |
| Anti-bird/hail net [subsidy norm, India](https://nhb.gov.in/hindi/pdf/Cost%20Norms.pdf), scope unclear | 0.40 | 0.20 |
| Permanent citrus net, installed ([Riverland 2016](https://data.environment.sa.gov.au/Content/Publications/Netting%20Over%20Citrus%20in%20the%20Riverland%20June%202016.pdf)) | 2.70 | **1.35** |
| Permanent [cherry net](https://www.cherrygrowers.org.au/cherry-industry-essentials/bird-deterrent-case-study/), installed, Australia | 5.2–6.5 | 2.6–3.3 |
| Hop trellis without sheet ([Michigan 2014](https://cropsandsoils.extension.wisc.edu/files/2023/08/Estimated_Costs_of_Producing_Hops_in_Michigan_E3236.pdf)) | 1.84 | |
| Overhead raisin trellis without sheet ([California 2024](https://boe.ca.gov/meetings/pdf/2023/ah53424.pdf)) | 1.5–2.1 | |
| Shade-cloth house (same California handbook) | 19–23 | 9.7–11.5 |
| [Fog collector](https://mdpi.com/2073-4441/10/4/372/pdf) | | 2.5–25 |
| Geotextile laid on the ground ([South Dakota 2024](https://dot.sd.gov/media/qqhgg24h/2024-bid-item-price-report.pdf)), one face | 3.96 | 3.96 |
| Silt fence, installed (same report, 0.61 m height assumed) | | 13.4 |
| Solar tracker hardware, no field labor ([vendor prices](https://taiyangnews.info/technology/balancing-cost-and-value-in-solar-tracker-systems)) | | 4.4–15.4 |

Source figures are [S]; conversions are [D] with assumed exchange rates, in the money of the source year. Nets and meshes are mostly holes, so counting both faces overstates their real surface and flatters them as film analogs. Even solar racking, after years of cost cutting, stays far above $1.9. The difference has to come from stacking many sheets behind one frame, which no analog does.

I could not open the New South Wales netting economics or the snow-fence guide. The check did open the [NREL solar benchmark](https://docs.nlr.gov/docs/fy25osti/92536.pdf): 2024 utility-scale labor was $0.24/Wdc and balance of system $0.33/Wdc [S], both including electrical work, with no racking-only price per m². I found no usable installed price for structural snow fence.

## 4. Sheet life and handling dominate

- Central cost before overhead, per m² of surface: hanging labor $0.20, fabric $0.13, fasteners $0.05, tension frame $0.03 [D].
- Fabric is $1.24–2.20/kg ([Q1 2026 index](https://www.expertmarketresearch.com/price-forecast/non-woven-fabric-price-trends)) [S]. The central case uses 100 g/m² [A].
- Hand installation of nets takes [about 260 hours per hectare](https://www.freshplaza.com/north-america/article/2164799/increasing-demand-for-anti-insect-nets) [S]. A tractor draping system in the Minnesota study needs about 1.2 hours per 1,000 m² [D]. The central case takes half the hand rate [A].
- Machine hanging alone cuts the central total from $6.9 to $4.0/t. It is the largest single lever.
- A [net maker](https://eyouagro.com/guides/agricultural-netting-lifespan/) claims 3–5 years for insect nets and 8–12 for hail nets [S, vendor]. Unstabilized polypropylene lost [over 90% of its strength in 18–21 months](https://www.issmge.org/uploads/publications/116/117/ICEG2023-198.pdf) in Portugal [S].

| Sheet life | Central total, $/t |
|---:|---:|
| 3 years | 11.5 |
| 6 years (central) | 6.9 |
| 10 years | 5.0 |
| 20 years | 3.6 |

Dust and biological growth are not costed. I found no uptake data for fouled sheets.

## 5. A liquid film costs more

- Drift eliminators, basin, pumps and piping add $0.21/m² (low) or $0.64/m² (central), or $0.8–2.5/t in capital charge [D from assumed unit prices]. Everything in Keith's contactor besides the packing equals $1.90/m², or $7.3/t [D].
- [Evaporative-pad equipment](https://www.aces.edu/blog/topics/farming/greenhouse-cooling/) works out at about $5/m² of wetted surface [D].
- Drift control is the main risk. One [2006 quote](https://www.cmu.edu/ceic/assets/docs/publications/phd-dissertations/2006/joshuah-stolaroff-phd-thesis-2006.pdf) was $500 per m² of demister [S], which alone gives about $3.8 per m² of surface.
- Continuous wetting would take about 630 kWh/t. Wetting 3% of the time takes about 19 [D, A].

## 6. Floor and land

- **Physical floor:** about $0.05/m², or $0.13/t in capital charge [D]. That is 20 g/m² fabric, machine-hung, with a minimal frame, no overhead and no renewal. It is not a design. Physics and storms leave room; handling, renewal and contractor overhead use it up.
- **Land:** if the atmosphere resupplies CO₂ at 2 cm/s (range 1–5) [A], a large field needs at least 2.1 m² per t/yr (0.8–4.2). Concept B central uses 9.0. Concept A rows would stand about 110 m apart.

## What would change the answer

1. A wind test of 1 m × 5 m sheets at 10–20 mm spacing, for flutter and contact.
2. Measured machine-hanging rates for vertical sheets.
3. Ten-year outdoor life for thin fabric that also carries sorbent.
4. A way to regenerate the sorbent without taking sheets down or enclosing the block. That cost is not included.

Run `python3 -B contactor.py`.

## Independent check (31 Dec 2026, second AI session)

This is an AI check of an AI calculation, not expert review.

**Held**

- The script ran and reproduced all four CSVs exactly; the README numbers matched.
- Capital-only allowances recomputed separately match: $2.79 / $1.86 / $1.12 for $5/t at 5 / 7.5 / 12.5% with 90% uptime. $0.52 followed from the stated assumptions (now $0.50 after the post correction).
- A hand estimate for a solid sheet at a 45 m/s gust (dynamic pressure 1.2 kPa, drag coefficient 1.2) gives 1.5 kPa; 50% porous fabric (0.6) gives 0.7 kPa. The note's 1.0 kPa block load is reasonable.
- Analog per-hectare to per-m² conversions are arithmetically right.
- Re-opened and matching: Riverland net (AU$36,000/ha, material and installation), Michigan hop budget, cherry net range, California handbook, nonwoven prices, strand price, US wage, 260 h/ha, net life ranges, DrapeNet bundle price.

**Corrected**

- Posts strength-checked: central structure $16.8 to $19.8 per m² of front; concept A central $0.70 to $0.69/m² (the optimum moved to a 2 m depth) and $6.75 to $6.85/t; A high $2.67 to $2.64/m², $49.96 to $50.49/t; A low $0.57 to $0.58/t; C low $2.03 to $2.04/t.
- Allowance $0.52 to $0.50/m²; uptake fraction 72% to 70%; dependent figures in sections 1–6 updated.
- Drape-net labor: the paper's 3.52 h/ha of tractor time equals its 211 minutes, so 17.6 person-hours per hectare is confirmed; the 3.5 person-hour alternative is dropped.
- NREL benchmark: "could not open" to opened.
- Added: sheet divergence and wet-contact estimates, wider-gap costs, allowance sensitivities, a 2025-dollar remark, and the exclusion of regeneration in the opening.

**Could not check**

- HTTP 403 for the Portuguese geotextile ageing paper (the author had opened it), the New South Wales netting study and the snow-fence guide.
- Not re-opened: India cost norms (converting Rs 35/m² at today's rate understates its 2015 dollar value), fog collector, silt fence, tracker prices, Lackner, Keith, cooling-pad and Stolaroff figures.
- Pole diameter, timber strength and fill spacing are assumed or unverified. There are no data on dust, fouling or rain effects on uptake. Only a wind test can settle flutter and sticking.

**Conclusion:** the cost numbers barely move and no verdict flips. The buildability of concept A is weaker than first stated, so read its $0.69/m² as optimistic.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Settled figures.** For central values the reconciliation takes the published fan contactor, estimated with a cooling-tower maker: $29 per net tonne for the calcium loop and $26 for the waste-lime film. The wind-driven cassettes of this note have never been built and are kept only in the best cases, at $13 ([calcium loop](../../replication/reconcile_machine/README.md); [resin and waste-lime film](../../replication/reconcile_lowest/README.md)). With fans, the calcium loop's best case is $202 all-in, not $184.
- **Dollar year.** Rigid packing is priced from Keith 2018 with no year beside it. The [dollar-year audit](../../basis/README.md) reads it as 2016 money. In 2025 dollars the contactor line in the stacks went from $13 to $17 central for the calcium loop and from $15 to $19 for waste lime; the settled figures above now replace these. The hung-sheet design was not restated. This note keeps its unescalated figures.
