# Can a wet bed deliver 66 bar for $5.84/t?

**28 December 2026** · [Project](../README.md) · [Financial ledger](results/ledger.csv) · [Test prices](PULSE.md#test-new-quotations) · [Reproduce](REPRODUCE.md)

**No matched demonstration.** The original isolated bed cannot reach 66 bar on its available gas inventory. A much denser hypothetical design falls below the cost target only under demanding, unverified conditions. The plant comparison keeps the original kiln throughput, 95% net kiln collection and delivery at 15.27 MPa and 30 °C. Prices are November 2022 dollars per metric tonne of original kiln CO₂ captured, before transport and storage.

The [annual operating and gas-distribution study](../dispatch/) supersedes the nine-bed price as a decision guide. Its [12-zone result](../dispatch/LATTICE.md) still lacks credible gas isolation. [Connecting the zones directly](../dispatch/BACKFLOW.md) loses recovery.

| Decision | Evidence |
|---|---|
| Can the original bed supply 66 bar? | [No in isolation](PRESSURE.md). Even complete dry release of 3 mol/kg reaches only 46.85 bar. The wet hot void needs 4.35 mol CO₂/kg before any sale. [Pressure exchange](OUTLETS.md) changes the inventory but the tested dry path needs 92–93 contacts each way. |
| Can a material deliver that swing? | [Unverified](MATERIAL.md). The three main wet extrapolations for dmpn give 0.27–1.38 mol/kg before free gas. [Water and step width](SLOPE.md) further constrain the cycle. The highest closed pressure and a flowing recovery measurement are different tests. |
| Can it last 210,000 cycles? | [Unverified](ENDURANCE.md). A 600,000-cycle CALF-20 patent example used near-atmospheric steam and short contacts. No evidence matched the wet concentration, high-pressure release, exposure time and final usable loading. [Vessel fatigue](cyclic/CYCLIC.md) is an independent requirement. |
| What happens to the former $5.79/t case? | [Replace the placeholder](COST.md) with pressure shells, actual media dates and main isolation paths. The result is **$7.364/t** before pressure transfer. [An interval test](BOUND.md) also rejects finer retuning within a restricted family. |
| Can a different design cross $5.84? | [A seven-bed screen](GATE.md) gave $5.815 but the [flow simulation](COLUMN.md) gave only 88.4% net. A [nine-bed alternative](PULSE.md) restores modeled 95% using more solid. It gives **$5.854/t** with a ten-year cap or **$5.785/t** if each charge stays effective for all 210,000 cycles, nearly fourteen years. These are priced subtotals. |

The new model assumes 66 bar absolute inside the hot bed, including about 2.24 bar water vapor. Gas leaves the product valve at about 65.91 bar at peak flow. [A 66 bar CO₂ partial pressure at that outlet](PRESSURE.md#define-the-point-of-delivery) would require about 68.42 bar in the bed. The modeled drying and compression package finishes delivery. An [inert inventory check](PURITY.md) leaves 46 ppmv for further impurities, with essentially no capture margin. The tentative cost uses 2.293 mol/kg at 630 t inventory. A strict 2.42 mol/kg at 66 bar does not pass. At 1% capacity loss, 0.0225 L/kg mobile volume and 210,000 cycles for both media and vessels, the modeled cost rises to $5.872/t. There is no validated pressure design, purchasing quote, measured cycle, independently reviewed plant performance or verified emission reduction.

## Annual operation and connected pores

The [new comparison](../dispatch/) charges conductance on every bed and checks cooling, timing, purity and gas distribution together. The old nine-bed figures above are earlier screens. A different eight-bed target appears inexpensive on a favorable annual calendar. Its [macropore and hydraulic budgets](../dispatch/PORES.md) conflict at the reference transport coefficient. The [formed-particle evidence](../mobile/) gives a separate reason to measure free volume before scaling.

## Next evidence that would change the result

1. **Check inventory before endurance.** Prioritize a formed sample with measured accessible interparticle, intraparticle and manifold volume on a consistent absolute-loading basis. The [access constraint](ACCESS.md) is 0.020 L/kg in the nine-bed proposal, about one hundredth of the original. An extra 0.010 L/kg alone breaks its budget. Quantify real pressure drop and support thermal mass.
2. **Require a wet flowing balance.** Match conditioned uptake near 34 °C and 1 bar, with CO₂ declining from about 32% to 2%, and desorption at 145 °C against 66 bar total. Report all CO₂, water and inert inputs, sales, blowdown, purge and retained gas separately. Resolve the [ee-2 branch disagreement](MATERIAL.md) at residual loading before extrapolating it.
3. **Retain performance at exposure.** Use the [life and price table](results/calendar.csv) to compare layer-specific working capacity, pressure drop and mechanical condition over 103,833 operating hours. A 5% equilibrium loss fails the price screen. Validate the enclosure and switching duty separately. Reprice with site steam, cooling, formed material and installed equipment quotes only after the physical tests are favorable.

[Pressure shells](VESSEL.md) · [Shared walls](WALL.md) · [Gas switching](SWITCHING.md) · [Flow](FLOW.md) · [Thermal circuits](UTILITIES.md) · [Transfer path](transfer/README.md)
