# How much continued coal use would erase an ownership exit’s apparent benefit?

**20 December 2026 · [Published comparisons](IDAHO_BRIDGER.md) · [Measured unit rates](BRIDGER_BID.md) · [Reproduce](bridger_transfer.py)**

Ask the owners for the **post-transfer plant schedule and the replacement dispatch on both sides of the sale**. Idaho Power’s [December 2026 scenarios](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/irp/2027/2027IRP_ModelingScenarios.pdf#page=6) describe relinquishing ownership. The distinction matters even if only a fraction of a former owner’s annual energy continues to come from coal.

## A test in tonnes and MWh

In the [2025 plan](https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf#page=93), exiting after 2029 versus converting to gas lowers reported 2026–45 CO₂ by 1.970 Mt with 111(d) and 2.726 Mt without. Use these as **two historical benchmarks**, keeping each portfolio intact. The corresponding annual amounts over the 16 years from 2030 are 123,109 and 170,398 metric tonnes. Those are the net annual increases outside the reported comparison that would erase the respective differences.

For scale, let X be **additional** coal MWh omitted from the reported comparison in the exit case relative to conversion. Let r be the direct emissions per MWh displaced elsewhere, also outside the reported comparison. If all other omitted changes cancel, the remaining modeled benefit in tonnes is

**reported gap − X × (1.11677 − r)**.

The coal rate is the observed average at units 3–4 over June 2024–September 2026, in metric tonnes per net MWh. For an illustration of displacement, the converted units 1–2 averaged 0.58131 in the same period. One-third of 2025 units 3–4 output was 1,620,995 MWh. This is a reference scale. A sale would require its own ownership and dispatch data.

| Omitted coal output at break-even | With 111(d) | Without 111(d) |
|---|---:|---:|
| No displaced CO₂, average GWh/year | 110 | 153 |
| Displacing output at the gas pair’s rate, average GWh/year | **230** | **318** |
| Latter quantity as share of the 2025 one-third benchmark | 14.2% | 19.6% |
| Same cumulative energy expressed in benchmark years | 2.27 | 3.14 |

At 20% of that benchmark every year, the illustrative net difference across 16 years is 2.778 Mt. That would exceed either reported reduction. A change of ownership alone does not establish extra combustion. If neither operation nor replacement generation changed, there would be no physical reduction from relabeling ownership. Subtract energy and emissions already counted in portfolios, purchases or the other owner's share. If r equals or exceeds the coal rate, this term alone cannot eliminate a positive gap.

## Add net fossil methane only once

[IPCC AR6 Working Group I, Table 7.15](https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Chapter07.pdf#page=95) gives central fossil methane global warming potentials of 82.5 over 20 years and 29.8 over 100 years, including conversion of fossil methane to CO₂. For an equal-MWh replacement, the observed direct difference of 535.47 kg CO₂ per MWh would be offset by **6.49 kg of extra fossil methane per MWh** at 20 years or **17.97 kg** at 100 years. Include avoided coal-mine emissions and the fuel used by replacement generation. This is a net mass difference per delivered MWh, with no assumed production leakage percentage.

For the separate comparison of conversion versus PRB coal, divide the 18.94–20.11 Mt reported advantage by 16 and the respective factor. With all other omitted changes zero, additional net fossil methane of 14.35–15.23 thousand tonnes/year at 20 years, or 39.73–42.17 thousand at 100 years, would erase the advantage. Use the actual annual differences for timing. Neither metric predicts temperature in a specific calendar year.

For a combined test, subtract the omitted net CO₂ and the selected factor times additional net methane from the **same** reported gap, using consistent units and signs. Do not add the thresholds or combine different scenario pairs. Request annual station fuel and generation, buyer and seller dispatch, imports, pipeline and upstream gas losses, continuing mine emissions after closure and uncertainties. A credible post-transfer comparison could fall on either side.

Run `python3 -B bridger_transfer.py` with [Idaho portfolios](idaho_bridger.csv) and [plant observations](bridger_units.csv). The AI calculation is a sensitivity to missing information. There is no verified sale, successor operation, expert review or measured avoided emissions here.
