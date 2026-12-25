# Second check of the treatment record: the three outlets hold, but one reported zero in January–September 2026, and the 87% furnace case is an upper edge that nothing confirms

25 December 2026. Second AI check of [TREATMENT.md](TREATMENT.md), without independent expert review. Nothing has been sent to anyone. **[S] means read only in search results.**

**What held.** The permit does show three outlets for treated adipic tail gas, on phases I, III and V. The arithmetic reproduces. The furnace route cannot be ruled out.

**What changed.**

- **By the plant's own reports, at most two catalytic units ran in January–September 2026.** The quarterly reports give DA051 zero emissions throughout, marked not running (未运行) in the first and third quarters. The 2026 ceiling falls from 34–38% to 23–25%. Its 2025 status is unknown.
- **The furnace case is wider: 59–87%, not "about 87%".** The top assumes that all 875 kt of growth since 2019 is phases V and VI. Documents support only 255 kt [S] and 400 kt.
- **The gas in question is probably the main N₂O stream.** This makes the furnace route more serious than the first note said.
- **The furnaces look large enough for phase VI alone, not clearly for both phases.** Phase VI in furnaces plus two catalytic units gives 52–54%.

**What could not be checked.** The three district documents. The site did not resolve in two tries, so all furnace wording is still [S]. No permit page or report gives N₂O, gas flow or running hours.

## Claims

| Claim | Verdict | Source read |
|---|---|---|
| DA110 and DA118 are N₂O decomposition outlets, on phases III and V | CONFIRMED | Plant permit, printed pp. 91, 94, 186 |
| DA051 also treats N₂O-bearing gas | CONFIRMED for the gas; destruction inferred | Permit p. 46: spent denitration catalyst from absorber tail-gas treatment on phases I, III and V only |
| Three units in 2026 | WRONG | Quarterly reports, 2026 Q1–Q3 |
| No N₂O outlet on phases II and VI | CONFIRMED | Permit outlet list and maps |
| Phase IV is an industrial-acid unit | NARROWED | Map pp. 185, 187 says "phase IV adipic unit"; its cancelled outlet says industrial acid |
| No N₂O limit on the permit | CONFIRMED, and N₂O need not be measured at these outlets | Permit pp. 67, 91, 94 |
| Capacity 755, 955, 1,355 kt for 2021, 2022, 2023–2025 | CONFIRMED | Annual reports 2021–2025 |
| 480 kt in 2019 | NOT CHECKED in an original | [S] |
| Catalogue: 46,200 t a year, at least 11,000 m³/h | CONFIRMED. The 180,000 t of acid is from the company's appraisal, not the catalogue | Ministry catalogue, PDF p. 56 |
| Gas from phases V and VI is sent to furnaces | NOT CHECKED in an original | [S] |
| It may be only a side stream | NARROWED: unlikely | See below |
| 87% destroyed if furnaces take it all | NARROWED to 59–87% | `treatment.py` |
| Recovery capacity 20 kt, then about 40 kt | NOT CHECKED again | – |

## Is it the main N₂O stream?

**Probably yes.** The ministry's catalogue says its unit takes "the N₂O-bearing tail gas of the nitrous gas absorber (亚硝气吸收塔) of the adipic acid unit". The 2019 approval uses nearly the same term, "nitrogen oxide absorber tail gas" [S]. The 2020 term, "nitrous acid recovery" (亚硝酸回收), is vaguer. But the permit's maps place the N₂O outlets at the recovery units (回收装置). An engineering firm's [patent](https://patentimages.storage.googleapis.com/eb/76/bc/a12c4b3690174b/CN111013382A.pdf) gives such gas at least 30% N₂O by weight.

## Could the furnaces take it?

| | m³ an hour, normal conditions |
|---|---:|
| Phase VI gas (400 kt of acid, 22–28% N₂O by volume) | 25,000–35,000 |
| Phases V and VI (655 kt) | 40,000–57,000 |
| Phases V and VI (875 kt) | 54,000–76,000 |
| DA015, implied by permitted tonnes | 27,000–40,000 |
| DA030, implied by permitted tonnes | 20,000–27,000 |

