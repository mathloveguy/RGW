# Field-kiln ("artisan") biochar against $5 per net tonne

31 December 2026. AI desk work, checked by a second AI session. Nothing was measured, no expert reviewed it. `python3 biochar.py` writes the CSVs.
Tags: [S] read in the source, [D] derived in the script, [A] assumed, [U] unverified. Sources: [sources.csv](sources.csv).

## Findings

1. **It does not reach $5.** Class B storage (100-1,000 years), per net tonne CO2, before soot: documented-worst $1,071, central $100, best-defensible $23 [D from S and A]. A favorable stack gives $6.0, a **paper case** that prices the kiln, water, crushing, spreading and audits at zero.
2. **Registry fees alone are $3.2 (best) to $6.1 (central) per net tonne** [S, D]. They are billed on registry tonnes, which exceed net tonnes. Central has no room for any work under $5.
3. **Labour:** the best case could afford 0.27 person-days per tonne CO2 with every other cost at zero. It uses 2.1; central uses 9.
4. **Soot may erase much or all of the removal.** No registry rule read here deducts it, and it is outside the headline.
5. **The study's class B frontier should not change.** The $23 assumes free residue. Biochar needs 2-4 t of dry residue per net tonne, against about 0.6 t for burial.

## Mass, carbon and gases

| Item | Value | Tag |
|---|---|---|
| Dry biochar yield | 22 ± 5 % of dry feedstock | [S] corn2016 |
| Carbon content | 76 ± 9 % (Nepal, mainly shrubs); 49-82 % (Uganda) | [S] corn2016, uganda2024 |
| Methane, 2016 mean, the registry default | 30 ± 60 kg/t biochar | [S] corn2016, csi21a |
| Methane, dry (up to 16 % water) | 1.4-4.8 | [S] lotz2026 |
| Methane, wood at 20-25 % water; straw at 18 % | 3.4-4.6; 20 | [S] lotz2026 |
| Methane, above 25 % water | 31-38 | [S] lotz2026 |
| Methane, twigs and leaves above 40 % water | over 500 | [S] corn2023, abstract |
| Methane, dry sesame; coffee husk | 17; 179 | [S] uganda2024 |
| CO; particulates | 28-101; 11-62 | [S] corn2016, uganda2024 |

- **Central uses 15 kg methane per tonne** [A], between dry wood (5) and semi-moist straw (20). The standard requires feedstock under 25 % water [S]. At the default 30 kg, central is $151. The 2026 tests were supervised, and a co-author helped write the standard, so unsupervised kilns could do worse.
- N2O was not measured. At 10 % of NOx [A] it is about 0.01 t CO2e per tonne of biochar.

## What the residue would have done

Tonnes of CO2 per tonne of biochar [D, [bases.csv](bases.csv)]:

| Basis | Central | $/t | Best | $/t |
|---|---:|---:|---:|---:|
| **Strict (headline):** kiln methane charged in full | 1.17 | 100 | 2.13 | 23 |
| Residue would be burned: kiln methane is not extra; char the fire would leave is deducted | 1.59 | 74 | 2.07 | 24 |
| Registry: 75 % of carbon, methane handled separately | 1.77 | 66 | 2.07 | 24 |

- In paired tests the kiln emitted 36 % less methane per tonne of feedstock than open burning (average) [S] lotz2026. Charging methane in full therefore overcharges where burning is the real alternative. The surplus saving is avoided emission, not removal, and is not credited.
- Residue left to decay dry emits little methane [A]. Central deducts 0.18 t for carbon it would have left in soil [A]. The best case deducts none, which fits only a burning baseline.

## Soot

- Measured particulates are 11 (2016 mean), 27 (maize cobs) and 62 kg (twigs and leaves) per tonne of biochar [S]. If 10 % is black carbon [U] and the rest organic matter [A], with 100-year factors of 740 ± 370 and -46 [S] bond2011, net warming is about 0.4, 0.9 and 2.0 t CO2e.
- Central then becomes $143, $371 or no removal; best becomes $28, $40 or $454 [D]. At the low end of the soot factor the effect is about zero.
- A preliminary US field study puts flame-cap kilns 2.7 t CO2e **worse** per tonne of biomass carbon than complete combustion without biochar, about 5.7 t net warming per tonne of biochar [S, D] amonette2026. It rests on one black-carbon measurement and was read in a grant summary.
- Open burning also emits soot, so the kiln may still beat burning. That is an avoided emission.

## Durability class

- The standard registers 75 % of the carbon as lasting over 1,000 years, for all certified kiln char [S].
- The Woolf 2021 decay model gives, for hot-kiln char, **76 % at 100 years and 17 ± 7 % at 1,000** in 25 °C soil; at 14.9 °C, 82 % and 25 % [S, Table 3].
- Sanei 2024 finds 76 % of commercial samples fully inertinite. Its 64 samples came from an industry group; none is labelled as flame-curtain char [S].
- A 2024 test found that inert-pool models often overestimate persistence and the common two-pool model underestimates it [U].
- **Class B is right.** On published decay evidence, 17-25 % of the carbon could be called class A. In the central case methane consumes that share, so class A removal is zero; the best case costs $155. If the 75 % claim is accepted, class A costs $102 and $26.

