#!/usr/bin/env python3
"""Cost-cutting study: cheapest real stored fermentation CO2 (biogenic point source, NOT direct air capture).
2025 USD per NET tonne, storage class A. Standard library, deterministic, no network. Reuses ../hub_e20.
Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] search excerpt or summary only, [N] sibling note.

DESIGNS, stated before computing:
 F  FS Lucas do Rio Verde (Brazil): on-site capture, compression and injection, built (99% on 1 Oct 2026), not yet licensed.
 A  ADM Decatur: the extra fermentation tonnes into the already permitted well (hub_e20 design 5 minus as-built).
 M  Marquis: hub_e20 design 3 (the author counted the permit as granted; the checker restored the 15% chance that the appeal succeeds).
 C  Cardinal (Union City IN): permitted well, with the announced investment ("more than $60 million") as capital.
 N  Neighbour's CO2 (Greenville OH, 19 km) into Cardinal's spare permitted rate.
Each is given with sunk capital INCLUDED and EXCLUDED."""
import csv, math, pathlib, random, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
for p in [HERE] + list(HERE.parents):
    for c in (p/"hub_e20", p/"projects/carbon-capture/routes/hub_e20"):
        if (c/"hub_e20.py").exists(): sys.path.insert(0, str(c)); break
    else: continue
    break
import hub_e20 as H
SEED, N, tri = 20261231, 200_000, H.tri
G, CHG, ADM = H.G, H.CHG, H.ADM_TPY
FS_CAP_BRL = 552e6          # [U] press report of company figure (R$552M; R$560M in a later interview)
FS_TPY = 423_000            # [S] environmental report and BNDES coverage
OCP_CAP = 60e6              # [S] Vault announcement as reprinted: "more than $60 million"; permit 450,000 t/y
OCP_MAX = 450_000

def draws(r):
    w = H.world(r)
    w.update(fx=tri(r, 5.0, 5.4, 5.9), pBR=tri(r, 35, 55, 90), gBR=tri(r, .05, .15, .45), fsP=r.random(), fsRes=r.random(),
             fsD=tri(r, .1, .7, 2.5), fsCap=tri(r, 1.0, 1.01, 1.15), ocp=1e6*tri(r, 60, 70, 95))
    return w

def fs(w, ok=None):
    cap = FS_CAP_BRL*w["fsCap"]/w["fx"]*(1+CHG)**w["fsD"]
    allowed = (w["fsP"] < .92 and w["fsRes"] < .95) if ok is None else ok   # [A] licence 0.92, reservoir performs 0.95
    if not allowed:
        L = [0.0]*len(H.LINES); L[0] = CHG*cap; return L, 0.0
    t = FS_TPY*w["u"]*(1-w["out"])
    return H.total(w, cap, t, w["gas"], w["pBR"], w["gBR"], w["A"]*(t/ADM)**.6, (t/ADM)**.3, None, 0)
def adm_full(w, miss=.5, e=.6):
    """Checker, 1 Jan 2027: the higher rate fails in `miss` of draws (was .25) because ADM's own 2025 estimate of lost storage
    (450,000 t in about 10 months, 0.53 Mt/y) is no higher than today's rate; added upkeep scales at e = .6 as elsewhere here (was .3)."""
    v = dict(w, x=1.0)
    if w["x"] <= miss: v["more"] = 0.0
    L, n = H.adm(v, full=True)
    L[2] = w["A"]*(w["adm_t"]/ADM)**.3*(max(w["adm_t"], v["more"])/w["adm_t"])**e
    return L, n
def marquis(w, life6=.25, granted=False):
    """Checker: the pending appeal is weighted (15% loss, as in hub_e20); granted=True counts the permit as final."""
    g = w["grant"]
    if granted: w["grant"] = 0.0
    o = H.marquis(w, life6=life6); w["grant"] = g
    return o
def card_t(w): return min(135*G*w["u"]*(1-w["out"]), OCP_MAX)
def cardinal(w):
    t = card_t(w)
    return H.total(w, w["ocp"], t, w["gas"], w["pIN"], w["gE"], w["A"]*(t/ADM)**.6, (t/ADM)**.3, None, 0)
