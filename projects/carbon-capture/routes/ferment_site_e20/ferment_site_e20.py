#!/usr/bin/env python3
"""Which real site and configuration give the lowest expected all-in cost of stored fermentation CO2?
Biogenic point source, NOT capture from air by machine. 2025 USD per NET tonne, every cost, no credits or revenue.
Standard library, deterministic, no network. Reuses ../biogenic_cut_e20 and ../hub_e20 (not edited).
Tags: [S] read in an opened source, [D] derived, [A] assumed or judged, [U] search summary or press only, [N] sibling note.

DESIGNS, stated before computing (all spend on wells and pipe only after permits, unless already spent):
 M  Marquis, Hennepin IL: own plant, own well, no trunk pipeline (biogenic_cut_e20 design M, unchanged).
 E  One Earth, Gibson City IL: capture and compression ALREADY BUILT ($59.5M + $0.2M committed [S]), first well only,
    5.4 mile 8 inch pipe [S]; EPA draft permit out, state pipeline and county permits still needed [S, press].
 R  RoughRider, Glen Ullin ND (PAPER CASE): new 240 M gal plant, 15 mile pipe, storage on a state permit now in court [U]."""
import csv, pathlib, random, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
for p in [HERE] + list(HERE.parents):
    for c in (p/"biogenic_cut_e20", p/"projects/carbon-capture/routes/biogenic_cut_e20"):
        if (c/"biogenic_cut_e20.py").exists(): sys.path.insert(0, str(c)); break
    else: continue
    break
import biogenic_cut_e20 as B
H = B.H
SEED, N, tri, G, CHG, ADM = B.SEED, B.N, H.tri, H.G, H.CHG, H.ADM_TPY
OE_SPENT = 59.5e6 + 0.2e6      # [S] REX 10-Q, quarter to 31 Oct 2026: carbon sequestration project
OE_COMP = 470e3                # [D] compressors designed for about 458,000 t/y (160 M gal) [S narrative]
P_OE = (.95, .90, .80)         # [A] EPA final permit; Illinois Commerce Commission pipeline; McLean County use permit
P_RR = (.65, .90, .55)         # [A] storage permit, voided by a judge in March 2026, is restored or replaced; pipeline permit; plant financed and built

def extra(r):
    return dict(oeDOE=1e6*tri(r, 3, 6, 12), oeGal=tri(r, 150, 170, 185), oeCom=1e6*tri(r, 1, 3, 8), oeD=tri(r, 1.0, 1.7, 3.0),
                oe=(r.random(), r.random(), r.random()), rrD=tri(r, 1.5, 2.5, 4.0), rr=(r.random(), r.random(), r.random()),
                rrIn=tri(r, 6, 6, 8), rrRoute=tri(r, 1.0, 1.05, 1.25), rrSite=r.random())
def zero(cap_lost):
    L = [0.0]*len(H.LINES); L[0] = CHG*cap_lost; return L, 0.0

def oneearth(w, ok=None, R=None, price=None, q=None):
    carry = (1+CHG)**w["oeD"]
    sunk = (OE_SPENT + w["oeDOE"])*carry
    granted = all(a < p for a, p in zip(w["oe"], P_OE)) if ok is None else ok
    if not granted: return zero(sunk)
    new = H.WELLSET*w["wells"]*.65 + w["mva"] + 5.4*8*w["pipe"]*H.cap25(2017) + w["oeCom"]
    cap = sunk + new
    t = min(w["oeGal"]*G*w["u"], OE_COMP)*(1-w["out"])
    return H.total(w, cap, t, w["gas"], price or w["pIL"], w["gE"], w["A"]*(t/ADM)**.6, (t/ADM)**.3, None, H.ILFEE)

def roughrider(w, ok=None, price=None):
    granted = all(a < p for a, p in zip(w["rr"], P_RR)) if ok is None else ok
    carry = (1+CHG)**w["rrD"]
    if not granted: return zero(w["site"]*carry)
    made = 240*G
    t = made*w["u"]*(1-w["out"])
    cap = (w["site"]*carry + H.skid(made*w["u"])*w["R"] + w["conn"]*made/1.1e6 + H.WELLSET*w["wells"]*.8 + w["mva"]
           + 15*w["rrRoute"]*w["rrIn"]*w["pipe"]*H.cap25(2017))
    return H.total(w, cap, t, w["gas"], price or w["pND"], w["gW"], w["A"]*(t/ADM)**.6, (t/ADM)**.3, None, .08)

