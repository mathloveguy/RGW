# Compare Jim Bridger on the same coal exit date

**Decision for the January 2027 discussion.** Price direct retirement of units 3 and 4 on **1 January 2031** alongside conversion on that date. Test a delayed 2033 exit under both options. Preserve a choice before new coal commitments or conversion contracts. Keep the coal schedule at other stations, wind rights, customer demand and reliability target fixed in the first comparison. Then optimize the rest of the fleet and show how system emissions change.

[The co-owner comparison](IDAHO_BRIDGER.md) adds an earlier 2030 conversion and an ownership exit option. Reconcile the station’s physical operation with Idaho Power and add 2030 to the paired tests. A [historical bid comparison](BRIDGER_BID.md) separates the energy value of seven months on gas from winter coverage.

Two items can change this decision. The [conversion cost audit](BRIDGER_COST.md) finds at most seven months of gas service in Base SC and a $401.48 million gap in modeled retirement charges between the forced variants. The [hourly screen](BRIDGER_HOURLY.md) finds that charging rights and the location of renewables change whether 492 MW of additional firm supply would suffice for an illustrative delivery schedule.

## The two years that change the comparison

The [draft Volume I, pp. 177–178](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=195) and [Figures 9.28 and 9.30, pp. 218 and 220](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=236) compare different dates and different replacement portfolios. Phase III LT Portfolio Data column H, filtered to JimBridger 3 and 4, confirms these approximate operating capacities after ignoring small placeholders.

| Portfolio | 2031 | 2032 | 2033–46 |
|---|---|---|---|
| BDG Retire, 342792 | 700 MW coal | 700 MW coal | Neither |
| BDG GCV, 343417 | 700 MW converted gas | 700 MW converted gas | 349 MW converted gas |
| Base SC, 342767 | 349 MW converted gas | Neither | Neither |

The gas entries are capacity records. [Volume I p. 165](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=183) keeps converted units offline through the end of May in their first year. The two variants end coal on different dates even though conversion service starts in June.

BDG Retire includes about 235 MW of unallocated coal shares within the 700 MW. It adds 492 MW of new gas relative to the preferred design. BDG GCV adds about 566 MW of new gas in addition to the conversions. They also differ in solar, wind, storage and demand-side selections. The [wider Base SC plan](PACIFICORP_UNITS.md) changes other plants and builds roughly 1.71 GW of Wyoming wind in 2030. None of these rows isolates the choice of fuel at one site.

**System differences, BDG Retire minus BDG GCV.** Positive CO₂ values mean higher direct emissions with the later coal exit. Cost is short-term model present cost excluding risk and end effects. ENS is energy not served.

| Market | 2027–30 Mt | 2031–32 Mt | 2033–46 Mt | 20-year Mt | Cost $M | ENS GWh |
|---|---:|---:|---:|---:|---:|---:|
| LN | 0.38 | 4.12 | 3.43 | 7.93 | +23 | −7.05 |
| MN | 0.30 | 4.41 | 0.10 | 4.81 | −195 | −7.64 |
| MM | 0.37 | 3.55 | 2.71 | 6.63 | −132 | −7.64 |
| HH | 0.35 | 2.65 | 2.62 | 5.62 | +17 | −7.55 |
| SC | 0.34 | 1.68 | 3.13 | 5.15 | +310 | −7.76 |

In MN, **91.8%** of the reported 4.811 Mt difference accrues in the two years before the retirement portfolio exits coal. Only 0.097 Mt separates the portfolios after that. The fractions are lower under other conditions, down to 32.6% in SC. Adding the [gross-purchase proxy](PACIFICORP_BOUNDARY.md) gives 4.41–8.91 Mt more in the retirement case over the full period. Differences already exist before 2031. No fraction of the gap can be attributed to exit timing alone without a matched run.

Both variants reduce direct emissions relative to the preferred design, by 8.73–23.59 Mt for retirement and 13.87–28.40 Mt for gas conversion, yet increase modeled ENS by 17.08–17.49 and 24.22–25.13 GWh respectively. Ask when deficits occur, what local replacements would close them and how the cost and emissions rankings change. A smaller annual energy gap does not guarantee reliable service.

**Reproduce.** Run `python3 -B bridger_timing.py` in this directory. The [code](bridger_timing.py) uses the [annual extract](pacificorp_annual.csv) with year-end 6.33% cost discounting and 0.90718474 metric tonnes per short ton. Adding `--archive /tmp/2027.zip` reads unit capacities directly from the three LT workbooks. See the [cross-market analysis](PACIFICORP_DISPATCH.md) for provenance and accounting. These are AI checks of modeled portfolios, without human expert review or evidence of an actual decision change.
