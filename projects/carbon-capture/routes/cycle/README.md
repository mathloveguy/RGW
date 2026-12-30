# Free energy does not make a cyclic air-capture plant cheap

31 December 2026. AI calculation from published inputs. No measurement, vendor quote or expert review.

**No variant passes $5 per net tonne.** With every joule taken from wind, sun and dry air at no purchase price, the hardware and sorbent still cost too much. All figures use a 7.5% yearly capital charge.

| Variant | $/net t | What it assumes |
|---|---:|---|
| A. Compressed, stored underground, documented values | 135 | Published prices, but a granted 5-year sorbent life |
| A. Same, favorable value on every line | 20 | Several values nobody has demonstrated |
| B. 1 bar, dissolved into basalt, documented values | 121 | Carbfix-type injection |
| B. 1 bar, into existing mine tailings, favorable | 10.4 | Storage at $1.63/t is assumed |
| B′. Dilute moist CO₂ straight into tailings, no vacuum, favorable | 7.0 | Uptake by the tailings is unproven; moving and sealing gear not costed |
| B′. Same design, documented values where they exist | 82 | 5-year resin life granted; 395 at NETL's half-year life |
| C. Physics only, no storage | 0.43 gross | Bare fabric, water and land. Not a design |

"Favorable" means the lowest value I could find or defend. It is not a proven lower bound, and it omits some lines, including capture-side monitoring. Row C shows that **physics does not forbid $5. Equipment, sorbent life and storage do.**

Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] seen only in a search snippet. Dollar years are mixed (2011–2024) and not escalated. Escalation would raise the totals.

[Script](cycle.py) · [Line items](items.csv) · [Gaps](gaps.csv) · [Levers](levers.csv) · [Swaps](swap.csv) · [Sources](sources.csv)

## Lines that exceed $5 on their own

