# Can air capture run on less than $1 of operations per tonne?

31 December 2026. AI calculation from published figures, some of them designs or models. No vendor quote or expert review.

**Yes on paper, but only for a plant that costs about as little to build as it is allowed to, and is run like an idle solar field.** At the lowest documented all-in operating rate (utility solar, 1.41% of capital a year), $1 per tonne allows at most **$64 of capital per (t CO₂/yr)**. That rate fits only a static, dry, passive structure. A plant that holds or pumps liquid is better matched by about 2–3%, which allows **$30–45** [D from A]. On the narrowest solar figure (0.8%, which appears to leave out insurance, property tax and administration) it allows $112 [D]. No air-capture plant has demonstrated anything near the required combination.

Tags: [S] read in an opened source, [D] derived in [`ops.py`](ops.py), [A] assumed, [U] search summary only. Money is 2025 USD using rough inflation factors [A] unless a year is given. Per-tonne figures are per **captured** tonne; per net tonne they are higher. Capital and staff costs assume 90% utilization [A]. Data: [`analogs.csv`](analogs.csv), [`ledger.csv`](ledger.csv), [`sources.csv`](sources.csv). Run `python3 -B ops.py`.

## Share of capital per year

| Operation | O&M, % of capital a year | What is included | Tag |
|---|---:|---|---|
| Utility solar, US fleet 2011–2022 ([NREL ATB](https://atb.nlr.gov/electricity/2024/utility-scale_pv)) | 0.8 | Historical O&M to capital ratio | S |
| Utility solar, 2023: system only | 0.92 | $14.4 of $22 per kWac-year | D |
| Utility solar, 2023: all-in | 1.41 | plus property $5.4 and administration $2.4; capital $1,560/kWac | D |
| Pumped storage, 1 GW ([PNNL](https://www.pnnl.gov/sites/default/files/media/file/PSH_Methodology_0.pdf), Table 10) | 0.7 | $17.8 on $2,565/kW: labor, parts, refurbishment; no tax or insurance line. The report itself prints 1.4% | D |
| Pipelines / dams / pump stations ([Texas planning defaults](https://www.twdb.texas.gov/publications/reports/contracted_reports/doc/1800012227_UCM2018_User_Guide.pdf)) | 1.0 / 1.5 / 2.5 | Labor, materials, repair; excludes pumping power | S |
| Drip irrigation, 40 ha ([Victoria budget](https://www.gbcma.vic.gov.au/downloads/Farm_Water_Program/2019%20-%20Comparison%20of%20irrigation%20system%20costs.pdf)) | 1.4 | Repair and labor; power adds 1.4; whole system replaced after 15 years | D |
| Large hydropower ([IRENA](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2012/RE_Technologies_Cost_Analysis-HYDROPOWER.pdf)) | 2–2.5 | Industry norm | S |
| Florida treatment marsh, measured (below) | 8.9 | O&M on capital excluding land | D |
| Onshore wind ([NREL ATB](https://atb.nlr.gov/electricity/2024/land-based_wind)) | 3.2 | All-in $44/kW-year on $1,370/kW | D |
| Keith 2018 solvent plant, design D ([Table 2](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf)) | 3.4 | $23/t non-energy O&M on $609; mostly labor, plus water and make-up chemicals | D |
| [NETL sorbent air capture, 0.1 Mt/yr, **purchased power** (Case 0B-EB)](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf), Exhibits 6-9, 6-10 | 7.2 | Labor, administration, maintenance material, and property tax plus insurance at 2% of plant cost; excludes consumables. On total overnight cost ($174.7M), the closer match to solar's base, 5.8 | D |
| Same study, gas-turbine plant that also captures its flue gas (Case 0B), Exhibits 5-13, 5-14. Not for comparisons | 5.3 | Same items; 4.3 on total overnight cost ($452M) | D |

In the purchased-power case (0B-EB), fixed costs plus maintenance material come to $101/t; property tax and insurance alone are $28/t [D from S]. In the gas-turbine case (0B) the same figures are $196/t and $74/t. Both staff 8 people per shift [S].

**Trend.** Fleet solar O&M fell 59% from 2011 to 2021 while capital fell 75% (ATB citing Berkeley Lab [S]), so the ratio rose.

## Cost per hectare

| Operation | $/ha-year | Note |
|---|---:|---|
| Irrigation maintenance, South and Southeast Asia and Mexico | 3–57 | [FAO](https://www.fao.org/docrep/pdf/005/x2089e/x2089e00.pdf): $1.4–26 around 1993, maintenance only. FAO presents low spending as a cause of failure, so this is not a floor |
| Irrigation canals, Idaho, 17 projects, measured | 101 | [Univ. of Idaho](https://objects.lib.uidaho.edu/iwdl/iwdl-allen_1979.pdf): mean $7.70/acre (1977), all O&M; $164 with power and reservoirs. Price update ×5.3 [A] |
| Solar salt ponds, Mardie design | 390 | [BCI feasibility study](https://clients3.weblink.com.au/pdf/BCI/02250069.pdf): A$4.6M/yr over about 100 km² |
| Florida treatment marsh, 276 ha, measured | 2,300 | [Dunne et al.](https://www.sfwmd.gov/sites/default/files/documents/Dunne%20et%20al%20P%20removal%20performance%20and%20cost%20EcolEng%2079%202015%20%282%29.pdf): $1,648 (2012), with pumping and alum; recent staff cost $83,000 a year |
| Mardie whole works, before port | 4,500 | A$53.1M/yr, includes the wash plant |
| Utility solar, all-in | 10,500–16,100 | $22/kWac at [0.45–0.69 MWac/ha](https://www.energy.gov/sites/default/files/2022-01/lbnl_ieee-land-requirements-for-utility-scale-pv.pdf) [D] |

What this means per tonne depends on uptake per hectare, which is unmeasured [A]:

| Uptake, t CO₂/ha/yr | Idaho canal rate | Salt-pond rate | Marsh rate | Solar-farm rate |
|---:|---:|---:|---:|---:|
| 10 | $10 | $39 | $231 | $1,050–1,610 |
| 30 | $3.4 | $13 | $77 | $350–540 |
| 100 | $1.0 | $3.9 | $23 | $105–161 |
| 1,000 | $0.10 | $0.39 | $2.3 | $10–16 |

**Field passes.** One field-cultivator pass is $45/ha ([Wisconsin 2025 custom rates](https://farms.extension.wisc.edu/files/2025/04/2025-Wisconsin-Spring-PLanting-Custom-Rates.pdf): $18.35/acre [S]). At 100 t/ha, monthly passes cost $5.4/t and weekly passes $24/t. At 1,000 t/ha, monthly passes cost $0.54/t [D].

## Cost per tonne of material handled

| Operation | $/t handled | Basis |
|---|---:|---|
| Tailings operations, 225,000 t/day, Chile | 0.06–0.31 | [Golder studies](https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf), wet slurry, operating cost only, undated dollars [D from S] |
| Heap leach: conveyor stacking and leach system, with leach labor | 0.55 | [Gabbs design](https://minedocs.com/28/Gabbs-PEA-05172024.pdf), Tables 21-10 and 21-11, 9 Mt/yr [D from S]. No mining or crushing. Probably low: the unit costs appear averaged over milled tonnes too |
| Same items, Reward design, 1.8 Mt/yr | 1.18 | Tables 21-15 and 21-16 [D from S] |
| Solar salt ponds only | 0.88 per t salt | Mardie [D] |
| Solar salt whole works | 10 per t salt | Mardie [D] |
| Heap leach plus mill, process and administration | 12.5 (2024) | Gabbs life-of-mine average, including reagents, crushing and milling [S] |

A route that moves 10 t of solid per tonne of CO₂ therefore spends about **$5.5–12/t** on the heap basis [D]. Only wet slurry at about 80 Mt/yr gets lower ($0.6–3.1). Sub-$1 routes cannot stack solids in bulk.

## Staff

| Site | Staff | Basis |
|---|---:|---|
| Mardie salt, 4.4 Mt/yr | 190 (53 ha per person) | design [S]; salt harvesting is contracted, and I could not tell if contractors are counted |
| Gabbs heap leach, 9 Mt/yr | 118 process and administration | design, sum of rows [D]; the table prints 152, but its payroll matches 118 |
| Reward heap leach, 1.8 Mt/yr | 50–54 process | [feasibility study](https://sedar-filings-primary.thecse.com/00047750/2409301510336373.pdf) [S] |
| Solar farm, 250 MW | 4 technicians | one company interview [U] |

Wages [D]: $121,000 loaded at a US mine (Gabbs; Reward gives $128,000); $164,000 on NETL's rate with burden and overhead. A low-wage country case is $25,000 [A]. One post filled around the clock takes 4.7 people [D].

| Crew at $121,000 | 100 kt/yr site | 1 Mt/yr site |
|---|---:|---:|
| 1 person | $1.35/t | $0.13/t |
| 5 (one post around the clock) | $6.7/t | $0.67/t |
| 10 (two posts) | $13.5/t | $1.35/t |
| 40 (NETL-like shifts) | $54/t | $5.4/t |

Site sizes are nameplate. A **100 kt/yr site cannot afford even one full-time person** (0.7) if labor alone used the whole dollar (3.6 people at $25,000). It has to be one of many unattended sites served by a shared crew. A 1 Mt/yr site can afford about 7 people with nothing left for materials. At 1,000 t/ha that is about 120 ha per worker, more than twice as lean as Mardie. At 100 t/ha it is about 1,200 ha per worker, for which I found no documented example.

## The floor, by capital intensity

O&M plus overhead, $ per captured tonne [D]:

| Capital per (t/yr) | 0.8% (narrow) | 1.41% (solar all-in) | 2–3% (moving fluid) | 7.2% (NETL chemical, 0B-EB) | Rate needed for $1 |
|---:|---:|---:|---:|---:|---:|
| $40 | 0.36 | 0.63 | 0.89–1.33 | 3.2 | 2.25% |
| $200 | 1.78 | 3.13 | 4.4–6.7 | 16 | 0.45% |
| $600 | 5.3 | 9.4 | 13–20 | 48 | 0.15% |

The 2–3% case adds solar's property and administration share (0.5%) to the Texas dam and pump-station rates [A]. It excludes power and consumables.

I found no all-in analog below 1.41%. Pipelines (1.0%) and pumped storage (0.7%) are lower but omit tax and insurance, so they compare with solar's 0.8–0.9%. None of these rates is demonstrated for a plant that captures gas. Transferring a percentage between unlike plants is the weakest step [A].

Plant size barely changes the percentage columns but does change the fixed items. Mardie's site administration, insurance, security and environmental monitoring line is about $9M a year [D from S]: $10/t if a 1 Mt/yr plant carried the same, $104/t at 100 kt/yr. That is a large remote export operation: a warning, not an estimate.

## What a sub-$1 plant looks like

- Capital at or below about $60 per (t/yr) if static and dry, or $30–45 if it moves liquid.
- No continuously running fans, pumps or vacuum gear. The one rotating-machinery analog here, wind, runs at 3.2%.
- No consumables, bulk solids handling or routine replacement; NETL's maintenance material alone is $16/t in the purchased-power case (0B-EB; $42/t in the gas-turbine case 0B).
- Unattended: under about 7 people per Mt/yr at US pay, including contractors.
- If land-based, about 400 t CO₂ per hectare per year at the salt-pond rate, or 100 at the canal rate; otherwise almost no field visits.

This is closer to a solar farm than to a process plant. A budget of $1.5–3/t is easier and may still fit $5 if capture and storage are very cheap.

## Gaps

- **Not found or not opened:** cooling-tower fill life and maintenance (vendor page 403; a 3–5% of cost figure seen only in a search summary [U]); greenhouse repair and film replacement per m²; lagoon staffing hours; large evaporative-cooling and municipal water O&M. Greenhouse searches gave no usable figure. Berkeley Lab pages returned 403, so solar figures come from ATB, whose text does not itemize insurance.
- **Water per m³:** the marsh works out to about $0.008/m³ (83 million m³ a year) and Idaho canals to $0.005/m³ diverted [D]; a wetland range of $0.026–0.08 is [U].
- Salt, heap and air-capture figures are designs or models, not audited operating accounts. Remote-site premiums, decommissioning and MRV are excluded.
- Insurance and property tax vary by country. At NETL's 2% of plant cost (which excludes owner's costs) they alone cost $0.89, $4.4 and $13 per tonne at $40, $200 and $600 [D].

## Independent check (31 Dec 2026, second AI session)

**Checked.** Script rerun, core arithmetic redone separately, all 12 original sources reopened.

**Held.** Solar $22 (14.4 + 5.4 + 2.4) on $1,560/kWac overnight, so 1.41% and $64; the 0.8% history; wind; Keith's $23 and $609, where $23 is per tonne (it reproduces the paper's levelized cost); NETL's fixed costs and staffing; the 2% tax and insurance rate, confirmed against plant cost in Exhibit 5-13; salt, marsh and field-pass source figures.

**Corrected.**

- Gabbs staff 152 → 118 and pay $94,000 → $121,000. The payroll covers 118 people. One post: $5.2 → $6.7/t at 100 kt/yr, $0.52 → $0.67 at 1 Mt/yr. Affordable crew at 1 Mt/yr: 10 → 7.
- Per-hectare, field-pass and per-tonne-handled costs had been divided by 90% utilization although they already use actual tonnes. Salt ponds at 100 t/ha: $4.3 → $3.9; marsh $26 → $23; solar $117–179 → $105–161.
- Solids at 10 t per t CO₂: "at least $6" → $5.5–12, with a slurry exception.
- Marsh water cost $0.012 → $0.008/m³. The old figure paired nine-year costs with 2012's low flow.
- Gabbs $12.5/t relabeled: it includes milling.

**Transfer.** The all-in floor stays at 1.41%, but only for static, dry structures. The 2–3% moving-fluid case is new and is a construction, not an observation. The lowest full O&M cost per hectare found falls from $390 to about $100.

**Not checked.** What insurance ATB's solar figure contains; inflation factors; whether Mardie's 190 staff include contractors; the [U] rows. No audited accounts were found for any site.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged except for the NETL case fix (last bullet).

- **Settled figures.** The percentage rates here stand. Reconciled dollar lines, central / best per net tonne: calcium loop $39 / 34 for labor, upkeep, sorbent, water and land, plus $25 / 5 for property tax and insurance ([calcium loop](../../replication/reconcile_machine/README.md)); amine $64 / 18 for labor, upkeep, tax and insurance ([amine](../../replication/reconcile_amine/README.md)). They replace the stack lines of $26-39 and the dollar-year restatement.
- **Field passes.** The $45 per hectare is a farm rate on firm soil. On soft tailings a low-ground-pressure dozer costs about $185-230, with width and speed assumed ([tailings](../../evidence/tailings/README.md)). At 100 t/ha, monthly passes then cost $22-28 per tonne, not $5.4, and weekly passes $96-120, not $24. At 1,000 t/ha monthly passes cost $2.2-2.8, not $0.54 [D]. The staffing and capital results are unaffected.
- **NETL case (fixed in this note).** The NETL figures first came from Case 0B (gas turbine with flue-gas capture, Exhibits 5-13 and 5-14, total overnight cost $452M). Comparisons now use the purchased-power Case 0B-EB (Exhibits 6-9 and 6-10, $174.7M): O&M $196 → $101/t, property tax and insurance $74 → $28/t, maintenance material $42 → $16/t; rate 5.3 → 7.2% of plant cost and 4.3 → 5.8% of overnight cost; staff unchanged at 8 per shift. `ops.py`, the CSVs, table and text above are updated. The conclusion is unaffected: the lowest all-in ratio is still 1.41% (utility solar), plants holding or pumping liquid still take 2-3%, and the NETL chemical plant sits further above both.
