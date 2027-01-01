# Bought acid at Chinese alkaline-wastewater works (desk check D7)

> **Later findings (1 January 2027):** a wider search of soda works found no documented tonnage above Rosignano's 48,400 t; one new acid-dosing soda works, Porbandar in India, has no published acid tonnage (typical reading 5,100 t CO2-eq a year, about $2,480 a net tonne) ([soda works note](../soda_works_e20/README.md)).

AI model results from desk work; nothing measured by us; nobody was contacted; no expert review.

1 January 2027. Tags: **[S]** read in an opened source, **[N]** sibling note, **[D]** derived by [`china_acid_e20.py`](china_acid_e20.py), **[A]** assumed, **[U]** search summary or unopened. "CO2-eq" means one CO2 per equivalent of alkali destroyed. US$ (2025) per net tonne. Sources and failures: [`sources.csv`](sources.csv).

## Findings

Corrected by the second session; old figures are in the [last section](#independent-check-1-jan-2027-second-ai-session).

1. **Jiangbin is not a candidate; the study should carry no cost for it.** Its acid appears to be a reagent of a Fenton-type step (acidify, oxidize with hydrogen peroxide and iron, raise the pH again), not a last-step neutralizer [D on S]. While that step runs, the acid cannot be left out, so **no net removal** is available.
2. **It buys far more acid than first found.** Awards labelled for 2026 total **68,200-83,800 t** of concentrated sulfuric acid ([35,200](https://shaoxingwater.com/?type=newsinfo&S_id=14736), [15,600](https://shaoxingwater.com/?type=newsinfo&S_id=14945), [20,000](https://shaoxingwater.com/?type=newsinfo&S_id=15052), [13,000](https://shaoxingwater.com/?type=newsinfo&S_id=15231)) [S]. Taken alone that is 56,600-73,700 t CO2-eq a year [D, strength A].
3. **Net of the lye and lime it buys, the sign is unknown:** -472 to +471 million equivalents a year, central +201 [D on S, A]. Adding the acidity of its iron gives +101 to +1,140 (4,430-50,400 t CO2-eq), but that would be freed only if the whole step were replaced, which nobody has proposed or priced.
4. **No Chinese works reaches even the $100 size.** The sizes needed are 152,000 t CO2-eq a year for $100, 342,000 for $50 and 1,060,000 for $20 [N, [thresholds](../consent_e20/thresholds.csv)]. All Keqiao acid on one notional works is at most 129,000 [D on A]. **Supply at E20: none.**
5. **Two soda works add acid** (below), neither with a published tonnage.

## Keqiao

- **Volume.** Capacity 820,000 t a day, over 170 million m³ a year [N].
- **Path.** Mills pretreat and send water by sewer to Jiangbin, whose inlet limit is **pH 6-11**, and Jiangbin's outlet limit is 6-9 [S, [mill EIA](https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web2944/site/attach/0/e94a2e4f00a04e5fae2dfc54fd9358b1.pdf), 2018]. Pretreated water goes on to Shaoxing Water Treatment, or (Jiangbin's first phase) by outfall pipe to the **Qiantang estuary** [S, [notice](https://shaoxingwater.com/?type=newsinfo&S_id=8145)]. The textile standard GB 4287-2012 limits direct and indirect discharge to **pH 6-9** [S, same EIA]. A 2026 revision was issued; its limits were not read [U].
- **What Jiangbin buys for 2026** [S; D where only value and price are given]: acid as above; liquid caustic about 130,000-139,000 t, plus 52,000 t awarded in March for the previous year's fourth stage; lime 9,500 t; hydrogen peroxide 59,000 t; solid ferrous sulfate about 93,000 t. Peroxide to iron is about 1.5 moles per mole, a normal Fenton ratio [D on A]. Strengths and delivery periods are not published. Rows: [`jiangbin_balance.csv`](jiangbin_balance.csv).
- **What no opened page states:** that Jiangbin runs a Fenton step. Its second phase is described as conditioning, coagulation and an oxidation ditch, and its first phase as having ozone [S, 2024 mill EIA]. Some acid may therefore neutralize inflow, which may arrive at up to pH 11; no share or influent alkalinity is published.
- **Shaoxing Water** treats industrial water with **Fenton oxidation and flotation**; its outlet read pH 6.4-6.6 in September 2017 [S, same EIA]. It buys ferrous sulfate, hydrogen peroxide, caustic and **sulfuric acid** ([7,000 t in one lot](https://shaoxingwater.com/?type=newsinfo&S_id=15214) for 2027) [S].
- **Mills** do buy some acid, mainly to precipitate terephthalic acid from polyester weight-reduction water, or in the equalization tank [S]. Three files give quantities: 0.9 to 4.1 equivalents per m³ [D], far below the 21 borrowed from a Turkish plant before [N]. One mill's monthly effluent read pH 6.8-6.9 in 2024 against the 6-11 limit [S].
- **Mercerizing caustic** is recovered by evaporation units (100 and 300 t a day at two mills), as standards require [S]; the share is not stated.
- **Flue gas or CO2 neutralization:** not found.

## Chinese soda works

Distiller waste is a calcium chloride and salt liquor with solids and excess lime, about 9-10 m³ per tonne of soda ash [S, [2008 standard notes](https://www.mee.gov.cn/gkml/hbb/bgth/200910/W020081105585763202474.pdf); [Sanyou](https://finance.sina.cn/sa/2012-05-18/detail-ikftpnnx8049304.d.html?from=wap)]. It is settled; the clear liquor goes to salt pans, calcium chloride plants, the sea, or evaporation yards. No works' permit pH limit was opened.

- **Lianyungang** (1.2 Mt/y, yard capacity 12 million m³/y): distillation liquid pH 10-12; acid dosing added at the yard overflow to meet environmental management requirements; a hydrochloric acid tank [S, [2021 notice](https://www.lygjc.com/new_detail/id/367.html)]. Its status today was not confirmed.
- **Sanyou, Tangshan** (2.3 Mt/y; another 1.1 Mt/y in Qinghai): the company said in 2012 that system pH is about 9-11 and that a dedicated unit doses acid into the discharged clear liquor [S]. Its 2025 report mentions a **waste-acid** neutralization project, so the acid may be its own, not bought [S, [report](http://file.finance.sina.com.cn/211.154.219.97:9494/MRGG/CNSESH_STOCK/2026/2026-4/2026-04-25/12180724.PDF)].
- **Haihua, Weifang:** nothing on acid. It plans to replace its 1.2 Mt/y ammonia-soda line with a process without waste liquor [S, [announcement](https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-02-26/c1701bf2-0482-4c46-b2b1-23c95a6156f2.PDF)].
- **Qinghai (Fatou, Kunlun):** inland evaporation yards, one leaking [S, [Caixin](https://science.caixin.com/2023-12-02/102142278.html)].
- Liaoning and Tianjin works were not examined.

## Other sectors

One search (alumina, carbide slag, coal chemicals) found no large acid buyer. This is thin, not an absence.

## Works

Full table: [`works.csv`](works.csv).

| Works | Documented acid | t CO2-eq/y: documented; ceiling [D on A] |
|---|---|---|
| Jiangbin | 68,200-83,800 t for 2026 | 56,600-73,700 gross, none shown releasable; 73,700 |
| Shaoxing Water | 7,000 t, one lot | 6,160 gross; 24,600 (four such lots) |
| Tongsheng mill | 450 t/y, 98 % H2SO4 | 396 |
| Yichuan mill | 190 t/y, 98 % H2SO4 | 167 |
| Hengchen mill (planned) | 2,358 t 28 % H2SO4, 112 t HCl | 621, less than its added base |
| Lianyungang soda | dosing, no tonnage | unknown; 11,400 |
| Sanyou soda | dosing, no tonnage | unknown; 21,900 (289,000 if all lime were destroyed) |

## Cost

The [consent note's](../consent_e20/README.md) model, unchanged except for the alkali load: consent 2 % full, 10 % partial, 88 % none; 200,000 draws. All rows: [`results.csv`](results.csv), [`ledger.csv`](ledger.csv).

| Deployment | Case | USD/net t | Net t/y |
|---|---|---:|---:|
| Jiangbin | **carried result** (also documented-worst) | **no net removal** | 0 |
| Lianyungang | expected | 2,190 | 20 |
| Sanyou | expected | 1,080 | 128 |
| All Keqiao acid at one works (paper) | expected | 115 | 2,700 |

**Paper sensitivities for Jiangbin. None is an available deployment, and none may be quoted as a site cost.**

| Assumption | Consent | USD/net t | Net t/y |
|---|---|---:|---:|
| Acid alone; treatment needs none of it | 2/10/88 | 212 | 1,360 |
| Acid alone | 0.3/3/96.7 | 382 | 331 |
| All chemicals netted; Fenton step replaced free | 2/10/88 | 430 | 633 |
| Same, first phase only | 0.3/3/96.7 | 1,500 | 74 |
| Acid alone, central | held (not E20) | 42.2 | 39,900 |
| Acid alone, every input at its best | held (not E20) | 16.6 | 56,000 |

The last row is under $20 only because it assumes away the treatment step, the bought base and the risk of refusal.

**Consent:** the settled 2/10/88 rests on European, American and Australian precedents and is too generous here. The plant is held to a national pH 6-9 limit with continuous pH monitoring [S], and leaving acid out would also put its oxygen-demand limit at risk. The consent note's low set, 0.3/3/96.7, is the fairer one [A].

**Water:** the first phase (half the capacity) goes by outfall to the Qiantang estuary; the second goes through Shaoxing Water's own Fenton step, which would destroy added alkalinity. The study has no storage ruling for a turbid estuary, so class A is not shown. The monitoring cost is the open-sea one and was not raised.

## Ruling

- No Chinese works reaches the $100, $50 or $20 size on documented acid use, or on the acid ceilings.
- **Jiangbin: not a candidate, no figure carried. Rosignano, about $605, stays the lowest expected cost found at a real site.**
- **D7 is done. Its chance of finding a works at the $50 size falls from 0.03 to about 0.002 [A].** A $50 works would need about 390,000 t of 98 % acid a year, 4.6 times Jiangbin's ceiling [D]. The one Chinese figure near that size is a soda works' chemical ceiling, which is not acid use.

## Unknown without asking a works

Whether Jiangbin runs a Fenton step, the split of its acid between that step and inflow, and reagent strengths; influent alkalinity; Shaoxing Water's yearly acid and the free acid in its ferrous sulfate (a coagulant, not counted here); the soda works' acid tonnage and source; whether Lianyungang still runs. Asking is the owner's decision.

## Not opened

A tender index (bot check), the 2024 acid tender (search summary only [U]), two Shaoxing Fenton papers and some company and government pages: see [`sources.csv`](sources.csv). None was retried or mirrored.

Reproduce: `python3 -B china_acid_e20.py` (about 10 s; imports `../consent_e20/consent_e20.py`) writes `works.csv`, `jiangbin_balance.csv`, `results.csv`, `ledger.csv` and `sources.csv`.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The delivered script ran twice with byte-identical CSVs, and the README figures matched them. The cited tender pages were re-opened: tonnes, prices and buyer are as stated. The pages give no strength, purpose or delivery period; each is a numbered stage of a year's need, not a framework.

**Corrected.** Pages 1-60 of the buyer's tender list were read; the first session had read only the first few.

| Item | Was | Now |
|---|---|---|
| Jiangbin acid, t/y | 16,000-52,000, mode 30,000 [A] | 68,200-83,800 [S awards] |
| Acid alone, t CO2-eq/y | 13,300-45,700 | 56,600-73,700 |
| Bought base, million eq/y | 780 | 1,200-1,760 |
| "Counting both adds no alkalinity" | stated | sign unknown; none available while the Fenton-type step runs |
| Shaoxing Water sulfuric acid | none found | 7,000 t in one lot |
| All-Keqiao ceiling, t CO2-eq/y | 76,300 | 129,000 |
| Jiangbin "expected (E20)" | $463 | withdrawn; no net removal |

The same acid-alone sum on the corrected tonnage gives $212, lower than the figure withdrawn. It is still not a site cost: it frees a reagent the treatment uses.

**Weak points.** The Fenton reading is an inference from purchases. The May 2026 acid tender may replace undelivered January acid. Lye strength (30-32 %) is assumed; stronger lye would lower the net figure. If a plant record showed a large share of the acid neutralizing alkaline inflow before biology, that share would deserve pricing. Against this, the 2026 acid awards were worth about 106-124 million yuan, so the plant already has a strong reason to use less.

**Sentence for the summary page:** "A check of Chinese dyeing and soda works found no better site: the largest acid buyer found, Jiangbin Water at Keqiao, appears to use its acid as a treatment reagent, so no removal is counted there, and Rosignano at about $605 remains the lowest expected cost found at a real site."

**Sentence for tests_e20:** "D7 closed on 1 January 2027 from published pages: no Chinese works reaches the $100 size (largest acid ceiling 73,700 t CO2-eq a year at one works, against 152,000 needed), and the chance of a works at the $50 size falls from 0.03 to about 0.002."
