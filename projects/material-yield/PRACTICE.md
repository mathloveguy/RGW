# What do real shops do with their offcuts?

**The few sources found point to racks of 10 places or more and to wood size thresholds below 500 mm. They do not settle shelf life.** No source we opened reports how old remnants are when they are reused or thrown away. That is the parameter our savings depend on most.

24 December 2026. AI check of public sources, without independent review.

| Material | Rack size `M` | Shelf life `E` | Retention size `W_min` | Kerf | How firm |
|---|---|---|---|---|---|
| Float glass | 10 or more in total. Can fall to 4–12 per grade on a shared rack | Coated glass: supplier limits from 24 hours or one day to 6 months, and no limit for some products. Under a 90 or 180 day limit, `E ≥ 10` only for grades needed about weekly or more | No shop floor found | Zero | Supplier limits are published. Rack slots are vendor specifications. Weak on actual use |
| Wood panels | Total not reported. One shop used 14 offcuts in one job | Not found | About 150–400 mm on the short side | 3–7 mm, typically 4.8 | One shop, one trade-magazine example and two software guides |
| Sheet steel | About 1,500 and 3,000 pieces in two shops | Not found | Not found | Positive for thermal cutting, width not verified | An anonymous post and a trade site |
| Steel bars and tubes | Not found | Not found | 1,000 mm, or the shortest current item | No verified value | Two industrial papers |

## Turning days into orders

In our simulations an order is one panel of a matching grade. A limit in days therefore gives a different `E` for each grade. This is our arithmetic, rounded down:

| Age limit | One matching panel a day | One a week | One a month |
|---|---:|---:|---:|
| 1 day | 1 | 0 | 0 |
| 14 days | 14 | 2 | 0 |
| 90 days | 90 | 12 | 3 |
| 180 days | 180 | 25 | 6 |

