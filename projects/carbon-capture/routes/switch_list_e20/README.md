# Cheap switches: a list, not a priced design

AI model results from desk work; nothing measured; nobody contacted; no expert review.

**Result.** I list 51 switches; 42 have an implied floor. Many floors are below $5 a tonne, but none is a cost estimate: they rest on search extracts or my assumptions, and only 11 pair a figure from a source on both sides.

## How to read the floor

Floor = cost per hectare a year divided by carbon gain, both at the favorable end used (US$ per t CO2; dollar years not converted). One-off costs are spread at 7.5% over 30 years. It deducts nothing: no would-happen-anyway share, leakage, loss, monitoring or programme overhead. The study's expected costs are many times higher (for example FMNR, $90 expected in [classc_e20](../classc_e20/README.md), against $2.6 here). All are class C or unproven, not durable removal.

## Top fifteen

"Seen" means both figures trace to a search extract or a derivation from one. "Assumed" means at least one is my assumption or recall.

| # | Switch | Type | $/ha/y | t CO2/ha/y | Floor $/t | Figures | Main doubt |
|---|---|---|---:|---:|---:|---|---|
| 1 | Restore wolves (boreal) | removal | 0.50 | 1.9 | 0.26 | assumed | Conference-abstract model; reverses in grassland |
| 2 | Guard forest reserves | avoidance | 1.6 | 2.5 | 0.63 | assumed | Baseline; leakage |
| 3 | Keep wild grazers numerous (Serengeti) | removal | 1.6 | 1.8 | 0.89 | assumed | Recovery already happened |
| 4 | Block canals, drained tropical peat | avoidance | 21 | 24 | 0.90 | seen | Blocking often fails; fire |
| 5 | Beaver wetlands | removal | 42 | 37 | 1.1 | assumed | One Swiss site |
| 6 | Oversow legumes | removal | 4.2 | 3.7 | 1.2 | assumed | Top of a mixed range; nitrous oxide |
| 7 | Stop clearing woody regrowth | removal | 3.0 | 2.6 | 1.2 | assumed | Rain drives it; regrows unpaid |
| 8 | Cut lianas in logged forest | removal | 0.13 | 0.11 | 1.2 | seen | Scenario average; overhead omitted |
| 9 | Grazing balance quota (China) | removal | 5.3 | 3.7 | 1.4 | seen, mismatched | Gain is not from this programme |
| 10 | Fire exclusion, mesic savanna | removal | 2.0 | 1.3 | 1.6 | assumed | 60-year research plots |
| 11 | Protect forest elephants | avoidance | 1.6 | 1.0 | 1.6 | assumed | Model; centuries to act |
| 12 | Early burning: biomass gain | removal | 0.50 | 0.22 | 2.3 | assumed | Back-of-envelope gain |
| 13 | Farmer-managed tree regrowth | removal | 4.8 | 1.8 | 2.6 | seen | Farm labour left out |
| 14 | Raise water table on farmed peat | avoidance | 30 | 9.0 | 3.3 | assumed | Yield loss; methane |
| 15 | Fence degraded grassland (China) | removal | 16 | 4.8 | 3.4 | seen | Pools cropland abandonment |

Ranks 4, 5, 14 and 15 cost more than a few dollars a hectare; `list.csv` flags this (`cost_within_5_usd`).

## What the list suggests

- **Removal candidates worth a proper look** are those acting over very large areas with low spending: wildlife and predator effects, fire regime, woody regrowth, and pasture legumes. Wildlife effects are the least measured.
- **Several top entries are avoidance** (reserves, peat, water table) and do not count toward removal.
- **A low floor mostly reflects a large assumed gain or a small assumed cost.** The useful next test is whether the gain has been measured against an unchanged control. For most it has not been shown here.

## Limits

Short search; no page was opened, so extracts may be wrong. Open-ocean entries have no floor. I worked without opening the study's `switch*`, fire, cells or coverage folders; the two permitted notes quote expected figures for a few switches, which I did not use.

Reproduce: `python3 list.py` writes `list.csv`. Links: `sources.csv`. No ledger.

1 January 2027: overlap with the separately built matrix is in [switch_sweep_e20](../switch_sweep_e20/README.md#overlap-with-a-blind-list) ([overlap.csv](../switch_sweep_e20/overlap.csv)).
