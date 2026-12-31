# Carbide lime spread on open ground: a blind replication

AI desk work. A replication by a second model, not a measurement or expert review. Phase 1 numbers were frozen at **03:20 KST, 31 December 2026**, before any file of the study being replicated was opened. `python3 replication.py` rebuilds `results.csv`, `lines.csv`, `one_at_a_time.csv`, `checks.csv` and `diagnostics_post_freeze.csv` (the last added after the freeze; frozen files unchanged). Tags: [S] read in a source opened here, [D] derived, [A] assumed, [U] unverified.

## Answer

| $ per net t CO2 | humid, 5,000 ha | humid, 25,000 ha | arid, 5,000 ha | arid, 25,000 ha |
|---|---|---|---|---|
| Pessimistic stack | 1,708 | 1,625 | 7,407 | 7,033 |
| Central | **61** | **57** | **111** | **105** |
| Favorable stack (every input at its best) | **6.8** | 7.2 | 8.7 | 8.7 |

No case reaches $5. The pessimistic stack compounds custom-farm handling rates with many assumed bad values; it shows that the route can fail outright, not a likely cost. Durability class A (calcium carbonate left in place) [A: no acid attack].

Humid central uptake is **65 t CO2/ha/yr** gross (10 pessimistic, 175 favorable); arid without irrigation 33 (2, 109). The cost-chosen schedule is 52, 52 and 26 workings a year; net factors 0.76 / 0.93 / 0.98 (humid). A 10 cm lift holds about 295 t CO2/ha [D], so it takes 2-5 years centrally.

## Method

