# A third of China's adipic acid capacity has a permit that names an N₂O destruction outlet; for another third that seems in use, outlet lists name none, which does not show venting

25 December 2026. AI check of public documents, without independent expert review. Nothing has been sent to anyone. **[S] means read only in search results.**

We compared public discharge permits and January–September 2026 quarterly reports for 15 Chinese plants, from the ministry's [permit site](https://permit.mee.gov.cn/perxxgkinfo/syssb/xkgg/xkgg!licenseInformation.action).

**A permit that names no treatment does not show that gas is vented.** Haoyuan has a verified catalytic unit that its permit's outlet list omits (its [waste table](#what-the-solid-waste-tables-show) does list the unit's spent catalyst). Most sites, Hengli and Hualu among them, also list incinerators; the pages read do not link them to this gas. This is a list of places to ask, not of emitters.

**Short of time?** Read the table and [what this can and cannot show](#what-this-can-and-cannot-show). What the table most needs is correction of names, capacities and status by someone who knows the plants.

## The plants

| Plant | Adipic acid capacity, kt a year (10 kt = 1 万吨) | What the permit names | 2026 reports (NOx, or dust at dryers; none gives N₂O destroyed) | Other public record |
|---|---:|---|---|---|
| Chongqing Huafeng, phases I, II, III, V | 955 | Destruction outlets for III (DA110) and V (DA118); DA051 for I is named as NOx reduction, and that it treats N₂O is our inference; none for II | DA110 reported NOx each quarter; DA118 0.09 t of NOx in January–March, then "not detected" (未检出); DA051 zero, marked not running in two of three quarters ([details](TREATMENT.md)) | Company filings |
| Same, phase VI | 400 | None | Hydrogen unit ran | Furnace route [S] |
| Shenma Nylon Chemical, lines 3–4 | 162 | Destruction: DA045. Also DA023, centrifuge and reactor waste gas of the same lines, no treatment named; the split is not stated | DA045 has no row; DA023 reported NOx each quarter; dryers ran | [Credit project](CHINA_ADIPIC.md) at the Climate Action Reserve, a US registry |
| Same, lines 1–2 | 128 | Plain off-gas outlets: DA024, DA017 | Both ran; line 1 fell | N₂O destruction project under the UN scheme, 1083 [S]; N₂O [recovered for sale](SILENT_PLANTS.md) at the site, about 9 kt a year of capacity [S] |
| Shenma Nylon Technology | 125–180 [S] | Absorber outlet: DA013 | Ran | – |
| Hualu Hengsheng | 527 | Three oxidation outlets: DA071, DA094, DA214 | All ran | 20,530 t of N₂O [recovered in 2025](DEZHOU.md); N₂O plumes at Dezhou in [two satellite preprints](SATELLITE.md); neither names an operator, and the match to this plant is ours |
| Hengli, Dalian | 300 | Dryers; two incinerators, no link stated | Nitric acid unit and incinerators ran; dryers zero | Use of the adipic line is inferred; its output was not found |
| Zhonghao | 150–203 | Destruction: DA046 | DA046 has no row; nitric acid unit ran | Credit project (same registry); the parent's 2025 report gives 150 at full use and lists the N₂O treatment project as still under construction at year-end |
| Haoyuan, line 1 | 160 | NOx-bearing process gas outlet DA170 (亚硝气尾气排放口), no treatment named | Ran | Credit project (same registry) |
| Haoyuan, second line | 0–160 [S] | Second dryer | Dryer zero since April | – |
| Taiyuan | 140 [S] | Destruction: DA053. Also absorber outlet DA055, not shown to serve the adipic unit | DA053: small NOx each quarter; DA055: 2.8–3.6 t of NOx a quarter; dryers ran | N₂O plumes at Taiyuan in a [satellite preprint](SATELLITE.md); the match to this plant is ours |
| Liaoyang | 140 [S] | Destruction: DA113 | All zero, no reason given | UN project 1238 [S] |
| Tianli | 75–150 [S] | Process outlet: DA002 | Zero, no reason given | – |
| Jiangsu Haili | 300 [S] | N₂O listed as a fugitive release, no treatment stated | "Not started" (未开机), except some output in April–June | – |
| Shandong Haili | 225 [S] | Flowsheet sends N₂O to a flare | Nitric acid units "stopped" (停机) | – |
| Hongding | 140 [S] | NOx absorber outlet | Zero, no reason given | – |
| Fengxi | 75 [S] | Oxidation outlet: DA010 | "Out of production" (停产) | – |
| Shuyang | 80 [S] | No permit found | – | – |

A dash means none found.

**Names on the permit records.** The [tool](permit_reports.py) searches by Chinese name.

| Short name here | Name on the permit record | Place |
|---|---|---|
| Chongqing Huafeng | 重庆华峰化工有限公司 | Fuling, Chongqing |
| Shenma Nylon Chemical | 河南神马尼龙化工有限责任公司 | Pingdingshan, Henan |
| Shenma Nylon Technology | 中国平煤神马集团尼龙科技有限公司 | Ye county, Pingdingshan, Henan |
| Hualu Hengsheng | 山东华鲁恒升化工股份有限公司 | Dezhou, Shandong |
| Hengli | 恒力石化（大连）炼化有限公司 | Changxing Island, Dalian, Liaoning |
| Zhonghao | 唐山中浩化工有限公司 | Tangshan, Hebei |
| Haoyuan | 安徽昊源化工集团有限公司（颍东化工园区） | Fuyang, Anhui |
| Taiyuan | 阳煤集团太原化工新材料有限公司 | Taiyuan, Shanxi |
| Liaoyang | 中国石油天然气股份有限公司辽阳石化分公司 | Liaoyang, Liaoning |
| Tianli | 新疆天利高新石化股份有限公司 | Dushanzi, Karamay, Xinjiang |
| Jiangsu Haili | 江苏海力化工有限公司 | Dafeng, Yancheng, Jiangsu |
| Shandong Haili | 山东海力化工股份有限公司 | Huantai, Zibo, Shandong |
| Hongding | 山东洪鼎化工有限公司 | Yuncheng county (郓城), Heze, Shandong |
| Fengxi | 山西阳煤丰喜化工有限责任公司 | Linyi county, Yuncheng (运城), Shanxi |
| Shuyang | none found | Quzhou, Zhejiang [S] |

That Hongding succeeds Hongye (洪业) is our inference. Shuyang (浙江曙扬) is known only from a 2018 industry table [S], which gives its 80.

Chongqing's phases are numbered as on the permit's map. Phase IV is not named in the table: the map labels it an adipic unit, but the permit lists no phase IV dryer or N₂O outlet and calls its former outlet industrial acid ([details](TREATMENT.md)). The company's own "phase IV" may be the permit's phase V. The company does not give capacity by phase, so any phase IV capacity is inside the 955, which is its total for 2022; with phase VI the two rows add up to the 1,355 kt it states now.

Left out: Zhejiang Petrochemical (300 under construction at the end of 2025, by [its parent's annual report](https://static.cninfo.com.cn/finalpage/2026-04-28/1225215329.PDF); NOx-removal outlet added) and Xiaguang and Gulei (300 each [S]), none confirmed running.

## Capacity by group

| Group | Capacity | N₂O **formed** at full output, kt |
|---|---:|---:|
| Destruction outlet named, line in use (includes Huafeng phase II, which has none, and phase I, whose outlet is inferred; sizes by phase are not published) | 1,407–1,460 | 380–438 |
| Treatment known only from another record | 160 | 43–48 |
| In use, reactor outlet with no treatment named | 780–835 | 211–251 |
| Probably in use, no reactor outlet or treatment named (Huafeng VI, Hengli) | 700 | 189–210 |
| Reported stopped, wholly or mostly | 600 | 162–180 |
| All zeros, no reason (one with a destruction outlet) | 355–430 | 96–129 |
| Unknown | 80–240 | 22–72 |
| **Total** | **4,082–4,425** | 1,102–1,328, if every plant ran at full output, which did not happen |

**These are amounts formed (270–300 kg a tonne), not emitted.** Hualu's row hides the gas it recovers. National capacity was 4.10 million tonnes in 2024, with 2.56 million made (Huafon's 2024 annual report, p. 12). Figures for 2025 differ: 3.84 and 4.12 in two company reports, 4.45 [S]. Our entries mix years. Releases are estimated in [NATIONAL.md](NATIONAL.md).

## What the permit pages add

- **Shenma makes N₂O as a product; some side streams of that unit go to stacks, with N₂O content not given.** The waste table lists three "laughing gas production units" (printed p. 24). The flowsheet (p. 92) sends stripped gas to the adipic unit's 35 m stack and regeneration gas to a 15 m stack. It gives neither the feeding lines nor the N₂O content.
- **Shenma's flowsheets do not show the credited unit.** Its own diagrams for lines 3 and 4 (p. 89) show absorber gas leaving as plain "waste gas". The credited unit is not drawn. Lines 1 and 2 are drawn the same way (pp. 87–88), so the drawings do not tell the lines apart.
- **Hualu's waste table names catalysts for NOx removal and for N₂O recovery, and none for destroying N₂O.** Spent vanadium-titanium catalyst comes from the "NOx-gas treatment units" (亚硝气处理装置) of the phase III adipic unit and of the refined-acid project (entries 94 and 131, pp. 118 and 127). That is NOx control, which does not break down N₂O. A spent precious-metal catalyst comes from the refined-acid project's "laughing-gas recovery unit" and is listed as having touched N₂O and light hydrocarbons (entry 112, p. 122). So the recovery unit sits on the newest line. All 65 pages of the table were machine-read; the words for N₂O occur only in that entry, and "decomposition" (分解) in none.
- **No permit copy has a table that links a production unit to its waste-gas treatment.** Six copies of 105–525 pages (Chongqing Huafeng and its sister company, Hengli, Hualu, Shenma Nylon Chemical, Nylon Technology) list the same nine parts on their contents pages: basic facts, air outlets and limits, water, solid waste, noise, management requirements, the change record, other content, and drawings. The only indirect link is the solid-waste table, which names the unit each waste comes from ([below](#what-the-solid-waste-tables-show)). The other pages are limits and monitoring tables.
- **The drawings at the back do not show it either.** Hualu's drawing of its refined-acid unit (p. 336) sends oxidation gas (亚硝气) to a compressor and a three-stage absorber that returns acid, and draws nothing leaving the absorber. Hengli's (p. 506) shows a 300 kt adipic unit fed by the site's own nitric acid, and no waste gas. Chongqing's (p. 183) shows units and products only; its map of monitoring points (pp. 186–187) places the three N₂O-related outlets at phases I, III and V and none at phases II, IV or VI ([treatment record](TREATMENT.md)).
- **Nylon Technology's drawing gives a larger unit than our range.** It shows an adipic unit of 250 kt a year for "the project's two phases", fed by 200 kt of cyclohexanol and 220 kt of nitric acid (p. 175). We could not confirm that the second phase was built, so the table keeps 125–180 [S]. If it was, this plant's capacity is 70–125 kt higher. The [national range](NATIONAL.md) starts from national output, so it would not rise; more of that output would sit on a line with no treatment named.
- **Shandong Haili's diagram (p. 176)** sends N₂O from nitric acid recovery to a flare with hydrocarbons, and N₂, O₂ and NO₂ to air. It draws destruction, without an efficiency, date or proof of use.
- **Jiangsu Haili's diagram (p. 174)** shows waste gas leaving "compression absorption", with no destination.

## Against the 2021 inventory

China [reported](HUAFENG.md#what-chinas-national-inventory-implies-for-2021) 121.1 Mt CO₂e from 1.889 million tonnes of acid. That is 457 kt of N₂O (at 265, the 100-year value of the IPCC's fifth assessment), against 510–567 kt formed. **So about 10–19% was kept out of the air in 2021** (0–31% with the inventory's ±14%). Today named or credited units sit on lines with about 35–40% of listed capacity. Many of them began in 2023–2025. This fits growing treatment but does not measure it: a unit can be [too small](TREATMENT.md) or switched off.

## What this can and cannot show

- **N₂O has no limit under these permits.** Only Jiangsu Haili's reports have an N₂O row, a plant total of zero.
- **A named outlet shows permission,** not operation or the share treated. At Taiyuan, which has one, a preprint's satellite passes give about 2 tonnes of N₂O an hour, against 1.8–4.8 that a line of that size would form at 50–100% of capacity ([note](SATELLITE.md); the match of city to plant is ours). The use of the line on those days is not known, so this does not show whether the unit was working.
- **Zeros are ambiguous:** an idle line, no reading or no detection. A missing row proves nothing: credited units DA045 and DA046 have none.

**The strongest counter-argument:** permits may be the wrong place to look. Haoyuan's outlet list and Shenma's flowsheets both omit credited units. Gas at Hualu, Hengli or Nylon Technology could go to a boiler, an incinerator or a separate gas company. Then the "none named" groups say little about emissions.

## What the solid-waste tables show

**The waste table names some N₂O units and misses others.** Each permit lists its wastes with the unit they come from, so a catalytic unit can appear through its spent catalyst. We read that table in twelve permit copies ([rows](permit_waste_catalysts.csv)). Of six plants with a destruction unit known from elsewhere, three show its catalyst (Haoyuan, Liaoyang, Chongqing), one may (Zhonghao) and two do not (Shenma, Taiyuan).

| Plant | N₂O unit known from elsewhere | Catalyst listed for the adipic unit's tail gas |
|---|---|---|
| Haoyuan | Credited catalytic unit, missing from the outlet list | "CDM spent catalyst" (CDM废催化剂), a nickel catalyst from the nylon 66 unit (pp. 58–59) |
| Liaoyang | Outlet DA113; all reports zero | Spent "denitration catalyst" from the "N₂O abatement unit" (p. 163). A second one on the same page comes from the adiponitrile unit's incinerator, not from adipic acid |
| Chongqing Huafeng | Outlets on phases I, III and V | Denitration catalyst from absorber tail-gas treatment on those phases (p. 46, from the [earlier check](TREATMENT.md)) |
| Zhonghao | Outlet DA046; credited catalytic unit | Denitration catalyst from the adipic unit (p. 34); nothing says what it treats |
| Shenma Nylon Chemical | Outlet DA045; credited catalytic unit on lines 3–4 | None for any of the four adipic units (pp. 30–33). The three N₂O production units list drying sieve, a wash liquid and waste oil (pp. 24–25) |
| Taiyuan | Outlet DA053, with ammonia among its pollutants | None for tail gas. Vanadium denitration catalyst on the nitric acid lines (p. 53); the adipic reactor's own liquid vanadium catalyst is also listed (p. 57) |
| Hualu | Recovery for sale | Vanadium denitration catalyst on two adipic projects (pp. 118, 127); a purification catalyst from the recovery unit (p. 122) |
| Jiangsu Haili | None; N₂O listed as a fugitive release | "Denitration catalyst" from the adipic unit (pp. 92, 98); nothing says what it treats |
| Shandong Haili | A flare on its flowsheet | Denitration catalyst from an unnamed "waste-gas treatment system" (p. 44) |
| Hengli | None | None. The adipic unit has a process catalyst filed with other units, carbon and filter media (pp. 110–113) |
| Nylon Technology | None | None, for the adipic or the nitric acid unit (waste rows on pp. 43–53) |
| Hongding, Tianli | None | None (pp. 14–16; 63–88) |

- **Haoyuan's permit does carry its credited unit,** in the waste table and not in the outlet list. Chinese adipic plants commonly call an N₂O abatement unit "CDM", after the UN mechanism that paid for the first ones; that is our reading, and the table does not explain the word.
- **A catalyst filed as "denitration" can be an N₂O catalyst.** Liaoyang files its N₂O unit's catalyst that way, and Chongqing seems to. So the entries at Zhonghao and Jiangsu Haili could be an N₂O unit or plain NOx control. Hualu's is NOx control: the table gives its content as vanadium pentoxide, which does not break down N₂O.
- **Shenma's credited unit is missing.** Its project report says the unit is catalytic and uses Invista's technology, and it started in May 2024. The permit copy was issued on 8 July 2025. Its waste table gives the four adipic units resin, carbon, oil and filter media, and no catalyst. So a missing catalyst does not show a missing unit.
- **Four plants with no treatment named show no such catalyst either:** Hengli, Nylon Technology, Hongding and Tianli, with 640–770 kt of listed capacity. This is weak support for their having no catalytic unit, given the two misses above. It says nothing about burning or recovery, which leave no catalyst.
- **Jiangsu Haili is the open case.** If its catalyst belongs to an N₂O unit, the plant has one that its outlet list does not name. Its reports say it barely ran in 2026.

## Questions for someone with access

1. **Shenma:** Where does reactor gas from lines 1 and 2 go, and what share enters the three recovery units?
2. **Hualu:** Which of the three oxidation lines feed the recovery unit, and what happens to the rest?
3. **Hengli and Nylon Technology:** Which outlet carries the N₂O after NOx absorption, and is anything destroyed?
4. **Provincial ecology bureaus:** Quarterly reports are meant to include monthly running hours and output (Hengli's permit says so). Can those be published for each N₂O unit?

## How it was checked

- **Read in the original, 25 December 2026:** outlet lists of 14 permits, fetched twice and identical for these names; Huafeng's come from the [earlier check](TREATMENT_VERIFY.md). All 258 quarterly figures for those plants match the saved reports. We used 18 page images for Shenma and Hualu, mostly by machine reading, and the two Haili diagrams.
- **Read by the session lead in page images, later on 25 December 2026:** the contents page and the last 17–31 pages (change record and drawings) of the six permit copies named above, fetched with `permit_reports.py pages`. The drawings were read by eye, enlarged; machine reading missed most of their text. Hengli's 300 is the "30" on the adipic block of its drawing, where the other units are also in units of 10,000 tonnes a year. The lead also fetched the solid-waste tables of twelve copies (about 300 pages) and searched their machine-read text for adipic acid, catalysts, N₂O and tail-gas treatment. The rows for Haoyuan, Liaoyang, Zhonghao, Hualu and Hengli, one of Jiangsu Haili's two and one page of Shenma's were then read by eye in the images; those for Taiyuan, Shandong Haili, Nylon Technology, Hongding, Tianli and the rest of Shenma's rested on machine reading alone until a [separate AI check](PERMITS_WASTE_VERIFY.md) read eight plants' waste lists by eye in the images. It upheld every statement about tail-gas and N₂O catalysts and found one row we had missed, the adipic reactor's liquid vanadium catalyst at Taiyuan, which the lead then confirmed in the image. Chongqing's row comes from the earlier check and was not re-read. Fengxi's and Zhejiang Petrochemical's tables were not fetched. The other pages of these copies were not opened.
- **Capacity from originals:** Huafeng and Hualu filings; Shenma's [2024 annual report](https://static.cninfo.com.cn/finalpage/2025-03-26/1222895769.PDF) (290); project reports for [Shenma](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=2059) (162), [Zhonghao](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=2050) (203) and [Haoyuan](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=2062) (160). The Shenma and Zhonghao figures are peaks from past output. Zhonghao's 150 is in its parent's [2025 annual report](https://static.cninfo.com.cn/finalpage/2026-03-31/1225053335.PDF) (capacity table; 100% use).
- **Calculated:** Shenma lines 1–2 (290 − 162), sums, and the 2021 share.
- **Search results only:** everything marked [S]. The UN project pages could not be opened.
- **Unknown:** where reactor gas goes at Hualu, Hengli and Shenma lines 1–2. No permit copy has a table linking it to a treatment unit, and no drawing shows it. Also unknown: whether Nylon Technology built its second phase.
- **A cold read, 26 December 2026.** An AI in the role of an inventory scientist receiving this table reproduced the capacities, group totals and quarterly statements. It found the table short of what its own data files held: two outlets (Shenma DA023, Taiyuan DA055), a second Chongqing outlet at "not detected", no Chinese names, and an English term that read as N₂O where the Chinese means NOx-bearing gas. The session lead confirmed each in the data files. The names were matched to licence numbers in the saved permit records; Chongqing's was queried again on the site.
- **Data:** [`permits.csv`](permits.csv) (outlets), [`permits_quarterly.csv`](permits_quarterly.csv), and [`china_adipic_plants.csv`](china_adipic_plants.csv), the table above with names, licence numbers and record addresses, written by [`plants_table.py`](plants_table.py). More than half of the dryer outlets are only in the quarterly file.
