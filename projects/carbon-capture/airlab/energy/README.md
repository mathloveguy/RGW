# Energy bought at the plant meter

Use **$85.10/MWh** for a 2025 U.S. industrial retail screen and **$127.60/MWh** for the mainland Korean load below with recoverable VAT. These values measure purchased power. Budget plant-side substations, grid connection, transformers, losses behind the meter, financing, maintenance and outages separately. A customer-specific offer would supersede these inputs.

| 2025 case | USD/MWh | kWh for $5 | Reversible compression, $/t | Reversible separation and compression, $/t |
|---|---:|---:|---:|---:|
| U.S. industrial average | 85.10 | 58.75 | 5.28 | 16.34 |
| New Mexico industrial average | 58.50 | 85.47 | 3.63 | 11.23 |
| Korea industrial sales benchmark | 127.97 | 39.07 | 7.93 | 24.57 |
| Korea B III, 90% uptime | 127.60 | 39.19 | 7.91 | 24.50 |
| Same, cash including VAT | 139.99 | 35.72 | 8.68 | 26.87 |
| Same, lowest-cost 90% of hours, VAT recovered | 120.39 | 41.53 | 7.46 | 23.11 |

The [project's reversible calculation](https://github.com/mathloveguy/RGW/blob/3e200e0bba13389048f56b860a5fd02595e6b52e/projects/carbon-capture/sky/physics/minimum.csv#L47) gives 61.9910 kWh/t for pure CO₂ from 1 atm to 15 MPa at 25 °C. Separating dry 420 ppm air at 74.5% recovery raises the total to 191.9732 kWh/t. At price P in USD/MWh the energy charge is P × kWh/t ÷ 1,000. The entire $5 buys this reversible service only at **$26.05/MWh or less** when electricity supplies all the work. Compression alone requires ≤$80.66/MWh. The calculation is per tonne of atmospheric CO₂ delivered, before process emissions. Other outlets, heat engines, chemical gradients and environmental inputs require their own exergy and cost balances.

## Price basis

All prices use nominal 2025 USD and [Federal Reserve G.5A](https://www.federalreserve.gov/releases/g5a/20260105/) annual average 1,421.3963 KRW/USD. Reprice other costs to the same year before aggregation. Annual government tables may roll forward.

* [U.S. EIA Electric Power Annual, Table 2.4](https://www.eia.gov/electricity/Annual/table.php?t=epa_02_04.html) gives 8.51 cents/kWh across the electric industry. In [Table 2.10](https://www.eia.gov/electricity/annual/html/epa_02_10.html), New Mexico has the lowest 2025 state industrial average at 5.85, followed by Oklahoma at 6.14 and Louisiana at 6.18. These sales-weighted prices already reflect generation, network service, taxes and fees through [retail revenues](https://www.eia.gov/tools/faqs/faq.php?id=507). Avoid adding another generic demand or delivery charge. Actual contracts can lie outside the range of state averages.
* [KEPCO's 2025 industrial average](https://www.kepco.co.kr/home/esg/esgdata/entire/conts.do) is 181.90 KRW/kWh. Compare this sales figure with the supply part of the following calculation. The aggregate covers heterogeneous loads.

## A steady load in Daejeon or Chungcheong

Assume eligibility for industrial Eul at [154 kV](https://cyber.kepco.co.kr/ckepco/front/jsp/CY/D/C/CYDCHP00104.jsp), 50 MW on, zero off, 50 MW billed each month, 90% operation within each time band. This gives 394,200 MWh/year. Assume no reactive adjustment, exceptional discount, penalty, standby draw or startup peak. Verify eligibility and meter data before selecting the tariff.

1. Apply [KEPCO Appendix 3](https://cyber.kepco.co.kr/ckepco/front/jsp/CY/D/C/CYDCHP00403.jsp) to the [2025 calendar](https://astro.kasi.re.kr/kor/life/post/calendarData?search_year=2025). Count Sundays and ordinary holidays as off-peak, excluding one-off temporary holidays. Other Saturdays use intermediate prices during weekday peak hours. Before outages, the year has 4,602 off-peak, 2,682 intermediate and 1,476 peak hours.
2. Compare all three high-voltage B options using the [January tariff, item 10](https://data.cmpi.or.kr/program/board/2025.01.01%20%EC%8B%9C%ED%96%89.pdf) and [KEPCO table reproduced by Incheon Education Office, p. 86](https://www.ice.go.kr/upload/people/na/bbs_1656/2025/11/eb415349116a398231afa18b853d3308.pdf#page=90). Option III minimizes this bill. At 8,190 KRW/kW-month, demand adds 12.466 KRW/kWh to the time-weighted energy rate of 149.712.
3. Add climate and fuel charges of 9 and 5 KRW/kWh ([KEEI first half](https://kesis.keei.re.kr/boardDownload.es?bid=0019&list_no=2401&seq=1#page=19), [second half](https://kesis.keei.re.kr/pdfOpen.es?bid=0019&list_no=2485&seq=1#page=15)). Supply totals 176.178 KRW/kWh. Apply the [electricity fund levy](https://www.mafra.go.kr/bbs/home/792/578004/download.do#page=1) to monthly supply at 3.2% through June and 2.7% from July. Net cost reaches 181.366 KRW/kWh. Add [10% VAT](https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7693&mi=2272) on supply separately for a cash bill of 198.984 KRW/kWh, ignoring invoice rounding.

The optimistic dispatch case selects the 7,884 cheapest hours including levy, holding maximum power and billed demand fixed. Exchanging a selected expensive hour for a cheaper unused one lowers cost until this ordering is reached. This grants costless starts and perfect foresight. The 2025 $97.40/MWh minimum marginal hour excludes demand and cannot supply a steady load.

**Later tariff sensitivity.** Reprice the same flat 2025 profile for a full year with [KEPCO's April 2026 changes](https://www.kepco.co.kr/KEPCO_FILE/html/2026_08/issue.html). Add 5.1 KRW/kWh off-peak and subtract 16.9 in summer/winter peaks or 13.2 in other peaks. Moving three weekday peak hours leaves flat consumption unchanged. Halve the energy term from 11 to 14 on March–May and September–October weekends and holidays. The result is $126.82/MWh. Also granting every kWh the [ministry design's maximum central-region relief](https://www.mcee.go.kr/home/web/board/read.do?boardId=1886260&boardMasterId=939&menuId=10598) of about 15 KRW before levy gives $115.96/MWh. Both are counterfactuals with 2025 FX and other charges fixed. The regional proposal establishes no specific Daejeon entitlement.

**Can a flexible plant buy only the discounted hours?** In this favorable overlay there are 153 such hours, 1.75% of the year. Across B options the cheapest ordinary energy rate becomes 125.9 KRW/kWh. Even ignoring demand charges, granting the full regional cut and using the lower levy year-round, the best discounted rate is (125.9 ÷ 2 + 14 − 15) × 1.027, or $44.76/MWh. The corresponding floor in other hours is $90.24/MWh. At 7,884 equivalent full-load hours, the average must be at least (153 × 44.76 + 7,731 × 90.24) ÷ 7,884 ≈ **$89.36/MWh**. That alone puts reversible electric compression at ≥$5.54/t to rounding. Even at the single cheapest hour, paying for all 191.97 kWh/t costs ≥$8.59/t. These bounds assume the stated grid tariff and a limit on instantaneous purchased power.

## Gas and emissions

| Industrial gas | USD/GJ fuel | USD/GJ useful at 85% HHV | USD/MWh heat |
|---|---:|---:|---:|
| U.S. 2025 | 4.57 | 5.38 | 19.36 |
| Seoul 2025 provisional | 13.51 | 15.89 | 57.21 |
| Daejeon, April 1 only | 15.44 | 18.16 | 65.39 |

* [U.S. gas](https://www.eia.gov/dnav/ng/ng_pri_sum_a_EPG0_PIN_DMcf_a.htm) costs $5.00 per thousand ft³ for [on-system sales including delivery, demand and taxes](https://www.eia.gov/naturalgas/monthly/pdf/table_22.pdf#page=5). Divide by [1.037 MMBtu](https://www.eia.gov/dnav/ng/NG_CONS_HEAT_DCU_NUS_A.htm) × [1.055056 GJ/MMBtu](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9).
* [KEEI Monthly Energy Statistics, Table 7.3, p. 91](https://kesis.keei.re.kr/pdfOpen.es?bid=0013&list_no=2572&seq=1#page=103) gives Seoul industrial gas at 19.2 KRW/MJ before VAT. Use as an annual proxy. The [Korea City Gas Association table](https://www.goe.go.kr/resource/goe/na/bbs_2675/2025/10/7dae9f65-08e0-43ad-9333-1add06d6f720.pdf#page=352) shows Daejeon at 21.9450 versus Seoul at 21.3287 KRW/MJ on April 1. Confirm [local monthly tariffs](https://www.data.go.kr/data/15157367/fileData.do), taxes and calorific basis for an actual site. Assume gross heating value and 85% conversion. Price boiler, piping, losses, maintenance and water separately.

Use common 2023 operating-emissions scenarios. [EPA eGRID Table 1](https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.pdf#page=2) gives 770.9 lb CO₂e/MWh and 4.2% losses, or 770.9 × 0.45359237 ÷ 0.958 = **365.0 kg CO₂e/MWh delivered**. [Korea's ministry](https://www.me.go.kr/home/web/board/read.do?boardCategoryId=&boardId=1829260&boardMasterId=1&decorator=&maxIndexPages=10&maxPageItems=10&menuId=286&order=DCREATE_DATE&orgCd=&pagerOffset=50&searchKey=title&searchValue=) reports **417.3** on a consumption basis. No further loss adjustment applies. Both are national averages. Site-specific marginal emissions and upstream life-cycle impacts require separate evidence.

[EPA Tables 1 and 11](https://www.epa.gov/system/files/documents/2025-01/ghg-emission-factors-hub-2025.pdf) imply (53.06 + 0.001 × 28 + 0.0001 × 265) ÷ 1.055056 ÷ 0.85 = **59.23 kg CO₂e/GJ useful** from gas combustion. Use this U.S. proxy provisionally in both locations. Include upstream methane separately and exclude fuel-derived CO₂ from atmospheric tonnes credited.

Run `python3 -B delivered.py` with the standard library to regenerate [monthly bills](korea_months.csv), [annual bills](korea_bills.csv), [power scenarios](prices.csv), [heat](heat.csv) and [grid factors](grid.csv).
