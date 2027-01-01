#!/usr/bin/env python3
"""Spare room in permitted CO2 injection wells, and pure biogenic CO2 near it. NOT direct air capture.
2025 USD per NET tonne, storage class A assumed. Standard library, deterministic, no network.
Imports ../biogenic_cut_e20 and ../hub_e20. Tags: [S] source read, [D] derived, [A] assumed or judged,
[U] seen only in a search summary or unchecked claim.

DESIGN, stated before computing:
 OWN  the well owner's own vented fermentation CO2, using installed equipment, up to the permitted rate.
 NEW  a third party's pure biogenic stream near a well with spare rate: new drying and compression (pipe)
      or liquefaction (truck), transport, a receiving station, added monitoring, upkeep, power.
 Two views. sunk_excluded: only what must newly be built and paid; no operator charge (none is published).
 everything: OWN = the plant's whole average; NEW = the same plus an assumed storage share per tonne that
 stands for the well's capital, monitoring, closure and margin.
 Expected (E20): owner's refusal is drawn; study spending before a refusal is counted."""
import csv, math, pathlib, random, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
for p in [HERE] + list(HERE.parents):
    for base in (p, p/"projects/carbon-capture/routes"):
        if (base/"biogenic_cut_e20/biogenic_cut_e20.py").exists(): sys.path.insert(0, str(base/"biogenic_cut_e20")); break
    else: continue
    break
import biogenic_cut_e20 as B
H = B.H
SEED, N, tri, CHG = 20261231, 200_000, H.tri, H.CHG

def extra(r):
    return dict(truck=tri(r, .10, .14, .30), road=tri(r, 1.2, 1.3, 1.5), recv=1e6*tri(r, 1.0, 2.5, 5.0),
                mon=1e6*tri(r, .05, .15, .5), study=1e6*tri(r, .05, .2, .6), yes=r.random(), lic=r.random(),
                share=tri(r, 6, 12, 30), shareIS=tri(r, 15, 25, 50), pCA=tri(r, 100, 150, 220), gCA=tri(r, .10, .25, .45),
                pCO=tri(r, 60, 80, 110), pIS=tri(r, 40, 60, 90), mmbtuK=1e6*tri(r, .55, .9, 1.1), mmbtuT=1e6*tri(r, 1.2, 2.0, 2.3),
                kg=tri(r, .026, .031, .035), grn=tri(r, .4, 1.0, 1.2), pek=1e3*tri(r, 250, 450, 600), sorpa=1e3*tri(r, 2.0, 3.0, 3.5),
                rt_cap=1e3*tri(r, 178, 182.5, 190), rt_act=1e3*tri(r, 165, 173, 178), rt_new=1e6*tri(r, 0, .3, 2),
                pkspare=1e3*tri(r, 300, 500, 700), life=r.random(), fr_cap=140e3, fr_plan=1e3*tri(r, 115, 127.8, 135), card=1e3*tri(r, 60, 124, 160))

def stream(w, x, q, km, mode, price, grid):
    """one new source of q t/y: lines and net tonnes. mode: 'pipe' or 'truck'."""
    truck = mode == "truck"
    t = q*(1-w["out"])
    kwh = w["liq"] if truck else w["gas"]
    cap = H.skid(q, truck)*w["R"]
    move = 0.0
    if truck:
        cap += x["recv"]*min(1.0, q/30e3)**.6                      # receiving tank and pump at the well, small loads pay less
        move = x["truck"]*km*x["road"]*t
    else:
        cap += w["conn"]*q/1.1e6 + km*x["road"]/1.3*1.2/1.609*(4 if q < 60e3 else 6 if q < 200e3 else 8)*w["pipe"]*H.cap25(2017)
    up = w["A"]*(q/H.ADM_TPY)**.6 + x["mon"]*min(1.0, q/30e3)**.5 + move
    nf = 1-kwh*grid/1000-w["other"]-(1e-4*km*x["road"] if truck else 0)
    return H.total(w, cap, t, kwh, price, grid, up, 0, None, 0, nf=nf)

