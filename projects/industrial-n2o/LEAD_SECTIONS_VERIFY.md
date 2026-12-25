# The figures in both lead sections hold; some inferences from them were too strong and are now narrowed

25 December 2026. Second AI check, without independent review.

## China's inventory ([Huafeng section](HUAFENG.md#what-chinas-national-inventory-implies-for-2021))

| Claim | Verdict | Evidence |
|---|---|---|
| 99.8 and 121.1 Mt CO₂e; output 1.554 and 1.889 Mt | Confirmed, both from the report | [Report](https://unfccc.int/sites/default/files/resource/The%20People%E2%80%99s%20Republic%20of%20China%20First%20Biennial%20Transparency%20Report%20on%20Climate%20Change.pdf), Tables 1-20, 1-21; output from think-tank and public information |
| Technology-type factors; ±14.1%; N₂O at 265 | Confirmed; ±14.1% is for this category's emissions | pp. 43, 45; Table 1-5 |
| 242 kg; 81% of default | Confirmed | Division |
| Four-fifths of gas formed released | Conditional on 300 kg formed | 90% at 270 kg |
| At least 116 kt, about half | Arithmetic holds if the inventory is right | 457 − 1,138 × 0.30; 751 is capacity × utilisation |
| Least is 13% | Not a floor | About 8% with others at 330 kg |
| 48, 59.7, 66.7 Mt; second report approved 15 October | Confirmed | Arithmetic; [ministry page](https://www.mee.gov.cn/ywdt/hjywnews/202610/t20261016_1183130.shtml) |

**Strongest objection:** the bound subtracts from a modelled total. Its factors come from unpublished surveys, so an error in them or in national output moves the plant's floor, possibly beyond the stated ±14.1%.

## Dezhou energy cross-check ([section](DEZHOU.md#what-the-companys-own-totals-imply))

| Claim | Verdict | Evidence |
|---|---|---|
| Conversion factors; 8.3–8.9 and 6.9–7.8 Mtce | Confirmed as conventions and arithmetic | [`dezhou.py`](dezhou.py) |
| Some coal is bought outside the raw-coal line | Withdrawn | 26.5–28.4 GJ/t would explain all; benzene might be counted |
| At most 23–25; at least 26–27 or 31–32 | Conditional | All feedstock counted, no energy sold netted off, bituminous factor |
| 68–97% with nothing destroyed | Wrong wording | It is after reported recovery; with none, 58–82% |
| Fuel only: 10–12 Mt coal; remainder 5–14 | Remainder now 5–16 | 14 omitted the higher power conversion |
| Standard counts feedstock energy | Unconfirmed | Text not reached; [national targets exclude it](https://www.ndrc.gov.cn/xxgk/zcfb/tz/202211/t20221101_1340642.html), read only in search results |

**Strongest objection:** the company may follow the 2022 exclusion, or count only some feedstock. Then the high remainder is unsupported. Totals do not show venting either way.
