# Treating alkaline waste where it lies: what does it honestly cost?

31 December 2026. AI model and desk reading; no measurement, no expert review. Tags: [S] read in an opened source, [D] derived in [`inplace.py`](inplace.py), [A] assumed, [N] from a sibling note, [U] unverified. Every cost and uptake below is a **model result on an assumed site**.

## Findings

1. **On this model, the gap closes for deposits that already exist.** No class reaches $5 per net tonne, even with every input favorable and the registry paid only its own costs. The cheapest, a carbide-lime yard, is $77 central and $15 favorable ($12 with the fee at cost). For slag and brucite tailings, quote the [reconciliation](#reconciliation-with-the-minerals-note-31-dec-2026) instead of the class table: central about $220 and $400, uncertain by a factor of ten.
2. **Fresh carbide lime laid in thin lifts comes closest, as a range that depends on conditions.** Central is $52. With the favorable stack, at Puro's published fee and before any liner or runoff control, one-at-a-time changes give **about $3-11 in a humid climate and $5-16 in an arid one** (moist 0.35, unirrigated) ([`sensitivity.csv`](sensitivity.csv)). The low end needs the plant to be placing the lime anyway, or uptake above the model; the high end charges full load-and-haul. The often-quoted $5.1 (25,000 ha) and $5 threshold (about 36,000 ha) hold only for a humid site, moist 90 % of the year, placing at loading price, model uptake with perfect mixing, a free lined-equivalent surface and no runoff control. A liner would put it at about $10 (film material only) to $80 (pond liner). Unused lime that a kiln can take avoids at least as much CO2 per tonne there, so the route is dominated where cement is in reach, as well as unproven ([frontier](../frontier/README.md)); that is avoidance, not removal.
3. **Supply shown at $5, $10, $20 or $50 is zero.** The favorable stack would give about 1.8 Mt/y at $5.1, using about 6 Mt/y of lime that nobody has shown to be unused.
4. **The 68.7 % conflict is settled on geometry.** That number is a model input with no thickness attached. In air it can hold only for a layer of about 2 cm. The diffusion model gives a static 10 m pile about 0.4 % of capacity in ten years [D]; real heaps have done more (point 5).
5. **The passive model is too low for three field cases**, by 9 to 26 times. For thin lime and ash layers it is within a factor of about three, in both directions. So there is no evidence for raising treated uptake, and some for a higher baseline.

## The uptake model

CO2 diffuses through already-carbonated material to a front, `N dx/dt = C / (R + x/De)`.

- `N` is fast-reacting capacity per m3. `De` falls steeply with water content (Millington-Quirk).
- `R` adds two caps: transfer from the wind (5 mm/s [A], about 1,200 t/ha/y) and reaction in wet pore films.
- Pore water enters as the share of the year that is moist enough (0.35 / 0.6 / 0.9 [A]).

When `x/De` dominates, uptake is `sqrt(2 De C N t)`, the square-root law. It fails when:

- the reaction is slow (brucite), so uptake is nearly linear and tilling gains little;
- the material dries out: [Criado and Abanades](https://doi.org/10.1021/acs.iecr.2c01675) found conversion below 5 % in dry air [S];
- the tilled layer is used up, or crust and cement stop mixing.

The same lab study supports the law from ordinary air to 12 % CO2, over 1-500 hours [S].

**Why 45 t/ha becomes 5.6.** 45 is one year on a fresh, always-moist surface. A 0.6 moist share gives 34. The yard surface is assumed already 10 years old, so under the square-root law its next year adds only √11 − √10 = 0.15 of that: 5.6. The share of gain kept per pass (0.5) does not enter the passive figure; it sets the tilled gain.

Each pass mixes the tilled layer and restarts the front. Only a share of the ideal gain is kept (0.35 / 0.5 / 1.0 [A]), because crust breaks into clods. A separate finite-difference solution gave 45.9 t/ha for always-moist lime in one year, against 45.

## Validation

Full table: [`validation.csv`](validation.csv).

| Case | Measured | Model | Ratio |
|---|---:|---:|---:|
| Diffusivity in lab lime, four porosities [S] | 2.2-11.1 | 2.5-12.5 | 1.05-1.17 |
| 5 mm lime powder, **days** (cited by the lab study) [S] | 21-42 | 11 | 0.35: model about 3× faster |
| Lime mortar front, mm/√y [S] | 19.6 (4.2-39.4) | 19.3 | 0.98 |
| Concrete front, mm/√y [S] | 0.3-15 | 5.1 | in range |
| Oil-shale ash, 6 cm, 8 weeks, g/kg [S] | 8.9 | 14.7 | 1.7 |
| Ash, 1 cm unmixed, 8 weeks, g/kg [N] | under 50 | 88 | over 1.8 |
| Ash, 5 mm, 30 days, mixed daily, % [N] | 96.5 | 53 (no mixing) | 0.55 |
| Baptiste undisturbed cells, 83 days, g/kg [S] | 2.5 | 2.5 | 1.0 |
| Mount Keith, kg/m2/y [S] | 2.4 | 0.85-1.45 | 0.4-0.6 |
| Ravenscraig slag lumps, 30 y, kg/t [S] | 9-29 | 17 | in range |
| King City, kg/m2/y [N] | 1.03-1.26 | 0.12 | **0.11** |
| Consett heap, % of capacity [S] | 3.6 | 0.23 | **0.06** |
| Oil-shale ash plateau, kg/t [S] | 43 | 1.7 | **0.04** |

Thin layers scatter around the model: mortar and Baptiste agree, lime powder and unmixed ash are slower than modeled, daily-mixed ash is faster. Heaps are higher, but the Estonian and Consett figures include uptake during slurry transport or tipping, which tilling an old yard does not repeat. King City is a surface flux on brucite, not lime. Rows with assumed porosity or age are weak tests; the brucite rate constant comes from the churned Baptiste cells.

**Other evidence on treated uptake.** Aged carbide-slag powder reached 80-100 % of maximum in 120 days of room air [N], but its mass per area is unknown, so it gives no areal rate. Baptiste churning gave about 2× after some 30 passes [N], less than ideal mixing (about 5×). The Mount Keith claims (about 1-6× baseline) disagree with each other [N]. None justifies moving the central uptake, so it stays, with a range of 0.6-2×.

## The 68.7 % conflict

- **Xi preprint, Table 1:** 68.66 % (49.94-91.85) is the "annual average proportion of carbonated alkaline components" in stockpiles [[S](https://assets-eu.researchsquare.com/files/rs-5763182/v1/8de3a2256eb3bdff734d52bf.docx)]. The supplement gives no thickness. It says 15 days of stacking cuts CaO by about half, and also that carbonation falls with depth [[S](https://assets-eu.researchsquare.com/files/rs-5763182/v1/e18fbe2549426acdfb282151.docx)].
- **Bing 2026** applies one year of carbonation to all stockpiled slag. "Because continuous depth profiles were unavailable", it adopts a literature pile average [[S](https://essd.copernicus.org/articles/18/6741/2026/essd-18-6741-2026.pdf)]. A sibling check traced that value to a coal-ash dam [N].
- **Calculation [D]:** half in 15 days needs a layer of 5 mm or less, and 68.7 % in a year about 2.3 cm or less. A 10 m pile at 68.7 % a year would absorb about 20,000 t/ha/y, 16 times what the wind can deliver.
- **Field support:** in Estonian ash plateaus, significant carbonation reaches only the top 0.5-1 m, and portlandite is "well preserved in the deeper parts" [[S](https://kirj.ee/public/oilshale_pdf/2012/issue_4/Oil-2012-4-376-403.pdf)].

**So** the 0.2 Gt inventory figure is not evidence that deep piles have carbonated. The sink note's "under 1 % in ten years" holds for a static pile. If carbide piles exceed the model as far as the three failed cases did, the figure would be 4-10 % [D]. No core from a real carbide yard was found.

## Baseline and gain by class

Central inputs, t CO2/ha. "Extra" credits only uptake delivered during a five-year project that is still extra after 100 years.

| Class | Passive, 1 / 50 / 100 y | Extra per year, 1 pass | 4 passes | 4 passes, kept wet |
|---|---:|---:|---:|---:|
| Carbide-lime yard | 5.6 / 166 / 266 | 13 | 25 | 32 |
| Lime kiln dust | 4.1 / 123 / 196 | 9 | 18 | 23 |
| Cement kiln dust | 2.0 / 73 / 123 | 6 | 11 | 13 |
| Oil-shale and high-lime ash | 3.4 / 82 / 126 | 5 | 9 | 11 |
| Concrete fines | 4.5 / 67 / 99 | 3 | 6 | 8 |
| Steel slag | 1.9 / 66 / 111 | 4 | 5 | 7 |
| Brucite nickel tailings | 2.7 / 49 / 73 | 2 | 4 | 5 |
| Kimberlite, chrysotile | 0.6 / 23 / 38 | 1 | 1.5 | 1.5 |

- **Registry rule.** Isometric's default horizon for natural uptake is 100 years [[S](https://registry.isometric.com/protocol/open-system-ex-situ-mineralization/1.1)]; Puro uses 50 [N]. In these five-year cases the horizon does not bind.
- **Ridging** adds at most 0.3-2 t/ha/y [D].
- **Wetting** at 100 mm/y moves the yard from $77 to $73 with water at $0.50/m3 [A].
- **Fresh carbide lime, 10 cm lift:** 34 t/ha in the first year if simply laid, 48 with four passes.

**How far the uncertainty moves cost** ([`scenarios.csv`](scenarios.csv); $ per net tonne):

| Carbide-lime yard, central / favorable | Baseline 1× | 3× | 9× (like King City) |
|---|---:|---:|---:|
| Treated uptake 0.6× | 115 / 22 | 177 / 27 | 1,565 / 55 |
| Treated uptake 1× | 77 / 15 | 101 / 17 | 282 / 28 |
| Treated uptake 2× | 48 / 10 | 57 / 11 | 111 / 15 |

A faster baseline is applied to the five project years only, which is generous: if it persisted for 100 years, much of the gain would only be uptake brought forward. Thin lifts over the same 0.6-2×, with the dumped pile reaching at most 10 % of capacity: $30-99 central, $3.2-9 favorable. With central costs, even 10× uptake leaves $17.

## Cost, $ per net tonne

| Class | Unfavorable stack | Central | Favorable stack | Same, fee at cost |
|---|---:|---:|---:|---:|
| Fresh carbide lime, thin lifts (5,000 ha) | 1,193 | 52 | **7.3** | 5.0 |
| Carbide-lime yard | 2,188 | 77 | 15 | 12 |
| Oil-shale and high-lime ash | none removed | 135 | 18 | 12 |
| Steel slag | none removed | 273 | 40 | 32 |
| Lime kiln dust | above 10,000 | 243 | 45 | 37 |
| Brucite tailings | none removed | 322 | 51 | 42 |
| Cement kiln dust | none removed | 443 | 79 | 70 |
| Concrete fines | none removed | 829 | 140 | 132 |
| Kimberlite, chrysotile | none removed | 1,919 | 379 | 370 |

The schedule (0.5-52 passes a year, 2-15 years) is the cheapest for each case. The favorable stack is a set of favorable assumptions, not a likely outcome.

**Arid site** ([`arid.csv`](arid.csv)). The main carbide-lime region has 161 mm of rain against 3,025 mm of potential evaporation a year and 41 % mean humidity [[evidence](../evidence/carbide_sites/README.md)]. Every other input stays favorable, at Puro's fee; $ per net tonne at 5,000 / 25,000 / 36,000 ha:

| Treatment | Thin lifts | Tilled yard |
|---|---:|---:|
| No irrigation, moist share 0.35 | 10.9 / 7.7 / 7.6 | 16.0 / 13.4 / 13.3 |
| No irrigation, 0.12 (derived) | 18.4 / 13.9 / 13.4 | 27.9 / 23.8 / 23.2 |
| Irrigated to 0.90, water $0.50/m3 | 69 / 68 / 68 | 74 / 74 / 74 |
| Irrigated to 0.90, water $1.00/m3 | 122 / 121 / 121 | 132 / 132 / 132 |

- **Central inputs** (all of them, not the favorable stack), at 5,000 / 25,000 ha:

  | Treatment | Thin lifts | Tilled yard |
  |---|---:|---:|
  | No irrigation, moist share 0.35 | 68 / 64 | 78 / 72 |
  | No irrigation, 0.12 (derived) | 121 / 113 | 138 / 127 |
  | Irrigated, water $0.50/m3 | 204 / 203 | 223 / 222 |
  | Irrigated, water $1.00/m3 | 332 / 331 | 373 / 372 |

  The $68 / $64 that the [replication](../replication/lime/README.md) compares with is the unirrigated 0.35 case; this script reproduces it.
- **Derived share [D on A].** A 10 cm lift of cake at 35-40 % water (taken as wet basis) holds up to 53 mm. At 8.3 mm a day that is gone in about 6 days, or 13 if falling-rate drying doubles it. Adding the rain gives 0.14 of the year (0.12 for a 5 cm lift). The surface, where the front is, dries first, and mixing adds no water. So 0.35 is generous here.
- **Irrigation** needs about 2,560 mm a year (0.9 × 3,025 − 161), or 97 m3 per net tonne for thin lifts and 106 for the yard. If the 3,025 mm is a pan figure and a wet surface loses 0.7 of it, about 1,750 mm; costs fall by roughly a third of the water line, still far above $5. Irrigation equipment and pumping emissions are not priced.
- No area up to 1,000,000 ha reaches $5 in any arid case with placing charged at loading price; with no placing cost and moist share 0.35, thin lifts are $4.9 at 25,000 ha, before liner and runoff control. Yard areas above 5,000 ha are arithmetic only.

**Inputs** (unfavorable / central / favorable):

| Line | Value | Basis |
|---|---|---|
| Field pass, $/ha | 230 / 93 / 54 | swamp dozer hire [N from S]; twice farm rate [A]; offset disk [$21.75/acre](https://farms.extension.wisc.edu/files/2026/08/Custom-Rates-for-2025-Wisconsin-Farm-Operations.pdf) [S] |
| Thin-lift placing, $ per wet t (floor) | not used / 1.31 / 0.22 | load-and-haul / loading only, [minerals](../minerals/README.md) [N] |
| Programme staff, $k/y | 696 / 386 / 195 | [A] / [N] / [N]; excludes the verifier, which the fee line carries |
| Site cost, $k per site per year | 50 / 25 / 15 | [A] / [N] / [N] |
| Core, $ each | 250 / 120 / 60 | [A] |
| Owner's access payment, $/ha/y | 400 / 50 / 0 | [A]; zero only if the owner gains from treatment |
| Dust and hazard control, $/ha/y | 300-2,000 / 50-1,000 / 0 | [A]; asbestos highest |
| Overhead and insurance | 25 / 15 / 10 % | [A] |
| Registry fee | [Isometric](https://isometric.com/pricing) $3-30; favorable [Puro](https://puro.earth/fees) plus audit | [S] |

Capital (7.5 %/y), closure and fuel emissions are included. Paid water, liners, metal-laden runoff and dam-safety work are not. No published price per hectare for mud farming was found.

**Central yard, $77:** passes 22, sites 15, staff 11, fee 10, overhead 9, everything else 10. Better mixing is the strongest single lever ($43; at a kept share of 0.3 it is $124). A farm offset disk works shallower than the assumed 0.25 m and cannot drive on soft slag.

**Against the [challenge note](../challenge/README.md)** ($43 central, $5.7 favorable). Its central case keeps the full mixing gain on a fresh surface; setting that here alone gives $43, so it is nearly the whole gap. Its uptake (40 and 97 t/ha/y) rests on unopened search excerpts, and 97 exceeds the always-moist figure here by 2×. Pass cost is the same. It uses 1,400 ha, deducts 30 % for cement use and strips spent layers (small); this note assumes unused lime and stops after 2-5 years with capacity left. Its favorable case also uses a $0.05 fee. This note is better supported on uptake and fee; the challenge note rightly prices cement use, which would raise costs here.

**Cores.** For ±20 % of the gain at 90 % confidence, with a spread of 0.8 (from the Consett range [N]), unpaired before/after on two arms, the central yard needs 952 cores a round and the slag programme 1,452. Sampling is $2.2/t in the yard.

## Is the material really unused?

One tonne of Ca(OH)2 avoids 0.594 t of CO2 by replacing limestone in a kiln, exactly what it can take from air [D]. Lime with a kiln outlet gives nothing net.

| Material | Unused share | Evidence |
|---|---|---|
| Carbide lime, China | 0 %, 25 % or 60 % | 2016 industry claim [N]; [Wuhai 2021 bulletin](http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/1342387/index.html), 74.92 % used [S]; [review](https://pdf.hanspub.org/aep20230200000_57028759.pdf) with no citation [S] |
| US kiln dust | about 80 % of surplus cement dust, "most" lime dust | [highway agency](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/97148/030.cfm), 1990s [S] |
| Steel slag | 18 % in the EU | [N]; elsewhere [A] |
| Oil-shale ash | most | over 300 Mt on over 20 km2 [[S](https://kirj.ee/wp-content/plugins/kirj/pub/OS-1-2021-65-88_20210222125803.pdf)] |
| Tailings | nearly all | Mount Keith is idle [N] |
| Concrete fines | unknown | none found |

The [site search](../evidence/carbide_sites/README.md) found no large carbide-lime deposit confirmed as unused and open to treatment.

## Supply curve

Mt CO2 per year; details in [`supply_curve.csv`](supply_curve.csv).

| Price | Demonstrated | Central | Favorable stack (hypothetical) |
|---|---:|---:|---:|
| $5 | 0 | 0 | 0 (1.8 with fee at cost) |
| $10 | 0 | 0 | 1.8 |
| $20 | 0 | 0 | 1.8 |
| $50 | 0 | 0 | 2.0 |

Nearly all of it is thin-lift carbide lime: area assumed, tonnage extrapolated from the uncited 60 % figure. Only the Estonian ash and Mount Keith areas belong to named sites; the ash gives 0.04 Mt/y at $18. Existing deposits are averaged over ten years because the cheapest projects last two to ten years.

## What must be true for $5

- **Yard:** extra net uptake per pass, four a year: 18 t/ha at farm rates and a fee at cost; 42 with a $3 fee; 47-112 at central rates [D]. The model's central gain is about 6.
- **Thin lifts** ($ per net tonne, favorable stack except the line changed, 25,000 ha, humid / arid 0.35):

| Condition | Case | $ |
|---|---|---:|
| Base | Puro fee, placing $0.22 per wet t, no liner | 5.1 / 7.7 |
| Uptake | 0.6× model; 2× model at 5,000 ha | 7.5 / 12.1; 4.5 / 7.1 |
| Who pays placing | plant places it anyway; project pays load-and-haul | 3.1 / 4.9; 10.5 / 15.8 |
| Ground works | central pad $5,000/ha | 9.8 / 15.5 |
| Fee basis | registry's own cost (not offered) | 4.3 / 6.9 |
| Liner added | film material $0.51/m2; pond-liner increment $20/m2 | 9.9 / 15.6; 80 / 156 |
| Runoff and leachate control | unpriced | higher |

  At base inputs $5 at Puro's fee needs about 36,000 ha in one programme. These are one-at-a-time changes; combined unfavorable changes cost more.
- **Liner and runoff.** The increment is $114,000 minus $32,000 per acre, fully lined against minimally lined algae ponds ([DOE/NREL slides](https://www.energy.gov/sites/prod/files/2017/05/f34/algae_davis_131200.pdf), pp.9-10 and 25) [S; increment D, a pond analog, not a spread pad]. The film price is from the [challenge note](../challenge/README.md) [N] and is material only. No price for runoff or leachate control of such an area was found; it raises cost, by about $15 per net tonne for every $1,000/ha/y spent. Unlined storage is enforced against ([evidence](../evidence/carbide_sites/README.md)).
- **Climate:** the favorable 0.90 moist share needs a humid site or free water. At a Wuhai-type site the best thin-lift cost is $7.6 unirrigated (moist 0.35) or $13.4 (0.12) at 36,000 ha, and $68-121 irrigated with about 2,560 mm a year.
- **Supply:** 36,000 ha needs 8.7 Mt dry lime a year in one programme. Unused slag in all China is extrapolated at 2-10 Mt a year (low confidence), of which only about 0.6 Mt is located [[evidence](../evidence/carbide_sites/README.md)].
- **Also:** the lime has no kiln outlet, flat ground with any required lining is free, thin spreading costs two farm passes and no more than loading, the surface is moist 90 % of the year, passes mix fully, the dumped-pile alternative takes up almost nothing, and the regulator allows open spreading.

## Cheapest test that could kill it

**First, core one old yard** (under $20,000 [A]): 8 holes on a transect across placement ages, to 5 m; samples at 0-5, 5-10, 10-25 and 25-50 cm, then each 0.5 m (about 110 samples). Measure inorganic carbon, portlandite (thermogravimetry), dry density and moisture; record placement dates; analyse fresh filter cake for its starting carbonate. This gives the baseline, the dumped pile's conversion per tonne, and whether unreacted lime remains.

**Then fresh lime at one plant, 12 months.**

- **Plots:** 24 plots of 10 × 20 m in six blocks: 1 m deep pile; 5 cm lift left alone; the same with 4 passes; the same with 12.
- **Measure:** inorganic carbon by depth at 0, 3, 6 and 12 months (8 cores a plot), dry mass per area, moisture, X-ray diffraction, monthly flux chambers, dust and runoff pH.
- **Net gain** = lift uptake per ha minus the dry tonnes laid × the dumped pile's conversion per tonne (from the old-yard cores). Do not subtract the 1 m plot's per-hectare uptake: its surface takes up as much per hectare as an undisturbed lift.
- **Pass:** net gain of at least 75 t CO2/ha/y, the favorable-cost threshold. **Kill:** below 55. Passing does not give $5: at central costs no uptake rate does. A lift holds about 2.9 t/ha of CO2 per mm, so 5 cm (about 140 t/ha) is the thinnest that does not run out.
- **Power:** about 34 t/ha detectable if paired sampling halves an assumed plot spread [D on A].
- **Budget:** about $150,000-300,000 [A], of which cores about $46,000.

## Limits

- Moist share, mixing share, staffing, spreading cost and class areas are assumptions and drive the result.
- Favorable totals are scenarios, not lower bounds. Untested levers could go lower.
- Fast-reacting capacities for slag, dusts, ash and concrete are my readings of wide ranges, mostly [N] or [A].
- Not opened: a 2026 slag carbonation paper, the Abanades passive-plate paper, a Utah dust-control cost report and the King City slides; see [`sources.csv`](sources.csv).

Reproduce with `python3 -B inplace.py`.

## Independent check (31 Dec 2026, second AI session)

**What held.**
- The script reproduced all CSVs as received. Front physics: 47 t/ha for fresh always-moist lime without the air film (script 45); Millington-Quirk arithmetic; central gains of about 13-32.
- The 68.7 % geometry argument; cement equivalence 0.595; registry fee bands against `mrv/`; offset disk $21.75/acre (opened; 4 survey responses); staff and site costs match the sibling (assumed there too).
- Demonstrated supply zero; the unused share (0, 25, 60 %) is as weak as stated.
- No class passes; central costs are far above $5.

**What I corrected (old -> new).**
- Cores: 476 -> 952 per round for the yard (unpaired before/after needs four groups). Yard $79.6/15.4 -> $80.4/15.6; low-signal classes rose more.
- Thin-lift placing: favorable $107/ha flat -> at least $0.22 per wet tonne; central at least $1.31. Favorable $6.9 -> $7.4 (5,000 ha), $5.0 -> $5.2 (25,000 ha), $4.2 -> $4.4 (fee at cost).
- Lime-powder validation: it is a time, so 0.35 means the model is faster, not slower. "Works for thin layers" -> scatter in both directions; two ash rows added.
- "Stronger air exchange could lower costs" -> no evidence for it; uncertainty now priced both ways.
- Field test: pass 100 over a deep-pile control, kill 70 -> 75 and 55 net of the pile's per-tonne conversion; coring step specified.
- "Best-defensible" -> "favorable stack". Missing lines added to the ledger: permitting, programme set-up, mobilisation, soft-ground access, runoff.

**What I could not check.** The Criado full text was readable through PubMed, but not the study it cites for the 5 mm powder time or its conditions; Millington-Quirk's original paper; dozer-hire page, Wuhai bulletin and Estonian sources (relied on sibling checks); hazard, access, core and pad prices (assumptions with no source); class areas.

**Did a conclusion change?** One: thin lifts no longer reach $5 at 25,000 ha ($5.2, then $5.1 after the verifier fix below); they need about 36,000 ha. The overall negative is unchanged.

**Verifier counted twice (confirmed and removed; staff now excludes it).** Old -> new, central/favorable: yard $80/16 -> $77/15; thin lifts central $52.2 -> $51.6, favorable $7.4 -> $7.3 (5,000 ha) and $5.2 -> $5.1 (25,000 ha); steel slag $291/42 -> $273/40; brucite tailings $346/54 -> $322/51. The reconciliation section and `bridge.py` were updated afterwards and carry the corrected figures.

**Correction to my first pass:** "no variant passes at a published price" was too strong. The favorable thin-lift stack is under $5 at Puro's fee on large areas, before and after this fix.

**My ranges** (model on assumed sites, no field evidence): tilled carbide-lime yard about **$50-180 central, $10-30 favorable**, with no useful removal possible if old surfaces already take up far more than modeled. Thin-lift fresh lime about **$30-100 central, $3-9 favorable**; the values under $5 need uptake above the model and every other input favorable.

## Reconciliation with the minerals note (31 Dec 2026)

[`bridge.py`](bridge.py) reproduces both printed totals and writes [`bridge.csv`](bridge.csv) (every input) and [`decomposition.csv`](decomposition.csv).

**Quote these ranges** ($ per net tonne; assumed sites, class A):

| Route | Documented-worst | Central | Best-defensible |
|---|---:|---:|---:|
| Tilled steel slag | about 2,000 | about 220 (70-320) | 24 |
| Tilled brucite tailings | about 6,000, or no gain | about 400 (190-840) | 41 |

Brackets change one input. All are models: tailings on small-cell data, slag on an assumed rate. **The evidence cannot narrow either range below a factor of ten.** Neither route approaches $5.

**Why the notes differ** (ratio, this note over minerals; swapped in this order, since the split depends on order):

| Factor | Slag | Tailings | Better supported |
|---|---:|---:|---|
| Additional uptake (40 or 30 against 4 or 3 t/ha/y) | 9.4 | 9.4 | Nearer this note |
| Pass cost per hectare | 1.07 | 0.91 | Neither; both use $93, a dozer is $185-230 |
| Staff, sites, sampling | 2.0 | 1.2 | This note |
| Hazard, access, capital, closure, fuel | 1.28 | 1.47 | This note; amounts assumed |
| Registry fee | 1.10 | 1.08 | This note |
| **Product** | **28** | **17** | |

**Tailings uptake: both supply and reaction matter.** Brucite carbonation is [linear in CO2 pressure and limited by CO2 uptake into water](https://doi.org/10.1021/es3012854) at elevated pressure [S, abstract via PubMed]. In the [Baptiste cells](https://fpxnickel.com/blog/2021/06/09/fpx-nickel-reports-expanded-field-tests-demonstrating-the-baptiste-deposit-has-unique-potential-to-become-the-nickel-industrys-first-large-scale-carbon-neutral-operation/) [S, company], churning about weekly added as much per day as churning daily. Undisturbed uptake grew as time to the 0.74, so uptake grows as passes to the 0.26, not 0.5 [D; rounding allows 0.41-1.30 for the time exponent]. This law gives 17-20 t/ha/y at Mount Keith with two to four fresh lifts a year (measured 24) and 6-10 at King City (10-13).

- Mount Keith's 24 therefore reflects fresh deposition, not a static surface. Idle, it should be nearer 8 [D].
- Daily churning at 2.5 % brucite would give at most about 57 t/ha/y [D]. Arca's +134 exceeds that.
- The minerals case puts King City's 7.5 % brucite on Mount Keith's area. No such site is known.
- Woodsreef's primary abstract gives [27 and 1,330 g C/m2/y](https://researchportal.murdoch.edu.au/esploro/outputs/journalArticle/Sequestration-of-atmospheric-CO2-in-chrysotile/991005543989307891) [S], or 0.10 and 4.9 kg CO2/m2/y. Use neither 0.4 nor 12.

**Slag uptake: no rate exists.** Ravenscraig's 9-29 kg/t over a 0.3 m layer is 1.5-4.9 t/ha/y [D]. Finer slag could do better. Consett is capped, so says little about tilling.

**Costs.** The verifier, once counted twice here ($104,000 a year), has been removed from this note's staff line; the reconciled ranges never included it twice and are unchanged. Minerals omits site costs, registry fee, access, hazard control, capital and closure. Even with minerals' uptake, central costs give $38 (slag) and $58 (tailings).

**Not opened:** Wilson 2014 (Waikato repository refused access; ANU and Bern restricted). Power 2020 and Stubbs 2022 appeared only on a third-party site, so were not used.

**Deciding measurement:** net CO2 gained per hectare in 12 months at 0, 1, 4, 12 and 52 passes a year, on slag and on brucite tailings. Use 20 × 20 m plots in five blocks. Measure inorganic carbon, density and brucite or portlandite by depth to 0.5 m, with monthly flux chambers and radiocarbon. The notes predict about 3-4 against 30-40 t/ha/y.

**Arid-site scenario added (coordinator follow-up).** With a Wuhai-type climate, the favorable thin-lift case goes from under $5 (36,000 ha) to $7.6-13.4 unirrigated and $68-121 irrigated; the $5 paper case does not survive. Climate figures are from the sibling evidence note, not reopened by me; the drying estimate is my own assumption-based calculation.

**31 Dec 2026, after an outside referee.** All five of the referee's figures reproduce ($10.5, $9.8, $4.3, $4.5, $3.1); the favorable thin-lift result is now stated as a range with conditions, and "no arid case reaches $5" is narrowed to cases where the project pays for placing.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Oil-shale ash.** The $135 central and $18 favorable, and the 0.04 Mt a year at $18, are withdrawn. Rebuilt: about $370 central (200-420) and $36 at best (28-67), with no useful removal at worst ([ash rebuild](../replication/ash/README.md)). The worked layer and area here were too large. Documented supply at $20 or less is now zero.
- **Tilled lime yards.** Rebuilt and checked: about $236 central, $21.5 humid and $25.6 dry at best ([lime-yard rebuild](../replication/limeyards/README.md)). The $15 holds only with full mixing and about 0.13 Mt a year in one programme, and the $77 is probably low.
- **Tilled brucite tailings.** A blind rebuild supports the reconciled figures: about $420 central (to 830 with a hired dozer) and $44 at best (to 130), against about $400 and $41 here ([tailings rebuild](../replication/tailings/README.md)).
- **Thin lime is settled at higher figures (these replace every thin-lift cost in this note and below).** Two models were reconciled ([thin-lime reconciliation](../replication/reconcile_lime/README.md)). Per net tonne at 5,000 / 25,000 ha: central $79 / 82 humid and $117 / 116 arid, not $52 / 49 and $68 / 64; favorable $14.5 / 12.7 humid and $19.9 / 17.5 arid, not $7.3 / 5.1 and $10.9 / 7.7; documented $257 / 248 and $322 / 310. The one-at-a-time ranges $3-11 and $5-16 are withdrawn.
- **Why, and what is left of $5.** Moving the cake is now charged, and only 0.3 of the mixing gain is kept in the central case and 0.6 in the favorable one. If the plant drops the cake at the field edge the favorable cost is $10-18. It falls just under $5 ($4.98, 25,000 ha, humid) only if delivery and spreading are both free, which the ruling on free hauling does not admit. The conditional 1.8 Mt/y at $5.1 is zero at that price. Tilled yards have since been rebuilt; see the bullet above.
- **Challenge yard.** The favorable $5.7 quoted above is $9.8 once the spent layer is hauled ([challenge](../challenge/README.md)). The $43 central and the explanation of the gap stand.
- **Arid central figures (resolved).** The replication took this note's $68 / $64 from a scratch run. The arid section above now prints them (no irrigation, moist share 0.35), and `inplace.py` reproduces them. Both are now superseded by $117 / 116.
- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../idle_lime_e20/README.md)).
