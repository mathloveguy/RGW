# Char kept from boilers that already burn surplus residue

**AI model results from desk work. Nothing was measured by us, nobody was contacted, no expert reviewed it.** A second AI session [checked and corrected it](#independent-check-1-jan-2027-second-ai-session). This is class B storage (100-1,000 years) of plant carbon, **not durable removal from ordinary air**. 1 January 2027. `python3 boiler_char.py` (seed 20261231, 200,000 draws) rebuilds the tables. Tags: [S] read in a source, [D] derived, [A] assumed, [U] unverified or seen only in a search summary. Sources: [sources.csv](sources.csv).

## Findings

1. **It does not pass $20, $50 or $100 in expectation.** For a 5,000 t/day sugar mill expected cost is **$134 per net tonne CO2** with a pyrolyser added beside the boiler [D on A]. **Retuning the boiler's own grate gives no net removal in expectation**: in the only bagasse tests found, cutting the air left just 1-4 % of the fuel's carbon in the ash, and mills already leave about 2 %.
2. **With every input at its mode it is $78 (pyrolyser) and $747 (retuned grate).** Both are above the reviewer's $60 guess, and both assume everything works.
3. **It does not become the study's cheapest class B route.** Buried forest slash stays at about $85 expected, $72 with its best design.
4. **Char that boilers already make mostly cannot be counted.** It is dumped or spread, so its carbon is already stored. Only *extra* carbon, kept instead of burned, counts.
5. **The free-fuel premise is undocumented.** No source opened measures how much residue mills burn only to be rid of it.

## What exists

| Material | Carbon | Where it goes |
|---|---|---|
| Bagasse fly ash | about 20 % at two Brazilian mills, bottom ash under 2 % ([search summary](https://www.researchgate.net/publication/369913869) [U]); 60 % C and 0.62 % H in [one sample](https://pdfs.semanticscholar.org/47ed/d51a403bac3d414d4a7d60d56ff26be57049.pdf) [S], H/C about 0.12 [D] | dumped [S]; spread on cane fields in Australia [U] |
| Rice husk grate boiler ash (India) | unburnt carbon 7.0 %, 8.8 %, 0.2 % at [three mills](https://prod-qt-images.s3.amazonaws.com/indiawaterportal/import/sites/default/files/iwp2/Guidelines_for_rice_milling_industries___CPCB__2012_.pdf) [S] | own landfill, low-lying ground, some sold to farmers [S] |
| Husk gasifier char (Cambodia) | 35 % C, 0.17 % H, char about 35 % of husk (measured units 10-35 %) [S, [Shackley 2012](https://www.apn-gcr.org/wp-content/uploads/2020/09/3f28b49595a5a94688cd1c5b29464255.pdf)] | often a disposal problem [S] |

**Char taken off boilers on purpose** exists, at wood boilers that sell power:

- [Pacific Biochar](https://registry.isometric.com/supplier/spl_1JWTY1R161S033FC) at a sawmill cogeneration plant in Scotia, California: about 10,600 t CO2 of credits a year, 11,090 certificates issued [S]. Its retrofits have been quoted at $6-10 million a plant [U].
- [Freres](https://betterbuildingssolutioncenter.energy.gov/sites/default/files/attachments/Freres%20Engineered%20Wood%20Combined%20Heat%20and%20Power%20and%20Biochar%20Case%20Study.pdf), Oregon, sells char left by its boiler without changing combustion [S].
- Douglas County Forest Products reported 4,414 dry t of boiler char in 22 months [U; the registry page did not open].
- A [2019 Washington study](https://wpcdn.web.wsu.edu/cahnrs/uploads/sites/44/Biochar-Production-in-Biomass-Power-Plants-.pdf) models 15 % char yield for 15 % less power (its text gives 30 % for a similar Oregon plant), minimum price about $150 a tonne of char [S].

No programme taking char off a sugar, rice or palm mill **boiler** was found. In Cambodia, HUSK runs separate pyrolysers at a rice mill.

**Surplus.** Low-pressure sugar mills can burn all their bagasse [to avoid disposing of it](https://www.unido.org/sites/default/files/unido-publications/2025-07/Unleashing%20the%20Power%20of%20the%20Sugar%20Industry%20Report.pdf) [S]. Yet inefficient, steam-hungry mills have [no surplus at all](https://link.springer.com/article/10.1186/1754-6834-7-105) [S]. Both look like "incineration" from outside. The first report also says excess bagasse is discarded around mills, and that only one mill in Tanzania holds a power export license [S]. No source found gives the share of the world's mills that sell no power.

## The deployment priced

A tropical cane mill, 5,000 t/day for 150 days, no power export, 112,500 t of dry bagasse a season [D, A]. Char goes back to cane fields with the filter cake. A trial burn, fuel metering and the permit come before the capital. No such mill was identified.

| | Retuned grate | Pyrolyser beside boiler |
|---|---:|---:|
| Fuel carbon kept as char, all of it [A] | 1-3.7 %, mode 2.5 % [D on S] | 12-25 %, mode 20 % |
| Capital [A] | $1.2 M | $8 M |
| All inputs adverse | no net removal | no net removal |
| Central | $747 | $78 |
| Best-defensible (12,000 t/day, high retention) | $112 | $44 |
| Paper floor, everything good at once | $23.3 | $19.9 |
| **Expected** | **no net removal** | **$134** |
| 10th / 50th / 90th percentile | $890 / no removal / no removal | $86 / $234 / no removal |
| Draws at or below $20 / $50 / $100 | 0 / 0 / 0.02 % | 0 / 0.1 / 19 % |
| Net t CO2 a year: expected; if running | -47; none | 8,370; 15,100 |
| Expected once trial and permit have passed | no net removal | $125 |

Central lines for the pyrolyser, per net tonne: capital $30, upkeep $23, haul and spreading $13, registry, lab and records $11, labour $1.

**Why expected is well above central.** Expected cost is all spending divided by all tonnes over every draw, so the pyrolysers that work carry the bills of the 45 % that remove nothing (assumed: 15 % plant failure, 25 % no real surplus, 8 % no permit, 5 % not additional). The ranges also lean to the costly side. For the retuned grate 85 % of draws remove nothing, and the average tonnage is slightly below zero because methane and hauling outweigh the little extra carbon.

**Other cases (expected, pyrolyser).** 2,000 t/day mill: $190. 12,000 t/day: $100. **A mill that sells power: $523**, because lost export costs money and, on an assumed coal-heavy grid, cancels about half the removal. **A mill with no surplus that buys fuel to replace the heat: $463** at an assumed $1.5-6 per GJ. Capital at 5 % or 12.5 %: $116 or $171. No registry fee: $125. The retuned grate gives no net removal in every one of these cases, and at a rice mill with 8,000 t of husk a year.

## Storage and emissions

- **Persistence.** The study's [Woolf 2021](https://lehmannlab.cals.cornell.edu/files/2021/11/EST-55-14795-14805-2021-Woolf.pdf) figure is used: 76 % of char carbon remains at 100 years (range 66-85 %). The rest is lost within the century and earns nothing. About 17 % would last 1,000 years; none is claimed as class A. Boiler char's low H/C suggests it is not worse; [Puro's formula](https://7518557.fs1.hubspotusercontent-na1.net/hubfs/7518557/Puro%20Biochar%20Methodology%20-%20Edition%202025%20-%20Approved%20Version%20-%20Pending%20Copy%20Edit.pdf) gives about 84 % at H/C 0.1 [D].
- **Baseline.** 2 % of fuel carbon is deducted as ash the boiler already leaves. Puro's retrofit rule requires this deduction [S].
- **Emissions charged:** extra methane (assumed, never measured), hauling, plant construction, lost grid power where relevant. **Not priced:** soot, nitrous oxide. Dust control is assumed inside the capital.
- **Fees:** [Puro's list](https://puro.earth/certified-carbon-credits/fees/) [S], plus assumed lab, audit and records costs.

## How much

| Pool burned only to be rid of it (share is assumed) | Mt CO2 a year: low / central / high |
|---|---|
| Bagasse: 3 / 10 / 20 % of about 291 Mt dry | 0.6 / 4.6 / 15 |
| Husk in boilers: 0 / 5 / 15 % | 0 / 0.8 / 4 |
| Sawmill, pulp, palm, shells: 0 / 5 / 15 % of an assumed 100 Mt | 0 / 0.8 / 4 |
| **All, technical** | **0.6 / 6 / 23** |
| At the central cost (half the mills large enough, assumed) | 0.3 / 3 / 11 |
| At up to twice it (four fifths, assumed) | 0.5 / 5 / 18 |

Cane is about 1.9 Gt [U], husk 120 Mt [S]; every disposal share is assumption.

## Comparison and ruling

| Route (class B unless stated) | Central | Expected |
|---|---:|---:|
| **Char from a pyrolyser beside the boiler, this note** | **$78** | **$134** |
| Char from a retuned grate, this note | $747 | no net removal |
| Buried forest slash ([agenda](../agenda_e20/README.md), [expected](../expected/README.md)) | $77 | $85; $72 if only piles sure to burn are buried |
| Field-kiln biochar ([rebuild](../replication/biomass/README.md), [expected](../expected/README.md)) | $112 | $150 |
| Organic slurry injection ([slurry](../slurry_e20/README.md); class unproven) | $291-708 | $739-1,200 |

Sellers [ask about $87 for biochar credits, $80-120 on multi-year contracts](../claims_e20/README.md). Those are prices, not costs.

**Ruling.** Above $20, $50 and $100 in expectation. Carry **$134**, for a pyrolyser added beside the boiler. That is a little below field kilns ($150), a gap too small to trust. Retuning the grate is not a removal route on present evidence. The pyrolyser is not the study's cheapest class B route. Even 12,000 t/day mills come to $100, above slash, and large mills without power export are not documented. Do not quote the central $78 as the expected cost.

## The measurement that matters most

**One mill, one season, run for char:** weigh fuel in, char out and residue left over, and analyse the char's carbon and hydrogen. It settles the two dominant swings: whether spare fuel exists (none means no route) and how much carbon is kept (for a pyrolyser 12 % gives $112 and 20 % gives $78 at central inputs). A trial costs about $120,000 [A]. It cannot by itself reach $20: with trial and permit passed, expected cost is still $125 or more.

## Limits

Retrofit behaviour on bagasse, capital, methane, disposal shares and every probability are judgments. Wiley, one conference publisher, Sugar Research Australia and a US Forest Service page refused access and were not retried.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** Two runs of the original script gave identical CSVs, and the README figures matched them. Re-opened: the fly ash review (60.04 % C, 0.62 % H), the Indian husk ash table (6.98, 8.83 and 0.24 %), the Cambodian char paper (35 % C), the Washington study, the African sugar report, Puro's baseline rule and fees, and the Californian registry page (about 10,600 t a year; first issue 3,042 credits in December 2025; no price shown). Expected cost is total spending over total tonnes. Existing ash carbon is deducted. Boiler char, with little hydrogen, should last at least as well as kiln char, so 76 % is if anything cautious. The slash, kiln and credit-price cells match their notes.

**Corrected (old to new).**
- **Char kept by a retuned grate** was cut from 8 % to 5 %; this was still too high (see the correction below). [Tests on three Cuban bagasse boilers](https://zaguan.unizar.es/record/168412/files/texto_completo.pdf) found 0.07-0.30 kg of carbon per kg of fly ash as air was cut [S]. At their 4 % ash that is about 1-4 % of the fuel's carbon [D]. Less air also raises carbon monoxide.
- **Capital now grows with mill size** (power 0.6 [A]). It had been the same $1.2M or $8M at 2,000 and 12,000 t a day, which made large mills look cheap: with a pyrolyser $73 becomes $100.
- Pyrolyser: $134 expected and $78 central, both unchanged. The retuned grate was $112 expected and $57 central; its present figures are below.
- Added: a mill that must buy replacement fuel. Its price inputs were listed but never used. The slurry figure is updated.

**Weak points.** No bagasse boiler has been run for char. More char means more dust for the scrubber, and that risk is only the assumed 30 % failure chance. The 25 % chance of no surplus is a guess; the worldwide share of mills without power sales was not found. The mill efficiency article did not open here (a sign-in redirect), and the Brazilian ash figures remain a search summary. $25,000 a year for verification looks low. The supply table assumes 8-20 % of carbon kept, so it applies only to pyrolysers, not to retuned grates. Nitrous oxide, soot and carbon monoxide are not priced.

**Corrected after the source audit (1 Jan 2027):** the [audit](../evidence/verification_e20/README.md) is right. I had read the top of the graph's axis (0.4) as a result. The measured points in Figure 2 run from about 0.07 to 0.30 kg of carbon per kg of fly ash, so 1-4 % of fuel carbon, not up to 6 %. The paper adds that below an air ratio of 1.2 burning becomes unstable and stops, so cutting air further is not a way out. The retuned grate's share goes from 2 / 5 / 12 % to 1 / 2.5 / 3.7 %: central $97 to $747, best-defensible $33 to $112, expected $168 to **no net removal**. The pyrolyser does not use this limit (its 12-25 % is for a separate unit, with an assumed range), so $134 stands.

**Ranking.** No class B row in the [action list](../agenda_e20/README.md) changes: slash stays first at $85, or $72.

**For the summary page:** Making char in a pyrolyser added at a sugar mill that burns surplus bagasse is expected to cost about $134 a net tonne (class B), more than burying slash; retuning the boiler itself gives no net removal, and no mill with a measured surplus was found.
