#!/usr/bin/env python3
"""Red team of the expected-$20 verdict, attacks 2 to 7: recomputations and checks.

Stdlib only, deterministic (seed 20261231). 2025 USD per net tonne of CO2. About 1 minute.
The cost model and the consent weights are ../consent_e20/ (consent_e20.py, thresholds_e20.py),
imported and not changed. The first session wrote the attacks; the second session checked them
here and added the columns marked "checked". All results are AI calculation on judged inputs.
Writes pools.csv, rosignano.csv, threshold_check.csv, liming.csv, dilution.csv,
machine_floor.csv, ledger.csv and sources.csv next to this file.
"""
import csv
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "consent_e20"))
import consent_e20 as C      # noqa: E402
import thresholds_e20 as T   # noqa: E402

SEED = 20261231
PF, PP, SHARE = 0.02, 0.10, C.CHECK_SHARE   # settled consent weights (consent note) [A]
DOCUMENTED = 48400                           # t CO2-eq/y, all Rosignano soda-unit acid (effluent_sites)
sig = C.sig


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read(*parts):
    with open(os.path.join(HERE, "..", *parts), newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


# ------------------------------------------------ attack 2: sharing rules for an unlimited pool
def pool_terms(mrv=1.0, staff=1.0, fee=C.EURUSD, klass=False, permit=1.0, low=False):
    """Expected yearly cost per works = A + B*k and net tonnes = Ct*k, k = works size / T.UNIT.
    Same lines as thresholds_e20.pooled; the model is linear in size, so no search is needed."""
    A = B = Ct = 0.0
    for w, (mrv_site, fte_site) in zip(T.PAPER, T.POOL):
        c, full_net, _, _, early, share_u, _ = w
        pc, capex, var, ovh, desk = c["permit"], c["capex"], c["var"], c["ovh"], c["desk"]
        if low:                     # low ends of the judged ranges, not allowed in an E20 headline
            pc, capex, var, ovh, mrv_site, fte_site = 0.5e6, 1e6, 0.2, 0.10, 1e5, 0.2
        pc *= permit
        if not klass:               # a refused works pays its desk work and, unless stopped early, permit
            A += (1 - PF - PP) * (desk + (0 if early else pc)) * C.CRF
        for state, p in (("full", PF), ("partial", PP)):
            part = state == "partial"
            t = full_net * (SHARE[0] + share_u * (SHARE[1] - SHARE[0]) if part else 1.0)
            cx = capex * (1.5 if part else 1.0)
            fixed = mrv_site * (c["cond_mrv"] if part else 1.0) * mrv + fte_site * C.FTE * staff
            A += p * ((desk + pc) * C.CRF + cx * (1 + C.CLOSURE) * C.CRF + cx * 0.04 + fixed * (1 + ovh))
            B += p * (var + fee) * t
            Ct += p * t
    n = len(T.PAPER)
    return A / n, B / n, Ct / n


def size_for(target, **kw):
    A, B, Ct = pool_terms(**kw)
    return T.UNIT * A / (target * Ct - B), A, B, Ct


# rule, arguments struck as the first session did (monitoring AND site staff together),
# who would have to pay or decide, what documented support was found
RULES = [
    ("as published: programme shares method work and a central team", {},
     "a programme organiser; each works still pays its desk work, permit, plant, sensors and staff",
     "none: no such programme exists"),
    ("a public body pays outfall monitoring", {"mrv": 0.0, "staff": 0.0},
     "an environment agency or ministry pays for measuring a private removal (a transfer, not a saving)",
     "none opened; no agency found that measures CO2 uptake at an outfall"),
    ("no registry fee", {"fee": 0.0},
     "a public or free register verifies and records the tonnes",
     "none; allowed only as a labelled side column"),
    ("public monitoring and no registry fee", {"mrv": 0.0, "staff": 0.0, "fee": 0.0},
     "as the two rows above", "none"),
    ("one rule change covers the whole class (refusal costs nothing per works)", {"klass": True},
     "a national legislature or ministry changes the pH limit for a class of works; same 2/10/88 odds assumed",
     "none: no lasting permission found for any one works; class odds never judged"),
    ("class rule, public monitoring, no registry fee", {"klass": True, "mrv": 0.0, "staff": 0.0, "fee": 0.0},
     "lawmaker and public payer together", "none"),
    ("the same, permit work shared too (cost per works zero)",
     {"klass": True, "mrv": 0.0, "staff": 0.0, "fee": 0.0, "permit": 0.0},
     "the rule change would replace each works' permit amendment",
     "against the consent note's reading that each works must apply to change its permit"),
    ("the same, at the low ends of the judged site costs",
     {"klass": True, "mrv": 0.0, "staff": 0.0, "fee": 0.0, "permit": 0.0, "low": True},
     "as above, and every works unusually cheap",
     "none; favorable ends are not an expected case"),
]


def pools():
    rows = []
    for name, kw, who, support in RULES:
        both = size_for(20, **kw)
        only = size_for(20, **{k: v for k, v in kw.items() if k != "staff"})   # works keeps its staff
        rows.append([name, sig(both[0]), sig(only[0]), sig(only[0] / DOCUMENTED), sig(only[1]), sig(only[2]),
                     sig(only[3]), who, support])
    write("pools.csv", ["rule", "size_t_co2eq_staff_also_struck", "size_t_co2eq_checked_staff_kept",
                        "checked_size_over_documented_48400", "A_usd_per_yr", "B_usd_per_yr_per_Mt",
                        "net_t_per_yr_per_Mt", "who_pays_or_decides", "documented_support"], rows)
    return rows


# ------------------------------------------------ attack 3: Rosignano with cost lines struck out
ROS = C.worlds(False)


def ros_case(free_refusal=False, free_services=False, first_session=False):
    """Expected cost, net t/y and per-draw figures. first_session reproduces the first code, which
    also forgave consented works that removed nothing and kept the registry account fee there."""
    K = N = 0.0
    per = []
    for w in ROS:
        c = dict(w[0])
        if free_services:
            c["mrv1"] = c["fte1"] = c["protocol"] = 0.0
        w2 = (c,) + w[1:]
        out = {}
        for state, p in (("full", PF), ("partial", PP), ("no", 1 - PF - PP)):
            k, n, _ = C.outcome(w2, state, SHARE)
            built = state != "no" and not w2[3]
            if free_services and built and (n or not first_session):
                a, b = C.puro_fee(n)
                k -= a + b * n
            if free_refusal and (n == 0 if first_session else state == "no"):
                k = 0.0
            K += p * k
            N += p * n
            out[state] = (k, n)
        u = w[6]
        k, n = out["full" if u < PF else "partial" if u < PF + PP else "no"]
        per.append(k / n if n > 0 else math.inf)
    per.sort()
    return K / N, N / len(ROS), per


def q(per, p):
    return per[int(p * (len(per) - 1))]


def rosignano():
    rows, keep = [], []
    for name, kw, paid_by in (
            ("as settled", {}, "the works or a buyer"),
            ("refusals cost nothing", {"free_refusal": True}, "someone else pays desk and permit work for refused cases"),
            ("monitoring, staff, method work and registry free", {"free_services": True},
             "public body and free register (transfer)"),
            ("both", {"free_refusal": True, "free_services": True}, "both of the above")):
        e, n, per = ros_case(**kw)
        e1 = ros_case(first_session=True, **kw)[0]
        rows.append([name, sig(e), sig(e1), sig(n), sig(q(per, 0.1)), paid_by])
        keep.append((name, e, n, per))
    write("rosignano.csv", ["case", "expected_usd_per_net_t_checked", "first_session_code_all_200000_draws",
                            "expected_net_t_per_yr", "p10_usd_per_net_t", "who_would_pay"], rows)
    return keep


# ------------------------------------------------ attack 4: the consent note's sizes, separate code
def independent(size, n=200000, pf=PF, pp=PP):
    """First session's own cost code (same input ranges and fee table), new draws."""
    r = random.Random(SEED)
    tri = lambda a, m, b: r.triangular(a, b, m)
    K = N = 0.0
    per = []
    for _ in range(n):
        h = r.uniform(.75, 1)
        chem = h + (1 - h) * .41
        e = tri(.5, .7, .8)
        v = r.random()
        loss = .15 if v < .1 else .6 if v < .45 else 1
        if r.random() < .05:
            loss = 0
        if r.random() < .15:
            loss *= .41
        t = size * chem * e * loss * .95
        d, p, x = tri(1e5, 2e5, 4e5), tri(.5e6, 2e6, 5e6), tri(1e6, 3e6, 6e6)
        m, f, o = tri(3e5, 5.5e5, 1e6), tri(.5, 1.5, 4) * 12e4, tri(.1, .2, .3)
        vr, cm, pr = tri(.2, 1, 3), tri(1.2, 1.5, 2.5), tri(.3e6, 1e6, 3e6)

        def go(t, mm, xx):
            mrv = m * (max(t, 5000) / 1e5) ** math.log10(1 / .55) * mm
            a, b = C.puro_fee(t)
            return .075 * (d + p + pr) + x * xx * (1.1 * .075 + .04) + (mrv + f) * (1 + o) + a + (vr + b) * t

        s = r.uniform(.06, .6)
        full, part, no = go(t, 1, 1), go(t * s, cm, 1.5), .075 * (d + .25 * p)
        K += pf * full + pp * part + (1 - pf - pp) * no
        N += t * (pf + pp * s)
        u = r.random()
        k, tn = (full, t) if u < pf else (part, t * s) if u < pf + pp else (no, 0)
        per.append(k / tn if tn > 0 else math.inf)
    per.sort()
    return K / N, N / n, per


def threshold_check():
    note = {r[0]: r for r in read("consent_e20", "thresholds.csv")}
    rows, keep = [], []
    for target, size in ((20, 1.06e6), (50, 342e3), (100, 152e3)):
        e, n, per = independent(size)
        share = lambda lim: sig(sum(v <= lim for v in per) / len(per))
        rows.append([sig(size), target, note[f"one works, size for expected USD {target}"][3], sig(e), sig(n),
                     sig(q(per, .1)), sig(q(per, .5)), sig(q(per, .9)),
                     sig(sum(v == math.inf for v in per) / len(per)), share(20), share(50), share(100)])
        keep.append((size, e, n, per))
    write("threshold_check.csv", ["size_t_co2eq", "consent_note_target_usd", "consent_note_size",
                                  "recomputed_expected_usd", "expected_net_t_per_yr", "p10", "median", "p90",
                                  "share_no_removal", "share_le_20", "share_le_50", "share_le_100"], rows)
    return keep


# ------------------------------------------------ attack 5: extra limestone at an existing station
def liming():
    rows = []
    for name, usd, tag in (("limestone delivered, assumed price", 50.0, "A"),
                           ("Sweden, about $25m for 200,000 t in 1994, x2.1 to 2025", 25e6 / 2e5 * 2.1, "U")):
        best, central = usd / 0.44, usd / (0.44 * 0.75 * 0.55)
        rows.append([name, sig(usd), sig(best), sig(central), sig(20 * 0.44), sig(20 * 0.44 * 0.75 * 0.55), tag])
    write("liming.csv", ["case", "usd_per_t_stone", "usd_per_t_co2_all_dissolved_no_loss",
                         "usd_per_t_co2_55pct_dissolved_75pct_uptake",
                         "stone_price_for_20_usd_all_dissolved", "stone_price_for_20_usd_55_75", "tag"], rows)


# ------------------------------------------------ attack 6: faster dilution of an existing discharge
def dilution():
    eff = (0.875 + 0.125 * 0.41) * (0.5 + 0.7 + 0.8) / 3     # mean hydroxide share x mean uptake
    loss = 1 - (0.10 * 0.15 + 0.35 * 0.60 + 0.55 * 1.0)     # mean CaCO3 loss
    gain = eff * loss * 0.95
    rows = [[sig(a), sig(eff), sig(loss), sig(a * gain)] for a in (69900, 94200, 233000, 377000)]
    rows.append([sig(118000 / gain), sig(eff), sig(loss), "118000"])
    write("dilution.csv", ["alkali_t_co2eq_per_yr", "uptake_per_co2eq", "mean_caco3_loss_recovered",
                           "gain_net_t_per_yr"], rows)


# ------------------------------------------------ attack 7: the capture-machine floor
def machine_floor():
    rows = []
    for r in read("buydown_e20", "floor.csv")[1:]:
        if r[0].startswith("share"):
            continue
        rows.append(["buydown_e20/floor.csv", r[0], r[1], r[2], r[3], r[4]])
    for r in read("hub_e20", "floor.csv")[1:]:
        rows.append(["hub_e20/floor.csv", f"injection floor at {r[0]} Mt stored a year", r[-1], "", "", ""])
    write("machine_floor.csv", ["from", "line", "every_input_best", "middle", "every_input_worst", "mean"], rows)


# ------------------------------------------------ ledger and sources
LEDGER = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
          "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
          "source_keys", "tag"]