| Line | $/t | Basis |
|---|---:|---|
| Air contactor as designed by Carbon Engineering, mature plant | 17.3 | [D] from [Keith 2018, Table 3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf). Direct cost alone is 11.3 |
| Hydroxide film on a 10-acre algae pond at $32k/acre | 21 | [S] [NREL](https://www.energy.gov/sites/prod/files/2017/05/f34/algae_davis_131200.pdf), [D] |
| Sorbent at $15/kg, 1.2 mol/kg, half-year life | 238 | [D] from [NETL 2022](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf) values |
| Solar heat for an amine (4.3 GJ/t), European flat plates | 67 | [D] from [IEA SHC Task 68](https://iea-shc.org/Data/Sites/1/publications/IEA-SHC-Task68--Report-RC3.pdf) cost and 600 kWh/m²/yr |
| Compressor run only on solar hours, full project cost | 5.3 | [D] from Keith Table 3 |
| Geologic storage, NETL's low-cost case | 5.64 | [S] [NETL 2024, Exhibit 3-5](https://netl.doe.gov/projects/files/QualityGuidelinesforEnergySystemStudiesCarbonDioxideTransportandStorageCostsinNETLStudies_073124.pdf). Transport plus storage is about $10 |

The last line matters most. **Any route that ends in an ordinary saline reservoir fails before capture begins,** on this source. A sibling study owns that ledger, so treat it as a placeholder here.

## 1. Contactor: the film sets the rate, not the wind

- At 420 ppm and 25 °C, 23.8 t of CO₂ a year crosses each m² per m/s of wind [D]. At 3 m/s that is 71.5 t, confirming the coordinator's 70.
- Drag and CO₂ uptake follow similar transport laws ([Lackner 2009](https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf), section 3 [S]). Combining that with a porous plate in open flow gives a ceiling. Wind can deliver at most 36% of the CO₂ in the upstream area with laminar plates, or 44% under the ideal Reynolds analogy [D].
- Site: Lake Turkana, Kenya. Mean wind is [11 m/s at mast height, with under 300 mm of rain a year](https://www.eib.org/attachments/registers/53222536.pdf) [S]. I assume a Rayleigh distribution and a 1/7 power law, giving 7.7 m/s at 5 m [A]. The air-side ceiling is then 67 t/yr per m² of frontal area.
- Frontal area is therefore cheap. Surface area is the constraint. A KOH film at 1.3 mm/s [S, Keith] takes up **31 kg/yr per m²** in fresh air [D], confirming the coordinator's 0.03 t. Lackner reports 10–100 µmol/m²/s for practical sorbents [S], or 14–139 kg/yr.
- Thin beds suit wind. At 0.5 m depth, cooling-tower fill still gives 30 kg per m² of film. At Keith's 7 m depth, wind alone gives 8 [D].

**Cost law:** $/t = capital charge × installed $/m² ÷ (t/m²/yr × uptime), with 90% uptime. For $5/t, the KOH film allows $2.79, $1.86 or $1.12 per m² of surface at 5, 7.5 or 12.5%.

| Structure, per m² of exposed surface | $/m² | $/t at 7.5% |
|---|---:|---:|
| Row-cover fabric, material only ([Kentucky](https://ccd.uky.edu/sites/default/files/2024-11/ccd-fs-13_lowtunneleconomics.pdf)) | 0.12 | 0.33 |
| Geotextile, [2025 county bids](https://steubencountyny.gov/Archive.aspx?ADID=2459) | 0.34 | 0.92 |
| Greenhouse film, 4 mil, material only (Kentucky) | 0.51 | 1.36 |
| Cooling-tower fill, material only (Keith, under $250/m³) | 1.19 | 3.20 |
| Algae pond, minimally lined, installed | 7.91 | 21.3 |
| US heap-leach pad, installed ([2014 survey, 3 projects](https://911metallurgist.com/wp-content/uploads/2016/06/Leach-Pad-Cost-Benchmarking-for-Heap-Leach-Solutions.pdf)) | 28.9 | 77.7 |

These rows charge capital over the plant life and ignore early replacement of fabric and film. Material is affordable. Installation is not: Keith's installed contactor costs 2.6 times its fill. I found shade-net prices only in snippets and did not use them.

## 2. Sorbent: life in cycles decides

Inventory in kg per (t/yr) is 1 ÷ (capacity × cycles per year). Highest price in $/kg that keeps sorbent alone at $5/t:

| Capacity, cycles | 0.5 y | 2 y | 5 y | 10 y |
|---|---:|---:|---:|---:|
| 0.25 mol/kg, 24/day | 0.22 | 0.80 | 1.85 | 3.26 |
| 1.2 mol/kg, 8/day | 0.35 | 1.28 | 2.96 | 5.22 |
| 3 mol/kg, 24/day | 2.60 | 9.61 | 22.2 | 39.1 |

[NETL 2022](https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf) lists literature prices of $15–100/kg and assumes a half-year life [S]. **Its own base case, however, assumes $0.20/kg** ($4/ft³, a Black & Veatch generic figure for mature commercial sorbent) and tests higher prices as sensitivities [S]. No price here is a quote for an air-capture sorbent. A 2024 NETL poster uses [about $10/kg](https://netl.doe.gov/sites/default/files/netl-file/24CM/24CM_Posters_KPatel.pdf) [S]. At $10/kg and 1.2 mol/kg, $5/t needs about 37,900 cycles. NETL's assumptions give about 1,200.

Commodity alkalis are cheap enough only if almost nothing is lost. Quicklime at [$260/t](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lime.pdf) allows 1.5% makeup per cycle, and soda ash at [$150/t](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-soda-ash.pdf) allows 1.4%.

## 3. Regeneration

- **Solar heat.** At an assumed 1,000 kWh/m²/yr, an amine needs collectors installed for $56/m² to stay at $5/t. European systems cost about $450, for 40–80 °C district heat; yields at amine temperature would be lower [A]. A [2015 polymer design](https://solarthermalworld.org/news/germany-polymer-collector-design-eur-25-production/) claimed €24/m² to manufacture, uninstalled. Calcination has a similar energy need but far higher temperature, which these collectors cannot supply.
- **Solar power.** Reversible separation (118 kWh/t, from the [earlier boundary study](../../airlab/boundary/README.md)) costs $2.82/t with India's [$525/kW](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf) [S], and $6.81/t with the US [$1.2/W](https://emp.lbl.gov/sites/default/files/2025-10/Utility%20Scale%20Solar%202025%20Edition%20Slides.pdf) [S]. At 50% efficiency both exceed $5.
- **Dry air.** At 30% relative humidity the reversible minimum is 2.6 t of water per tonne for a 1 bar product, or 1.6 t for a 5 kPa product [D]. That is $0.26 at $0.10/m³. A [vacuum moisture-swing preprint](https://arxiv.org/pdf/2606.26438) reports 1.4–3.5 t. **Humidity is the only driver here whose cost is clearly small.** Its product is dilute, about 5–10 kPa in Lackner's design, so vacuum equipment follows. NETL quotes a National Academies model at $2.6–8.5/t for that.

## 4. Product handling

Compression to 15 MPa takes 132 kWh/t in Keith. Solar supply for it costs $3.1–7.6/t. "Free" solar also idles the compressor 77% of the time, raising its cost from $1.33 to $5.26/t.

Dissolving CO₂ at 1 bar and 25 °C takes 668 t of water per tonne. At 25 bar it takes 27 t by ideal Henry's law (real-gas effects add somewhat), matching the [27 t reported for Carbfix](https://publications.ieaghg.org/technicalreports/2017-TR2%20Review%20of%20CO2%20Storage%20in%20Basalts.pdf) [S]. That review gives a break-even of €9.3/t at maximum scale, €22.5 at full site scale and €344 for the pilot.

## 5. Labor, maintenance and land

- US solar farms spend 0.7% of capital a year on narrow O&M and 2.1% on all operating costs [D from LBNL]. I use 1.2% and 3.1% including insurance and overhead [A].
- The Mardie solar salt project is a useful warning. It uses free sun and free seawater on natural mudflats at 5 Mt/yr. Its [2021 study](https://clients3.weblink.com.au/pdf/BCI/02365378.pdf) still estimates US$9.8/t at the works gate **before construction capital**, with US$5.1 of that in ponds and crystallisers.
- Land is negligible: about $0.11/t if the atmosphere resupplies CO₂ at 1 cm/s [A].

## What must be true for $5

One possible split of the budget. Required values depend on it [A].

| Parameter | Required | Best documented | Gap |
|---|---:|---:|---:|
| Contactor, installed $/m² of surface | 0.17 | 3.10 | 19× |
| Sorbent price at 5-year life, $/kg | 0.32 | 10 | 31× |
| Concentration step, $/t | 0.80 | 2.8 (model) | 3.5× |
| Storage and monitoring, $/t | 1.30 | 5.64 | 4.3× |
| O&M and overhead, $/t | 0.80 | 23 (Keith) | 29× |
| Total capital, $ per t/yr | 40 | 609 (Keith) | 15× |
| Compression to 15 MPa | none | $8.4/t | avoid it |

## Which levers matter

Starting from the documented $135, replacing one line with its favorable value saves:

1. **Sorbent price and life: $45.** From $10/kg to a granted $1/kg at a faster cycle.
2. **Contactor: $21.** Bid-price fabric in place of installed tower packing.
3. **O&M and overhead: $17.**
4. **Vacuum power: $17,** and vacuum equipment $9.
5. **Compression power: $7,** storage $5, water $4, compressor $3.

Cutting the capital charge from 7.5% to 5% saves $17. No single lever comes near $5.

The order changes once costs are low. For favorable B′, sorbent, contactor and storage each account for about a quarter to a third, and halving any one leaves $5.9–6.2. Halving **both** sorbent and contactor still gives $5.1. With resin at $2.5/kg instead of $1/kg, B′ costs $10.3.

## What B and B′ assume

| Input in favorable B′ | Assumed value | With a documented value |
|---|---|---|
| Resin price, life, rate | $1/kg, 5 y, about 5,000 short cycles a year [A] | $10/kg raises sorbent from $2.1 to $37.5; a half-year life too, about $320 |
| Contactor | $0.17/m²: fabric bid price, material only [A] | Keith's installed fill, $3.10/m²: $14.9 instead of $1.6 |
| O&M | 1.2% of capital [A] | 3.1% on the documented capital: $11.4 instead of $0.35 |
| Water | 2.6 t at $0.10/m³ [D/A] | 3.5 t at $1/m³: $3.5 |
| Storage | $1.63: 10 t tailings per t CO₂, one film cover, $1 monitoring [A] | None exists. 100 kg CO₂ per tonne of tailings is unverified |
| Gas delivery (added by the check) | 10% CO₂, 5 kPa pressure drop: $0.31 [A] | 5%, 10 kPa: $3.0; 1%, 30 kPa would need 772 kWh/t |
| Net factor, uptime | 0.98, 90% [A] | 0.90 assumed in the documented row |

Still unpriced, all of which would raise B′:

- **Moving and sealing the resin.** [Lackner 2009](https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf) moves filters by conveyor into evacuated chambers about hourly [S]. B′ has a film bag and $5 of ducts. Each $10 per (t/yr) of handling hardware adds $0.87/t [D].
- **Gas purity.** His 5–10 kPa target relies on removing the air first. Without vacuum, expect a more dilute gas [A] and more blower energy.
- Water treatment, controls, capture-side monitoring, and film replacement (about $0.38/t at a 3-year life).

B (1 bar into tailings) shares the resin, contactor and storage assumptions and adds NETL's low vacuum figure. I found no field demonstration of injecting process CO₂ into a tailings pile; a [2021 review](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2021.694175/full) calls for field trials [S].

## Largest uncertainties

- Whether moist CO₂ at a few percent carbonates existing tailings fast enough, beyond what they would absorb anyway. B and B′ depend on it.
- The favorable sorbent line ($2.11/t) is the earlier [passive study's](../../passive/README.md) $1.80 plus the capital charge it left out. It grants $1/kg, five years and steady 5 m/s wind.
- Omitted: decommissioning, controls, roads and financing during construction. All would raise the totals.
- Net factors of 0.98 and 0.90 are assumed.

Run `python3 -B cycle.py`.

## Independent check (31 Dec 2026, second AI session)

A different model, still AI; not expert review.

**Checked and held.** The script ran and matched its CSVs. Air CO₂ content, throughput per m², film uptake, the $/m² limits, inventory table, cycles needed, water figures and reversible work were recomputed; all agree within 3% once 90% uptime is applied. Re-opened: Keith Tables 1–3 (2016 dollars), NETL sorbent exhibits, NETL storage (2023 dollars; $5.64 low-cost case, $10.00 Midwest guideline), IEA SHC Task 68, Lackner, IRENA, the algae-pond, heap-leach (2014 dollars), fabric and film (material only) prices, Mardie, and Lake Turkana. **No variant passes $5; that conclusion is unchanged.**

**Corrected (old → new).**

- Favorable resin omitted the capital charge: A 19.7 → 20.0, B 10.0 → 10.4, B′ 6.4 → 6.7.
- B′ had no power to push dilute gas into tailings: 6.7 → 7.0.
- B′ with sorbent and contactor halved: 4.6 → 5.1, so it no longer falls below $5.
- B′ with $2.5/kg resin: 9.1 → 10.3.
- Added documented-values B′: $82.
- Added NETL's $0.20/kg base-case sorbent price, which the note had left out.
- India solar cost: snippet [U] → opened report [S].

**Not checked.** The LBNL slides returned HTTP 403, so the US solar cost and O&M rest on the first session's reading. Also not re-opened: USGS prices, IEAGHG, NIST, the moisture-swing preprint, the NETL poster beyond its price line, and the 118 kWh/t boundary study. No documented cost was found for tailings injection or bulk moisture-swing resin.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged. **The favorable $7.0 for B′ should not be quoted.** Totals marked [D] come from a scratch copy of `cycle.py`.

- **Settled figures.** The two designs closest to this note are now, documented / central / best, all-in in 2025 dollars: humidity-swing resin into slag $1,518 / 365 / 56 ($100 best with delivered desalinated water; [resin and waste-lime film](../replication/reconcile_lowest/README.md)) and the hydroxide calcium loop $390 / 249 / 184 ([calcium loop](../replication/reconcile_machine/README.md)). The rows of this note were not rebuilt; read its $7.0-20 favorable totals as far too low. After-capture costs are also higher: compression $15-19 and storage about $9 ([after-capture rebuild](../replication/ancillary/README.md)).
- **Sink capacity.** 100 kg CO2 per tonne of tailings becomes 8-19 ([enrich/sink](../enrich/sink/README.md)). B′ favorable goes from $7.0 to $9.8-14.4, or $10.3-14.9 with 10 % slip. B favorable goes from $10.4 to $13.1-17.8 [D].
- **Sorbent price.** $1/kg has no source; the lowest found is about $4.6/kg ([enrich/sorbent](../enrich/sorbent/README.md)). With that and 19 kg/t, B′ is $17.5, and A favorable is $27.8 [D].
- **Complete plant.** With water, labor, enclosure and published monitoring fees, the best defensible total is $34.5 and the central one $191 ([enrich/plant](../enrich/plant/README.md)); both are superseded by the settled figures above.
- **Water.** Favorable B′ pays for 2.6 t of water per tonne of CO2 at $0.10/m³. Vapor release needs 8.3-9.2 t, and the plant note's water line is $5-49 ([enrich/plant](../enrich/plant/README.md)).
- **Contactor.** The favorable $0.17/m² is material only. Installed cost is about $0.69/m² central, and the $5 allowance is $0.50, not $1.86 ([levers/contactor](../levers/contactor/README.md)). This raises every favorable row; not recomputed.
- **Geologic storage.** The lowest current estimate is $2.1, not $5.64 ([ancillary](../ancillary/README.md)), but that is a very large site; about $9 (5-12) is now used at 1 Mt/y. A favorable falls from $20.0 to $16.4 on that change alone [D]. The claim that any saline-storage route fails "before capture begins" then rests on storage plus a real compressor, not on storage alone.