# key: (host well, source, chance the owner takes it [A], mode, straight-line km [D, towns], [price key, grid key], storage share key)
NEW = {
 "CTV-Kern":   ("CTV 26R, Elk Hills CA", "dairy biogas upgrading, Kern clusters (2 hubs)", .35, "truck", 30, "pCA", "gCA", "share"),
 "CTV-Tulare": ("CTV 26R, Elk Hills CA", "dairy biogas upgrading, Tulare and Kings (4 hubs)", .35, "truck", 95, "pCA", "gCA", "share"),
 "CARD-GRE":   ("Cardinal, Union City IN", "ethanol fermentation, Greenville OH", .20, "pipe", 19, "pIN", "gE", "share"),
 "MARQ-PEK":   ("Marquis, Hennepin IL (not built)", "ethanol fermentation, Pekin IL", .07, "pipe", 79, "pIL", "gE", "share"),
 "CARB-SORPA": ("Carbfix, Hellisheidi (Iceland)", "SORPA biogas upgrading, Alfsnes", .50, "truck", 30, "pIS", None, "shareIS"),
}
def volumes(k, w, x):
    """(number of separate sources, tonnes a year each, chance the CO2 is physically free to take)."""
    if k == "CTV-Kern": return 2, x["mmbtuK"]*x["kg"]/2, 1.0
    if k == "CTV-Tulare": return 4, x["mmbtuT"]*x["kg"]/4, 1.0
    if k == "CARD-GRE": return 1, x["card"], .4                 # Andersons says its CO2 is sold to a merchant [U]
    if k == "MARQ-PEK": return 1, min(x["pek"], x["pkspare"]), .6                  # Alto signed with another storage developer [U]
    return 1, x["sorpa"], 1.0

def new_case(k, w, x):
    host, src, P, mode, km, pk, gk, sk = NEW[k]
    n, q, free = volumes(k, w, x)
    price = x[pk] if pk in x else w[pk]
    grid = .01 if gk is None else (x[gk] if gk in x else w[gk])
    site_ok = x["lic"] < (.8 if k.startswith("CTV") else .85 if k.startswith("MARQ") else 1.0)  # CTV county approval set aside [S]; Marquis appeal [A]
    if not (x["yes"] < P*free and site_ok):
        return CHG*x["study"], 0.0, 0.0, 0.0, 0.0
    L, t = stream(w, x, q, km, mode, price, grid)
    if k.startswith("MARQ") and x["life"] < .25: L[0] *= (1.075**6/(1.075**6-1))      # 6-year permit not extended: new capital back in 6 years
    c = sum(L)*n; net = t*n
    gross = q*(1-w["out"])*n
    return c + CHG*x["study"], c + CHG*x["study"] + x[sk]*gross, net, c, net

def own_case(k, w, x):
    """increment into installed equipment: (added yearly cost, added net tonnes)."""
    # Checker, 1 Jan 2027: same lines as the ADM step in biogenic_cut_e20, i.e. whole-plant running cost after less before, capital
    # already spent left out. (The first version used a quarter of ADM's upkeep per tonne and no added injection or monitoring cost.)
    a, c, price, grid, fee = (x["rt_act"], x["rt_cap"], w["pND"], w["gW"], .08) if k == "RT" else (x["fr_plan"], x["fr_cap"], x["pCO"], w["gW"], 0)
    run = lambda t, cap: H.total(w, cap, t, w["liq"], price, grid, w["A"]*(t/H.ADM_TPY)**.6, (t/H.ADM_TPY)**.3, None, fee)
    t0 = a*(1-w["out"]); t1 = max(a, c)*(1-w["out"])
    L1, n1 = run(t1, x["rt_new"]); L0, n0 = run(t0, 0.0)
    return sum(L1)-sum(L0), n1-n0

