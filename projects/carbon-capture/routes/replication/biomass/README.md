# Blind rebuild: buried biomass and field-kiln biochar

31 December 2026. **Blind rebuild by a second AI session. Desk work only: nothing was measured and no expert reviewed it.** My figures were saved in [frozen.csv](frozen.csv) at 05:21 before I opened any of the study's notes. `python3 -B replication.py` rebuilds the other tables.

Costs are 2025 US dollars per net tonne of CO2, at 1 Mt per year unless stated. Tags: [S] read in the source, [D] derived, [A] assumed, [U] unverified. Every input is tagged in the script.

## Answer

1. **Burial: the study's $55 and $39 do not hold.** The $39 is a cost per tonne *buried*, with no net correction. The $55 uses an assumed net factor of 0.85, too high once decay methane is counted. Neither includes monitoring. Corrected, they become about **$72-91 central and $47 best** for bought wood residue, if it decays as little as trunk or softwood [A]; about $181 if it decays like branches in laboratory landfills (check below).
2. **The $55 does not cover crop straw.** Straw rots quickly when wet, so it needs a dry, lined cell. I get about $158.
3. **Biochar: the study's $100 and $23 hold.** I froze $114 and $20.
4. **Neither variant reaches $5 or $20.** The closest is biochar's frozen best case, $20.3 (reconciled $22), which rests on low pay [U], free dry residue and no soot. It falls to $17 only as a paper case.
5. **Both are class B.**

## Comparison

"Documented" means cautious inputs; no audited cost was found.

| Variant | Case | Mine, frozen | Study | Reconciled |
|---|---|---:|---:|---:|
| Wood in a clay-capped vault | documented | 254 | 200 | 200-254 |
| | central | 91 | 55 | **72-91** |
| | best, residue bought | not priced | 39 | **47** |
| | best, waste wood free at the landing | 25 | 11.5-22 | **25-32** |
| Crop straw in a dry, lined cell | central | 158 | 55 | **158** |
| Field-kiln biochar | documented | 470 | 1,071 | 470-1,071 |
| | central | 114 | 100 | **112** |
| | best | 20 | 23 | **22** |

At 10,000 t per year my frozen figures are $355, $141 and $48 for burial, and $492, $133 and $35 for biochar.

## Burial

Per tonne buried the builds nearly match: residue and vault are $26 and $20 in the study, $24 and $18 here [D]. The gap is the net. The study's $55 is $46.8 divided by 0.85, a factor taken from air-capture machines; its $39 is not divided at all. My central case keeps 68%:

