# How much domestic methane could a recovery retrofit reach?

**Do not book the 19.26 Mt CH₄/year domestic residual as a plant opportunity.** Test concentrated shared sources first. If half of all residual solid waste emissions are eliminated and industrial wastewater earns zero extra credit, **6.379 Mt/year** of the [16.273 Mt/year gap](../residual/) still needs to come from domestic sources. Even giving every existing sewer connection a high-emitting aerobic plant and treating every unclassified source as accessible leaves only **3.10 Mt/year** in that category before losses. This is one deliberately favorable allocation. It is not a universal physical bound.

## Where the mass might be

Hold each of the [22 regional domestic totals](../residual/areas.csv) fixed. Weight 2024 sanitation pathways by relative methane production and vary the assumed mix. These are alternative divisions of the same **2050** post-control inventory. None measures a specific facility, predicts 2050 infrastructure or establishes a recoverable fraction.

| Alternative weights | Central treatment | Septic | Latrines and other improved | Discharge and diffuse proxy | Untyped |
|---|---:|---:|---:|---:|---:|
| Dry pits, treated sewer proxy | 0.456 | 12.034 | 2.873 | 3.770 | 0.125 |
| Wet pits, same sewer proxy | 0.278 | 6.922 | 10.013 | 1.919 | 0.125 |
| All current sewer connections reach plants, high aerobic factor | 2.977 | 13.729 | 2.251 | 0.176 | 0.125 |
| Same connections, shallow lagoon factor | 5.110 | 11.964 | 1.912 | 0.146 | 0.125 |
| High aerobic factor, also connect a quarter of non-sewer users | 5.922 | 11.292 | 1.763 | 0.156 | 0.125 |

Mt CH₄/year. [All cases and thresholds](scenarios.csv) · [Regional splits](geography.csv) · [Population inputs by group](population.csv).

* In the dry case, the groups Africa, India and SouthEastAsia account for 3.05, 3.79 and 2.46 Mt/year of septic emissions. Their plant allocations are 0.121, 0.034 and 0.016 Mt/year. A measured local split would matter more than a more precise removal efficiency.
* Even granting all plant and untyped mass to an intervention, at 80% net effectiveness it must **also reach 61.4% of septic emissions** in the dry case or over 100% in the wet case if solids deliver half. Alternatively, without septic work the annual weighted plant factor would need to reach **0.433** at 80% effectiveness with every existing sewer routed to treatment and the most favorable competing weights below. Compare 0.09 for the high aerobic sensitivity. These screens do not count interventions on the same water twice.
* The ceiling for an eligible site is the lesser of independently established post-control emissions and the extra methane destroyed after accounting for gas otherwise oxidized, recovered, flared or diverted. Exclude unidentified point sources, planned upgrades, unaffected emissions and methane lost through new outlets. The [dissolved gas test](../water/) also charges for the energy required to recover it.

## Two independent checks

