#!/usr/bin/env python3
"""After unblinding: rerun the frozen model with the better supported inputs. Writes reconciled.csv.
Changes: capital charged at a flat 7.5 % of its value a year (study convention, not a 20-year annuity);
Blue Flint capital $60M [S operator]; Green Plains capture capital $130M [S CEO]; pipeline + storage fee
between the two notes' assumptions; new-site capture capital raised to match Green Plains. Nothing else."""
import csv, os, random
import fermentation as f

HERE = os.path.dirname(os.path.abspath(__file__))
f.crf = lambda r, n: r                                     # flat yearly charge
f.PLANTS["Blue Flint"]["cap"] = (60e6 * 1.00, 60e6 * 1.05, 60e6 * 1.10)
f.GP_CAP = 130e6
_tri, FEE, NEW = f.tri, (14, 27, 45), (90, 130, 165)
f.tri = lambda g, x: _tri(g, {(20, 32, 50): FEE, (75, 105, 135): NEW, (1.0, 1.1, 1.3): (1.0, 1.03, 1.1)}.get(x, x))


COLS = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")
ROUTE = "ethanol fermentation CO2, biogenic point source, not direct air capture"
CASES = [  # case, net factor, basis of the capital line, sources
 ("Red Trail / Gevo ND", 0.89, "capital reported in the audited 10-K; running costs assumed; tonnes reported", "rte10k22;payne;puro54;gevocall;dmr_rte"),
 ("Blue Flint", 0.90, "capital stated by the operator (about $60M); running costs assumed; tonnes from state reports seen in search excerpts only", "harvestone;bf23;dmr_bf"),
 ("ADM Decatur CCS2", 0.90, "DOE project value, share attributable assumed; running costs assumed; existing 1,000 t/d compressor not charged", "adm_netl;rite;adm_stmt"),
 ("Cardinal (Indiana)", 0.90, "capital is a developer figure seen in a search excerpt; permitted, no injection record", "cardinal_x"),
 ("case B: five on-site plants", 0.90, "three plants with reported capital plus PureField and Cardinal, whose capital is assumed", "rte10k22;harvestone;adm_netl;cardinal_x"),
 ("case C: Trailblazer shippers", 0.93, "capture capital from Green Plains, scaled to ADM Columbus; pipeline and storage fee is not public and is assumed", "gpre10k;gpre_ceo;sanchez;npc"),
 ("documented fleet (B + C)", 0.92, "as cases B and C", "as above"),
 ("2035 judgment: large on-site plant", 0.94, "PAPER CASE: no site documented; every line assumed", "netl22;npc;gpre_ceo"),
]


def write_tables(res):
    froz = {(r["case"], r["rate"]): r for r in csv.DictReader(open(os.path.join(HERE, "frozen.csv")))}
    with open(os.path.join(HERE, "ledger.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(COLS)
        for k, nf, miss, src in CASES:
            s = res[(k, 0.075)]
            w.writerow([ROUTE, "expected (E20), reconciled: " + k, "AI simulation on reported capital and assumed running costs", 2025,
                        f.sig(float(s["expected"]) * nf), nf, s["expected"], s["p10"], "A", s["mt"],
                        "capture skid; power; O&M; insurance and tax; wells and monitoring; closure and assurance; land; registry; outage",
                        miss + ". Much of this storage is also claimed as lower-carbon fuel", "compression, wells and running cost at 0.15-1 Mt/y", src, "D"])
    T = [  # quantity, theirs (biogenic_e20), better supported, why
     ("Red Trail / Gevo ND", 74, "tie", "same capital and tonnes; whole gap is flat 7.5 % charge against a 20-year annuity"),
     ("Blue Flint", 82, "theirs", "operator's $60M spent beats the $68.9M grant application budget used here"),
     ("ADM Decatur CCS2", 82, "neither", "research share of the $208M is assumed on both sides"),
     ("PureField (Kansas)", "", "neither", "no capital published"),
     ("Cardinal (Indiana)", "", "neither", "developer capital only; not in their plant list"),
     ("case B: five on-site plants", 81, "theirs for three plants", "their 81 is the three plants with reported capital; 66 with seven sites"),
     ("case C: Trailblazer shippers", 64, "between", "their $130M capture capital is better; their 12-35 fee has no source, nor has 20-50 here"),
     ("2035 judgment: large on-site plant", 30, "here, narrowly", "Green Plains spent about $151 per t/y on capture alone"),
    ]
    with open(os.path.join(HERE, "comparison.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["quantity", "other_note_expected", "frozen_here", "reconciled", "better_supported", "why"])
        for k, o, b, y in T:
            w.writerow([k, o, froz[(k, "0.075")]["expected"], res[(k, 0.075)]["expected"], b, y])


def main():
    rows = []
    for r, n in ((0.075, f.N), (0.05, 40_000), (0.125, 40_000)):
        res = f.simulate(r, n)
        g = random.Random(f.SEED)
        res["2035 judgment: large on-site plant"] = f.stats([f.floor(g, r) for _ in range(n)])
        for k, s in res.items():
            rows.append([k, r] + [f.sig(v) for v in s.values()]); head = list(s)
            print(r, f"{k:36s}", " ".join(f"{a}={f.sig(b)}" for a, b in s.items()))
    with open(os.path.join(HERE, "reconciled.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(["case", "yearly_capital_charge"] + head); w.writerows(rows)
    write_tables({(k[0], k[1]): dict(zip(head, k[2:])) for k in rows})
    c = f.common(f.Mode)
    for k in ("Red Trail / Gevo ND", "Blue Flint", "ADM Decatur CCS2"):
        L, t = f.plant(f.Mode, f.PLANTS[k], 0.075, c)
        print(k, {a: round(b / t, 1) for a, b in L.items()}, round(sum(L.values()) / t, 1))


if __name__ == "__main__":
    main()
