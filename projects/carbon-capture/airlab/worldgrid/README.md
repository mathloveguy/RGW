# Grid emissions for outdoor-air capture

[grid.csv](grid.csv) contains **209 country or economy codes**. For a common generation boundary, join the process table on `iso3` and use `generation_kgco2e_mwh`. For electricity bought at the plant meter, run the delivery scenarios below. The source fields are annual generation averages. They cannot establish the emissions caused by adding a specific load, the origin of power in an import-dependent area, or the availability of a low-carbon supply contract.

The international data cover 95 areas in 2025, 99 in 2024, 14 in 2023 and Ukraine in 2022. These are the latest observations available in the selected release through calendar 2025. Each record keeps its year. The 2025 World row in [annual.csv](annual.csv) is Ember's own aggregate of **458.957 kg CO₂e/MWh**. Do not average the country rows to estimate a global intensity.

## Which input to use

| Field in grid.csv | Meaning | When to use it |
|---|---|---|
| `generation_kgco2e_mwh` | Ember's lifecycle estimate per MWh of domestic generation | Comparing systems on a consistent published basis |
| `td_proxy_kgco2e_mwh` | Generation intensity after a country-specific transmission and distribution loss adjustment | Alternative metered-load screen for 147 areas with loss data |
| `common5_kgco2e_mwh` | Generation intensity divided by 0.95 | Common 5% loss scenario available for all 209 areas |
| `net_import_share_pct` | Positive net imports as a percentage of demand | Finding areas where the domestic estimate may be misleading |
| `flags` | Pipe-separated data warnings | Reviewing the vintage, trade, losses and rounding before choosing a site |

Use exactly one intensity in a given run. If the plant model already accounts for transmission and distribution losses, avoid charging them twice. No source-specific loss rate has been imputed in the 62 blank rows. The common 5% assumption is an explicit comparison, not an estimate of each country's actual losses. [Attribution, licensing and direct data links](NOTICE.md) apply when exporting the table or results based on it.

## Regional implications

