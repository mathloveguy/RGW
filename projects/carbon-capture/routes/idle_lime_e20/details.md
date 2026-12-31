# Details for the idle waste lime note

Moved out of [README.md](README.md) on 1 January 2027 to shorten it. Same tags and caveats: AI desk work, nothing measured, no expert review.

## Where reactive lime is thrown away

Full list: [`flows.csv`](flows.csv).

| Waste | Amount | Free lime | Fate |
|---|---|---|---|
| Carbide lime, China | 31-40 Mt dry a year [N] | about 75-90 % fresh | cement, desulfurizer; unused share unknown (about 0 to over 20 Mt) |
| Lime kiln dust, US | 1.8-3.6 Mt a year [S] | 5-26 % fresh, 0 % in heaps | mostly dumped |
| Soda-ash waste, sugar lime, softening sludge | large | **already mostly carbonate** [N] | ponds, farm lime |

No figure was found for off-grade quicklime, tannery lime, magnesium works, filling stations or ladle slag.

## Named sites

All 68, with source, year and which search found them: [`sites.csv`](sites.csv).

| Place | Stock | Last described | Why it does or does not count |
|---|---|---|---|
| Qingzhen, China | 3.1 Mt | 2018 | fix reportedly accepted [U]; may be cleared, capped or used |
| Jinlu, Sichuan, China | 1.2 million m3 | 2025 | covered after inspections; owner must use it |
| Two landfills, Wuhai, China | 3.0 Mt | 2023 | probably under 3.2 Mt of later waste; never cored |
| Gamsenried, Switzerland | 1.5 million m3 | 2026 | contaminated; clean-up required |
| Oswiecim, Poland | not found | 2025 | permit lets the lime be dug out, but for clinker and fertiliser |
| Brückl, Austria | 0.36 Mt | 2011 | solvents; lime was to go to cement; later sealed [U] |
| Buffalo, US | about 113,000 t wet | 2017 | state order to remove it; sold as farm lime |
| Montague, US | about 1 million yd3 in 1983 [U] | 2026 | corrective action; earlier reuse [U] |
| Xundian and Qiqihar, China | 0.68 Mt [U]; 0.20 Mt | 2024; 2020 | feed cement works |
| Volgograd, Russia | about 4 Mt [S, second search] | 2024 | toxic mixed sludge; cap planned |
| Sterlitamak, Russia | 60 Mt of liquid | 2023 | 8.9 % hydroxide, 50 % carbonate [S] |


## How the cost model was built

**How it was built.** The uptake law and unit costs restate [reconcile_lime](../replication/reconcile_lime/README.md); ten of its published figures are reproduced within 1 %. Most spreads come from [expected](../expected/README.md). New here:

- a finite stock that runs out;
- road haul (Wuhai 1-20 km, Qingzhen 1-40 km) and an owner's price of $0-10 a wet tonne [A];
- fixed staff, sampling and verification of $0.12-0.45 million a year, which dominates small heaps [N, A];
- $50,000-250,000 of cores, legal work and trials, spent in every draw [A];
- chances that the lime is available, may be spread unlined, and is not mostly carbonate. All together these are 0.5 % for Qingzhen and Jinlu, 0.4 % for Wuhai, 0.3 % for Gamsenried and 1 % for Buffalo [A].

These chances are judgments and drive the expected figures, but not the permission-held table.

**Climate inputs.** No measured weather series is used. The moist share of the year is a range: humid 0.35-0.90 and dry 0.12-0.35, from [expected](../expected/README.md) [N, A]. Wuhai is dry from the [carbide_sites](../evidence/carbide_sites/README.md) note (161 mm rain, 3,025 mm evaporation, read there in a city plan). Buffalo, Qingzhen, Jinlu and the typical heap are assumed humid. Gamsenried is assumed dry, the second search's independent choice; as humid it would cost $736. Two weather series were fetched by mistake and deleted (see `sources.csv`); no figure rests on them.

## Three searches compared

| | Both first and second | First only | Second only | Subtotal | Third only | Total |
|---|---:|---:|---:|---:|---:|---:|
| All candidates | 10 | 23 | 17 | 50 | 18 | 68 |
| Carbide-lime type | 8 | 17 | 9 | 34 | not compared | - |

Two of the second list's 29 entries are flows or national totals, not sites; they are in `flows.csv`.

The third search was told to skip sites already listed, so it cannot enter the overlap arithmetic. Four of its 18 entries are flows, and four are piles of 2,000 t or less.

**Rough indication only, first two searches:** capture-recapture arithmetic gives about 86 findable candidates, so **about 36 may still be missed** (sampling error alone: roughly 5 to 70; about 17, on the same arithmetic, of the carbide-lime type). These are candidates of any kind, not usable stocks. The lists were not random samples, and both models used similar tools and some shared notes. That usually makes such an estimate too low.

