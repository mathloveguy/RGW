# Large alkaline effluents: desk screen (test E1)

31 December 2026. AI desk work, corrected in place by a second AI session (end of note), not expert-reviewed. No company or agency was contacted. Tags: **[S]** read in an opened source, **[D]** derived by [`screen.py`](screen.py), **[A]** assumed, **[U]** unverified (memory or search snippet).

## Findings

1. **E1 stays open (hold).** No screen of discharge records was done, so the kill mark ("no reporting site above 24 kt CO2/y") is neither triggered nor cleared. No site near 180 kt/y was found.
2. **There is now one named plant that destroys alkalinity with acid, supplied by its neighbor Inovyn: Solvay's soda ash works at Rosignano, Italy.** It doses hydrochloric acid to neutralize "l'eccesso di calce" (excess lime) before the sea [S, [operator's 2022 study](https://va.mite.gov.it/File/Documento/679794)]. In 2017 it used 110,219.5 t of 36 % and 1,279.9 t of 33 % acid [S, [permit decree](https://va.mite.gov.it/File/Documento/574322), PDF p.113].
3. **Rosignano is worth about 19-26 kt CO2/y, and at most 41 kt/y.** The ceiling counts all the acid [D from S]. The lower range removes the acid used to dissolve brine sludge [D on S and A]. It straddles the 24 kt/y mark and **cannot reach the 61 kt/y (no registry fee) or 180 kt/y (with one) that $5 needs.**
4. **Gardanne is too small and already chose CO2.** The alumina plant's excess water carried 218-283 million equivalents a year, about **8-10.6 kt CO2/y** [D from S]. Alteo chose CO2 injection, due in 2019 [S, [DREAL](https://www.georisques.gouv.fr/webappReport/ws/installations/document/8a8d18be64fae0bd0164faebafd3000c)].
5. **180 kt/y needs** about 193 kt/y of NaOH-equivalent now destroyed by acid, or 237 kt/y of sulfuric acid spared [D]. At Rosignano's acid use per tonne, a soda ash plant would have to make 4.7-6.6 Mt/y, or 3.0 Mt/y if every tonne of acid counted [D].

## Candidates

CO2 uses the study's 26.8 thousand equivalents per tonne (hydroxide, sea uptake at full equilibration).

