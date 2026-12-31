#!/usr/bin/env python3
"""Prices the checks that could move an expected cost toward USD 20 per net tonne.

Stdlib only, deterministic, no network. Reads no other note: figures are copied into the inputs
block with their source note. Writes split.csv, tests.csv, reopen.csv and figures.csv here.
Tags: [N] sibling note, [D] derived here, [A] assumed. Chances taken from notes are judgments.
No ledger: this prices tests, not routes.
Updated 1 Jan 2027 after hub_e20, forest_design, alkali_bound and slurry_e20: several desk checks are now done (DONE below)
and are left out of the ranking. The second session's check covers the version before this update.
Checked and corrected 1 Jan 2027 by a second AI session. Tag [C] = conditional figure that the checker computed
with the sibling note's own model (a separate scratch calculation kept outside the repository, 60,000 draws).
Tonnages called "net-equivalent" are sibling note expected's size: net t before carbonate, acid and consent losses;
one-to-one alkali is 1.5 times larger.
Updated again 1 Jan 2027 after consent_e20 (settled weights 2/10/88), china_acid_e20, standing_e20 and idle_lime_e20.
Second check of that update, 1 Jan 2027: figures tagged [C2] were computed by the checker with the sibling notes' own models
(a separate scratch calculation kept outside the repository; 100,000-200,000 draws).
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ inputs
NA = None
# route, class, documented site, expected now, 10th percentile of draws, expected if the named unknown is settled,
# best on paper, what is settled, chance of it, basis of that chance, source
SPLIT = [
 ("Fermentation CO2, Red Trail", "A (plant CO2, not air)", "yes", 78.6, 71.7, NA, 36,
  "running costs now partly read; not recomputed", "", "", "hub_e20 options.csv 1a; best = its floor at Red Trail's size"),
 ("Fermentation CO2, Nebraska plants on a pipeline", "A (plant CO2, not air)", "yes; tonnage not reported", 68.2, 58.4, NA, 37.5,
  "pipeline tariff read; storage fee still assumed; not recomputed", "", "", "hub_e20 options.csv 1e; best = before any fee, totals.csv"),
 ("Fermentation CO2, Marquis, very large plant", "A (plant CO2, not air)", "permit stayed; unbuilt", 47.2, 37.4, 40.7, 35.7,
  "permit extended past six years", "75%", "25% not extended, judged [N]", "hub_e20 options.csv 3 and 7b, totals.csv"),
 ("Fermentation CO2 into Kansas disposal water", "A (plant CO2, not air)", "wells yes; project no", 118, 96, 118, 36,
  "permission granted (counting built projects only)", "60%", "note's 40% refusal, judged [N]", "sweep_e20"),
 ("Wastewater, Rosignano: any lasting consent", "A", "works yes; load inferred", 605, 4790, 476, 27,
  "lasting consent, clean or with costly conditions", "12%", "2% full + 10% partial, judged [N]", "consent_e20 expected.csv, thresholds.csv"),
 ("Wastewater, Rosignano: full consent", "A", "works yes; load inferred", 605, 4790, 176, 27,
  "unconditional consent", "2%", "judged [N]", "consent_e20 README"),
 ("Wastewater, 200,000 t/y, settled weights", "A", "no such works", 55.7, NA, NA, 6.3,
  "consent-held figures not recomputed at the settled weights", "", "", "consent_e20 thresholds.csv; best from expected"),
 ("Wastewater, 200,000 t/y: full consent, no acid leakage", "A", "no such works", 55.7, NA, 18.6, 6.3,
  "unconditional consent and spared acid never needs limestone", "1.7%", "0.02 x 0.85, judged [D on N]", "expected doubled.csv; consent-held, so weights do not enter"),
 ("Waste-lime heap, Qingzhen 2018 listing", "A", "listed 2018; state unknown", 352, "no removal", 240, 17.2,
  "every permission held (lime may still be gone)", "0.5%", "judged [N]; checker's chances give 707 expected", "idle_lime_e20 results.csv"),
 ("Capture machine, first large hydroxide plant", "A", "plant designs; no site priced", 916, 578, NA, NA,
  "not priced by the note", "", "", "machines_e20 results.csv"),
 ("Capture machine, mature hydroxide plant (paper)", "A", "no", 289, 247, NA, NA,
  "not priced by the note", "", "", "machines_e20 results.csv"),
 ("Organic slurry, Kansas caverns", "not proven", "yes (operating)", 840, 346, 422, 97,
  "storage accepted as class A before spending, test free", "50%", "judged [N]", "slurry_e20 results.csv; class-first table"),
 ("Organic slurry, paper 1 Mt/y", "not proven", "no", 333, 162, 183, 39,
  "storage accepted as class A before building, test free", "55%", "judged [N]", "slurry_e20 README class-first table"),
 ("Thin waste lime, humid", "A", "no", 109, 90.9, 91.8, 12.7,
  "unlined spreading allowed and lime truly unused", "21%", "judged [N]", "expected what_if.csv"),
 ("Thin waste lime, dry", "A", "stock partly; field no", 162, 139, 134, 17.5,
  "unlined spreading allowed and lime truly unused", "21%", "judged [N]", "expected what_if.csv"),
 ("Lime slurry pools, humid", "A", "no", 154, 145, 124, 13,
  "outdoor tanks pass (uptake in best 45%)", "45%", "judged [N]", "expected conditional.csv"),
 ("Recirculated leachate", "A", "no", 280, 88.9, 149, 13,
  "water stays strong and uptake is additional", "13%", "judged [N]", "expected what_if.csv"),
 ("Old lime heaps tilled", "A", "no", 331, 135, 248, 21.5,
  "heap proves fresh and unsold", "75%", "judged [N]; the tests note has 20% for a stricter mark", "expected conditional.csv"),
 ("Waste-lime film machine", "A", "no", 244, 133, 208, 19.6,
  "lagoon and sheets both work", "6%", "judged [N]", "expected conditional.csv"),
 ("Farm microbes", "not shown", "no", 1030, 310, 67, 17,
  "a silicate-sourced gain of 1.43 t/ha/y is certain, expected prices", "4%", "P(gain>=1.2) 9% x silicate 40%, planned prior [D on N]",
  "microbial/fieldcheck"),
 ("Forest slash piles buried", "B", "partly", 85.2, 44.8, 35.6, 11,
  "would have burned, best-fifth storage, cheapest-fifth handling", "3%", "judged [N]", "expected what_if.csv"),
 ("Ocean iron", "B", "no; research only", 140, 28.8, 19.7, 16,
  "blooms sink, and export in its best fifth", "6%", "judged [N]; a legal ban is not modelled", "expected what_if.csv"),
 ("Buried wood", "B", "no", 157, 81.1, NA, 25,
  "not priced by the note", "", "", "expected results.csv"),
 ("Field-kiln biochar", "B", "no", 150, 90.6, NA, 20,
  "not priced by the note", "", "", "expected results.csv"),
 ("Forest regrowth, Acre pasture (settled inputs)", "C", "rent and regrowth documented; no programme", 76.5, 48.4, 53.2, 4.98,
  "no refusal or collapse, and yearly loss in its best tenth", "8%", "0.81 x 0.10 [D]", "standing_e20 family.csv (measured survival; range 54-107); P10 and settled [C2]; best from reconcile_forest"),
 ("Forest regrowth, all Acre, best design", "C", "price and area documented; no site", 58.4, 38, NA, 32.5,
  "paid re-clearing rate unmeasured; 42-82 by assumed effect", "", "", "standing_e20 results.csv; best = no clearing on paid land"),
 ("Forest regrowth, Jurua, best design", "C", "price documented, area derived", 44.9, 27.7, NA, 24.2,
  "paid re-clearing rate unmeasured; 31-63 by assumed effect", "", "", "standing_e20 results.csv; best = no clearing on paid land"),
 ("Forest regrowth, Para pasture", "C", "rent and regrowth documented; no programme", 117, 73.0, 81.4, 9.9,
  "no refusal or collapse, and yearly loss in its best tenth", "8%", "0.81 x 0.10 [D]", "standing_e20 family.csv (measured survival); P10 and settled [C2]; best from reconcile_forest"),
 ("Forest regrowth, cheapest modeled land", "C", "no (paper case)", 29.4, 18.1, 20.3, 2.29,
  "no refusal or collapse, and yearly loss in its best tenth", "8%", "0.81 x 0.10 [D]", "standing_e20 family.csv (measured survival); P10 and settled [C2]; best from reconcile_forest"),
]

# Tests. cost = cash plus person time at USD 75/h, floor USD 1,000 [A].
# p20: chance the result leaves an expected cost <= 20, class A, at a documented site.
# pdec: chance the result changes what the owner does. Both are judgments [A] unless said.
T_KEYS = ("id kind test finds_out route unknown cost_usd duration cost_basis pass_mark stop_mark p_pass p_pass_basis "
          "after_pass after_fail owner_if_pass owner_if_fail p20 pdec why_p20").split()
TESTS = [
 ("D1", "desk", "Gevo annual report and quarterlies for Red Trail", "running costs and the value of the storage assets",
  "Fermentation CO2, Red Trail", "labour, upkeep, insurance, tax line (assumed)", 1000, "1 day", "about 1 hour [N]; floor [A]",
  "filed costs put Red Trail at USD 65 or less", "filed costs put it at 75 or more", "0.2", "[A] filings may not split out capture costs",
  "about 65 [D on A]", "75 to about 90 if the line is double [D on A]",
  "take plant CO2 near 65 as the durable target, if plant CO2 counts", "keep 75", 0.0, 0.2,
  "capital alone is 23 [N]"),
 ("D2", "desk", "Green Plains filings for the pipeline fee", "transport and storage fee per tonne",
  "Fermentation CO2, pipeline", "fee (not public)", 1000, "1 day", "about 1 hour [N]; floor [A]",
  "fee USD 15 or less", "fee USD 30 or more", "0.15", "[A] the fee has not been public",
  "about 53-56 at a fee of 12-15; 40 only at zero [D on N]", "about 73-89 at a fee of 30-45 [D on N]",
  "pipeline plants become the cheapest evidenced durable route", "no change", 0.0, 0.15,
  "even a zero fee leaves 40 [N]"),
 ('D3', 'desk', 'Bulk discharge registers for larger alkaline streams (web-page part done)', 'whether one works destroys far more alkali with bought acid than any found', 'Wastewater', 'stream size at a real works', 5000, '2 months', 'remaining screen [N tests]', 'one works at 342,000 t CO2-eq/y or more (expected 50)', 'none above 48,400 one-to-one', '0.01', '[A] sector arithmetic puts realistic readings below this [N alkali_bound]', 'about 50 or less; 20 needs 1,060,000 t CO2-eq/y', '605 at Rosignano, unchanged', 'a lead near 50 for a re-based target', 'close wastewater', 0.001, 0.01, "1.06 Mt CO2-eq/y is above every sector's chemical ceiling; an unexamined sector is the only room [A]"),
 ("D4", "desk", "Filed costs per delivered tonne of real forest-regeneration programmes", "all-in cost including land, staff and failures",
  "Forest regrowth (class C)", "loss, delivery, land payment", 2000, "1 week", "about 3 days [A]",
  "two or more programmes with all-in cost (land, losses, failures) of USD 30 or less", "none, or those items left out", "0.15", "[A] real figures of 11-32 are already known but mostly leave out items [N]",
  "class C near 20-30", "documented land stays 53-96 [N]",
  "adopt short-lived storage as a labelled second target", "drop the class C re-base", 0.0, 0.25,
  "class C cannot pass the durable target"),
 ('D5', "owner's time", 'A person opens refused files: Torrelavega statements, Aughinish annual reports, Rosignano acid split', 'acid load and where it goes', 'Wastewater', 'alkali load', 1000, '1-2 days', 'about 2 hours [A]', 'documented load of 152,000 t CO2-eq/y or more', 'load at or below present estimate', '0.02', '[A]', 'about 100 (paper case)', 'unchanged', 'as D3', 'no change', 0.0, 0.01, 'Rosignano is 176 even with full consent; 20 needs 1.06 Mt/y'),
 ("D6", "desk", "Idle-lime paper trail (city bulletins, plant lists, images)", "whether an idle lime stock and flat field exist",
  "Thin lime; pools", "site", 9000, "1.5 months", "remaining budget [N tests]",
  "0.8 Mt/y and 2,000 ha idle, humid", "none above 0.4 Mt/y and 500 ha", "0.05", "[N] L1 judged 0.05 after pool rebuild",
  "92 humid at best-resolved unknowns [N]", "109-162, no site",
  "a site to test, still far above 20", "set lime aside", 0.0, 0.02, "92 even with permission and idle lime [N]"),
 ("W1", "paid, needs contact", "Blind re-assay of archived soil from field UG, if any exists", "whether the biggest field gain is real",
  "Farm microbes", "measurement error", 3000, "2 months", "[A] about 20 samples; archive not known to exist",
  "UG gain reproduced", "gain vanishes", "0.3", "[A] balances do not support it [N]",
  "1030, little changed: one field cannot prove it", "toward 6400 (skeptical prior) [N]",
  "consider the split-field trial", "drop microbes", 0.0, 0.03, "cannot prove an effect [N]"),
 ('C1', "contact: owner's decision", 'Regulator inquiry: may an alkaline discharge be left unneutralized?', 'whether consent is possible', 'Wastewater', 'consent', 1000, 'weeks to months', "one letter [A]; the note's titration-plus-ask stage is USD 0.1-0.4M [N]", 'not a plain no', 'plain no', '0.34', '[D on N] 12% lasting consent plus a quarter of the 88% refusals not yet plain; was 0.4 at the earlier odds', 'Rosignano about 580: two in three such answers still end in refusal [C2]; 476 needs lasting consent itself', 'wastewater closed', 'worth it only with a works near 342,000 t/y or more', 'close wastewater', 0.0, 0.03, 'Rosignano is 176 even with full consent [N]'),
 ('P1', 'paid', 'A year of flow and titration at Rosignano', 'true alkali load and acid to the outfall', 'Wastewater', 'load', 150000, '14 months', '[N tests E2]', 'load 152,000 t CO2-eq/y or more', 'at or below 48,400, the most its documented acid allows', '0.02', '[A] largest documented figure is below that [N]', 'about 100 (paper case)', 'about 605', 'continue to application', 'stop', 0.0, 0.05, 'note: chance of 20 or less is nil [N]'),
 ("P2", "paid", "Split-field blinded microbe trial", "yearly silicate-sourced gain to about 0.36 t/ha",
  "Farm microbes", "whether the effect is real", 770000, "2 seasons", "[N fieldcheck next_test.csv]",
  "silicate-sourced gain 1.2 t/ha/y or more", "no silicate-sourced calcium plus magnesium gain", "0.04", "[D on N] P(gain>=1.2) 9% x silicate 40%, taken as independent",
  "about 67 at 1.43 t; 17 only at best prices [N]", "closed",
  "a new lead well above 20", "close microbes", 0.0, 0.04, "about 0% at expected prices [N]"),
 ("P3", "paid", "Outdoor lime boxes and slurry tanks", "uptake in real weather",
  "Thin lime; pools", "uptake rate", 35000, "8 months", "[N tests L3]",
  "uptake in best 45%", "below 40 t/ha/y", "0.45", "[N] judged",
  "lime 80-115; pools 124-266 [N]", "no lower",
  "keep lime as a lead if a site exists", "set lime aside", 0.0, 0.05, "best pass leaves about 80 [N]"),
 ("P4", "paid", "Core one old lime heap", "how much has already carbonated",
  "Old lime heaps", "freshness", 24000, "4 months", "[N tests L2]",
  "heap fresh and unsold", "mostly carbonated", "0.75", "[N] expected; the tests note has 0.2 for a stricter mark",
  "248 [N]", "no lower",
  "nothing: still far above 20", "set heaps aside", 0.0, 0.01, "pass leaves 248 [N]"),
 ("P5", "paid", "Recirculated leachate column", "whether water stays lime-saturated",
  "Recirculated leachate", "water strength, additionality", 15000, "3 months", "[N tests H1]",
  "20 mmol/L throughout", "below 10", "0.15", "[N] 0.15 in expected, 0.4 for column only",
  "175 [N]", "no lower",
  "nothing: far above 20", "set leachate aside", 0.0, 0.01, "pass leaves 175 [N]"),
 ("P6", "paid", "Contactor sheets and lime lagoon jars", "whether two film-machine steps work",
  "Film machine", "unbuilt steps", 35000, "4 months", "[N tests C2]",
  "both work", "either fails", "0.06", "[N] 6% in expected, 10% in tests",
  "208 [N]", "no lower",
  "nothing: far above 20", "set machine aside", 0.0, 0.01, "pass leaves 208 [N]"),
 ('P7', 'paid', 'Engineering quote for gas compression and a standard skid at one ethanol works', 'whether design changes cut fermentation cost', 'Fermentation CO2', 'capital and power of a new design', 50000, '3 months', '[A]', 'quote supports about 35 or less', 'quote near present capital', '0.05', '[A] hub_e20 design options from a public cost curve: 36 at best, one very large unbuilt site [N]', 'about 30-37 [N]', 'about 75', 'take plant CO2 near 35 as the durable target', 'keep 75', 0.0, 0.02, 'hub_e20: chance of 20 rounds to zero in every design'),
 ("P8", "paid; only if class B is accepted", "Field-kiln or burial measurement", "soot, methane or first-year decay",
  "Biochar; buried wood; slash", "decay and emissions over 100 years", 30000, "12 months or more", "[A]",
  "class B route at 50 or less", "no lower than now", "0.05", "[A] a short test cannot show 100 years",
  "slash about 36, biochar about 90 [N]", "85-157 [N]",
  "a class B lead", "none", 0.0, 0.02, "class B; favorable slash is 35.6 [N]"),
 ("R1", "review: needs contact", "Expert review of the whole study", "errors, missed routes, wrong inputs",
  "all", "our own mistakes", 2000, "2-4 weeks", "[A] two experts, half a day each",
  "finds an error that changes a headline figure or the ranking", "no material error", "0.5", "[A] tonight's second-model checks each found large corrections [N]",
  "direction unknown", "figures stand, with more weight",
  "fix, then decide", "decide on present figures", 0.005, 0.3, "[A] a missed error or route could open one"),
 ("D7", "desk", "Impact reports and permits for acid use at Keqiao and Chinese soda works", "whether any works buys acid for a large alkaline stream",
  "Wastewater", "acid use", 1000, "1-2 days", "AI reading; floor [A]",
  "documented acid for 289,000 t CO2-eq/y or more at one works", "no such acid use, or not published", "0.03", "[A] realistic readings are below this [N alkali_bound]",
  "about 50 at best", "unchanged",
  "a lead near 50", "close wastewater", 0.0, 0.03, "1,060,000 needed at consent odds; above every ceiling"),
 ("D8", "desk", "Published satellite studies: how much paid natural regrowth still stands after 10-20 years", "the yearly loss on paid land",
  "Forest regrowth (class C)", "loss rate", 2000, "1 week", "AI reading; [A] 3 days",
  "a measured standing share for paid regrowth in the western Amazon or similar", "none published", "0.1", "[A] no opened source measures it [N forest_design]",
  "Jurua 37 if loss is 1.5% a year; 62 if 3.7% [N]", "unchanged",
  "a firmer class C figure", "keep class C as unmeasured", 0.0, 0.1, "class C cannot pass the durable target"),
 ("C2", "contact: owner's decision", "Ask one large ethanol-storage operator for audited running costs", "running costs, insurance, closure and registry actually paid",
  "Fermentation CO2", "running costs (partly assumed)", 1000, "weeks", "one letter [A]",
  "costs that put the site at 60 or less", "no answer, or 70 or more", "0.05", "[A] operators have little reason to disclose; 67-85 range [N hub_e20]",
  "about 60 [A]", "70-79 [N]",
  "a lower re-based durable figure", "keep 70-79", 0.0, 0.05, "capital alone is above 20 [N]"),
 ("D9", "download: owner's approval", "Open the Rosignano permit-review archive on the Italian ministry portal (zip)",
  "what the 15 December 2026 review reopens: pH condition, acid use", "Wastewater", "consent odds and acid load", 1000, "1 day",
  "AI reading; floor [A]", "the review reopens the pH condition or publishes the acid split", "neither", 0.1,
  "[A] content unread [N consent_e20]", "Rosignano about 500 if a reopened pH condition moves the odds to the note's high end (5/20/75); 476 or 176 needs consent itself", "605",
  "consider a comment or a question to the regulator (the portal's comment deadline appears to be 14 January 2027)", "leave Rosignano at 605", 0.0, 0.03,
  "176 even with full consent [N]"),
 ("D10", "download: owner's approval", "Satellite record of paid regrowth parcels beside matched unpaid ones",
  "yearly re-clearing on paid land", "Forest regrowth (class C)", "loss rate", 3000, "2-4 weeks",
  "[A] AI processing; parcel boundaries also needed", "enough old paid parcels for a 10-year standing share",
  "boundaries or parcels not found", 0.1, "[A] standing_e20", "Acre 58 narrows (now 42-82); floor 33", "58, range 42-82",
  "a firmer class C figure", "keep class C as unmeasured", 0.0, 0.02, "class C; 33 even with no clearing [N]"),
 ("C3", "contact: owner's decision", "Ask a city agency or visit: what is left of the Qingzhen carbide slag",
  "whether the one listed heap is still there, fresh and free", "Waste lime", "site state", 2000, "weeks",
  "[A] one letter or a local visit", "slag still there, fresh and unpromised", "cleared, capped or used", 0.04,
  "[N idle_lime_e20]; checker 0.03", "with permission 240; with a box trial 123; whole lime action about 0.6% for 120-200, one-off", "352-707, paper case",
  "consider outdoor boxes", "drop the heap", 0.0, 0.01, "no case below 100 [N]"),
]

# Done since the plan was written (1 Jan 2027): id -> what was found, and what is left
DONE = {
 "D1": "DONE (hub_e20, checked). ADM's cost report to the US energy department, rebuilt: about 75 (67-85). With read running costs Red Trail 79, Blue Flint 77, all plants 70; no documented supply at 60 or less. Best design 47 at one very large unbuilt site, 36 with every saving; chance of 20 rounds to zero. Left: audited running costs of one large site; insurance, closure and registry still assumed (see C2)",
 "D2": "DONE (hub_e20, checked). No fee published for the pipeline; a read Texas tariff of 12.72 per t, transport only; Nebraska plants 67-68. Left: the actual fee including storage",
 "D6": "DONE (idle_lime_e20, checked; blind second search). Three searches, 68 candidates in 21 countries; no documented idle, reactive stock; nothing at or below 100. Qingzhen (3.1 Mt, listed 2018) calculates to 352-707 one-off; next Jinlu (Sichuan) and Wuhai. Left: its present state (see C3)",
 "D7": "DONE (china_acid_e20, checked). No Chinese works reaches the 100 size: largest acid ceiling 73,700 t CO2-eq/y against 152,000 needed; that buyer appears to use its acid as a treatment reagent. Chance of a works at the 50 size 0.03 to about 0.002. No download or contact proposed",
 "D8": "DONE as a desk check (standing_e20, checked). Unpaid Amazon regrowth: 43%, 20%, 10-20% standing at 10, 20, about 30 years; no measurement of paid regrowth. Best design on documented Acre land 58 (42-82), Jurua 45 (31-63), no clearing 33. Left: satellite check of paid parcels (see D10)",
 "D4": "DONE (forest_design; its second-session check is now in the note). Real programmes all-in were 45-83 with carbon standing at year 30; with measured survival 52-100 if someone keeps paying, about 77-92 if payment stops (standing_e20 family.csv, carry column). Best design on documented land was 48, on priced land with derived area 37, now 58 and 45 (see D8); 20 not reached",
}

# Other figures quoted in the README: key, value, source
FIGURES = [
 ("test_target_usd_per_net_t", 20, "CONVENTIONS_E20"),
 ("max_documented_stream_one_to_one_t_per_yr", 48400, "effluent_sites derived.csv; the 'about 50,000'"),
 ("max_documented_stream_net_equivalent_t_per_yr", 32200, "effluent_sites derived.csv; the basis of the paper works"),
 ("paper_works_that_passes_at_present_odds_t_per_yr", 600000, "[C] 20.0 at 600,000; net-equivalent; same as effluent_sites' 374,000 net t/y after losses"),
 ("paper_works_that_passes_net_after_losses_t_per_yr", 374000, "effluent_sites thresholds.csv"),
 ("paper_works_that_passes_with_clean_consent_t_per_yr", 200000, "[C] 19.9; same as effluent_sites' 123,000 net t/y"),
 ("paper_works_200k_clean_consent_expected", 19.9, "[C], 15% acid leakage kept"),
 ("paper_works_600k_expected", 20.0, "[C]"),
 ("rosignano_after_not_a_plain_no_earlier_odds", 480, "[C] consent then 7.5% clean, 42.5% with conditions, 50% refused"),
 ("paper_works_200k_after_not_a_plain_no", 47.4, "[C]"),
 ("soda_ash_output_needed_for_600k_low_Mt", 7.3, "[D] 600,000 / (4.3 Mt / 52 Mt), effluent_sites world ceiling, high reading"),
 ("soda_ash_output_needed_for_600k_typical_Mt", 28, "[D] 600,000 / (1.1 Mt / 52 Mt), typical reading"),
 ("soda_ash_output_needed_for_200k_low_Mt", 2.4, "[D] as above, high reading"),
 ("alumina_output_needed_for_600k_low_Mt", 50, "[D] 600,000 / (1.8 Mt / 150 Mt), all residue liquor lost to sea"),
 ("rosignano_soda_ash_output_Mt", 0.684, "effluent_sites"),
 ("world_soda_ash_synthetic_Mt", 52, "effluent_sites"),
 ("world_alumina_Mt", 150, "effluent_sites"),
 ("red_trail_expected_in_biogenic_e20", 77.0, "biogenic_e20 expected.csv, corrected 1 Jan 2027"),
 ("share_of_red_trail_draws_le_65", 0.036, "[C] biogenic_e20; 0.032 in the rebuild"),
 ("share_of_pipeline_fee_draws_le_15", 0.048, "[C] 12-20-35 range; 0.0025 in the rebuild's 14-27-45 [D]"),
 ("rosignano_every_input_best_and_all_soda_unit_acid", 20.5, "effluent_sites derived.csv"),
 ("fermentation_all_design_changes_low", 24.1, "biogenic_e20 levers.csv"),
 ("fermentation_all_design_changes_high", 31.0, "biogenic_e20 levers.csv"),
 ("supply_at_75_low_Mt", 0.66, "biogenic_e20 supply.csv"),
 ("supply_at_75_high_Mt", 0.8, "replication/fermentation"),
 ("in_place_left_at_1Mt_central_monitoring", 10.4, "sweep_e20 envelope.csv"),
 ("in_place_left_at_1Mt_expected_monitoring", 6.6, "sweep_e20 envelope.csv"),
 ("co2_per_t_solid_moved_central_kg", 126, "sweep_e20"),
 ("co2_per_t_solid_moved_expected_monitoring_kg", 199, "[D] 126 x 10.4 / 6.6"),
 ("slurry_co2_kg_per_m3_needed", 335, "sweep_e20 passing_routes.csv, nothing charged for solids"),
 ("humbo_with_land_and_labour_low", 11.7, "replication/reconcile_forest settled.csv; before losses and leakage"),
 ("humbo_with_land_and_labour_high", 18.3, "replication/reconcile_forest settled.csv; before losses and leakage"),
 ("paper_works_700k_expected", 17.8, "expected what_if.csv eff700"),
 ("paper_works_200k_expected", 48.4, "expected results.csv eff200"),
 ("rosignano_best_case", 27, "effluent_sites"),
 ("red_trail_capital_alone_at_7.5pct", 23.3, "replication/fermentation"),
 ("pipeline_fee_zero_expected", 40.3, "biogenic_e20 levers.csv"),
 ("compress_inject_floor_1Mt", 30.7, "expected results.csv inj1"),
 ("monitoring_registry_in_place_1Mt", 9.76, "expected results.csv inp1"),
 ("monitoring_registry_in_place_0.1Mt", 18.5, "expected results.csv inp01"),
 ("cheapest_delivered_or_offered_durable_price_classB", 87.48, "claims_e20, biochar asking price"),
 ("lowest_plausible_fermentation_2035_low", 30, "biogenic_e20 and replication/fermentation"),
 ("lowest_plausible_fermentation_2035_high", 37, "replication/fermentation"),
 ("rebase_durable_low", 50, "coordinator brief: re-based durable target"),
 ("rebase_durable_high", 80, "coordinator brief: re-based durable target"),
 ("paper_forest_share_of_draws_le20", 0.299, "replication/reconcile_forest settled.csv"),
 ("forest_documented_acre_expected", 76.5, "standing_e20 family.csv; 63.0 before measured survival"),
 ("forest_documented_acre_range_low", 54, "standing_e20 family.csv, ratio 0.13"),
 ("forest_documented_acre_range_high", 107, "standing_e20 family.csv, ratio 0.47"),
 ("forest_programmes_year30_if_paid_low", 52, "standing_e20 family.csv; later payment not priced"),
 ("forest_programmes_year30_if_paid_high", 100, "standing_e20 family.csv; later payment not priced"),
 ("forest_programmes_year30_payment_stops_low", 77, "standing_e20 family.csv"),
 ("forest_programmes_year30_payment_stops_high", 92, "standing_e20 family.csv"),
 ("forest_jurua_no_clearing", 24.2, "standing_e20 results.csv"),
 ("rosignano_after_not_a_plain_no_settled", 578, "[C2] odds then 35% lasting consent"),
 ("rosignano_at_high_consent_odds", 500, "consent_e20 thresholds.csv"),
 ("china_documented_acid_purchase_low_co2eq", 56600, "china_acid_e20; a treatment reagent, none shown releasable"),
 ("keqiao_all_acid_one_works_co2eq", 129000, "china_acid_e20"),
 ("forest_documented_para_expected", 117, "standing_e20 family.csv; 96.2 before measured survival"),
 ("forest_real_programmes_low", 11, "replication/reconcile_forest"),
 ("forest_real_programmes_high", 31, "replication/reconcile_forest; partial costs"),
 ("forest_programmes_all_in_low", 45, "forest_design; year-30 basis; before measured survival"),
 ("forest_programmes_all_in_high", 83, "forest_design; year-30 basis; before measured survival"),
 ("forest_best_design_documented_acre", 58.4, "standing_e20 results.csv"),
 ("forest_best_design_jurua_area_derived", 44.9, "standing_e20 results.csv"),
 ("adm_rebuilt_expected", 75.0, "hub_e20 options.csv 1c"),
 ("adm_rebuilt_p10", 66.5, "hub_e20"),
 ("adm_rebuilt_p90", 85.3, "hub_e20"),
 ("redtrail_expected_hub", 78.6, "hub_e20 1a"),
 ("blueflint_expected_hub", 76.8, "hub_e20 1b"),
 ("all_plants_expected_hub", 69.7, "hub_e20 totals.csv"),
 ("no_documented_supply_at_or_below", 60, "hub_e20 supply.csv"),
 ("pipeline_tariff_transport_only", 12.72, "hub_e20; Texas tariff"),
 ("best_design_expected", 47.2, "hub_e20 3, Marquis, unbuilt"),
 ("best_design_every_saving", 35.7, "hub_e20 7b"),
 ("alkali_needed_for_20_co2eq", 1060000, "consent_e20 thresholds.csv"),
 ("alkali_needed_for_20_net_equivalent", 705000, "[D] 1,060,000 x 0.665"),
 ("alkali_needed_for_20_consent_held_co2eq", 299000, "alkali_bound"),
 ("alkali_needed_for_20_consent_held_net_equivalent", 199000, "alkali_bound"),
 ("alkali_needed_for_50_co2eq", 342000, "consent_e20 thresholds.csv"),
 ("alkali_needed_for_100_co2eq", 152000, "consent_e20 thresholds.csv"),
 ("forest_acre_range_low", 42, "standing_e20 README"),
 ("forest_acre_range_high", 82, "standing_e20 README"),
 ("forest_jurua_range_low", 31, "standing_e20 README"),
 ("forest_jurua_range_high", 63, "standing_e20 README"),
 ("forest_acre_no_clearing", 32.5, "standing_e20 results.csv"),
 ("rosignano_expected_settled", 605, "consent_e20 expected.csv"),
 ("rosignano_range_low", 500, "consent_e20"),
 ("rosignano_range_high", 1130, "consent_e20"),
 ("rosignano_any_lasting_consent", 476, "consent_e20 thresholds.csv, sites that proceed"),
 ("largest_china_acid_ceiling_co2eq", 73700, "china_acid_e20"),
 ("china_chance_of_works_at_50_size", 0.002, "china_acid_e20, [A]; was 0.03"),
 ("idle_lime_candidates", 68, "idle_lime_e20"),
 ("idle_lime_countries", 21, "idle_lime_e20"),
 ("qingzhen_listed_Mt", 3.1, "idle_lime_e20"),
 ("qingzhen_expected", 352, "idle_lime_e20"),
 ("qingzhen_with_every_permission", 240, "idle_lime_e20"),
 ("qingzhen_with_box_trial_not_e20", 123, "idle_lime_e20"),
 ("paper_works_100k_expected_settled", 101, "consent_e20 thresholds.csv; the about-100 paper case"),
 ("jinlu_expected", 405, "idle_lime_e20 results.csv"),
 ("wuhai_expected", 444, "idle_lime_e20 results.csv"),
 ("lime_action_chance", 0.006, "idle_lime_e20 README, [A]"),
 ("lime_action_usd_low", 120, "idle_lime_e20 README"),
 ("lime_action_usd_high", 200, "idle_lime_e20 README"),
 ("qingzhen_expected_checker_chances", 707, "idle_lime_e20 results.csv variant"),
 ("ceiling_alumina_co2eq", 576000, "alkali_bound"),
 ("ceiling_soda_ash_co2eq", 377000, "alkali_bound"),
 ("ceiling_textile_cluster_co2eq", 317000, "alkali_bound"),
 ("alkali_needed_for_20_lowest_site_costs_one_works", 337000, "alkali_bound, settled lowest site costs"),
 ("slurry_expected_paper", 333, "slurry_e20"),
 ("fermentation_floor_1Mt_every_input_best", 17.9, "hub_e20"),
 ("slurry_expected_la_today", 1120, "slurry_e20"),
 ("slurry_haul_injection_limit_per_wet_t_expected_20", 1.3, "slurry_e20"),
 ("rebase_short_low", 20, "coordinator brief: re-based short-lived target"),
 ("rebase_short_high", 30, "coordinator brief: re-based short-lived target"),
 ("max_chance_of_20_pass_per_test", 0.01, "tests.csv, [A] plan author; checker 0.003"),
 ("forest_western_amazonas_expected_area_not_found", 36.5, "replication/reconcile_forest settled.csv"),
 ("person_hour_usd", 75, "[A], as USD 600/day in tests"),
 ("test_cost_floor_usd", 1000, "[A]"),
 ("adversarial_searches_done", 4, "study README and sweep_e20"),
]

# Second opinion, 1 Jan 2027 (checker's own judgment [A] unless said). id: does the cited note give the author's chance?,
# checker's chance of the pass mark, of an expected 20 (class A, documented site), of changing the owner's decision, one-line reason,
# access group, what that means, why the check cannot leave 20 by itself.
# Groups: 1 a further AI session, no contact, spending or download approval; 2 needs the owner (approve a download, or open a page that
# refuses machines); 3 needs contact or money.
CHECK = {
 "D1": ("no, author's", .03, 0, .04, "only 3-4% of either model's draws are at 65 or less, and two Red Trail annual reports already read show no such cost",
        1, "SEC-hosted Gevo filings, not recorded as tried; the company's own copy refused the machine", "capital alone is 23.3; every design change together 24.1"),
 "D2": ("no, author's", .01, 0, .015, "a fee of 15 or less is 5% of one note's range and 0.3% of the other's, and the 2025 annual report was already read in part without finding it",
        1, "SEC-hosted filings; the 2025 annual report already opens", "a zero fee leaves 40.3"),
 "D3": ("no, author's", .003, .0002, .005, "only alumina's chemical ceiling passes 342,000, on no realistic reading, and the Chinese check cut its own chance at this size to 0.002; nothing examined reaches 1,060,000",
        2, "public web pages done; bulk discharge registers are data downloads", "20 needs 1,060,000 t CO2-eq/y, or 299,000 with full consent in hand"),
 "D4": ("no, author's", .07, 0, .10, "every opened programme omits land, losses or failures; two complete ones are unlikely",
        1, "public evaluation reports; one cost appendix refused the machine", "class C; its chance of a class C pass at 20 is about 0.02"),
 "D5": ("no, author's", .003, 0, .005, "the mark is three times the best-documented stream and nothing suggests the unopened works are larger",
        2, "a person opens and saves the refused files", "Rosignano's best case is 27, Aughinish's 40"),
 "D6": ("yes, tests after_reconciliation.csv L1", .05, 0, .02, "agree; three searches found no documented idle stock",
        2, "reading bulletins is group 1; images are a download or about 2,000 dollars", "92 humid with permission and idle lime"),
 "W1": ("no, author's", .08, 0, .03, "the soil may not exist, and the balances fit this gain poorly",
        3, "contact and a laboratory", "even a perfect trial has about 0% chance of 20 at expected prices"),
 "C1": ("yes, derived: 12% + a quarter of 88%", .34, 0, .02, "agree with the note's odds, but a bare letter without a year of titration would settle less",
        3, "contact", "Rosignano's best case is 27; 176 expected even with full consent"),
 "P1": ("no, author's", .001, 0, .02, "all the acid in the works' soda-unit table is worth 48,400, a third of the mark",
        3, "money and the owner's works", "best case 20.5 even with all that acid"),
 "P2": ("yes, derived: 9% x 40%", .04, 0, .04, "agree", 3, "money, farmers", "about 0% chance of 20 after even a perfect test at expected prices"),
 "P3": ("yes, expected conditional.csv", .45, 0, .05, "agree; the mark is a quantile of the note's own spread", 3, "money", "a pass leaves 80 or more; no site"),
 "P4": ("yes, expected conditional.csv", .50, 0, .01, "between the two notes' 75% and 20%", 3, "money, a site", "best case 21.5"),
 "P5": ("yes, expected conditional.csv", .15, 0, .01, "agree", 3, "money", "a pass leaves 175; no site"),
 "P6": ("yes, expected conditional.csv", .06, 0, .01, "agree", 3, "money", "a pass leaves 208; no site"),
 "P7": ("no, author's", .05, 0, .04, "agree; 35 needs a site of 0.5 Mt/y or more", 3, "contact and money", "every design change together 24-31; 30 is the lowest judged plausible"),
 "P8": ("no, author's", .03, 0, .02, "slash at 50 or less needs three favourable inputs (3%)", 3, "money", "class B"),
 "R1": ("no, author's", .50, .003, .25, "tonight's second-model checks moved several headline figures, but none to 20 or below",
        3, "contact and a fee", "the only check that covers routes nobody thought of"),
}

CHECK.update({
 "D7": ("done", None, None, None, "result matches china_acid_e20", 1, "public web documents", "needs 1.06 Mt CO2-eq at consent odds"),
 "D8": ("done", None, None, None, "result matches standing_e20; its pass mark was not met", 1, "published studies", "class C"),
 "C2": ("no, author's", .02, 0, .02, "no simulated tenth percentile at a built, injecting plant is below 66, and operators seldom disclose", 3, "contact", "capital alone is above 20"),
 "D9": ("no, author's", .10, 0, .03, "agree; content unread. A pass moves the odds, it does not grant consent", 2, "a download the owner must approve", "176 even with full consent"),
 "D10": ("yes, standing_e20", .10, 0, .02, "agree", 2, "a download the owner must approve; parcel boundaries", "class C; 33 with no clearing"),
 "C3": ("yes, idle_lime_e20 chain (4%)", .03, 0, .01, "the note's own checker gave 3%; the fix was later reportedly accepted (search text only)", 3, "contact", "no case below 100"),
})

# What should reopen the search: condition, class, resulting figure, does it pass E20 by itself, basis
REOPEN = [
 ("A named works destroying about 1,060,000 t CO2-eq of alkali a year with bought acid (settled consent weights 2/10/88)", "A", "20.0 at today's consent odds and central site costs", "yes",
  "alkali_bound: largest documented and possibly releasable 48,400; no sector examined reaches it even on its chemical ceiling (consent_e20 thresholds.csv) (alumina 576,000, soda ash 377,000, textile cluster 317,000)"),
 ("A named works of about 299,000 t CO2-eq/y (199,000 net-equivalent) that already holds unconditional consent to stop neutralizing", "A", "20 (18.6 if the spared acid never needs limestone)", "yes, just",
  "alkali_bound and expected doubled.csv; chemical ceilings of three sectors exceed it, no realistic reading does; no such consent found"),
 ("An audited all-in cost, or an unsubsidized delivered price, at or below 20 for 1,000-year storage", "A", "as reported", "yes if from air and all-in",
  "claims_e20 found none; [A]"),
 ("An idle reactive solid already moved on site at about 1 Mt CO2/y, taking up 126 kg CO2 per tonne moved (about 200 at expected monitoring cost) that would not react anyway", "A", "about 20 at central costs", "no: model it",
  "sweep_e20 passing route 3; 200 is [D]"),
 ("Organic slurry: a sealed-cavern carbon balance showing class A, AND haul plus injection at or below about 1.3 USD per wet t at 30% solids and 1 Mt/y", "not proven", "about 20 expected", "yes, if both",
  "slurry_e20: priced, expected 333 on paper to 1,120; fees found are far above the limit"),
 ("A replicated field trial with a silicate-sourced gain of 4.8 t CO2/ha/y (3.5 on 2 million ha)", "not shown", "20 at expected prices", "yes if storage class is shown", "microbial/fieldcheck"),
 ("A named fermentation plant with a disclosed all-in cost at or below 20", "A (plant CO2, not air)", "as reported", "only if plant CO2 is accepted", "none known; near 30 moves a re-based target, not this one [N]"),
 ("Published evidence that iron blooms reliably sink and export as in their best fifth, with a legal route", "B", "19.7", "class B only", "expected what_if.csv"),
 ("A named forest programme with an observed all-in cost at or below 20 (land, losses, failures, leakage) and measured standing tonnes", "C", "as reported", "class C only",
  "replication/reconcile_forest: Humbo is the best lead, 12-18 before losses and leakage"),
]


def yn(x, limit):
    return "" if x is NA else "yes" if x <= limit else "no"


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    rows = []
    for (route, cls, site, now, p10, fav, best, means, chance, basis, src) in SPLIT:
        rows.append([route, cls, site, now, p10, "" if fav is NA else fav, "" if fav is NA else round(now - fav, 1), best, means, chance, basis,
                     yn(fav, 20), yn(fav, 50), yn(fav, 100), src])
    write("split.csv", ["route", "class", "documented_site", "expected_now", "p10_of_draws", "expected_if_named_unknown_settled",
                        "penalty_for_not_knowing", "best_on_paper", "what_is_settled", "chance_of_that",
                        "chance_basis", "settled_le_20", "settled_le_50", "settled_le_100", "source_note"], rows)

    tests = [dict(zip(T_KEYS, t)) for t in TESTS]
    assert all(len(t) == len(T_KEYS) for t in TESTS)
    assert set(CHECK) == {t["id"] for t in tests}
    C_KEYS = "chance_from_note check_p_pass check_p20 check_pdec check_reason access_group access_note why_cannot_leave_20".split()
    for t in tests:
        t.update(zip(C_KEYS, CHECK[t["id"]]))
        t["status"] = DONE.get(t["id"], "open")
        t["score20"] = round(t["p20"] / (t["cost_usd"] / 1000), 5)
        t["score_dec"] = round(t["pdec"] / (t["cost_usd"] / 1000), 5)
    openl = [t for t in tests if t["id"] not in DONE]
    r20 = sorted((t for t in openl if t["p20"] > 0), key=lambda t: -t["score20"])
    rdec = sorted(openl, key=lambda t: (-t["score_dec"], t["cost_usd"]))
    for t in tests:
        done = t["id"] in DONE
        t["rank20"] = "done" if done else r20.index(t) + 1 if t in r20 else "cannot pass"
        t["rank_decision"] = "done" if done else rdec.index(t) + 1
    keys = ["id", "status"] + T_KEYS[1:] + ["score20", "score_dec", "rank20", "rank_decision"] + C_KEYS
    names = {"score20": "score20_per_kusd", "score_dec": "score_decision_per_kusd"}
    ordered = rdec + [t for t in tests if t["id"] in DONE]
    write("tests.csv", [names.get(k, k) for k in keys], [["" if t[k] is None else t[k] for k in keys] for t in ordered])
    write("reopen.csv", ["condition", "class", "expected_usd_per_net_t", "passes_by_itself", "basis"], REOPEN)
    write("figures.csv", ["key", "value", "source_note"], FIGURES)
    for t in rdec:
        print(t["rank_decision"], t["id"], t["rank20"], t["score20"], t["score_dec"], "group", t["access_group"])

if __name__ == "__main__":
    main()
