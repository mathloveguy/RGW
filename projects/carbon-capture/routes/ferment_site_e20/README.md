# Which site gives the cheapest stored fermentation CO2?

AI model results from desk work; nothing measured; nobody contacted; no expert review. 1 January 2027. 2025 USD per net tonne, storage class A assumed (1,000 years or more), every cost, no subsidies, credits or revenue.

**Result: choosing among real sites does not lower the figure. Marquis (Illinois), unbuilt and with its permit under appeal, stays the cheapest at an expected $47; One Earth (Illinois), where the capture plant is already built, comes to $64 and a North Dakota paper case to $52, and an expected $30 needs several things together that no document shows.**

This is **not air capture by machine**: the crop took the carbon from the air and fermentation gives it off nearly pure.

`python3 -B ferment_site_e20.py` rebuilds every CSV; it imports [../biogenic_cut_e20](../biogenic_cut_e20/README.md) and [../hub_e20](../hub_e20/README.md). Tags: [S] read, [D] derived, [A] assumed or judged, [U] search summary or press only.

## 1. The three priced

| | Marquis, Hennepin IL | One Earth, Gibson City IL | RoughRider, Glen Ullin ND (**paper case**) |
|---|---|---|---|
| Configuration | own plant, about 1 Mt CO2, own well, no trunk pipe | built capture (about 0.46 Mt), one well first, 5.4 mile pipe | new 240 M gallon plant, 15 mile pipe |
| Who issues the well permit | EPA: issued April 2026, on appeal | EPA: draft out | state: issued to another company, **voided by a judge in March 2026**, appeal pending |
| Floor | 21 | 30 | 27 |
| If it works and is allowed | **47** | **57** | **48** |
| **Expected** | **47** | **64** | **52** |
| 10th / median / 90th | 37 / 43 / no removal | 52 / 59 / no removal | 46 / no removal / no removal |
| Draws at or below $20; $30 | 0; 0 | 0; 0 | 0; 0 |
| Net Mt a year, expected (if it works) | 0.72 (0.85) | 0.24 (0.36) | 0.17 (0.51) |
| Draws that remove nothing | 15% | 31% | 68% |

Cost lines ([lines.csv](lines.csv)): capital $21, $30, $23; power about $10 at all three; upkeep and labour $6-9.