def marquis_lever(w, q=None, R=None, price=None, ext=False, reg=None):
    """Marquis if it works, with levers. q = tonnes captured a year on the one site (beyond the plant: PAPER)."""
    v = dict(w, grant=0.0)
    if price: v["pIL"] = price
    if reg is not None: v["reg"] = reg
    if R: v["R"] = R
    plants = [q] if q else [400*G]
    u = None
    return H.new_site(v, plants, 1 if plants[0] < 1.3e6 else 2, .7, v["pIL"], v["gE"], 1.0, (.3, 1, 2.5), statefee=H.ILFEE,
                      life6=0 if ext else .25, granted=True)

def il30(w):
    """Checker: Illinois law (SAFE CCS Act) asks at least 30 years of monitoring after injection and 25 M USD of insurance [S];
    18 years more than Marquis's filed 12 at 0.6 M USD a year, and 0.2 M USD a year of premium [A]."""
    return dict(w, closure=w["closure"] + 18*.6e6, assure=w["assure"] + .2e6)

def floor_world():
    w = B.floor_world(random.Random(SEED+1))
    w.update(extra(random.Random(SEED+2)))
    w.update(oeDOE=3e6, oeGal=185, oeCom=1e6, oeD=1.0, rrD=1.5, rrIn=6, rrRoute=1.0, site=5e6)
    return w

def out(name, head, rows):
    with open(HERE/name, "w", newline="") as fh:
        x = csv.writer(fh, lineterminator="\n"); x.writerow(head); x.writerows(rows)
sig = H.sig

