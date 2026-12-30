# Ocean iron fertilization against the $5 test

31 Dec 2026. Desk study by an AI with AI checks only: no measurement, no expert review.
`python3 iron.py` reproduces every calculated number and writes the CSVs. Links: `sources.csv` (keys in brackets).
Tags: [S] read in an opened source, [D] derived in the script, [A] assumed, [U] unverified.

## Findings

1. **No measured or expected case reaches $5. The central estimate is about $310 per net tonne** for carbon stored below 1,000 m [D]. It is fragile: a higher published N2O offset, or half the air-sea replacement, leaves no net removal.
2. **A parameter set below $5 exists only as a stacked best case ($2.35), which is not a result.** It multiplies independent best values: the largest bloom (one experiment), deep export seen once, and atmospheric replacement, offsets and costs that nobody has measured. See "What the best case stacks". One published figure is also below $5 ($3.58); it is a partial claim, not a result (see "Published costs").
3. **Iron is not the problem.** It costs $1.45-2.48 per tonne of carbon fixed [D]. About 3% of a typical bloom's carbon passes 1,000 m [D]. With the median bloom, $5 needs a net removal equal to 35% of bloom carbon at the cheapest costs and 85% at central costs [D].
4. **Without EIFEX, the closest case that delivers carbon to bottom water is $32-76/t**, averaged over a modeled programme on the Antarctic shelf where that water lies near 200 m [D]. It leaves out nutrient robbing, a dedicated ship and legal costs.
5. **Storage is class B at best** (100-1,000 years), and much of it is class C. No variant is class A.
6. **It is not currently deployable for credit** under the London Convention and Protocol decisions.

## What the best case stacks

| Factor at its best | How often measured |
|---|---|
| Bloom carbon 15.6 t C/km2 | once (SEEDS, North Pacific, no deep export seen); seven blooms give 2.5-15.6 |
| Half of bloom carbon below 1,000 m | once (EIFEX); its authors say the lines of evidence each carry "important uncertainties" |
| All deep carbon replaced from the atmosphere | never; model (model efficiencies run from 2% to about 50%, over different depths and times) |
| Nutrient robbing 5%, N2O 2% | never measured as offsets; models |
| Iron and delivery $55/km2, MRV $2/km2, overhead 10% | never; estimates and assumptions |

Using only values measured more than once (median bloom 9.7, export 0.28, attenuation b=0.96, mostly from unfertilized waters) gives **$78/t with every unmeasured factor still at its best, and $314 with them central** [D].

## The calculation

Cost per net tonne = (iron and delivery + MRV) x (1 + overhead), per km2, divided by 44/12 x [bloom carbon x (export x transfer x air replacement x (1 - robbing) - N2O x export) - fuel].

N2O and fuel are subtracted because they scale with carbon exported or area treated, so net removal can be negative.

| Factor | Best | Central | Worst | Source |
|---|---:|---:|---:|---|
| Bloom carbon, t C/km2 | 15.6 | 9.7 | 6.9 | Seven experiments [debaar2005] [D from S] |
| Share leaving 100 m | 0.50 | 0.28 | 0.10 | [bach2023] median of 122 values; [ward2025] range [S] |
| Share of that passing 1,000 m | 1.0* | 0.11 | 0.01 | Attenuation exponent 0.96 and 1.97 [bach2023] [D from S] |
| Replaced by atmospheric CO2 | 1.0 | 1.0 | 0.5 | [bach2023], model [S] |
| Nutrient robbing | 5% | 7% | 25% | [ward2025] [S] |
| N2O, share of exported carbon | 2% | 5% | 7.5% | [ward2025] [S] |
| Fuel, t C/km2 | 0.01 | 0.01 | 0.01 | [bach2023] [S] |
| Iron and delivery, $/km2 | 55 | 104 | 203 | [bach2023] model 39/74/145 [S], times 1.40 inflation [A] |
| MRV, $/km2 | 2 | 16.5 | 113 | See below [D/A] |
| Overhead | 10% | 25% | 40% | [A] |
| **Net t CO2/km2** | **26.6** | **0.48** | **-0.22** | [D] |
| **$/net t** | **2.35** | **314** | **no net removal** | [D] |