**National inventory.** [India's first transparency inventory, category 5.D.1](https://unfccc.int/sites/default/files/resource/NID_BTR1_INDIA.pdf#page=69) reports 781 Gg of domestic CH₄ for [2022](https://unfccc.int/sites/default/files/resource/BTR1_INDIA.pdf#page=49). Native GAINS historical emissions give 4,239 Gg that year, 5.43 times as much. The underlying methods and boundaries need reconciling. As a sensitivity only, multiply India's 2050 mass by 781/4,239 and leave the requested target and every other region unchanged. Its 4.936 Mt becomes 0.909 and the domestic total drops to 15.231. The required dry-case septic reach rises to 83.0%. No credit is earned by revising an inventory.

**Household scale.** A [study of eight septic systems](https://pubmed.ncbi.nlm.nih.gov/21381675/) found 10.7 g CH₄/person-day at vents. At this rate, 80% recovery with complete use and destruction would require 2.042 billion people to supply the remaining 6.379 Mt. For context, summing all nonmissing septic entries in [WHO/UNICEF JMP](https://washdata.org/data/downloads) gives 1.959 billion people in 2024, with another 0.208 billion in reporting areas missing this field. This comparison does not predict future access. Using [a Vietnamese study's 11.92 g/person-day at the first compartment](https://pubmed.ncbi.nlm.nih.gov/33403851/) instead gives 1.833 billion. These small studies have different measurement boundaries. Do not add their results.

At 10.7 g, four people, 80% saleable recovery, [50 MJ/kg lower heating value](https://netl.doe.gov/projects/files/GasFlareTechnologyAssessmentandR%26DRecommendations_032924.pdf#page=23) and an illustrative $18/GJ, gross fuel value is **$11.25 per year**. At 10% over ten years, maximum installed cost is **$69 per household before any operating expense**. The [calculation](septic.csv) assumes all that fuel displaces purchases without conditioning, delivery or verification costs. Require an additional paid service or economies of common collection before considering household equipment.

## How the sensitivity works

1. Use 2024 national percentages from the raw san sheet of the [2025 JMP Household World file](https://washdata.org/data/country/WLD/household/download). Sum population times each facility share within the disjoint [proxy country lists](members.csv). These lists approximate GAINS geography and exclude some territories. They are not a JMP regional aggregation. Of 8.036 billion people represented, 7.840 billion have all three facility shares. Reserve each group's missing fraction as untyped emissions proportional to population. See [JMP methods](https://washdata.org/report/jmp-2025-wash-households-launch#page=122).
2. Use AU–AW for latrines/other, septic and sewer connections including shared facilities. AS is safely treated wastewater excluding shared facilities. It is a deliberately narrow proxy for treatment. When AS is missing use zero known treated, leaving 128 million sewer users with missing treatment data outside that proxy. The all-sewer cases route every connection to a plant. Enter septic and latrine users only once. Assign everyone remaining to an unresolved discharge or diffuse category. This does not mean all residual users discharge to water.
3. Assume equal organic loads per person within each group. Multiply pathway populations by relative weights informed by [IPCC 2019 Refinement, volume 5, tables 6.3 and 6.6B](https://www.ipcc-tfi.iges.or.jp/public/2019rf/pdf/5_Volume5/19R_V5_6_Ch06_Wastewater.pdf#page=20). Use 0.03 central aerobic, 0.50 septic, 0.10 dry family pit or 0.70 wet pit, 0.11 discharge proxy. Include 15% of treated load in downstream discharge potential. In all-sewer cases use 0.09 central or 0.20 lagoon, 0.40 septic, 0.05 pit and 0.004 discharge. Also test the reverse extreme in code. Normalize within group to its residual. This is a stress test of pathway shares, **not** an IPCC emissions inventory. It omits actual technology and sludge mixes, local water tables, uneven load, sewer leakage and future system changes beyond the stated switch.
4. Compare candidate removal with residuals only. Values above one in septic_reach_at_80pct indicate insufficient mass. Other cases still require independent access, viable sales, sustained operation and a demonstrated net reduction. The minimum share for solids assumes complete removal of plant and untyped emissions, with no septic, pit or industrial wastewater credit.

Run from this directory with Python 3.12 and openpyxl. Use the gains.xlsx in [the inventory reproduction steps](../residual/README.md#reproduce-the-screen). The script checks the two input hashes and reconciles against [the prior research totals](../residual/). If the JMP link changes release, verify the schema and year before updating the hash.

```sh
curl -fLsS 'https://washdata.org/data/country/WLD/household/download' -o "$work/jmp.xlsx"
python3 access.py "$work/jmp.xlsx" "$work/gains.xlsx" "$work/access"
```

Research only. Derived GAINS tables and results retain CC BY-NC-SA per [Höglund-Isaksson et al., IIASA GAINS v4.1c](https://doi.org/10.5281/zenodo.21372813), Description rows 9–14. See [upstream attribution](../residual/README.md#reproduce-the-screen). Exclude this analysis from commercial tools.
