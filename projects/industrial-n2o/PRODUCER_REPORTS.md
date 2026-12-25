# Shenma's total, read only in search results, has room for little adipic N₂O; Hengli's cannot be tested

25 December 2026. AI check, without independent review. Nothing sent. **[S] means read only in search results.**

Does a producer's total count adipic N₂O? [Hualu's may](DEZHOU.md#what-the-companys-own-totals-imply), and [Huafon's](HUAFENG.md) earlier total may have.

## Shenma (600810)

**Shenma's Scope 1 of 1.20 million tonnes CO₂e for 2024 [S] is at most about a tenth of what its adipic N₂O would be if untreated, consistent with incomplete coverage or with most gas being treated or recovered.**

- **Output:** 171,227 tonnes of refined adipic acid ([annual report](https://static.cninfo.com.cn/finalpage/2025-03-26/1222895769.PDF), p. 21). Page 38 gives 290,000 at full use. The lower figure forms 46–51 kt of N₂O, or 12–14 million tonnes CO₂e at 265.
- **Room left:** the firm surrendered 992,735 tonnes of carbon allowances (p. 257). If they cover CO₂ in the same Scope 1 and year, 0.21 million tonnes remain, about 790 tonnes of N₂O, under 2% of formation.
- **Treatment:** the [credited unit](CHINA_ADIPIC.md) covers lines 3–4 only, from 25 May 2024. The [permit](PERMITS.md) lists three N₂O production units, which may recover gas from lines 1–2; how much is unpublished.

**Strongest innocent explanation:** the count covers "main emitting enterprises" (主要排放企业) [S], perhaps without the adipic plant, or covers CO₂ only; or recovery and treatment remove most of the gas. We have not read the [report](https://money.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?stockid=600810&id=11249001) itself. Neither a gap nor this figure proves venting.

## Hengli (600346)

**No test is possible: a refinery and ethylene complex's emissions swamp any N₂O signal.**

| Mt CO₂e | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Scope 1 [S] | 31.2 | 47.2 | 38.4 |
| CO₂ from purchased coal and gas | – | 22.7 | 25.6 |
| Rest | – | 24.5 | 12.9 |

Its 300,000 tonnes a year of adipic capacity ([2025 report](https://static.cninfo.com.cn/finalpage/2026-04-15/1225101171.PDF), p. 15) would form 21–24 million tonnes CO₂e at full output, more than the 2025 rest but not the 2024 rest. Output, treatment and coal quality are unknown.

The [2024 report](https://static.cninfo.com.cn/finalpage/2025-04-17/1223111836.PDF) (p. 21) describes an N₂O catalyst in the **nitric acid** workshop: 0.275 tonnes an hour, 682,000 tonnes CO₂ a year. That matches 8,000 hours at 310. We found no statement on adipic N₂O.

## How it was checked

- **Read:** the annual reports at the pages cited; Hengli coal and gas use, p. 35.
- **Read only in search results:** all Scope 1 figures. [Hengli's 2025 split](https://m.sohu.com/a/1022247796_115377) is a third-party summary.
- **Calculated:** [`dezhou.py`](dezhou.py). Coal is assumed 60% carbon; adipic acid forms 270–300 kg of N₂O a tonne.
