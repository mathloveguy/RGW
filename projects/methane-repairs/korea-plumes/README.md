# Korea: methane plumes recur at four large landfills and one Daesan plant plot; the rules read set no landfill surface limit and no leak check for methane-only equipment

25 December 2026. AI check without independent expert review (a second AI check ran the same day, [VERIFY.md](VERIFY.md)). Nothing has been sent to anyone.

**The public Carbon Mapper catalogue held 48 methane plume records (45 distinct plume outlines) over South Korea, at 15 places, from February 2025 to November 2026** (pulled 11:06 UTC today; [plumes](korea_plumes.csv), [looks](korea_looks.csv), [script](korea_plumes.py)). **The strongest cases are repeated plumes over the working areas of the Gwangju, Sudokwon (Incheon), Busan and Daegu landfills, and six plumes within about 130 m of each other at Daesan.** This does not show a leak rate over a year, a breach of law or a failure by any operator.

## The sources

A *pass date* is any date with a Tanager or EMIT scene over the point, cloudy or not. Rates are t CH4/h, summed per date over distinct plume outlines (records sharing one outline are averaged); "-" means none was published. Grouping is by plume origins chained within 350 m.

| # | Lat, lon | Likely facility and part | Confidence | Dates with plume / pass dates | Mean (range) | First to last |
|---|---|---|---|---|---|---|
| S01 | 35.085, 126.894 | Gwangju Yanggwa landfill, open cell | High | 10/14 | 0.70 (0.24–1.47) | 2025-02 to 2026-10 |
| S02 | 37.576, 126.601 | Sudokwon landfill, active cell 3-1 | High | 8/12 | 0.83 (0.41–1.84) | 2025-02 to 2026-10 |
| S03 | 37.001, 126.356 | Daesan complex: inside the mapped Hanwha TotalEnergies outline, process area; operator of the equipment and unit unconfirmed | Location high, operator medium | 6/17 | 1.52 (1.07–2.05) | 2025-02 to 2026-06 |
| S04 | 35.125, 128.873 | Busan Saenggok landfill, open area | High | 4/8 | 0.98 (0.77–1.12) | 2025-08 to 2026-10 |
| S05 | 35.158, 126.832 | Gwangju No. 1 sewage works, tank row (digesters?) | Works fairly high, unit low | 3/14 | 0.35 (one rate) | 2026-04 to 2026-10 |
| S06 | 35.875, 128.515 | Daegu Bangcheon-ri landfill, working area | High | 3/10 | 1.34 (1.16–1.53) | 2025-09 to 2025-11 |
| S07 | 37.512, 126.609 | Incheon combined-cycle power station (KOMIPO), yard | Site fairly high | 2/13 | 2.91 (0.63–5.19) | 2025-02 to 2025-11 |
| S08 | 37.009, 126.403 | Daesan: HD Hyundai Oilbank refinery, process area | Plot fairly high | 1/17 | 0.93 | 2025-02 |
| S09 | 37.535, 126.610 | Shin-Incheon combined-cycle station (KOSPO) | Medium | 1/13 | - | 2025-08 |
| S10 | 35.159, 126.828 | Road edge between the S05 works and the Gwangju hydrogen fuel cell plant (69 m from its mapped outline); source not attributed | Low | 1/14 | 0.09 | 2025-11 |
| S11 | 37.834, 127.102 | Between the Yangju combined heat and power plant (31 m) and a bus depot (19 m); source not attributed | Low | 1/7 | - | 2026-11 |
| S12 | 35.832, 128.489 | Combined heat and power plant, Seongseo complex, Daegu | Medium | 1/10 | - | 2025-09 |
| S13 | 38.177, 128.587 | Sokcho city landfill | High (place) | 1/4 | 0.29 | 2025-11 |
| S14 | 35.908, 128.594 | Daegu sewage works (probably Sincheon), tanks | Medium | 1/9 | 1.93 | 2025-10 |
| S15 | 35.518, 129.373 | Industrial plant by Ulsan port; operator not identified | Low | 1/5 | 1.75 | 2026-05 |

