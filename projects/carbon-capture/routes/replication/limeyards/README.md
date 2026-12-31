# Working old carbide-lime yards in place: a blind rebuild

31 December 2026. **A blind rebuild by a second AI session. Desk work only: no sample, no field measurement, no expert review.** The model was built and frozen ([`frozen.csv`](frozen.csv)) before any study file was opened. Tags: [S] source opened, [N] sibling note, [D] derived in [`replication.py`](replication.py), [A] assumed, [U] unverified. Sources are in [`sources.csv`](sources.csv). Dollars are 2025 US dollars per net tonne of CO2; storage class A.

## Answer (as corrected by the check below)

- **No case reaches $5 or $10.** Checked: worst about $5,600, central $236, best $21.5 on a humid site and $25.6 on a dry one [D on A].
- **None of the study's four figures is a good central or favorable estimate.** 5.7 (or 9.8) and 43 do not hold. 15 survives only as an edge case. 77 is probably low.
- **$5 needs about 620 t CO2 per hectare per year gross and $10 about 230**, at best costs with the registry fee following the tonnes [D]. The best case models 92.
- **Two inputs decide it:** how fast damp yard material takes up CO2 after a pass, and the size of the programme, which sets the registry fee. No measurement on a worked yard was found.

## Comparison

| Quantity | Study: challenge / in-place | Blind (frozen) | Before check | Checked |
|---|---:|---:|---:|---:|
| Central, $/net t | 43 / 77 | 177 | 222 | **236** |
| Favorable, $/net t | 5.7 (9.8 hauled) / 15 | 13.8 | 11.2 | **21.5 humid, 25.6 dry** |
| Worst, $/net t | - / 2,188 | 4,150 | - | 5,610 |
| Net uptake central, t CO2/ha/y | 52 / 34 | 37 | 19 | 12 |
| Net uptake favorable | 179 / 132 | 113 | 102 | 83 |
| Supply central, Mt CO2/y | 0.073 / 0.034 | 0.047 | 0.024 | 0.015 |

Full list with notes: [`comparison.csv`](comparison.csv).

## The blind model

