# What do physics and commodity prices allow? The yardstick for the 3 % target

> **Later findings (2 January 2027):** the source gives a Magallanes wind farm 43 % achieved with curtailment (up to 56 % possible), not about 50 %; at 43 % the floor goes from 0.7 to 0.9 % and mature figures from 12.3 / 14.4 % to 12.4 / 13.9 %; the carried 12 / 21 % stands ([source audit](../evidence/verification_t3/README.md)).

AI model results from desk work, 1 January 2027. **Nothing was measured, nobody was contacted, no expert has reviewed this.** Every cost below except the current costs is a paper case: no design, no site.

**Physics is no obstacle: the reversible work costs $3-6 a net tonne, under 1 % of today's cost everywhere. Borrowed industrial prices are: a mature fan, kiln and compressor plant with each line at a low price from a comparable industry still costs about $70-85 a tonne, or 8.5-14 % of today's as-designed cost in the five places. A first plant costs $130-145 (21-23 %), and $272 (30 %) in Iceland.** This prices one family of designs. It is a yardstick, not a bound on all designs.

2025 US dollars per net tonne of CO2 from ordinary air, stored 1,000 years or more (class A), capital at 7.5 % a year plus 2 % upkeep. Tags: [S] source opened, [N] sibling note, [D] computed by [`limits_t3.py`](limits_t3.py), [A] judged, [U] search excerpt or recalled. Untagged figures are [D].

## Floors by place

| Place | Today's cost (range) | 3 % | Physics only | First plant, best prices | Mature, best prices | Expected: first / mature |
|---|---|---:|---:|---:|---:|---:|
| Ector County, Texas (STRATOS) | 617 (552-686), documented plant | 18.5 | 4.10 | 130 (21 %) | 69.6 (11 %) | 212 / 80.3 |
| Hellisheidi, Iceland | 919 (627-1,370), Orca as designed | 27.6 | 5.30 | 272 (30 %) | 77.9 (8.5 %) | 440 / 87.8 |
| Shreveport, Louisiana | 623 (555-699), model | 18.7 | 6.15 | 145 (23 %) | 83.2 (13 %) | 234 / 94.1 |
| Ibri, Oman | 573 (304-698), model | 17.2 | 2.64 | 133 (23 %) | 81.3 (14 %) | 209 / 92.1 |
| Cabo Negro, Magallanes, Chile | 689 (568-689), model | 20.7 | 5.05 | 145 (21 %) | 85.0 (12 %) | 233 / 99.3 |

- **Today's cost** is the as-designed figure in [common_c0.csv](../baseline_t3/common_c0.csv). Oman's low end, 304, is a bound rather than a case. Against the low ends the mature figures are 12-27 %.
- **First plant:** 500,000 t/y (36,000 in Iceland, the size of Mammoth, nine times Orca), capital 40 % over the borrowed price, 84 % of design output. **Mature:** 1 Mt units on a 5 Mt/y site.
- **Expected** adds overruns, low output and plants that never run. It forecasts no real design.

Details: [lines.csv](lines.csv), [results.csv](results.csv), [ratios.csv](ratios.csv).

## Line by line

Full list: [limits.csv](limits.csv).