def neighbour(w):
    """increment only: the neighbour's own skid, pipe and running cost; Cardinal's well and monitoring are sunk."""
    q = max(0.0, min(OCP_MAX-card_t(w), 150*G*w["sell"]*w["u"]*(1-w["out"])))
    if q <= 0: return [0.0]*len(H.LINES), 0.0
    cap = H.skid(q)*w["R"] + w["conn"]*q/1.1e6 + H.D_GRE*1.2/1.609*6*w["pipe"]*H.cap25(2017)
    return H.total(w, cap, q, w["gas"], w["pIN"], w["gE"], w["A"]*(q/ADM)**.6, 0, None, 0)

def floor_world(r):
    ws = [draws(r) for _ in range(20000)]
    w = {k: sum(x[k] for x in ws)/len(ws) for k in ws[0]}
    w.update(gas=100, ins=.005, reg=.5, store=.8, closure=7e6, assure=.1e6, rem=.0002e6, land=.25, other=.005, A=1.4e6,
             out=0, u=.93, R=1.3, pIL=60, pIN=65, gE=.30, pBR=35, gBR=.05, fx=5.9, fsCap=1.0, fsD=.1, ocp=60e6,
             addcap=2e6, more=950e3, x=1.0, adm_t=420e3, rep=3e6, old=1.0, idxA=H.cap25(2015), conn=1e6, sell=.9, pipe=51e3,
             site=5e6, mva=2e6, wells=.6, ext=1.0)
    return w

cost = lambda L, n: sum(L)/n
_BASECAP = [0.0]
def lines_base_cap(): return _BASECAP[0]
def sig(v): return H.sig(v)
def out(name, head, rows): 
    with open(HERE/name, "w", newline="") as fh:
        x = csv.writer(fh, lineterminator="\n"); x.writerow(head); x.writerows(rows)

