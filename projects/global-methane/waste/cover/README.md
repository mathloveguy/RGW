# Can a wear strip pay for methane recovery?

**Test a replaceable wear strip on clean stock. Hold the field installation.** A hollow runner on a reusable daily landfill tarp would protect the expensive fabric from dragging. Side windows admit flow to the protected channel under the same unbroken sheet. Replace only worn runners. The design target is less fabric replacement with a second use for the resulting void. A simpler shoe without windows competes for the same savings. Neither has been built.

[Full-size coupon](coupon.svg) · [18-coupon record](bench.csv) · [Bench test](BENCH.md) · [Bid inputs](offer.json) · [Calculated cases](cases.csv)

## Which bid would win?

[City of El Paso de Robles, May 2010, pp. 5-17–19, 5-32 and tables 5-8/9](https://prcity.com/DocumentCenter/View/15350/Landfill-Master-Plan-PDF#page=153) provides five 46 × 50 ft tarps at $1,400 each, four sets per year and 307 placement days at $177.55 per crew-hour. The historical plan estimates $173,434/year for soil and $82,508 for ordinary tarps using unrounded inputs. **Assign zero** airspace, soil purchase and soil placement savings to the retrofit. The existing tarps already earn them. Do not assume elimination of side soil, anchoring, weather fallback or authorized inspections. The plan even notes a concern about insufficient weighting.

| Replacement option | Annual cost before gas sales | Saving vs ordinary tarp |
|---|---:|---:|
| A · ordinary tarp | $82,508 | — |
| B · passive wear shoe | $71,447 | $11,061 |
| C · collecting shoe | $75,726 | $6,782 |

B and C are design budgets in the same historical dollars. Five sheets would need approximately 3,561 m of runner at 300 mm pitch. Price all the purchased material even though only the 5,000 ft² flat footprint can receive credit. Both cases target 230 usable placement cycles versus 76.75 for A. Charge $0.85/m for the shoe, $7,000 shared capital recovered in five years at 10%, $800/year in upkeep and one extra crew-minute per day. C adds $0.14/m, $2,500 capital for the additional interface, $2,500/year for all incremental fixed costs including verification and another half minute daily. These optimistic allowances require existing compatible equipment and monitoring. Replace all prices together. Charge replacement of both fabric and runners at each modeled end of life. Any separate runner change must also enter costs.

**C needs another $4,279/year over B.** A matched blank is essential even if $6,782 in apparent savings looks attractive. Price modern alternatives too. [SCS reports](https://www.scsengineers.com/wp-content/uploads/2015/03/Rogoff-Thompson-Hilton_Can_ADCs_Work_for_Your_Landfill.pdf#page=3) two-year tarp service in some conditions. At that life, holding purchase price and labor fixed, A costs $58,008/year and beats C by $12,382 even in the favorable $12 case below. [Automated weighted covers](https://www.btlliners.com/reusable-alternative-daily-covers) offer further competition. Obtain a full local bid. The historical face may itself be oversized. The study considers a 40 × 40 ft alternative. No current site opportunity is presumed.

## Conditional methane and cash balance

[Goldsmith et al., Figure 9](https://www.tandfonline.com/doi/full/10.1080/10473289.2011.639480) report working-face fluxes of 85, 116–156 and 207 g CH₄/m²/day at different US sites. Many measurements were on weekends. The table asks what would happen **if** such flux reached the air under the best ordinary or passive cover for 14 hours × 307 nights on 464.5 m². There is no such observation at the cost-study site. [A separate satellite study, Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12541252/) found no significant weekday/weekend difference. Neither study establishes how much could be intercepted by this device.

| Flux | Retained $/MMBtu | Captured t CH₄/year | Net avoided t CH₄/year | C margin vs B/year | Margin per metric tonne of waste |
|---:|---:|---:|---:|---:|---:|
| 116 | 3 | 5.91 | 4.64 | −$3,532 | −$0.086 |
| 207 | 8 | 10.54 | 8.43 | −$722 | −$0.018 |
| 207 | 12 | 10.54 | 8.43 | +$1,057 | +$0.026 |

The reference throughput was 45,181 US short tons/year. At 116 the price floor is $17.17/MMBtu. The cost after sales at $3 is $761 per net tonne CH₄. At 207 the price floor is $9.62. Even at $12 the return disappears below **214 cycles**, above **$6,506 incremental gas capital**, above **27.8% edge loss** or with **1.16 extra minutes/day** beyond budget. Each threshold varies one input. Reducing uptime 20% changes +$1,057 to −$10. A 200 MMBtu/year paying outlet changes it to −$1,879.

Annual atmospheric mass A = flux × flat area × covered fraction of day × days / 1,000,000. Existing destruction and collection are outside A. Infer exposed flow U = A / (1 − prior oxidation). Capture C = U × 80% area × 85% availability × 90% contact × 90% retained after edge loss. New atmospheric mass = (U − C) × (1 − new oxidation) + 4% of C in slip + 0.2 t/year of additional losses including displaced emissions. The assumed oxidation fractions are 10% before and 5% after, independent sensitivities. [EPA](https://www.epa.gov/lmop/convert-active-system-passive-system-vent-flares) discusses oxidation variability in other cover settings. Changing these values can reverse the climate result. The model assumes destruction of all retained gas absent slip, including unsold flow. Reject any case without a measured destruction route. Require independent whole-site confirmation over full operating and uncovered periods, including delayed release, spatial migration, overlap with existing collection, oxidation and any diverted gas. Deduct planned compliance upgrades. Never infer the benefit from the measured outlet alone.

Only 80% of captured energy earns a price with a 1,000 MMBtu/year cap. Price is retained value **after** variable treatment, parasitics, transport and sharing. No subsidies, certificates or carbon revenue. [EPA conversion inputs](https://www.epa.gov/sites/default/files/2015-12/documents/landfills.pdf#page=27) imply 52.74 MMBtu/t CH₄. No flare diversion is valued. Empty price or cost-per-tonne fields mean a zero denominator or no reduction. A negative capital ceiling rejects even free additional equipment. Use the lowest of A, B and the independent competitor bid. Any replacement bid also requires its own matched methane baseline.

**Scale.** One thousand copies of the favorable case yield 0.00843 Mt/year, about 0.052% of the project's 16.27 Mt/year target. It would take 1.93 million such installations with full additionality. This arithmetic does not estimate available sites. Assign zero proven tonnes. Prioritize the cheaper passive trial unless a measured, contracted outlet and whole-site methane evidence support C.

## Reproduce

Python 3.10+, standard library. Edit a copy of offer.json. The input row uses those values. Other rows overwrite the identified variables for stress tests.

```sh
python3 screen.py offer.json > recalculated.csv
python3 mechanics.py
python3 -B -m unittest -v
```