## Labour and pay

No time study of the whole chain was found. Anchors, person-days per tonne of biochar:

| Anchor | Value | Tag |
|---|---:|---|
| US trial, 45 batches in three kilns, costed at 50 kg a batch | 21; best kiln 12 | [D] purdue2026, abstract |
| Tending a 2 m3 kiln only | 0.75 | [S, D] corn2016 |
| US forestry planning sheet, one worker per kiln, travel included | 3-4 | [S, D] wilson |
| Largest programme: 462 jobs, 47,862 t | 2.5 if earned in one year, 6.3 if over 2.5 years | [D] seller's figures; "job" undefined |
| Village piece rates, Rs 7-10 per kg, if all wages | 14-20 | [S, D] nl2026 |

Values used [A]: documented-worst 22, central 10.5, best 4.5, favorable stack 1.5. The anchors bracket them.

**Pay:** reported kiln pay is Rs 500, about $5.8 a day [S]. The Anker living wage for rural Bhadohi is Rs 14,509 a month [S], or $6.5 a day over 26 days [A], and $7.7 over 22. The page does not say whether it is net pay. Use the living wage; central differs little ($100 against $94).

**Machines do not rescue it.** An air-curtain burner yields 300-500 lb of biochar an hour on 1.1 gallons of diesel [S, maker]. With two workers [A] that is about 0.65 person-days per tonne CO2, still above the allowance. Its fuel alone costs about $11 per tonne CO2 [D, fuel price A]; machine and excavator add roughly $113-281 [U costs].

## Other lines (US$ per t biochar)

Central: kiln and tools 12, water 2, transport 5, training and supervision 20, laboratory 1, audit 2 [A]; 3 % reversal [A]. Fees [S] csifees: label €3.00 per t CO2e (€2.40 above 10,000 t), verification €0.20, retirement €0.30. Annual fees are not modeled.

Without supervision, lab and audit, central is $81; with 4.5 or 22 person-days, $67 or $164 [D].

## Market check and scale

- Village piece rates alone come to $70-100 per net tonne on the central balance. A Nepal cost of $144 per tonne of biochar gives $123 [D]. Retail credits sell at £150 [S].
- Largest programme found: nearly 100,000 t CO2e delivered, about 15,000 a month [S, seller]. That is a rate of about 0.2 Mt a year on registry tonnes.
- 100 Mt net a year would need about 390 Mt of dry residue and 3.5 million workers [D].

## Frontier: paragraph for the maintainer

> Field-kiln biochar does not change the class B frontier. Per net tonne it costs $1,071 (documented-worst), $100 (central) and $23 (best-defensible), before soot, at a demonstrated programme scale of about 0.2 Mt/y of registry tonnes. The $23 assumes free, dry residue at the kiln and 4.5 person-days per tonne of biochar. Compare it with burial of free waste wood ($13-22, floor $11.5), not with the $39 for purchased residue. At that row's residue price ($40 per dry short ton, unverified), biochar costs $117 best and $272 central, against $39 and $55. Soot could remove most of the net. Keep $55 and $39; list biochar as an uncounted class B route.

## What would change this

Kiln soot and black carbon measured in real use; person-days recorded across a season; methane audits of unsupervised straw; millennial persistence of kiln char. Not priced: health, land, crop benefit, CO (roughly 0.1 t CO2e per tonne of biochar [D]).

## Independent check (31 Dec 2026, second AI session)

All six original CSVs reproduced exactly. Corrections, old to new:

- **Fees** were added per net tonne although billed per registry tonne: central $4.0 to $6.1; best $3.3 to $3.2; the $5 labour allowance for central 0.15 to 0.
- **Central methane** 30 to 15 kg/t, from 2024 and 2026 measurements the first draft missed. Central $146 to $100; documented-worst $1,058 to $1,071; stack $6.5 to $6.0.
- **Added:** soot, burning baseline, labour anchors, machine variant, purchased-residue comparison, and worst and paper-case ledger rows.
- **Confirmed in the sources:** 2016 yields and emissions, the 75 % rule, the 30 kg default, fees, decay-model values, seller's tonnes, piece rates.
- **"Documented-worst" is only partly documented:** its $10 wage and overheads are assumed.
- **Not opened:** full texts of the 2023 kiln and US trial papers, the persistence-model test, two US machine-cost studies, the national laboratory report behind the 10 % soot share.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Rebuilt blind.** Central is $112 and best $22, against $100 and $23 here, which hold before soot ([biomass rebuild](../replication/biomass/README.md)). With soot or methane at published high factors the best is $26-39 and the central up to $269. The $6.0 stack stays a paper case. The buried residue this note compares with is no longer $55 and $39 but $72-91 central and $47 best.
- (1 Jan 2027 session) **Another biomass candidate.** *Corrected, 1 January 2027:* char kept from boilers that already burn surplus residue (class B, not durable removal from ordinary air) is expected to cost about $134 a net tonne with a pyrolyser added beside the boiler; retuning the boiler's own grate gives no net removal in expectation ([boiler char note](../boiler_char_e20/README.md)).
