#!/usr/bin/env python3
"""Bridge from the study's own models of two operating projects to the prices those operators contracted at.
Standard library, no network, deterministic (seed 20261231). AI desk model; nothing measured by us. USD per net t CO2.
Reads ../pruned_e20/pruned_e20.py (fees, monitoring rule) and its results.csv. Writes projects.csv and bridge.csv.
sources.csv is by hand. ROUTES_DIR may point to the routes folder; default is the parent folder."""
import csv, importlib.util, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.environ.get("ROUTES_DIR") or os.path.join(HERE, "..")
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location("pruned_e20", os.path.join(ROUTES, "pruned_e20", "pruned_e20.py"))
P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
CRF, CO2, N, SEED = P.CRF, P.CO2, 200_000, 20261231
sig = P.sig
PRICE = {"halifax": 31.3e6 / 115211, "kvina": 25.4e6 / 55442}        # forward-contract averages [S]/[S]
SIZE = {"halifax": 115211 / 5, "kvina": 55442 / 5}                     # net t/y over the delivery years 2026-30 and 2025-29 [D]
VERIFIED = {"halifax": 625.6, "kvina": 76.69}
ODDS = {"halifax": (.25, .30), "kvina": (.60, .25)}; DEV = {"halifax": (.5, 4, 1.5), "kvina": (.3, 3, 1)}

# The two functions repeat pruned_e20's magnesia() and river(), same order of draws, but keep the lines apart.
def halifax(rng, feed, sure):
    t = rng.triangular; price = t(200, 800, 400); eq = 49.6e3 * t(.75, .95, .88) * t(.80, 1., .95)
    u = rng.random(); good = 0. if u < .05 else .5 if u < .15 else 1.
    a, b = t(.83, .89, .86), t(.55, .94, .80)
    life = 1 - (.2 + .8 * rng.random()) if rng.random() < .15 else 1.
    if sure: good = life = 1.
    net = feed * (eq * CO2 * a * b * good * t(.80, .95, .88) - t(.05, .6, .15)) * life
    cap = t(1, 8, 3) * 1e6 * (feed / 1e4) ** .6 * t(.9, 2., 1.2); crew = t(1, 4, 2) * 1e6 * (feed / 1e4) ** .5
    m = P.mrv(rng, max(net, 0.), False) * 1.5; o = t(.1, .3, .2)
    return dict(alkali=feed * price * life, crew=crew * life, upkeep=cap * .04 * life, capital=cap * CRF * 1.1,
                monitoring=m * life + (P.fee(net) if net > 0 else 0.), overhead=(crew + m) * o * life), net, .5 * m * (1 + o) * life
def kvina(rng, lime, sure):
    t = rng.triangular
    if rng.random() < .5: y = t(.02, .12, .052)
    else: y = .4397 * t(.85, .97, .92) * t(.3, .9, .55) * t(.3, .95, .7) * t(.7, .98, .9) * .68 * t(.7, .95, .85) - t(.01, .06, .025)
    net = lime * y; stone = lime * t(30, 90, 50); k = lime / 5000 * t(100, 300, 200) * 1e3; run = lime / 5000 * t(20, 60, 40) * 1e3
    m = P.mrv(rng, max(net, 0.), False); o = t(.1, .25, .15); crew = t(.5, 2.5, 1.2) * 1e6 * (lime / 2e4) ** .5
    return dict(alkali=stone, crew=crew + run, upkeep=k * .04, capital=k * CRF, monitoring=m + (P.fee(net) if net > 0 else 0.),
                overhead=(stone + k * (CRF + .04) + run + crew + m) * o), net, .5 * m * (1 + o)
F = {"halifax": halifax, "kvina": kvina}
LINES = ("alkali", "crew", "upkeep", "overhead", "monitoring", "capital", "studies and permits", "conditions on permits", "refused applications")

