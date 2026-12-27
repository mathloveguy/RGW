# What can the gas switching system cost?

**A 24-module comparison gives $0.729 per captured kiln tonne** for the gas valves, automation, local installation, upkeep and actuating power, before either the shells or a working pressure recovery cycle. With $5.537/t already allocated, this gives $6.266/t. The earlier $0.25/t placeholder is removed. Even spending the entire $0.303/t balance allows just $2.417m installed before extra power. All figures use November 2022 USD proxies.

[Switching model](model/switching.py) · [Price and duty cases](results/switching.csv) · [Header sharing and cycling](HEADERS.md) · [Adaptive contacts](CONTACTS.md) · [Pressure drop](FLOW.md) · [Utility switching](UTILITIES.md)

## Count the paths

Give each fixed bed all twelve materials in series and connect whole beds in parallel. At 66 bar and 34/145 °C the model places 387,145 kg of solid in 1,210 m³ at 320 kg/m³. Assign 24 vessels of 50.41 m³ packed volume. Each spends 458.32 s of 1,155.84 s adsorbing and 300.91 s releasing. Size for nine simultaneously adsorbing and six releasing, rounding down to test peak flow. The 30-year run implies 695,741 full cycles per main valve.

* With K = 808.709 mol/s net CO₂ and 0.292125 mol delivered per wet feed mole, the raw gas at 1 bar and 40 °C occupies 72.08 m³/s. At the bed, the conditioned gas contains 0.633 mol inerts, 0.307248 mol CO₂ and 0.011604 mol water per original mole. Remove 0.292125 × 1.002301 mol of CO₂ with 0.0352 mol water per mol CO₂. Ideal gas at 1 bar and 34 °C gives 67.29 m³/s in and 45.87 m³/s out. The 66 bar hot outlet is 0.398 m³/s using the pure CO₂ density of 2.109 mol/L for the mixture.
* Per unit, use separate feed, residue and hot product connections plus two extra branches. The extra branches allow for transfers. [Real hydrogen units](https://www.emerson.com/is/content/emerson/en/final-control/flow-controls/documents/article-selecting-valves-for-pressure-swing-adsorption.pdf#page=2) show four valved paths per bed in one diagram. Another [six-bed example](https://www.emerson.com/is/content/emerson/es/final-control/pressure-management/common-applications/psa/documents/case-study-valve-maintenance-requirements-reduced-in-psa-units-by-using-fisher-valves-en-141166.pdf#page=1) reports 30 skid valves. Each large connection here can require parallel valves.
* The cold lines isolate a bed that later sees full pressure. Use Class 600 **for prices** above 40 bar and 300 below or at 40. [Valmet, p. 5](https://www.valmet.com/globalassets/sharepoint/imported/1t571en.pdf#page=5) gives 90.2 and 45.1 bar body ratings for WCB at 150 °C. Seat, actuator, leakage, corrosion and fatigue qualification remain open.
* Select the cheapest purchase cost for parallel identical valves at up to 30 m/s nominal bore velocity. This is a screen. [NIST, p. 3](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=911460#page=3) cites 15–18 m/s for wet stacks and up to 40 for turbine ducts. Neither sets a valve limit. Test 15–90 m/s. Assign each transfer branch 0.712 m³/s, the aggregate void turnover 0.68 × 1,210 / 1,155.84. [Pressure transfer](HEADERS.md) requires more flow in several cases.

## Prices by source

| 24 units, two branches, one open-close per valve per cycle | Dated catalog | Undated catalog | Utility proxy |
|---|---:|---:|---:|
| Feed / residue per unit, count × inches | 2×16 / 2×14 | 2×16 / 1×20 | 1×24 / 1×20 |
| Product / transfer per unit | 1×3 / 2×8 | 1×3 / 2×8 | 1×3 / 2×8 |
| Total valve count | 168 | 144 | 120 |
| Mechanical valves | $1.918m | $0.708m | $2.869m |
| Pneumatic actuators | $1.069m | $0.916m | $1.843m |
| Installed | $5.739m | $3.121m | $9.052m |
| Annualized equipment and upkeep | $0.719/t | $0.391/t | $1.133/t |
| **With power** | **$0.729/t** | **$0.402/t** | **$1.148/t** |

1. Use [Relia, February 2021](https://www.reliavalve.com/trunnion-mounted-ball-valve/) through 16 inches, multiplied by 558.306/453. For example, a 16-inch Class 600 valve costs $16,804 before adjustment. The alternative [FOB list](https://www.trunnionballvalve.net/how-to-order/trunnion-ball-valve-price-list) goes to 24 inches, gives $6,923 for 16-inch A105 trim and has no confirmed price year. Treat those dollar values as a deliberately cheap scenario. Both catalogs use a $7,000 actuator proxy at every size before adjustment.
2. [SoCalGas, responses 11vi–vii, BK-B-36–37](https://www.socalgas.com/sites/default/files/2025-08/SCG_2024_GRC_Track_3_PSEP_Rebuttal_Testimony_of_BK.pdf#page=73) reports roughly $9,000–90,000 for 6–36 inch Class 600 ball valves and $7,000–50,000 for double-acting actuators. Interpolate both as power laws from 6 to 36 inches, clamping below six. Pairing actuator endpoints with bore sizes is an assumption. Apply the Class 600 range at all pressures here. Treat the components as purchases and proxy the mixed project dates with the May 2025 response date. Adjust [valves](https://fred.stlouisfed.org/data/WPU11490202) by 558.306/610.830 and [actuators](https://fred.stlouisfed.org/data/WPU114303) by 308.903/339.778. Pipeline costs and US price indices applied to foreign products are approximate.
3. As a sensitivity, transfer [EPA Table 1.4](https://www.epa.gov/sites/default/files/2018-10/documents/final_carbonadsorberschapter_7thedition.pdf#page=29) for carbon adsorbers to this equipment alone. Add 10% instrumentation, 3% tax and 5% freight. Multiply by 1.48 for direct and indirect installation including 2% local piping, then by 1.10 for contractor fees. Include no contingency. This small piping allowance cannot establish a custom manifold price.
4. Annualize at 8.84% plus 3.1061% upkeep and ownership on 954,035 t/y. Use [Emerson Table 4](https://www.emerson.com/is/content/emerson/en/final-control/flow-controls/documents/d103478x012.pdf#page=4) torque over π radians per cycle and assume 15% electricity-to-shaft efficiency. Charge $0.06728/kWh plus $0.001866/kWh cooling. This power estimate is a sensitivity.

The default simple discharge costs $0.605/t plus $0.06196/t per extra 8-inch branch on each module. Varying the velocity limit to 15 or 60 m/s gives $1.309 or $0.463/t for two branches. The model excludes explicit shared pipe runs, utilities switching, high-cycle premiums, purge recovery, downtime and external isolation. No vendor qualified this service.

Run `python3 -B model/switching.py`, `python3 -B model/flow_check.py`, `python3 -B model/header_use.py`, `python3 -B model/thermal_paths.py`, `python3 -B model/pressure_path.py` and `python3 -B model/verify_switching.py` here. The API `switching(volume_m3, bar, legs, basis, units)` returns `usd_t`. Without a count it uses at least four units and rounds volume/50.5 up. For a fast 15–70 bar sensitivity keep the two cold flows and contact fractions fixed and scale hot volume inversely with pressure. Pass revised period and transfer flow explicitly when available.
