"""Gypsum on bauxite residue, priced per net tonne of CO2 from ambient air.
Standard library only. Run from this folder: python3 -B attempt.py
Tags: [S] source opened, [D] derived, [N] sibling note, [A] assumed."""
import csv

CO2_PER_GYPSUM = 44.0 / 172.2                     # t CO2 per t CaSO4.2H2O, one CO2 per Ca [D]
CASES = ("worst", "central", "best")
T_HA = 5868                                       # dry residue per hectare in one 0.6 m lift [N ../industrial]
# already = share of that calcite whose CO2 the soda would have taken from air without gypsum [S han for worst; A]
# ha = field work, $/ha per lift: 20 x 250, 10 x 200, 5 x 100 passes [N ../industrial]
# share of gypsum Ca that becomes calcite [A]; delivered gypsum $/t [S rij; best: load and haul only, N ../../challenge];
# kg CO2e per t gypsum delivered and worked in [S rij 40; A]; overhead [A]; residue Mt/y [N/S]; new uptake kg CO2 per t residue [N]
P = dict(
    worst=dict(eff=0.25, already=1.0, gyp=40.0, ha=5000, kg=45.0, ovh=0.20, mt=1.37, up=1.0),
    central=dict(eff=0.50, already=0.5, gyp=30.0, ha=2000, kg=42.0, ovh=0.15, mt=1.37, up=3.5),
    best=dict(eff=1.00, already=0.0, gyp=1.31, ha=500, kg=12.0, ovh=0.10, mt=3.6, up=5.7))
# in-place monitoring and registry, $/t at 100 kt/y, and fixed share [N replication/ancillary]
MRV = dict(worst=(31.0, 0.32), central=(14.4, 0.42), best=(8.3, 0.36))


def mrv(case, kt):
    base, fixed = MRV[case]                       # only the fixed share is rescaled below 100 kt/y
    return base * ((1 - fixed) + fixed * 100.0 / kt)


rows = []


def price(label, case, p, note):
    new = 1 - p["already"]
    if new <= 0:
        rows.append(dict(variant=label, case=case, t_gypsum_per_t_co2="", net_factor="", kt_net_per_y="0.00",
                         gypsum_and_work="", overhead="", monitoring_registry="", usd_per_net_t="no net removal", note=note))
        return
    g = 1 / (CO2_PER_GYPSUM * p["eff"] * new)     # t gypsum per gross t of additional CO2
    nf = 1 - g * p["kg"] / 1000
    kt = p["mt"] * p["up"] * new * nf
    work = p["ha"] / (T_HA * p["up"] / 1000 * new)     # $ per gross t of additional CO2
    supply = (g * p["gyp"] + work) / nf
    over = supply * p["ovh"]
    m = mrv(case, kt)
    rows.append(dict(variant=label, case=case, t_gypsum_per_t_co2=f"{g:.1f}", net_factor=f"{nf:.3f}",
                     kt_net_per_y=f"{kt:.2f}", gypsum_and_work=f"{supply:.1f}", overhead=f"{over:.1f}",
                     monitoring_registry=f"{m:.1f}", usd_per_net_t=f"{supply + over + m:.1f}", note=note))


NOTES = dict(worst="pore-water soda carbonates without gypsum, so nothing is added",
             central="half of the soda would carbonate anyway", best="none of the soda would carbonate anyway (generous)")
for c in CASES:
    price("gypsum spread on bauxite residue", c, P[c], NOTES[c])
price("test: central, none would carbonate anyway", "central", dict(P["central"], already=0.0), "the earlier generous counting")
price("test: worst inputs, none would carbonate anyway", "worst", dict(P["worst"], already=0.0), "the earlier generous counting")
price("test: best, half would carbonate anyway", "best", dict(P["best"], already=0.5), "")
price("test: best with US mine-gate gypsum price", "best", dict(P["best"], gyp=13.0, kg=40.0), "USGS 2024 $13/t, no haul added")
price("test: best with the industry paper's delivered price", "best", dict(P["best"], gyp=30.0, kg=40.0), "$30/t")
price("test: PAPER CASE gypsum and field work free", "best", dict(P["best"], gyp=0.0, ha=0, kg=0.0), "monitoring and registry only")

# Field record, Bray and others 2018 [S bray]: TIC 1.5 % in the top 10 cm of the treated plot, under 0.5 % untreated
lo, hi = [(1.5 - u) / 100 * 44 / 12 * 1000 for u in (0.5, 0.0)]     # kg CO2 per t residue, top 10 cm
cap = 30 * CO2_PER_GYPSUM                                           # 3 % gypsum worked into 30 cm
print(f"field gain top 10 cm {lo:.0f}-{hi:.0f} kg/t; over 30 cm {lo/3:.0f}-{hi/3:.0f}; gypsum can give at most {cap:.1f}")
print(f"ceiling per t gypsum {CO2_PER_GYPSUM*1000:.0f} kg CO2")

with open("results.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")
best = rows[2]["usd_per_net_t"]
with open("ledger.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(HEAD)
    for r in rows[:3]:
        nf = float(r["net_factor"] or 0)
        cost = r["usd_per_net_t"] if nf else ""   # empty: no net removal
        w.writerow(["redteam2/gypsum", f"{r['variant']}: {r['case']}" + ("" if nf else " (no net removal)"), "AI calculation", "2025, mixed inputs not restated",
                    f"{float(cost) * nf:.1f}" if nf else "", r["net_factor"], cost, best,
                    "A for calcite that stays", f"{float(r['kt_net_per_y']) / 1000:.5f}",
                    "gypsum; incorporation; emissions; overhead; monitoring and registry",
                    "soda lost to the refinery; sulfate drainage treatment; delay to the operator; no unfarmed or untreated site identified",
                    "no extra CO2 where the soda would carbonate anyway; gypsum mass; small scale",
                    "bray;rij;usgs;n_anc", "D on S, N and A"])
for r in rows:
    print(r["variant"], r["case"], r["kt_net_per_y"], r["gypsum_and_work"], r["monitoring_registry"], r["usd_per_net_t"], r["net_factor"])