def ledger(ros, thr):
    rows = []
    inc = "desk, permit, method, plant, monitoring, staff, registry, refusals, CaCO3 loss, acid leakage"
    for name, e, n, per in ros[1:]:
        rows.append(["redteam_e20 / Rosignano", f"expected (E20): counterfactual, {name}", "AI calculation", 2025,
                     "", "", sig(e), sig(q(per, .1)), "A", sig(n / 1e6), inc + "; less the struck lines",
                     "struck costs are moved to others, not removed; load inferred; consent odds judged",
                     "discharge consent", "consent_note", "D,A"])
    for size, e, n, per in thr:
        pre = "PAPER CASE: " if e <= 100 else ""
        rows.append(["redteam_e20 / paper works", f"expected (E20): one works of {sig(size)} t CO2-eq/y",
                     "AI calculation", 2025, "", "", sig(e), sig(q(per, .1)), "A", sig(n / 1e6), inc,
                     pre + "no site documented; no titrated load; no measured uptake; consent weights judged; "
                     "acid saving not credited", "discharge consent", "consent_note", "D,A"])
    write("ledger.csv", LEDGER, rows)


def sources():
    day = "2027-01-01"
    rows = [[k, u, what, day, "opened"] for k, u, what in (
        ("consent_note", "../consent_e20/README.md", "scripts imported; thresholds.csv; consent weights; permit reading"),
        ("effluent_sites", "../effluent_sites/README.md", "48,400 t: all Rosignano soda-unit acid at one CO2 per equivalent"),
        ("effluent_derived", "../effluent_sites/derived.csv", "row rosignano_all_soda_unit_acid_one_to_one"),
        ("alkali_bound", "../alkali_bound/README.md", "sector ceilings and realistic readings"),
        ("alkali_csv", "../alkali_bound/bound.csv", "rows Rosignano documented acid; consent-held net 118,000"),
        ("buydown", "../buydown_e20/README.md", "floor definition, floor.csv, limits"),
        ("hub", "../hub_e20/floor.csv", "injection floor by size"),
        ("target20", "../target20/README.md", "summary under attack"))]
    write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], rows)


def main():
    for row in pools():
        print("pool |", row[0], "| staff struck", row[1], "| staff kept", row[2])
    ros = rosignano()
    for name, e, n, _ in ros:
        print("Rosignano |", name, "|", sig(e), "|", sig(n), "t/y")
    thr = threshold_check()
    for size, e, n, _ in thr:
        print("independent |", sig(size), "|", sig(e))
    liming()
    dilution()
    machine_floor()
    ledger(ros, thr)
    sources()


if __name__ == "__main__":
    main()
