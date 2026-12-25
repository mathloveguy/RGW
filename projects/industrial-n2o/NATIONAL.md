# On public records, China's adipic acid plants released an estimated 440–715 kt of N₂O in 2025, or 255–390 kt if an unconfirmed furnace route works fully

25 December 2026. AI calculation from public documents, without independent review. Nothing has been sent to anyone. **[S] means read only in search results.**

**These are calculations, not measurements.**

| Reading | Year | Destroyed, kt | Released, kt | Mt CO₂e | Kept out of the air | Chongqing's share of release |
|---|---|---:|---:|---:|---:|---:|
| **A.** Documented | 2024 | 46 | 626–722 | 166–191 | 6–7% | 47–49% |
| | 2025 | 80–143 | 551–715 | 146–189 | 10–21% | 51–58% |
| **B.** Named or credited units at design size | 2024 | 88–159 | 517–680 | 137–180 | 11–23% | 44–52% |
| | 2025 | 166–257 | 441–629 | 117–167 | 21–36% | 52–64% |
| **C.** B plus Chongqing furnaces, most favorable | 2024 | 280–358 | 347–459 | 92–122 | 40–48% | 21–25% |
| | 2025 | 374–471 | 255–392 | 68–104 | 51–63% | 26–35% |

CO₂e uses 265 (273 gives 3% more). Gas formed, at 270–300 kg a tonne: 672–768 kt in 2024, 694–795 in 2025.

## What each reading counts

- **A.** One Chongqing unit at its [appraised 46.2 kt](TREATMENT.md), a design figure. For 2025, also three [credited lines](CHINA_ADIPIC.md): 34 kt verified within the year, or 96 kt if their verified average held from the day the equipment started (Shenma 25 May 2024, Zhonghao 5 January 2025, Haoyuan 3 April 2025). Nothing is verified for 2024.
- **B.** Two Chongqing units (70–92 kt); the third outlet was reported at zero in [2026](PERMITS.md). Credited lines run at that average, or at line capacity. Taiyuan's unit has no published size: we count from 0 to all gas from its 140 kt line [S]. Liaoyang (all zeros) and Shandong Haili (stopped) are excluded.
- **C.** Furnaces take all gas from Chongqing phases V and VI, plus one catalytic unit: 262–307 kt. [Nothing confirms this route](TREATMENT_VERIFY.md).

**Gas recovered for sale is not counted as destroyed.** [Hualu in Dezhou](DEZHOU.md) recovered 20.5 kt in 2025; we found no 2024 figure. Adding recovery capacity at Chongqing and Shenma gives up to 67 kt nationally [S], but actual sales are unpublished. Some uses release it.

## Output, Mt

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main | 1.51 [S] | 1.55 | 1.89 | 2.00 | 2.30 | 2.56 | 2.57 |
| Range | 1.43–1.59 [S] | 1.51 [S]–1.56 | 1.87 [S]–1.91 | 1.79 [S]–2.00 | 1.74–2.53 [S] | 2.49–2.56 | 2.57–2.65 |

Main figures from 2020: China's UN report and Huafon's annual reports.

## Against published figures

**The [2025 budget](TOPDOWN.md) looks as if none of the growth is treated.** Output in 2024 was about 710 kt above the 2019–23 mean. At the default 300 kg that is 213 kt (171–268 across the output ranges), against the budget's 234.5 ± 28.4. At the 242 kg in China's inventory it would be 172. This is an inference: we have not read its supplement.

**Whether the rise is real depends on the reading.** Against a 2019–23 mean at the inventory's factor (448 kt), 2024 is 178–274 kt higher in A and 69–232 in B. In C it lies between 101 lower and 11 higher. The budget's rise fits A, sits just above B, and does not fit C.

**China's inventory gives 457 kt for 2021, with 10–19% kept out.** Our 2024 release is higher in A and B, similar or lower in C.

**A satellite preprint fits our Dezhou row.** [Its abstract](https://doi.org/10.2139/ssrn.7605304) reports a mean of 13.6 t an hour over six passes at an unnamed Dezhou facility. If that is Hualu, formation less recovery gives 12.3–13.9 over a full year. Six passes are not a yearly mean.

## What would narrow it most

**The tonnes of N₂O destroyed at Chongqing Huafeng in one year, including any burned.** Going from A to C there shifts 2025 by 261 kt; the formation factor shifts it by 77, other treated lines by 68, output by 24.

## Strongest counter-argument

**Silence is not venting.** Shandong Haili's flare (up to 68 kt), Liaoyang (42) or Chongqing's third unit (46) may have run in 2024–2025, and Hengli and others may burn gas unrecorded.

**It can also err the other way.** Units can stand idle, so even A is no ceiling. B's top needs 665 of the 731–811 kt of acid left after Chongqing and Hualu. Output by plant is mostly unknown, and the 2026 reports show NOₓ, not N₂O.

## How it was checked

- **Read in the original:** output in Huafon's 2021–2025 and Hualu's 2025 annual reports; start dates in three project reports; main text of the [budget](https://doi.org/10.1093/nsr/nwag658) and [2020 inventory](https://doi.org/10.1093/nsr/nwad285), through PubMed Central.
- **Calculated:** [`national.py`](national.py), which lists all sources, including our notes.
- **Not used:** a 3.0 Mt forecast for 2025 and trade-model figures of 2.0–2.3 Mt for 2024 [S].