# Checker: Front Range's permit caps the life total at 1,540,000 t, which is its own plan (127,800 t a year for 12 years) [S].
# Topping up fills the well sooner and adds nothing, so it counts as zero supply.
NO_ADDED = {"FR"}
CLASS = {"CTV-Kern": "B (determination covers 100 years; A plausible, not shown)", "CTV-Tulare": "B (determination covers 100 years; A plausible, not shown)",
         "CARB-SORPA": "A (carbonate minerals)"}

def frontrange_full(w, x):
    t = x["fr_plan"]*(1-w["out"])
    cap = H.skid(x["fr_plan"], True)*w["R"] + .6*H.WELLSET*w["wells"] + w["mva"] + w["conn"]*x["fr_plan"]/1.1e6
    up = w["A"]*(t/H.ADM_TPY)**.6
    return H.total(w, cap, t, w["liq"], x["pCO"], w["gW"], up, (t/H.ADM_TPY)**.3, None, 0)

def sig(v): return H.sig(v)
def out(name, head, rows):
    with open(HERE/name, "w", newline="") as fh:
        o = csv.writer(fh, lineterminator="\n"); o.writerow(head); o.writerows(rows)

OWN = {"ADM": ("ADM, Decatur IL", "own fermentation CO2 (collection to be built)", .40),
       "RT": ("Gevo (ex Red Trail), Richardton ND", "own fermentation CO2", .50),
       "FR": ("Front Range, Windsor CO", "own fermentation CO2", .40)}