*Only together with 0.50: EIFEX reported at least half the bloom biomass below 1,000 m [smetacek2012, abstract].

**Iron per tonne of carbon.** The realized C:Fe ratio was 5,620 overall and 4,347 in Antarctic waters, against 16,595 in the best experiment (SEEDS) [S, debaar2005]. The developer claim implied one ton of iron per 30,000 tons of carbon [S, boyd2008].

## Variants

| Case | $/net t [D] |
|---|---:|
| Best physics, chartered-ship MRV | 2.94 |
| Best physics, central costs | 5.65 |
| EIFEX export on the median bloom, best costs | 3.80 |
| The same, if 1 bloom in 4 behaves this way | 15.2 |
| The same, 1 in 13 | 49.4 |
| Central physics, best costs | 130 |
| 100-year inventory, best / central (class C) | 4.80 / 51 |
| Ross Sea patch model, best / central costs (100-year, class C) | 5.82 / 14 |
| Southern Ocean patch model, best / central costs (100-year, class C) | 11.4 / 27 |

- **Hit rate.** At best costs, 76% of median blooms would have to export like EIFEX to average $5. Of 13 experiments, EIFEX is the only one with significant export to deep layers. Four followed the bloom from start to finish [S, yoon2018], so 1 in 4 is the kinder reading.
- **100-year inventory** (rows above) counts all carbon still out of the atmosphere at year 100, including shallow storage. Model uptake per tonne exported ranges from 2% (iron lost after use) to 33%, 42% and 51% [S, sarmiento2010, oschlies2010]. At 2% the central cost is about $1,040.
- **Patch models** [sarmiento2010] assume added iron is largely retained for decades. Ross Sea yields about 1.1 Mt/yr on 104,000 km2 [D], untested in the field.

**Cross-check.** Re-running Bach's published distributions gives no net removal in 59% of cases at 1,000 m (paper: 58%) and $0-100 in 98% at 200 m (paper: 98%). With measured bloom sizes, ship MRV, overhead and 2025 dollars, at most 0.1% of draws at 1,000 m and 0.5% at 200 m fall at or below $5 (0.8% and 9% in Bach's dollars with modeled blooms) [D].

## Published costs

| Source | $/t CO2 | Scope |
|---|---|---|
| Markels & Barber 2001 | about $2 per ton of **CO2** [S, markels2001] | Developer's poster: intended sales price including verification, overhead and profit; cost $1. No commercial trial |
| Boyd 2008 | 30-300 per ton **C** as printed (8-82 per t CO2) | The same $2, misread as per ton of carbon, rescaled by iron ratio. From the poster's unit: 30-300 per short ton CO2, 33-330 per tonne, before inflation [D] |
| Harrison 2013 | 457 | [U], search excerpt |
| Bach 2023 | <100 on shelves, >>1,000 offshore | No MRV, permits or ship purchase [S] |
| Emerson 2024 | <25 best and intermediate, >400 worst, with MRV | As quoted by [buesseler2024] |
| Ward 2025 | 205 first plant, 180 at 10 Mt, range 18-53,000 | Includes ship MRV; 10% discount rate, not this study's 7.5% [S] |
| Taqieddin 2024, electrochemical iron | **3.58, partial claim, not a result** | Desk estimate: solar panels and iron electrodes only; no logistics, MRV, offsets or measured carbon uptake [S] |
| NASEM 2022 | under 50, without monitoring | [U], search excerpt; chapter returned 403 |

**The $3.58 claim** [S, taqieddin2024]. $60,000 of solar panels, iron electrodes and platform releases 16.75 t of iron over five years into 10,000 km2, taken to remove 16,760 t of CO2 from the atmosphere. Beaker and tank tests (up to 40 L) measured iron release and pH; no plankton growth, export or air-sea uptake was measured. The 1,000 t CO2 per t Fe (molar C:Fe 1,270) is assumed from a cited "1:1000", with no separate export or uptake factor, although the paper's introduction cites 3% of organic carbon reaching the deep ocean. It excludes logistics (it offers $7.16 if doubled) and gives no durability for its own system. Its sizing also runs the panels at full current day and night, and counts one 1 nM enrichment over five years with no iron loss.