def main():
    r = random.Random(SEED)
    K = ["F", "A", "M", "C", "N", "RT", "BF"]
    cst = {k: [] for k in K}; net = {k: [] for k in K}; sunk = {k: 0.0 for k in K}; lines = {k: [0.0]*len(H.LINES) for k in K}
    works = {k: [0.0, 0.0] for k in K}
    base_c = []; base_n = []; base_cap = 0.0; Nc = []; Nn = []; Fx = [0.0, 0.0]; Mx = [0.0, 0.0]; Cx = [0.0, 0.0]; Mcap = 0.0; Sx = {'nopipe': [0.0, 0.0], 'power': [0.0, 0.0], 'author': [0.0, 0.0], 'outage': [0.0, 0.0]}
    def add(k, L, n, excl=None):
        cst[k].append(sum(L)); net[k].append(n)
        sunk[k] += sum(L)-(L[0] if excl is None else excl)
        for j, v in enumerate(L): lines[k][j] += v
        if n > 0: works[k][0] += sum(L); works[k][1] += n
    for i in range(N):
        w = draws(r)
        add("F", *fs(w))
        Lf, nf = adm_full(w); Lb, nb = H.adm(w)
        add("A", Lf, nf); base_c.append(sum(Lb)); base_n.append(nb); _BASECAP[0] += Lb[0]
        add("M", *marquis(w))
        Lc, nc = cardinal(w); add("C", Lc, nc)
        Ln, nn = neighbour(w)
        add("N", [a+b for a, b in zip(Lc, Ln)], nc+nn); Nc.append(sum(Ln)); Nn.append(nn)
        add("RT", *H.redtrail(w)); add("BF", *H.blueflint(w))
        L, n = fs(w, ok=True); Fx[0] += sum(L); Fx[1] += n
        L, n = marquis(w, life6=0, granted=True); Mx[0] += sum(L); Mx[1] += n; Mcap += L[0]
        # ADM added tonnes: (a) no new collection piping, (b) that and power at $60 or less
        for key, ch in (("nopipe", {"addcap": 0.0}), ("power", {"addcap": 0.0, "pIL": min(w["pIL"], 60)})):
            v = dict(w, **ch); a1, n1 = adm_full(v); a0, n0 = H.adm(v); Sx[key][0] += sum(a1)-sum(a0); Sx[key][1] += n1-n0
        a1, n1 = adm_full(w, .25, .3); Sx["author"][0] += sum(a1)-sum(Lb); Sx["author"][1] += n1-nb
        v = dict(w, out=w["out"]+.05); a1, n1 = adm_full(v); a0, n0 = H.adm(v); Sx["outage"][0] += sum(a1)-sum(a0); Sx["outage"][1] += n1-n0
        # Marquis with capital scaled from the Cardinal announcement (sensitivity only)
        t = 400*G*w["u"]*(1-w["out"])
        L, n = H.total(w, w["ocp"]*(400/135)**.7, t, w["gas"], w["pIL"], w["gE"], w["A"]*(t/ADM)**.6, (t/ADM)**.3, None, H.ILFEE); Cx[0] += sum(L); Cx[1] += n
    st = {k: H.stats(cst[k], net[k]) for k in K}
    dA = (sum(cst["A"])-sum(base_c))/(sum(net["A"])-sum(base_n))
    mtA = (sum(net["A"])-sum(base_n))/N/1e6
    dN = sum(Nc)/sum(Nn); mtN = sum(Nn)/N/1e6
    excl = {k: sunk[k]/sum(net[k]) for k in K}
    # floors
    wf = floor_world(random.Random(SEED+1))
    def fl(f):
        L, n = f(dict(wf)); return cost(L, n), (sum(L)-L[0])/n
    floors = {"F": fl(lambda w: fs(w, ok=True)), "M": fl(lambda w: marquis(w, life6=0, granted=True)), "C": fl(cardinal)}
    Lf, nf = adm_full(dict(wf), e=.3); Lb, nb = H.adm(dict(wf)); floors["A"] = ((sum(Lf)-sum(Lb))/(nf-nb), None)
    Ln, nn = neighbour(dict(wf, u=.75)); floors["N"] = (cost(Ln, nn), None)

    names = {"F": "FS Lucas do Rio Verde, whole project", "A": "ADM Decatur with spare rate filled, whole plant", "M": "Marquis, appeal pending",
             "C": "Cardinal, announced capital", "N": "Cardinal plus neighbour, combined", "RT": "Red Trail as built", "BF": "Blue Flint as built"}
    out("options.csv", ["key", "design", "expected_all_costs", "p10", "median", "p90", "share_le20", "share_le30", "share_le50", "share_no_removal",
                        "if_it_works", "floor_all_costs", "expected_capital_sunk", "floor_capital_sunk", "net_Mt_per_yr"],
        [[k, names[k]]+[sig(st[k][x]) for x in ("expected", "p10", "median", "p90")]+["%.3f" % st[k][x] for x in ("le20", "le30", "le50", "nonet")]
         + [sig(works[k][0]/works[k][1]), sig(floors[k][0]) if k in floors and k != "A" and k != "N" else "", sig(excl[k]), sig(floors[k][1]) if k in floors and floors[k][1] else "", sig(st[k]["mt"])] for k in K])
    out("increments.csv", ["key", "increment", "expected_usd_per_added_net_t", "floor", "added_net_Mt_per_yr", "what_is_sunk"],
        [["A+", "ADM: added tonnes into the permitted well", sig(dA), sig(floors["A"][0]), sig(mtA), "existing compression, well, monitoring; new $2-25M collection piping is counted"],
         ["N+", "Greenville CO2 into Cardinal spare rate, if both owners agree (refusals and added monitoring not counted; spare_e20 has the expected cost)", sig(dN), sig(floors["N"][0]), sig(mtN), "Cardinal well and monitoring; neighbour compressor and 23 km pipe are counted"]])
    out("lines.csv", ["key", "design"]+H.LINES+["total"], [[k, names[k]]+["%.1f" % (v/sum(net[k])) for v in lines[k]]+["%.1f" % (sum(lines[k])/sum(net[k]))] for k in K])
    # capital per annual stored tonne, documented against modelled
    mq = Mcap/CHG/Mx[1]
    out("capital_check.csv", ["item", "usd_per_annual_tonne", "tag"], [
        ["FS announced total over 423,000 t nameplate at 5.4 BRL/USD", "%.0f" % (FS_CAP_BRL/5.4/FS_TPY), "D on U"],
        ["Cardinal announced minimum over 386,000 t made", "%.0f" % (OCP_CAP/(135*G)), "D on S; lower bound"],
        ["Green Plains three Nebraska plants, capture only, $130M", "%.0f" % (130e6/(306*G)), "D on N"],
        ["Blue Flint $58.8M over 200,000 t (grant application)", "%.0f" % (58.8e6/200e3), "D on U"],
        ["Marquis as modelled, permit extended, per net tonne", "%.0f" % mq, "D; model"]])
    out("sensitivity.csv", ["case", "usd_per_net_t", "tag"], [
        ["FS if licensed and the reservoir performs, all costs", sig(Fx[0]/Fx[1]), "D"],
        ["Marquis if its 6-year permit is surely extended", sig(Mx[0]/Mx[1]), "D on A"],
        ["ADM added tonnes with no new collection piping", sig(Sx["nopipe"][0]/Sx["nopipe"][1]), "D on A; sunk capital excluded"],
        ["ADM added tonnes, no new piping and power at $60 or less", sig(Sx["power"][0]/Sx["power"][1]), "D on A; sunk capital excluded"],
        ["ADM added tonnes as first written (25% miss, upkeep exponent 0.3)", sig(Sx["author"][0]/Sx["author"][1]), "D on A; before the check"],
        ["ADM added tonnes with outages 5 points higher (the 11-month pause)", sig(Sx["outage"][0]/Sx["outage"][1]), "D on A; sunk capital excluded"],
        ["ADM whole plant, all costs, with the rate filled: the same CO2 under the every-cost rule", sig(st["A"]["expected"]), "D on A"],
        ["ADM lost storage estimate as a yearly rate, Mt/y (450,000 t, 26 Sep 2024 to 1 Aug 2025)", sig(.45/309*365), "D on S; not a cost"],
        ["ADM planned less actual capture, mean 2020-2022, Mt/y", sig(sum(p-H.TONS[y] for y, p in ((2020, 649243), (2021, 607553), (2022, 602428)))/3e6), "D on S; not a cost; cause was a fouled well, treated January 2024"],
        ["ADM left of the 6 Mt planned for the permitted period, Mt", sig(6-3.8), "D on S; not a cost"],
        ["Marquis with capital scaled from the Cardinal minimum (exponent 0.7), permit extended", sig(Cx[0]/Cx[1]), "D on A; not a design, a check"]])
    rows = []
    cand_in = [("ADM as built plus fill", st["A"]["expected"], st["A"]["mt"]), ("Marquis", st["M"]["expected"], st["M"]["mt"]),
               ("Cardinal+neighbour", st["N"]["expected"], st["N"]["mt"]), ("FS", st["F"]["expected"], st["F"]["mt"]),
               ("Red Trail", st["RT"]["expected"], st["RT"]["mt"]), ("Blue Flint", st["BF"]["expected"], st["BF"]["mt"])]
    cand_ex = [("ADM added tonnes", dA, mtA), ("ADM existing tonnes", (sum(base_c)-lines_base_cap())/sum(base_n), sum(base_n)/N/1e6),
               ("FS (capital spent)", excl["F"], st["F"]["mt"]), ("Marquis (not built: same as all costs)", st["M"]["expected"], st["M"]["mt"]),
               ("Cardinal (not built: same as all costs)", st["C"]["expected"], st["C"]["mt"]), ("neighbour increment", dN, mtN),
               ("Red Trail", excl["RT"], st["RT"]["mt"]), ("Blue Flint", excl["BF"], st["BF"]["mt"])]
    for view, cand in (("all costs", cand_in), ("sunk capital excluded", cand_ex)):
        for lim in (20, 30, 40, 50, 60, 75):
            a = [x for x in cand if x[1] <= lim]
            rows.append([view, lim, sig(sum(x[2] for x in a)) if a else "0", "; ".join("%s $%s %s Mt" % (x[0], sig(x[1]), sig(x[2])) for x in a) or "none"])
    out("supply.csv", ["view", "expected_cost_at_or_below", "net_Mt_per_yr", "members"], rows)
    cols = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    route = "fermentation CO2 stored underground (biogenic point source, not direct air capture)"
    inc = "capital; power; upkeep and labour; injection and monitoring; closure and assurance; insurance and tax; land; repairs; registry; outages"
    miss = {"F": "PAPER CASE: not yet operating; licence pending; capital from a press report; running costs scaled from ADM (Illinois)",
            "A": "PAPER CASE: filling the spare rate is not ADM's stated plan", "M": "PAPER CASE: not built; appeal pending in fact; 6-year permit",
            "C": "PAPER CASE: not built; capital is an announced minimum", "N": "PAPER CASE: no such arrangement exists; neighbour not asked; chance of refusal and added monitoring NOT counted, see spare_e20"}
    led = []
    for k in ("F", "A", "M", "C", "N"):
        led.append([route, "expected (E20) %s %s, all costs" % (k, names[k]), "AI Monte Carlo on reported and assumed inputs", 2025, "", "",
                    sig(st[k]["expected"]), sig(st[k]["p10"]), "A", sig(st[k]["mt"]), inc, miss[k], "capital per tonne; fixed storage cost; licences", "see sources.csv", "D"])
    led.append([route, "expected (E20) A+ ADM added tonnes only, sunk capital excluded", "AI Monte Carlo", 2025, "", "", sig(dA), sig(floors["A"][0]), "A", sig(mtA),
                "new piping; power; upkeep; injection share; registry", "PAPER CASE: sunk capital EXCLUDED, not comparable with the every-cost target; spare CO2 collection unconfirmed", "rock, CO2 collection, permit changes", "adm_final;adm_eenews;adm_slides;adm_notice", "D on A"])
    led.append([route, "expected (E20) F FS running cost only, sunk capital excluded", "AI Monte Carlo", 2025, "", "", sig(excl["F"]), sig(floors["F"][1]), "A", sig(st["F"]["mt"]),
                "power; upkeep; injection and monitoring; closure; insurance; registry", "PAPER CASE: sunk capital EXCLUDED; licence pending", "licence; operating cost unpublished", "see sources.csv", "D on A"])
    out("ledger.csv", cols, led)
    S = []
    def P(k, u, t, st_="opened"): S.append([k, u, t, "2027-01-01", st_])
    P("gevo_site", "https://gevo.com/location/gevo-north-dakota/", "well up to about 180,000 t a year; pore space for 1 Mt a year; no outside CO2 stored")
    P("gevo_call", "https://finance.yahoo.com/news/gevo-gevo-q4-2025-earnings-231432707.html", "173,000 t stored in 2025; rail delivery of outside CO2 under study, needs a terminal; no cost given")
    P("ocp_vault", "https://www.powersystemsdesign.com/articles/vault-44-01-to-construct-first-ccs-project-in-indiana-with-epa-class-vi-permit-approval/8/23560", "capital investment of more than $60 million; up to 450,000 t a year; no breakdown")
    P("ocp_epa", "https://www.epa.gov/newsreleases/epa-approves-carbon-storage-permit-randolph-county-indiana", "permit March 2026; 450,000 t a year; 30 years; no dollar figure")
    P("fs_rima", "https://api.mziq.com/mzfilemanager/v2/d/34aeec8a-d08e-440f-ad7f-324e1e1e7745/68b1a1bc-b453-4c2e-cabe-6f0e397dd667?origin=2", "environmental report: 400,000-423,000 t a year for 30 years; an early phase text places sandstones 70 km from the plant, the surface site is in the plant's expansion area")
    P("fs_cost", "https://clickpetroleoegas.com.br/gigante-do-etanol-de-milho-investe-r-552-milhoes-para-capturar-co%E2%82%82-e-enterra-lo-a-1-200-metros-no-brasil-asaf04/", "R$552M total (about R$560M in an October 2026 interview); 99% built; no operating licence or ANP authorisation yet; about 1,200 m")
    P("fs_bndes", "https://www.novacana.com/noticias/bndes-aprova-r-384-3-milhoes-para-projeto-estocagem-co2-fs-101225", "BNDES approved R$384.3M; 423,000 t a year")
    P("fs_well", "https://tnpetroleo.com.br/noticia/slb-conclui-a-construcao-do-primeiro-poco-de-injecao-de-carbono-da-fs/", "first injection well built; injectivity test beginning December 2025")
    P("gpre_q3", "https://www.sec.gov/Archives/edgar/data/0001309402/000162828026071356/gpre-20260930.htm", "capture equipment financed with Tallgrass, paid over 12 years; no fee, tonnage or running cost in the parts read")
    P("adm_final", "https://www.osti.gov/servlets/purl/2315702", "checker: installed capacity 2,750 t a day plus one spare compressor, 1.0 Mt a year; planned 602,000-649,000 t and captured 431,000-522,000 t a year in 2020-2022; shortfall due to fouled well, treated January 2024; 6 Mt planned over the permitted period")
    P("adm_eenews", "https://www.eenews.net/articles/carbon-storage-well-that-leaked-set-to-restart-injections/", "checker: stopped 26 September 2024; ADM estimates 450,000 t could have been stored since; typical 2,000 t a day")
    P("adm_statement", "https://www.adm.com/globalassets/standalone-pages/carbon-capture-and-storage/adm-statement---8.29.25.pdf", "checker: injection restarted 29 August 2025 after both deep monitoring wells were recompleted")
    P("adm_slides", "https://www.rite.or.jp/news/events/pdf/1-2_Greenberg.pdf", "checker: 3.8 Mt into CCS#2 since 2017")
    P("adm_aoc", "https://www.adm.com/globalassets/standalone-pages/carbon-capture-and-storage/document---aoc-compliance-summary---1.15.26.pdf", "checker: permit changes for CCS#1 and #2 filed 26 November 2025")
    P("adm_notice", "https://www.epa.gov/node/302016", "10 December 2026 draft permits: CCS#3 and #4 and changes to #1 and #2, CO2 from the ethanol plant and five other sources; comments to 24 January 2027; no rates on the page")
    P("epa_tracker", "https://www.epa.gov/system/files/documents/2026-09/class-vi-permit-tracker_9-25-26.pdf", "scanned image, no rows readable", "could_not_open")
    for k, u, t in [("nd_app_c01h", "https://www.ndic.nd.gov/sites/www/files/documents/Clean-Sustainable-Energy-Authority/Projects/Applications/2021/C-01-H-Commercial-Deployment-of-Carbon-Dioxide-Cap.pdf", "timed out; Blue Flint $58.8M for about 200,000 t seen in a search summary only"),
                    ("nd_app_c1h", "https://www.ndic.nd.gov/sites/www/files/documents/Clean-Sustainable-Energy-Authority/Grant-Rounds--Final-Reports/Proposals/Grant-Rounds-9-1/C-1-H-Commercial-Deployment-of-Carbon-Dioxide-Capt.pdf", "timed out"),
                    ("nd_rte_report", "https://ndic.nd.gov/sites/www/files/documents/Renewable-Energy-Program/Grant-Rounds--Final-Reports/Approved-Projects/Grant-Rounds-29-20/FR-R-28-39.pdf", "timed out; economics appendix not read"),
                    ("nd_order", "https://www.dmr.nd.gov/oilgas/or31453.pdf", "timed out"),
                    ("fs_digest", "https://biofuelsdigest.com/bndes-provides-63-5m-to-fs-for-ccs-at-its-corn-ethanol-plant-in-lucas-do-rio-verde/", "403"),
                    ("fs_carbonpulse", "https://carbon-pulse.com/466546/?site=nzp", "403"), ("fs_eixos", "https://eixos.com.br/combustiveis-e-bioenergia/fs-estuda-novo-poco-de-armazenamento-de-carbono/", "403"),
                    ("fs_eixos2", "https://eixos.com.br/newsletters/dialogos-da-transicao/etanol-com-ccs-estreia-no-mercado-de-carbono-brasileiro/", "403 (second page of a site that had refused)"),
                    ("fs_bnamericas", "https://bnamericas.com/en/news/brazil-ethanol-producer-developing-carbon-capture-and-storage-project", "403")]:
        P(k, u, t, "could_not_open")
    P("truck_rail", "https://www.osti.gov/biblio/2327030", "record only; no cost figures on the page")
    P("redtrail_permit_rate", "web search summary", "permitted injection 182,500 t a year", "search_excerpt")
    P("hub_e20", "../hub_e20/", "inputs and functions imported; its own sources.csv applies", "sibling note")
    P("biogenic", "../biogenic/", "Danish biogas CO2 $126-153 a net tonne", "sibling note")
    out("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], S)
    for k in K: print(k, names[k], "exp", sig(st[k]["expected"]), "p10-90", sig(st[k]["p10"]), sig(st[k]["p90"]), "works", sig(works[k][0]/works[k][1]), "sunkexcl", sig(excl[k]), "Mt", sig(st[k]["mt"]), "le20 %.3f le30 %.3f" % (st[k]["le20"], st[k]["le30"]))
    print("floors", {k: (sig(v[0]), sig(v[1]) if v[1] else None) for k, v in floors.items()}); print("A+", sig(dA), sig(mtA), "N+", sig(dN), sig(mtN)); print(Fx[0]/Fx[1], Mx[0]/Mx[1], Cx[0]/Cx[1], mq)

if __name__ == "__main__":
    main()