| Candidate | Base, million eq/y | CO2, kt/y | Form of base | Additional? | Discharge | Evidence |
|---|---:|---:|---|---|---|---|
| **Solvay Rosignano**, left after sludge acid | 500-700 | 19-26 | excess lime, some soda | yes on the face of it: acid destroys it now | Mediterranean, by open channel | D on S, A |
| Same, all acid used (ceiling) | 1,100 | 41 | includes carbonate solids, which would give little or nothing | part only | same | D from S |
| Gardanne excess water | 218-283 | 8.1-10.6 | caustic soda, aluminate and carbonate; split unknown | about none: CO2 neutralization is already the plan of record | Mediterranean, Cassidaigne canyon (deep) | S, D |
| Soda ash complex, 3 Mt/y | 405-2,429 | 15-91 | free lime (hydroxide); limestone solids not counted | only the part destroyed with acid (Rosignano does; others not checked) | sea or river, varies | A |
| Soda ash plant, 0.6 Mt/y | 81-486 | 3-18 | same | same | same | A |
| Bauxite residue liquor, 4 Mt/y residue | 1,308 | 49 | soda, aluminate, carbonate | not shown: two Australian plants use seawater, not acid | sea or storage | A |
| Ethylene spent caustic, large complex | 40-159 | 1.5-6 | caustic, sulfide, carbonate | possible | treatment plant | U, A |
| Kraft pulp mill, large | 80-240 | 3-9 as hydroxide; 1-4 as carbonate | mostly sodium salts and carbonate | small | river or sea | A |
| Cement and steel wastewater (all sites) | not given | 11,000-32,000 worldwide total | hydroxide | requires a switch from mineral acid | rivers | S, [abstract](https://api.openalex.org/works/doi:10.1021/acs.estlett.6c00081) |

The last row is a global total, not a site. The abstract gives a "current global potential of 11-32 Mt CO2 per year at present" volumes [S]; a [press release](https://idw-online.de/en/news868462) names cement and steel and no plant [S]. The full paper returned 403. It is the best lead to named sources.

Smaller classes (carbide-lime water, mercerizing, bottle washing, concrete wash and tunnel water, slag leachate, ash ponds) come out below 4 kt/y each on assumed "large plant" values [D on A]. These are guesses about flow and strength, listed in [`sites.csv`](sites.csv), and they cannot exclude an unusual site. Not sized: cement and lime kiln scrubbers, desalination, alkaline mine drainage, chlor-alkali losses.

## Gardanne in detail

- Flow 270 m3/h permitted, of which 30-40 m3/h is added raw water; measured pH 12-12.55 against a normal limit of 9.5, under a derogation [S, DREAL].
- Sodium: at most 4 g/L Na2O at 250 m3/h, or 7.7 g/L at 130 m3/h of process water only [S, [BRGM review](https://www.actu-environnement.com/media/pdf/news-24297-rapport-brgm.pdf)]. Both give 10.5-10.6 kt CO2/y [D]. Both are maximum concentrations; the mean values in table 5 (p.42) give 8.1 kt/y [D]. Total Na2O includes carbonate and aluminate, and some alkalinity precipitates, so this is a ceiling.
- The same review's options table uses 14,600 t/y of sulfuric acid or 7,000 t/y of CO2 [S, p.149]. The acid figure implies 11.1 kt CO2/y if read as pure acid [D]. These are design estimates, not purchase records.
- A trade paper reported about 6,000 t CO2/y for the new station [S, [JDE](https://www.lejournaldesentreprises.com/article/alteo-construit-une-nouvelle-station-de-traitement-de-ses-eaux-residuelles-par-injection-de-c02-118789)]. We did not confirm that it runs today or where its CO2 comes from.
- **Lesson for the test:** a sulfate screen misses any plant that neutralizes with CO2. Neutralizing with CO2 keeps the alkalinity; carbon from a flue or process source is point-source storage, not air removal.

## Soda ash

**Rosignano** (permit data for 2017; PDF pages of the [decree](https://va.mite.gov.it/File/Documento/574322)).

- Output 684,085 t, in soda-equivalent tonnes (pp.114, 392). Distiller liquor "800÷1.200 m3/h" (p.129), or 10-15 m3 per tonne [D]. This supports the class value of 10 m3/t.
- The two acid lines equal 40.1 kt/y of pure HCl, or 1,100 million equivalents [D]. We read them as tonnes of solution: 110 kt of pure HCl would exceed the roughly 77 kt the whole site made that year (pp.110-111) [D].
- Part of the acid dissolves brine-purification solids, mostly carbonate. That plant removes "circa 20÷30 kt/anno" (p.59, 2010 capacity) [S], which takes 400-600 million equivalents if it is all CaCO3 [D on A]. **500-700 million are left, 19-26 kt CO2/y.** Other small uses are not removed, so even this may be high.
- Spread over the distiller liquor, that is 1.8-3.7 g/L of Ca(OH)2 [D], the upper part of the 0.5-3 g/L assumed for the class. It is an inference from acid, not a titration.
- The process deliberately keeps an excess of hydroxide to recover ammonia. The outfall must stay at pH 5.5-9.5 [S, [study](https://va.mite.gov.it/File/Documento/679794)].
- **Obstacles.** The liquor is rich in calcium, so added CO2 may precipitate CaCO3; then uptake is 0.5 instead of 0.85 mol per equivalent, or 11-15 kt/y [D]. Solids to sea are already capped at 250,000 t/y (p.418) [S]. Part of the site's HCl is a by-product of chloromethanes; if it had to be neutralized with limestone instead, the gain falls to 0.41 ([waters](../../waters/README.md)). The operator is also cutting its alkaline drains.

**The class.** The distiller leaves "a small excess of lime" [S, [copy of the producers' reference document](https://www.readkong.com/page/ippc-bat-reference-document-large-volume-solid-inorganic-6828226), s.2.1.2.7]. We could open no published free-lime titration. At 10 m3/t, 24 kt/y from a 1 Mt/y plant needs 2.4 g/L, and 180 kt/y needs 18 g/L [D]. Lime that reaches the sea unneutralized already draws CO2 and earns nothing. Only the acid-destroyed part is additional.

## Other disposals that matter

- **Already CO2 or flue gas:** Gardanne (above). Red mud carbonation with flue gas is also practised [U]. Where this is the baseline, there is nothing to add.
- **Already seawater:** the QAL and Yarwun refineries neutralize residue with seawater; the base forms "chemically insoluble precipitates" and the discharge is about pH 7.8 [S, [Australian Aluminium Council](https://aluminium.org.au/wp-content/uploads/2020/11/201130-Sea-Water-Neutralisation.pdf)]. No acid is spared.
- **Carbonate is worth much less than hydroxide.** Sodium carbonate takes up 0.35 mol CO2 per equivalent against 0.85 for hydroxide, and bicarbonate releases a little ([carbonate note](../../waters/carbonate/README.md)).

## What the public records can and cannot show

- **US discharge monitoring (ECHO web service).** The annual record carries facility, parameter, load, flow and average pH [S, seen]. A nationwide query was refused as too large (1,026,836 rows, limit 115,000). The service ignored every spelling of a parameter filter we tried and returned the same 65,970 Louisiana rows, then twice answered with a throttling notice. We stopped. The tool's ordinary pollution search [leaves out alkalinity loads](https://echo.epa.gov/help/loading-tool/water-pollution-search/search-results-help-dmr); they need its Custom Search [S]. **No facility list was produced.**
- **Europe (E-PRTR).** The pollutant list has no alkalinity, hydroxide, pH or sulfate; chlorides are reported above 2,000 t/y [S, [Annex II](https://www.legislation.gov.uk/eur/2006/166/annex/II/2019-07-26?view=plain)].
- **Permit files can.** Italy's published permit lists acid use by plant, which is how Rosignano was found.
- **Australia and Canada** inventories were not checked.
- A compliant discharge at pH 6-9 holds little hydroxide. The base shows only as acid or CO2 bought, or as sulfate or chloride added, and discharge reports need not contain either.

## What a person would still have to obtain

1. The full Thomas et al. paper (ES&T Letters, [10.1021/acs.estlett.6c00081](https://doi.org/10.1021/acs.estlett.6c00081)): its wastewater volumes, strengths and any named plants.
2. The US annual discharge file (from the ECHO data-downloads page) or the Loading Tool's parameter search used by hand: total alkalinity (code 00410 [U]) and pH above 9, with flows.
3. For Gardanne: today's permit, the annual soda load, and CO2 purchases and their source.
4. For Rosignano: the yearly HCl tonnes dosed to the Fosso Bianco alone, a year of flow and titrated alkalinity upstream of the dose, and the source and alternative outlet of that acid. For other soda ash plants above about 0.6 Mt/y: whether they use acid at all.
5. From large cement and steel sites: a year of acid purchases used only for effluent neutralization. This is not public in anything we saw.

## Verdict

**Hold.** Not a kill: one plant's acid use is compatible with more than 24 kt/y. Not a pass: nothing approaches 180. **For Rosignano itself the $5 answer is no**, since even the 41 kt/y ceiling is below 61. On the waters note's assumed fixed costs, 19-26 kt/y costs about $12-64/t, and at least $17-69 with a registry fee; the ceiling gives $7-29, or at least $12-34 [D on A]. A pass elsewhere would leave about $5 on paper, only if dilution water already flows, nothing is pumped, the spared acid needs no limestone and a year of titration confirms the load.

## Independent check (31 Dec 2026, second AI session)

**Confirmed.** The script reproduced both CSV files. The unit conversions hold. Gardanne's flows, 4 and 7.7 g/L Na2O, 14,600 t acid and 7,000 t CO2 (BRGM), the CO2 choice and 2019 date (DREAL) and about 6,000 t/y (trade paper) were read again. So was the 11-32 Mt/y, in an index record of the abstract.

**Corrected.**

- "No plant found that uses acid" was wrong: Rosignano added.
- Gardanne's 283 million equivalents used maximum concentrations; the mean gives 218.
- The kraft row used the hydroxide factor for mostly carbonate base.
- Seawater neutralization moved from [U] to [S].

**Classes the first pass missed.** The largest two we could size are bauxite residue liquor (49 kt/y for 4 Mt/y of residue [A], at the waters note's 12.2 kg/t; no acid shown) and ethylene spent caustic (at most about 6 kt/y; flow and strength from search snippets [U]).

**US records.** One query was tried: 1,026,836 rows, refused. We stopped.

**Could not open.** The paper itself (its university repository did not answer), the EU reference document (service down until 4 January), Solvay's presentations and the spent-caustic abstract (403).

**Weakest points.** The split of Rosignano's acid between lime and sludge is inferred, from figures of different years. All data are 2017 or older, and no alkalinity was measured.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Rosignano.** A rebuild, then checked, gives 15,000-24,000 t CO2 a year at about $27-87 per net tonne ($19-79 with no registry fee), in place of 19-26 kt/y at $17-69 ($12-64) ([effluent rebuild](../../replication/effluent/README.md)). The site may be far smaller: the operator says the outfall is dosed with 33 % acid, and the 2017 table lists little at that strength, worth about 400 t a year.
- **The size that $5 needs.** About 281,000 t a year at one site on best values with Puro's fee, or 117,000 with no fee; on central values 701,000 and 424,000. These replace 180 and 61 kt/y. Consent to discharge un-neutralized water is also needed. No documented stream exceeds 50,000 t a year.
- **Verdict.** Hold stands, and so does "no" for Rosignano at $5. The bar for a pass is higher than this note says.
- (1 Jan 2027 session) **Expected cost at real sites.** Rosignano is expected to cost $497 per net tonne ($27 only at best with consent), for about 760 expected net t a year; no documented site passes $20 ([site note](../../effluent_sites/README.md)).
- (1 Jan 2027 session) A $20 expected cost needs about 374,000 net t a year at one works at the judged consent odds; the largest documented stream is worth 32,200 net t ([site note](../../effluent_sites/README.md)).
- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../../consent_e20/README.md)).
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../../consent_e20/README.md)).