**Uptake** [D]. A carbonated front moves into the bed by CO2 diffusion: absorbed CO2 per m2 = sqrt(2 D C n t), the model [Criado and Abanades](https://digital.csic.es/bitstream/10261/281328/1/Carbonation%20Rates_Criado.pdf) fitted to Ca(OH)2 solids at 450-500 ppm [S]. Each working exposes a fresh surface; carbonate mixed back in slows later passes; an availability share (rain, frost, drying), an air-side supply limit and a lab-to-field factor reduce it.

**Anchors** [S]. Two published thin-layer results imply D = 2.2-2.3 x 10^-6 m2/s [D] (`checks.csv`):
- [Dostie et al. 2025](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/68d3e228d56e836a99b90fd9/1758716456486/Dostie+et+al%2C+2025+-+Journal+of+Cleaner+Production.pdf): CaO 0.5-1.5 cm at 85-95% humidity averaged 32-35 kg CO2/m2/yr over 24 days, falling to 15-20, with little gain from thickness.
- Hydrated lime, 5 mm, 51% humidity: 70% in 12.5 days (an earlier experiment as reported in [a DLR paper](https://elib.dlr.de/226791/1/2026_Combined%20system%20of%20renewable%20heat%20supply%20and%20DAC%20based%20on%20the%20technical%20lime%20cycle_Klockow%2CLinder.pdf); bulk density assumed).

I used 0.3 / 1.5 / 3 x 10^-6 because delivered cake is a paste (at 37% water its pores are about full [D]) that must dry before gas can enter. Dry solid barely carbonates: Criado apply their model only at 50% humidity or more [S]. The lab-to-field factor 0.3 / 0.5 / 1.0 is **assumed**; nothing I found measures carbide lime on open ground.

**Removal accounting.** 0.594 t CO2 per t Ca(OH)2, 0.85-0.95 of solids, conversion 0.60 / 0.85 / 0.92 [A]: centrally 3.5 t wet cake per t CO2 [D]. The lime was calcined from limestone upstream; those emissions belong to acetylene and happen either way, so uptake counts as air removal against a piled-waste baseline, though the whole chain still emits. Pile self-carbonation deducted 10 / 3 / 0% [A]; machinery fuel, irrigation power and 1.5% other also deducted [A]. If the cake would otherwise replace limestone in cement, diverting it could cancel the removal.

**Costs** per hectare and year, capital at 12.5 / 7.5 / 5% over 20 years:

| Input | pessimistic / central / favorable | tag |
|---|---|---|
| Load, haul, spread, $/t wet | 32.6 custom / 0.5 + 0.8 + 0.25 per t-km / 0.3 + 0.4 + 0.10 per t-km | first [S], rest [A] |
| Working, $/ha per pass | 66 / 20 / 8 | 66 [S]; 20, 8 [A] |
| Land rent, $/ha/yr | 1,000 / 400 / 40 | [A]; 40 near a US pasture rent [U] |
| Ground preparation, $/ha | 20,000 / 5,000 / 500 | [A] |
| Closure, $/ha at year 20 | 20,000 / 3,000 / 0 | [A] |
| Staff | $2.0M + 300/ha; 1.2M + 120; 0.5M + 40 | [A] |
| Sampling and data | 400/ha + $500k; 150 + 300k; 50 + 150k | [A] |
| Overhead and insurance | 20 / 12 / 5% | [A] |
| Registry, $/net t | Isometric 3-30 / Puro EUR 0.40-4 x 1.13 / Verra 0.23 | [S in the repository's MRV and verification notes] |
| Irrigation (arid, only if it pays) | 2,000 / 1,100 / 600 mm at $1 / 0.30 / 0.05 per m3 | [A] |

The custom rates are from the [Maryland-Delaware 2025 survey](https://udel.edu/content/dam/udelImages/canr/pdfs/extension/Agribusiness/CustomWorkRates_FS-683_2-25-2025.pdf): per short ton, loading 6.58, hauling 8.85, spreading 14.10; heavy disking $26.64 an acre [S]. Verra's cheap fee has no durable method that fits this route. Isometric includes the verifier; the other fees do not.

## Central lines (humid, 5,000 ha)

Working 17, handling 8.5, ground preparation 8.1, land 6.6, overhead 6.1, staff 5.9, registry 4.5, monitoring 3.5, closure 1.1. Irrigation never paid in the frozen central or favorable cases. The favorable stack still spends $3.3 moving wet cake.

## One input at a time (5,000 ha)

- From the favorable stack, moving one input to central: humid $6.8 to at most 9.6 (field factor); arid $8.7 to at most 13.3.
- From central, moving one input to favorable: the largest gains are field factor (to $39), working rate (46) and diffusivity (48). No single change comes near $5.

## Limits

No field data for this material; diffusivity, the field factor and the gain per working carry the result. Climate is a single availability share, not weather. Not priced: dust and runoff permits, a liner, land assembly. 25,000 ha needs about 6 Mt of wet cake a year, probably far more than one plant makes [U].

## Comparison with the study

Written after reading [`../../inplace/`](../../inplace/README.md), its `sensitivity.csv`, `arid.csv`, `ledger.csv` and parts of `inplace.py` (a scratch copy of its thin-lift function was run for the 5,000 ha and central figures). Phase 1 numbers are unchanged.

| Case (humid unless said) | Study $/t | Mine | Study net t CO2/ha/yr | Mine |
|---|---:|---:|---:|---:|
| Central, 5,000 ha | 52 | 61 | 42 | 61 |
| Central, 25,000 ha | 49 | 57 | 42 | 61 |
| Favorable, 5,000 ha | 7.3 | 6.8 | 95 | 171 |
| Favorable, 25,000 ha | 5.1 | **7.2** | 71 | 144 |
| Arid central, 5,000 / 25,000 ha | 68 / 64 | **111 / 105** | 32 | 30 / 36 |
| Arid favorable, 5,000 / 25,000 ha | 10.9 / 7.7 | 8.7 / 8.7 | 44 | 107 / 90 |

Arid means unirrigated; the study uses a moist share of 0.35.

**Where the physics agrees.** Diffusivities are nearly the same (theirs 1.6 and 2.7 x 10^-6 central and favorable, from porosity and saturation; mine 1.5 and 3, anchored on published fluxes). One undisturbed year on a fresh wet surface gives about 46 t/ha in my central inputs before derating, against their 45.

**Differences above a third.**

| Difference | Cause | Better supported |
|---|---|---|
| Uptake, central +46%, favorable 1.8-2 times | I work 26-52 times a year because my pass is cheap; they use 2-4 passes and one thinner lift | Neither. Nobody has measured the gain per pass on this paste. Their schedule is the more cautious |
| Arid central cost +65% | I scale uptake in proportion to the usable share (0.30 against 0.60); they put the share inside the square root (0.35 against 0.6) | Theirs for short dry spells, mine for long dry seasons. With their form mine is $69 |
| Arid uptake, favorable 2 times or more | My moist share 0.50 and frequent passes | Theirs: 0.50 was optimistic |
| Favorable 25,000 ha, +41% | Handling: mine about $1.4 per wet t (load, spread, about 7 km haul); theirs $0.22, loading only | Mine if the project must move the cake across that area; theirs only if the plant already delivers it. Both rates are assumed. With free handling mine is $2.7 |

**The central agreement is partly luck.** My pass costs $20/ha, theirs $93; my derating of uptake is harsher. With their $93 pass mine gives **$111**, not $61; with the $54 disk rate, $89. Their pass cost is better supported than my $20, which I assumed; surveyed farm disking is $38-66 in the surveys I opened [S]. So my central figure is, if anything, too low.

**Verdicts.**

1. **No $5 on central or defensible inputs: supported.** Central $57-61 humid and above $100 arid; with documented disking rates it is higher. No favorable stack of mine reaches $5 either.
2. **Favorable stack around $3-11 humid: supported as a range, weakened at its low end.** Mine is $6.8-7.2; single changes give about $2.7-13.6 (pass at $93 at the top, free handling at the bottom). Their $5.1 at 25,000 ha is not reproduced: it rests on placing at loading price. Arid $5-16 is also consistent (mine $4.2-15.8 across my post-freeze changes).
3. **"Uptake per hectare, not unit prices, is the decisive unknown": partly contradicted.** In my model, central humid cost is $39 or $107 when the field factor is doubled or halved, and $89-111 when the pass rate goes from $20 to $54-93. Below about $10, the cost of moving wet cake and who pays it matters as much as uptake (favorable 25,000 ha: $7.2, or $2.7 with free handling). Better wording: the decisive unknown is **uptake gained per working pass**, together with what a pass and the handling cost on this ground. A field plot should measure both.

The agreement shares a weakness: both use the same square-root front model and the same Criado study, and neither has field data for carbide lime. It confirms the arithmetic and the reading of the inputs more than the physics.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Reconciled.** The two models were ruled on input by input ([thin-lime reconciliation](../reconcile_lime/README.md)). Quote $79 / 82 central humid and $117 / 116 arid (5,000 / 25,000 ha), and $14.5 / 12.7 and $19.9 / 17.5 with every main input favorable. This note's $61 / 57 and $6.8 / 7.2 are superseded: its $20 and $8 passes have no source. The study's $52 / 49 and $7.3 / 5.1 are superseded too.
- **Arid central figures (resolved).** The study's $68 / $64 came from a scratch run when this was written. The [in-place note](../../inplace/README.md) now prints them for its unirrigated case at a moist share of 0.35, and its script reproduces them. The comparison stands.
- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../../idle_lime_e20/README.md)).
