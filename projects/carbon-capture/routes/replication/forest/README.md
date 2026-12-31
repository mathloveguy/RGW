# Blind rebuild: what does removal by forest regrowth cost?

**This is class C storage, for decades, in living forest. It is not durable removal and must not be added to 1,000-year supply.** 31 December 2026. AI desk work; nothing measured, no expert review. Costs are 2025 US dollars per net tonne of CO2, with no income from wood, credits or subsidies. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified.

## Findings

1. **On land whose rent and regrowth are documented, the expected cost is about $64**, not $20. The deployment is 1 million hectares of degraded Amazon pasture near remaining forest, under 30-year contracts, removing about **2.5 Mt CO2 a year** net. Median $70, 10th-90th percentile $42-510, one draw in ten removes nothing, almost none is at or below $20, 21% at or below $50, 74% at or below $100.
2. **Central $48; documented-worst $2,300; best-defensible $7.** The $7 stacks every favorable end and is a floor, not an estimate.
3. **On the cheapest modeled land the reconciled expected cost is about $30** (paper case, no site). My frozen version was $64; the other model said $12.5 and $28.
4. **No documented tonnes at an expected $20 or less.** Central Amazon inputs reach $20 only if land rent falls to about $2 a hectare a year, which means land nobody uses.
5. **Supply above $20 is large but uncertain.** A judgment: 25-125 Mt a year at about $60, from 10-50 million enrolled hectares [A]. The arithmetic ceiling is about 540 Mt a year (215 Mha of tropical regrowth potential [S] times the deployment rate), not all of it at that cost.

## What was included

Land rent and a premium to win the landholder's agreement; fencing and establishment; yearly fire breaks and patrols; monitoring, the [Verra issuance levy of $0.23](https://verra.org/new-verra-program-fee-schedule-faqs/) [S]; overhead; refused and collapsed programmes; leakage; land that would have regrown anyway; a yearly chance of loss that removes the stored carbon; albedo; small own emissions.

**Time convention.** Headline: present value of costs divided by present value of net tonnes, both at 7.5% over 30 years. This treats tonnes as the study treats a capture plant. Two alternatives for the central case: cash spent divided by tonnes still standing at year 30 gives $45; present-value cost divided by undiscounted standing tonnes gives $22. The last is not a cost per tonne removed on any consistent basis. At 5% the expected cost is $62; at 12.5%, $69. Nothing is paid after year 30. Holding the year-30 stock to year 100 raises the central $48 to $51 at 7.5% [D]; discounting is why it looks small.

## Inputs that matter most

Central case, one input moved at a time:

