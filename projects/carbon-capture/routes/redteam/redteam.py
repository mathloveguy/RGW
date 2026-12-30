#!/usr/bin/env python3
"""Red-team attempts at <= $5 per net tonne. AI desk arithmetic; stdlib only.
Run: python3 -B redteam.py  (writes attempts.csv, ledger.csv, sources.csv beside itself)."""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
CO2_PER_BDT = 0.5 * 44 / 12          # carbon half of dry mass (Zeng 2008) [S, D]
ACRE_BDT = 13.5                      # bone-dry t of residue per acre (Frontiers 2024) [S, modeled there]
PILE = 311 / ACRE_BDT                # one machine piling pass, $/BDt [S, D]
BURN = 98 / ACRE_BDT                 # pile burning, $/BDt [S, D]; NOT credited in the headline
PILE_BURN_HIGH = 735 / ACRE_BDT      # interview mean, pile + burn [S, D]
ORE_LOAD_HAUL = 1.31                 # $/t at a large mine (sibling minerals/challenge notes) [N]
VOLUME_PENALTY = 6                   # spoil about 1.8 t/m3 loose, debris about 0.3 wet [A]
MINE_WET = ORE_LOAD_HAUL * VOLUME_PENALTY / 0.55     # $/BDt at 45% moisture [D on N, A]
OVERHEAD = 1.10

# Independent check: handling rebuilt from published machine rates (Forests 2018, 9(3) 121, Table 3), 2016 USD
SHORT = 0.907185                     # bone-dry short ton to tonne
DEFLATOR = 1.31                      # 2016 to 2025, GDP deflator (../basis) [N]
def load_haul(round_trip_km, place=0.0, kmh=15):   # distance, speed, placing [A]
    loader = 89.70 / 45.72           # grapple loader, $/h over bone-dry short tons per h [S]
    truck = 51.92 * (0.16 + round_trip_km / kmh) / 4.60    # 0.16 h load and unload, 4.60 per load [S]
    return ((loader + truck) / SHORT + place) * DEFLATOR
# Puro 2023 method, moist storage: 8.8% of carbon lost, half as methane, no oxidation credit [S]
PURO_KEEP, PURO_CH4 = 1 - 0.088, 0.088 * 0.5

# handling $/BDt; retention of carbon; share of carbon leaving as CH4; fuel t CO2e/BDt;
# $ per net t: registry fee, programme monitoring, engineering and permits
WOOD = {
  "A1 mine clearing debris into bottom of spoil": {
    "documented": dict(h=PILE_BURN_HIGH, keep=PURO_KEEP, ch4=PURO_CH4, fuel=0.06, fee=6.00, mon=6.0, eng=1.0),
    "central":    dict(h=MINE_WET,       keep=PURO_KEEP, ch4=PURO_CH4, fuel=0.05, fee=3.00, mon=3.0, eng=0.5),
    "favorable":  dict(h=load_haul(1), keep=0.95, ch4=0.001, fuel=0.02, fee=3.00, mon=1.0, eng=0.1)},
  "A2 slash piles buried beside the pile instead of burned": {
    "documented": dict(h=PILE_BURN_HIGH, keep=0.30, ch4=0.015, fuel=0.05, fee=6.00, mon=6.0, eng=2.0),
    "central":    dict(h=PILE + 5 * 3.0, keep=0.50, ch4=0.010, fuel=0.05, fee=6.00, mon=3.0, eng=1.0),
    "favorable":  dict(h=15.0,           keep=0.95, ch4=0.001, fuel=0.02, fee=1.02, mon=0.25, eng=0.1)},
}
# Attempt 1 favorable stack as first written, superseded by the check
A1_FIRST = dict(h=4.0, keep=0.95, ch4=0.001, fuel=0.02, fee=1.02, mon=0.25, eng=0.1)
BURN_CHAR = 0.03                     # share of carbon a burn would have left as char [A]
GWP_CH4 = 27.9                         # [A]

def net_per_bdt(c):
    stored = CO2_PER_BDT * (c["keep"] - BURN_CHAR)
    methane = 0.5 * c["ch4"] * 16 / 12 * GWP_CH4     # tonnes CO2e per BDt
    return stored - methane - c["fuel"]

