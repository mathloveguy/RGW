# How much spare alkali can one works destroy with bought acid?

> **1 January 2027, later finding:** at the settled consent odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8), not 905,000; the verdict gets stronger ([consent note](../consent_e20/README.md)). Details are in dated lines at the end of this note.
>
> **Later findings (1 January 2027):** Works sharing costs under undocumented rules would still each need at least 216,000 t CO2-eq a year for an expected $20 (63,000 t only at unusually low site costs), against 48,400 t documented ([red team](../redteam_e20/README.md)).

31 December 2026, corrected 1 January 2027 after an [independent check](#independent-check-1-jan-2027-second-ai-session). AI desk work from public pages and process chemistry. No measurement, expert review or contact with anyone. Tags: **[S]** opened this session, **[N]** sibling note, **[D]** derived, **[A]** assumed, **[U]** unverified. Numbers: [`bound.csv`](bound.csv). Sources, including those that would not open: [`sources.csv`](sources.csv).

## Findings

1. **No works was found with a documented acid purchase or alkaline flow above the $50 requirement.** The largest documented one is still Rosignano at 48,400 t CO2-equivalent a year [N]. No ledger row is written.
2. **For an expected $20 at today's consent odds, no sector reaches the requirement, even on its chemical ceiling.** The largest ceiling, alumina on all the caustic it buys, is 64 % of it [D].
3. **For $50, three chemical ceilings pass (alumina, soda ash, a textile cluster), but no realistic reading does.** The same holds for $20 with consent already in hand.
4. **Pooling many small works does not pass at central costs.** About two fifths of the yearly fixed cost can be shared; the rest stays at each outfall.

So the answer is "not found, and very unlikely for $20", not a proof that none exists.

## The requirement

**One basis is used here:** "CO2-eq" means one mole of CO2 per equivalent of alkali destroyed. The model is the [site note's](../effluent_sites/README.md) paper soda works [D on N, A]. Other notes state the same works on other bases:

| Step (mean factor) | Net per t CO2-eq | At the $20 size, today's odds | At $20, consent held |
|---|---:|---:|---:|
| Alkali destroyed, one CO2 per equivalent | 1 | **905,000** | **299,000** |
| "Net-equivalent": uptake 0.70 and buffer 0.95 only (`expected`, `tests_e20`) | 0.665 | 602,000 | 199,000 |
| Gross uptake: 0.667 mol/eq, then carbonate share 0.926 | 0.618 | 559,000 | 185,000 |
| After calcium carbonate at the outfall, 0.775 | 0.479 | | |
| After a 5 % chance of no extra uptake, 0.95 | 0.455 | | |
| After spared acid that needs limestone, 0.911 | 0.415 | | |
| Net, after own emissions and storage buffer, 0.95 | 0.394 | 356,000 | 118,000 |
| Expected net, after partial grants (0.49) and a 20 % chance of consent | 0.0386 | 34,900 | |

The site note's 374,000 and 123,000 are the net row, about 5 % higher because it uses mean inputs instead of draws. Own emissions have no separate line in the model; the 0.95 covers them [A].

| Expected cost | Alkali, t CO2-eq/y | 33 % hydrochloric acid, t/y | 98 % sulfuric acid, t/y |
|---|---:|---:|---:|
| $20, today's consent odds | 905,000 | 2,270,000 | 1,030,000 |
| $50 | 289,000 | 726,000 | 329,000 |
| $100 | 126,000 | 316,000 | 143,000 |
| $20, consent already held | 299,000 | 751,000 | 340,000 |
| $50, consent already held | 95,500 | 240,000 | 109,000 |

The acid counts only where it destroys alkali that would otherwise reach water open to air. The model lets capital stay at $1-6 million however large the works, which favors the large sizes.

**A works that already neutralizes with flue gas or bought CO2 is not an opportunity.** Its alkali already holds that carbon as bicarbonate. If the CO2 is fossil, this is point-source storage, not removal from air. Stopping it would release that CO2 and take the same amount back.

## Sector bounds

The chemical ceiling assumes the works destroys **all** the stated alkali with bought acid. The realistic reading counts only dissolved alkali measured or reported in waste water. It still assumes bought acid.

| Sector | Largest works used | Chemical ceiling, t CO2-eq/y | Share of $20 / $50 | Realistic reading, t CO2-eq/y |
|---|---|---:|---:|---:|
| Alumina, all bought caustic | Alunorte, 6.3 Mt/y | 576,000 | 0.64 / 1.99 | 17,000-56,000 [D on S, N, A] |
| Soda ash, ammonia-soda | Haihua, 3.0 Mt/y | 377,000 | 0.42 / 1.30 | 69,900-233,000, typical 94,200 [D on S] |
| Textile cluster, one operator | Keqiao, 170 million m3/y | 317,000 | 0.35 / 1.10 | 74,800-159,000 [D on S, A] |
| Propylene oxide, chlorohydrin | Dow Stade, 590 kt/y | 179,000 | 0.20 / 0.62 | 89,400 [D on U] |
| Kraft pulp | 2.55 Mt/y mill | 84,200 | 0.09 / 0.29 | not estimated |
| Carbide-acetylene PVC, water only | 2.2 Mt/y PVC | 42,600 | 0.05 / 0.15 | not estimated |
| Chlor-alkali | 3 Mt/y NaOH | 33,000 | 0.04 / 0.11 | not estimated |
| Coal ash water; aluminium finishing (each) | large works | 22,000 | 0.02 / 0.08 | not estimated |
| Refinery spent caustic; other alkaline leaching (each) | large works | 16,500 | 0.02 / 0.06 | not estimated |
| Food and drink, steel slag, magnesia, gold and uranium, cement dust | large works | 11,000 or less | 0.01 / 0.04 or less | not estimated |
| Lime softening, desalination | any | 0 | 0 | 0 |

Rows below propylene oxide rest mostly on assumed flows or loss rates.

## Can any works pass?

| Target | Today's consent odds | Consent in hand |
|---|---|---|
| $20 | none, even on ceilings | only on the three ceilings; no realistic reading |
| $50 | only on the three ceilings; no realistic reading | soda ash and textile, high readings only |
| $100 | soda ash and textile, high readings only | also alumina, propylene oxide and Rosignano |

Rosignano would be $232 at today's odds and $87 with consent in hand **if all the acid in its soda-unit table went to the outfall** [D on N, A]. No other entry has a documented acid purchase.

## The sectors that matter

**Alumina.** The Lanjigarh refinery in India reports buying 74.57-83.16 kg of caustic soda per tonne of alumina. Its raw-material table lists no acid, and it states a zero-discharge concept [S, [environment statement](https://d1rbiogke1jwo5.cloudfront.net/wp-content/uploads/2025/10/Environment-Statement-2024-25.pdf)]. The 576,000 t applies the higher rate to Alunorte's 6.3 Mt [S, [Hydro](https://www.hydro.com/en/global/about-hydro/hydro-worldwide/americas/brazil/barcarena/alunorte/)].

This ceiling **mixes two things**. Most bought caustic leaves bound in the red mud solids, mainly as sodium aluminosilicate. At Lanjigarh the mud's 4.57 % Na2O is 71 kg NaOH per tonne of alumina at an assumed 1.2 t of mud, and 88 kg at the 1.49 t implied by the works' own figures [D on S]. That is about all it buys. Acid dosed to waste water never touches this soda, so leaving the acid out frees nothing from it. The dissolved part is far smaller: 42,200-56,000 t if Alunorte lost soda to water at Aughinish's rate, and at most about 17,000 t on Alunorte's own effluent data [D on S, N, A].

Nor is it a hard limit for every refinery. Caustic use varies with the ore (70-110 kg in unnamed [industry estimates](https://www.alcircle.com/news/caustic-soda-plant-setup-in-india-how-aluminium-growth-is-reshaping-demand-costs-and-opportunities-121382) [S]). At 110 kg the ceiling is 762,000 t. Reaching $20 would take 131 kg.

**Soda ash.** Distiller waste holds 7-20-80 kg CaO of alkalinity and 9-30 kg of hydroxide per tonne of soda ash [S, [Table 3-4](https://environmentclearance.nic.in/writereaddata/Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf)]. The ceiling uses 80 kg, which includes undissolved lime. The realistic reading uses the hydroxide; Rosignano's acid use per tonne gives 212,000 t, inside it. The largest single works found is Haihua at 3.0 Mt [S, [industry table](https://www.chyxx.com/industry/201906/750121.html)]; its process is not stated there. Sanyou's 3.4 Mt is two sites, 2.3 Mt near Tangshan and 1.1 Mt in Qinghai [S, [investor post](https://www.xueqiu.com/7593174194/286755185)]. Germany's Rheinberg works discharged its distiller waste, pH 9.5-11.3 and about 8.7 m3 per tonne, straight to the river with no acid step [S, [UBA 2001](https://www.umweltbundesamt.de/system/files/medien/publikation/long/3233.pdf)]. Lukavac was told to use flue gas [N].

**Textile cluster.** Keqiao in China has a dyeing-wastewater system of 820,000 t a day, over 170 million t a year [S, [China News](https://www.chinanews.com.cn/sh/2026/03-06/10582351.shtml)]. It was not opened whether it buys any acid. One Turkish plant used 1.04 kg of sulfuric acid per m3, or 21.2 equivalents [S, [study](https://dergipark.org.tr/tr/download/article-file/947993), Table 1]. At that dose Keqiao would be 159,000 t; the ceiling doubles it [A]. The same table says 0.44 kg of CO2 does the same job, which would make it 74,800 t. The doubled dose equals about 271 kg of caustic per tonne of cloth [D on S, A], which is implausibly high. The volume is also split between two treatment plants serving 110 mills, and some mills must meet an indirect-discharge standard before sending water on [S]. To meet $50 alone needs 38.6 equivalents per m3, and $20 needs 121. Biology, ferrous coagulant and flue gas also neutralize such water, so the real acid load is probably far smaller [A].

**Propylene oxide.** Lime or caustic saponification runs about 10 % excess base [U]; the ceiling uses 20 % (10 % gives 89,400 t). Dow's Stade plant had 590 kt a year in 2004 and the company uses the chlorohydrin route [S, [report](https://www.chemeurope.com/en/news/37965/dow-adjusts-its-nameplate-propylene-oxide-production-capability-in-germany.html)].

**Not an acid case.** Carbide lime from a 2.2 Mt PVC works would be about 4.9 million t CO2-eq [D on U, A], but it is a reused or dumped solid, a different route.

## Pooled programmes

At central values each works keeps about **$999,000 a year** of fixed cost (desk work, permit, capital, monitoring at its own outfall, site staff). A programme shares about **$736,000** (method, central monitoring team) [D on N, A]. Spreading the shared part over any number of works still leaves each works needing:

| Expected cost | Consent odds today | Consent already held |
|---|---:|---:|
| $20 | 477,000 t CO2-eq a works | 145,000 |
| $50 | 176,000 | 53,400 |

So hundreds of small works do not help at central costs. **This depends on the per-site costs, which are assumed.** At the settled model's lowest site costs, the $20 requirement in an unlimited pool falls to 150,000 t a works at today's odds and 42,600 t with consent in hand; for one works alone it is 337,000 and 117,000 t. Even then no realistic reading passes $20 alone at today's odds. In a pool at those odds, only the high soda-ash and textile readings would. With consent in hand and the lowest costs, those two readings pass alone, and more readings pass in a pool, Rosignano's full acid among them. Textile effluent plants are the sector with many similar works. A 10,000 m3/day plant holds 3,410 t and would cost $2,440 per net tonne even in an unlimited pool; a 50,000 m3/day plant, $491 ($151 with consent held) [D on A].

The site note's three-site pool cost $622 against $497 for Rosignano alone [N]. It added two smaller sites with half the chance of consent, and each still needed its own sensors, permit, ecology study and ocean model. Many works on **one common outfall** is the arrangement that would pool properly. That is one works for this purpose, which is why Keqiao matters.

## What stayed unknown, and what to read first

No bound's works was shown to buy the acid assumed. Nothing was opened on acid use at any Chinese soda, textile or propylene oxide works.

Read in this order. All are web pages or published documents, not data files, so no download approval is needed.

1. **Keqiao's two dyeing-wastewater plants:** environmental impact report or discharge permit, for influent alkalinity, yearly acid and ferrous sulfate, and where the water goes. It is one of two unopened cases that might approach the $50 requirement.
2. **Chinese ammonia-soda works** (Haihua first, then Sanyou and peers): impact reports, for process, distiller-waste alkalinity and any acid.
3. **Indian annual environment statements (Form V)**, which list raw materials per tonne of product: Tata Mithapur, GHCL and Nirma for hydrochloric acid. The Lanjigarh copy shows the form is readable, though it may leave out effluent chemicals.

A national discharge-record screen (US monitoring data) would need a file download and the owner's approval. Nothing of the kind was fetched. A 2026 paper on alkaline industrial wastewater was refused earlier and was not retried.

## Limits

- Bounds are process arithmetic, not effluent measurements. Capacity is not output, and output is not effluent.
- Works were not surveyed systematically; a bigger one may exist. "Low" rows use assumed flows or loss rates.
- The pool limit assumes a $1 per tonne (EUR) registry fee and leaves consent odds per works unchanged.
- No registry method for leaving acid out has been shown [N].

Reproduce: `python3 -B alkali_bound.py` (about 40 s, standard library; loads the site note's functions) writes `bound.csv` and `sources.csv`.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The first version ran twice with identical files. A separate script that does not import this one gives 901,000 t for $20, 288,000 for $50, 126,000 for $100 and 299,000 for $20 with consent held. It gives 474,000 and 145,000 t a works for the unlimited pool. The $999,000 and $736,000 fixed costs match the site note's cost lines. Lanjigarh, Hydro, Keqiao, the Turkish plant, Dow and Rheinberg were re-opened and match.

**Corrected.**

| Item | Old | New | Why |
|---|---|---|---|
| Soda ash ceiling | 427,000 t (3.4 Mt works) | 377,000 t (3.0 Mt) | the 3.4 Mt is one company's two sites |
| Alumina ceiling | "hard bound", high confidence | chemical ceiling at one refinery's rate; realistic 17,000-56,000 t | mixes soda bound in solids with dissolved alkali; other ores use more caustic |
| Lanjigarh soda in mud | 71 kg/t | 71-88 kg/t | the works' own mud and water figures |
| Textile cluster | 317,000 t | ceiling unchanged; realistic 74,800-159,000 t | doubled dose is implausible |
| Three sectors "pass" $50 | on bounds | on ceilings only; no realistic reading | same |
| Pooling | "cannot pass" | does not pass at central costs | sensitive to assumed site costs |

**Weak points.** Consent odds and site costs are judgment, and the lowest site costs cut the $20 requirement by about 60 %. The model keeps capital at $1-6 million at any size; three times that raises the requirement to about 1.28 million t. Whether Haihua uses acid, or even discharges distiller waste, is unknown. Whether any Chinese refinery site is larger than Alunorte was not settled.

**For the summary page:** At today's consent odds, one works would have to destroy about 905,000 t a year of alkali, counted at one CO2 per equivalent, to reach an expected $20 per net tonne; that takes about 1.03 million t of 98 % sulfuric acid or 2.27 million t of 33 % hydrochloric acid. No works found comes near it: the largest documented is 48,400 t, and no sector reaches it even if all its alkali were destroyed with bought acid.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Source audit.** The textile cluster's 820,000 t a day is treatment capacity, not measured flow; over 170 Mt a year is the volume treated ([source audit](../evidence/verification_e20/README.md)).

**Later finding (1 Jan 2027):** [Consent precedents](../consent_e20/README.md) put full consent at 2%, lasting partial at 10% and none at 88% (here 3, 17 and 80%). The sizes needed at "today's consent odds" use the earlier, kinder ones, so the true need is larger.
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Chinese acid use searched.** No Chinese works reaches even the $100 size. The largest acid buyer found (Jiangbin, Keqiao) appears to use its acid as a treatment reagent, so no removal is counted there; the Keqiao and soda ceilings from production figures are not acid purchases ([acid check](../china_acid_e20/README.md)).
