# Outdoor air under different weather, tariffs and grids

**A single climate cannot decide whether an air capture process travels.** Hold dry CO₂ at 420 ppm and use local pressure and water vapor in every hour. Compare the *same device* in 42 locations in 33 countries on six inhabited continents, with two separate years of weather. Then price it under both common and regional assumptions. These are point simulations, with no area or population weights. None implies a specific site is available or that a country should adopt one technology throughout.

[Delivery energy test](DELIVERY.md) · [Plan](PLAN.md) · [Locations](points.csv) · [Weather](weather.csv.gz) · [Windows](windows.csv) · [Best possible equipment budget](MARGIN.md) · [Annual results](quality.csv) · [Costs](prices.csv) · [2023 choice tested in 2025](choice.csv) · [Later equipment design](../service/README.md)

## What changes across regions

* **Air at altitude.** Mexico City and Helsinki see 2025 median CO₂ partial pressures of 30.92 and 41.99 Pa. Equal volumetric flow in every eligible hour at 74.5% removal would require 2.367 and 1.732 million actual m³ per tonne respectively. Mexico City would need 37% more air and a test of kinetics near 31 Pa. The volume uses the eligible-hour average molar density. It is distinct from a calculation at the annual median pressure.
* **Short seasons.** Oslo has just 2,672 and 3,154 h within 5–45 °C and 5–95% RH in 2023 and 2025. If extended-window availability is only f of the year, apply at least 1/f headroom and at most availability × f power load factor. The time trace already accounts for idle time in adsorbent productivity. Confirm peak electrical and heating demand with a real scheduling model. An installation concentrated in a short season can be too large even when the power is clean.
* **Warm and moist air.** Measure evolved water, retained water and purification losses separately. The [commercial-resin comparator](../../sky/amine/) and hypothetical materials have very different water inventories. The [110 °C class pressure study](../service/README.md) prices wet suction and seal cooling explicitly. The [moisture swing comparison](../ambient/world/README.md) instead checks drying opportunities and charges for indirect preheating.
* **Metered energy.** In both years only Cairo of the 42 electricity proxies leaves room under $5/t even for [reversible 95% dry separation](../boundary/README.md) at vanishing recovery, evaluated at the coldest eligible hour. None of 17 gas observations converted at 85% boiler efficiency and at most 120 °C supply temperature clears this optimistic test on heat alone. Use the lower work-equivalent price for any mixture. Missing gas prices leave that option unresolved. At 99.5% purity with 74.5% recovery the 2025 Cairo electric bound is $4.28/t *before* delivery compression, equipment or losses. Even arbitrary hourly dispatch leaves a tight [installed cost limit per unit frontal area](MARGIN.md). A passive gradient, a different product or a new tariff needs its own balance.
* **Net removal.** Reprice cleaning, drying, final compression, capital, labor, replacement, maintenance, closure, transport and storage. Apply a separate emissions test. Low cost per delivered tonne can coincide with a net increase in atmospheric CO₂.

## Data and conventions

Meteorological data are provided by the [NASA POWER Project](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/), NASA Langley Research Center. See [meteorological sources](https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/). The [manifest](manifest.csv) records 84 queries or reused records, with 8,760 complete UTC hours each, totaling 735,840. Transform T2M, RH2M, PS to °C, a fraction and kPa. The weather series are gridded estimates. The water saturation curve over liquid water and ideal gas conversion give pCO₂ in Pa from 0.42 × (P − RH × p_sat) with the bracket in kPa. The treatment below freezing is only for descriptive statistics. The solver does not extrapolate intake into those hours. Compare the central and extended windows in [climate.py](climate.py). Use [floors.csv](floors.csv) for $/t or $/GJ heat. The threshold_h column in windows.csv uses $/MWh heat.

The [electricity and fuel ledger](../worldpower/sources.md) distinguishes retail rates, survey prices, taxes, load assumptions and currency dates. Prices remain fixed across weather years. A country proxy may apply to a different city, such as Delhi for Mumbai, Dubai for Abu Dhabi or a tariff outside Western Australia for Perth. Edmonton uses the [50 MW bill](../worldpower/alternatives.csv) of CAD 2,464,331.41 for 30,600 MWh at CAD 1.3973/USD, with no Québec gas carryover. In the United States use the following 2025 state series for the relevant points.