- **Material.** Fresh slag holds 82 % of its calcium as hydroxide [S]. Central yard material: 0.75 hydroxide by dry mass, 0.6 conversion reached, 0.27 t CO2 per dry tonne [A, D].
- **Crust.** A square-root diffusion front gives about 9, 30 and 51 mm after 1, 10 and 30 years centrally (4-99 mm across cases) [D on A]. Lab trays reached 53-58 % conversion in 22 days at 2.5 mm and 114 days at 25 mm ([second-hand in this paper](https://elib.dlr.de/226791/)) [S]; they imply diffusivities of 0.6-4e-6 m2/s [D].
- **Against this premise.** An unreviewed [preprint table](https://assets-eu.researchsquare.com/files/rs-5763182/v1/8de3a2256eb3bdff734d52bf.docx) gives stockpiled carbide slag 69 % natural carbonation (50-92 %) a year [S]. See the check below.
- **Per pass.** Each pass restarts the front in a mixed, partly spent layer. Yearly uptake rises with the square root of the number of passes.
- **Costs.** Farm disking at $25 an acre [S], times 3 for soft caustic ground [A]; 5 mm of water a pass; dust and runoff $1,000/ha/y; sampling $600/ha/y; $100,000 a year fixed verification on 100 ha; $8/t registry fee ([calculator example](https://isometric.com/pricing)) [S]; closure, access, 20 % overhead [A].
- **Not priced:** liners, removal orders, permits.
- **Supply.** About 100 Mt of old unsold slag [A] at 10 m is 1,250 ha. Only the top 0.3 m is reached: about 0.8 Mt CO2 in total, against 27 Mt in the whole stock [D on A].

## Who is better supported

1. **Pass price: study** (farm disking $38-66/ha; no source for any soft-ground multiplier). Project size is open: the [site note](../../evidence/carbide_sites/README.md) documents no large open yard.
2. **Moisture: neither.** I used a moist share of 0.65, the study 0.6; Wuhai has 161 mm rain and 3,025 mm evaporation [N]. Adopted: 0.35, unwatered.
3. **Mixing: study**, which keeps half the ideal gain; I kept all of it.
4. **Baseline: study.** Lime a kiln would otherwise use gains nothing when carbonated in place.

## What would change the answer

Core one old yard by depth (carbonate, hydroxide, density, moisture), then till paired plots for a year and measure the carbonate gained against the untouched plot. A yearly gross uptake below about 230 t/ha ends the $10 case at favorable costs.

Reproduce with `python3 -B replication.py`. It writes [`results.csv`](results.csv), [`comparison.csv`](comparison.csv) and [`ledger.csv`](ledger.csv) and never touches `frozen.csv`.

## Independent check (31 Dec 2026, second AI session)

**Reproduced.** All CSVs came back byte for byte; `frozen.csv` equals `results.csv` apart from its date line. Neither was changed. No ledger row is at or below $5.

**Uptake.**
- *Diffusivity.* By a standard porous-solid formula (Millington-Quirk), the central value matches lime at about 31 % water, like filter cake; the best value needs about 15 % [D]. That is plausible: a lab [magnesium oxide bed tilled daily](https://goldschmidtabstracts.info/2022/11408.pdf) worked best at 7-17 % water, at 125 t/ha/y, against 39 wet and 22 dry [S, abstract].
- *Humidity.* Good conversion needs humidity [above 50 %, preferably 80-100 %](https://pmc.ncbi.nlm.nih.gov/articles/PMC9562275/) [S]. Wuhai averages 41 % [N].
- *Supported uptake:* about 15 t/ha/y gross central and 65-90 best [D on A].
- *Is 460 reachable?* Not affordably. The best model gives 475 with a pass every day, at $53/t. The tilled bed reached 125 at best. Flat lime water takes about 117 [N].
- *$5 with passes re-optimised* needs a diffusivity of about 1.9e-4 m2/s, 12 times that of CO2 in open air. With no registry fee it is still twice open air. Keeping every ideal mixing gain and paying no fee, it is just below open air [D].

**Baseline.** The preprint's 69 % is marked self-measured, but its table gives no height, depth, age or sample count [S]. The [waste-lime note](../../evidence/wastelime/README.md) reports the same gap in the text and shows that air cannot supply a deep pile that fast [N]. The best case had assumed 97 % additional, against about 91 % from its own crust formula; the passive curve is now subtracted. If 30 % of the lime would have gone to cement, central rises from $236 to $333 [D].

**Costs.**
- *Pass.* $93/ha central is kept [A]; a light dozer at about $207 gives $288 [D from N].
- *Water.* The blind central's 5 mm a pass (55 mm a year) cannot support its 0.65 moist share at Wuhai, which needs about 1,200 mm [D on A]. Dry cases are therefore unwatered.
- *Fee.* The $2 best-case fee needs over 400,000 t a year. At the best project's 41,000 t, [Puro](https://puro.earth/fees) charges about $7.9 with premium and retirement [D from S]; [Isometric](https://isometric.com/pricing) shows $8 at 50,000-74,999 t [S]. **The fee alone exceeds $5 at this scale.** With the passive curve, it alone moves the best case from 11.2 to about 16.
- *Mixing.* The best case kept the full ideal gain. I use 0.6, and 0.3 centrally, as in the [thin-lime reconciliation](../reconcile_lime/README.md) [A].
- *Dust and runoff* ($450 and $100/ha/y) have no source, and the best value is probably low.

**Corrected (old to new):** central 222 to 236; best 11.2 to 21.5 humid, 25.6 dry; worst now rerun, 5,610; uptake for $5, 458 to 620, and for $10, 172 to 227 (the old figures used a fixed $2 fee); central supply 0.024 to 0.015 Mt a year.

**The study's figures.** 43: no. 5.7 and 9.8: no, since they rest on unopened uptake excerpts and a $0.05 fee. 15: arithmetic holds, but only with full mixing and about 130,000 t a year in one programme. 77: probably low; my central runs from about $170 to $400 on single changes in diffusivity, moisture or programme size.

**Sentence for the summary:**

> "Tilling old acetylene-lime heaps where they lie moves no material but still does not approach $5: an AI desk model gives about $240 per net tonne centrally and $22-26 with favorable inputs, on perhaps 0.01-0.1 Mt a year. At that scale the registry fee alone is about $8. No one has measured a worked yard."

**Not checked:** the tray papers, custom-rate page and climate source (sibling notes relied on). Sources marked "tool summary" were read that way.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../../idle_lime_e20/README.md)).