| The same case in `iron.py` [D] | $/net t |
|---|---:|
| As claimed / with 7.5% capital recovery | 3.58 / 4.42 |
| Claimed removal + one float / chartered-ship MRV, 10% overhead | 11 / 15 |
| Claimed removal, central MRV and 25% overhead | 17 |
| Its iron at the realized C:Fe 5,620, central physics and costs | 261 |
| Its CO2 taken as carbon fixed, central physics and costs | 1,150 |

The first four rows accept the claimed removal, which is 23% of the carbon fixed at C:Fe 5,620; the central chain here removes 1.4% and the stacked best case 46%. The platform replaces the ship for delivery, but moving, mooring and servicing it are uncosted. The legal position is the same as for any iron fertilization.

Ward's operating costs alone are $89/t [D]. Its best case, with no research vessel and maximum learning, is still $18.

Units: the poster says "about $2.00/ton of CO2"; Boyd says the claim "was based on $US 2 US ton-1 C".

Bach's printed inputs do not reproduce the printed $51/km2: the equations give 13 days of spreading and $61; the 27 days in the text give $39 [D]. Both lie inside the range used.

## Durability

- Median storage time is about 21 years for carbon released near 200 m and 508 years near 2,100 m, as global averages. Times are generally shorter in the Southern Ocean, but longer where bottom water forms along the Antarctic margin [S, siegel2021]. The shelf case is therefore marked B-C, not demonstrated B.
- For carbon following a normal sinking profile, 25% remains after 100 years [S, siegel2021].
- Even at 2,100 m, retention over 50 years is weaker along the Antarctic Polar Front, where deep water upwells [S].

Adjusted with the methods in `../bio/`:

| Method | Multiplier | $2.35 stacked case | $2.94 case |
|---|---:|---:|---:|
| Renewal every 100 years, 2.5%, flat price | 1.09 | 2.57 | 3.22 |
| Damage value, 100 years, no risk / 1% yearly risk | 1.43 / 2.13 | 3.36 / 5.00 | 4.21 / 6.27 |
| Linear tonne-year, 400 years | 2.5 | 5.87 | 7.36 |
| Renewal, price rising at the discount rate | 10 | 23.5 | 29.5 |

## Verification

- A chartered ship at $50,000/day for 198 days over Ward's area is $16.5/km2 [D from S]. In the central case that is $43 per net tonne with overhead. Buying the ship raises it to about $113/km2.
- The best case is one $106,000 float per 10,000 km2 for five years [A; float cost D from gobgc]. Nobody has shown this can verify a tonne.
- Export inside a patch and a control can be measured. Air-sea uptake, downstream robbing and century-scale return can only be modeled [S, buesseler2024].
- The ExOIS research plan needs $160 million over five years; NASEM estimated $290 million [S, buesseler2024]. Neither is in the costs above.

## Law

- The 2008 and 2010 resolutions still apply: only legitimate scientific research should proceed. They are not legally binding in themselves [S, lp4_2013, opiniojuris2026].
- The 2013 amendment would make this binding. It bars direct financial gain from an experiment [S, lp4_2013]. It had nine acceptances at the 2025 meeting [S, imo_lc47] and was still not in force in November 2026 [S, opiniojuris2026].
- The October 2026 frameworks cover research proposals, not commercial deployment [S, imo_2026].
- The cheapest sites, near Antarctica, fall under three overlapping legal regimes; part of the Ross Sea region is a marine protected area [S, bach2023].

## Sensitivity and the decisive measurement

| Factor, central to best | Cost falls from $314 to | Gain |
|---|---:|---:|
| Transfer from 100 to 1,000 m | 32 | x9.7 |
| Export at 100 m | 170 | x1.8 |
| Iron and delivery | 186 | x1.7 |
| Bloom carbon | 189 | x1.7 |
| N2O | 193 | x1.6 |
| MRV | 276 | x1.1 |

