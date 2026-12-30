# Recirculated leachate: blind rebuild

**Blind rebuild by a second AI session, then checked and corrected by another. Desk work only: no sample, no test, no expert review.** [`frozen.csv`](frozen.csv) was written before the [study](../../minerals/leachate/README.md) was opened; the reconciled column came afterwards and leans on it. Tags: [S] read in an opened source, [D] derived in the script, [A] assumed.

**Verdict: no case reaches $5 per net tonne, at any water strength.** After the check: central about **$230** (range $140-340), best on paper **$13-17**, worst case no net removal [D]. 2025 US dollars, capital at 7.5 % a year, storage class A (calcite).

## Comparison

| Quantity [D] | Blind (frozen) | Study | Rebuild, reconciled | Checker |
|---|---:|---:|---:|---:|
| Central, $/net t | 6,678 | 102 | 270 | 232 |
| Best, $/net t | 65 | 7.3 (1 Mt/y fee) | 15 at 50,000 t/y; 7.7 at 1 Mt/y | 17 at 0.1 Mt/y; 13 at 0.4 |
| Worst | no net removal | no net removal | not run | no net removal |
| Central net factor | 0.21 | 0.88 | 0.73 | 0.77 |
| Central water, m3 per gross t | 9,500 | 5,700 | 9,500 | 9,500 |
| Best water, m3 per gross t | 1,500 | 1,500 | 1,500 | 1,500 |
| Water strength needed for $5 | none within saturation | not reached | not reached | not reached |

