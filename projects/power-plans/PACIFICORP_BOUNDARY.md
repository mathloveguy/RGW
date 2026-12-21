# Do PacifiCorp’s reported carbon tons include market purchases?

**20 December 2026 · Separate AI reconstruction of 15 Phase III ST workpapers.** No measured system response or human verification.

[Workpapers, 15 December](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip) · [Draft Volume I, pp. 113–114](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=131) on carbon pricing in market prices and dispatch · [Figure 8.6, p. 167](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=185) on nominal dollars per short ton · [Figure 9.23, p. 212](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=230) on 0.428 metric tonnes of CO₂e per MWh of market purchases with no credit for sales.

## A check independent of the change in energy purchases

For Base MN under SC dispatch in 2027, the emission costs of coal and gas categories sum to the entire `Emissions_Summary` line `Co2` cost. Its price is $99.718 per short ton. Divide the coal and gas costs separately by price and by combined regular and startup fuel in `Generator_by_Category` to obtain **102.7184 and 59.4286 short tons per BBtu**. Freeze both numbers. Across the other 299 design × dispatch × year records for Base MN, SC and HH, the maximum absolute relative error in predicting `Co2` from just those two fuel totals is **1.09714%**. This suggests generator CO₂, with no material default factor on gross market purchases. It cannot identify every smaller category or contract.

For SC dispatch, 2027–46, Base MN fuel predicts 232.044 Mt CO₂ against reported 232.649 Mt. Base SC fuel predicts 174.480 against 174.654. The default market components alone would be 90.397 and 73.674 Mt CO₂e. Changing fuel factors, capture and blending can explain small residuals. Physical carbon in trading remains distinct from carbon already priced through market offers. A dollar adjustment to remove dispatch carbon charges would leave the market price channel intact.

## Accounting for trades

In every year of all 15 runs the `Cost Summary` gross Market Purchases line equals the sum at nine nodes in `Market_Summary` **plus** annual Block Market Product generation. Do not add the blocks twice. Gross sales match the nine sales series with opposite sign. Annual Load plus ENS is invariant across these three designs within 0.000001 GWh in each market.

In SC dispatch Base SC versus Base MN cuts reported CO₂ by **57.994 Mt**, purchases by 39.071 TWh (211.207 to 172.136) and increases sales by 3.366 TWh. A screen adding 0.428 times gross purchases to direct metric CO₂ gives a decrease of **74.717 Mt CO₂e** before other gases and specified purchases. Base SC needs 0.862 t CO₂e/MWh averaged over its purchases to erase this advantage if Base MN stays at 0.428. This is a change in the intensity of all imports. It assumes a different average intensity for each design. Actual hourly displaced generation is unknown. A single common nonnegative purchase rate cannot reverse the cumulative comparison.

With a separate common intensity between zero and one per hub, year and trade direction, an extreme adverse test credits no reduced purchases or higher sales and charges all increased purchases, lost sales and extra ENS at one metric tonne per MWh. Only 0.01054 Mt counts against the 57.994 Mt in SC dispatch. Even the largest such penalty across markets is 1.490 Mt in MN dispatch. This test does not bound hourly reshuffling, upstream effects, or changes in the intensity of the same hub’s power across portfolios.

**HH still has the lowest emissions of these three.** Under MN dispatch, Base SC retains 95.66% of Base HH's reported reduction against Base MN, falling to 91.65% in the purchase screen. Under SC dispatch these ratios fall from 94.27% to 84.04%. Base SC has lower cost than Base HH in both. Ask for hourly interchange and emissions by origin, including blocks and specified purchases, before claiming the same percentage survives displacement.

Run `python3 -B pacificorp_boundary.py /path/to/2027.zip` from this folder. This [separate reconstruction](pacificorp_boundary.py) uses the same BIFF12 reader as the [cross-market audit](PACIFICORP_DISPATCH.md).