- **Marquis** is the [earlier design](../biogenic_cut_e20/README.md), unchanged. The appeal was still listed as active on 1 January [S].
- **One Earth** had spent [$59.5 million on its sequestration project](https://www.sec.gov/Archives/edgar/data/0000744187/000093041326003623/c118173_10q-ixbrl.htm) by 31 October 2026, with capture and compression built [S]. It still needs the EPA permit (expected January 2027), a state pipeline certificate and a county permit that [McLean County refused in 2023](https://www.25newsnow.com/2026/12/11/proposed-co2-pipeline-advances-state-level-local-approval-remains-outstanding-mclean-county/) [S, press]. A built plant does not make it cheaper: it is half Marquis's size, and well, pipe and monitoring are still to pay. With permits certain it is $57.
- **RoughRider** would reuse a storage site whose [state permits a judge voided in March 2026](https://www.yahoo.com/news/articles/summit-permit-co2-storage-voided-230011567.html) [S, press]. The company says it will not need the law that was struck down [U]; the state Supreme Court heard argument on 30 November and no ruling was found [U]. Plant size, the site about 15 miles away and a 2029 start are [S, trade press](https://bioenergytimes.com/roughrider-energy-plans-240-million-gallon-corn-ethanol-plant-in-north-dakota/); CO2 tonnage is [U], pipe length is taken from that distance [D] and pipe diameter, cost terms and odds are [A]. The plant is not built and its finance is not shown. Its CO2 exists only if the plant is built, so whether storing it counts as removal is the owner's rule to set.

A documented check on the cost model: One Earth's spending is $130 per yearly tonne captured, inside the model's $97-157 for that size ([capital_check.csv](capital_check.csv)). The scope may include studies. It gives no reason to lower the modelled equipment cost.

## 2. Other candidates, not repriced

| Site | Expected, from earlier notes | Standing |
|---|---:|---|
| Pekin with Peoria IL (paper) | 48 | no permit found ([hub_e20](../hub_e20/README.md)); one partner has since signed with another developer |
| Cardinal IN | 55-56 | permitted |
| FS, Brazil | 64 | built, not licensed |
| ADM Decatur IL; Red Trail and Blue Flint ND | 67-75; 77-79 | injecting |

I found no existing ethanol plant of Marquis's size over suitable rock in a state that issues its own well permits; the search was short. Canada was not searched. Nothing was found on storage at Brazil's other large corn-ethanol maker [U]. The Kansas and Colorado projects with new permits are small (0.15 and 0.14 Mt a year).

## 3. What an expected $30 would take

Marquis with the permit standing, each row adding to the one above ([levers.csv](levers.csv)). These are **suppositions, not findings**, and none may be quoted as a cost.

| Supposed | Sum | Can an operator choose it? |
|---|---:|---|
| As modelled | 47 | |
| Permit surely runs beyond six years | 41 | can apply; EPA decides |
| Power at $45/MWh, not about $76 | 37 | can seek a contract; no such price shown here |
| Equipment at 1.3 times the engineering estimate, not about 1.65 | 34 | can bid hard; built plants ran 1.4-1.9 |
| Registry at $0.50 a tonne | 32 | no |
| Well filled to the permitted 1.5 Mt a year (**paper**) | 27 | needs about 0.4 Mt more CO2 on site; no such plan found |

Filling the well alone, without the power, equipment and registry rows, gives $35. No row brings any draw to $20 except a supposed 3 Mt single site (35% of draws, sum $21), larger than any ethanol plant. So $30 needs nearly all of: more CO2 than Marquis makes, cheap power, cheap equipment and a longer permit. The appeal odds barely move the cost per tonne (47.1 against 47.2); they move the tonnes.

## 4. Design choices that do matter

- **Wait for permits** before drilling and laying pipe; the model already does, and [hub_e20](../hub_e20/README.md) found building first $2-13 dearer.
- **Size and no trunk pipe.** These are why Marquis leads.
- **Power contract:** worth about $4 at each site, if $45 can be had.
- **Monitoring after injection:** Marquis asked for [5 years](https://www.epa.gov/system/files/documents/2022-12/Marquis_Narrative.pdf) [S]; its filed assurance covers 12. Illinois law asks for [at least 30](https://www.osti.gov/servlets/purl/3012696) [S], so 5 is not available (see the check).

## What carries the result

1. **Marquis capital** ($21 of $47): a model; no spending has been published. A filed cost report would settle it.
2. **Power price** (about $10): utility averages [A]. The plants' contracts would settle it.
3. **One Earth only:** permit odds (EPA 0.95, pipeline 0.90, county 0.80 [A]). County odds of 0.60 give $72. The county vote settles it.

For RoughRider the court and finance odds (0.65, 0.90, 0.55 [A]) set the tonnage; if both were certain it would be $48.

## Changed after a first result

No input or design was changed. One favorable bound was added afterwards: One Earth without the assumed $3-12 million of outside study money and without a carrying charge while waiting gives $58, not $64 ([sensitivity.csv](sensitivity.csv)). Leaving out all capital already spent gives $41, which breaks the every-cost rule and is not comparable.

## Limits

- One Earth's draft permit, fact sheet and feasibility cost estimate were not read. Upkeep at every site is scaled from ADM.
- Several pages refused access; see [sources.csv](sources.csv). Much of this CO2 would also be claimed as lower-carbon fuel, which would shrink countable removal.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two runs gave identical CSVs, and the README matched them. The script imports the sibling folders' own files; Marquis returns the same $47.2 and 0.721 Mt as [biogenic_cut_e20](../biogenic_cut_e20/README.md). One Earth's $59.5 million, finished capture plant and 17 August 2026 draft permit were re-read in the company's filing.

**Permits, on regulators' pages where they opened.**

- Marquis: [EPA issued it in April 2026](https://www.epa.gov/newsreleases/epa-approves-carbon-storage-permit-putnam-county-illinois) for 1.5 Mt a year over six years [S]; appeal UIC 26-01, filed 7 May 2026, is on the board's active list [S].
- One Earth: EPA's notice was seen only as a search summary (three permits, comments closed 23 September 2026) [U]; the company still awaits the decision [S].
- RoughRider: North Dakota's regulator did not answer. Press reports that the permits were **voided**, not merely in court; the text above is corrected. With odds of 0.40 instead of 0.65 that the permit is restored, $56 instead of $52.

**Missed by the note: Illinois's own law.** It asks for a state permit beside EPA's, at least 30 years of monitoring after injection and $25 million of insurance [S, a University of Illinois report]. The model funds 12 years. Priced roughly [A], Marquis goes from $47.2 to **$47.9** and One Earth from $64.2 to **$65.9** ([sensitivity.csv](sensitivity.csv)). The headline is left alone, as the change is within rounding of the inputs; the extra state permit is a further chance of refusal that is not weighted.

**Better sites missed?** None found in a short search. Plants already injecting cost more in the study's notes ($75-79); PureField in Kansas injects but at up to 0.15 Mt a year [U]; the Nebraska plants piping CO2 to Wyoming are in [hub_e20](../hub_e20/README.md) at $67-70.

**Figures to carry:** Marquis floor $21, if it works $47, expected $47 (about $48 with Illinois's monitoring rule); One Earth 30 / 57 / 64; RoughRider 27 / 48 / 52, its storage permit void. All unfinished projects, class A assumed, not capture from ordinary air.

