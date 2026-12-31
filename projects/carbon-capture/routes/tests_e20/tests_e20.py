#!/usr/bin/env python3
"""Prices the checks that could move an expected cost toward USD 20 per net tonne.

Stdlib only, deterministic, no network. Reads no other note: figures are copied into the inputs
block with their source note. Writes split.csv, tests.csv, reopen.csv and figures.csv here.
Tags: [N] sibling note, [D] derived here, [A] assumed. Chances taken from notes are judgments.
No ledger: this prices tests, not routes.
Checked and corrected 1 Jan 2027 by a second AI session. Tag [C] = conditional figure that the checker computed
with the sibling note's own model (workspace/claude/dac5/tests_e20_check/recompute.py, 60,000 draws).
Tonnages called "net-equivalent" are sibling note expected's size: net t before carbonate, acid and consent losses;
one-to-one alkali is 1.5 times larger.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ inputs
NA = None
# route, class, documented site, expected now, 10th percentile of draws, expected if the named unknown is settled,
# best on paper, what is settled, chance of it, basis of that chance, source
SPLIT = [
 ("Fermentation CO2, Red Trail", "A (plant CO2, not air)", "yes", 74.7, 67.7, 68.4, 24.1,
  "labour, upkeep, insurance and tax in their best tenth", "10%", "by definition [C]",
  "replication/fermentation reconciled.csv; biogenic_e20 now gives 77.0, P10 67.8, settled 69.0; best = every design change, biogenic_e20 levers.csv"),
 ("Fermentation CO2, pipeline (Green Plains)", "A (plant CO2, not air)", "yes", 64.4, 56.7, 56.4, 40.3,
  "transport and storage fee in its best tenth (16 or less)", "10%", "by definition; the fee range itself is assumed [C]",
  "biogenic_e20 expected.csv; best = zero fee, levers.csv, outside its 12-35 range; the rebuild's wider group is 73.5"),
 ("Fermentation CO2 into Kansas disposal water", "A (plant CO2, not air)", "wells yes; project no", 118, 96, 118, 36,
  "permission granted (counting built projects only)", "60%", "note's 40% refusal, judged [N]", "sweep_e20"),
 ("Wastewater, Rosignano: any consent", "A", "works yes; load inferred", 497, 592, 433, 27,
  "consent, clean or with costly conditions", "20%", "3% clean + 17% with conditions, judged [N]", "effluent_sites expected.csv"),
 ("Wastewater, Rosignano: clean consent", "A", "works yes; load inferred", 497, 592, 176, 27,
  "unconditional consent", "3%", "judged [N]", "effluent_sites expected.csv"),
 ("Wastewater, 200,000 t/y: any consent", "A", "no such works", 48.4, 54, 43.9, 6.3,
  "consent, clean or with costly conditions", "20%", "judged [N]", "expected conditional.csv"),
 ("Wastewater, 200,000 t/y: clean consent, no acid leakage", "A", "no such works", 48.4, 54, 18.6, 6.3,
  "unconditional consent and spared acid never needs limestone (19.9 with the 15% leakage risk kept [C])", "3%", "0.03 x 0.85, judged [D on N]", "expected doubled.csv"),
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
 ("Forest regrowth, Acre pasture", "C", "rent and regrowth documented; no programme", 52.5, 31.8, 35.6, 4.98,
  "no refusal or collapse, and yearly loss in its best tenth", "8%", "0.81 x 0.10 [C]", "replication/reconcile_forest settled.csv"),
 ("Forest regrowth, Para pasture", "C", "rent and regrowth documented; no programme", 96.2, 59.4, 66.1, 9.9,
  "no refusal or collapse, and yearly loss in its best tenth", "8%", "0.81 x 0.10 [C]", "replication/reconcile_forest settled.csv"),
 ("Forest regrowth, cheapest modeled land", "C", "no (paper case)", 24.1, 14.6, 16.4, 2.29,
  "no refusal or collapse, and yearly loss in its best tenth", "8%", "0.81 x 0.10 [C]", "replication/reconcile_forest settled.csv"),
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
 ("D3", "desk", "Permit-database and register screen for larger alkaline effluent streams", "whether one works destroys far more alkali with bought acid than any found",
  "Wastewater", "stream size at a real works", 5000, "2 months", "remaining screen [N tests]",
  "one works at 200,000 t/y net-equivalent or more (about 48)", "none above 32,200 t/y net-equivalent (48,400 one-to-one), the largest known", "0.03", "[A] two search rounds found none above about 50,000 [N]",
  "48 at 200,000; 20.0 at 600,000 [C]; 17.8 at 700,000 [N]", "497 at Rosignano, unchanged",
  "at 600,000 t/y: go on to a consent inquiry for a passing route; at 200,000: a lead near 50", "drop wastewater", 0.01, 0.03,
  "only a works of about 600,000 t/y passes at present consent odds; [A] 0.01"),
 ("D4", "desk", "Filed costs per delivered tonne of real forest-regeneration programmes", "all-in cost including land, staff and failures",
  "Forest regrowth (class C)", "loss, delivery, land payment", 2000, "1 week", "about 3 days [A]",
  "two or more programmes with all-in cost (land, losses, failures) of USD 30 or less", "none, or those items left out", "0.15", "[A] real figures of 11-32 are already known but mostly leave out items [N]",
  "class C near 20-30", "documented land stays 53-96 [N]",
  "adopt short-lived storage as a labelled second target", "drop the class C re-base", 0.0, 0.25,
  "class C cannot pass the durable target"),
 ("D5", "desk", "Person opens refused files: Torrelavega statements, Aughinish annual reports, Rosignano acid split", "acid load and where it goes",
  "Wastewater", "alkali load", 1000, "1-2 days", "about 2 hours [A]",
  "documented load above 100,000 t/y net-equivalent", "load at or below present estimate", "0.02", "[A]",
  "about 86 or less [N]", "unchanged",
  "as D3", "no change", 0.0, 0.02, "with clean consent Rosignano is still 176 [N]"),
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
 ("C1", "contact: owner's decision", "Regulator inquiry: may an alkaline discharge be left unneutralized?", "whether consent is possible",
  "Wastewater", "consent", 1000, "weeks to months", "one letter [A]; the note's titration-plus-ask stage is USD 0.1-0.4M [N]",
  "not a plain no", "plain no", "0.4", "[D on N] 20% consent plus a quarter of refusals not yet plain",
  "Rosignano about 480, paper 200,000 t/y about 47 [C]: half of the answers that are not a plain no still end in refusal. 433 and 44 need consent itself; 176 and 19 need clean consent", "wastewater closed",
  "worth looking for a larger works", "close wastewater", 0.0, 0.05, "Rosignano's best case with consent is 27 [N]"),
 ("P1", "paid", "A year of flow and titration at Rosignano", "true alkali load and acid to the outfall",
  "Wastewater", "load", 150000, "14 months", "[N tests E2]",
  "load 100,000 t/y net-equivalent or more", "at or below 32,200, the most its documented acid allows", "0.02", "[A] largest documented figure is below that [N]",
  "about 86 [N]", "about 497",
  "continue to application", "stop", 0.0, 0.05, "note: chance of 20 or less is nil [N]"),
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
 ("P7", "paid", "Engineering quote for gas compression and a standard skid at one ethanol works", "whether design changes cut fermentation cost",
  "Fermentation CO2", "capital and power of a new design", 50000, "3 months", "[A]",
  "quote supports about 35 or less", "quote near present capital", "0.05", "[A] every lever together gives 24-31 [N]",
  "about 30-37 [N]", "about 75",
  "take plant CO2 near 35 as the durable target", "keep 75", 0.0, 0.05, "lowest plausible by 2035 is 30-37 [N]"),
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
]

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
 ("rosignano_after_not_a_plain_no", 480, "[C] consent then 7.5% clean, 42.5% with conditions, 50% refused"),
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
 ("forest_documented_acre_expected", 52.5, "replication/reconcile_forest"),
 ("forest_documented_para_expected", 96.2, "replication/reconcile_forest"),
 ("forest_real_programmes_low", 11, "replication/reconcile_forest"),
 ("forest_real_programmes_high", 32, "replication/reconcile_forest"),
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
 "D3": ("no, author's", .01, .001, .01, "size arithmetic: 600,000 t/y needs a soda works of 7-28 Mt/y or 50 Mt/y or more of alumina; 200,000 needs 2.4 Mt/y or more of soda ash; other sectors unscreened",
        2, "public web pages and permits are group 1; bulk discharge registers are data downloads", "can pass only at 600,000 t/y, or 200,000 with clean consent in hand"),
 "D4": ("no, author's", .07, 0, .10, "every opened programme omits land, losses or failures; two complete ones are unlikely",
        1, "public evaluation reports; one cost appendix refused the machine", "class C; its chance of a class C pass at 20 is about 0.02"),
 "D5": ("no, author's", .01, 0, .01, "the best-documented stream is a third of the mark, and the unopened works are not known to be larger",
        2, "a person opens and saves the refused files", "Rosignano's best case is 27, Aughinish's 40"),
 "D6": ("yes, tests after_reconciliation.csv L1", .05, 0, .02, "agree; one search already found no large idle stock",
        2, "reading bulletins is group 1; images are a download or about 2,000 dollars", "92 humid with permission and idle lime"),
 "W1": ("no, author's", .08, 0, .03, "the soil may not exist, and the balances fit this gain poorly",
        3, "contact and a laboratory", "even a perfect trial has about 0% chance of 20 at expected prices"),
 "C1": ("yes, derived: 20% + a quarter of 80%", .40, 0, .02, "agree, but the note's figure is for an answer backed by a year of titration; a bare letter would settle less",
        3, "contact", "Rosignano's best case is 27 with consent"),
 "P1": ("no, author's", .002, 0, .02, "all the acid in the works' soda-unit table is worth 32,200, a third of the mark",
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

# What should reopen the search: condition, class, resulting figure, does it pass E20 by itself, basis
REOPEN = [
 ("A named works destroying about 600,000 t/y (net-equivalent; 900,000 one-to-one) of spare alkali with bought acid", "A", "20.0 at today's consent odds; 17.8 at 700,000", "yes",
  "[C] and expected what_if.csv. The plan said 700,000, the smallest size tested that passed"),
 ("A named works of about 200,000 t/y that already holds unconditional consent to stop neutralizing", "A", "19.9 (18.6 if the spared acid never needs limestone)", "yes, just",
  "[C] and expected doubled.csv; same as effluent_sites' 123,000 net t/y"),
 ("An audited all-in cost, or an unsubsidized delivered price, at or below 20 for 1,000-year storage", "A", "as reported", "yes if from air and all-in",
  "claims_e20 found none; [A]"),
 ("An idle reactive solid already moved on site at about 1 Mt CO2/y, taking up 126 kg CO2 per tonne moved (about 200 at expected monitoring cost) that would not react anyway", "A", "about 20 at central costs", "no: model it",
  "sweep_e20 passing route 3; 200 is [D]"),
 ("Organic slurry of 335 kg CO2/m3 or more whose trips already end at a disposal field, about 1 Mt/y", "A (per one registry)", "about 20 with nothing charged for solids", "no: model it",
  "sweep_e20 passing route 1"),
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
    for t in tests:
        t["score20"] = round(t["p20"] / (t["cost_usd"] / 1000), 5)
        t["score_dec"] = round(t["pdec"] / (t["cost_usd"] / 1000), 5)
    r20 = sorted((t for t in tests if t["p20"] > 0), key=lambda t: -t["score20"])
    rdec = sorted(tests, key=lambda t: (-t["score_dec"], t["cost_usd"]))
    for t in tests:
        t["rank20"] = r20.index(t) + 1 if t in r20 else "cannot pass"
        t["rank_decision"] = rdec.index(t) + 1
    assert set(CHECK) == {t["id"] for t in tests}
    C_KEYS = "chance_from_note check_p_pass check_p20 check_pdec check_reason access_group access_note why_cannot_leave_20".split()
    for t in tests:
        t.update(zip(C_KEYS, CHECK[t["id"]]))
        t["check_score20"] = round(t["check_p20"] / (t["cost_usd"] / 1000), 5)
        t["check_score_dec"] = round(t["check_pdec"] / (t["cost_usd"] / 1000), 5)
    c20 = sorted((t for t in tests if t["check_p20"] > 0), key=lambda t: -t["check_score20"])
    cdec = sorted(tests, key=lambda t: (-t["check_score_dec"], t["cost_usd"]))
    for t in tests:
        t["check_rank20"] = c20.index(t) + 1 if t in c20 else "cannot pass"
        t["check_rank_decision"] = cdec.index(t) + 1
    keys = T_KEYS + ["score20", "score_dec", "rank20", "rank_decision"] + C_KEYS + ["check_score20", "check_score_dec", "check_rank20", "check_rank_decision"]
    names = {"score20": "score20_per_kusd", "score_dec": "score_decision_per_kusd", "check_score20": "check_score20_per_kusd", "check_score_dec": "check_score_decision_per_kusd"}
    write("tests.csv", [names.get(k, k) for k in keys], [[t[k] for k in keys] for t in rdec])
    write("reopen.csv", ["condition", "class", "expected_usd_per_net_t", "passes_by_itself", "basis"], REOPEN)
    write("figures.csv", ["key", "value", "source_note"], FIGURES)
    for t in rdec:
        print(t["rank_decision"], t["id"], t["rank20"], t["score20"], t["score_dec"], "| check", t["check_rank_decision"], t["check_rank20"], t["check_score_dec"], "| group", t["access_group"])


if __name__ == "__main__":
    main()
