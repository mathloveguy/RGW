# Where could another 16.27 Mt of waste methane come from?

**Existing landfill recovery alone has no demonstrated path to this target.** Even eliminating *all* municipal solid waste methane remaining in this allocation would remove only 16.14 Mt CH₄/year. This difference from the target is small relative to uncertainty in the source split. Only part of that stream is landfill gas available to a new project.

The fixed-service comparison, holding diets and final services constant, uses 91.918 Mt CH₄/year from waste and wastewater in its 2050 low-path baseline. The technical portfolio removes 52.666, leaving 39.252. The 75% design instead removes 68.939. Its **16.273** increment requires **41.46% of the residual**, while maintaining the earlier 52.666. Removing 16.273 from today's emissions would not establish this additionality.

| 2050 source | Low-path proxy | Already reduced at technical tier | Remaining | Further cut in the high-cost tier |
|---|---:|---:|---:|---:|
| Municipal solid waste | 38.376 | 22.236 | 16.140 | 1.559 |
| Industrial solid waste | 17.454 | 13.806 | 3.648 | 0.125 |
| Domestic wastewater | 21.011 | 1.754 | 19.258 | 0.167 |
| Industrial wastewater | 15.077 | 14.870 | 0.207 | 0.003 |

[Stream accounting](streams.csv) · [Geographic sensitivity](areas.csv) · [Timing](path.csv) · [Minimum domestic coverage](requirements.csv). Masses are Mt CH₄/year. Each residual is an emissions ceiling under a proportional allocation, without a claim of physical access, capture, financial viability or implementation.

## Implications for an additional project

- **Already modeled.** [Höglund-Isaksson et al., §4.2, discussion of Figure 3](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2026GB009471) includes landfill gas recovery by 2030, progressively diverting waste from landfills through 2050, industrial wastewater upgrades by 2040 and domestic upgrades at ordinary capital renewal. Premature replacement is excluded. Earlier retrofit of operating assets without retirement is worth testing. Credit only the net change relative to the time-varying technical baseline, including future upgrades. Stop crediting accelerated work once the baseline catches up.
- **Cost is only one barrier.** The GAINS high-cost scenario includes even measures above $15,000 per tonne CH₄ on average. It closes only 1.855 Mt of the 2050 gap, leaving **14.418 Mt**. Some technologies in that tier could be made cheaper. That gain cannot be added again to success from the same installations.
- **Industrial sites alone.** Even if all residual emissions from the two streams whose measures GAINS classifies as private disappeared, that would yield only **3.855 Mt**. A private contractor can serve public customers. A municipal contract is not evidence of extra abatement or a subsidy-free return.
- **Wastewater access.** Solids alone require removing 82.24% of their remaining emissions. At 50% net removal of all solid residual emissions and zero industrial wastewater credit, domestic sources must deliver 6.379 Mt. At 80% net effectiveness where deployed that requires reaching **41.4% of domestic residual emissions**. The three separate GAINS groups Africa, India and SouthEastAsia account for 15.189 Mt or 79% of that domestic residual in this allocation. Even complete domestic removal elsewhere would leave 2.31 Mt to find within those groups at this solids assumption.
- **Test a combined pathway.** At the 50% solids assumption the missing 6.379 Mt would require 557 billion m³/year at 20 mg/L and 57.3% net avoidance from [dissolved recovery](../water/#world-scale-test). This is 97% of the [projected 574 billion m³ of all wastewater](https://onlinelibrary.wiley.com/doi/full/10.1111/1477-8947.12187). Compute volume in billion m³ as 6.37886 × 1,000 / (20 × 0.573). At 1 mg/L, even the full projection gives only 0.329 Mt net. Methane-rich effluents cannot be assumed everywhere. This combination is not a credible supply plan.
- **Unknown point-source share.** GAINS reports one domestic code, WWATER_DOM. Its associated option is two-stage treatment with gas recovery. The methods paper reports 2025 population shares of 30% centralized secondary treatment or better, 3% centralized primary, 52% decentralized and 15% neither. These cannot be converted to shares of 2050 emissions. The workbook does not separate sewer, plant, septic and other domestic residuals, nor old landfill cohorts and new waste. Require a local split and measured net destruction before including any portion. Exclude diffuse emissions without a demonstrated capture route.
- **Timing.** The largest gap at the five modeled checkpoints is **17.857 Mt/year in 2045**. At 2030 the technical portfolio already exceeds the design by 1.115 Mt/year. The design replaces the waste schedule. Reaching only the 2050 endpoint does not reproduce its warming result.

## Reproduce the screen

Use Python 3.12 with openpyxl 3.1.5. Run from this directory. The two archives are SHA-256 checked. The sector query reads the published world series. If the three inputs are available locally, skip the downloads.

```sh
work=$(mktemp -d)
curl -fL 'https://zenodo.org/records/21372813/files/GAINS_CH4_database_v4.1c_13July2026.xlsx?download=1' -o "$work/gains.xlsx"
curl -fL 'https://zenodo.org/records/20713982/files/chrisroadmap/cmip7-scenariomip-1.1.1.zip?download=1' -o "$work/cmip.zip"
curl -fsSL -X PATCH 'https://ixmp4.ece.iiasa.ac.at/v1/scenariomip-cmip7/iamc/datapoints/tabulate?limit=3000' -H 'Content-Type: application/json' -d @sector.query -o "$work/sector.json"
python3 audit.py "$work" "$work/residual"
```

The [script](audit.py) independently reconstructs the reference at each five-year knot as native waste times the smaller of one and the harmonized-to-native CH₄ ratio. Divide by the sum of GAINS waste pledges to obtain that year's common transfer factor, 0.963574 in 2050. Apply it to each disjoint stream in World CH4 projection columns H, J and K for pledges, technical and high-cost cases. Subtract signed changes only once. The design ramp is 75% × (year − 2027)/23 through 2050. Checks reconcile 77 reporting areas, World_costs differences and the three shared checkpoints in [the prior portfolio checkpoints](checkpoints.csv). This is a sensitivity to the GAINS composition of the low-path total. Local and regional shares in the low pathway may differ.

**Research data terms.** Derived tables and results here follow CC BY-NC-SA per [IIASA GAINS v4.1c, Höglund-Isaksson et al., 13 July 2026](https://doi.org/10.5281/zenodo.21372813), Description rows 9–14. Use this analysis only for noncommercial research. Keep it separate from commercial bid tools. [ScenarioMIP CMIP7 v0.1](https://doi.org/10.5281/zenodo.22296051), Riahi and van Vuuren (2026), © IIASA and contributing teams, [terms](https://scenariomip.apps.ece.iiasa.ac.at/license). [FaIR input archive](https://doi.org/10.5281/zenodo.20713982) and [notice](SCENARIOMIP_LICENSE.txt).