| Input | Range tried | $/t | Evidence |
|---|---|---:|---|
| Aboveground regrowth, 30-year mean (central 1.7 t C/ha/yr) | 0.9 to 3.0 | 84 to 28 | [Brazilian Amazon](https://www.nature.com/articles/s41467-021-22050-1): young forest 3.0 west, 1.3 east; fire and re-clearing cut 8-55% [S] |
| Yearly loss under contract (central 1.5%) | 0.4% to 6% | 42 to 84 | Unpaid regrowth: [35% recleared in 5 years, 57% in 10](https://iopscience.iop.org/article/10.1088/1748-9326/ab76db) [S]. The paid rate is [A] |
| Leakage (central 25%) | 5% to 55% | 38 to 80 | [Verra ARR defaults](https://verra.org/documents/vmd0054-arr-leakage-module-v1-1_greenlined): 75% of lost output replaced, 40% of that from new land [S]; conversion to a carbon share is [A] |
| Rent (central $90/ha/yr) | $50 to $140 | 35 to 64 | [BTG figure in the press](https://brazilstockguide.com/insights/brazilian-rural-land-prices-rise-11-as-lease-rates-fall-9/): Brazil pasture lease R$770, about $140 [S]; frontier discount [A] |
| Establishment (central $500/ha) | $190 to $1,024 | 41 to 60 | [BNDES-IDB study, news report](https://esgnews.com/bndes-idb-amazon-restoration-study/) [S] |

Also used: land that would regrow anyway 5-35% ([Busch](https://www.nature.com/articles/s41558-024-02068-1) deducts 5.7% outside the tropics [S]); overhead 10-45%, upkeep $10-45 and monitoring $2-15 a hectare a year, albedo 0-15% (all [A]; the albedo paper would not open).

**Decisions** (chosen): site class, contract length, fencing, scale. **Unknowns** (averaged): regrowth, rent, loss, leakage, additionality, costs, collapse, refusal.

**Picking the cheapest land** from a model favors hectares whose cost is underestimated or growth overestimated. A recent growth model explains only 41% of the variation between plots ([Robinson et al. 2025](https://www.nature.com/articles/s41558-025-02355-5), R² 0.41 [S]). So my headline uses measured regional rents and rates, not the top of a modeled map.

## Cross-checks

- [Busch et al. 2024](https://www.nature.com/articles/s41558-024-02068-1) [S]: median $23.80 for natural regeneration in 138 countries, 12.0 Gt over 30 years at $20 or less (about 400 Mt a year of discounted tonnes). It includes land rent and implementation; it discounts tonnes at 5%; it excludes transaction and offsite costs and assumes no re-clearing. Its median implementation cost is $140 a hectare, far below the Amazon assisted-regeneration figures used here.
- [Humbo project design](https://s3.amazonaws.com/CCBA/Projects/Humbo_Ethiopia_Assisted_Natural_Regeneration_Project/PDD+of+Humbo+project.pdf) forecast 880,000 t in 30 years on 2,728 ha [S], partly from planting. I did not verify its delivered tonnes.

## Where the two estimates differ

The other estimate is [renewal](../../renewal/README.md), with its second-model check, and [bio](../../bio/README.md). My figures were frozen in [frozen.csv](frozen.csv) before I opened them. The assignment had told me to read Busch and Cook-Patton, so the starting literature was shared.

| Line | Theirs | Mine | Better supported | Reconciled |
|---|---|---|---|---|
| Base | Busch modeled curve, cheapest tier | Amazon pasture: observed rent, measured regrowth | Mine for real land; theirs for how cheap the best hectares might be | Report both |
| Rent | Model quasi-rent, raised 1.0-2.2 times in the check | $50-140 a year | Mine, where sites are Brazilian | Low rent only as paper case |
| Regrowth | Busch curve times 0.8-0.9 | 1.7 t C/ha/yr aboveground | Comparable. Mine is lower, fitting the eastern frontier | 2.2 on modeled cheap land, 1.7 on Amazon |
| Establishment and guarding | Busch: median $140, protection 3-5 years; guarding added by check | $500 and $20 a year for 30 years | Theirs for passive regrowth near forest; mine for fenced assisted regrowth | $200 and $10 on cheap land |
| Loss | 1.2% or 2% | 1.5% | Equal: nobody measured paid land | 1.5% |
| Leakage | 5-40% | 5-55% | Equal | Unchanged |
| Would regrow anyway | 0-30% beyond Busch | 5-35% | Equal | Unchanged |
| Project adds nothing | 15% (check) | 10% refused, plus 10% collapse | Equal | Unchanged |
| Time | Discounted tonnes at 5% | 7.5%, both sides | Mine matches the study's capital charge; the effect is small | 7.5% |
| Documented / stress | $221, median site | $2,270, loss stays at 8% a year | Different questions | $220-2,300 |
| Central | $67 median, $8.9 cheapest | $48 Amazon, $41 cheapest | Mine includes yearly costs they left mostly out | $48 documented; $9-41 modeled cheap land |
| Best (paper) | $3.9 | $7.0 | Both are stacks | $4-7 |
| Expected, documented land | none ($87-193 median modeled site) | $64 | Mine | **$64** |
| Expected, cheapest land (paper) | $12.5 / $28 | $64 | Theirs: my $64 did not give cheap land the high growth a cost curve selects | **$30** (10th percentile $20; 11% of draws at or below $20; over one in ten removes nothing) |
| Supply at expected $20 or less | 41 or 7 Mt, discounted basis, paper | 0 | No documented site in either | **0 documented**; paper case 0 to about 40 Mt |

The reconciled $30 run (`draw_R` in the script, values in [comparison.csv](comparison.csv)) was designed after reading their note, so it is not blind. It agrees with their checker's $28. Their $12.5 rests on lower loads than either later estimate uses.

**Real programme evidence from their notes, not rechecked by me:** Humbo about $11 per delivered tonne without paying for community labor or lost grazing; Australian regeneration credits with little measured gain. The second is a reason to keep weight on "adds nothing".

## What would change the answer

Measured loss, regrowth and displaced farming on a real 30-year contract on cheap pasture. Nothing opened here gives any of the three for paid land. A documented programme with rent under about $40, establishment near $200, and regrowth above 2 t C/ha/yr could come near $30; reaching $20 needs more than that.

Reproduce: `python3 forest.py` (about 15 seconds) writes [results.csv](results.csv), [ledger.csv](ledger.csv) and [comparison.csv](comparison.csv). Sources and failures to open: [sources.csv](sources.csv).

## Sentence for the summary

Forest regrowth (class C, decades only) is expected to cost about $64 a net tonne on documented Amazon pasture (about 2.5 Mt a year per million hectares) and about $30 on the cheapest modeled land, which has no documented site, so no documented supply is shown at an expected $20 or less.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Forest, settled.** Class C (decades): expected $63 a net tonne on priced pasture in Acre, $96 in Pará and $24 on unsited modeled land; no examined documented deployment is at an expected $20 or less, and renewal for 1,000 years costs at least $41 ([forest reconciliation](../../replication/reconcile_forest/README.md)). This rebuild's $64 (Amazon pasture) and about $30 (modeled land) are superseded.
- (1 Jan 2027 session) **Source audit.** The R$770 per hectare pasture lease has no stated period in the press source; reading it as per year is an assumption ([source audit](../../evidence/verification_e20/README.md)).

**Later finding (1 Jan 2027):** The 1,000-year renewal figure of at least $41 is for the reconciled modeled case; the [design note](../../forest_design/README.md) gives $38-46 on modeled land and at least about $71 on documented land.
- (1 Jan 2027 session) **Survival of regrowth measured; forest design figures moved.** The best design on documented Acre land is now about $58 per net tonne (range $42-82), not $48, and the far-western zone about $45 ($31-63), not $37, with documented supply about 0.09 Mt a year ([standing note](../../standing_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../../standing_e20/README.md)).