- **Methane.** [Puro's burial method](https://docs.google.com/document/d/1FQvNgp9jH2LHYsqPpj8otCU25FIfSXYtrfl0r2FPYdk/export?format=pdf) assumes 8.8% of the carbon is lost in 100 years, half as methane [S]; unoxidized, that cancels 52% of the removal [D]. I use 5% [A] with 36% oxidized [S], which cancels 21%.
- **Other.** 5% baseline, 5% reserve [A], and $5 of monitoring and registry at 1 Mt per year.

**What supports low decay.** A log in waterlogged clay lost [at most about 5% of its carbon in 3,775 years](https://par.nsf.gov/servlets/purl/10545037) [S]. It is one survivor, not a sample. Wood dug from Sydney landfills showed [no significant mass loss at 19 and 29 years, and 17-18% carbon loss at 46 years](https://rune.une.edu.au/entities/publication/193af370-39a8-463b-9583-2cdac01f8be3) [S].

**Straw is different.** In [laboratory landfills](https://archive.epa.gov/epawaste/conserve/tools/warm/pdfs/Barlaz_Biodegradative_analyis_in_laboratory_scale_landfills.pdf) grass gave 144 mL of methane per gram and branches 63 [S]. That is 2.8 and 1.2 t CO2e per dry tonne, against roughly 1.5-1.8 t stored [D]. Wet burial of grassy residue could therefore cause net warming. Grass is my stand-in for straw [A]. Baled stover also costs more: [54.7 dollars per short ton before haul, in 2011 dollars](https://inldigitallibrary.inl.gov/sites/sti/sti/6308219.pdf) [D from S].

**Is waste free?** My $25 pays $12 per dry tonne for loading and nothing for the wood [A]. With collection, haul and digging all zero the best case is $5.5, a paper figure.

## Biochar

Yield, carbon content, 15 kg of methane per tonne of char and 76% persistence match. I used a $4.6 wage from search extracts and 15 person-days per tonne of char; the study's $6.5 living wage is better supported, its 10.5 days are no weaker (neither has a time study; a [Kenyan planning estimate](https://giz.de/en/downloads/giz2024-en-Potential_of_Biochar.pdf) gives 14 for kiln work [D]), and the differences cancel. I charge $8 per dry tonne of residue [A]; free residue gives $82. I left soot out of the cost; the study's treatment is better.

**Market check.** Artisan biochar credits were quoted at $100-120 in 2025 [U], close to both central figures. Burial credits are quoted higher, about $158 and EUR 120-170 [U], well above the $72-91 burial central: a warning that the model may be low.

## Storage class

| | Survives 100 years | Counts under a 1,000-year test |
|---|---|---|
| Wood vault | about 91% on the registry default; 95% central [A] | none demonstrated; physically possible if the clay stays wet and airless |
| Field biochar | [76%](https://lehmannlab.cals.cornell.edu/files/2021/11/EST-55-14795-14805-2021-Woolf.pdf) [S, 25 °C soil] | 17% of the carbon [S]; after kiln methane, no net removal in the central case, and $98 in the best |

Puro requires 100-year liability. [Isometric's module](https://registry.isometric.com/module/subsurface-biomass-storage), read after the freeze, requires dry biomass, a synthetic liner and 50 years of monitoring; a plain clay vault of green wood would not meet it.

## What decides each cost

- **Burial:** methane from buried wood ($76 at 1.4% decay; $157 at registry defaults). Free wood gives $51.
- **Biochar:** labour days times wage (about half the central cost), then methane ($97 at 5 kg per tonne, $160 at 30).

## Scale

India's surplus residue (about 178 Mt a year [U]), all charred, would give about 50 Mt of net removal [D]. No support was found for the study's 1,000 Mt per year.

## If the owner accepts class B

At 1 Mt per year the lowest defensible cost is about **$22-32 per net tonne**, only on favorable inputs: free slash near a burial site, or dry free residue charred by low-paid labour with little soot. At today's 10,000 t project size the same cases cost **$37-62**. Plan on **$70-180**. Accepting class B does not bring $5 within reach, and it transfers a century of liability to someone.

I agree with the study that burying mine-clearing debris in spoil is an avoided emission, not a removal.

## Limits

- Pit density, overhead, monitoring, wages, field checks and central decay are assumed. Wood-collection cost is a search extract.
- Zeng and Hausmann 2022 showed a browser check and was not read; the vault cost is the study's.
- Inflation and exchange rates are recalled. [sources.csv](sources.csv) records how each source was opened.

## Independent check (31 Dec 2026, second AI session)

AI desk check, not expert review. The script reproduced all CSVs byte for byte and matched `frozen.csv`; frozen figures are unchanged. `check:` rows in [results.csv](results.csv) hold the new cases [D].

**Confirmed.** The 0.68 arithmetic (0.89 best); Puro's 8.8% default, half methane, oxidation default zero; Woolf's 76% at 100 years and 17% at 1,000; the flame-curtain methane and particulate means; the study's $55 and $39 omit the corrections.

**Corrected.**
- **Branches.** Slash is largely branches. In [optimised laboratory landfills](https://pubmed.ncbi.nlm.nih.gov/27016683/) they lost 0-9.5% (softwood) and 17-29% (hardwood) of carbon, mean 14% [S, abstract]. A clay vault is probably slower [A]. At 14% the net factor is 0.33 and the central cost $181; at 29% methane cancels all removal. Puro's own defaults give 0.39 and $157.
- **Free slash.** It passes the free-material rule: loading and haul are charged, and pile burning is avoided. But $25 also assumes log-like density and 1.4% decay. Loose slash at 5% gives $32.
- **Small supplies.** $22-25 were 1 Mt figures. At 10,000 t the frozen bests are $48 (wood) and $35 (biochar).
- **Soot and methane.** Isometric [bars flame-curtain kilns](https://registry.isometric.com/module/biochar-production-distributed-small-scale/1.1) and, for the kilns it accepts, deducts 0.033 t CO2e per t char for soot [S]. With that, best is $22 and central $115. At 0.4 t (the study's low soot case): $26 and $156. Adding 30 kg methane: $39 and $269. At a 20-year methane horizon, which the artisan standard uses for offsetting, central removal vanishes [D from S].

**Reconciled** (class B; 1 Mt / 10,000 t per year). Extrapolating a 1 Mt supply of free slash is hypothetical.

| Variant | Worst | Central | Best | Counts at 1,000 years |
|---|---|---|---|---|
| Buried wood | 200-254 documented; none for wet branches | 72-91 (181 branches) / 141 (265) | 25-32 free, 47 bought / 48-62 free | none demonstrated |
| Buried straw, dry cell | no net removal if wet | 158 / 215 | not built | none demonstrated |
| Field biochar | 470-1,071 documented; none with high soot | 112 (to 269) / 131 (to 288) | 22 (to 39) / 37 (to 53) | 17% of carbon; net none central, $98 best |

**The study's figures.** $200 holds as the low end of documented. $55 and $39 do not hold. $1,071 is an assumption-based upper case, $100 holds before soot, and $23 holds only for dry fuel and little soot.

**Summary sentence:** "If storage for a century is accepted (class B), buried wood residue or field biochar might cost about $70-180 per net tonne centrally and about $22-32 on favorable inputs at a million tonnes a year, more at today's scale; neither reaches $5 or $20, and almost none of it counts as 1,000-year storage."

Not checked: earthmoving, cap, straw and monitoring inputs, and wages (the official Indian series did not download).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Sinking biomass in oxygen-free basins, later note.** [anoxic_e20](../../anoxic_e20/README.md) prices bagasse sunk in the Orca Basin: expected $256 a net tonne on a 100-year reading, floor $34; storage class unproven and only a research trial is permitted.