def main():
    r, r2 = random.Random(SEED), random.Random(SEED+7)
    K = ["M", "E", "R"]
    F = {"M": lambda w: B.marquis(w), "E": oneearth, "R": roughrider}
    W = {"M": lambda w: B.marquis(w, granted=True), "E": lambda w: oneearth(w, ok=True), "R": lambda w: roughrider(w, ok=True)}
    cst = {k: [] for k in K}; net = {k: [] for k in K}; lines = {k: [0.0]*len(H.LINES) for k in K}
    wk = {k: [0.0, 0.0] for k in K}
    # sensitivities (expected cost, one change each) and levers (Marquis, permit granted)
    sens = {"E permits certain": ("E", lambda w: oneearth(w, ok=True)),
            "E county refusal odds worse (0.60 not 0.80)": ("E", lambda w: oneearth(w, ok=w["oe"][0] < .95 and w["oe"][1] < .9 and w["oe"][2] < .6)),
            "E power $45/MWh": ("E", lambda w: oneearth(w, price=45)),
            "E capital spent before today left out (NOT all-in)": ("E", None),
            "E no outside (DOE) study money counted and no carrying charge while waiting (favorable bound)": ("E", lambda w: oneearth(dict(w, oeD=0.0, oeDOE=0.0))),
            "M permit surely extended beyond six years": ("M", lambda w: B.marquis(w, life6=0)),
            "M appeal certain to fail (permit stands)": ("M", lambda w: B.marquis(w, granted=True)),
            "M power $45/MWh": ("M", lambda w: B.marquis(dict(w, pIL=45))),
            "M equipment always 2.1 times the engineering estimate": ("M", lambda w: B.marquis(dict(w, R=2.1))),
            "M with Illinois's 30 years of monitoring and insurance (not in headline)": ("M", lambda w: B.marquis(il30(w))),
            "E with Illinois's 30 years of monitoring and insurance (not in headline)": ("E", lambda w: oneearth(il30(w))),
            "R permits and plant certain": ("R", lambda w: roughrider(w, ok=True)),
            "R storage permit odds worse (0.40 not 0.65; a judge has voided it)": ("R", lambda w: roughrider(w, ok=w["rr"][0] < .40 and w["rr"][1] < .9 and w["rr"][2] < .55)),
            "R power $45/MWh": ("R", lambda w: roughrider(w, price=45))}
    lev = [("1 Marquis as modelled, permit stands", {}),
           ("2 plus permit surely extended", dict(ext=True)),
           ("3 plus power contract at $45/MWh", dict(ext=True, price=45)),
           ("4 plus equipment at 1.3 times the engineering estimate", dict(ext=True, price=45, R=1.3)),
           ("5 plus registry at $0.50", dict(ext=True, price=45, R=1.3, reg=.5)),
           ("6a plus well filled to the permitted 1.5 Mt a year (PAPER)", dict(ext=True, price=45, R=1.3, reg=.5, q=1.5e6/.84)),
           ("6b filled to 1.5 Mt only, all else as row 2 (PAPER)", dict(ext=True, q=1.5e6/.84)),
           ("7 3 Mt a year on two wells, row 5 levers (PAPER, no such plant)", dict(ext=True, price=45, R=1.3, reg=.5, q=3e6/.84))]
    S = {k: [0.0, 0.0] for k in sens}; LV = [[0.0, 0.0, 0, 0] for _ in lev]
    for i in range(N):
        w = B.draws(r); w.update(extra(r2))
        for k in K:
            L, n = F[k](w); cst[k].append(sum(L)); net[k].append(n)
            for j, v in enumerate(L): lines[k][j] += v
            L2, n2 = W[k](w); wk[k][0] += sum(L2); wk[k][1] += n2
        for key, (k, f) in sens.items():
            if f is None:
                L, n = oneearth(w)
                if n > 0: L = list(L); L[0] -= CHG*(OE_SPENT+w["oeDOE"])*(1+CHG)**w["oeD"]
                else: L = [0.0]*len(H.LINES)
            else: L, n = f(w)
            S[key][0] += sum(L); S[key][1] += n
        if i % 4 == 0:
            for j, (_, kw) in enumerate(lev):
                L, n = marquis_lever(w, **kw); LV[j][0] += sum(L); LV[j][1] += n
                LV[j][2] += sum(L)/n <= 30; LV[j][3] += sum(L)/n <= 20
    st = {k: H.stats(cst[k], net[k]) for k in K}
    wf = floor_world()
    fl = {}
    for k, f in (("M", lambda w: B.marquis(w, life6=0, granted=True)), ("E", lambda w: oneearth(w, ok=True)), ("R", lambda w: roughrider(w, ok=True))):
        L, n = f(dict(wf)); fl[k] = sum(L)/n
    names = {"M": "Marquis, Hennepin IL (unbuilt; permit under appeal)", "E": "One Earth, Gibson City IL (capture built; waiting for permits)",
             "R": "RoughRider, Glen Ullin ND (paper case: plant not built)"}
    out("options.csv", ["key", "design", "floor", "if_it_works", "expected", "p10", "median", "p90", "share_le20", "share_le30", "share_le50", "share_no_removal", "net_Mt_per_yr_expected", "net_Mt_per_yr_if_it_works"],
        [[k, names[k], "%.1f" % fl[k], "%.1f" % (wk[k][0]/wk[k][1]), "%.1f" % st[k]["expected"], sig(st[k]["p10"]), sig(st[k]["median"]), sig(st[k]["p90"])]
         + ["%.4f" % st[k][x] for x in ("le20", "le30", "le50", "nonet")] + [sig(st[k]["mt"]), sig(wk[k][1]/N/1e6)] for k in K])
    out("lines.csv", ["key"]+H.LINES+["total"], [[k]+["%.1f" % (v/sum(net[k])) for v in lines[k]]+["%.1f" % (sum(lines[k])/sum(net[k]))] for k in K])
    out("sensitivity.csv", ["case", "expected_usd_per_net_t", "base_expected", "tag"],
        [[key, "%.1f" % (S[key][0]/S[key][1]), "%.1f" % st[k]["expected"], "D on A"] for key, (k, f) in sens.items()])
    out("levers.csv", ["step", "usd_per_net_t_if_permitted", "share_le30", "share_le20", "net_Mt_per_yr", "tag"],
        [[a, "%.1f" % (v[0]/v[1]), "%.4f" % (v[2]/(N//4)), "%.4f" % (v[3]/(N//4)), sig(v[1]/(N//4)/1e6), "D on A; levers are suppositions, not findings"] for (a, _), v in zip(lev, LV)])
    # check of the hub equipment model against the one documented built capture plant of this size
    model = [H.skid(458e3)*x for x in (1.3, 1.65, 2.1)]
    out("capital_check.csv", ["item", "usd", "usd_per_annual_tonne_captured", "tag"],
        [["One Earth sequestration project spent and committed, 31 Oct 2026", "%.0f" % OE_SPENT, "%.0f" % (OE_SPENT/458e3), "S; scope may include studies and test well"],
         ["model for a 458,000 t/y compression plant, 1.3 times estimate", "%.0f" % model[0], "%.0f" % (model[0]/458e3), "D on N"],
         ["same, 1.65 times", "%.0f" % model[1], "%.0f" % (model[1]/458e3), "D on N"],
         ["same, 2.1 times", "%.0f" % model[2], "%.0f" % (model[2]/458e3), "D on N"]])
    SR = []
    def P(k, u, t, st_="opened"): SR.append([k, u, t, "2027-01-01", st_])
    P("rex_10q", "https://www.sec.gov/Archives/edgar/data/0000744187/000093041326003623/c118173_10q-ixbrl.htm", "to 31 Oct 2026: sequestration project $59.5M spent, $0.2M committed; capture and compression built, testing not complete; EPA draft permit 17 Aug 2026; state and county permits still needed; 175M gal construction permit; easements for the first well about 15 years; read through a page-reading tool")
    P("oe_narr", "https://www.epa.gov/system/files/documents/2023-02/One_Earth_Project_Narrative_0.pdf", "about 458,000 t/y at 160M gal; two reciprocating compressors, TEG dryer; 5 mile pipeline; three wells of 30 Mt; 4.5 Mt/y hub; 10-year post-injection period asked; closure and emergency estimate $15,289,459")
    P("news_oe", "https://www.25newsnow.com/2026/12/11/proposed-co2-pipeline-advances-state-level-local-approval-remains-outstanding-mclean-county/", "ICC pipeline application filed 2 Nov; EPA permit expected January 2027; McLean County use permit needed, unanimously denied December 2023")
    P("marquis_narr", "https://www.epa.gov/system/files/documents/2022-12/Marquis_Narrative.pdf", "over a million tons a year; capture and compression to be built; one injection and two monitoring wells; 5 years of post-injection monitoring asked; no cost or power figure found by keyword")
    P("marquis_qasp", "https://www.epa.gov/system/files/documents/2025-09/508_1-marquis-il1556a0001.-attachmnent-k.pdf", "normal flow 118,224 to 386,353 lb/hr")
    P("eab_docket", "https://yosemite.epa.gov/OA/EAB_WEB_Docket.nsf/Active%20Dockets!OpenView", "Marquis appeal UIC 26-01 still listed as active")
    P("region5", "https://www.epa.gov/uic/class-vi-permit-applications-region-5", "application document list for Marquis and One Earth")
    P("epa_permitted", "https://www.epa.gov/uic/class-vi-wells-permitted-epa", "no ethanol permit list on the page")
    P("rex_expand", "https://www.processingjournal.com/article/1131592/rex-expands-ethanol-capacity-while-advancing-carbon-capture", "150 to 200M gal; $155.8M spent on expansion and capture together to Q3 2025")
    P("rr_search", "web search summaries of North Dakota Monitor, 14 Dec 2026, and reprints", "240M gal; 700,000 t/y; about 15 mile pipeline; former Summit storage site; $800-900M in all; start 2029", "search_excerpt")
    P("nd_court_search", "web search summaries", "storage law found unconstitutional below, Summit permit voided; Supreme Court heard arguments 30 November 2026", "search_excerpt")
    P("purefield_search", "web search summaries", "PureField Kansas permit 150,000 t/y; injecting since April 2026", "search_excerpt")
    P("br_search", "web search summaries", "FS only Brazilian ethanol storage project seen; nothing found for Inpasa", "search_excerpt")
    P("oe_deis_refused", "https://downloads.regulations.gov/EPA-R05-OW-2026-6569-0297/content.pdf", "403; not retried", "could_not_open")
    P("ndmonitor", "https://northdakotamonitor.com/2026/12/14/new-north-dakota-ethanol-plant-plans-to-use-part-of-summit-carbon-storage/", "403; no mirror fetched", "could_not_open")
    P("ford_chronicle", "https://www.fordcountychronicle.com/articles/local/one-earth-sequestration-files-pipeline-application-with-commerce-commission/", "403", "could_not_open")
    P("oe_notice", "https://www.epa.gov/publicnotices/epa-seeks-comments-intent-issue-permits-one-earth-sequestration-three-class-vi", "404; draft permit and fact sheet not read", "could_not_open")
    P("chk_marquis", "https://www.epa.gov/newsreleases/epa-approves-carbon-storage-permit-putnam-county-illinois", "checker: permit 9 or 10 April 2026 (page gives both); 1.5 Mt a year, 9 Mt, six years, 12 years of monitoring")
    P("chk_il_law", "https://www.osti.gov/servlets/purl/3012696", "checker: University of Illinois report, 10 January 2026: state sequestration permit beside EPA's, at least 30 years of monitoring after injection, 25 M USD insurance, pipeline certificates barred until July 2026")
    P("chk_rr", "https://bioenergytimes.com/roughrider-energy-plans-240-million-gallon-corn-ethanol-plant-in-north-dakota/", "checker: 240M gal a year; Summit storage site about 15 miles north; operation targeted for 2029; rezoning approved; no CO2 tonnage, cost or pipe size")
    P("chk_nd_void", "https://www.yahoo.com/news/articles/summit-permit-co2-storage-voided-230011567.html", "checker: 10 March 2026 report; district judge voided Summit's storage permits; no valid permit held")
    P("chk_rr_tons", "web search summaries", "checker: 700,000 tons a year; company says it will not need the state law on unwilling owners; Supreme Court argument 30 November 2026, no ruling found", "search_excerpt")
    P("chk_oe_notice", "https://www.epa.gov/node/301011", "checker: 404; search summary shows EPA's notice of intent to issue three permits, comments to 23 September 2026", "could_not_open")
    P("chk_worldgrain", "https://www.world-grain.com/articles/23423-north-dakota-ethanol-plant-under-development", "checker: 403", "could_not_open")
    P("chk_nd_dmr", "https://www.dmr.nd.gov/dmr/oilgas/ClassVI", "checker: no answer; state regulator's permit list not read", "could_not_open")
    P("chk_purefield", "https://www.epa.gov/newsreleases/epa-issues-class-vi-well-permit-purefield-carbon-capture-kansas", "checker: search summary only: permit 10 April 2026, 150,000 t a year, injecting", "search_excerpt")
    P("biogenic_cut", "../biogenic_cut_e20/", "functions and inputs imported; its own sources.csv applies", "sibling note")
    P("hub", "../hub_e20/", "cost model imported; its own sources.csv applies", "sibling note")
    out("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], SR)
    cols = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    route = "fermentation CO2 stored underground (biogenic point source, not direct air capture)"
    inc = "capital; power; upkeep and labour; injection and monitoring; closure and assurance; insurance and tax; land and state fee; repairs; registry; outages; refusals"
    miss = {"M": "PAPER CASE: not built; appeal pending; six-year permit; capital and running cost modelled",
            "E": "PAPER CASE: capture built but nothing injected; permits pending; well and pipe not built; running cost scaled from ADM",
            "R": "PAPER CASE: plant not built; storage permit voided by a judge, appeal pending; terms from press and search summaries"}
    bc = {"M": "capital per tonne; appeal; permit term", "E": "county and pipeline permits; capital per tonne", "R": "court; plant finance"}
    sk = {"M": "marquis_narr;biogenic_cut;hub", "E": "rex_10q;oe_narr;news_oe", "R": "rr_search;nd_court_search"}
    out("ledger.csv", cols, [[route, "expected (E20) %s %s" % (k, names[k]), "AI Monte Carlo on reported and assumed inputs", 2025, "", "",
                              "%.1f" % st[k]["expected"], "%.1f" % fl[k], "A", sig(st[k]["mt"]), inc, miss[k], bc[k], sk[k], "D on A"] for k in K])
    for name in ("options.csv", "lines.csv", "sensitivity.csv", "levers.csv", "capital_check.csv"): print(name); print((HERE/name).read_text())

if __name__ == "__main__":
    main()
