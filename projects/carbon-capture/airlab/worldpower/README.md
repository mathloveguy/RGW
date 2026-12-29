# Industrial electricity and gas for an ambient-air plant

[worldpower.csv](worldpower.csv) gives one electricity price for each of **63 markets across six inhabited continents**. There are **35** gas prices and **23** alternative large-load European power prices. Use `ISO3` to join the file. A country code identifies the country of the observation. In some cases the observation is for one city, state or utility. [Sources and assumptions](sources.md) describe the geographic coverage, tariffs, currencies, taxes and data gaps.

**The cost of energy alone matters at $5 per tonne.** For a stated electric requirement of 192 kWh/t, the entire $5 buys power at most at $26.04/MWh. Even the lowest main-file value, Egypt's 2025 high-voltage tariff illustration at $35.35/MWh, costs $6.79/t at that consumption. Quebec's industrial example costs $7.59/t. This is conditional arithmetic for an all-electric load. Other outlet pressures, recovery, heat inputs and process designs require a new balance. A sample of countries cannot establish a universal price floor.

The distinction between a posted bill and the cost of supplying energy can change this test. [Kuwait's industrial charge](https://investors.mew.gov.kw/en/web/investors/faq-s) is about $16.32/MWh at 2025 FX, or $3.13/t at 192 kWh/t. The [IMF documents material electricity subsidies](https://www.imf.org/-/media/files/publications/cr/2026/english/1kwtea2026001-source-pdf.pdf#page=19). There is no evidence here that a new air capture project could connect at that price. Keep this example in [alternatives.csv](alternatives.csv) for sensitivity analysis. The distinction also matters in the other direction. A free-market contract in Brazil may cost much less than the published industrial utility tariff.

## Selected observations

Prices are nominal USD for the time periods shown in the CSV. Gas is the fuel price before conversion. Blank gas entries mean unknown. The evidence concerns prices, with no assurance about access, capacity, uptime, carbon intensity or permanence of supply.

| Market represented | Power, USD/MWh | Gas, USD/GJ HHV | Evidence used for electricity |
|---|---:|---:|---|
| Egypt, 66–33 kV | 35.35 | | 2025 regulated schedule |
| Canada, Montréal | 39.52 | 6.45 | April 2025 comparison bill |
| Saudi Arabia | 45.33 | | 2025 industrial retail average |
| Norway | 51.56 | | 2025 non-household band IF |
| Canada, Edmonton (alternative) | 57.64 | | April 2025 estimated bill |
| Iceland | 62.60 | | 2025 data centre model with curtailment |
| Argentina, Buenos Aires | 65.26 | | September 2025 Edenor T3 AT |
| United States, Arizona | 80.50 | 4.08 | 2025 industrial sales for Phoenix proxy |
| South Africa, Eskom | 80.77 | | Year ending March 2025 |
| Morocco, national proxy | 87.85 | | 60 kV TLU at 2025 FX |
| Australia, regional Queensland | 105.54 | | 2025–26 tariff 51A |
| Singapore | 106.24 | | 2025 direct market purchase plus charges |
| Thailand, Bangkok | 106.25 | | 2025 time-of-use plus fuel adjustments |
| Chile | 107.00 | | 2024 free-contract model |
| United Arab Emirates, Dubai | 119.80 | | December 2026 tariff snapshot |
| South Korea, mainland | 127.60 | 13.51 | 2025 B III power, Seoul gas proxy |
| India, Delhi BRPL | 130.72 | 14.29 | March 2025 tariff snapshot |
| Namibia, Windhoek | 132.48 | | August 2025 industrial 11 kV |
| Nigeria, Lagos | 143.77 | | July 2025 Ikeja A-MD2 including VAT |
| Brazil | 152.01 | 16.98 | December 2025 billed industrial tariff |
| Colombia, Bogotá | 157.08 | | November 2025 industrial with contribution |
| Kenya | 162.23 | | July–December 2025 CI4 plus demand |
| Germany | 163.20 | 17.78 | 2025 non-household band IF |
| Japan | 173.73 | | Year ending March 2025 |
| United Kingdom | 291.28 | 15.11 | 2025 very large non-domestic, London proxy |

## Use in an engineering model

* **Select the load band.** A 10 MW plant at 90% use buys 78.84 GWh/yr, in band IF. A 50 MW plant buys 394.2 GWh/yr. In that case use `electric_IG_USD_MWh` where available, identifying the result as a size-specific alternative. For example, Norway falls to $45.34/MWh. Some countries only publish the smaller IE band. No interpolation or assignment of a neighboring country's prices is used.
* **Charge each input once.** For electricity demand measured at the grid meter use `kWh_per_t * electric_USD_MWh / 1000`. For purchased natural gas use `GJ_useful_per_t * gas_USD_GJ_HHV / efficiency_HHV`. An 85% heat system therefore spends $4.80 per GJ of useful heat in the Arizona case. Check gross calorific assumptions for South Korea, New Zealand and Brazil. Price heat generation plant, losses, maintenance and emissions separately. Reconcile co-produced heat and power with a single fuel bill.
* **Retain evidence class.** The 35 `band` rows cover non-household customer groups. Nine `sales` rows reflect supplier or sector averages. Fourteen `tariff` rows apply published schedules to an illustrative load. Five `model` rows combine other inputs or rely on modeled values. Charges already in average bills should not be added again. Use [alternatives.csv](alternatives.csv) separately to stress local tariff and eligibility risk. It contains multiple rows per country.
* **Match dates and scope.** Mixed-vintage prices support screening. Before investment comparisons, reprice all costs to a common year. Obtain the actual customer class, monthly demand and power-factor rules, interval profile, connection offer, delivered gas contract, taxes, currency hedge and curtailment conditions. Include behind-meter equipment, interconnection, startup and standby loads. Check location-specific lifecycle emissions before converting gross capture to net removal.

## Reproduce

Run `python3 -B prices.py` in this folder with the standard library. It uses [europe.csv](europe.csv) and the explicit observations and conversions in [prices.py](prices.py) to rebuild both output files offline. Six output decimals preserve arithmetic for audit and do not convey quote precision.

For optional source refresh, download the two linked Eurostat responses and the two DESNZ files under [European evidence](sources.md#european-evidence), naming them `euro_power.json`, `euro_gas.json`, `table_541.xlsx` and `table_581.xlsx`. Run `python3 -B qep.py /path/to/downloads`. This replaces the derived European file and prints the UK cells for manual comparison with the frozen values in `prices.py`. Verify period, source structure and revisions before replacing a historical observation. No original workbooks are redistributed.