No single factor reaches $5. **The measurement that matters most is the share of added bloom carbon that passes 1,000 m, relative to an unfertilized control, followed through bloom collapse and repeated at several sites.** For a median bloom, if net removal averages below about 35% of bloom carbon (22% for the largest bloom), $5 is ruled out even at the cheapest costs here.

## What is known

- **Measured:** iron causes blooms; DIC drawdown; no export increase in LOHAFEX [martin2013, abstract via search]; deep export once.
- **Never measured in the sources opened:** net atmospheric CO2 removed by any fertilization, repeatability of deep export, a season-long or 10,000 km2 deployment, or any verified cost per tonne.

## Gaps

- Not opened: NASEM 2022, Emerson 2024, Harrison 2013; full texts of Smetacek 2012 and Martin 2013; the Bach and Ward supplements. Methane was not quantified.
- Overhead, float density and inflation are assumptions. Combining the largest bloom with EIFEX export mixes two different experiments.
- Fisheries losses, liability and dedicated vessels are not in the calculated cases, so these are more likely too low than too high.

## Independent check (31 Dec 2026, second AI session)

**Held:** script and CSVs matched the README; a rebuild from `factors.csv` reproduced the best, central and 1-in-4 values; unit conversions; the EIFEX abstract, Yoon, de Baar Table 3, Bach, Ward, Siegel, Oschlies, Sarmiento, Law (for Jin & Gruber) and the London Protocol status.

**Corrected:**

- Best-case iron and delivery: $39 -> $55/km2 (Bach's inputs are Harrison 2013 prices). Best case $1.70 -> $2.35; ship MRV $2.30 -> $2.94; inventory best $3.48 -> $4.80; median-bloom EIFEX $2.75 -> $3.80; 1 in 4 $11.0 -> $15.2; hit rate 55% -> 76%; needed share 26% -> 35%; central physics at best costs $94 -> $130; durability rows too.
- Markels unit: unresolved -> per ton of CO2. Boyd's $8-82 rests on a misread unit.
- Headline: "can be reached on paper" -> stacked case only, with a $78-314 repeatedly-measured case added.
- Shelf class B -> B-C; patch models labelled C.
- "Closest approach that does not rely on EIFEX" -> closest one reaching bottom water.
- Explanation of Bach's $51 inconsistency reworded.

**Added later:** Taqieddin 2024 ($3.58), run through the factor chain; $11 or more once monitoring and overhead are added. Conclusion unchanged.

**Not checked:** Smetacek and Martin full texts; Gnanadesikan 2003 and Jin & Gruber directly; Emerson, Harrison, NASEM; supplements. The Monte Carlo was read, not re-implemented.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Rebuilt and checked.** Counting what is still out of the air after 100 years: no net removal at worst, $161 central and $16 at the best defensible, not $51 and $4.80 ([ocean rebuild](../replication/ocean/README.md)). It is class B only for the counted share; most sunk carbon is class C. Counted over 1,000 years, nothing is left centrally and the best is $25, not shown to be class A.
- **Figures below $5.** The $2.35 and $4.80 are paper cases that stack the best value of every input, and the $5.65 with central costs still assumes the best physics. Free monitoring would leave the $16 case at $7.4. The $314 central, which counts only carbon below 1,000 m, was kept, not rebuilt.
- **Registry and verification fee.** The stacked best case pays $2 per km² for monitoring, about $0.08 per net tonne, and no registry. Published durable-registry prices at 1 Mt/y are about $1.0 (Puro, auditor extra) and $3.0 (Isometric) ([verification](../evidence/verification/README.md)). If similar fees applied, $2.35 would become about $3.5 or $5.7, and $2.94 about $4.1 or $6.2 [D]. The [macronutrient note](macronutrient/README.md) charges $3 for the same step. Whether either registry has a method for this was not checked. The central $310 is not affected.