| State | [Industrial power](https://www.eia.gov/electricity/annual/html/epa_02_10.html), cents/kWh | [Industrial gas](https://www.eia.gov/dnav/ng/ng_pri_sum_a_EPG0_PIN_DMcf_a.htm), USD/Mcf | HHV, MMBtu/Mcf |
|---|---:|---:|---:|
| Arizona | 8.05 | 4.41 | [1.024](https://www.eia.gov/dnav/ng/NG_CONS_HEAT_DCU_SAZ_A.htm) |
| Washington | 7.00 | 13.79 | [1.096](https://www.eia.gov/dnav/ng/hist/nga_epg0_vgth_swa_btucfa.htm) |
| Texas | 6.35 | 3.42 | [1.016](https://www.eia.gov/dnav/ng/NG_CONS_HEAT_DCU_STX_A.htm) |
| Florida | 8.91 | 6.58 | [1.024](https://www.eia.gov/dnav/ng/NG_CONS_HEAT_DCU_SFL_A.htm) |

Convert one MMBtu to 1.05505585 GJ. The four state overrides and Edmonton take precedence over national price metadata. National [grid factors](../worldgrid/README.md) use Ember generation intensity with an IEA/World Bank loss proxy or 5% fallback. See [credit, modifications and CC BY 4.0](../worldgrid/NOTICE.md). These factors already include upstream electricity emissions. Omit the preliminary plant model's extra 10% for electricity, retain a 20% upstream fuel margin, media and plant emissions, 10 kg/t for transport and storage and 99.5% retention. Include regional tariff and grid values only on rows marked regional. Common rows hold both at the U.S. screen.

## Reproduce

Read [dynamic.csv](dynamic.csv) as one row per arm and site-year. Run `python3 -B money.py` for results and `python3 -B margin.py` for the hourly economic limits. Use `python3 -B climate.py` to rebuild meteorological summaries. Keep the adjacent sky directory for previous data and solver code. The much longer `python3 -B transfer.py /tmp/global-annual.csv` builds a temporary C++17 overlay, checks the Phoenix 2023 control and resumes from that file. Use fresh paths after input changes. Row order can vary with parallel execution. Only use the id join within the same calculation. The optional online `python3 -B fetch.py /tmp/power-cache 2025 2023` rewrites the weather and manifest, so use a separate working copy for a new data vintage and verify completeness before replacing the frozen inputs.
## Results of the fixed comparison

The [receiver table](quality.csv) contains all 336 site-year-arm combinations. Of these, 321 pass initial discharge, purity and recovery checks, 10 have unacceptable discharges and 5 stop at the [local saturation guard](../../sky/amine/face.hpp). An unresolved local condensation event is a model failure. Do not treat such a row as a forecast of zero physical output.

| Initial receiver passes | 2023, all 42 | 2025, all 42 | 2023, new 37 | 2025, new 37 |
|---|---:|---:|---:|---:|
| 218 compact | 42 | 42 | 37 | 37 |
| 7269 compact | 39 | 41 | 34 | 36 |
| Commercial-resin split | 42 | 42 | 37 | 37 |
| 218 light wall | 36 | 37 | 33 | 34 |

For [choice.csv](choice.csv) include downstream yield and optimize 2023 price by station over the four arms and locally priced heat sources. Replay exactly that choice on 2025 weather. Among 42 engineering gate selections 34 use 218, eight use 7269 and all qualify again. Compared with re-choosing after observing 2025, the largest extra cost is 0.58%. With net unit cost as the objective, Seattle's 7269 choice fails the saturation guard. The other 41 qualify, including 36 of the new points. The median extra cost is zero and the maximum is 16.92%. This tests transfer across two weather years at fixed prices. It does not test changing tariffs or hardware.

**Do not pool these figures with the [final service account](../service/README.md).** This first selection can buy a hypothetical 7269 medium, uses adaptive temperatures and idealized vacuum transfer, and lacks the later seal service and aging stresses. The final comparison studies response 218 at matched kinetic rates and fixed temperature limits, prices a wet pump and its utilities, and evaluates net costs after aging. Use its stricter test for the main decision.