Details: [`check.csv`](check.csv) (checker's lines), [`comparison.csv`](comparison.csv), [`results.csv`](results.csv) (blind), [`ledger.csv`](ledger.csv), [`inputs.csv`](inputs.csv).

## Why the blind central was 65 times the study's

Gross cost was 15 times higher and the net factor 4.3 times lower [D].

- **Capital: the study is better supported.** The rebuild put a lined channel at $20/m2 and pumps with pipes at about $20,000 per kilowatt [D], neither sourced. With their upkeep, these were 70 % of gross cost. The study wets the heap's own surface at a read irrigation price ($0.92/m2, converted) plus an assumed drain.
- **Baseline: the study is better supported.** The rebuild removed 40 % of uptake. An area rate (2 t/ha/y [A]) is closer to observed natural flows.
- **Water strength and uptake: the rebuild is better supported** (below).

## Chemistry: alkalinity, not calcium, is the limit

Each tonne of CO2 stored as calcite needs a matching amount of hydroxide or carbonate alkalinity. Calcium balanced by sulfate or chloride takes up nothing.

| Water | Calcium, mmol/L | Calcite its alkalinity allows, mmol/L |
|---|---:|---:|
| Howden Burn, Consett, two samples [S, [Bastianini 2019](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2019.00236/pdf), Table 1] | 4.0 and 6.0 | **2.6 and 3.3** |
| Consett generally [S, [Mayes 2018](https://eprints.whiterose.ac.uk/132184/1/Mayesetal%202018%20EST%20-%20Atmospheric%20CO2%20sequestration%20in%20iron%20and%20steel%20slag%20%281%29.pdf)] | about 1-5 | not given |
| Lake Calumet slag groundwater, pH 12.5 and 12.2 [S, [Roadcap 2005](https://www.csu.edu/cerc/documents/GeochemistryofExtremelyAlkalinepH12GroundWaterinSlagFilledAquifers2005.pdf), Table 2] | 27 and 18 | 27 and 16 |
| Slag in water, 50 days: air excluded; aerated [S, [Hobson 2017](https://etheses.whiterose.ac.uk/id/eprint/20280/1/Hobson_AJ_SEE_PhD_2017.pdf)] | 3.4; 0.25 after a week | not derived |
| Ultramafic mine-waste columns [S, [Kandji 2015](https://www.imwa.info/docs/imwa_2015/IMWA2015_Hadji_Babacar_Kandji_069.pdf)] | magnesium water | 2-3 |

In the Howden samples most alkalinity was already carbonate; the hydroxide left could absorb only 0.6-0.8 mmol/L more CO2 [D].

**Ruling on the drop per pass.** Central 2.4 mmol/L [A, inside the measured limit]. The study's 4 (5 to 1) exceeds what either Howden sample could supply. Favourable 15 (20 to 5): real as still groundwater at Calumet, never shown in water pumped round.

| Drop, mmol/L | Water, m3/t [D] | Energy at 13 m head, 70 % efficiency, kWh/t [D] |
|---:|---:|---:|
| 1.4 (study's lower median, as if all usable) | 16,200 | 820 |
| 2.4 | 9,500 | 480 |
| 3.7 (upper median, same) | 6,100 | 310 |
| 15 | 1,500 | 77 |
| 20 (column pass level, fully used) | 1,140 | 57 |
| 21 (saturation, fully used) | 1,080 | 55 |

## Uptake per square metre

From air, kg CO2/m2/y [D from S]:

- Howden cascade 19 (median rate) or 8.7 (the same paper's annual mass over its area); Dene Burn 3.2 or 2.1; Hownsgill wetland 0.6.
- Hobson's cited range for Howden gives 4.5-15; the highest single Howden reading gives 33.

These are calcite deposition rates, not air-side measurements. The water arrives already holding carbonate, so they may overstate uptake there.

**Ruling:** central 5 (range 3-8) [judgment], favourable 19. The study's 8 is the high end; its 34 matches only the highest single reading and is not a sustained rate.

## Costs, dollars per gross tonne (checker) [D]

| Line | Central | Favourable |
|---|---:|---:|
| Power ($0.08 / $0.03 per kWh [A]) | 38 | 0.9 |
| Pumps ($1,200 / $1,000 per kW [A]) | 12 | 0.5 |
| Spreading ($0.92 / $0.30 per m2) and drain ($1.00 / $0.20 [A]), with upkeep | 60 | 3.0 |
| Site staff, labor, crust breaking | 33 | 3.3 |
| Overhead | 21 | 0.8 |
| Monitoring and registry fee at 0.1 Mt/y ([after-capture note](../ancillary/README.md)) | 14.4 | 8.5 |
| **Gross** | **179** | **17.0** |
| Net factor (baseline, power, materials) | 0.77 | 0.99 |
| **Per net tonne** | **232** | **17.3** |

The $0.92 is A$7,500/ha converted [S, [GBCMA](https://www.gbcma.vic.gov.au/downloads/Farm_Water_Program/2019%20-%20Comparison%20of%20irrigation%20system%20costs.pdf)]. The favourable $0.30 is below the adopted prices read there; the gravity-channel price ($0.74) gives $20.

**Central sensitivity:** uptake 8 gives $177; adding the study's drop of 4 gives $136; Dene's 3.2 gives $319; a drop of 1.4 gives $338. So "$100-300" should read **$140-340**.

## The favourable case

- $11 used a wrong fee tier (EUR 3.50; [Puro](https://puro.earth/fees) lists 6.33 at 50,000 t [S]). Corrected, it is $14.6; the 1 Mt/y version is $7.7, not $7.5. Both omit labor and crust breaking.
- The study puts the reach at 0.1-0.4 Mt/y, so a 1 Mt/y fee does not apply. At that scale the checker's figure is **$17 to $13**. With the study's uptake of 34 it is $14 to $9.6.
- **Still assumed, with no field record:** lime-strength water kept up under fast recirculation; the fastest stream's median uptake held over whole heaps for years; no clogging; equipment below read prices; free land; no liner, make-up water or discharge treatment.

**For $5:** unlimited alkalinity still leaves $16 at 0.1 Mt/y and $9 at 1 Mt/y [D]. Stronger water alone cannot do it.

## What the column test shows

A pass at 20 mmol/L shows that one waste can re-supply strong water for eight weeks. It does not show uptake from air, supply over years, an unclogged surface, or cost. **Add a hydroxide criterion:** at least 40 milliequivalents per litre at the outlet, since calcium alone can mislead. A fail at 10 (drop 5) puts even the favourable case at $20.

## Do the study's statements hold?

1. **Central about $102, because the water is weak:** reason holds; number too low, since it spends more alkalinity than measured. About $230.
2. **$7.3 with every input favourable:** arithmetic holds; not reachable at the route's own scale. $13-17.
3. **Not $5:** holds, more strongly.
4. **Column at 20 mmol/L, stop below 10:** necessary, not sufficient.
5. **Pad pass of 30 kg/m2/y:** above every sustained rate read; expect a fail.

**Sentence for the summary:** Recirculated leachate costs about $230 per net tonne centrally ($140-340) and $13-17 with favourable inputs at the 0.1-0.4 Mt/y it could reach; no water strength brings it to $5, and strong water sustained under recirculation has never been shown.

## Limits

- Most unit costs are assumptions. Field chemistry comes from very few sites, and the Howden limit from two samples.
- The Consett medians (1.4 and 3.7) are the study's reading of a paper this folder could not open; Hobson cites the same paper for the 3.7 (149 mg/L).
- Refused or failed pages are in [`sources.csv`](sources.csv).

Run `python3 -B replication.py`. It rewrites every CSV except `frozen.csv` and `sources.csv`.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review.

- **Confirmed:** all CSVs reproduced byte for byte before edits; `results.csv` matches `frozen.csv` and is unchanged; the ledger has the 15 standard columns and no row at or below $5.
- **Corrected (old to new):** reconciled best 11.0 to 14.6 and 7.5 to 7.7, central 269 to 270 (fee tiers); "41 mmol/L for $10" to not reachable; range $100-300 to $140-340; "no measurement supports 30" to "one highest single reading does". The script's frozen fee function also has wrong tiers; it affects only blind rows and is left as frozen.
- **Added:** the alkalinity limit, checker cases, `check.csv`, three ledger rows.
- **Not checked:** the Pullin, Harpur Hill and tailings-field sources beyond the rebuild's reading; discharge law; real quotes.