def wood(c):
    n = net_per_bdt(c)
    lines = {"handling incl. machine capital, labor, maintenance": c["h"] / n,
             "overhead and insurance 10%": c["h"] * (OVERHEAD - 1) / n,
             "engineering, permits, closure": c["eng"],
             "programme monitoring": c["mon"],
             "registry and verification fee": c["fee"],
             "feedstock, land, water, consumables": 0.0}
    return n, lines

# Sargassum: 54.3 kg C per wet tonne (PMC8105394) [S]
# favorable: thesis "<$1/m3" over 0.3 wet t per m3 [A]; first written as if 1 m3 were 1 wet tonne
SARG_GROSS = 0.0543 * 44 / 12
SARG = {"documented": dict(cost=30.0, factor=0.10, fee=6.0, mon=5.0),
        "central":    dict(cost=100 * (1 / 8.18), factor=0.30, fee=3.0, mon=2.0),
        "favorable":  dict(cost=1.0 / 0.3, factor=0.70, fee=1.02, mon=0.25)}

def sarg(c):
    n = SARG_GROSS * c["factor"]
    return n, {"collect and sink, all-in per wet t": c["cost"] / n, "programme monitoring": c["mon"],
               "registry and verification fee": c["fee"]}

def results():
    for route, cases in WOOD.items():
        for case, c in cases.items():
            n, l = wood(c)
            yield route, case, n, l
    for case, c in SARG.items():
        n, l = sarg(c)
        yield "A3 Sargassum sunk where it floats", case, n, l

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

MISSING = ("NOT REMOVAL under the study's test (cleared stock not regrown because of the project; Puro v1.3 issues no credits "
           "for land-clearing biomass); no storage method accepts it (Isometric mine module bars open-pit operations; burial module "
           "needs a liner, dry wood, 10 ft above groundwater); backfill permit for woody material; durability and methane in "
           "spoil unmeasured; no named site; handling not measured at a mine; long-term liability; acid drainage")
HEADER = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
          "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
          "source_keys", "tag"]
META = {"A1": ("B assumed, not shown; none of it A", "under 1 if every tropical industrial mine took part; eligible part unknown",
               "not removal; no accepting method; then handling, fee and methane", "puro_bsc;puro_tsb;isometric_bfa;isometric_mines;isometric_burial;forests_rates;cfr_816_107;frontiers_pile"),
        "A2": ("B (class unproven)", "about 1-2 (assumed)", "machine time per dry tonne; decay in ordinary soil",
               "zeng2008;yao_persp;frontiers_pile"),
        "A3": ("B (assumed)", "not shown", "harvest cost per wet tonne; share of carbon that stays out of the air",
               "pmc_sargassum;mit_sargassum")}

