# From process loads to a bid ceiling

A kilogram of carbon dioxide released from a cartridge is an intermediate product. Commissioning requires a measured, contract-compliant outlet and a net atmospheric balance. This file describes the [weather calculation](transfer.py), [cost search](score.py) and [emissions sensitivities](footprint.py). Monetary values are illustrative US dollars with no subsidy, tipping fee, water revenue or price escalation.

## Assumptions to replace with quotes

| Input | Engineering screen | Stretch screen | Status |
|---|---:|---:|---|
| Electricity | $30/MWh | $30/MWh | Comparator sensitivity |
| Delivered thermal energy | $3.50/GJ | $1.00/GJ | Scenario. A fuel tariff equal to this amount would also require conversion costs |
| Recovery applied to dry solid sensible heat only | 50% | 80% | Hypotheses constrained separately at the central assay in the [heat cascade](HEAT.md) |
| Fan efficiency | 70% | 70% | Constant, with 10 Pa beyond the bed |
| Upstream compressor isothermal efficiency | 60% | 70% | Effective efficiency across all inlet pressures, including purge |
| Pure CO₂ compression from one atmosphere to 15 MPa | 70% | 75% | Efficiency against 61.991 kWh/t at 25 °C |
| Initial media and equivalent replacement | $7.64/kg over 2 y | $0.30/kg over 5 y | Low [literature price assumption](../wear/README.md) and an intentionally demanding research case |
| Face assembly only | $30/m² | $5/m² | Assigned values, with no vendor evidence |
| Extra time per exposure | 45 min | 30 min | Combined evacuation, heating, discharge, cooling and changeover. Neither value has been demonstrated for this protocol |
| Availability, annualization | 90%, 7.5% | Same | Aligned to the [process reference](../physics/README.md) |

The engineering case is already favorable. Two years at full yield, short turnaround, low-cost area, constant compressor efficiency and rapid cycling are concurrent assumptions. Even a numerically successful stretch case would require a new low-cost durable sorbent that preserves the assumed behavior. No material is known here to meet the full specification. The separate **energy** run drops all media and area charges and uses no heat recovery, keeping the engineering utility prices. It diagnoses sensitivity, without producing a plant quote.

## Reproduce one row

Let y be moles of recovered gas-phase CO₂ per dry kg per cycle and m = 0.0440095 y its mass in kg. A work term in kJ per dry kg becomes kWh/t on division by 3.6 m. A heat term becomes GJ/t on division by 1000 m. Use actual electricity for fans and divide reversible compression by its efficiency. Adjust only the dry sensible heat on this scorecard. The [two-temperature study](HEAT.md) instead recalculates the entire heat cascade.

For a repeatable, eligible weather hour h let rₕ = mₕ/(contact hours + turnaround hours). Ineligible hours earn zero. The annual mass per dry kg is M = (8760 × 0.90/8784) Σ rₕ, normalizing leap-year weather to 7,884 possible operating hours. Product-weighted variable charges sum each per-tonne charge times rₕ and divide by Σ rₕ. For charge P per kg, replacement period n years, dry packed density ρ and thickness L, add

    Media, $/t = 1000 P/(n M)
    Area, $/t = 1000 × 0.075 × installed $/m² /(M ρ L).

This is a straight-line inventory expense. There is no discounting of replacement stock, salvage or decay. A fixed lifetime with variable throughput implies different required cycle counts. If an extra pressure configuration saves s dollars per tonne, the **maximum** extra installed outlay per square metre is s M ρ L/(1000 × 0.075), with no incremental operating cost. Two lines and three lines use different pressure settings. Their difference prices the full reconfiguration. It cannot be attributed to a third pipe in isolation.

The [annual file](annual.csv) reports the accepted-hour rate, the least dry quality, maximum calculated closed pressure and the minimum recovery after subtracting the lean-inventory mismatch. The last item is a convergence allowance only. The maximum remaining CO₂ loss fraction equals 1 − 0.745/minimum adjusted recovery. It is not a complete uncertainty allowance. The [exclusions](exclusions.csv) count hours. No emissions or utility charges for startup, faults and standby are included, and recovery is conditional on operation. In [allowances](allowances.csv) a negative ceiling means a deficit even at zero price for that item. In [required life](service_life.csv) a blank means zero media cost is insufficient.

A real quote must also include pressure housings, thermal storage and exchange area, gas switching, buffers, blowers and compressor hardware, rejection of low-grade heat, maintenance, auxiliaries, labor, conditioning losses, monitoring, transport, injection, storage and financing. Capture conditions are an optimistic screen through compression. Storage service is a separate decision.

## Climate balance

The [Daejeon stress test](balance.csv) uses two deliberately specified utility mixes. The [Korean Ministry of Climate, Energy and Environment](https://www.mcee.go.kr/m/mob/board/read.do?boardCategoryId=&boardId=1852120&boardMasterId=939&maxIndexPages=10&maxPageItems=10&menuId=156&orgCd=&pagerOffset=0&searchKey=&searchValue=) reports a historical 2023 electricity factor of 0.4173 tCO₂e/MWh. The [IPCC stationary combustion default](https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/2_Volume2/V2_2_Ch2_Stationary_Combustion.pdf#page=18) gives 56.1 kg CO₂/GJ of natural gas on a net calorific basis. Divide by an assumed 90% boiler efficiency to express it per delivered GJ. This combination is a historical stress, with no claim about marginal or contracted 2024 generation. A second hypothetical supply assigns 0.040 kg CO₂e/kWh and 8 kg CO₂e/GJ.

Subtract energy emissions from one gross tonne. Even with perfect permanent storage, any residual is an **upper limit** on net removal before other debits. Meeting a 90% net fraction allows 100 kgCO₂e/t for *all* charges. The heat-intensity ceiling after electricity alone is (100 − grid factor × electric kWh/t) divided by GJ/t. Full analysis needs upstream fuel emissions, refrigerants, media and hardware manufacture, degradation and disposal, oxygen and water management, inland transport, injection, leakage and independent monitoring. No facility emissions have been measured.