Figures below are kg CO₂e/MWh. These examples all have 2025 generation data. The loss statistics are from the same year except where marked. [Ember](https://ember-energy.org/data/yearly-electricity-data/) supplies the generation figures. The remaining columns are calculations using [World Bank WDI and IEA](https://data.worldbank.org/indicator/EG.ELC.LOSS.ZS) or the common assumption.

| Country | Generation | Country loss proxy | Common 5% |
|---|---:|---:|---:|
| Iceland | 27.8 | 28.0 | 29.2 |
| Norway | 28.1 | 29.6 | 29.6 |
| France | 41.2 | 44.6 | 43.4 |
| Kenya | 91.9 | 120.1 (2024 losses) | 96.8 |
| Brazil | 109.2 | 128.0 | 115.0 |
| Canada | 191.6 | 200.6 | 201.7 |
| United Kingdom | 218.0 | 239.7 | 229.5 |
| Germany | 334.1 | 352.1 | 351.7 |
| United States | 384.4 | 406.0 | 404.6 |
| South Korea | 417.7 | 430.5 | 439.6 |
| Australia | 518.0 | 540.8 | 545.2 |
| China | 528.3 | 545.0 (2024 losses) | 556.1 |
| India | 665.7 | 778.8 (2024 losses) | 700.7 |

- **Test low-emission power availability first in Iceland, Norway and France.** Their published generation averages leave more emissions headroom. A plant still needs a local supply study, site-specific temperature and humidity, verified heat delivery and a route to permanent storage. In hydro-heavy systems, check the reservoir and seasonal dispatch assumptions. A national average can hide a much more emissions-intensive incremental MWh.
- **Check the actual feed point in Kenya, Brazil and India.** Country loss statistics materially change the calculation. A high-voltage industrial connection may bypass distribution segments. For Canada, the United States and other large systems, use the site's balancing area or provincial supply before making a capital decision.
- **Check imported supply before interpreting a domestic average.** In Luxembourg net imports equal 73.66% of demand. Assuming those imports carry 25 or 800 kg CO₂e/MWh changes the 5% delivery estimate from 50.2 to 651.1 kg CO₂e/MWh. Both are illustrative scenarios. There are 43 areas with net import shares at or above 10%.
- **Screen the total electricity requirement in higher-intensity grids.** For instance, South Korea's 430.54 kg CO₂e/MWh delivery proxy leaves an electricity-only break-even limit of about 2.32 MWh per tonne of captured CO₂. India’s 778.82 gives 1.28 MWh/t. Heat, sorbent, transport and storage emissions tighten these limits. A separate lower-emissions supply needs its own full price, availability and emissions evidence.

For each tonne captured, let `E` be purchased MWh, `I` the selected kg CO₂e/MWh, `p` the fraction of atmospheric CO₂ permanently retained, and `B` the other lifecycle kg CO₂e. Then

~~~text
net t CO₂e removed per t captured = p − (E × I + B) / 1000
break-even electricity, MWh/t     = (1000 × p − B) / I
~~~

A nonpositive net removal gives no finite positive cost per net tonne removed. Keep the costs of failed runs in the operating ledger. If dispatch varies, replace `E × I` by the sum of purchases times intensity in each interval, including idle and restart power. Use actual delivered tonnes in the denominator. Nameplate output times a chosen low-emissions window may overstate annual uptime.

## How the factors were built

**Generation.** [Ember's methodology, pp. 9–17](https://files.ember-energy.org/public-downloads/ember_electricity_data_methodology.pdf#page=9) defines electricity demand as generation plus net imports. The extract uses the **Total generation** row and its reported intensity. One g CO₂e/kWh equals one kg CO₂e/MWh. We compare the source value with `1000 × emissions Mt / generation TWh`, allowing for rounding. The latter ratio should not replace reported intensity for a small island. There are 11 latest rows below 0.1 TWh/y where rounding merits particular attention.

The underlying figures are estimates with a 100-year climate horizon. They include upstream methane, fuel supply and equipment manufacture to the extent covered by the fuel factors. Annual data aim for gross generation. Ember adjusts net-generation factors where appropriate and describes source-specific conventions. The portfolio can combine reports, estimates from incomplete months, projected generation by fuel and carried-forward trade. Net imports reported as zero may reflect a lack of information. Domestic average factors do not trace simultaneous exports and imports.

**Delivery.** Let `G` denote annual generation in TWh, `D` annual demand in TWh, `N` net imports in TWh, and `L` the World Bank percentage of output lost divided by 100. We retain the most recent WDI observation from 2020 through the generation year. Of the 147 matched loss records, 95 are for that year and 52 are earlier. The published denominator is production. We estimate loss energy as `L × G` and express this as a fraction of domestic demand.

~~~text
l = L × G / D
td_proxy = I_generation / (1 − l)
~~~

This assumes net imported electricity has domestic intensity and that aggregate losses apply to the load. [The WDI definition](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/EG.ELC.LOSS.ZS) includes pilferage. National nontechnical losses need not be caused by a new industrial load. Definitions and years can differ between providers. For 19 rows the proxy loss share exceeds 20%. Confirm these values with the utility. Neither delivery scenario charges plant own-use separately. When the source records gross energy, station service can further increase emissions per delivered MWh.

**Fields and exceptions.** `iso3` retains the source's three-letter codes, including [XKX for Kosovo](https://databank.worldbank.org/metadataglossary/jobs/country/XKX), marked `user_code` for crosswalks. `earlier_generation` marks pre-2025 observations. `earlier_loss` marks a prior loss year. `missing_trade` and `missing_loss` preserve absent quantities. `small_output`, `import_sensitive` and `high_loss` implement the 0.1 TWh, 10% and 20% review thresholds above. These are screening choices. The dataset includes territories as separate areas. Never add the World row to the country-level records.

## Sensitivity to delivery, trade and upstream assumptions

[sensitivity.csv](sensitivity.csv) isolates each change. All intensity fields have units of kg CO₂e/MWh. The scenarios are not statistical confidence intervals.

| Fields | Construction |
|---|---|
| `generation_min`, `generation_max`, `available_years` | Range across available 2023–2025 observations or a single older observation if no recent record exists |
| `common5`, `common10`, `common15` | Uniform network loss fractions of 0.05, 0.10, 0.15 applied separately |
| `import25_at5`, `import800_at5` | At 5% loss, use `[(1 − m) I_generation + m J] / 0.95` for `m = max(N,0) / D` and trade intensity `J = 25` or `800`. Missing trade stays blank. |
| `own_use1_at5`, `own_use6_at5` | When generation is gross, stress station service separately as `I_generation / (0.95 − a G / D)` with `a = 0.01` or `0.06`, inspired by Ember's gross/net adjustments. Use only where appropriate. |
| `extra_ch4_generation`, `extra_ch4_at5` | Increment in generation intensity from a methane stress, then **total** stressed intensity at 5% losses. Missing gas shares stay blank. |

**Methane stress.** Ember already includes estimated upstream emissions. Its [published methodology, pp. 15–17](https://files.ember-energy.org/public-downloads/ember_electricity_data_methodology.pdf#page=15) notes uncertainty in gas leakage, coal mining, methane accounting factors, bioenergy and geography. To test sensitivity, assume an additional 1 kg CH₄ escapes per 100 kg burned in gas generation, with assumed 50% gross electric efficiency on higher heating value. [NIST methane data](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74828&Units=SI&Mask=1) give 890.35 kJ/mol combustion enthalpy magnitude and 16.0425 g/mol, or 55.50 MJ/kg. Using 29.8 for fossil methane GWP100 from [IPCC AR6 WGI, Table 7.15](https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Chapter07.pdf#page=95) gives an increment of `0.01 × 3600 / (0.50 × 55.50) × 29.8 = 38.66` kg CO₂e per gas MWh. Multiply by the gas share of generation. This adds 10.84 kg/MWh in South Korea and 15.46 in the US before network loss. This test changes one assumed increment. It neither estimates local leakage nor converts the underlying Ember inventory to AR6. Adding an entire second upstream factor would double count.

## Seasonal and hourly use

[monthly.csv](monthly.csv) contains the available 2025 Ember monthly generation intensities for 86 areas. [seasonality.csv](seasonality.csv) compares 85 complete years. Kuwait lacks December and is excluded from the summary. `monthly_generation_weighted` weights by monthly generation. `flat_load_hour_weighted` weights by calendar hours for a constant load. `min_month` and `max_month` use month numbers. `delta_vs_published` is the monthly generation-weighted value minus the published annual intensity. No monthly data replace annual data.

The two products have different coverage and conventions. Ember notes that EU monthly figures can use net generation while annual figures use gross generation. **17 of 85** monthly series differ by more than 10% from the published annual generation factor, marked `check_gap_over_10pct`. For example, Iceland's monthly-weighted 16.89 differs from the annual 27.76 kg CO₂e/MWh. Reconcile these series locally before claiming a dispatch benefit. For a within-series sensitivity, compare two schedules against the same monthly series. Use `sum(monthly MWh × monthly intensity) / sum(monthly MWh)`. For Korea the unadjusted 2025 monthly observations range from 331.7 in April to 462.8 in August. These data cannot price a night-only operating schedule.

**Great Britain offers a separate timing check.** We used all 17,520 half-hourly [NESO Carbon Intensity API](https://carbonintensity.org.uk/) national `actual` estimates in 2025. These are estimates from metered generation on the Great Britain system, with a different scope from the United Kingdom Ember series. NESO describes generation CO₂ accounting including embedded generation, imports and losses. These are operational g CO₂/kWh, distinct from lifecycle g CO₂e/kWh. Do not apply another loss multiplier or treat them as forecasts or marginal emissions.

[gb.csv](gb.csv) groups the estimates by calendar month and UTC starting hour. [gb_windows.csv](gb_windows.csv) weights the means by the observed interval count. For the same daily six hours of constant load, 00:00–06:00 UTC averaged **118.53** g CO₂/kWh and 18:00–24:00 averaged **141.25**, versus **129.17** over the whole year. Each six-hour schedule allows at most 25% utilization without concurrent operation or storage. Test its fixed-cost penalty, local daylight-saving alignment, weather and actual tariff before attributing a benefit.

## Reproduction

Run `python3 -B build.py` here to regenerate [grid.csv](grid.csv), [sensitivity.csv](sensitivity.csv), [seasonality.csv](seasonality.csv) and [gb_windows.csv](gb_windows.csv) offline with Python 3. The source extracts and attribution travel together. The script checks for duplicate rows, annual demand balance, intensity rounding, vintage mismatches and complete observed half-hours in every GB group.

[sources.py](sources.py) is only for retrieving another copy. It streams the two larger downloads with curl and keeps compact extracts. [manifest.json](manifest.json) records source URLs, retrieval dates, response sizes and SHA-256 fingerprints. The publishers revise the source URLs. For a later vintage run these commands in a separate copy to preserve this snapshot. The analysis year is fixed to 2025.

~~~sh
python3 -B sources.py annual
python3 -B sources.py losses
python3 -B sources.py monthly
python3 -B sources.py gb
python3 -B build.py
~~~
