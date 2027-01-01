# Soda works on coasts: is there a large one that buys acid?

AI model results from desk work; nothing measured by us; nobody was contacted; no expert review. [Checked and corrected](#independent-check-1-jan-2027-second-ai-session) by a second AI session.

1 January 2027. **[S]** read in an opened page or document, **[N]** sibling note, **[D]** derived by [`soda_works_e20.py`](soda_works_e20.py), **[A]** assumed, **[U]** memory or search summary. "t CO2-eq" means one CO2 per equivalent of alkali destroyed. 2025 US dollars per net tonne.

## Findings

1. **One new coastal soda works doses acid: Nirma's Saurashtra Chemicals at Porbandar, India.** A 2021 oversight-committee report says the pH of the effluent, already diluted with seawater, "is controlled by adding Hydro chloric acid and CO2 gas (40%)" in the channel "as per requirement" [S, [report, section 6.2.2](https://www.greentribunal.gov.in/sites/default/files/news_updates/Oversight%20Committee%20Report%20in%20Appeal%20No.%2045-2020%20(page%20nos.%20324-419).pdf)]. Its consent also names "Acid Dosing for Neutralization of Waste Water". No tonnage, acid-to-gas split or acid origin is given.
2. **Only the acid share could count.** Alkali neutralized with CO2 gas becomes carbonate or bicarbonate and earns nothing. So every Porbandar tonnage below, which assumes acid does all the work, is an upper reading.
3. **No uncovered works is documented to destroy 63,000 t a year.** Porbandar's typical reading at 2020-21 output is 5,120 t. It reaches 67,800 t only if the full consented 540,000 t of ash is made, all distiller lime including undissolved solids is destroyed, and acid does all of it. Dissolved alkali alone is at most 41,900 t [D].
4. **216,000 t is not reached even on chemistry** by any uncovered works with a capacity found. The highest is Devnya, Bulgaria: 188,000 t (201,000 at a later, unopened capacity figure), or 116,000 t dissolved, with no acid documented [D].
5. **Porbandar's expected cost** is $2,480 per net tonne in the typical case and $205 at the ceiling (study rules). Neither is a site cost [D on A].
6. **The red team's lead narrows to one missing number,** Porbandar's acid tonnage, plus works nobody has read.

## What the study had already covered

| Note | Works | Found |
|---|---|---|
| [effluent_sites](../effluent_sites/README.md) | Rosignano (Italy); Lukavac (Bosnia); Torrelavega, Mithapur (named only); alumina and other sites | Rosignano buys HCl, 48,400 t CO2-eq at most; Lukavac uses no acid |
| [china_acid_e20](../china_acid_e20/README.md) | Lianyungang, Sanyou, Haihua, Qinghai works | two dose acid, no tonnage |
| [alkali_bound](../alkali_bound/README.md) | sector ceilings; Rheinberg (Germany) | no acid step at Rheinberg |

Two covered works exceed 216,000 t on chemistry with solids: Sanyou at 289,000 t, and Haihua at 377,000 t if all 3.0 Mt of its company capacity were ammonia-soda. Neither has a documented acid tonnage [N, D].

## The world list

[`works.csv`](works.csv) has 35 entries in 24 countries, operating, planned and closed, each cell tagged. **It is not complete or evenly checked.** Capacities found add to about 18 Mt a year, including one unbuilt works, against about 52 Mt of synthetic soda ash made worldwide [N]. Much of the gap is China, where many works use a process without distiller waste. The Qinghai works (inland) are covered in the China note but not listed; other Chinese ammonia-soda producers may be missing [U]. The European reference table (EU BREF) and the US Geological Survey table would not open.

New facts from opened documents:

| Works | Sea route and alkalinity | Acid |
|---|---|---|
| Porbandar | diluted 10-15 times with seawater; 1.3 km channel and diffuser; distiller outlet pH 10.58, solids 928 mg/L; final sample pH 6.81; norm 6.5-9.0 [S] | HCl and CO2 gas |
| Mithapur (Tata), 1.316 Mt/y consented since October 2023 [S, [affidavit](https://www.greentribunal.gov.in/sites/default/files/news_updates/Affidavit%20in%20Reply%20by%20R-2%20in%20OA%20No.228-2024%20(page%20nos.101-346).pdf)] | filtered, settled, diluted 8-10 times, 1.5 km open channel; one sample pH 7.86; limit 6.5-9.5 [S, [report](https://www.greentribunal.gov.in/sites/default/files/news_updates/Report%20by%20GPCB%20in%20OA%20No.228-2024%20(page%20nos.362-413).pdf)] | no acid described; cement-kiln exhaust gas carbonates soda ash effluent [S, [2016 report](https://environmentclearance.nic.in/writereaddata/Online/TOR/04_May_2016_172107557VLKD0QLPAnnexure-PreFeasibilityReport(PFR).pdf)]. It may make 64,800 t/y of 33 % HCl [S]: if all went to effluent, 25,800 t CO2-eq [D] |
| Mersin (Turkey), 1.3 Mt/y | settling lagoons, then sea [S, [lender review](https://disclosures.ifc.org/project-detail/ESRS/34669/soda-sanayii), 2013 visit] | none described |
| GHCL Bada (planned, 1.1 Mt/y) | "highly alkaline" effluent [S, [minutes](https://environmentclearance.nic.in/writereaddata/Form-1A/Minutes/1305202441773775ApprovedMinutesPariveshPortal1-30-4-2024.pdf)] | the company's hearing reply says it will be mixed with HCl; elsewhere seawater dilution; not built |
| Torrelavega (Spain), 600,000 t/y from 2024 | sea outfall; calcium chloride with minor calcium hydroxide [S, [ministry file](https://www.miteco.gob.es/content/dam/miteco/images/es/solicituddragadoemisariosolvay_tcm30-523713.pdf)] | not found |
| Bernburg, Staßfurt (Germany, inland) | settling basins, then river [S, [UBA 2001](https://www.umweltbundesamt.de/system/files/medien/publikation/long/3233.pdf)] | not found |

Other coastal alkaline outfalls: no new one with a published alkalinity was read, so there is no second table.

## Alkali by works

Distiller waste holds 7, 20 or 80 kg CaO of alkalinity per tonne of soda ash (low, typical, high with undissolved lime) [S, [Indian manual](https://environmentclearance.nic.in/writereaddata/Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf), Table 3-4, before treatment]. That is 0.011, 0.031 or 0.126 t CO2-eq per tonne [D]. All rows: [`alkali.csv`](alkali.csv).

- **Dissolved against solid:** the same table gives 9-30 kg of dissolved hydroxide per tonne, or 0.023-0.078 t CO2-eq. The 80 kg reading adds solids that may settle and never react; Porbandar removes settled solids from its channel for construction and land filling [S].
- **Baseline, every row:** alkali that already reaches the sea earns nothing, and no works publishes how much does. Neither does alkali carbonated with flue or kiln CO2.
- **Chemistry against evidence:** at 80 kg, several coastal works pass 63,000 t. That is a ceiling on alkali made, not on alkali destroyed by acid.
- **What a change of practice could add:** only alkali destroyed by bought acid. Where none is documented there is nothing to claim.
- **Porbandar's own sample points low.** On one day the distiller outlet held 928 mg/L of solids at pH 10.58. At the consented 11,955 m³ a day of process water, all solids counted as lime would be 4,800 t CO2-eq, and dissolved alkali 73-3,700 t depending on the temperature of the pH reading [D on S, A]. The manual expects 11-70 g/L of solids, so the sample may have been diluted already. It is an indication, not a load.
- A by-product acid that had to be neutralized elsewhere would also cut the gain.

## Expected cost (all paper cases)

Study rules: the [consent note's](../consent_e20/README.md) model, consent 2 % full, 10 % partial, 88 % none, failed projects included, 200,000 draws. The last column is a side case, not an expected cost: the [red team's](../redteam_e20/README.md) most favorable sharing row.

| Porbandar case (all alkali destroyed by HCl) | t CO2-eq/y | Expected USD/net t | Net t/y | Draws at or below $20 / $50 / $100 | Side case: undocumented sharing, lowest site costs |
|---|---:|---:|---:|---|---:|
| output 163,000 t, typical | 5,120 | 2,480 | 107 | 0 / 0 / 0 % | 244 |
| output 163,000 t, high | 20,500 | 631 | 428 | 0 / 0 / 0.06 % | 61 |
| consented 540,000 t, typical | 17,000 | 758 | 355 | 0 / 0 / 0.01 % | 74 |
| consented 540,000 t, highest dissolved, no solids | 41,900 | 319 | 877 | 0 / 0.01 / 1 % | 30 |
| consented 540,000 t, high (ceiling) | 67,800 | 205 | 1,420 | 0 / 0.5 / 1.9 % | 18.6, a ceiling on a ceiling; not a pass |

**The $18.6 is not a pass: it is a ceiling on a ceiling, with no documented acid tonnage behind it.** It stacks full consented output, every kilogram of solid lime destroyed, no CO2 gas share, an unlimited pool of works this size (four are documented to dose acid, none at this tonnage), a rule change for the whole class, monitoring paid by the public, no registry or permit cost, and the lowest judged site costs. It agrees with the red team's 63,000 t, which is the size that gives exactly $20 under those same rules. Without the solids it is $30.

89 % of draws remove nothing. The consent odds rest on European, American and Australian precedents; none was checked for India. Rows: [`results.csv`](results.csv), [`ledger.csv`](ledger.csv).

Rosignano (about $605) remains the lowest expected cost at a site with a documented acid tonnage [N].

## Rule

- **Under the study's rules:** $20 needs about 1.06 million t of destroyed alkali a year at one works [N]. No listed works with a capacity comes near it, so soda works are closed as a $20 route on this evidence.
- **Under the red team's undocumented sharing rules:** 216,000 t is above the chemistry of every uncovered works with a capacity. 63,000 t also needs the lowest site costs, and no works is documented to destroy it.
- **Largest destroyed alkali with a tonnage:** still Rosignano, 48,400 t.
- **Open as a question of fact:** Porbandar's acid tonnage, and acid use at works not read (Sutrapada, Devnya, Torrelavega, Tokuyama; Mithapur and Mersin describe none).

**For the summary page.** No soda works found is documented to destroy more than 48,400 t of alkali a year with bought acid, against about 1.06 million t needed for an expected $20, so this route is closed under the study's rules. One new works, Porbandar in India, doses hydrochloric acid and CO2 gas in unpublished amounts; a typical reading is 5,120 t a year and about $2,480 per net tonne.

**Index line.** Soda works worldwide (35 listed, incomplete): one new acid user, Porbandar, tonnage unknown; paper cases $205-2,480; supply at $20: none.

**What would settle it:** Porbandar's annual environment statement or pollution-board consent, for HCl tonnes. As a scale, 5,120 t CO2-eq is about 4,200 t of pure HCl and 63,000 t is about 52,000 t [D].

**1 January 2027, later:** a [sub-note on Porbandar's acid](porbandar/README.md) searched further and found no tonnage; the bounds above stand and the question stays open.

## Changes after a first result

After the first run, Porbandar's output was corrected from 172,000 to 163,000 t and its consented capacity from 600,000 to 540,000 t (dense ash is made from light ash and was counted twice); Bada from 1.6 to 1.1 Mt. Results moved from $2,350 / 599 / 684 / 186 to $2,480 / 631 / 758 / 205, and the ceiling from 75,300 to 67,800 t. Reason: double counting; conclusions unchanged.

Reproduce: `python3 -B soda_works_e20.py` (about 5 s; imports the consent and red-team scripts). Sources and failures: [`sources.csv`](sources.csv).

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** Two runs gave identical files before and after the edits. The Porbandar report was reopened: dosing sentence, pH values, consented output (45,020 t a month), 2020-21 output (13,582 t a month of light ash) and sea route match. By hand: 162,980 x 20 x 2 x 44.01 / 56.08 / 1000 = 5,116 t (5,120 to three figures), and 540,240 x 80 on the same basis = 67,834 t. The red team's cost terms give $18.6 at 67,800 t and $20 at 63,000 t. Spot checks against opened pages: Mithapur, Bada, Kuranga, Torrelavega, the three German works, Mersin, Lukavac, Devnya.

**Changed.**

| Item | Before | After | Why |
|---|---|---|---|
| $18.6 | a plain table cell | labelled not a pass here, in `results.csv` and in the ceiling ledger row | no tonnage; needs many works of this size |
| Dissolved-only ceiling | absent | 41,900 t; $319, or $30 in the side case | solids may never react |
| Porbandar sample | quoted only | turned into a load: under about 8,500 t | points to the low reading |
| CO2 gas share | "does part of the work" | stated to earn nothing | study rule |
| Mithapur capacity | 1,091,000 t | 1,316,000 t | amended consent |
| Mersin; Devnya; Lukavac capacity | [U]; [U]; blank | 1.3 Mt [S]; 1.5 Mt [S]; 420,000 t [S] | pages opened |
| Works with no acid found | "nothing to stop" | "0 documented", not proof of no acid | absence of evidence |
| Covered works above 216,000 t on chemistry | not mentioned | Sanyou 289,000 t, Haihua 377,000 t | the maximum covered uncovered works only |

The ledger has no row at $18.6, and none was added, because it is not an expected cost.

**Could not confirm.** Porbandar's acid tonnage, the acid-to-gas split, or whether the acid is bought; where the CO2 gas comes from; whether the sampled stream was undiluted; the capacities and disposal routes still tagged [U]; how many works are missing. Company and committee statements are not measurements, and the consent odds remain judgment.
