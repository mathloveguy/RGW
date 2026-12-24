# Do the UK and US emission-factor tables contradict themselves?

25 December 2026. This is an AI check without independent review. Nothing has been reported upstream.

**Mostly no, but the current US table has two errors a user would copy, and its electricity figures are out of date.** In EPA's 2025 Emission Factors Hub, the newest edition, the methane and nitrous oxide values for motorcycles are swapped, and one refrigerant blend is 40% too high. Its electricity table predates a revision that lowered New York City's factor by 11%. The UK tables for 2025 and 2026 passed almost every test. One rare refrigerant blend is 3.5% too low, and one new zero looks like a missing value.

The fuel, vehicle and flight factors behind most footprints were consistent wherever we could test them.

## Findings

| Where | Published | Implied | Effect | Innocent explanation considered |
|---|---|---|---|---|
| **EPA Hub 2025, Table 3**, gasoline motorcycles, cells E239:F241 | 2006–2022 models: CH₄ 0.018, N₂O 0.066 g/mile | CH₄ 0.066, N₂O 0.018 | The two gases together come to 18.0 g CO₂e/mile instead of 6.6. With the Hub's CO₂ figure, the total is 3% too high (5% for 1960–1995 models). | None found. The cited source lists N₂O first. All three rows match it once swapped. The Hub's own Table 10 has CH₄ 0.0888 and N₂O 0.0188, so travel claims that use Table 10 are unaffected. |
| **EPA Hub 2025, Table 12**, R-424A, cell D584 | 3,104 | 2,212 | **+40%.** A 10 kg leak is reported as 31.0 t CO₂e instead of 22.1 t. | The composition is right and the other 29 blends match. The UK table gives 2,212. The 2024 Hub has the same error. |
| **EPA Hub 2025, Table 6**, electricity, rows 339–366 | New York City 974.7 lb CO₂/MWh; Southwest 740.8 | 864.5; 703.7 | New York City +12.7%, Southwest +5.3%, Florida +2.5%, SPP South +2.2%, California +1.9%, US average +0.6% | **Outdated, not miscopied.** The Hub matches eGRID2023 revision 1 exactly. EPA issued revision 2 in June 2025, partly to count negative generation it had set to zero. The Hub was not updated, and its eGRID link is now dead. |
| **UK 2024 to 2026, "Refrigerant & other"**, R405A, cell D65 (total in F65) | 3,920 (total 4,821) | 4,064 (total 4,965) | −3.5% (total −2.9%) | The published number appears if PFC-318, 42.5% of the blend, is given 9,200 instead of the sheet's own 9,540 (D39). The other 40 blends tested match. |
| **UK 2026, "Material use"**, wood from closed-loop recycling, cell G34 (flat file row 3999) | 0 | Probably blank | A buyer of recycled wood would report zero. | **Unresolved.** Blank in 2024 and 2025, with no change reported. In July the publisher removed similar false zeros elsewhere in the flat file. A true zero is possible. |

Two smaller points:

- **UK upstream fuel factors rest on older fuel properties.** On "WTT- fuels", 15 of 69 unit conversions differ from the 2026 properties sheet by 0.5% to 3.4%. The largest is aviation spirit per litre; natural gas is 1.8%. The methodology paper says these factors are held at 2023 values, so this is a choice, not an error.
- **Two UK errors are already fixed by the publisher.** R511A was 6.9 in 2025 and is 0 in 2026. The June 2026 flat file showed zeros for missing upstream car and hotel factors. Anyone holding that file should use version 1.2, dated July.

## Tests

[check_factors.py](check_factors.py) runs these tests. "Outside" means beyond rounding, or 0.5% for fuels.

| Test | UK 2026: compared / outside | UK 2025 |
|---|---:|---:|
| Total equals CO₂ + CH₄ + N₂O | 1,302 / 0 | 1,302 / 0 |
| Flat file equals full set | 7,035 / 0 | 7,029 / 0 |
| Miles equal km × 1.609344 | 2,181 / 0 | 2,181 / 0 |
| Net factor above gross factor | 62 / 0 | 62 / 0 |
| Fuels: per tonne against kWh, litre, m³ | 72 / 0 | 72 / 0 |
| Upstream fuels: same test | 69 / 15 | 69 / 13 |
| Flight CO₂ with radiative forcing is 1.7 times without | 14 / 0 | 14 / 0 |
| Same vehicle on different sheets, including electricity and grid losses | 555 / 0 | 459 / 0 |
| Refrigerant blends equal their components | 41 / 1 | 41 / 1 |