def main():
    r, r2 = random.Random(SEED), random.Random(SEED+7)
    A = {k: [0.0]*6 for k in list(OWN)+list(NEW)}                # ce, ne(sunk excl) | ca, na(everything) | works c,n
    draws = {k: [[], []] for k in A}
    for i in range(N):
        w = B.draws(r); x = extra(r2)
        Lf, nf = B.adm_full(w); Lb, nb = H.adm(w)
        dc, dn = sum(Lf)-sum(Lb), nf-nb
        rt_c, rt_n = own_case("RT", w, x); fr_c, fr_n = own_case("FR", w, x)
        Lr, nr = H.redtrail(w); Lx, nx = frontrange_full(w, x)
        for k, se, ev in (("ADM", (dc, dn), (sum(Lf), nf)), ("RT", (rt_c, rt_n), (sum(Lr), nr)), ("FR", (fr_c, fr_n), (sum(Lx), nx))):
            a = A[k]; a[0] += se[0]; a[1] += se[1]; a[2] += ev[0]; a[3] += ev[1]
            draws[k][0].append(se); draws[k][1].append(ev)
            if se[1] > 0: a[4] += se[0]; a[5] += se[1]
        for k in NEW:
            ce, ca, net, wc, wn = new_case(k, w, x)
            a = A[k]; a[0] += ce; a[1] += net; a[2] += ca; a[3] += net; a[4] += wc; a[5] += wn
            draws[k][0].append((ce, net)); draws[k][1].append((ca, net))
    res = {}
    for k in A:
        a = A[k]
        d = {}
        for j, view in enumerate(("sunk_excluded", "everything")):
            per = sorted((c/n if n > 0 else math.inf) for c, n in draws[k][j])
            d[view] = (a[2*j]/a[2*j+1], per[N//10], per[N//2], per[9*N//10])
        live = sum(1 for _, n in draws[k][0] if n > 0)/N
        d["live"] = live
        P = OWN[k][2] if k in OWN else NEW[k][2]
        d["mt_if"] = a[1]/N/1e6/(1.0 if k in OWN else P)            # if the owner agrees
        if k in NO_ADDED: d["mt_if"] = 0.0
        d["mt"] = d["mt_if"]*P                                      # weighted by the judged chance
        d["works"] = a[4]/a[5] if a[5] else None
        res[k] = d
    meta = {k: (OWN[k][0], OWN[k][1], OWN[k][2], "own", 0) for k in OWN}
    meta.update({k: (NEW[k][0], NEW[k][1], NEW[k][2], NEW[k][3], NEW[k][4]) for k in NEW})
    rows = []
    for k in res:
        h, s, P, mode, km = meta[k]; d = res[k]
        for view in ("sunk_excluded", "everything"):
            e, p10, med, p90 = d[view]
            rows.append([k, h, s, view, sig(e), sig(p10), sig(med), sig(p90), "%.4f" % d["mt_if"], "%.4f" % d["mt"], P, mode, km])
    out("steps.csv", ["key", "well", "source", "view", "expected_usd_per_added_net_t", "p10", "median", "p90", "net_Mt_per_yr_if_owner_agrees",
                      "net_Mt_per_yr_chance_weighted", "owner_chance_judged", "mode", "straight_km"], rows)
    sup = []
    for view in ("sunk_excluded", "everything"):
        for lim in (20, 25, 30, 40, 50, 60, 75, 100, 150):
            m = [k for k in res if res[k][view][0] <= lim and k not in NO_ADDED]
            sup.append([view, lim, "%.3f" % sum(res[k]["mt_if"] for k in m), "%.3f" % sum(res[k]["mt"] for k in m), " ".join(m) or "none"])
    out("supply.csv", ["view", "expected_cost_at_or_below", "net_Mt_if_all_owners_agree", "net_Mt_weighted_by_chance", "members"], sup)
    # operator's charge sensitivity (none is published)
    out("charge.csv", ["key", "sunk_excluded_no_charge", "with_10_per_t_charge", "with_20_per_t_charge"],
        [[k, sig(res[k]["sunk_excluded"][0]), sig(res[k]["sunk_excluded"][0]+10/.93), sig(res[k]["sunk_excluded"][0]+20/.93)] for k in NEW])
    floors(res)
    sites()
    cols = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    route = "fermentation or biogas CO2 into spare permitted injection wells (biogenic point source, not direct air capture)"
    led = []
    for k in res:
        h, s, P, mode, km = meta[k]; d = res[k]
        for view in ("sunk_excluded", "everything"):
            note = ("sunk capital EXCLUDED, not comparable with the every-cost target; " if view == "sunk_excluded" else "")
            led.append([route, "expected (E20) %s added tonnes, %s" % (k, view), "AI Monte Carlo on reported and assumed inputs", 2025, "", "",
                        sig(d[view][0]), sig(d[view][1]), CLASS.get(k, "A (assumed)"), "%.4f" % d["mt_if"],
                        "new equipment; power; upkeep; transport; monitoring; registry; study spending" + ("" if view == "sunk_excluded" else "; storage share or whole plant"),
                        "PAPER CASE: " + note + ("permit life total leaves NO added tonnes; " if k in NO_ADDED else "") + "nobody asked; no such delivery operates; owner's charge unpublished",
                        "spare rate; source near the well; owner's consent", "sources.csv", "D on A"])
    out("ledger.csv", cols, led)
    for k in res:
        d = res[k]
        print(k, "excl %s (%s-%s)" % tuple(map(sig, (d["sunk_excluded"][0], d["sunk_excluded"][1], d["sunk_excluded"][3]))), "all %s (%s-%s)" % tuple(map(sig, (d["everything"][0], d["everything"][1], d["everything"][3]))), "Mt_if %.4f Mt %.4f" % (d["mt_if"], d["mt"]), "works", sig(d["works"]) if d["works"] else "")

def floors(res):
    """every input at its best end for the new streams, with the owner agreeing; ADM and top-ups from their own inputs at best."""
    wf = B.floor_world(random.Random(SEED+1)); r = random.Random(SEED+2); x = extra(r)
    x.update(truck=.10, road=1.2, recv=1e6, mon=.05e6, study=0, share=6, shareIS=15, pCA=100, gCA=.10, pCO=60, pIS=40,
             mmbtuK=1.1e6, mmbtuT=2.3e6, kg=.035, pek=600e3, pkspare=700e3, sorpa=3.5e3, card=160e3, life=1.0)
    rows = []
    y = dict(x, rt_cap=190e3, rt_act=165e3, rt_new=0, fr_plan=115e3); w = dict(wf, pND=60, out=0, A=1.4e6, reg=.5)
    for k in ("ADM", "RT", "FR"):
        if k == "ADM":
            full, base = B.adm_full(dict(wf), e=.3), H.adm(dict(wf)); f = (sum(full[0])-sum(base[0]))/(full[1]-base[1])
        else:
            c, n = own_case(k, w, y); f = c/n
        rows.append([k, sig(f), "not computed", sig(res[k]["works"]), sig(res[k]["sunk_excluded"][0])])
    for k in NEW:
        host, src, P, mode, km, pk, gk, sk = NEW[k]; n, q, free = volumes(k, wf, x)
        price = x[pk] if pk in x else wf[pk]; grid = .01 if gk is None else (x[gk] if gk in x else wf[gk])
        L, t = stream(wf, x, q, km, mode, price, grid)
        rows.append([k, sig(sum(L)/t), sig(sum(L)/t + x[sk]*q/t), sig(res[k]["works"]), sig(res[k]["sunk_excluded"][0])])
    out("floors.csv", ["key", "floor_sunk_excluded", "floor_everything", "if_it_works_sunk_excluded", "expected_sunk_excluded"], rows)

# ------------------------------------------------ the sites (documented figures; spare = permit or design rate less latest actual)
def sites():
    head = ["site", "country_state", "status_1Jan2027", "permitted_or_design_Mt_per_yr", "latest_actual_Mt_per_yr", "spare_Mt_per_yr", "pure_biogenic_CO2_venting_nearby", "owner_takes_third_party_CO2_judged", "tag", "settling_document"]
    R = [
     ["ADM Decatur CCS#2", "US IL", "injecting; restarted Aug 2025", "permit rate not read; compression 1.0", "about 0.52-0.53", "0.10 expected (half the draws nothing)", "its own plant; uncaptured amount not documented", "0.40 for its own top-up", "S/D on A", "ADM: 2026 capture and vented tonnes; CCS#2 permit rate"],
     ["Gevo (Red Trail) Richardton", "US ND", "injecting since 2022", "0.18 (planned); 0.1825 in a database", "0.173 (2025)", "0.007-0.01", "its own plant only (about 0.18 made in all at 64M gallons)", "0.05", "U", "ND monthly CO2 volume report (did not load)"],
     ["Blue Flint Underwood", "US ND", "injecting since 2023", "0.20-0.22 (press/nameplate)", "not read", "not known", "none found", "0.05", "U", "ND monthly CO2 volume report (did not load)"],
     ["Great Plains (Dakota Gasification) Beulah", "US ND", "injecting since 2024; fossil host", "2.25 expected capture", "over 2 Mt in total since Feb 2024", "about 1 (derived, weak)", "none unstored within 100 km found", "0.10", "D on U", "permit 29450 maximum and volume report"],
     ["PureField Russell", "US KS", "injecting since Apr 2026", "0.15", "new", "0; plant makes about the permit rate", "none looked for beyond own plant", "0.05", "U", "first annual report"],
     ["Front Range Windsor", "US CO", "final permit July 2026; approved to start injecting, start not confirmed", "0.14 in any 12 months; 1.54 Mt in all", "no record yet; plan 0.128", "0 over the permit life (0.012 a year, ending sooner)", "permit limits CO2 to Front Range Energy: third party barred", "0 without a permit change", "S", "EPA final permit (read)"],
     ["CTV I 26R Elk Hills", "US CA", "injecting since May 2026, 1 of 4 wells authorized; county approval set aside Nov 2026", "1.46", "source capped at 0.2", "about 1.26", "dairy biogas upgrading about 0.09 Mt within 100 km; Pixley ethanol CO2 already sold", "0.35", "S/U", "court outcome and a published third-party tariff"],
     ["Cardinal / One Carbon Union City", "US IN", "permit 2026; injection not confirmed", "0.45", "0", "about 0.12 beside own plant", "Greenville ethanol, 19 km (CO2 reported sold)", "0.20", "S/D", "Andersons CO2 supply contract term"],
     ["Marquis Hennepin", "US IL", "permit issued, appealed; not built", "about 1.5 (9 Mt in 6 years)", "0", "about 0.5 beside own plant", "Pekin ethanol about 0.6 Mt made, 79 km", "0.07", "S/U", "appeal decision; Vault permit for Pekin"],
     ["Wabash West Terre Haute", "US IN", "permit 2024; wells not built", "1.67", "0", "all, until ammonia runs", "none found nearby", "0.05", "U", "well construction report"],
     ["Tallgrass Eastern Wyoming hub", "US WY", "injecting Nebraska ethanol since late 2025", "not read", "not read", "large (open season)", "ethanol plants along the Trailblazer pipeline, priced in hub_e20", "0.80 for a pipeline shipper", "U", "open-season terms with a tariff"],
     ["Frontier Sweetwater", "US WY", "permits 2023; not injecting", "not read", "0", "all", "none found nearby", "0.80", "U", "first injection authorization"],
     ["Louisiana hubs (Hackberry, Onstream and others); ExxonMobil NG3", "US LA", "permits; ExxonMobil CO2 now goes to oil recovery", "2.0 (Hackberry)", "0 in Class VI", "all", "none found", "merchant", "U", "state permit status table"],
     ["Oxy Stratos and other Texas wells", "US TX", "permitted; injection not confirmed", "not read", "0 confirmed", "not known", "none found within 100 km", "0.10", "U", "first injection notice"],
     ["Other North Dakota permits (Project Tundra, DCC fields)", "US ND", "permitted, not built", "not read", "0", "all", "none unstored found nearby", "0.05", "U", "Industrial Commission orders"],
     ["Quest", "Canada AB", "injecting since 2015", "about 1.2 (1.08 design capture)", "Alberta total 0.9 (2025)", "0.1-0.3", "none found nearby", "0.05", "D on U", "Quest 2025 annual report"],
     ["Aquistore", "Canada SK", "injecting", "0.365", "about 0.06 (0.62 Mt since 2015)", "about 0.3", "none found within 100 km", "0.20", "D on U", "PTRC 2025 volumes"],
     ["Northern Lights Oygarden", "Norway", "operating; sells storage", "1.5 (over 5 by 2028)", "not read", "not published", "Norwegian biogas CO2 already trucked in", "merchant; full price", "U", "a published tariff"],
     ["Carbfix Hellisheidi", "Iceland", "operating", "0.106 in a draft permit (by source)", "about 0.019 geothermal plus air capture", "on paper about 0.07", "SORPA biogas, about 0.0035 Mt, 30 km", "0.50", "U", "final permit source list"],
     ["Moomba", "Australia SA", "injecting since 2024", "1.7", "about 1.0 (2024/25)", "about 0.7", "none (remote)", "0.30", "U", "a third-party tariff"],
     ["Greensand Nini", "Denmark", "first phase starting", "0.4", "not confirmed", "not known", "Danish biomethane, already contracted", "merchant", "U", "first injection report"],
     ["Ravenna phase 1", "Italy", "injection reported ended Aug 2025", "0.025", "0", "0.025 if reopened", "biomethane plants in the province, not surveyed", "0.03", "U", "Eni statement on status"],
     ["FS Lucas do Rio Verde", "Brazil MT", "built, not licensed (biogenic_cut_e20)", "0.42", "0", "not applicable", "own plant", "0.05", "U", "operating licence"],
    ]
    out("sites.csv", head, R)
    sources()

def sources():
    S = []
    def P(u, t, st="search summary"): S.append([u, t, "2027-01-01", st])
    P("https://ww2.arb.ca.gov/sites/default/files/2026-12/CTV%20I%2026R%20Initial%20Determination_1.pdf", "CTV 26R: 1 of 4 wells authorized 20 May 2026; source up to 200,000 t/y; Kern approval set aside 2 Nov 2026", "read")
    P("https://www.epa.gov/system/files/documents/2026-08/western_co62455-12770-front-range-storage-complex_final_permit_attachments.pdf", "140,000 t in any 12 months; 1,540,000 t life; Front Range Energy CO2 only", "read")
    P("https://www.everycrsreport.com/files/2026-10-19_R48033_44545d2f154aa520e6e6e26e080b91c450d0104e.html", "at least 13 EPA-permitted wells at 8 projects in CA, CO, IL, IN, KS; no project list", "read")
    P("https://www.congress.gov/crs_external_products/R/PDF/R48033/R48033.6.pdf", "same report, text extracted", "read")
    P("https://www.calbioenergy.com/solutions", "MMBtu a year by dairy cluster (identical figures look like placeholders)", "read through a page tool; labels ambiguous")
    P("https://bizwest.com/2024/08/23/front-range-energy-ethanol-plant-moves-toward-zero-carbon-future", "48 million gallons; about 127,800 t/y planned")
    P("https://www.epa.gov/newsreleases/epa-issues-class-vi-well-permit-purefield-carbon-capture-kansas", "150,000 t/y; injection from April 2026")
    P("https://finance.yahoo.com/news/gevo-gevo-q4-2025-earnings-231432707.html", "checker opened: 173,000 t stored in 2025; plan to raise to at least 200,000 t a year with more ethanol; no vented tonnage", "read")
    P("https://epa.gov/system/files/documents/2022-04/rtedecision.pdf", "checker: Red Trail emits about 180,000 t a year of fermentation CO2 at 64 million gallons and plans to store 180,000 t a year for 20 years", "read")
    P("https://carbonstorage.io/storage/richardton-ethanol-broom-creek", "checker: 182,500 t a year, 3.65 Mt in all; no origin given", "read")
    P("https://www.epa.gov/system/files/documents/2026-03/co62455-12770-front-range-storage-complex_fact-sheet.pdf", "checker: 127,800 t a year for 12 years, 1.54 Mt in all", "read")
    P("https://www.epa.gov/system/files/documents/2026-08/co62455_12770_css-response-to-comments.pdf", "checker: yearly cap raised about 10% for uncertain CO2 supply and possible growth; life total unchanged", "read")
    P("https://www.kunc.org/regional-news/2026-10-29/colorado-now-has-the-authority-to-greenlight-injecting-carbon-dioxide-underground", "checker: approval to start injecting, October 2026; start not stated", "read")
    P("https://www.ndenergy.org/Newsletter/Bucket-Brigade/North-Dakota-Has-Rare-Earth-Potential", "cumulative North Dakota tonnes, undated")
    P("https://dakotagas.com/news-center/basin-today-stories/1-million-metric-tons-of-co2-captured-and-sequestered-at-Dakota-Gas", "up to 2.25 Mt/y expected capture")
    P("https://www.andersonsinc.com/products-services/renewables/ethanol/", "ethanol CO2 supplied to a liquid CO2 and dry ice firm; plant not named")
    P("https://www.morningstar.com/news/globe-newswire/9870489/alto-ingredients-inc-reports-third-quarter-2026-results", "Pekin: about 600,000 t/y CO2 and a Vault storage agreement (from results of this search)")
    P("https://www.areadevelopment.com/newsitems/5-20-2015/air-liquide-industrial-tulare-county-california676562.shtml", "Air Liquide 450 ton/day liquefier takes Calgren Pixley CO2")
    P("https://crc.gcs-web.com/carbon-terravault/vaults/CTVI-26R", "1.46 Mt/y, up to 38 Mt")
    P("https://ptrc.ca/aquistore", "over 620,000 t stored; surplus CO2 only")
    P("https://carbonstorage.io/storage/aquistore", "365,000 t/y permitted")
    P("https://www.alberta.ca/carbon-capture-utilization-and-storage-development-and-innovation", "Quest design capture 1.08 Mt/y")
    P("https://www.aer.ca/node/4147", "Alberta 0.9 Mt stored in 2025")
    P("https://finance.yahoo.com/sectors/energy/articles/santos-ccs-project-stores-2-012422075.html", "Moomba 2 Mt in about 18 months; up to 1.7 Mt/y")
    P("https://norlights.com/wp-content/uploads/2026/06/NLJV-Website-Commercial-Principles.pdf", "no price published")
    P("https://ust.is/library/sida/atvinnulif/starfsleyfi-og-eftirlitsskyrslur/Final-Draft%20permit%20Carbfix%20hf-%20storage%20of%20carbon%20dioxide%20at%20Hellishei%C3%B0i-%20revised%20version%20may%202024.pdf", "draft caps 47,000 + 44,000 + 15,000 t/y")
    P("https://fundur.reykjavik.is/sites/default/files/agenda-items/tilraunafongun_og_tilraunaforgun_a_allt_ad_3500_tonnum_af_co2_a_ari_fra_gashreinsistod_sorpu_i_alfsnesi.pdf", "SORPA: trial for up to 3,500 t/y")
    P("https://www.rsc.org/suppdata/d5/se/d5se01283j/d5se01283j7.pdf", "truck about EUR 0.103 per t-km")
    P("https://bioplasticsnews.com/2026/12/04/eni-snam-ravenna-ccs-state-supported-co2-monopoly/", "Ravenna phase 1 injection ended Aug 2025")
    P("https://www.gasworld.com/story/us-approves-tallgrass-energy-co2-storage-plan-for-wyoming/2155567.article/", "Eastern Wyoming hub takes third-party CO2")
    P("https://www.dce.louisiana.gov/assets/OPC-ClassVI/Louisiana-Class-VI-Permit-Status.pdf", "Louisiana permit status")
    P("https://ammoniaenergy.org/articles/wabash-valley-resources-granted-class-vi-license-for-ccs-ammonia-production", "Wabash 1.67 Mt/y for 12 years")
    P("https://www.eenews.net/articles/worlds-largest-carbon-removal-plant-to-open-at-the-end-of-2026/", "Stratos injection not confirmed")
    P("https://www.socalgas.com/sustainability/renewable-gas/rng-success-stories/calbio", "403", "could not open")
    P("https://www.dmr.nd.gov/dmr/sites/default/files/documents/Oil-and-Gas/ClassVI/CO2Reporting/WebsiteCO2VolumeReportingBlueFlint.pdf", "timed out", "could not open")
    P("https://www.dmr.nd.gov/dmr/sites/default/files/documents/Oil-and-Gas/ClassVI/CO2Reporting/WebsiteCO2VolumeReportingRedTrail.pdf", "timed out", "could not open")
    P("https://www.dmr.nd.gov/dmr/sites/default/files/documents/Oil-and-Gas/ClassVI/CO2Reporting/WebsiteCO2VolumeReportingDGC.pdf", "timed out", "could not open")
    P("https://www.dmr.nd.gov/dmr/ClassVI", "timed out (and /dmr/oilgas/ClassVI)", "could not open")
    P("../biogenic_cut_e20/", "functions and inputs imported; its sources.csv applies", "sibling note")
    P("../hub_e20/", "functions and inputs imported; its sources.csv applies", "sibling note")
    out("sources.csv", ["url", "what_was_read", "date_opened", "status"], S)

if __name__ == "__main__":
    main()
