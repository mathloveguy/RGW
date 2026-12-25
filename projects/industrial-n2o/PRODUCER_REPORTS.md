# Shenma's Scope 1 is too small to hold its adipic N₂O, and the abatement it states is about half of what its site forms; Hengli's total cannot be tested

25 December 2026, revised that night after the 2025 reports were read. AI check, without independent review. Nothing sent. **[S] means read only in search results.**

Does a producer's total count adipic N₂O? [Hualu's may](DEZHOU.md#what-the-companys-own-totals-imply), and [Huafon's](HUAFENG.md) earlier total may have.

## Shenma (600810)

**Shenma reports Scope 1 of 0.116 million tonnes CO₂e for 2025, down from 1.20 million for 2024 ([sustainability report](https://static.cninfo.com.cn/finalpage/2026-04-22/1225143117.PDF), p. 96). The 2025 figure is 0.5–0.6% of the N₂O its adipic lines formed, so the count almost certainly leaves that gas out.**

- **Formed in 2025:** 290,000 tonnes of adipic capacity ran at 95% ([annual report](https://static.cninfo.com.cn/finalpage/2026-04-22/1225143104.PDF), p. 32). At 270–300 kg a tonne that is 74–83 kt of N₂O, or 19.7–21.9 million tonnes CO₂e at 265.
- **What the count could hold:** all of it would be adipic N₂O only if every line were treated to about 99.4% and the group burned no fuel. The report gives no split by gas. It says key emitting units are verified (重点排放单位, p. 49) and that its boundary matches the annual report's.
- **The fall is not explained.** Scope 2 fell from 1.37 to 1.08 million tonnes. The "reduction" the table reports, 1,377,039 tonnes, is the difference between the two years' totals.
- **Stated treatment:** the Nylon Chemical company's unit "can cut 43,000 tonnes of N₂O a year, 11.6 million tonnes CO₂e" (每年可减排, pp. 3–4 and 49–50). This is a capacity, not a measured amount. It equals what lines 3–4 form at full output (162 kt × 265 kg), where the [credited unit](CHINA_ADIPIC.md) started on 25 May 2024. The registry's verified periods give 13,207 tonnes formed in 159 days, a rate of 30 kt a year, with 99.3% destroyed.
- **So the company's own figure covers 52–58% of what the site formed in 2025.** That it means lines 3–4 only is our inference from its size.
- **Lines 1–2** (128 kt) formed 33–36 kt if they ran like the rest. The [permit](PERMITS.md) gives them plain off-gas outlets and lists three N₂O production units. Recovery capacity of 9 kt [S] would leave 24–27 kt, or 6.3–7.3 million tonnes CO₂e, that no document we read accounts for; 12–15 kt if a planned 12 kt more was built.
- **Sales of recovered gas:** ¥29.3 million in 2025 and ¥26.6 million in 2024 to the [gas venture](SILENT_PLANTS.md) (annual report, pp. 77 and 274), with no tonnage.
- **2024:** 171,227 tonnes of refined acid ([2024 annual report](https://static.cninfo.com.cn/finalpage/2025-03-26/1222895769.PDF), p. 21) form 46–51 kt, or 12–14 million tonnes CO₂e. The firm surrendered 992,735 tonnes of carbon allowances (p. 257). If those cover CO₂ in the same count, 0.21 million tonnes remain, under 2% of formation.

**Strongest innocent explanation:** the count covers only verified units such as boilers, and treats process N₂O as outside it; and gas from lines 1–2 may go to a unit the permit does not name, as the site once had a UN-registered destruction project [S]. Neither a gap nor these figures proves venting. We did not find the 2024 sustainability report, so its wording on coverage is unread.

## Hengli (600346)

**No test is possible: a refinery and ethylene complex's emissions swamp any N₂O signal.**

| Mt CO₂e | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Scope 1 | 31.2 | 47.2 | 38.4 |
| CO₂ from purchased coal and gas | – | 22.7 | 25.6 |
| Rest | – | 24.5 | 12.9 |

Scope 1 is from the sustainability reports for [2024](https://static.cninfo.com.cn/finalpage/2025-04-17/1223111856.PDF) (pp. 39–40) and [2025](https://static.cninfo.com.cn/finalpage/2026-04-15/1225101158.PDF) (pp. 57–58). Neither splits it by gas. The 2025 report mentions "N₂O removal and cracking" among its measures (pp. 53–54) without a unit, plant or amount.

Its 300,000 tonnes a year of adipic capacity ([2025 report](https://static.cninfo.com.cn/finalpage/2026-04-15/1225101171.PDF), p. 15) would form 21–24 million tonnes CO₂e at full output, more than the 2025 rest but not the 2024 rest. Output, treatment and coal quality are unknown.

The [2024 report](https://static.cninfo.com.cn/finalpage/2025-04-17/1223111836.PDF) (p. 21) describes an N₂O catalyst in the **nitric acid** workshop: 0.275 tonnes an hour, 682,000 tonnes CO₂ a year. That matches 8,000 hours at 310. We found no statement on adipic N₂O.

## How it was checked

- **Read by the lead in saved copies of the originals:** Shenma's 2025 sustainability report (the Scope table, both statements of 43,000 tonnes, the boundary wording) and 2025 annual report (capacity and use; both related-party tables); Hengli's Scope 1 lines for 2023–2025.
- **Read by an AI agent, not re-read:** Hengli's N₂O sentence and its report boundaries. The agent took Shenma's two sales columns for 2025 and 2024; they are the 2025 forecast and the 2025 amount, and the notes table gives the years.
- **Earlier:** the annual reports at the pages cited; Hengli coal and gas use, p. 35. [Hengli's 2025 split](https://m.sohu.com/a/1022247796_115377) is a third-party summary [S].
- **How the reports were found:** web search missed several. The agent found them by trying neighbouring announcement numbers on the exchange's public file host.
- **Calculated:** [`dezhou.py`](dezhou.py). Coal is assumed 60% carbon; adipic acid forms 270–300 kg of N₂O a tonne. The Shenma figures above are 290 × 0.95 × 0.27–0.30, split 162 to 128 by line capacity.