The third search then added 14 deposits, which shows that documented candidates were indeed still being missed. None was usable.

**Still thinly covered by all three:** Chinese provincial inspection lists and impact files (the most promising next step), Africa, Latin America, the Middle East, Southeast Asia, and Japanese and Korean company reports.

**Conflicts settled**

- **Gamsenried:** both volumes stand for different things. 3 million m3 is the regulator's total of *contaminated material*; 1.5 million m3 is the owner's figure for deposited sludge. The model uses 1.5. Counting all 3 as lime gives $741.
- **Montague:** "idle" (second) against "reused" (first). The page both opened shows lime removed from a lake in 2025 and says nothing on reuse or on the pile's size or present state, so "reused" is not supported and the verdict is now "not found". The 1 million yd3 dates from 1983 and stays [U]; not priced.
- **Harpur Hill:** the 2014 geological survey report supports pH 12.5 lime waste of uncertain ownership. Neither source gives a measured tonnage or assay, so it stays unpriced.
- **Temirtau:** 196,000 t [S] is waste from the carbide plant alone; over 2 Mt [U] is the whole clean-up. Neither is clean lime.

## Third search of regions not covered (1 Jan 2027)

By the other model; its rows are tagged "third search" in `sites.csv`. It added 18 candidates in 7 countries. **None is shown idle and reactive.** Africa, Latin America, the Middle East and Southeast Asia gave nothing named with an amount. The decisive pages were re-opened here:

