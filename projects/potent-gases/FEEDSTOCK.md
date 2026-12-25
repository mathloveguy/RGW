# Gases lost while making other chemicals: the ozone treaty's panels now put the loss at 3–5% of production, and no rule we read puts a number on what may be lost

25 December 2026. AI reading of public documents, without independent review. Nothing has been sent to anyone. **[S] means read only in another document's account of it.**

**The ozone treaty does not count gases that are made only to be turned into other chemicals.** Its definition of production subtracts "the amount entirely used as feedstock in the manufacture of other chemicals" ([Article 1](https://ozone.unep.org/treaties/montreal-protocol/articles/article-1-definitions)). The assumption was that such gas is consumed, so that emissions are negligible (the 2026 meeting's report calls it one of the treaty's assumptions, para. 312). In 2024 countries reported 1.95 million tonnes of ozone-depleting substances made or imported for this use: 990,395 t of HCFC-22 (mostly for fluoropolymers), 343,035 t of carbon tetrachloride and 314,881 t of HCFC-142b ([technology panel, May 2026](https://ozone.unep.org/system/files/documents/TEAP-May2026-Progress-Report-vol1.pdf), Table 5.1, p. 54).

**The treaty's science panel now puts the loss at six to ten times the old assumption.** Its [2026 assessment](https://ozone.unep.org/sites/default/files/2026-12/OA2026%20Exec%20Summary_26Oct2026_highres.pdf) (executive summary) says:

- "Typical emission factors for these processes are larger than assessed historically: on the order of 3–5% of production, rather than about 0.5%" (p. 10).
- The emission ratio it uses rose to 3.6%, from 2% in the 2022 assessment, while feedstock use grew 7% a year by mass in 2020–2023 (p. 26).
- Emissions of five minor CFCs with "few or no known dispersive uses" rose from 5.4 to 7.1 thousand tonnes a year between 2020 and 2024, "likely associated with feedstock usage" (pp. 10, 28).
- Carbon tetrachloride emissions have stayed at about 44 thousand tonnes a year for 15 years. Losses from feedstock-related processes are put at about 4.3%, "much higher than the 0.5% assessed historically" (p. 29).
- Ending these emissions would prevent "about 0.01 °C" of warming by 2100 (the unnumbered highlights page, and p. 26, where the figure belongs to a scenario in which the emissions keep growing to 2050).

A [2026 paper](https://ozone.unep.org/sites/default/files/resources/2026_Nature-Comm_Reimann-et-al_feedstock_emisisons.pdf) by Reimann and thirteen co-authors (*Nature Communications* 17:3190) sets out the same case. It projects that losses at today's rates, and not at 0.5%, would delay the ozone layer's recovery by 7 (6–11) years.

**In tonnes of CO₂e the loss is about 140–180 million a year, 0.24–0.30% of world emissions. This is our arithmetic, not the panels'.**

| Gas | Tonnes of gas a year | Mt CO₂e | Basis |
|---|---:|---:|---|
| HCFC-22 lost from feedstock use, 2024 | 35,000 | 69 | The technology panel's own estimate, at 3.6% ([September 2026](https://ozone.unep.org/system/files/documents/TEAP-reponse-to-decision-XXXVII-2.pdf), p. 14) |
| Carbon tetrachloride, feedstock-related | 14,800 | 32 | 4.3% of the 343,035 t; all sources are 44,000 ± 14,000 t (97 ± 31 Mt) |
| Five minor CFCs | 7,100 | 39–50 | Assessment's 2024 sum. CFC-115 (1,400 t) and CFC-13 (430 t) give 20 Mt. The other 5,270 t are not split among CFC-113a, CFC-114a and CFC-112a, except that CFC-113a dominates; the range runs from all at the lowest value to half at CFC-114a's |
| HCFC-142b | 11,300 | 26 | 3.6% of the 314,881 t. The 2022 assessment applied 2–4% to this gas. But 11,300 t would be about three-fifths of what the air shows for it (roughly 18,000 t, our estimate from the two assessments), so we count it at the top of the range only |

**The scientists' own climate figure is for 2050, and is consistent with ours.** The paper gives no total for today in its text. It puts the gap between today's loss rates and 0.5% at "around 300 Tg CO2-eq." a year in 2050, "around 0.8% of global anthropogenic CO2 emissions in 2024" (p. 5), with HCFC-22 and carbon tetrachloride the largest parts. It lets feedstock use of HCFC-22 grow 4% a year to 2050, applies 3.6% to HCFC-142b in full, and counts CFC-115 as 0.8% of HFC-125 production (p. 3 and Table 1). By our rough check, its growth rates carry the three largest gases from a gap of 111 Mt in 2024 to 285 Mt in 2050 (last lines of the script's output).

Warming values are those of [Regulation (EU) 2024/590](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202400590), Annex I, taken from the IPCC's sixth report. For the three minor CFCs that the annex does not list separately they are from the [2022 assessment](https://ozone.unep.org/system/files/documents/Scientific-Assessment-of-Ozone-Depletion-2022.pdf), Table A-5 (pp. 448–449): 3,930, 7,410 and 3,550. [`feedstock.py`](feedstock.py) reproduces the table (`python3 -I feedstock.py`).

## What limits the estimate

- **The one gas that can test the factor agrees with it.** Methyl chloroform is held in no old equipment, so the air shows its feedstock losses alone; the [2022 assessment](https://ozone.unep.org/system/files/documents/Scientific-Assessment-of-Ozone-Depletion-2022.pdf) calls it "an excellent tracer for generally estimating feedstock losses" (Box 7-2, p. 400) and found 2% for 2019. For 2024 the same division gives 3.4%: 1,600 ± 700 t emitted (2026 summary, p. 29) over 46,667 t made for feedstock, a range of 1.9–4.9%.
- **For other gases the technology panel's own test against the air is mixed** ([2024 report](https://ozone.unep.org/system/files/documents/TEAP-May2024-Progress-Report.pdf), pp. 63–69). If every tonne found in the air in 2020 had leaked from reported feedstock production, the loss would be 3.2–3.3% for methyl chloroform, under 2% for CFC-114a, 4–6.5% for CFC-113 and over 8% for HCFC-124. For HCFC-133a, reported feedstock production is half or less of what the air shows. The panel's reading of the high cases: these gases also escape as intermediates in making HFC-134a and HFC-125 (over 90% of the HCFC-133a, it concludes), and such intermediates are far larger than the reported feedstock quantities.
- **3.6% is a general factor, not a measurement of any plant.** It is the panel's "most likely" value for "modern-day, regulated manufacturing", in a range of 1.5–6.1%: 2.5% lost in production, 0.5% in the supply chain and 0.6% in conversion ([2024 report](https://ozone.unep.org/system/files/documents/TEAP-May2024-Progress-Report.pdf), Table 5-9, p. 62). At the ends of that range the HCFC-22 line is 29–118 Mt.
- **HCFC-22 from feedstock cannot be seen separately in the air.** World emissions are about 300,000 t a year, mostly from old refrigeration equipment. The 35,000 t is the factor times production.
- **Firms' own reports are far lower.** The same 2024 report cites a reported loss of 0.03% in feedstock use in the EU in 2018 (p. 74), against the panel's 0.6% for that step; an industry association gives the same 0.03% for 2024, citing the EU's yearly report [S, search results only]. A US plant using CFC-114a reported under 1 t released, "<<0.1%", where global air measurements would imply up to 2% (pp. 63–64). Either plants elsewhere leak far more, or the loss is in making the gas and not in using it, or other sources exist, or reports understate. The documents we read do not settle which. **Where such reports have been tested against the air, they fell far short.** For carbon tetrachloride, emissions from Europe inferred from measurements at three stations averaged 2,200 ± 800 t a year in 2006–2014; what plants declared to the EU's release register was "on average 35 times" less ([Graziosi and others, 2016](https://doi.org/10.5194/acp-16-12849-2016), abstract and pp. 12853–12854). The study names under-reporting, sources outside the register, chlor-alkali plants and old landfills as possible causes, and cites a US study that found two orders of magnitude more than the US inventory [S]. That is one gas, all industrial sources, and years before the present EU rules. The panel itself notes that "for most production facilities, actual emissions and locations across the globe are not reported by parties" (p. 78).
- **The minor CFCs are by-products and intermediates, not feedstock in the narrow sense.** For CFC-115 the assessment suggests leaks in making HFC-125.

## What the rules say

**The treaty: reporting only, and no decision in 2026.** Countries report feedstock quantities. A 2024 decision (XXXVI/5) invited them to describe how they limit emissions; four of seventeen with feedstock use replied [S] ([campaign briefing](https://ozone.unep.org/system/files/documents/EIA%20Briefing%20to%20MOP37%20October%202025.pdf), October 2025). The [November 2026 meeting](https://ozone.unep.org/system/files/documents/MOP-38-9E.pdf) heard a panel co-chair call feedstock emissions among "the most relevant recent opportunities" for ozone and climate (para. 280). Its [22 decisions](https://ozone.unep.org/system/files/documents/MOP-38-9-Add-1E.pdf) do not contain the word feedstock. The next meeting is in Nairobi on 25–29 October 2027 (decision XXXVIII/21).

**The EU: a definition that the new figures strain, and a dated duty.** [Regulation 2024/590](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202400590) defines feedstock as a substance that is entirely converted "and whose emissions are insignificant" (Article 3). Firms must report "any emissions" from feedstock uses (Annex VI) and take "all necessary precautions" against unintended release (Article 21(2)). Article 6 lets the Commission ban named feedstock processes. If the treaty panels' assessments are not a sufficient basis, the Commission "shall, by 31 December 2027, make its own assessment", using among other things "more precise data on the greenhouse gas emissions from feedstock" (Article 6(3)). **We did not find how the Commission plans to do this, or whether it will ask for evidence.** On 25 December 2026 its consultation portal listed no initiative on the subject (searches for "ozone" and "feedstock" returned only the closed 2022 revision and unrelated files).

**China: a general duty, applied so far to two by-products.** The [2025–2030 national programme](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202504/t20250423_1117396.html) (April 2025) sets no total limit on feedstock use (section 二). It puts producers that sell feedstock under quota licences (五), tells large feedstock users to install automatic monitoring "as prescribed" (十), and undertakes to advance emission and ambient monitoring at producers and key users (十七). It names no loss rate. The [ozone regulation](https://www.mee.gov.cn/zcwj/gwywj/202610/t20261010_1175970.shtml) tells producers and users to prevent or reduce leaks "as the ministry prescribes", bans direct release of by-product substances (Article 19) and requires networked automatic monitoring at large producers, users and by-product sources, with details left to the ministry (Article 20). The ministry's [notice of February 2026](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202602/t20260212_1144083.html) (环大气〔2026〕8号) has a section on by-products with two paragraphs. One orders automatic monitoring at chloromethane plants that make carbon tetrachloride as a by-product, and at units designed to use over 1,500 t of it a year as feedstock. The other orders destruction and leak checks for HFC-23. **It prescribes nothing for leaks of HCFC-22 or HCFC-142b used as feedstock, or for by-product CFCs.** Feedstock made and used inside one firm needs no production quota. Feedstock users must register, and report quantities each quarter to the ministry's information system.

**China's public permits do not count these gases either.** We tabulated the pollutants named in 26 permits of HCFC-22 makers and sister plants, saved for the [HFC-23 survey](HFC23_PERMITS.md) ([table](feedstock_permits.csv)):

- None names HCFC-22 at any outlet.
- Five set a limit for carbon tetrachloride (20 mg/m³), mostly at incinerator stacks.
- One lists CFC-112, CFC-113 and CFC-114 at an incinerator stack, with no limit value.
- 23 carry a general entry for fugitive organic vapours, and 6 of those name leak detection and repair.

A concentration limit at a stack says nothing about tonnes lost from valves, tanks and transfers. So the public record cannot test the 3.6% for any Chinese plant.

## Who already works on this

**This is not a neglected topic.**

- **Scientists** have made the case in the 2026 paper above. An earlier paper (Andersen and others, 2021) proposed narrowing the exemption [S].
- **The Environmental Investigation Agency** campaigns on it and reports detecting unreported gases at the fence of a US plant [S].
- **The Institute for Governance & Sustainable Development** presented "Narrow or Eliminate the Feedstock Exemption" on 13 July 2026, in [slides](https://ozone.unep.org/system/files/documents/PPT_Accra-Helsinki_OEWG%20A-H%2013%20July%20FINAL.pdf) posted by the ozone secretariat. It suggests, "for example, a Decision for a 10% annual ODS and HFC feedstock reduction".
- **The panels** were asked for, and delivered, the figures above.

What we add is small: the firms' own reported rates set beside the panels' factor, the reading of China's programme, regulation and 2026 notice, the permit tabulation, and the EU's 2027 date.

## What could be done next

1. **Watch for the Commission's feedstock assessment** (due by 31 December 2027). The points to make, if evidence is invited: a use that loses 3–5% does not meet the regulation's own definition; the 0.03% that EU firms report has not, as far as we found, been tested against the air, and for one gas an earlier test found a 35-fold gap; so firms should have to show a loss rate that measurements near the plant support.
2. **Compare reported and implied losses where reports are public.** The US toxics inventory lists releases of HCFC-22 and carbon tetrachloride by plant. The EU's yearly report on ozone-depleting substances gives feedstock emissions. Neither was opened in this session; we have only the EU's 2018 rate as the panel cites it.
3. **Read the regional air studies** on HCFC-22, carbon tetrachloride and the minor CFCs in East Asia, to see what share of the world total comes from China. Not read here.
4. **For China,** find whether the ministry is drafting rules under Article 20 for gases other than carbon tetrachloride.
5. **Read the paper's supplement,** which holds its production data and growth rates by gas, and compute its 2024 figure exactly.

## How it was checked

- **Read in the original by the session's lead:** the passages cited from the assessment's executive summary, the three technology panel reports (of the 2024 one, Table 5-9 and section 5.3.3, pp. 62–69), the meeting report and its decisions (all 22 titles; a word search for "feedstock"), the treaty's Article 1, the EU regulation's Articles 3, 6 and 21 and Annexes I and VI, China's regulation (Articles 10, 19, 20, 34, 36, 38), the 2026 notice in full and the national programme's sections 二, 五, 六, 十, 十七 and 二十; the 2026 paper's main text (not its supplement); the institute's slides; the 2016 European study's abstract and its comparison with the release register (not its methods).
- **Page numbers** are printed pages. The highlights page is the fourth page of the assessment file and has no number.
- **Calculated:** the table and the tracer's 3.4%, by the script. The 18,000 t for HCFC-142b is ours: the 2022 table's shares imply about 21,000 t for 2019, and the 2026 summary reports a 13% fall from 2020 to 2024 (p. 29). The 2022 assessment's table is printed across two facing pages; we matched its rows by order and checked the match on gases whose values we knew from the EU annex.
- **Permit tabulation:** by `python3 -I feedstock.py permits <folder>`, on pages saved on 25 December 2026 for the HFC-23 survey, in the files that [`permit_reports.py`](../industrial-n2o/permit_reports.py) `fetch` writes. It matches Chinese names of twelve controlled gases; a gas listed under another name would be missed. Only the air pages were read, not the permit copies.
- **Not read:** the panels' full 2026 assessment reports (the technology panel's was not yet on its page), the 2022 assessment beyond its Table 7-1, Box 7-2 and Annex Table A-5, any other journal article, the EU's or the US's plant data, decision XXXVI/5 itself.
- **Read only in search results:** the 0.03% for 2024, the 2021 paper, and what the campaign group found at the US plant.
- **No second check yet.**
