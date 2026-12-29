# Three small alternatives to the purchased water and vacuum bill

[Decisions](README.md) · [Baseline](METHOD.md) · [Condenser and pad](condense.py) · [Salt store](brine.py) · [Hourly dispatch](replay.py)

Use each option separately on the original flat case at 5 kPa CO₂, 80% wet RH. Retain every point with a slot in the output, including São Paulo's failed 2025 annual inventory. Comparisons below use the thirteen annual inventory passes only. All estimates deliberately favour the add-on by leaving its vessel and control cost uncharged. The initial motivation was to use natural temperature or humidity changes at different hours. Local weather resolves whether those opportunities actually coincide with release or water demand.

## 1. Cool the next water charge first

A condenser ahead of the wet pump can transfer some vapour pressure to CO₂. At wet temperature T let pₛ be saturation pressure, v = 0.80 pₛ(T)/5000 and d be gas pressure loss. For outlet temperature t,

    p′C = 5000 + 0.80 pₛ(T) − d − pₛ(t)
    n_condensed = v − pₛ(t)/p′C
    Q = 44 n_condensed + (0.037 + 0.0336 v)(T − t) kJ per mol CO₂.

Return the gas to T when comparing compression, charging no reheat. Accept positive net pressure gains only. Estimate dissolved carbon by the [NIST 25 °C Henry coefficient](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=10) of 0.034 mol/kg/bar, held constant as a diagnostic. Credit condensate recovery without separating this trace gas. At each release, allow only the water allocated to the following wet charge, only if it occurs within eight hours. A store can approach outdoor temperature to within 3 K during the prior 12 hours. For warming use a 48-hour exponential time constant. Invalidate prior cooling across excursions outside 5–50 °C. Assume advance knowledge of the next charge and reserve the full volume over the lookback and wait period when sizing the buffer.

Search condenser outlet temperatures 25–41 °C at 1 K intervals. Require 2 K countercurrent approach at both ends and the onset of condensation. For a given liquid inlet temperature, take the larger heat capacity flow required by the warm end or dew point. Allow a parallel bypass and charge 10 kPa pumping head at 50% efficiency. Future service and exchanger cost can consume the small gain.

[Single test](trap.csv) at 40 °C with 22 °C water, 250 Pa pressure loss and 0.30 kg of water available per mole CO₂ gives 7.49 kPa CO₂ on the treated branch. Only 42% of flow can use it. Net saving is 3.02 kWh/t or $0.257/t. The [2025 replay](cooling.csv) gives at most **$0.142/t** in Mumbai. At 750 Pa gas loss it falls to $0.064/t, and at six-hour storage time to $0.030/t. The maximum budget at the baseline assumptions is **$0.00278 per m²** of flat face in Riyadh. This small allowance makes a dedicated store unattractive.

## 2. Use evaporation outside the process gas

For a second heat sink, blow separate ambient air over a wetted pad. Set its terminal temperature two kelvin below the desired condenser outlet, with 95% RH and 2 Pa fan pressure. Per mol of dry auxiliary air let w be incoming water ratio, Δw the humidity ratio increase, and ΔT the required cooling. Available heat uptake in kJ is approximately

    44 Δw − ΔT (0.0291 + 0.0336 w + 0.0753 Δw).

Reject nonpositive values and charge evaporation, fan work and condenser pressure drop. Limit auxiliary air to 4% of the nominal dry capture flow per product mole, using bypass if necessary. Include its inlet carbon in the recovery diagnostic. The [pad replay](pad.csv) chooses the best positive option over 25–41 °C in 2 K increments. At $1/m³ water and $85.10/MWh power, the largest 2025 gain is **$0.022/t** in Riyadh. At $0.50/m³ the largest gain reaches $0.200/t in Mumbai, before pad equipment, water treatment or maintenance.

## 3. Store ambient humidity in a separate saturated KCl solution

Saturated KCl offers about 84% water activity at 25 °C, slightly above the release target. Use [Greenspan's salt standards](https://nvlpubs.nist.gov/nistpubs/jres/81A/jresv81An1p89_A1b.pdf) via a [tabulation at 5 K intervals](https://docs.vaisala.com/r/M210185EN-E/en-US/GUID-9699E3D8-9ACC-4A9C-BECE-200EB22B378C/GUID-C613CD48-59A2-407B-A960-B741C68B920F) with linear interpolation. Use the [World Bank 2025 granular potash spot comparison](https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-0050012025/related/CMO-Pink-Sheet-January-2026.pdf#page=2) at $347.50/t. Grade, delivered purity, shipping, mist carryover, corrosion and actual service life require separate prices. Keep salt out of the Fiban pores and product.

Start with no usable stored water. Add a 20% liquid heel and 0.60 kg of salt per kg of full liquid capacity to permit excess solid. Annualize this inventory at 9.5%. Collect during 5–45 °C hours when RH exceeds KCl activity by at least three points and there is no wet withdrawal. Process at most 30 m³ of outside air per kg resin per hour. For each mole of dry air remove b mol water, assuming warming by 45 b/(0.0291 + 0.0336 w) kelvin where w is initial molar humidity ratio. Bisect for the largest b still at or above brine equilibrium and below 50 °C. Credit half that amount. Skip charging when even full eventual use cannot pay fan power. Do not borrow future water.

Debit the actual stored water against wet charges. After contact with air, add 1 L/kg of gas space and evacuate its air to 500 Pa. Pay for this work and check the extra inert. Include all auxiliary carbon throughput. To supply 80% RH vapour from the brine, solve aKCl(t) pₛ(t) = 0.80 pₛ(T). The tiny available T − t sets the heat exchange requirement for a matched source. An 80% wet target inside a channel with a separate pressure gradient would be harder still.

[Results](saltbank.csv) with a store of 14 mol/kg and 2 Pa air loss show at most **10.34%** water displacement among 2025 baseline passes, in Cairo. Its overall recovery would drop to 15.0% when including charging air. Even without the store hardware, all thirteen lose money. The smallest loss is $0.386/t in Riyadh. Removing fan work alone still leaves a $0.374/t loss at best. A fivefold capacity increase and a $1.96/m³ water sensitivity tested separately do not change the sign.