- **Jinlu, Sichuan** [S]: about 1.2 million m3 on 115,000 m2, described as mainly calcium hydroxide, with no assay. To satisfy central inspections the company put a **temporary cover** on it under a site plan and promised **resource use by the end of 2024**. So it is stored, not idle. The [July 2025 page](https://www.cciac.org.cn/html/article/2025-7/28548.html) repeats the [December 2023](https://news.cnpowder.com.cn/74327.html) sentence almost word for word, deadline included, so it is weak evidence that the full amount was still there in 2025. The first plant phase takes 100,000 t a year; the full project announced in 2023 is 400,000 t a year, against about 600,000 t (wet) of new slag (corrected by the second model). The July 2025 page also says slag is sold for wastewater treatment and building materials, and a [2023 company page](https://jinlu-resin.com/cooperation/202308/281.html) says the old yard was landscaped and demand for the slag exceeds supply. Priced with a 5 % chance of release. The order itself was not read.
- **Qingzhen:** a copy of the [January 2019 notice](https://www.waizi.org.cn/doc/58795.html) releases 11 Guizhou points, not this one [S]. A later release is reported only in search text [U]. I found no confirmation. My chance that the slag is open and free drops from 10 to 5 %.
- **Wuhai:** the bulletins confirm that the Guanning landfill took 1.98 Mt of waste in 2023 and 1.20 Mt in 2024 [S]. That the old slag lies beneath it is inferred. Chance of reaching it: 10 to 4 %.
- **All three:** the chance of unlined spreading drops from 25 to 15 %, because these inspections asked for covers and fixes.
- **Others:** the largest new store, 11 Mt of soda sludge at Lysychansk, Ukraine, is probably carbonate and in a war zone. Formosa's 1.6 Mt in Taiwan is a lime-gypsum mix the owner plans to use.

**Effect:** Qingzhen $276 to $352, Wuhai $328 to $444, Jinlu enters at $405, and Gamsenried leaves the best three. Expected tonnes fall by more than half. The rule does not change.

## One fact per site that would change the answer

- **Qingzhen:** a site visit or city record showing what the fix planned for late 2018 did and how much slag remains, uncovered and unpromised, with cores over 60 % hydroxide.
- **Jinlu:** a record of what is left, and whether the owner's duty to use it could be waived.
- **Wuhai:** cores showing unmixed slag with over 60 % hydroxide, and written consent to dig it up and spread it without a liner.
- **Gamsenried:** a mapped pre-1941 zone free of mercury and organics that the canton would release.
- **Oswiecim:** dry tonnes of separately stored lime.
- **Any other heap:** proof that no buyer or clean-up order exists, then a good outdoor box test.

None of these facts alone brings the cost below $100.

## What could not be searched

- Refused or unanswered: Michigan and New Jersey files, a Polish paper on Oswiecim, German clean-up pages, the Valais canton page, an Indian court text and several Chinese files ([`sources.csv`](sources.csv)).
- **Not priced:** dust and caustic runoff damage, and the final home of the carbonated residue.

## Independent check (1 Jan 2027, second AI session)

The session that made `second/`. Desk check by another AI model, not expert review.

**Reproduced.** Two runs in place gave byte-identical CSVs, the same as those on file; the README's figures match them. The restatement was tested only on its helper functions, so the check also ran `run_one`, the priced model itself, on a very large steady heap: central $80.8 / $85.3 humid and $122 / $121 arid, against the note's $79 / $82 and $117 / $116 (2-5 %, from how capital is annualized). Expected cost is expected lifetime cost over expected lifetime net tonnes. Natural carbonation is subtracted, carbonate already formed enters through the hydroxide share and the gate, and use elsewhere through the 85 % idle chance.

**Re-opened.**
- **Qingzhen** [S]: the ministry page (3 yards, about 3.1 Mt, 300 m from a tributary) holds. New: in [July 2018](http://news.sina.com.cn/c/2018-07-30/doc-ihhacrcc6408541.shtml) the yards were not yet fixed, with completion planned for August-December 2018. In [March 2009](https://c.chuandong.com/3427/news_25283.html) over 3 Mt **dry** was already piled and a 1 Mt-a-year cement project was started to use it. A [forum post](https://bbs.co188.com/thread-10492340-1-1.html) says the plant stopped in 2013 and its land became a park; it does not mention the yards. What the fix did, any cover or liner, and present tonnage: not found. Humid climate is assumed.
- **Wuhai** [S]: the [2023 notice](http://sthjj.wuhai.gov.cn/sthjj/1115793/1115732/1115737/1115778/1551930/index.html) holds: 2.9994 Mt to two solid-waste landfills. The same notice says new slag (0.52 Mt) went wholly to cement clinker and 0.72 Mt of the old pile to a cement line, so this material has a user. Its totals disagree (about 2.1 Mt piled, 4.18 Mt removed). Its "covered and closed" refers to the old yard. Liner and cover at the two landfills: not found; a permitted landfill probably has both, and then the slag must be dug out first, with consent.

**Merge.** All 29 second-list entries are carried or placed in `flows.csv`, with their dates; none dropped that should rank. Gamsenried's 1.5 million m3 of sludge is the right figure: the federal page's 3 million m3 is all contaminated material, and its "mostly calcium hydroxide" is a separate statement about the deposited waste (corrected after the source audit; the second list's ceiling is now 0.22-0.57 Mt). Harpur Hill: agreed. Montague: corrected. Added: Yinglite's 2024 flow.

**Own chances** (judgment, labeled variant rows in `results.csv` and `ledger.csv`):

| | Stock there, free, reachable | May be spread unlined | Not mostly carbonate | Stays unused otherwise | All |
|---|---:|---:|---:|---:|---:|
| Qingzhen | 4 % (was 10) | 8 % (25) | 80 % | 75 % (85) | 0.19 % |
| Wuhai | 5 % (10) | 10 % (25) | 75 % (80) | 70 % (85) | 0.26 % |
| Gamsenried | 2 % (5) | 3 % (10) | 85 % (80) | 85 % | 0.04 % |

Outdoor uptake: median 0.8 of the law, about 30 % chance of reaching it (was 1.0 and 50 %). Expected cost: **$614, $682, $4,750**; with permissions held $318, $421, $569. Qingzhen and Wuhai stay close together; none is near $100.

**Still not priced:** removing a landfill cover, dust and caustic runoff, the residue's final home.

**Update (1 Jan 2027, after the third search).** Two more runs gave byte-identical CSVs and the README's figures matched them. Re-opened: the two Jinlu pages and the company page, both Wuhai bulletins (Guanning 1.98 Mt in 2023, 1.20 Mt in 2024) and the January 2019 notice; all hold. That the old Wuhai slag lies under the newer waste remains an inference. Jinlu is weaker than first written: the old yard is landscaped, slag is sold and demand is said to exceed supply. New chances (stock free; spread allowed; not mostly carbonate; unused otherwise): Qingzhen 3, 8, 80, 75 % (all 0.14 %); Jinlu 2, 8, 80, 35 % (0.045 %); Wuhai 3, 8, 75, 70 % (0.13 %). Expected **$707, $1,990, $1,010**; with permissions held $318, $699, $421. Agenda chance on these: about 0.2 %. These replace the variant rows computed earlier on 1 January, which were **$614 Qingzhen, $682 Wuhai, $4,750 Gamsenried** (permissions held $318, $421, $569; chances 0.19, 0.26, 0.04 %).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Gamsenried after the source audit.** The 3 million m3 is all contaminated material, not calcium hydroxide, so the higher-volume variant kept in view in the check above is not supported; the second search's ceiling is halved ([erratum](../idle_lime_e20/second/README.md)).
