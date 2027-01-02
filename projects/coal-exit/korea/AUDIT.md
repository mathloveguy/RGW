# Source audit: Korea coal roadmap (2 January 2027)

Conclusion tested: the 16 December 2026 roadmap fixes closing periods but no annual limit on coal burned; output is set by other things.

| # | Cited figure | What the page says | Verdict | Effect of error or correction |
|---|---|---|---|---|
| 1 | 23 / 16 / 21 units; up to 9 reserve; closure waits for replacement; dates to 12th plan | Release and 12-page annex: same; "대체전원의 상업운전 시점에 맞춰 폐지"; reserve designation by 2035 | Confirmed | None |
| 2 | Jan-Oct 2026 coal 155,865 GWh, +11.1%, 31.5%; gas -7.8%; nuclear -8.1% | Segye (via Nate, 19 Dec), citing KEPCO monthly: identical | Confirmed (press relay) | None |
| 3 | Cap lifted 16 Mar 2026; back Dec 2026 | Sedaily: spring limit of 80% of capacity scrapped; 24 Mar: seasonal-scheme 80% ceiling lifted early. 8th scheme: up to 46 units at 80%. OhMyNews and Nate: "relaxed from 80% to 100%" | Confirmed | It is an output limit per unit in season, not an annual energy limit |
| 4 | Boryeong 5, Hadong 1 to Mar 2027; Taean 2 to Mar 2028 | Newsis: "내년 3월", nine months. Nate: end-2026 to 2028-03 | Confirmed | None |
| 5a | Coal 238.8 (2017), 239.0 (2018), 167.2 (2024), 170.8 (2025) TWh | e-Nara index: 238,799; 238,967; 167,160; 170,828 GWh | Confirmed | None |
| 5b | STATUS: about 166 TWh in 2025 | News1: 166 of 593.6 TWh. KPX report: 166,846 GWh on its dispatch-flash basis (2024: 162,673) | Differs in basis | Use 170.8 (KEPCO, same series as the 2026 monthly figures and model). Using 166 would overstate 2026 growth |
| 5c | Capacity 36.9 GW (2018), 41.3 GW (2025) | KPX 2025 PDF: 41,267 MW, PPA included. 2018 report is HWP, not read | 41.3 confirmed; 36.9 could not open | Lower 36.9 would raise cf_max |
| 6 | 0.8384 coal, 0.38 LNG t/MWh | Table 10.1-17, unit emissions 2020-22 | Confirmed. Document is the July 2024 assessment of the draft plan | Small |
| 7 | 2035 power 70.0-88.3 Mt; coal about 150 Mt; power 220.43 Mt (2025) | Segye: "순배출" (net) 70.0-88.3; coal about 150 Mt. KHARN: 220.43 Mt, provisional. Newsis: cut of 68.8-75.3% | Confirmed; net (press) | None |
| 8 | 11th plan coal 111.9 / LNG 160.8 (2030); 72.0 / 78.1 (2038) | Those are the DRAFT (July 2024 assessment). Final plan (ministry, Feb 2025): 110.5 / 161.0; 70.9 / 74.3 | **Differs** | STATUS 70.9 is right. Correct operation.csv, inputs.csv, model. 2035 gas interpolation 109.1 becomes about 106.8; allowed coal rises by roughly 1 TWh |
| 9 | Coal running rate below 30% after 2035 | Nate and News1 report it. Annex says only that the rate will fall; full roadmap not read | Confirmed as press only | If the official figure is higher, allowed output rises |
| 10 | 705-711 TWh (2035); 847-885 TWh (2040) | Newsis 10 Nov 2025 and 29 Aug 2026 reporting: as cited | Confirmed | 705-711 predates the demand revision |
| 11 | Passed 20 Aug 2026; in force 16 Sep 2027; no end year; may keep a unit running | Vote 162 for; law.go.kr "시행 2027. 9. 16."; Art. 6(3) reserve or extended running; "2040" not in text | Confirmed | None |
| 12 | Sep 2026 cost 93.6 / 162.3 won; auction 15% to 50% | Kyunghyang (KPX data): fuel cost with carbon, as cited; 85% of power allowances still free. Ministry: 15/20/30/40/50 | Confirmed | Fuel cost only |
| 13 | East coast 20-30%; line June 2027 | EKN (Apr 2026): 20-30%. Ajunews (24 Dec 2026): now "30%대"; line "2027년 상반기(6월)" | Rate **differs** (newer figure); date confirmed | Slightly less room for extra output than 20-30% implies |
| 14 | No annual limit on coal generation or emissions | See below | Holds for coal; needs qualification | Important |

## Item 14: attempt to disprove

No annual coal generation or coal emissions limit was found in the roadmap release and annex, the special act, or searches on 연간 석탄발전량 상한, 석탄발전 총량제, 연도별 석탄발전 감축, 석탄 발전량 목표 and an English query. This is "not found", not proof; the full roadmap and any unpublished 12th-plan draft were not read.

Two facts the record misses:

1. **Yearly power-sector emission targets exist.** The April 2023 First National Carbon Neutrality Basic Plan (p.22, https://www.pcccr.go.kr/storage/board/base/2023/07/04/BOARD_ATTACH_1688433504249.pdf) sets 전환 (conversion) at 223.2 (2023), 218.4, 215.8 (2025), 211.8 (2026), 203.6 (2027), 189.9, 173.7, 145.9 Mt (2030). Carbon Neutrality Act Art. 9(3) requires an extra reduction plan within 60 days of the check report if a sector misses its yearly target. This is an all-fuel target with a duty to plan, not a dispatch cap. The 2025 power figure, 220.43 Mt, is above 215.8, but the sector definitions may differ; check the official compliance report before claiming a miss. Whether the 2023 path has since been revised was not checked.
2. **A coal cap existed before.** Public generators had a voluntary April-November cap from 2021; relaxed from 2022 and ended in 2024 with the single balancing market (KPX description, https://www.data.go.kr/data/15142382/fileData.do).

## Corrections needed

1. STATUS: replace "We did not find the yearly power figures" with the 2023 path; narrow the conclusion to "no annual limit on coal; a yearly all-fuel power target exists but does not cap dispatch".
2. Mention the ended voluntary cap.
3. Replace draft 11th-plan values with final ones (item 8) and rerun.
4. Use 170.8 TWh, or label 166 as KPX dispatch basis.
5. East coast: add the 24 December "30% range".