1. **Air.** Each tonne needs 2.65 million m3 (3,130 t of air) at half capture. Fan work at 25 Pa is 28 kWh. Farm tunnel fans would cost about $25 per yearly tonne; a complete cooling tower for the same air, $192, or $20.2 a tonne [D on U, not confirmed]. An 8 m/s wind offers 38 Pa, enough for a thin bank, with about 0.026 m2 of opening per yearly tonne. A 100 m chimney needs air 10 C warmer, or 31 GJ of heat a tonne, so it works only on waste heat.
2. **Air somebody already moves.** A very large power-station tower passes enough for about 310,000 t a year, a 100 MW data centre 73,000, a coal-mine fan 1,400, a building 120 [D on U, A]. Even a free contactor and no fans save only $11.5 of the $69.6.
3. **Surface.** Tower fill and broken rock both cost about $0.4-0.5 per m2. Ground is what costs: a lined heap-leach pad is at least $29 per m2 [S, indexed]. A strong hydroxide film on such ground costs $99 a tonne; on tower fill, about $2.
4. **Chemicals.** Once-through alkali fails on price: soda ash $361 a tonne of CO2, quicklime $331, caustic soda $454. Soda would have to cost under $8 a tonne at Ector County. Amine at today's use and price is about $203; a 3-year life at $5/kg gives $14.4, and 10 years $4.3.
5. **Energy.** Reversible separation and compression take 205 kWh. Mature separations reach about 19-33 % of ideal (oxygen, desalination) [D on S, U], against 5 % implied for air by [House et al.](https://dspace.mit.edu/handle/1721.1/71854) [S]. At 25 %, $35 power costs $21 a tonne. Splitting limestone needs at least 4.0 GJ; design gas use costs $18.4 at $3.5/GJ and $5.7 at [Waha's 2025 average](https://pgjonline.com/news/2026/may/waha-gas-prices-hit-16-week-high-as-permian-pipeline-constraints-ease) [S].
6. **Sun-only running** pays only for equipment under about $82 per yearly tonne (sun $12.9, firm $45 per MWh). STRATOS cost $3,600.
7. **Storage.** Compress, pipe and inject at 1 Mt/y costs at least [$17.3](../replication/ancillary/README.md) per tonne stored [N]. In-place storage needs only about $2.1 of monitoring and fees.
8. **Labour.** An [800,000 t/y ammonia plant](https://www.opportunitylouisiana.gov/news/gov-edwards-incitec-pivot-dyno-nobel-and-cornerstone-chemical-dedicate-new-ammonia-production-plant-in-jefferson-parish) with 65 staff [S] works out at $8.9 a tonne. Ten people at 17,000 t/y cost $64. Water is about $2. Land rent was not priced.

## Which single lines exceed 3 % alone

Ector County's whole budget is $18.5. Each of these uses it up ([single_lines.csv](single_lines.csv)): STRATOS's capital ($511); any bought once-through alkali; today's amine; firm power at $35 with 25 % separation ($21.0); a cooling tower ($20.2); compress-and-inject at 1 Mt/y with kiln CO2 included ($21.9). Kiln gas at $3.5 just fits, leaving nothing. Louisiana's budget ($18.7) is about the same; Oman's ($17.2) is also passed by kiln gas and a cement line; Chile's ($20.7) is passed by compress-and-inject and firm power. Iceland's ($27.6) is passed by none of the last three alone. Among the yardstick's own lines ([lines.csv](lines.csv)), regeneration capital exceeds 3 % alone in every first plant and in mature Oman and Chile, and separation power does in mature Louisiana and Oman.

**Giving lines away** ([giveaway.csv](giveaway.csv)). Ector County still costs $18.5, its whole budget, with the kiln, compressor, air contactor, gas and water and chemicals all free. Halving all capital gives $49.6. At the ammonia plant's capital ($1,430 per yearly tonne) the same yardstick costs $186 ([sensitivity.csv](sensitivity.csv)).

## The machine that would cost 3 %

Full specification: [spec.csv](spec.csv).

| Line | Needed, Ector ($18.5) | Needed, Iceland ($27.6); Oman ($17.2) | Best mature number for the same job | Verdict |
|---|---|---|---|---|
| Energy | 473 kWh at $12.9/MWh, all hours | same | 33 % efficiency: desalination; that price: Saudi solar, sun hours only [U] | inside physics, outside industry |
| Storage, pipe, registry | $4.3 | same | very large hubs in one model [N] | edge of industry |
| Labour, water, chemicals | $3 | same | labour alone $8.9 (ammonia) | outside industry |
| **Whole plant, compressor included** | **$43 per yearly tonne** | **$126; $31** | compressor alone $86; Indian cement plant about $89-119 per tonne; ammonia $1,430; STRATOS 3,600 | **inside physics, far outside industry** |
| Or no gas: rock already lying in place | $127 per yearly tonne of ground and work | $210; $114 | see uptake below | inside physics, unproven |

**The plant figures assume $12.9 power all year, which no named place offers.** At local firm prices the energy and fixed lines alone exceed the target in Texas ($35) and Oman ($45): no plant at any price. Iceland ($35) leaves $27 per yearly tonne. Against the low end of current cost the $12.9 figures shrink to $25 (Texas) and $46 (Iceland), and to nothing in Oman.

The [passive design note](../passive_e20/README.md) found $62 for a perfect machine at $20. This agrees in size. It charges more a year per dollar of plant; this note's 9.5 % would allow it about $76 [D].

**For the no-gas machine, uptake per square metre decides.** At Ibri it needs 254 kg of CO2 per m2 a year on a lined pad, 48 on ground at algae-pond cost ($5.4/m2 [U, A]), or 8.7 on ground costing $1/m2 [A]. Nature offers roughly 238 at most (air side, 10 mm/s [A]); a strong hydroxide film takes 31; the best passive tailings rate we found is 4.9 [U]. In Iceland the three needs are 139, 26 and 4.8; that last match is not a pass: tailings take up that CO2 anyway, so it is not additional. [Tilled tailings](../replication/tailings/README.md) were rebuilt at about $420 [N].

**Outside physics or commodity prices:**
- bought alkali used once;
- freshly mined rock on a lined pad at Ector County (366 kg/m2 a year) or Ibri (432), above the air-side limit;
- rock already in place on a lined pad at Ibri (254).

**Inside physics but outside present industry:** the rest, above all a complete chemical plant for less than, or little more than, a bare compressor's price.

**For designers:** moving air differently cannot reach 3 % by itself. A gas route needs its whole plant at $31-126 per yearly tonne and $12.9 power all year. A no-gas route needs additional uptake near a hydroxide film's rate, on ground costing a few dollars per m2.

## Limits

- **The yardstick figures lean low.** One Indian cement line stands in for regeneration, even for electric designs. Missing: oxygen and pellet plants, owner's costs, permits, and capital for water supply.
- **Inputs that carry the result:** the cement-line price (its high end adds $7), the $50 shell [A] and 25 % separation efficiency. A supplier's quotation for a contactor and a kiln would settle the first two.
- **Weak sources.** Many analogue prices are search excerpts, and farm-fan prices are old lists scaled up [A]. The basalt storage price is a promoter's. Oman and Chile prices for gas and firm power are judged. No STRATOS staffing was found. See [sources.csv](sources.csv).

**Changed after the first result (author):** an algae-pond ground price was added to the specification, and Shreveport's "yes" was relabelled as arithmetic only. No cost moved.

Run `python3 -B limits_t3.py` (a few seconds). Ledger: [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two runs identical. Separate recalculation gave 126 kWh separation, 78 kWh ideal-gas compression, 2.65 million m3 of air, 28 kWh of fan work at 25 Pa, 38 Pa and 303 W/m2 of wind, 0.026 m2 of opening, 31 kg/m2/y for the film and 4.0 GJ for limestone. Real CO2 needs less than ideal-gas compression work, so "physics only" is slightly high [A].

**Sources.** Reopened and confirmed: leach pad, farm fans (the $8,456 is in the paper's own table), ammonia plant, Waha gas, cement at $119/t, tower fill, $1.09 c solar. Not confirmed, so treat as [U]: the $80/gpm cooling tower; the $40M lime works (vendor kiln quotes are $5-10M, so that sensitivity row may be far too high); cement at $86/t (a report of about $89 was found); the 1.29-1.31 c solar bids. No complete compressor, well or lime price was found by search; the compressor rests on [after-capture](../replication/ancillary/README.md), a cost without contingency.

**Changed through the script** (before -> after).
- Iceland current cost: 1,120 (Mammoth at a full build never completed) -> 919 (Orca as designed). Mature 7.0 -> 8.5 %; first 24 -> 30 %.
- Shreveport current cost: 3,950 (announced) -> 916 (model), first plant 17,000 -> 500,000 t/y. Mature 2.1 -> 9.1 %; first 415 -> 145. The arithmetic "pass" is gone.
- Specification: added local firm power and the low end of current cost ([spec.csv](spec.csv)); upper figure $182 -> $126.
- Two sensitivity rows, mature Texas $69.6: contactor at a complete cooling tower's price $80.0; upkeep 4 % (as machines_e20) instead of 2 %, $78.0.

**Favorable inputs left in place.** Contactor at half a complete cooling tower; 2 % upkeep; Waha gas at its unusually low 2025 price ($3.5 gives $82.6); $2.4 injection-site storage at a 5 Mt/y hub, which is a model's low storage figure (the rebuild's $5.2 gives $73.3); no oxygen plant, pellet loop or owner's costs. None helps toward 3 %. Other designs' paper floors ([passive note](../passive_e20/README.md), from $56) lie below this yardstick, so $70 must not be quoted as the lowest possible.

**Added 1 January 2027 (same checker).** Current costs for Louisiana, Oman and Chile above were expected values (916), not as designed; all five places now use [common_c0.csv](../baseline_t3/common_c0.csv): mature 9-9.3 % -> 12-14 %, first plant 15-16 % -> 21-23 % there; Texas 615 -> 617, unchanged in percent.