def main():
    attempts, ledger = [], []
    for route, case, n, lines in results():
        total = sum(lines.values())
        for k, v in lines.items():
            attempts.append([route, case, k, round(v, 2)])
        attempts.append([route, case, "TOTAL per net t", round(total, 2)])
        dur, scale, bind, src = META[route[:2]]
        note = " (NOT REMOVAL; conditional cost)" if route.startswith("A1") else ""
        if total <= 5: note += " PAPER CASE"
        ledger.append(["redteam", route + ", " + case + note,
                       "AI calculation" + ("; PAPER CASE" if total <= 5 else ""), "mixed 2008-2025",
                       "", round(n / (SARG_GROSS if route.startswith("A3") else CO2_PER_BDT), 3), round(total, 1), "", dur, scale, "; ".join(lines),
                       MISSING if route.startswith("A1") else "land; permits; liability; site; field measurement",
                       bind, src, "D on S,N,A"])
        print(f"{route:58s} {case:11s} net/unit {n:5.3f}  ${total:8.2f}")
    n = net_per_bdt(A1_FIRST); total = sum(wood(A1_FIRST)[1].values())
    ledger.append(["redteam", "A1 favorable as first written: NOT REMOVAL, PAPER CASE, SUPERSEDED", "AI calculation; NOT REMOVAL; PAPER CASE",
                   "mixed 2008-2025", "", round(n / CO2_PER_BDT, 3), round(total, 1), "", META["A1"][0], "none",
                   "handling assumed at $4/BDt; fee of a registry that issues no credits for this feedstock; $0.25 monitoring",
                   MISSING, "superseded by the independent check", META["A1"][3], "A"])
    print(f"A1 favorable as first written (superseded): ${total:.2f}")
    write("attempts.csv", ["attempt", "case", "line", "usd_per_net_t"], attempts)
    write("ledger.csv", HEADER, ledger)

    a1 = WOOD["A1 mine clearing debris into bottom of spoil"]
    for case in ("central", "favorable"):
        c = a1[case]
        other = c["eng"] + c["mon"] + c["fee"]
        print(f"A1 {case}: handling that gives $5 = ${(5 - other) * net_per_bdt(c) / OVERHEAD:.2f}/BDt")
    print("handling at published rates, $/BDt 2025: no travel "
          f"{load_haul(0):.2f}; 1 km round trip {load_haul(1):.2f}; 4 km and $1 placing {load_haul(4, 1):.2f}")
    lim = lambda c: (5 - c["eng"] - c["mon"] - c["fee"]) * net_per_bdt(c) / OVERHEAD
    print(f"most handling allowed for $5: as first written {lim(A1_FIRST):.2f}; with a $3 fee {lim(dict(A1_FIRST, fee=3.0)):.2f}")
    print("first stack with a $3 fee only:", round(sum(wood(dict(A1_FIRST, fee=3.0))[1].values()), 2),
          "; with rebuilt handling only:", round(sum(wood(dict(A1_FIRST, h=load_haul(1)))[1].values()), 2))
    print(f"methane at Puro default: {0.5 * PURO_CH4 * 16 / 12 * GWP_CH4:.2f} t CO2e/BDt of {CO2_PER_BDT:.2f} t CO2 buried")
    print("A2 favorable with $1 monitoring and $3 fee:", round(sum(wood(dict(WOOD[list(WOOD)[1]]["favorable"], mon=1.0, fee=3.0))[1].values()), 2))
    for case, c in a1.items():
        print(f"A1 {case} with cancelled pile burn credited (separate column): "
              f"${sum(wood(c)[1].values()) - BURN * OVERHEAD / net_per_bdt(c):.2f}")
    ha = 3264 / 20 * 100                        # tropical mine forest loss, ha/y, 2000-2019 (Giljum 2022)
    mt = ha * 75 * net_per_bdt(a1["central"]) / 1e6   # 75 BDt/ha residue [A]
    print(f"A1 scale: {ha:.0f} ha/y, {mt:.2f} Mt/y if every tropical industrial mine took part")
    print(f"unit costs $/BDt: pile {PILE:.1f}, burn {BURN:.1f}, pile+burn high {PILE_BURN_HIGH:.1f}, mine load-haul {MINE_WET:.1f}")

    d = "2026-12-31"
    chk = "independent check: "
    write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [
        ["yao_persp", "https://par.nsf.gov/servlets/purl/10545037", "Perspective on Zeng 2024, full text via pdftotext: 3775-year log under 2 m of clay, loss up to 5%, $100-200/t now, $30-100 later", d, "opened"],
        ["zeng2008", "https://pmc.ncbi.nlm.nih.gov/articles/PMC2266747/", "costs $14/tCO2, 50% carbon, 0-3% landfill wood carbon as gas; through a page-summarizing tool", d, "opened"],
        ["frontiers_pile", "https://www.frontiersin.org/journals/forests-and-global-change/articles/10.3389/ffgc.2024.1496190/full", "piling $311/acre, burning $98, pile+burn $409-735, 13.5 BDt/acre (modeled), 1.15 M BDt/y on 11 forests; first 100k characters, tool-rendered", d, "opened"],
        ["va_816_107", "https://law.lis.virginia.gov/admincode/title4/agency25/chapter130/section816.107/", "(d): woody materials not buried in backfill unless the division determines stability is kept (steep-slope section)", d, "opened"],
        ["va_816_102", "https://law.lis.virginia.gov/admincode/title4/agency25/chapter130/section816.102/", "(f) 4 feet of cover over combustible materials", d, "opened"],
        ["cfr_816_89", "https://www.law.cornell.edu/cfr/text/30/816.89", "noncoal waste incl. lumber: designated disposal site; not in refuse piles", d, "opened"],
        ["isometric_bfa", "https://registry.isometric.com/module/biomass-feedstock-accounting", "SC1.3, SC2.2, residue definition; first 100k characters", d, "opened"],
        ["cape_york", "https://doi.org/10.1016/j.jenvman.2021.113014", "PubMed abstract: forest cleared for bauxite is typically windrowed and burnt", d, "opened"],
        ["giljum", "https://doi.org/10.1073/pnas.2118273119", "PubMed abstract: 3,264 km2 of tropical forest lost directly to industrial mining 2000-2019", d, "opened"],
        ["pmc_sargassum", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8105394", "54.3 kg C per wet tonne; wet:dry 8.18 (a benthic species)", d, "opened"],
        ["mit_sargassum", "https://dspace.mit.edu/entities/publication/95d7ea95-fcee-4fe2-bfb6-498a8fc5f119", "abstract: cleanup cost under $1/m3 (thesis claim)", d, "opened"],
        ["agu_sargassum", "https://agu.confex.com/agu/osm20/preliminaryview.cgi/Paper657230.html", "harvest under $100 per dry t: search summary only", d, "not_opened"],
        ["wvu_clearing", "https://fpj.kglmeridian.com/downloadpdf/view/journals/fpro/62/5/article-p359.pdf", "search summary: leftover wood on West Virginia mine sites typically piled and burned", d, "could_not_open"],
        ["usfs_80982", "https://research.fs.usda.gov/download/treesearch/80982.pdf", "403, not retried", d, "could_not_open"],
        ["nd_psc", "https://psc.nd.gov/docs/guidelines/coalmining/pmemo16%20_2006_changes.pdf", "earthmoving rates; connection timed out", d, "could_not_open"],
        ["puro_bsc", "https://7518557.fs1.hubspotusercontent-na1.net/hubfs/7518557/Clarification/Puro%20Biomass%20Sourcing%20Criteria%20v1.3.pdf", chk + "category P, land clearing biomass: 'shall not result in the issuance of CORCs'; called non-renewable; full text via pdftotext", d, "opened"],
        ["puro_tsb", "https://docs.google.com/document/d/1FQvNgp9jH2LHYsqPpj8otCU25FIfSXYtrfl0r2FPYdk/export?format=pdf", chk + "Terrestrial Storage of Biomass 2023 v1: category E; rules 4.3.4, 4.4.3, 6.5.2-6.5.9 (8.8% loss, 50% as methane, 0% oxidized, GWP 27.9)", d, "opened"],
        ["isometric_mines", "https://registry.isometric.com/module/biomass-storage-subsurface-mines/1.0", chk + "excluded: 'Open pit surface mining operations of any type'; 20-year monitoring", d, "opened"],
        ["isometric_burial", "https://registry.isometric.com/module/subsurface-biomass-storage", chk + "10 ft above groundwater; synthetic liner; 50 years of monitoring after closure", d, "opened"],
        ["forests_rates", "https://www.mdpi.com/1999-4907/9/3/121/html", chk + "Table 3: grapple loader $89.70/h, 45.72 bdt/h; dump truck $51.92/h, 4.60 bdt slash per load; 0.16 h to load and unload slash; 2016 prices", d, "opened"],
        ["cfr_816_107", "https://www.law.cornell.edu/cfr/text/30/816.107", chk + "(d): federal rule has the same woody-material bar on steep slopes; tool-rendered", d, "opened"],
        ["wang_landfill", "https://doi.org/10.1016/j.wasman.2013.07.009", chk + "PubMed abstract: cellulose plus hemicellulose loss 0-10% in most wood samples after 1.5-2.5 years, up to 38% in one board type", d, "opened"],
        ["anderson_2012", "https://research.fs.usda.gov/treesearch/42808", chk + "403; search summary only: slash forwarding $23.62 per bone-dry ton, roadside to loaded chip van", d, "could_not_open"],
    ])

if __name__ == "__main__":
    main()
