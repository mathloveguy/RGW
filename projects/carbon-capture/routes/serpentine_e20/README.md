# Heat-activated serpentine left in air: can it meet an expected $20?

AI desk work: nothing measured, nobody contacted, no expert review. A developer's price or target is not a result. 1 January 2027. `python3 -B serpentine_e20.py` rebuilds every CSV. Costs: 2025 US dollars per net tonne of CO2. Tags: [S] opened source, [N] study note, [D] derived, [A] assumed. All sources, including failures: [sources.csv](sources.csv).

## Findings

1. **No. The expected cost at the Bell Mine is about $1,650 to $2,030 a tonne** across two sets of judged inputs (1,540-2,270 across the permission and uptake odds), for about 5,000-6,000 expected net tonnes a year [D on A]. Neither set is anchored by a measurement, the $492 contract price is the only outside evidence on the level, and the verdict against $20 rests on the floor, not on the level. No simulated outcome is at or below $100.
2. **Even the floor misses $20:** **$96** at the announced size, $79 with monitoring spread over 1 Mt a year [D].
3. **The level is 3 to 4 times the developer's contract price of $492.** A price is not a cost; both lie far above $20.
4. **The blind list's $23 is not right as a floor.** It leaves out most of the cost.
5. **Neither session found a published measurement of CO2 uptake by heated serpentine in ordinary air.** The patent's result is in a figure neither could see.
6. **Ground is a hidden limit.** At the middle rate, 24,000 t a year needs about 670 ha [D on A]; all asbestos heaps in the two mining regions cover [2,308 ha](https://consultation.quebec.ca/rails/active_storage/blobs/eyJfcmFpbHMiOnsibWVzc2FnZSI6IkJBaHBVUT09IiwiZXhwIjpudWxsLCJwdXIiOiJibG9iX2lkIn19--f297bf6cab84a6a110f5b85f36aebc9c6c9a4392/Rapport_351_-_Enqu%C3%AAte_et_audience_publique.pdf) [S]. Bell Mine's area was not found.

## What is documented

**The project.** Arca's plant is [designed for about 24,000 t a year](https://www.financialcontent.com/article/gnwcq-2026-12-17-arca-announces-landmark-carbon-removal-project-to-build-canadas-next-clean-technology-industry), with tailings the company says could remove 5 Mt [S, company]. Buyers pay [$84M for 170,771 t in 2031-39](https://frontierclimate.com/portfolio/arca) [S], about $492 each [D]. No build date, plant cost or permit was found.

**The process.** The buyer's page confirms heating, then spreading and churning in air [S]. Press reports add fine grinding, an [electric kiln and a microwave reactor](https://mining.com.au/google-backs-arca-as-anthropic-joins-130-million-carbon-deal/) and thin layers [S]. The [patent](https://ipiq.io/patents/6819397) stays at or below about 650 °C [S]. The project's own temperature, energy use, layer thickness and conversion were not found.

| Material and air | Uptake | Kind |
|---|---|---|
| Heated serpentine, ordinary air | [2 to 20 kg CO2/m2/y](https://ipiq.io/patents/6819397) | patent claim [S] |
| Heated tailings, spread | [25 % reacts; 4 t rock per t CO2](https://frontierclimate.com/writing/surficial-mineralization) | buyer's plan [S] |
| Magnesium oxide, 10 cm, tilled daily, 5 months | [2.2 dry, 3.9 wet, 12.5 at best moisture, kg/m2/y](https://goldschmidtabstracts.info/2022/11408.pdf) | laboratory [S] |
| Heated serpentine in water, 18 % CO2 | [32 % of magnesium leached](https://espace.inrs.ca/id/eprint/10344/) | laboratory, not air [S] |
| Churned unheated nickel tailings | 2.1-2.8 kg/m2/y gained | company test [N, [tailings](../replication/tailings/README.md)] |

Air supply limited the magnesium oxide even with daily tilling; heating does not remove that limit.

**Asbestos and permission.**

- Quebec's public inquiry (report 351, 9.2.4) recommended requiring early fibre destruction in any extraction from these tailings, and no authorization otherwise [S]. Heating helps, but grinding comes first.
- Olimag, in Thetford, has calcined these tailings since 1986, destroying the fibres [S, same report].
- Of about 15 residue projects the ministry helped in 2022-25, [ten were authorized, the rest pending](https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/environnement/publications-adm/plans-action/amiante/amiante-plan-action-2022-2025-bilan-2024-2025.pdf) [S].
- Since July 2026, reused residues with 0.1 % asbestos or more need [a metre of clean cover, or 0.4 m under a sealed surface](https://www.quebec.ca/nouvelles/actualites/details/gestion-des-sols-et-autres-materiaux-granulaires-amiantes-un-encadrement-plus-flexible-pour-une-valorisation-durable-et-securitaire-72022) [S]. That shuts out air, so incomplete destruction would end the route. The buyer reports no detectable fibres after treatment [S].

My judgment [A]: 35 % granted, 35 % granted with costly conditions, 30 % refused or abandoned (15-50 %). No precedent covers hundreds of hectares turned in open air.

## The floor, and why it is not $23

At 4 t of rock per tonne of CO2 and 12.5 kg/m2/y, dollars per gross tonne [D; [floor.csv](floor.csv)]:

- **Heat, 24:** 159 kWh per tonne of rock, the [minimum with 80 % heat recovery](https://researchportal.murdoch.edu.au/esploro/outputs/journalArticle/Energy-cost-of-heat-activating-serpentinites/991005542537307891), at Hydro-Québec's [Rate L](https://www.regie-energie.qc.ca/fr/participants/dossiers/R-4307-2025/doc/R-4307-2025-B-0225-Dem-Piece-2026_04_07.pdf) [S].
- **Kiln, 29:** capital 11, operation 18, from a [clay-kiln study](https://ebe.uct.ac.za/media/169457) [S], indexed [A].
- **Moving rock, 10; ground and 20 turnings a year, 12; monitoring and registry, 19** [N].

Staff, asbestos control, closure and refusals are left out. With 215 turnings, nearer the daily tilling behind the 12.5 rate, it is $138. The blind list omitted the kiln, ground, turning and monitoring at the real size.

## Expected cost

**Deployment:** a pilot and permit work; then, if permitted and if the pilot projects less than $1,500 a tonne ($2,000 with first-judged inputs), a plant sized for 24,000 net tonnes a year. I put a 20 % chance on no useful extra uptake in the field (10-35 %). Most inputs are judgment ([inputs.csv](inputs.csv)).

| Case (200,000 draws) | Expected $ | Net t a year | Draws with no removal |
|---|---:|---:|---:|
| **All draws (the rule), inputs as revised** | **1,650** | 4,980 | 77 % |
| **All draws, inputs as first judged** | **2,030** | 6,000 | 71 % |
| Revised inputs, favorable / unfavorable chances | 1,540 / 1,890 | 6,810 / 2,880 | 68 / 87 % |
| Given a plant is built (25 % of draws) | 1,480 | 20,200 | 6 % |
| Plant always built once permitted | 2,030 | 11,300 | 44 % |
| Permission and field effect certain | 1,410 | 8,930 | 59 % |
| Buyer's rock figure, best laboratory rate, both certain, always built | 817 | 23,100 | 0 % |
| Paper case, ten times larger, both certain | 783 | 29,100 | 87 % |

Rows below the first two use the revised inputs. A draw with no removal is mostly a stopped pilot or a refusal, spending only pilot and permit money.

**Drivers** (10th to 90th percentile, always built): CO2 per tonne of rock ($2,740 to $1,560); uptake per square metre ($2,570 to $1,670); kiln capital ($1,760 to $2,360); running time ($2,340 to $1,930).

## What $20, $50 and $100 would need

Tonnes of CO2 per tonne of rock ([thresholds.csv](thresholds.csv); 0.476 if all magnesium reacts):

- **$20: never.** With free power, a free kiln, complete reaction and 1 Mt a year monitoring, the floor is still $29.
- **$50:** 0.45 at $38 power or 0.39 at $25, with every other line at its floor and 1 Mt a year monitoring.
- **$100:** 0.23, at floor costs and 24,000 t a year.
- **As an expected cost, none is reached**, even at complete reaction and best rates: $658, or $564 with permission and effect certain.

No measurement in ordinary air supports these conversions.

## Rule

**Heat-activated serpentine in ordinary air does not meet an expected $20 at a documented site: the floor with favorable inputs is $96.** The judged level, $1,650 to $2,030, has no measurement behind it and is too weak to rank firmly against other [class A routes](../target20/README.md).

**Most useful measurement:** CO2 fixed per tonne of heated Thetford tailings and per square metre, in a 10 cm outdoor layer turned at a recorded rate for 12 months beside an unheated plot.

**Limits:** asbestos liability, land purchase and winter storage are not priced.

## What the author changed after the first run

1 January 2027. The first run gave $2,440. The author then made these changes, with no new source opened (low / middle / high):

| Input | First judged -> revised | Would it stand unseen? (author) |
|---|---|---|
| CO2 per tonne of rock, t | 0.016 / 0.081 / 0.194 -> 0.03 / 0.10 / 0.25 | High (buyer's plan) yes; middle and low no |
| Baseline uptake, kg/m2/y | 0.05 / 0.30 / 1.1 -> 0 / 0.15 / 1.0 | No |
| Staff, $M a year | 2.5 / 4 / 7 -> 2 / 3.5 / 6 | No |
| Asbestos control, $M a year | 1 / 2 / 4 -> 0.5 / 1.5 / 3 | No |

A build-or-stop pilot decision was also added. The author holds that the idea stands but its settings are generous: perfect uptake measurement, a 75 % chance of spotting a missing effect, a cost-minimizing cut-off.

With the four first-judged values, the pilot decision and the corrected turning frequency, the expected cost is **$2,030** (the author's scratch estimate was about $2,080).

## Independent check (1 Jan 2027, second AI session)

Not an expert review. **Confirmed:** byte-identical reruns; the price, tonnes and years; the magnesium oxide abstract; the inquiry's recommendation, 2022-25 authorizations and 2026 cover rule; the $29 line by recomputation. Patent, inquiry report, ministry review and kiln deck were re-read from the first session's copies. Two searches found no ordinary-air uptake for heated serpentine.

**Changed:** middle turning frequency from 50 a year (25-150) to 150 (50-215), because the uptake anchor was tilled daily: $1,530 to $1,650, buyer's-figure case $764 to $817. Fewer turnings might do as well. Added built-plant rows, checks, two floor rows and the first-judged variant.

**The pilot decision** is a legitimate operator choice ($2,030 without it, $1,650 with it, revised inputs). Lower pilot spending would take about $140 off.

**Still uncertain:** uptake of heated rock in air, conversion, kiln and staff costs, permission.