def run(key, feed, odds=None, sure=False):
    """expected yearly cost by line, per expected net tonne; exact mixing over permission outcomes, as in pruned_e20.simulate"""
    rng = random.Random(SEED); s = dict.fromkeys(LINES, 0.); nt = 0.; pf, pp = odds or (1., 0.); g = pf + pp
    for _ in range(N):
        d, v, e, _u = rng.triangular(*P.DESK), rng.triangular(*DEV[key]), rng.random() < P.EARLY, rng.random()
        L, net, extra = F[key](rng, feed, sure)
        for k, x in L.items(): s[k] += g * x
        s["studies and permits"] += g * (d + v) * 1e6 * CRF; s["conditions on permits"] += pp * extra
        s["refused applications"] += (1 - g) * (d + (0. if e else v)) * 1e6 * CRF; nt += g * net
    return {k: x / nt for k, x in s.items()}, nt / N
def feed_for(key, target, sure):
    lo, hi = 100., 2e6                                                   # net tonnes are proportional to feed
    _, n1 = run(key, 1e4, None, sure); return 1e4 * target / n1

def main():
    rows, summ = [], {}
    pub = {r["key"]: float(r["expected_usd_per_net_t"]) for r in P.read("pruned_e20/results.csv") if r["odds"] == "central" and r["design"] in ("10,000 t feed/y", "50,000 t stone/y")}
    for key, pk, feed0 in (("halifax", "magnesia", 1e4), ("kvina", "river", 5e4)):
        p = PRICE[key]; L, n = run(key, feed0, ODDS[key]); tot = sum(L.values())
        assert sig(tot) == sig(pub[pk]), (key, tot, pub[pk])              # same model as the sibling note
        start = tot; gap = start - p
        def put(kind, step, val, prev, n, sup, why): rows.append([key, kind, step, sig(val), sig(prev - val) if prev is not None else "", sig((prev - val) / gap * 100, 2) if prev is not None else "", sig(n), sup, why])
        put("bridge", "0. Model as published: sibling note's best size, all permission outcomes", start, None, n, "", "pruned_e20/results.csv, central odds")
        for k in LINES: rows.append([key, "line of the published model", k, sig(L[k]), "", sig(L[k] / start * 100, 2) + " (share of cost)", "", "", ""])
        fc = feed_for(key, SIZE[key], False); L1, n1 = run(key, fc, ODDS[key]); a = sum(L1.values())
        put("bridge", "1. Built to the contract's yearly tonnes", a, start, n1, "size: document; cost scaling: judgment", f"about {sig(fc)} t of alkali a year; contract tonnes / 5 delivery years; scaling rules stretched beyond one site")
        L2, n2 = run(key, fc); b = sum(L2.values())
        put("bridge", "2. Permission already held; refused projects not counted", b, a, n2, "document (trial approvals / dosing took place) for the small project only", "the study's rule counts refusals; a seller does not")
        if key == "halifax":
            fs = feed_for(key, SIZE[key], True); L3, n3 = run(key, fs, None, True); c = sum(L3.values()); why = "no uptake failure, no early stop; verified tonnes exist, but uptake is modeled"
        else: L3, n3, c, why = L2, n2, b, "model has no separate failure line for rivers; yield is treated below"
        put("bridge", "3. No failure or early stop", c, b, n3, "partly document" if key == "halifax" else "not applicable", why)
        q = L3; cap = q["capital"] + q["studies and permits"]; d1 = c - cap
        put("bridge", "4. Capital and studies written off or paid by grants and investors", d1, c, n3, "judgment: grants and equity are documented, their use on these tonnes is not", "removes all capital and study cost")
        d2 = d1 - q["overhead"]; put("bridge", "5. Overhead carried elsewhere", d2, d1, n3, "judgment", "")
        d3 = d2 - q["monitoring"]; put("bridge", "6. Monitoring and registry paid by others", d3, d2, n3, "contradicted: buyer says price includes monitoring; research partners did some of it", "shown to bound the effect")
        put("bridge", "7. Left: alkali, crew and upkeep, against the contract price", p, d3, n3, "unexplained by any document", "input price or yield differs, or price is below cost")
        rest = c - q["alkali"]                                            # everything but the alkali at step 3
        per = (fs if key == "halifax" else fc) / n3                       # t alkali per net t
        mean_price = q["alkali"] / per
        rows.append([key, "check", "alkali needed, t per net tonne (step 3)", sig(per), "", "", "", "D", ""])
        rows.append([key, "check", "alkali price in the model, USD/t delivered (mean)", sig(mean_price), "", "", "", "A", ""])
        rows.append([key, "check", "alkali price at which step 3 equals the contract, USD/t", sig((p - rest) / per) if p > rest else "none: other lines alone exceed the price", "", "", "", "D", "other lines at step 3: " + sig(rest)])
        rows.append([key, "check", "price covers, USD per t of alkali, every line included", sig(p / per), "", "", "", "D", ""])
        rows.append([key, "check", "net t per t of alkali at which step 3 equals the contract (model mean " + sig(1 / per) + ")", sig(c / per / p), "", "", "", "D", "holding the yearly cost per t of alkali"])
        fa = feed_for(key, VERIFIED[key], key == "halifax"); LA, nA = run(key, fa, None, key == "halifax")
        rows.append([key, "check", "model at the tonnes really verified, permit held", sig(sum(LA.values())), "", "", sig(nA), "D", "a small trial, not a business; monitoring floor of 5,000 t applies"])
        summ[key] = dict(start=start, scale=a, permit=b, sure=c, cash=d3, price=p)
    y = VERIFIED["kvina"] / 1480
    K = [("Kvina net tonnes per t of extra limestone", y, "D on S"), ("contract price times Kvina yield: USD available per t of limestone, every cost included", y * PRICE["kvina"], "D on S"),
         ("limestone alone at the model's USD 50/t and Kvina yield, USD per net t", 50 / y, "D on S and A"),
         ("Norwegian liming of salmon rivers 2005, GBP per t (GBP 4 M over about 40,000 t stated as needed)", 4e6 / 40000, "D on S; 2005 money"),
         ("that programme at GBP 1 = USD 1.82, 2005 USD per t, not inflated", 4e6 / 40000 * 1.82, "D; exchange rate recalled [U]"),
         ("that programme at Kvina yield, USD per net t", 4e6 / 40000 * 1.82 / y, "D"),
         ("yield needed to meet the contract at that programme cost, t per t", 4e6 / 40000 * 1.82 / PRICE["kvina"], "D")]
    for a, v, g in K: rows.append(["kvina", "check", a, sig(v), "", "", "", g, ""])
    eqm = 2 / 58.32 * 1e6; up = eqm * .98 * .95 * CO2 * .86 * .80 * .88    # Mg(OH)2 supplier grade, model's central uptake, no own emissions
    rows.append(["halifax", "check", "supplier quote for magnesium hydroxide, GBP 830/t (2022 report), at GBP 1 = USD 1.33, USD per t CO2 before any other cost", sig(830 * 1.33 / up), "", "", "", "D on S; exchange rate recalled [U]", "so the contract price needs a far cheaper by-product"])
    worst = max(s["start"] / s["price"] for s in summ.values())
    for k, s in summ.items():
        rows.append([k, "factor", "published model / contract price", sig(s["start"] / s["price"]), "", "", "", "D", ""])
        rows.append([k, "factor", "model at contract size, permit held, working / contract price", sig(s["sure"] / s["price"]), "", "", "", "D", ""])
    for name, v in (("Lake Magadi", 560), ("Rosignano", 605), ("first large capture machine", 916), ("Qingzhen heap (low)", 352), ("Ethanol plant, ADM", 75), ("Forest slash buried (class B)", 85), ("Wastewater paper case, 300 kt/y", 56), ("Forest, Acre, best design (class C)", 58)):
        rows.append(["stress", "what if every level were too high by the worst factor", name, sig(v / worst), "", "", "", "D; not an estimate", f"summary level {v} / {sig(worst)}; to reach 20 it would have to be {sig(v / 20, 2)} times too high"])
    proj = [
     ("Planetary, Halifax (Tufts Cove outfall)", "A", "625.6 (registry; 2024 operations; uptake modeled)", "272 average, 2026-30, 115,211 t, Frontier buyers; earlier sales' price not read", "none published as actual; grant record states a target below 250 with the most efficient feedstock", "CAD 455,300 federal grant for this site, 2025-26; over CAD 22 M raised in all by 2024; Dalhousie research", "operator; who pays host not stated", "1,470", "see bridge.csv", 1470, PRICE["halifax"], "model never independently built"),
     ("CarbonRun, Kvina river, Norway", "A", "76.69 (registry; 97 days of 2025)", "458 average, 2025-29, 55,442 t, Frontier buyers, for Nova Scotia first and other sites", "about 460 'currently' (CarbonRun founder as quoted by a research funder, 2025; no project named)", "CAD 674,880 in three federal awards; USD 1 M Stripe research grant; Scotiabank grant to Dalhousie", "added to an existing public liming programme", "2,690", "see bridge.csv", 2690, PRICE["kvina"], "model never independently built; cost statement equals the price, so not independent"),
     ("Vaulted Deep, Hutchinson, Kansas", "unproven", "85,041 issued (registry, sibling note)", "382 average, 2024-27, 152,480 t", "none published; buyer says haulage is a big cost", "up to USD 35 M loan (press, search summary); disposal fees not disclosed", "waste owners supply; fees not known", "840 (420 if any storage counts; 291 central if accepted)", "most of the excess is the doubt about storage", 420, 58.3e6 / 152480, "like-for-like uses 420"),
     ("Climeworks, Mammoth, Iceland", "A", "675 net in first half of 2026 (operator)", "about 800 (2023 deal, search summary only)", "about 1,000 (operator, 2024)", "private equity; amounts not read", "operator", "570-2,200 at nameplate; 8,000-31,000 as it runs", "plant runs at a few per cent of nameplate", None, 1000, "operator's figure lies inside the nameplate range and far below the as-run range"),
     ("Capture machines, sellers' survey 2025", "A", "", "822 is what sellers say they need for a profit; 558 is what buyers call expensive", "", "", "", "916 first large plant", "", 916, 822, "a survey of wishes, not accounts"),
     ("Deep Sky Alpha, Alberta", "A", "2.96 (registry, sibling note)", "not read", "none", "not read", "", "not modeled", "", None, None, ""),
     ("ADM Decatur, ethanol CO2 (not air capture)", "A", "2,829,554 injected 2017-22 (operator report)", "no sale", "73.61 per t injected: all project spending over those tonnes", "US energy department project", "operator", "75", "", 75, 73.61, "only case with published actual spending; the model was built from that report, so not a blind test; the definitions differ"),
     ("Graphyte, buried biomass (class B)", "B", "36,693 delivered (market tracker, sibling note)", "100 (company statement, 2024)", "none", "not read", "", "157 expected for buried wood; 72-91 central", "", 157, 100, "different feed and design"),
    ]
    P.HERE = HERE                                                       # so that its write() writes here
    P.write("projects.csv", ["project", "storage_class", "verified_or_reported_t", "price_usd_per_t", "published_cost_usd_per_t", "public_and_private_money", "who_supplies_alkali_or_site", "study_model_usd_per_net_t", "comment", "model_used_for_ratio", "compared_with", "model_over_comparison", "caution"],
            [[*r[:10], sig(r[10]) if r[10] else "", sig(r[9] / r[10], 2) if r[9] and r[10] else "", r[11]] for r in proj])
    P.write("bridge.csv", ["project", "kind", "step_or_item", "value", "fall_usd_per_t", "share_of_gap_percent", "net_t_per_y", "support", "note"], rows)
    for r in rows: print(" | ".join(str(x) for x in r))
if __name__ == "__main__": main()
