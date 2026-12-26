# Can the same retrofit earn two kinds of electricity savings?

**Decline a standalone 10-year project at the Brazilian network price proxy.** At the scale of one proposed line at ETE Onça, capturing methane could displace purchased power. Removing it before existing aeration could also reduce the blower electricity bill. The two benefits can coexist. The more methane the old process oxidizes, the less additional methane the project prevents from reaching air.

## A bounded site test

- [Copasa's project brief, pp. 3 and 7](https://ampliaeteonca.copasa.com.br/wp-content/uploads/2024/12/INFORMACOES-DO-PROJETO.pdf#page=7) describes one 1,800 L/s line with existing anaerobic treatment followed by proposed aeration. Exclude the separate 900 L/s line. At 330 assumed full days, the relevant flow is 51.32 million m³/year. [Copasa](https://news.copasa.com.br/governo-e-copasa-anunciam-r-1-bilhao-para-transformar-ete-de-belo-horizonte-na-mais-moderna-do-pais/) reports 1.5 million people served by the plant. Use one million for the proposed line by proportional allocation as a favorable sensitivity. The final design, served population, generator capacity, concurrent load, meter baseline and actual bid are unknown.
- [Nelting et al., pp. 48 and 52](https://www.abes-dn.org.br/pdf/cadernos/ESA_NT_V1n2_baixa.pdf#page=48) estimated US$4–8 per person for full-scale DiMeR vacuum recovery. Pilot electricity consumption equaled 20–40% of the recovered gas's power potential. Use the low end of capital, **$4 million**, and the earlier [liquid screen](README.md) assumptions including 20 mg/L, 0.020 kWh/m³ additional demand and 0.003 currency units/m³ service, here all in USD. Additional demand is about 24% of the estimated electrical potential before outlet limits and slip. Give the project spare generation capacity and zero fixed charges. Require a new all-in quote before any actual bid.
- [Copasa's 2023 system bill](https://news.copasa.com.br/copasa-economiza-30-milhoes-de-reais-em-gastos-com-energia-eletrica/) was about R$611 million for 978 GWh. At an assumed R$5 per US dollar this averages **$0.12495/kWh**. Avoidable marginal purchases can be lower. These different-year amounts are a sensitivity. No contemporaneous local tariff or cost escalation is asserted.
- [A one-year full-scale plant study](https://pubmed.ncbi.nlm.nih.gov/22575155/) found that about 80% of methane reaching its activated sludge reactor was oxidized. Transfer this as a stress case only. At complete oxidation, one kg CH₄ consumes four kg O₂. Divide that oxygen by [EPA's illustrative aerator rating of 1.2 kg O₂/kWh](https://www.epa.gov/sites/default/files/2020-08/documents/air_emission_models_waste_wastewater.pdf#page=200). Only the fraction of this calculated blower demand actually retired can save money. The rating is technology-dependent. No evidence establishes a change in Onça blower power.
- Omit odor savings. The project brief includes odor control. A separate [R$240,000 system documented by Copasa](https://news.copasa.com.br/sistema-de-tratamento-de-odores-recem-implantado-na-pampulha-sofre-vandalismo-e-furto/) addresses a point **upstream** of Onça and cannot be displaced by downstream recovery.

## Quotes that could change the decision

At 10% real over ten years, the device nets 2.68 GWh/year after parasitic power, before any additional blower savings. The sensitivity below assumes all methane that escaped prior oxidation was released and the uncaptured post-project residual is fully emitted. Field losses could differ.

| Prior oxidation | Blower saving realized | Annual blower saving | Maximum installed cost | Annual margin at $4m | Net t CH₄/year |
|---|---:|---:|---:|---:|---:|
| 30% | None | $0 | $1.11m | −$470,571 | 588 |
| 30% | All | $128,252 | $1.90m | −$342,319 | 588 |
| 80% | Half | $171,002 | $2.16m | −$299,569 | 75 |
| 80% | All | $342,004 | $3.21m | −$128,567 | 75 |
| 87.3% | All | $373,212 | $3.40m | −$97,359 | 0 |

At this recovery and destruction efficiency, prior oxidation above 87.3% implies a methane increase under the assumed residual losses. Even at that boundary the second revenue stream falls short. A longer life matters. At 80% prior oxidation with full blower savings, the same case earns −$3,480/year over 15 years and +$52,577 over 20 years before any extra replacement expense. At a separate hypothetical $0.20/kWh, the ten-year margin falls from +$277,704 with full blower savings to +$3,989 with half. Neither is verified.

**Test at procurement.** Compare otherwise identical aeration and recovery bids on equal treatment and matched flow and load. Require an incremental power meter, an independent matched blower comparison and a whole-site bill reconciliation. Pay for the smaller of their combined verified purchase reduction and the reconciled bill saving. Never add blower savings to a meter value already net of blower demand. Deduct any existing generation lost and costs of substituting equipment. If the lower blower bill is unproven, bid on generation alone. Count an emission reduction only against the funded comparison after oxidation, recovery, utilization and slip. Credit zero toward the global gap until the project is matched to residual emissions.

Run `python3 -B onca.py > onca.csv`. [Cases and results](onca.csv) use [liquid.py](liquid.py) with all currency arguments uniformly in dollars. Each row checks the discounted margin and methane difference against separate arithmetic. The existing generic calculator keeps its euro labels.