Between 2025 and 2026, 193 of 2,616 UK totals moved by more than 25%. Most are electric vehicles, which follow the new electricity method. The change report explains the other large moves we looked up: electricity, rail, coaches and R511A.

| EPA test | Compared / outside |
|---|---:|
| Table 1: per unit equals heat content × per mmBtu | 174 / 0 |
| Table 12: blends equal Table 11 components | 30 / 1 |
| Table 3: motorcycles against the cited source | 3 / 3 |
| Table 6 against eGRID2023 revision 1 | 195 / 0 |
| Table 6 against revision 2, 1% tolerance | 195 / 31 |

We also compared EPA's Tables 4 and 5 with their source by eye, converting Table 5 from per kg to per gallon. We found no mismatch.

## Files

| File | SHA-256 starts |
|---|---|
| [UK 2026 full set](https://assets.publishing.service.gov.uk/media/6a29392bade52dc0882218a8/ghg-conversion-factors-2026-full-set.xlsx), version 1 | `b5c4f2f86cdc7470` |
| [UK 2026 flat file](https://assets.publishing.service.gov.uk/media/6a6c9748862aaf18d9c62ac9/ghg-conversion-factors-2026-flat-format-revised.xlsx), version 1.2 | `a9a455ab396dae22` |
| [UK 2025 full set](https://assets.publishing.service.gov.uk/media/6846a4f55e92539572806125/ghg-conversion-factors-2025-full-set.xlsx) | `c08f24dac724a759` |
| [UK 2025 flat file](https://assets.publishing.service.gov.uk/media/6846b6ea57f3515d9611f0dd/ghg-conversion-factors-2025-flat-format.xlsx) | `8bfdb45b81ec4a88` |
| [EPA Hub 2025](https://www.epa.gov/system/files/other-files/2025-01/ghg-emission-factors-hub-2025.xlsx), modified 15 January 2025 | `43afb91d79b2ae76` |
| [eGRID2023 revision 1](https://web.archive.org/web/20250416164718/https://www.epa.gov/system/files/documents/2025-01/egrid2023_summary_tables_rev1.xlsx) (archive copy) | `5d0b25fa5a4f1c1f` |
| [eGRID2023 revision 2](https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.xlsx) | `3c8c429110f08ccd` |
| [EPA Inventory 1990–2022, Annex 3A](https://www.epa.gov/system/files/documents/2024-04/us-ghg-inventory-2024-annex-3-additional-source-or-sink-categories-part-a.pdf), table A-83 | `1d83e3491d200318` |

Blend compositions come from the IPCC 2006 Guidelines (volume 3, table 7.8) and [EPA's list](https://www.epa.gov/snap/compositions-refrigerant-blends).

## Limits

- The tests find contradictions, not shared mistakes. A wrong input used consistently would pass.
- For 580 UK 2026 values, the flat file and full set were matched by value within a sheet but not by row label, so a swap there could be missed.
- Not tested: EPA's car and truck model-year rows, waste factors, freight and travel factors against their sources; UK hotel, water, material and waste factors beyond the flat-file match; UK refrigerant blends outside the 41.

## Next

1. If the owner approves, report the motorcycle and R-424A cells to EPA.
2. Ask the UK statistics team whether the wood zero is intended, and mention R405A.

## Second look, 25 December 2026

A second AI session opened the EPA workbook and the inventory annex again. It confirmed cells E239:F241, row 506 and D584, the N₂O-first column order of table A-83, and the R-424A arithmetic (0.505 × 3,170 + 0.47 × 1,300 = 2,212). EPA's [download page](https://www.epa.gov/climateleadership/ghg-emission-factors-hub) still offers the January 2025 file as the latest. One web search found no public report of either error. It also re-read the electricity rates in both eGRID2023 revisions for five regions and the US average, the matching Hub rows, and the UK R405A cell, and got the same figures. The full UK test set was not repeated.
