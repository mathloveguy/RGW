# Methane Bid

Open [Methane-Bid.html](Methane-Bid.html) locally in a current browser. No installation, account, file upload to a server or connection to plant controls. Files stay in the browser session until you save an export. Use anonymized copies.

**Decision for an operator.** First test existing meter records and the power agreement. Do not procure equipment yet. The [two-page brief](brief.pdf) and [cost test](OFFER.md) explain the proposed service. No site has confirmed the assumed price, incremental recovery or net emissions reduction.

1. **Power outlets.** Click **Try capped service**. Change gas gain from 3% to 5%, then change annual extra trips from 0 to 12. At the illustrative $65/MWh the supplier moves from a loss to a gain and back to a loss. Clear the plant filter to compare all 106 monthly cases. Export the assumptions and both payment models. Selecting a plant opens details. Prices are gross per paid net MWh before third-party sharing. The table shows a fixed charge. The alternative fee replaces it.
2. **Well records.** Import a file in the [well format](well-example.csv) and select a cutoff and review budget. Export the priority list and match it against open work orders. The [historical test](../triage/) checks prediction only. Never annualize these snapshots or treat them as the gas gain above.
3. **Site model.** If a capital retrofit still merits study, use [annual blocks](example.csv). Replace **every** default, including separate sale and auxiliary power rates. Uploaded data change the blocks only. Download both current blocks and the cash ledger. Profiles replace the inputs. This model has a separate financing structure from the service offer.
4. **Trial.** Precommit eligibility, comparisons, error bounds and costs with the [measurement kit](../validation/). No energy or gas increment counts until independently reconciled. Review the second season before scaling.

## Import a private power outlet

In **Power outlets**, select **Get site template** or use [outlet-example.csv](outlet-example.csv). Use one non-leap year with all 12 months in order. Select **Import monthly site CSV**. Check the yield, paid share, power value, costs, gain and uptime. They carry over from the last scenario. A public preset clears the private file. Save inputs and exports separately.

| Monthly fields | Definition |
|---|---|
| collected_t_CH4, flare_t_CH4 | Baseline total and its flared subset in metric tonnes of methane, including all prior controls |
| committed_MWh | Net generation that would occur anyway, plus additional non-overlapping contractual reservations and competing uses in net MWh equivalents. Exclude the flare reservation below. |
| net_MW, deliverable_MWh | Net rating before uptime derating and maximum total monthly delivery including reserved generation after other equipment, demand and interconnection constraints |

For each month take the smaller of deliverable energy and net rating × hours × uptime. Subtract commitments and the net power equivalent of all prior flared gas. Accept the lesser of remaining positive room and that month's proposed increase. Cap the annual sum again at total signed room floored at zero. Never carry spare volume across months. Negative room can indicate overlapping reservations or an impossible contract. Resolve it before relying on the result.

Open **Where is the outlet limiting recovery?** and export the monthly balance. For the synthetic template at 5% gain, 80% uptime and 4.360184 MWh/t, annual room is 6,074 MWh, yet only 1,718 of 2,583 proposed MWh fit the calendar. May and June have negative balances. This upper screen still needs interval checks on gas quality, coincident demand, contracts and actual sales.

## Build annual blocks

Use plain UTF-8 CSV with the exact header, decimal points and short unique alphanumeric block IDs. Include outages. Hours in disjoint blocks must total 8,760. Use separate rows for each combination of available gas, limits and simultaneous demand. Split blocks rather than averaging across constraints. No storage, start costs or ramping are modeled.

| Columns, all rates in kg CH₄/h | Boundary |
|---|---|
| base, trial | Total collection into the same gas system, with current obligations, scheduled upgrades and ordinary repairs in the base |
| base_fugitive, trial_fugitive | Independent losses to air **excluding** stack losses, over the same physical boundary |
| engine, boiler | Maximum total coincident intake after restrictions on availability, fuel quality, power sales and displaced fuel demand |