Identification used plume origins, 10 m Sentinel-2 images and facility outlines from Overture Maps (OpenStreetMap). At S03 all six origins lie within 131 m of each other, inside the mapped Hanwha TotalEnergies outline, at least 245 m from its edge and 590 m from the mapped Lotte Chemical works. Four of the six plumes stretch within 20° of downwind under winds from north-north-west to east-north-east, which argues against drift from a neighbour. **[Hanwha Impact](https://ko.wikipedia.org/wiki/%ED%95%9C%ED%99%94%EC%9E%84%ED%8C%A9%ED%8A%B8) is listed at the same street address (read only in search results)** and files its own emission statement, so the outline does not show whose equipment this is. The pictures cannot distinguish a cracker, gas separation, storage or a flare.

## What is reported and required

| Landfill | Operator; gas use | Company statement 2025, t CO2e (whole entity) |
|---|---|---|
| Sudokwon | SL Corporation; 50 MW station, [188.7 GWh in 2024](https://www.newscj.com/news/articleView.html?idxno=3288105); registered CDM project | 996,488 |
| Gwangju | City (reported to be part of the Jeonnam-Gwangju Integrated Special City since 1 July 2026 [S]; a special act of that name exists); gas power and CDM credits ([city report](https://www.gwangju.go.kr/home/www/down/2025/2-8.pdf)) | 164,399 |
| Busan | City; [3–4 MW gas station](https://www.busan.go.kr/environment/ahlandfill01) | 721,968 |
| Daegu | City; gas purification and 1.5 MW engine; [new credits announced October 2026](https://www.inews24.com/view/2011765) | 447,413 |
| Sokcho | City; no gas recovery listed | 34,150 |

The links and gas-use details were read only in search results. The inventory report does list Sudokwon, Daegu, Busan and Gwangju Nam-gu as recovering gas. **No methane figure or capture rate for any of these landfills was found.** The [statement table](https://www.gir.go.kr/home/index.do?menuId=37) gives only total CO2e. It also shows Hanwha TotalEnergies 4,538,806, Hanwha Impact 506,609, HD Hyundai Oilbank 6,592,135 and Korea Midland Power 28,063,372. These operators therefore already file verified statements under the emissions trading or target-management system; how landfill methane is computed there was not checked.

**National context.** Landfill methane was 10.96 Mt CO2e (392 kt) in 2024, 32% of Korea's methane. The inventory reports 93 kt recovered in 2023; its numbers imply that only about 17% of generated methane was recovered (19% for managed sites alone; my derivation). The [2030 methane roadmap](https://www.newstree.kr/newsView/ntr202311230006) (November 2023) aims for a 30% cut, with food-waste reduction, landfill-gas recovery and biogas, and monitoring of fugitive energy emissions. Direct landfilling of bagged household waste [ended in the capital region in 2026 and ends elsewhere in 2030](https://futurechosun.com/archives/57117), with exceptions. Both were read only in search results, and they showed no roadmap measure naming petrochemical sites.

**Waste Management Act Enforcement Rule** ([law.go.kr](https://www.law.go.kr/법령/폐기물관리법시행규칙), current text):

- Annex 11, item 타: "유기성폐기물을 매립하여 가스가 발생하는 경우에는 매립시설에서 발생하는 가스를 포집하여 소각 등의 처리를 하거나 발전·연료화 등에 재활용하여야 하며, 가스포집이 쉽도록 수평과 수직의 가스배제관을 설치하여야 한다." (Gas from organic waste must be collected and burned or used, with horizontal and vertical gas pipes.)
- Annex 11 also requires daily soil cover of at least 15 cm, and 30 cm where filling stops for seven days or more, with exceptions.
- Annex 9, item 사 requires treatment or use equipment. Annex 19 requires gas monitoring, including methane, quarterly for five years after closure and yearly after that; it applies only after closure.

**Annexes 9, 11 and 19 set no capture efficiency, surface concentration or emission limit.**

**Petrochemical leak detection.** Clean Air Conservation Act Enforcement Rule, Annex 10-2, covers equipment touching fluids with "관리대상물질 농도의 합이 5wt% 이상" (at least 5% by weight of listed substances). Methane is not listed, so a methane-only fuel-gas leak falls outside this programme. In covered equipment the yearly leak check reads total hydrocarbons (limit 500 ppm, pumps 1,000 ppm), so it would register methane there. Other rules (volatile organic compounds, gas safety) were not checked.

## Size, as a scenario

If a mean rate held all year (upper figure), or held only for the share of pass dates with a plume (lower). Warming factors (AR5): 28 over 100 years, 84 over 20 years.

| Group | kt CH4/yr | Mt CO2e, 100-year | Mt CO2e, 20-year |
|---|---|---|---|
| S01+S02+S04+S06 | 17–34 | 0.48–0.95 | 1.4–2.8 |
| Five landfills | 18–36 | 0.50–1.02 | 1.5–3.1 |
| S03 alone | 5–13 | 0.13–0.37 | 0.40–1.1 |
| All 12 rated sources | 33–119 | 0.91–3.3 | 2.7–10.0 |

The five landfills would be 5–9% of the inventory's landfill methane. The S03 scenario is 0.6–1.7 times the inventory's whole petrochemical process methane line (7.7 kt); leaks may be booked in other lines. **The total is about 0.002–0.006% of global emissions (taken as about 57 Gt), far below the 0.1% target.** Ranges for single-detection sources mean very little.

## The case against

- Passes are late-morning snapshots. Working-face emissions, start-up venting at power stations and flaring can differ greatly at other hours.
- A quiet look is weak: at S03 the median rate with a 50% chance of detection on quiet looks was 3.3 t/h, above the observed mean. The catalogue's detection model is scene-wide and rough.
- Surfaces can mislead the retrieval, and no ground check is known for these sites. All four Busan plume outlines lie north of their origins although the reported wind differs widely (local terrain winds or a surface effect). Some outlines are large and diffuse (S02 on 6 April 2025 reaches 3.5 km over sea and a bridge; two S03 outlines in April and May 2025 span the plant; S09, S10 and S12 are faint).
- The catalogue lists three pairs of records with the same or nearly the same outline but separate rates (column `shared_mask`); adding them, as the first pass did, raises the S01 and S02 means by about 10%.
- Recurrence at a landfill can be ordinary emission from an open cell that the law permits.

## Who can act

| Actor | What to give them | Possible action |
|---|---|---|
| Landfill operators and cities | Coordinates, dates, plume images | Walkover survey, cover and well checks, gas-system records |
| Ministry of Climate, Energy and Environment | The same, plus this table | Ask operators to verify; receive or seek UNEP alerts |
| Korea Environment Corporation | Landfill coordinates | Surface measurement or technical inspection |
| Geum River Basin Environment Office, then the operator it identifies | S03 dates and images | Optical gas imaging of the process area |

A citizen can file an inquiry or proposal through e-People (국민신문고, epeople.go.kr) or request information at open.go.kr. See the [unsent draft](INQUIRY.md). Later passes can show whether plumes recur at the same spots; they cannot prove a repair.

**UNEP alerts.** [UNEP](https://www.unep.org/en/what-we-do/energy/methane/international-methane-emissions-observatory/mars-frequently-asked) notifies government focal points (read only in search results). No public record that Korea was notified about any of these sites was found. UNEP's data platform was not reachable, so this is unknown.

## How it was checked

- **Read in full or parsed:** the catalogue's plume, scene, source and footprint records; GIR's 1990–2024 inventory workbook and 2025 statement table; the quoted law passages in the annexes.
- **Searched or read in part:** the 2025 national inventory report (landfill and GWP sections).
- **Read only in search results:** gas-use details, the roadmap, the landfill ban, UNEP procedure, and a [preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-3755/) reporting Daesan emissions above inventory estimates in January 2024. [Solutions for Our Climate](https://forourclimate.org/research/640) has published on Korean landfill methane; this note does not claim novelty.
- **Calculated:** pass dates, rates and scenarios, by the script. The distances to mapped plant outlines (245 m, 590 m) were computed from Overture data not stored here. The `clear` column of the looks file (under 50% scene cloud, or a plume) is kept but no longer used for the shares, because it counted a cloudy date only when it held a plume.
- **Second AI check, 25 December 2026** ([VERIFY.md](VERIFY.md)): catalogue and scenes pulled again (all 48 records and all pass dates matched); plume outlines and Sentinel-2 images looked at; Waste Act annexes 9, 11 and 19 and Clean Air annex 10-2 downloaded again from law.go.kr. Changed: shared outlines averaged; shares use all pass dates; S10 and S11 no longer attributed to a facility; Daesan operator marked unconfirmed and removed from the inquiry; title narrowed.
- **Unknown:** annual emissions, capture rates, the equipment behind each industrial plume, and any operator or government follow-up.
