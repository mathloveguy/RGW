# How much N₂O did Hualu Hengsheng release in 2025?

**The public reports give recovery, not a separate emissions total.** Hualu Hengsheng (Shanghai 600426) reports about 20,530 tonnes of N₂O recovered for sale. Its [2025 ESG report, PDF pp. 29–30](https://static.cninfo.com.cn/finalpage/2026-03-31/1225051462.PDF#page=29) identifies nitric and adipic acid as sources. It reports 50.270 million tonnes CO₂e in Scope 1 and 1.858 million in Scope 2 across the company. No plant split or separate mass of emitted N₂O was found. The report says verification was planned for the second half of the year. We have not verified a later reconciliation.

The most useful missing records are **the industrial N₂O row in [Appendix Table 1](https://www.gov.cn/gzdt/att/att/site1/20131104/001e3741a2cc13e13f1c04.pdf#page=33) and the underlying [Tables 5 and 6](https://www.gov.cn/gzdt/att/att/site1/20131104/001e3741a2cc13e13f1c04.pdf#page=37)** of the chemical inventory guide the company cites. These separate nitric and adipic acid, production, formation factors, removal efficiencies and equipment use. Check the verified inventory for those fields, the conversion factor used and the split between sites.

## What the plant records add

The [2025 annual report, PDF pp. 25–26](https://static.cninfo.com.cn/finalpage/2026-03-31/1225051474.PDF#page=26) lists 526,600 tonnes/year of adipic acid capacity at 89.96% utilization. Their product implies about **473,729 tonnes** for the company. The adjacent 500,000-tonne dibasic acid row is a different product.

The [Dezhou environmental acceptance report, pp. 5 and 17](https://www.hl-hengsheng.com/GSGG/2025-04-24/35ec7433-6469-4e1b-9870-d0462266662c.pdf#page=17) locates a 200,000-tonne/year nitric oxidation line beside the existing D site. [Pages 35–37](https://www.hl-hengsheng.com/GSGG/2025-04-24/35ec7433-6469-4e1b-9870-d0462266662c.pdf#page=36) describe N₂O in the reactor gas and three NO₂ absorbers. [Pages 63–67](https://www.hl-hengsheng.com/GSGG/2025-04-24/35ec7433-6469-4e1b-9870-d0462266662c.pdf#page=63) recommend exploring N₂O control and identify washing, selective catalytic reduction and stack P1. NOₓ controls alone do not quantify N₂O removal. The corporate recovery case describes gas sent to a recovery unit after absorption. It does not identify the lines supplying that unit. The plant's discharge permit names three oxidation outlets (DA071, DA094, DA214), none mentioning N₂O; all reported NOₓ in January–September 2026 ([permits](PERMITS.md)). Two satellite preprints report N₂O plumes at Dezhou, the second on six passes with a mean of 13.6 tonnes an hour (abstract only; [satellite note](SATELLITE.md)). Reconcile the P1 path, recovery inlet, bypass and outlet before assigning the 20,530 tonnes to a particular line.

## A conditional mass balance

Use the production proxy above. Attribute all reported recovery to that production and assume no other sinks. The residual would be gas formed less recovered product. These are scenarios, without nitric acid emissions, other destruction or later product use.

| N₂O formed per tonne of acid | Formed, kt | Recovered share | Remaining, kt | Remaining at 265, Mt CO₂e | At 310, Mt CO₂e |
|---|---:|---:|---:|---:|---:|
| 220 kg | 104.22 | 19.7% | 83.69 | 22.18 | 25.94 |
| 291 kg | 137.86 | 14.9% | 117.33 | 31.09 | 36.37 |
| 300 kg | 142.12 | 14.4% | 121.59 | 32.22 | 37.69 |

The first two factors are observations at [other plants](CHINA_ADIPIC.md). The last is the [guide's default for nitric oxidation, pp. 24–25](https://www.gov.cn/gzdt/att/att/site1/20131104/001e3741a2cc13e13f1c04.pdf#page=24), applied here to all output as a sensitivity. Company-specific factors and routing could differ. At 90% efficiency on the gas **entering** a recovery unit, 20,530 tonnes of product would imply 22,811 tonnes entering it, only 16–22% of modeled formation. A high equipment efficiency can coexist with low coverage. Sale also leaves the eventual fate of the gas unresolved.

The ESG example equates recovery to 5.4407 million tonnes CO₂e, implying about **265** per tonne. The [cited guide, pp. 17–18](https://www.gov.cn/gzdt/att/att/site1/20131104/001e3741a2cc13e13f1c04.pdf#page=17) gives **310**. Applying these two factors to identical modeled gas changes the comparison by 3.77–5.47 million tonnes CO₂e. The example does not identify the factor in the Scope 1 inventory. This difference alone establishes no reporting error.

## Why an overpass cannot settle the annual total

The [satellite study](https://arxiv.org/html/2610.07542) puts the Dezhou source at 19.6 t/h (range 17.7–21.2) on 9 August 2026. It also gets 19.2 t/h from one averaged picture of four EMIT days between June 2025 and May 2026, with no range given. It identifies the city, without naming the operator. Even at design capacity, 300 kg/t spread evenly across 8,760 hours gives 18.03 t/h before recovery. Capacity is an annual rating, not an hourly ceiling.

Extending 19.6 t/h to a full year would give 171,696 tonnes, or 45.50 Mt CO₂e at 265 and 53.23 Mt at 310. The latter exceeds the entire 2025 direct total. The time periods, boundaries and factor differ. The earlier full-output comparison cannot establish an annual emissions share or an upper bound. Seek actual operating hours, line output and stack measurements on the observation dates.

## Reproduce

Run `python3 -I dezhou.py` in this directory. [Calculation](dezhou.py) also retains the earlier full-design comparison with [Chongqing](CHONGQING.md). All four linked Chinese PDFs were downloaded and checked with layout-preserving text extraction. Page references count PDF pages. AI check on 23 December 2026, without external review or contact.