Check compliant fallback capacity before use. Routing is an economic upper screen. Each kilogram goes once to the positive-margin outlet with higher value, then the other, then the flare. The strongest reference is continued use or a new heat connection with no recovery increase. The model compares adding collection alone or with heat against that reference in each scenario. Collection load applies to positive additional gas. Charge any standing draw in fixed expenses. Include lost alternatives, conditioning, verification, overhaul and closure in bids. Use a common real price year and stop at the earlier of retirement or the next committed upgrade. No tax, support payments, salvage or avoided carbon value.

Year-end cash is discounted to the decision date. The buyer keeps the stated share of positive incremental operating cash and any forgone heat capital. The provider bears losses. Hold one design across five scenarios, including 20% lower gains and energy values, unchanged collection power prices, 20% higher capital and flat or accelerated decline. Only positive effects are reduced. Require positive provider and buyer present values plus positive annual collection, fugitive reduction bound and net methane in every case. Prefer the highest minimum provider NPV among passing designs. The displayed upfront limit is the lowest provider ceiling divided by the respective cost multiplier. A financial ceiling does not waive any other test.

## Calibration and falsification

[Aghdam et al., table 5](https://backend.orbit.dtu.dk/ws/portalfiles/portal/141854098/Post_print_Paper_II.pdf#page=25) gives the [six observations](observed.csv). The two earlier rates average 86.45 recovered and 47.70 emitted. The four later rates average 110.175 and 31.70. Recovery rose **23.725 kg/h** while emissions fell **16 kg/h**. Estimated oxidation fell and generation rose. Seasons and collection coverage differ. The examples repeat these rates over constructed hours solely to test bids. Per block the model takes the smaller signed improvement in collection and fugitives, then deducts additional engine, boiler and flare slip. The paired validation tool instead requires inclusive whole-site emissions. Neither establishes causality.

| Constructed scenario | Equivalent annual net | Lowest provider NPV | Decision |
|---|---:|---:|---|
| 105 kg/h engine when available, $0.2096/kWh | +$64,534 | +$10,434 | Check field evidence |
| 95 kg/h, same price | +$43,380 | −$111,097 | Hold |
| 95 kg/h, $0.0862/kWh | −$10,275 | −$205,789 | Hold |

The first row's $155,000 bid has a $163,694 downside ceiling. [EIA 2025 industrial prices](https://www.eia.gov/electricity/annual/secrev-map.php) for California and the US illustrate avoided **purchases** only. Replace them with avoidable bill components or the settlement for extra exports. A [biogas CHP study](https://pubmed.ncbi.nlm.nih.gov/36529031/) motivates 1.6% engine slip. [EPA flare performance](https://www.epa.gov/lmop/continue-operate-gas-collection-system-and-flare) informs the 1% flare scenario. Engine yield approximates the [EPA assumptions](../outlets/#calculation). Other prices, service costs, heat displacement, boiler slip, uptime and bids are hypotheses. The $65,000 heat link assumes reuse. Check [EPA retrofit costs](https://www.epa.gov/lmop/switch-direct-thermal) before considering new connections.

## Reproduce

Python 3.10+ and Node 18+, no package install. To refresh the embedded sites first obtain the [four source files](../outlets/#reproduce) and [November inventory](../outlets/SHORTLIST.md) in the same temporary directory. Run `python3 -B sites.py "$work"` from here. The app embeds only local inputs and US EIA/EPA site data.

```sh
python3 build.py
node test.cjs
node replay.cjs > margins.csv
node deal.cjs > deal.csv
python3 -B verify.py > stress.csv
```

[Profiles](margins.csv) · [Annual ledger](ledger.csv) · [Contract cases](deal.csv) · [Independent arithmetic check](stress.csv). The last test reconstructs the service economics from four synthetic annual site periods using the Python comparison engine. At 20 kg/h assumed net improvement it retains 12 after allowances. At 8 it retains zero and withholds the fee despite identical sales. A single pair always gives HOLD for replication.
