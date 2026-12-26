# Will dissolved methane pay for a retrofit?

**Screen existing methane-rich domestic effluents with an on-site energy buyer. Pass over ordinary gravity sewer intakes.** Procure incremental power displaced on the existing utility meter rather than a quoted percentage of liquid methane removed. Price the total installed retrofit, including gas conditioning, verification and connection to spare energy equipment. No income from subsidies, environmental credits, mandatory treatment or sale of the same energy a second time.

[Onça case study](ONCA.md) tests two sources of value together. Even with full modeled blower savings and 80% prior oxidation, a ten-year retrofit at the historical network price proxy loses $128,567/year.

## Physical and economic test

- [Three Australian gravity networks](https://pubmed.ncbi.nlm.nih.gov/28472696/) averaged about **1 mg CH₄/L** in raw influent. [A pressure network](https://pubmed.ncbi.nlm.nih.gov/25462721/) carried 19.0 and 24.6 kg/day over two three-week periods. At 2,840 m³/day that implies 6.69 and 8.66 mg/L. [Souza et al.](https://doi.org/10.2166/wst.2011.695) found roughly 18–22 mg/L in domestic effluents from existing anaerobic treatment. These are different streams. Never add them for the same water.
- [Lee et al.](https://doi.org/10.1016/j.watres.2020.115965) measured approximately 94% **liquid removal** with vacuum degassing. The paper's energy estimates differ between highlights and abstract. [A separate 80-day pilot](https://pmc.ncbi.nlm.nih.gov/articles/PMC9841518/) with air stripping achieved about 98% removal but recovered about 90% under its better regime. That paper quotes **0.0069 kWh/m³** for the vacuum step. At 1 mg/L even 100% methane recovery at an assumed 35% electrical yield gives just 0.00486 kWh/m³. The vacuum step alone exceeds the potential electricity. Results do not establish recovered gas quality or usable sales.
- [A 2025 Spanish assessment, pp. 3 and 6](https://www.uv.es/calagua/publicacions/2025/Economic_environmental_2025.pdf#page=6) modeled a €0.005/m³ membrane replacement expense alone and no power sales from the dilute stream. This is a warning about missing costs, not a vacuum skid quotation. No transferable full installed quote was verified.

## Bid limits

[Editable cases](offers.csv) · [Results](results.csv). Independent annual scenarios in real euros. Assume a 10-year €100,000 retrofit financed at 10%, €5,000/year fixed and €0.003/m³ additional service costs. These are proposed hurdles. Use 0.020 kWh/m³ all-in added demand, 90% recovery to a meter, 85% of that stream usable for power, 97% destruction across both usable and residual branches and 35% electrical yield on destroyed fuel used for electricity. All fractions require independent verification.

| Stream and avoided electricity cost | Annual m³ | Annual margin | Maximum installed price |
|---|---:|---:|---:|
| Gravity, €0.15/kWh | 3,300,000 | −€39,289 | Reject even if free |
| Pressure, summer concentration all year, €0.15 | 937,200 | −€22,505 | Reject even if free |
| 20 mg/L, €0.15 | 3,300,000 | −€5,363 | €67,044 |
| 20 mg/L, €0.20 | 3,300,000 | +€3,240 | €119,910 |
| 20 mg/L, €0.20, 20% less flow | 2,640,000 | −€1,663 | €89,784 |

At €0.20 the concentration needed is **18.639 mg/L** at design flow. Even the positive row loses money if variable service reaches €0.005/m³. It has €3,240/year to share after the assumed return. **Hold the €100,000 bid.** Use €89,784 as the zero-margin ceiling under reduced volume with the cheaper service assumption. A lower installed cost or documented retirement of existing expenses is essential. At €0.15 the full-flow case needs another €0.001625/m³ in real savings. Do not credit odor control unless the old bill actually stops and service is preserved.

## Trial and reproduction

Run `python3 liquid.py offers.csv > results.csv` and `python3 -B -m unittest -q` in this folder with standard Python 3.10+. Each row is a whole case. Do not sum scenarios. Make a second row for an adverse period annualized independently.

1. Use records from the same existing stream, service, season and flow regime. Enter annual water volume actually handled, excluding bypass, and flow-weighted inlet mg CH₄/L from paired readings. Require separately verified baseline methane escaping after existing treatment and planned controls. If this evidence is missing, exclude the case from any abatement total.
2. In a qualified operator's metered comparison, reconcile inlet mass with residual dissolved mass and the incremental gas meter. Set **to_meter** to incremental metered methane divided by inlet methane. Charge all unmetered losses in **residual_escape**. Enter the fraction of the metered stream actually displacing purchases in **used**. Apply a conservative common **destruction** fraction no higher than verified on either branch in use, including downstream slip. Count a flare only for verified destruction. Remove output displaced from other fuel sources. If no approved buyer exists use zero utilization. Reject physically incompatible flows or service degradation.
3. Replace **kWh_m3** with all power demand including pumping and conditioning. Enter **electric_yield** net of generation losses not separately charged. Use actual avoidable energy prices. Enter only non-power, nonduplicated service costs and retired costs in **service_EUR_m3** and **saved_EUR_m3**. Reject if the combined bill fails to agree or either adverse-year margin or net methane reduction is nonpositive.
4. Inlet tonnes equal annual m³ times mg/L divided by one million. Remaining project escape per inlet tonne equals (1 − to_meter) × residual_escape + to_meter × (1 − destruction). Subtract from **base_escape**. The high-price case assumes 70% baseline release and full release of unmetered residual. Of 66 inlet tonnes only **37.818 t CH₄/year** are avoided. If previously fully destroyed the identical sale increases emissions by 8.382 t. The spreadsheet-equivalent calculation uses 50 MJ/kg lower heating value. Maximum capital is the present value of annual net operating income. No tax or resale. Check embodied, electricity and other life-cycle changes separately.

## World scale test

[Qadir et al., figure 2](https://onlinelibrary.wiley.com/doi/full/10.1111/1477-8947.12187) project 574 billion m³/year of wastewater in 2050. Giving **all** this water one pass at 20 mg/L would contain just **11.48 Mt CH₄/year**, or 6.58 Mt avoided at the illustrative 57.3% net fraction. At 1 mg/L the gross mass is 0.574 Mt. To avoid 16.27 Mt in one pass over every cubic metre requires 28.34 mg/L with perfect net avoidance or 49.47 mg/L with that 57.3% fraction. This is a conditional mass check, not an estimate of eligible flow or a universal concentration limit. Coverage, existing recovery, release elsewhere in the system and overlapping controls reduce the addressable volume. No portion has been independently matched to the 2050 residual inventory. Credit zero in the portfolio until matched.