Under a 90 or 180 day limit, a grade needed daily or weekly would have `E ≥ 10` and a rarer one less. No source gives order frequency by grade. A patent for a glass offcut rack says a special pane [may not be needed again for weeks or months](https://patents.google.com/patent/US7217077B2/en), which is the rare case.

One rule could move all coated glass to the low end. Guardian allows [24 hours after processing starts](https://www.guardianglass.com/content/dam/guardianindustriesholdings/technical-center/ame/architectural/sunguard/processing-guidelines/sunguard_climaguard_ame_processing%20guidelines_en_0623.pdf#page=12), and its diagram lists cutting as a starting step. The guide does not say whether a stored remnant counts. Vendors offer remnant racks that track the age of coated glass. That shows the feature is sold, not how shops use it.

## Reported values

All rows below were opened. "Vendor" means a claim about equipment or a customer, not an independent observation. The [data file](practice.csv) also holds five values seen only in search results, which we do not rely on.

| Parameter | Reported value | Setting | Source | Modeled regime |
|---|---|---|---|---|
| `E` | 90 days once opened or if untaped, 180 days sealed | Guardian SunGuard HP group | [Guide, §2.4, PDF p. 11](https://www.guardianglass.com/content/dam/guardianindustriesholdings/technical-center/ame/architectural/sunguard/processing-guidelines/sunguard_climaguard_ame_processing%20guidelines_en_0623.pdf#page=11) | `E ≥ 10` if needed about every 9 days |
| `E` | 14 days once a taped pack is opened and resealed (3 months unopened or untaped) | Guardian SunGuard SN T | Same page | `E = 2` at one a week |
| `E` | No limit, open or not | Guardian SunGuard HD Colours, HD Plus T, Solar, Solar Plus | Same page | Age does not bind |
| `E` | 24 hours, or 48 with protective film | Guardian, after processing starts | Same guide, §2.5, PDF p. 12 | `E = 0–1` unless used daily |
| `E` | 90 days unprotected, 180 closed | AGC magnetron coatings | [Guide, pp. 3 and 7](https://www.agc-yourglass.com/sites/default/files/agc_docs/Processing%20Guide%20-%20Magnetron%20Coatings%20-%20EN%20June%202019.pdf) | As above |
| `E` | Cut sizes: 4 weeks after delivery, and one day once the pack is opened | AGC, supplier-delivered cut panes, not shop offcuts | [Same guide, p. 3; §3.2, p. 7](https://www.agc-yourglass.com/sites/default/files/agc_docs/Processing%20Guide%20-%20Magnetron%20Coatings%20-%20EN%20June%202019.pdf#page=3) | `E = 0–1` once opened unless used daily |
| `E` | 180 days annealed, 90 temperable. LoĒ-i89 and LoĒ-x89 last like plain float | Cardinal LoE | [Bulletin CG05, p. 1](https://www.cardinalcorp.com/wp-content/uploads/2023/11/CG05_11-2023.pdf) | As above |
| `E`, eviction | 6 months, use the oldest first. ClimaGuard IS has no defined limit | Guardian Residential | [User's guide, PDF p. 5](https://www.guardianglass.com/content/dam/guardianindustriesholdings/collateral/usca/technical_climaguard_us_users-guide-0520.pdf#page=5) | FIFO is the supplier's advice |
| `M` | 72 slots as standard, 24 per rack, up to 3 lites each | Billco glass rack, vendor | [Specification, p. 1](https://billco-mfg.com/wp-content/uploads/2021/03/Billco_H_Remnant.pdf) | `M ≥ 10` in total |
| `M` | Custom number of compartments, up to 3 panes each | Hegla laminated-glass rack, vendor | [Product page](https://www.hegla.com/en/products/remnant-handling-with-the-remaster/lsg-remaster/) | Set by the buyer |
| Remnant flow | 20–30 a day from about ten optimizations of six glass types | Gethke Glas, before continuous re-optimization, vendor | [GTI 4/2018, p. 28](https://glassonline.com/Flip/GTI/2018/GTI_2018_04/files/basic-html/page30.html) | Fills a small rack within hours |
| `M` | About 1,500 remnants, 70 t | One laser-cutting shop, 2006 | [Anonymous forum post](https://www.macuser.de/threads/resteverwaltung-in-der-metallindustrie.218245/) | `M` far above 10 |
| `M` | About 3,000 sheets including remnants. A second shop planned 60 places | Two steel shops | [Schneidforum cases 2 and 1](https://www.schneidforum.de/schneidwissen/intralogistik/) | `M` above 10 |
| `W_min` | 16 × 48 in (406 × 1,219 mm) | One cabinet shop | [WoodWeb reply](https://woodweb.com/knowledge_base/Profitable_Uses_For_Scraps__803493.html) | Between the 100 and 500 mm floors |
| `W_min` | Below 150 mm is waste. Below 300 mm is kept only if 2,000 mm long | Joinery example | [BM, 7 May 2022, caption](https://www.bm-online.de/wissen/technik/ordnung-braucht-system/) | Between the 100 and 500 mm floors |
| `W_min` | 9,999 × 9,999 mm, so nothing is kept until the shop sets a size | Cut Rite panel software default | [Help page, Notes](https://www.magi-cut.co.uk/files/html/V12webhelp/optoff.htm) | `M = 0` if left alone |
| Minimum length | 1,000 mm, from 6 or 12 m bars | Steel profile maker | [Tanir et al., §4, p. 5](https://arxiv.org/pdf/1606.01419) | One-dimensional, no direct match |
| Minimum length | Shortest item in the current orders | Neiva/Embraer aircraft tubes | [Abuabara and Morabito, §6](https://www.scielo.br/j/gp/a/9hZ354NYvRYfQhxLNMyCfHH/?lang=pt) | One-dimensional, no direct match |
| Handling limit | Two workers can store 36 × 48 in. At 36 × 72 in hand handling is considered too dangerous | Flat glass, patent background | [US 7,217,077](https://patents.google.com/patent/US7217077B2/en) | Wide strips need machine handling |
| Kerf | 4.8 mm typical for wood. May be set to zero for glass or metal | Cut Rite | [Help page](https://www.magi-cut.co.uk/files/html/V12webhelp/optkerf.htm) | Positive for wood, zero for glass |
| Kerf | 3–7 mm | Microvellum panel software | [Settings reference](https://intercom.help/microvellum-knowledge-base/en/articles/14858797-microvellum-saw-optimization-settings-reference) | Positive |
| Kerf | A right-angle cut may lose 5 mm, an oblique cut 8 mm (the paper's example) | Plastic profiles in joineries | [Garraffa et al., §5.1](https://lirias.kuleuven.be/retrieve/289399) | Positive, varies by angle |
| Edge trim | May be thinner than the blade, such as 3 mm with a 4.8 mm blade | Cut Rite "grazing cut" | [Help page](https://www.magi-cut.co.uk/files/html/V12webhelp/optrip.htm) | Overhang allowed |
| Use rule | A stored remnant should be at least 65% used for panels, 90% for bars | 1aOpt recommended settings | [Settings page](http://1aopt.eu/Grundwerte/Reste-Serienteile/) | Not modeled |
| Waste and cut spacing | Waste at least 20 × 20 mm. Consecutive first cuts, and consecutive second cuts, at least 100 mm apart except around waste | Saint-Gobain challenge | [Problem description, pp. 8–9](https://roadef.org/challenge/2018/files/Challenge_ROADEF_EURO_SG_Description.pdf#page=8) | Already in our glass model |

## What this does to our results

- **R6 and R-KERF, savings that need zero kerf.** Scored glass is inside this regime. Sawn wood is outside it, so an offcut plan that needs an exact fit should not be expected to work on a panel saw. Some software lets metal cutters enter zero, but that is a setting, not a measured cut width.
- **R-SAW, gains at exact blade widths.** Probably outside practice for panel saws. The result needs a full blade width at every waste edge, while Cut Rite supports thinner trims on board and strip edges. Its results at isolated widths also need a precision that no source reported.
- **R14, shelf life.** Undecided. Frequently used coated grades can reach the range where we modeled 47–79% conversion or more. A grade needed monthly has `E` of about 3 under a 90-day limit, between the modeled 9–14% and 19–33%. AGC's one-day limit for opened cut sizes would give `E = 0` at one a week, if a shop applied it to offcuts. The guide does not say that it does. For clear float we found no limit, so age alone may not bind.
- **Rack policies at `M = 1–4`.** Total racks are larger than this in every source that gives a count. The large single-slot penalty for age-based eviction is therefore outside typical total capacity. It can still matter per grade. Six grades sharing 24 single slots get four each, and 72 slots give twelve. Suppliers advise using the oldest coated glass first, so the comparison between FIFO and size-based eviction remains relevant there.
- **`W_min = 500 mm`.** The two wood rules sit below 500 mm. Our glass model lost only 0.4% of savings between 100 and 500 mm, so the exact choice in that range matters little if wood behaves similarly, which we have not tested. For glass, the wide strips behind R9 are 3,210 mm long. They exceed the hand-handling size above, so storing them whole presumes a crane or a machine-fed rack. The patent says large offcuts are currently cut smaller to handle them.

**An alternative to storage.** At 20–30 remnants a day, 72 single slots would fill in 2.4–3.6 days if nothing were reused, and 216 lites in 7–11 days. This combines two unrelated sources. Gethke's response was to pool 100–130 optimized files at the cutting table. Its manager reports [hardly any remnants left and about 3% less waste](https://www.glass-international.com/news/german-manufacturer-uses-lisec-software-tool). That is a vendor customer story, but it suggests testing against continuous re-optimization, not only against cutting each order alone.

We ran no new simulation. The published sizes and rack counts fall between points already computed, and the missing input is order frequency by grade.

## What is still not known

We found no real-shop number for any of these:

- age of remnants when reused or discarded
- share of remnants never reused
- matching orders per week by grade
- breakage or damage per retrieval
- handling cost per retrieval relative to a new plate
- a minimum glass remnant size used by a plant
- the eviction rule shops actually follow

**Searches that gave nothing useful.** English and German queries on remnant age, dwell time, scrapped share, breakage rate and retrieval cost returned vendor blogs without data. Hegla, HOMAG and LiSEC pages gave no default minimum size. The 2025 review of usable leftovers on HAL, Tomat and Gradišar (2017) and Vitro TD-119 could not be opened. Those are the first places to look with library access.

## Limits

This is a convenience sample of about twenty sources, mostly suppliers and single shops. Supplier limits say what is allowed, not what shops do. The two steel counts and the wood rules may not be typical. The Hegla page was read through a text extractor. Nothing here measures material saved or emissions avoided.

## Independent check, 24 December 2026

A second AI session compared rows with their sources. This is an AI check, not expert review. No material saving was measured. No emissions effect was studied.

**Compared.** The Guardian (both guides), AGC and Cardinal shelf-life text; Billco; Hegla; Gethke (both articles); both steel counts; the WoodWeb and BM statements; the Cut Rite offcut, kerf and trim defaults; Microvellum; 1aOpt; the patent; Tanir; Abuabara and Morabito; Garraffa; the challenge rules. Several pages were fetched again. Others were read from the copies the first session downloaded the same day.

**Corrected above.**

- The AGC limit for cut sizes (4 weeks, one day once opened) was missing. It is the stated limit closest to an offcut.
- The Guardian products with no shelf-life limit and the ClimaGuard IS exception were missing. The range "2 weeks to 6 months" was wrong.
- Two sentences went beyond the sources: which regime common coated grades fall in, and what vendor racks show about shop practice.
- The first-and-second-cut rule, the steel bar length and the wording of the plastic-profile kerf example were corrected.

**Read with care.** Rack sizes and the age-tracking features are vendor statements. Cut Rite, Microvellum and 1aOpt values are software defaults or guidance, not observed practice. The BM sizes are an example in a trade-magazine caption. The 1,000 mm and shortest-item rules are for metal bars and tubes and should not be carried to glass or panels. The shortest-item value was set in the authors' model, and they say the company uses it.

**Not checked.** The five rows marked as search results only. Page numbers for every row. Whether any supplier limit applies to offcuts cut in a processor's own shop. The simulation figures quoted from other notes.

[Back to the project](README.md)