The implied flows divide yearly tonnes by the concentration limit and 8,000 hours, so they are rough. Each furnace is approved for 2,047 kg of liquid waste an hour [S]. That gives about 51–72 GJ an hour, against 44–49 to heat phase VI gas by 1,100 °C, and N₂O adds 25–28 of its own as it breaks down. **So one phase could fit on heat.** On volume it fits only if the tail gas replaces much of the combustion air.

## Weighing the furnace case

**For it:**

- The approvals name the main gas stream [S].
- The December 2025 impact report says recovery saves the energy of high-temperature decomposition [S]. That is the best sign of current practice.
- Both sister-company furnaces reported NOx in every month of January–September 2026.

**Against it:**

- For phase VI, the 2019 approval names only a flue-gas cleaning system [S], which would not destroy N₂O.
- Phase V has its own catalytic unit, which a working furnace would make unnecessary.
- DA015 nearly stopped in June 2026 (0.026 t of NOx against 2.7–4.9 in other months) while phase VI's hydrogen unit ran steadily.
- The filings we read describe only catalytic units.
- The slowest-wind [satellite](SATELLITE.md) reading allows 36–55% treated in April 2024 and 21–43% in September 2026.
- The [market total](CAP.md) allows 16% centrally and 70% generously.

**The first note overstated the furnace case's size and understated its plausibility for phase VI.** Two catalytic units is the best-documented case for 2026. Furnaces on phase VI is a serious open possibility. The 87% case needs every favorable assumption at once. It is still the only case that comes near the group's restated total, which needs about 95% if N₂O is counted.

**Strongest counter-argument to this check:** engineers who design a furnace for this gas size it for the job, and permitted tonnes say little about real flow. If the 2020 approval was built as written, both phases could be burned today. The satellite evidence is two passes with disputed winds.

## What would remain at 2025 output

| Case | N₂O left, Mt CO₂e a year | Share of 58.4 Gt |
|---|---:|---:|
| One appraised unit | 67–99 | 0.12–0.17% |
| Two | 55–87 | 0.09–0.15% |
| Three | 43–74 | 0.07–0.13% |
| Two, plus furnaces on phase VI | 32–54 | 0.05–0.09% |
| Furnaces on V and VI (655 kt), one or two old units | 23–46 | 0.04–0.08% |
| Furnaces on V and VI (875 kt), two old units | 10–16 | 0.02–0.03% |

Formation is 300–410 kt and warming 265–273. The three rows in [the brief](outreach/BRIEF.md) are arithmetically right.

## Corrections made

- **`TREATMENT.md`:** title, opening ranges, 2026 row, furnace column, satellite and city rows, phase IV wording, waste-table evidence, the furnace section and sources.
- **`treatment.py`:** two outlets in 2026, a lower size for phases V and VI, remaining emissions, implied flue flows and heat.
- **`treatment_units.csv`:** 2026 status of four rows.

## How it was checked

- **Read in the original:** the ministry [catalogue](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202502/W020250212331090431952.pdf) entry, the patent, capacity and treatment passages in five annual reports, and selected pages of both permits, found partly by machine reading of page images. Three quarterly reports each for the [plant](https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContentzxbg&dataid=aeb6647c72da48ef8c3cbeb0369de0fb) and the [sister company](https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContentzxbg&dataid=d15a23eb71bd4fddbbaf3722aef9e1d3), opened as public pages with no login. Annual reports and 2025 reports are not listed there.
- **Search results only:** all district documents, furnace waste capacity, phase V size, and 2024 monitoring of the outlets.
- **Calculated:** [`treatment.py`](treatment.py).
- **Unknown:** tonnes destroyed, hours, whether DA051 ran in 2025, and where phase II and VI gas goes. NOx at an outlet shows neither load nor N₂O destruction.
