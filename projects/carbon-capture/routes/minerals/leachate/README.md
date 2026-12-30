# Recirculating alkaline leachate over waste heaps: does it reach $5?

**No.** The central model gives about $102 per net tonne of additional CO2. If every input is favourable at once, it gives $7.3 at the cheapest published durable-registry fee and $5.5 at a fee no registry offers. None of 40,000 random draws reached $5, or even $20.

AI literature review and calculation, 31 December 2026. No test, no expert review. Tags: [S] read in an opened source, [D] derived in [`leachate.py`](leachate.py), [A] assumed, [U] unverified.

## What breaks it

1. **The water is usually too weak.** Drainage at Consett holds about 1-5 mmol/L calcium, against about 20 at lime saturation [S, [Mayes 2018](https://eprints.whiterose.ac.uk/132184/1/Mayesetal%202018%20EST%20-%20Atmospheric%20CO2%20sequestration%20in%20iron%20and%20steel%20slag%20%281%29.pdf)]. Falling from 5 to 1 mmol/L takes 5,700 m3 of water per tonne. Pumping that 13 m uses about 295 kWh, or $18 [D].
2. **Even perfect water has a pumping floor.** At saturation with every calcium ion used, the need is 1,080 m3/t. Spending no more than $1/t on power (at $0.05/kWh, 70% efficiency) allows a total lift of 4.7 m [D].
3. **Air supplies CO2 slowly, so each tonne needs a lot of irrigated ground.** At the central 8 kg/m2/y, every $1/m2 of installed equipment costs $9/t in capital charge alone [D].
4. **Free contact area and cheap metering exclude each other** (see Monitoring).

## Results

| Case | $/net t [D] | Uptake, kg/m2/y | Water, m3/t |
|---|---:|---:|---:|
| Heap top irrigated, central | 102 | 8 | 5,700 |
| Same, with lime-saturated leachate (20 to 5 mmol/L) | 40 | 17 | 1,500 |
| Same as central, gravity-fed, no pumping | 64 | 8 | 5,700 |
| Every input favourable, Isometric fee | 9.2 | 34 | 1,500 |
| Every input favourable, Puro fee | **7.3** | 34 | 1,500 |
| Every input favourable, $0.60 monitoring floor (not a published price) | 5.5 | 34 | 1,500 |
| Same, monitoring free | 4.9 | 34 | 1,500 |
| Lime-rich lagoon, central / favourable with Puro fee | 83 / 14 | 13 / 15 | 2,300 |
| New lined pad, liner or cheapest pad capital only [U] | 27-262 | 34 to 8 | |
| Purpose-built pond or cascade, capital only | 42-96 | 19 to 8 | |

The unfavourable corner uses about 2,060 kWh/t and emits more than it stores. The favourable corner stacks independent assumptions and is not a forecast. Storage is class A (calcite).

Central cost lines per gross tonne: power $17.7, pipes and spreading $17.6, toe drain and basin $14.2, site staff and compliance $12.3, overhead $11.0, pumps $6.1, monitoring $5.2, labor $3.3, breaking up crust $2.3. Net factor 0.88. Full lines are in [`lines.csv`](lines.csv).

**One step back from the favourable corner ($5.5):** weaker water gives $13.4; drain or pipe cost, or the surface factor, about $8 each; lift $7.3; published fee $7.3 ([`sensitivity.csv`](sensitivity.csv)).

## Assumed inputs (favourable / central / high)

| Input | Values | Basis |
|---|---|---|
| Calcium at toe, then after air contact, mmol/L | 20→5 / 5→1 / 2.5→0.5 | Bracketed by field data [S]; end points [A] |
| Surface factor over a flat film | 3.4 / 2.0 / 0.9 | Bracketed by two streams [D]; centre [A] |
| Lift including losses, m | 6 / 13 / 30 | [A] |
| Power, $/kWh; kg CO2/kWh | 0.03, 0.05 / 0.06, 0.35 / 0.086, 0.5 | [A] |
| Water spreading, $/m2 | 0.30 / 0.92 / 2.47 | Australian farm systems, A$7,500-10,000/ha [S, [GBCMA](https://www.gbcma.vic.gov.au/downloads/Farm_Water_Program/2019%20-%20Comparison%20of%20irrigation%20system%20costs.pdf)]; conversion, low value and doubling [A] |
| Toe drain and basin, $/m2 | 0.20 / 1.00 / 3.00 | [A]; high from heap-leach ponds, $2.22 in 2014 [U, Smith & Parra, copy of unestablished provenance] |
| Upkeep and descaling, share of capital per year | 4 / 8 / 15% | [A] |
| Site staff and water compliance, $/y; site size, ha | 50k, 300 / 100k, 100 / 200k, 30 | [A] |
| Crust breaking, $/ha/y | 46.5 / 186 / 1,116 | $46.5 per farm pass from the [minerals note](../README.md); number of passes [A] |
| Baseline, t/ha/y | 0.5 / 2 / 5 | [A] |

Also assumed: pumps $1,000/kW, uptime 70-90%, overhead 10-20%, one programme of 1 Mt/y. **No charge is included** for land, a liner, metals or surplus-water treatment, make-up water or closure, so the totals lean low (see Lines not charged). Capital recovery at 5% or 12.5% gives $93 or $120.

## Chemistry and rate

**Leachate strength.**

| Site | Calcium, mmol/L |
|---|---|
| Lake Calumet slag groundwater, pH 11.2-12.5 [S, [Roadcap 2005](https://www.csu.edu/cerc/documents/GeochemistryofExtremelyAlkalinepH12GroundWaterinSlagFilledAquifers2005.pdf), Table 2] | 27 (pH 12.5) and 18 (pH 12.2); 0.27 at another pH 12.2 site and 0.82 at pH 11.2 |
| Consett streams, 1978-2014 medians [S, [Riley & Mayes 2015](https://doi.org/10.1007/s10661-015-4693-1), Table 1, via PubMed] | 1.4 and 3.7 (58 and 149 mg/L) |
| Slag in water, no air, 50 days [S, [Hobson 2017](https://etheses.whiterose.ac.uk/id/eprint/20280/1/Hobson_AJ_SEE_PhD_2017.pdf)] | 2.5-3.4 |

Saturated water therefore exists in some old slag. Whether it lasts when the water is pumped round quickly is unknown, and I found no test. Consett's calcium fell only 0.4-0.5 mg/L a year under rain [S].

**Uptake from air.** Theory for a flat, clean film at 15 C gives 14 kg CO2/m2/y at saturation, 6.8 at 5 mmol/L and 3.0 at 1 [D; rate constants recalled, U]. The coordinator's 10 kg is a fair middle value.

| Measured | kg CO2/m2/y from air [D from S] |
|---|---:|
| Howden Burn, steep cascading stream | 19 |
| Dene Burn | 3.2 |
| Hownsgill wetland, flat | 0.6 |
| Brackish algae ponds approaching pH 12 ([DOE project](https://www.osti.gov/biblio/2440137)) | 13 |

The first three are calcite rates (147, 31 and 5 g/m2/day, Table 1 medians) times the measured atmospheric share. The same paper's Table 2 annual masses over the Table 1 areas give only 8.7 and 2.1 for the two streams [D], so these may be about 1.5-2 times high. Uptake in the algae ponds was nearly independent of stirring, as the theory predicts [S]. The pond tests did not address a calcite film on lime water.

## Mass and water balance

- **Spreading rate:** about 6 L/m2/h, within reach of leach-pad practice [D].
- **Best-corner uptake is generous:** 34 kg/m2/y from lime water exceeds the 31 this study uses for strong potassium hydroxide, because the factor 3.4 from a dilute cascading stream is applied to saturated water.
- **Calcite:** 19 kg/m2/y, a 14 mm layer each year at 50% porosity; 57 mm in the favourable case [D]. It forms where water meets air: on the heap surface, emitters and open channels. Tufa from slag is already known to [clog pavement drains](https://www.fhwa.dot.gov/publications/research/infrastructure/structures/97148/ssa1.cfm) [S].
- **Calcium supply is not the limit.** A 10 m heap with 5% free lime [A], 30% of it reached [A], lasts about 25 years centrally and 6 at the favourable rate [D].
- **Evaporation:** 1 m/y of net loss at $0.10/m3 [A] adds $16/t. The table assumes a humid site.

## Baseline and additionality

- Rain alone (0.5 m/y infiltrating [A]) moves 1.1 t CO2/ha/y at 5 mmol/L and 4.6 at saturation [D]. Consett's streams fixed 281-2,890 t in 37 years [S], or 8-78 t/y.
- Slag already left to weather before sale carbonates partly by itself; that share is baseline.
- Most of this calcium came from limestone calcined earlier. Under the study's rules the uptake still counts, because that emission has already happened. It would not count if payment caused more lime waste to be made.

## Monitoring

A separate cascade can be metered: flow times the drop in calcium, checked against calcite and alkalinity. But a built surface costs $42-96/t in capital alone ($1/m2 is $9/t in capital charge, $19/t with 8% upkeep, at 8.3 kg/m2/y). When the heap itself is the contactor, water picks calcium up again below the surface. Toe measurements then show circulation, not uptake, and solid cores are needed.

Using the [MRV note](../../mrv/README.md) for slag heaps at 1 Mt/y: $2.62/t with Puro's fee, $4.44 with Isometric's. A 100 ha site yields only about 8,000 t/y, so 1 Mt/y means about 120 sites and adds $3/t of site cost. A stand-alone 10 kt/y programme pays about $49/t for audit and data staff before any fee [D].

## Other stoppers

- **Vanadium.** Removing calcium can release it. In lab batches of fresh slag it reached 3.3 mg/L aerated (calcium stripped to about 0.25 mmol/L) against 0.36 without air [D from S, Hobson ch. 5]; block tests gave 0.86 against 0.49 mg/L [S, Table 4.5]. Calcium-rich field water holds far less, about 5-15 ug/L at Lake Calumet [D from S, Roadcap]. A loop that strips calcium moves toward the lab case, and any bleed or overflow of pH 12 water would need a permit. Whether a liner is legally required was not checked.
- **No liner.** Old heaps have none. Retrofitting means moving the heap: roughly $150-1,400/t [A]. A liner on a new pad, with upkeep, is $27-263/t [U unit price].
- **Stability.** Wetting a steep old heap needs geotechnical review; not costed.
- **Ownership.** At Consett the responsible company no longer exists [S].
- **Competing use.** Some steel slag sells for a few cents a ton [S, [USGS](https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf)], but irrigating a heap may delay its sale. Kiln dust is noted as recycled into kilns [S, [Renforth 2019](https://www.nature.com/articles/s41467-019-09475-5.pdf)].

## Lines not charged

Added by the second session; all [A] except the liner unit price [U]. Dollars per net tonne ([`uncharged.csv`](uncharged.csv)).

| Line and assumption | Central | Best corner |
|---|---:|---:|
| Land: free derelict heap to $10,000/ha | 0-11 | 0-2 |
| Closure: 10-30% of pipe and drain capital after 20 years | 0.6-1.9 | 0.1-0.4 |
| Surplus water in a humid site: bleed of 0.5 m/y treated (vanadium, pH) at $0.1-1/m3 | 7-70 | 1.5-15 |
| Make-up water at a dry site: 1-2 m/y at $0.1-0.5/m3 (replaces the line above) | 14-140 | 3-30 |
| Liner on a new pad | 127-263 | 27-56 |
| Liner retrofitted under an existing heap | 700-1,440 | 150-310 |

A "humid site" removes the make-up bill but creates the surplus-water one.

## Scale

- 1 Mt/y needs about 120 km2 of irrigated heap centrally, 30 km2 at best. With 10-50 km2 of usable heap [A], the reach is 0.1-0.4 Mt/y [D], at far above $5.
- New steel slag (190-290 Mt/y [S]) with 5% free lime [A] could bind at most 7-11 Mt CO2/y. The dumped 10-30% [A] gives 0.7-3.4.
- Carbide slag, about 33 Mt/y in China [U], has a chemical ceiling near 18 Mt/y [D]. It can also replace limestone in cement, which avoids a similar emission.
- I found no usable stock figure for legacy heaps, kiln dust or lime waste.

## Prior work

The idea is not new. [Stolaroff, Lowry and Keith (2005)](https://www.osti.gov/etdeweb/biblio/20562404) proposed dissolving slag or concrete calcium in water and reacting it with ambient air. They estimated an operating cost of $8/t CO2 [S, abstract]. The full paper could not be opened, so I do not know its water strength or capital cost.

## Cheapest decisive test

1. **Column, 8 weeks.** Fill a 3 m column with aged slag from the candidate heap. Feed water at 5 mmol/L calcium, 6 L/m2/h, and re-aerate it between passes. Measure calcium, alkalinity, vanadium and flow. **Pass:** outflow stays at or above 20 mmol/L throughout. Below 10, stop.
2. **Pad, 6 months, only if the column passes.** Three 100 m2 plots: recirculated, rain only, and tilled. Measure carbonate and radiocarbon in cores, pump energy and infiltration. **Pass:** at least 30 kg CO2/m2/y above rain only, with infiltration still above 6 L/m2/h.

Passing both supports about $7/t before the uncharged lines, not $5. The tilled plot matters because tilling was modeled at about $10/t with no water system.

## Limits

- Pipe, drain, site and descaling costs are mostly assumptions, so $102 is soft. The arithmetic linking calcium drop to water volume is firm; the 13 m lift and the calcium values are not.
- A flat-film surface factor of 1 in place of 2 raises the central case to $176.
- The surface factor rests on two streams.
- Crust that blocks uptake between passes is not modeled; it would raise cost.
- Riley et al. 2020 and Mayes et al. 2008 were not read. Access failures are listed in [`sources.csv`](sources.csv).

Run `python3 leachate.py`. It rewrites `ledger.csv`, `lines.csv`, `sensitivity.csv` and `uncharged.csv`; `sources.csv` is kept by hand.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review. **The conclusion is unchanged: no pass.**

**Held.**

- The script reproduces all CSVs exactly; the random draws use a fixed seed (5).
- Recomputed: 5,681 and 1,082 m3/t; 295 kWh/t and $17.7 at 13 m, 70% wire-to-water, $0.06 (both [A], reasonable); film uptake 13.9 kg/m2/y at 15 C and 21 mmol/L (hydroxide 0.042 mol/L, k = 4,460 L/mol/s, D = 1.49e-9 m2/s, CO2 solubility 1.9e-5 mol/L; rate constants still from memory); $9/t per $1/m2 capital charge.
- Re-read: Consett 1-5 mmol/L and ~20 at equilibrium; Table 1 rates and atmospheric shares; Riley & Mayes medians 58 and 149 mg/L and trends; Hobson vanadium; Roadcap Table 2.
- The sibling slag note agrees: its 2-65 g CO2/m2/day is the same rates assuming all carbon is atmospheric.

**Corrected.**

- Published-fee favourable cases omitted the $25,000 per site monitoring cost used centrally: best corner Puro $7.0 -> 7.3, Isometric 8.9 -> 9.2, lagoon Puro 12.4 -> 14.2.
- Calumet: "pH 12.2-12.5: 18-27, two other sites low" -> one pH 12.2 site held only 0.27 mmol/L. The slag note's "18-27 at pH 12.2-12.5" omits it.
- Vanadium: the lab figure was given without its conditions or the much lower field values.
- Smith & Parra was read from a third-party site; provenance not established. Link removed; liner, pad and pond-analogue prices retagged [U].
- Uncharged lines priced; stream rates flagged as possibly 1.5-2 times high.

**Tried against the conclusion.**

- Wetted heap face as the surface: that is already the central case (only spreading and drain capital; solid sampling in the monitoring fee).
- Gravity instead of pumps with every input favourable: $5.7 with Puro, $4.0 with the unpublished $0.60 floor. This is the only sub-$5 number found. It is not a pass: it needs alkaline water already perched above the face (fresh water fed once through would pick up calcium inside the heap and leave before absorbing), a fee nobody offers, no land or closure cost, and no discharge treatment (at least $1.5 more).
- Too optimistic: saturation under fast recirculation is untested; with the Table 2 stream factor (1.5) the best corner is $9.8.

**Could not check.**

- Liner and discharge law for any jurisdiction.
- Whether calcite seals the face; calcium in a recirculated column.
- Farm irrigation, pad and pond prices; Stolaroff's full paper; algae-pond slides.
- Access record. `rileymayes15`: PubMed Central deposit (PMC4483270), an authorized copy, not an open-access license. `gomes17`: publisher CC BY 4.0, stated in the White Rose PDF. The author records a bot check at core.ac.uk before using PubMed Central; no such page was retried here.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Rebuilt at higher figures (these replace $102 and $7.3 here and in the bullets below).** Worst case no net removal; central about $232 per net tonne (range 140-340); $13-17 on favorable inputs at the 0.1-0.4 Mt a year the route could reach ([leachate rebuild](../../replication/leachate/README.md)). The $7.3 used a fee tier for 1 Mt a year.
- **Why.** Alkalinity, not calcium, limits uptake. The central drop of 4 mmol/L here is more than either measured Consett sample could supply (2.6 and 3.3). Central uptake is 5 kg/m2 a year, not 8, and 34 matches only one highest single reading. This note's wetting cost and baseline were the better supported ones.
- **What stands.** No water strength brings it to $5. A column pass at 20 mmol/L is necessary but not sufficient; the rebuild adds a hydroxide criterion.
- **Crust breaking.** It uses a farm rate of $46.5 per hectare. At $185-230 for a low-ground-pressure dozer ([tailings](../../evidence/tailings/README.md)), the best corner with Puro's fee goes from $7.3 to $7.7-7.9 and the central case from $102 to $105-107 (scratch copy of `leachate.py`) [D].
- **Tilling comparison.** "About $10/t with no water system" becomes about $14-15 at dozer rates, or $18-20 with a published fee at 100 kt/y ([minerals](../README.md)) [D]. The [in-place note](../../inplace/README.md) puts tilled steel slag far higher, at about $24 best and $220 central after reconciliation. Tilling is therefore no longer shown to be cheaper than this scheme.
