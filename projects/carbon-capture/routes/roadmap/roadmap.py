#!/usr/bin/env python3
"""Cost targets of $100, $50 and $20 per net tonne: gaps, ancillary shares, steps.
Stdlib only, no network. Reads sibling CSVs by relative path (read only) and writes
targets.csv, steps.csv, ledger.csv and sources.csv beside this file. AI desk arithmetic."""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
TARGETS = (100.0, 50.0, 20.0)
CASES = ("documented", "central", "best")
ANC = ("compression", "transport", "storage or sink placement", "monitoring and registry",
       "owner's costs and contingency", "decommissioning")
SCALED = ("owner's costs and contingency", "decommissioning")   # follow plant capital

def read(*p):
    with open(os.path.join(UP, *p), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)
f2 = lambda x: "" if x is None else f"{x:.2f}"

# ------------------------------------------------------------ 1. the stacks, with omitted lines added
W = read("levers", "waterfall.csv")
FAMS = []
for r in W:
    if r["kind"] == "total" and r["family"] not in FAMS: FAMS.append(r["family"])
SHORT = {f: f[1] for f in FAMS}                                # a, b, c, d
net, cls, tot, gross = {}, {}, {}, {}
for r in W:
    k = (SHORT.get(r["family"]), r["case_or_step"])
    if r["kind"] == "line":
        net.setdefault(k, {})[r["line"]] = float(r["net_usd_per_t_7.5pct"]); cls[k + (r["line"],)] = r["evidence_class"]
    elif r["kind"] == "total":
        tot[k] = [float(r[f"net_usd_per_t_{q}pct"]) for q in ("5", "7.5", "12.5")]
        gross[k] = float(r["gross_usd_per_t_7.5pct"])
NF = {k: gross[k] / tot[k][1] for k in tot}
DOC = {(SHORT[r["family"]], r["line"]): r["best_documented_usd_per_net_t"] for r in read("levers", "targets.csv") if r["kind"] == "line"}

RATE, MID = 0.0556, 1.5                  # levers' real rate; 3-year build, money out on average 1.5 y early [A]
IDCF = (1 + RATE) ** MID - 1
capital = {k: tot[k][2] - tot[k][0] for k in tot}              # linear in the charge, so 12.5% minus 5% = the 7.5% charge
ADD = {k: {"interest during construction (added)": capital[k] * IDCF} for k in tot}
# (b): fan electricity at $30/MWh instead of 82 (central) or 0 (best) kWh/t. Best 300: fan-only work at 400 Pa
# (Eisenberger and Realff preprint arXiv 2411.15369). Central 400 [A]. The 400 a developer projects is all
# electricity, and vacuum pumping is already charged in the regeneration line, so it is not used for best.
for c, had, fan in (("central", 82, 400), ("best", 0, 300)):
    ADD["b", c]["fans, sorbent contactor (added)"] = (fan - had) * .03 / NF["b", c]
# (d): a lined pad for the lime and calcite, about $8 per gross tonne (regeneration note)
# The $8 is quoted there for the in-place lagoon variant, not tank and filter: a borrowed, cautious line.
for c in CASES: ADD["d", c]["lined pad (added)"] = 8 / NF["d", c]
# enrich/plant "Later findings": six staff at loaded US mine pay ($121k, not about $80k) takes (c) best 34.5 -> 36.2.
# (d) best borrows the same $3.2 crew, so the same pay ratio is applied to it (this note's extension).
ADD["c", "best"]["crew at US mine pay (added)"] = 36.2 - 34.5
ADD["d", "best"]["crew at US mine pay (added)"] = 3.2 * (121 / 80 - 1) / NF["d", "best"]
full = {k: {**net[k], **ADD[k]} for k in net}
adj = {k: sum(full[k].values()) for k in full}
UNPRICED = {"a": "limestone beyond the purge; dollar-year escalation",
            "b": "a vacuum-tight chamber (only a lidded pit is priced); fouling; low-carbon heat at $3/GJ is assumed",
            "c": "dust, frost and asbestos control; clean water above $0.50/m3; sink capacity was measured at 20% CO2",
            "d": "wash water; dilute soda disposal; leachate treatment; agitation; lost cement use; no lime site exists"}
SCALE = {"a": "1 (model)", "b": "1 (model); 0.1 documented", "c": "0.15 (one site)", "d": "0.15 (one site)"}
print("1. STACKS, $/net t at 7.5%: as published / with omitted lines added")
for k in full:
    print(f"  ({k[0]}) {k[1]:11s} {tot[k][1]:8.1f} -> {adj[k]:8.1f}   " + "; ".join(f"{n} {v:.1f}" for n, v in ADD[k].items()))
adj125 = {k: tot[k][2] + sum(v for n, v in ADD[k].items() if "interest" not in n) + ADD[k]["interest during construction (added)"] * 12.5 / 7.5 for k in full}
adj5 = {k: tot[k][0] + sum(v for n, v in ADD[k].items() if "interest" not in n) + ADD[k]["interest during construction (added)"] * 5 / 7.5 for k in full}
print("  same, best, at 5%: " + ", ".join(f"({s}) {adj5[s,'best']:.0f}" for s in "abcd"))
print("  same, best, at 12.5%: " + ", ".join(f"({s}) {adj125[s,'best']:.0f}" for s in "abcd"))
print(f"  (b) best with a gas boiler: +21 (levers, $91 against $70) = {adj['b','best'] + 21:.0f}")
for s in "abcd":
    a = sum(v for n, v in net[s, "best"].items() if cls[s, "best", n] == "assumption")
    print(f"  ({s}) best: {a/tot[s,'best'][1]:.0%} of dollars tagged plain assumption")

# ------------------------------------------------------------ 2. gaps by line
# Rule: a target is shared out in the proportions of the best stack. Factor = value now / share allowed.
PUB, DEMO, QUOTE, NONE = "published engineering", "demonstration not yet done", "no published figure: needs a quote or site", "below the best-stack value used here (an effect of sharing the target in proportion)"
rows, summ = [], {}
for T in TARGETS:
    for s in "abcd":
        B = adj[s, "best"]; gap = {PUB: 0, DEMO: 0, QUOTE: 0, NONE: 0}; tl = {}
        for n, b in full[s, "best"].items():
            allow = b * T / B
            c, d = full[s, "central"].get(n), full[s, "documented"].get(n)
            pub = DOC.get((s, n), "none"); pub = None if pub == "none" else float(pub)
            if allow < b - 1e-9: k = NONE
            elif n == "compression": k = PUB       # the best value is itself a published plant cost at about 2 Mt/y
            elif pub is None: k = QUOTE
            elif allow >= pub: k = PUB
            else: k = DEMO
            g = max(0, (c or 0) - allow); gap[k] += g; tl[n] = (allow, c, k)
            fac = lambda v: "" if not v or not allow else f"{v/allow:.2f}"
            rows.append(["line", f"{T:.0f}", FAMS["abcd".index(s)], n, f2(d), f2(c), f2(b), f2(pub), f2(allow), fac(d), fac(c), fac(b), k, "D on levers CSVs"])
        anc = sum(net[s, "best"].get(n, 0) for n in ANC); cap = B - anc
        cen_cap = adj[s, "central"] - sum(net[s, "central"].get(n, 0) for n in ANC)
        room = T - anc
        summ[T, s] = dict(gap=gap, anc=anc, room=room, tl=tl)
        rows.append(["total", f"{T:.0f}", FAMS["abcd".index(s)], "TOTAL, omitted lines added", f2(adj[s, "documented"]), f2(adj[s, "central"]), f2(B), "", f2(T),
                     f"{adj[s,'documented']/T:.2f}", f"{adj[s,'central']/T:.2f}", f"{B/T:.2f}", "reached on paper" if B <= T else "not reached by the best stack", "D"])
        rows.append(["capture_only", f"{T:.0f}", FAMS["abcd".index(s)], "capture lines, with ancillaries held at the best stack", "", f2(cen_cap), f2(cap), "", f2(room),
                     "", "" if room <= 0 else f"{cen_cap/room:.2f}", "" if room <= 0 else f"{cap/room:.2f}", "impossible: ancillaries alone exceed the target" if room <= 0 else "", "D"])
print("\n   (b) at $100 by line: central, allowed, factor, closure")
for n, (a, c, k) in summ[100., "b"]["tl"].items(): print(f"     {n:44s} {c or 0:6.1f} {a:6.1f} {(c or 0)/a if a else 0:5.1f}x {k}")
print("\n2. FACTORS (documented / central / best over target) and where the central gap closes")
for T in TARGETS:
    for s in "abcd":
        g = summ[T, s]["gap"]; G = sum(g.values()) or 1
        print(f"  ${T:.0f} ({s}) {adj[s,'documented']/T:6.1f} {adj[s,'central']/T:6.1f} {adj[s,'best']/T:6.2f}  gap from central: " + "; ".join(f"{k} {v/G:.0%}" for k, v in g.items() if v)
              + f" | capture-only factor central, ancillaries at best: {float(next(r[10] for r in rows if r[0]=='capture_only' and r[1]==f'{T:.0f}' and r[2][1]==s) or 'nan'):.1f}")
        top = sorted(summ[T, s]["tl"].items(), key=lambda z: -((z[1][1] or 0) - z[1][0]))[:3]
        print("        largest: " + "; ".join(f"{n} {c:.1f} -> {a:.1f} ({c/a:.1f}x)" for n, (a, c, k) in top))

# ------------------------------------------------------------ 3. ancillary share, and what "$5 capture-only" means
print("\n3. ANCILLARY SHARE: compression+transport+storage/sink, monitoring, owner's, decommissioning")
AR = {}
for s in "abcd":
    for c in CASES:
        L, A = full[s, c], adj[s, c]; v = lambda *n: sum(L.get(x, 0) for x in n)
        g, m, o, d = v(*ANC[:3]), v(ANC[3]), v(ANC[4]), v(ANC[5]); anc = g + m + o + d; cap = A - anc
        five = 5 + g + m + (o + d) * 5 / cap                   # owner's costs and decommissioning shrink with the plant
        AR[s, c] = (g, m, o, d, anc, cap, anc / A, five, 5 + anc)
        rows.append(["ancillary_share", "", FAMS["abcd".index(s)], c, "", "", f2(A), "", f2(cap), "", "", f"{anc/A:.3f}",
                     f"compress+transport+store {v(ANC[0]):.2f}+{v(ANC[1]):.2f}+{v(ANC[2]):.2f}; monitoring {m:.2f}; owner {o:.2f}; decommissioning {d:.2f}; $5 capture-only means {five:.1f} all-in ({5+anc:.1f} if owner's costs do not shrink)", "D"])
        print(f"  ({s}) {c:11s} gas chain/sink {g:6.1f} ({g/A:4.0%}) MRV {m:5.1f} ({m/A:4.0%}) owner {o:5.1f} ({o/A:4.0%}) decom {d:4.1f} ({d/A:3.0%}) | all {anc:6.1f} = {anc/A:4.0%}; capture-only {cap:6.1f}; $5 capture-only = {five:.1f} all-in ({5+anc:.1f})")

# ------------------------------------------------------------ 4. slag on a shore: reaction needed for each target
# Challenge note, seawater evidence cases: haul charged, Puro fee, undiscounted, uptake 0.7 (central).
hd = [list(r.values()) for r in read("challenge", "lines.csv")]
def ev(route, case, kind="undiscounted", line="TOTAL"):
    hit = [r for r in hd if r[0] == route and r[1].startswith(case) and "Puro" in r[1] and kind in r[1].split("; ")[-1]
           and r[2].startswith(line) and (kind != "discounted" or "undiscounted" not in r[1])]
    assert len(hit) == 1, (route, case, kind, line, len(hit)); return float(hit[0][3])
SHORE = {c: ev("tidal shore, evidence", c) for c in ("documented", "central", "favorable")}
WATER = {c: ev("slag to cooling water, evidence", c) for c in ("central", "favorable")}
OV, SNF, UPTAKE, EQ = 1.10, .95, .7, 10.7
mrv = ev("tidal shore, evidence", "central", line="MRV")
haul100 = ev("tidal shore, evidence", "central", line="load and haul") * .15                        # $/gross t at full reaction
haul100d = ev("tidal shore, evidence", "central", "discounted", "load and haul") * .15
YLD = EQ * UPTAKE * 44.01e-3
print(f"\n4. SLAG ON A SHORE (challenge evidence cases): documented {SHORE['documented']:.0f}, central {SHORE['central']:.0f}, favorable {SHORE['favorable']:.0f}; "
      f"cooling water central {WATER['central']:.0f}, favorable {WATER['favorable']:.0f} $/net t")
SX = {}
for T in TARGETS:
    x, xd = (h / (T * SNF / OV - mrv) for h in (haul100, haul100d)); SX[T] = (x, x * EQ, 1 / (YLD * x * SNF))
    print(f"  ${T:.0f}: {x:.1%} must react in ten years = {x*EQ:.2f} eq/kg ({xd:.0%} with tonnes discounted); {SX[T][2]:.0f} Mt slag per Mt net")
    rows.append(["open_route", f"{T:.0f}", "gravel slag on a tidal shore", "share of slag that must react in ten years", f2(SHORE["documented"]), f2(SHORE["central"]), f2(SHORE["favorable"]), "", f"{x:.3f}", "", "", "",
                 f"{x*EQ:.2f} eq/kg at uptake 0.7 ({xd:.1%} with tonnes discounted); {SX[T][2]:.0f} Mt slag per net Mt; land analog 3.6%, central 15% assumed; permits, spreading and metals unpriced", "D on A"])
for name, w, c, b, note in (("fresh waste lime in thin layers", 1193, 52, 7.3, "humid site, assumed area and unused lime; arid unirrigated 7.6-13.4; a liner gives about 10-80; runoff control unpriced"),
                            ("microbes on farm soil", 197, 62, 8.3, "checker gives about a 10% chance of a real 0.5 t/ha/y"),
                            ("magnesia looping", 540, None, 54, "one model's low end plus $8; omits monitoring and owner's costs, so frontier does not use it (its range is 100-540)"),
                            ("slag in cooling water, haul charged", None, round(WATER["central"], 1), round(WATER["favorable"], 1), "challenge seawater evidence cases, ground slag; tens of kt CO2/y per outfall"),
                            ("crushed silicate on cropland", 450, None, 73, "field-data range 73-450 (frontier); monitoring excluded")):
    for T in TARGETS:
        rows.append(["open_route" if "loop" not in name else "machine_model", f"{T:.0f}", name, "TOTAL as in the notes", f2(w), f2(c), f2(b), "", f2(T), "" if w is None else f"{w/T:.2f}", "" if c is None else f"{c/T:.2f}", f"{b/T:.2f}", note, "N"])
lime = 3.5 / NF["d", "best"]
print(f"  waste-lime machine: {lime:.1f} Mt wet lime per net Mt; {lime*.15:.2f} Mt/y for one 0.15 Mt site; {1/.15:.0f} sites for 1 Mt/y")

# ------------------------------------------------------------ 5. what solid amine must show for $100; what the graft can say
nfb = NF["b", "best"]; slack = (100 - adj["b", "best"]) * nfb
UPT = .90
perK = .075 / UPT * 1.38 * (1 + IDCF) + .032 * 1.38 / UPT            # owner's multiplier, IDC, 3.2%/y upkeep, as in levers (b) best
chamber = 29.5 + slack / perK; sorb = 14.4 + slack
print(f"\n5. SOLID AMINE at $100: slack ${slack:.1f}/gross t. Spent on one item only: sealed chamber up to ${chamber:.0f} per t/yr (best 29.5, central 92), or sorbent up to ${sorb:.1f}/t")
print("   sorbent use allowed, kg/t: " + ", ".join(f"{sorb/p:.1f} at ${p}/kg" for p in (4.8, 10, 12.44, 15)) + "; early plants 3-7.5")
work = .75 * 2.361344975; perkg = work * .0440095              # t CO2 per t sorbent per cycle = kg/kg
cyc = lambda cost, p: p * 1000 / (perkg * cost)
g16 = 12.44 * 1000 / (perkg * 16000)
print(f"   graft E at full pass: {work:.2f} mol/kg usable; {cyc(sorb,12.44):.0f} cycles at $12.44/kg to stay inside that; at 16,000 cycles ${g16:.1f}/t (factory note: 9.97)")
print(f"   (b) best with that sorbent line: {adj['b','best'] - (14.4 - g16)/nfb:.0f}; so it cannot reach $50. Free sorbent: {adj['b','best'] - 14.4/nfb:.0f}")

# ------------------------------------------------------------ 6. learning arithmetic, judgment product
print("\n6. LEARNING from $516 at 10,000 t, no floor: cumulative Mt")
for T in TARGETS:
    print(f"  ${T:.0f}: " + "; ".join(f"{int(q*100)}% {1e4*2**(math.log(T/516)/math.log(1-q))/1e6:,.0f} Mt" for q in (.1, .15, .2)))
P_OP, P_COST = .5, {100: .15, 50: .04, 20: .01}
print("   judgment: " + ", ".join(f"${t}: {P_OP}x{p} = {P_OP*p:.3f}" for t, p in P_COST.items()))
for t, p in P_COST.items():
    rows.append(["judgment", str(t), "any class A route, 1 Mt/y, before 2040", "chance (judgment, not data)", "", "", "", "", f"{P_OP*p:.3f}", "", "", "", f"operates at 1 Mt/y {P_OP} x cost met if it does {p}", "A"])

write("targets.csv", ["kind", "target_usd", "stack", "line", "documented", "central", "best", "lowest_published", "allowed_at_target", "factor_from_documented", "factor_from_central", "factor_from_best_or_share", "closure_or_note", "tag"], rows)

# ------------------------------------------------------------ 7. steps
T_ = {r["id"]: r for r in read("tests", "tests.csv")}
def existing(i): return float(T_[i]["cost_kusd"]), float(T_[i]["months"])
S = []
def step(t, n, i, what, who, ok, kill, k, m, shows, not_, need=""):
    S.append([t, n, i, what, who, ok, kill, f"{k:g}", f"{m:g}", "A", shows, not_, need])
step(100, 1, "R1", "Independent engineer prices one matched solid-amine plant: sealed chamber, fans, low-carbon heat, all lines on one basis", "desk study, qualified process engineer",
     f"total at or below $100 at a 7.5% charge, with the sealed chamber at or below ${chamber:.0f} per t/yr installed, fans at or below 400 kWh/t and a named low-carbon heat source at $3/GJ",
     "total above $100 even with the sorbent line held at its best value ($14.4 per gross tonne)", 20, 1.5, "whether any 1 Mt/y machine stack has room for $100", "sorbent life, or that the plant works", "owner's approval to hire and contact")
step(100, 2, "R2", "Age a purchasable amine sorbent outdoors for a year; weigh what is replaced", "bench and rooftop rig, laboratory", f"sorbent use times quoted price at or below ${sorb:.0f} per gross tonne ({sorb/15:.1f} kg/t at $15/kg)",
     "projected line above that even at the $4.8/kg material floor (" + f"{sorb/4.8:.1f} kg/t)", 200, 15, "the largest line of the stack", "plant cost; behaviour beyond a year", "gate: R1")
k, m = existing("C3")
step(100, "2b (optional)", "C3", "The project's 50 mg joint CO2 and water screen of graft E", "bench, laboratory", "PASS_SCREEN: at least 2.361 mol/kg CO2, at most 1.617 mol/kg water, half-time at most 9.45 min, then measured useful release",
     "REJECT in the bench note's bounds", k, m, "whether this one graft deserves an ageing test in R2", "working capacity, life, cost; a miss does not reject other amines", "gate: R1; synthesis and laboratory")
step(100, 3, "R3", "Sealed low-fan contactor module, about 100 t/y, metered", "pilot, developer or university", "fans at or below 400 kWh/t, heat at or below 4 GJ/t, 85% uptime over six months", "fans above 1,000 kWh/t or uptime below 50%", 4000, 30, "energy and sealing at module size", "cost at 1 Mt/y", "gates: R1, R2")
step(100, 4, "R4", "10-50 kt/y plant with audited accounts for a year, CO2 stored", "company", "audited cost with a published scale rule at or below $100", "above $200 on the same rule", 75000, 60, "a cost instead of a price", "1 Mt/y itself", "gate: R3")
wmax = .5 * (1 + (50 - adj["c", "best"]) / net["c", "best"]["water"])
print(f"   (c) reaches $50 only with clean water at or below ${wmax:.2f}/m3, all else at best; {1/.094/NF['c','best']:.0f} Mt slag fines per net Mt")
def shore_plot(t, n):
    step(t, n, "R7", "Paired intertidal gravel-slag beds, sampled at 0.5, 1, 2, 3 and 5 years: Ca and Mg lost from the slag against an immobile element, less carbonate and brucite formed, with metals",
         "field plot", f"cumulative release reaches {SX[t][0]:.0%} of 10.7 eq/kg ({SX[t][1]:.1f} eq/kg) beyond the control, at any sampling, metals within permit",
         f"at 5 years the upper bound of the fitted ten-year value is below {SX[t][0]:.0%}, or a metals breach; no earlier result kills on yield", 1200, 60,
         "the cumulative share that sets this route's cost", "1 Mt/y, or uptake of the matching CO2 from air", "gates: R5; permit")
k, m = existing("L1")
step(50, 1, "L1", "Finish the paper trail for idle waste lime", "desk study", f"idle lime of {lime:.1f} Mt/y wet in clusters of at least {lime*.15:.2f} Mt/y, no kiln outlet, not already carbonated", f"no cluster above {lime*.15:.2f} Mt/y: sets aside the waste-lime machine and thin layers", k, m,
     "whether the lowest machine stack has a feedstock", "access, uptake or cost", "letters need the owner's approval")
step(50, 2, "R5", "Law and supply of slag for shore placement: permits, current use, distance", "desk study, then a lawyer's view", f"one jurisdiction that allows placement outside research and has unused slag near a tidal coast: {SX[50][2]:.0f} Mt/y for 1 Mt/y net if {SX[50][0]:.0%} reacts, {SX[20][2]:.0f} if {SX[20][0]:.0%} does", "no lawful path, or all slag already sold", 8, 1, "whether a shore plot is worth buying", "reaction or metals", "")
shore_plot(50, 3)
k, m = existing("C2")
step(50, 4, "C2", "Wet sheets in wind; soda liquor through a lime column", "bench, laboratory", "sheets stay apart at 10 m/s, or 90% conversion in 8 h with permeability above 1e-5 m/s", "both fail: the waste-lime stack stays above $50", k, m, "whether an $8-9 saving is real", "a built plant; leachate and soda disposal", "gate: L1")
step(50, 5, "C1, stages 1-2", "Humidity-swing resin in a closed chamber; slag column fed 2-10% CO2", "bench, laboratory", f"at least 0.4 mol/kg into gas of at least 3% CO2; at least 45 kg/t with under 15% slip; and clean water quoted at or below ${wmax:.1f}/m3 at a dry site", "below either laboratory mark, or water dearer than that", 100, 6, "whether the lowest-cost paper machine has a working cycle and sink", "resin life, dust, cost", "independent of L1; stages and marks from the plant note")
step(50, 6, "R6", "One 1 kt/y field unit on the surviving route, paired with an untreated plot", "field pilot", "at least 1,000 t net in 12 months, with every measured line at or below its $50 allowance in targets.csv", "below 500 t net, or any one measured line above $50", 3000, 24, "net uptake in weather at one site", "supply or cost at 1 Mt/y", "gates above")
k, m = existing("M1")
step(20, 1, "M1", "Re-analysis of open field data on weathering microbes (test plan rank 1)", "desk study", "lower bound at or above 2.0 t/ha/y", "upper bound below 0.9 t/ha/y (the plan's figure for $20; its own 4.8 stop mark is for $5), or starting carbonate explains the gain", k, m, "whether the headline gain survives by field", "a silicate source; likeliest result is hold", "owner's approval of one 36.5 kB download")
k, m = existing("E1")
step(20, 2, "E1", "What is left of the alkaline effluent screen (rank 3; run, on hold; L1, rank 2, is listed under $50)", "desk study", "a site at or above 24 kt CO2/y; 1 Mt/y needs about 42 of them", "no reporting site above 24 kt CO2/y", k, m, "whether any site beyond Rosignano (19-26 kt/y, $12-64) exists on paper", "that acid use can stop; 1 Mt/y", "a person to run one regulator query")
k, m = existing("W1")
step(20, 3, "W1", "Dissolution of real quarry fines in river water (rank 4)", "bench, laboratory", "about 90% dissolves and the fines are free", "below 50% dissolved; bought fines add about $71 and also miss", k, m, "whether the dissolved share allows about $10", "supply, capital, river permit", "free fines")
k, m = existing("H1")
step(20, 4, "H1", "Recirculated 3 m leachate column (rank 5; supplies only 0.1-0.4 Mt/y)", "bench, laboratory", "20 mmol/L out throughout", "below 10 mmol/L", k, m, "whether the leachate stays lime-saturated", "1 Mt/y; a published registry fee", "aged slag")
step(20, 5, "R5", "Law and supply of slag for shore placement (same step as for $50)", "desk study, then a lawyer's view", f"a lawful path beyond research and about {SX[20][2]:.0f} Mt/y of unused slag for 1 Mt/y net", "no lawful path, or no unused slag", 8, 1, "whether the shore, favorable case below $20, may be tried at all", "reaction or metals", "")
k, m = existing("L3")
step(20, 6, "L3", "Outdoor boxes of fresh lime in thin layers", "bench, outdoors", "at least 32 t/ha/y net at favorable costs", "below 32 t/ha/y", k, m, "uptake and crusting in one climate", "supply; an arid site", "gate: L1 finds lime in a humid climate")
shore_plot(20, 7)
write("steps.csv", ["target_usd", "order", "id", "step", "who", "pass_mark", "kill_mark", "cost_kusd", "months", "cost_tag", "a_pass_shows", "a_pass_does_not_show", "needs"], S)
print("\n7. STEPS"); [print(f"  ${r[0]} {r[1]} {r[2]}: ${r[7]}k, {r[8]} mo; pass: {r[5]}; kill: {r[6]}") for r in S]

# ------------------------------------------------------------ 8. ledger and sources
with open(os.path.join(UP, "levers", "ledger.csv"), newline="", encoding="utf-8") as fh: HEAD = next(csv.reader(fh))
G = []
for s in "abcd":
    for c in CASES:
        k = (s, c)
        G.append(["roadmap", f"{FAMS['abcd'.index(s)]}, {c}, omitted lines added", "AI synthesis of AI calculations", "mixed 2009-2026", f"{adj[k]*NF[k]:.1f}", f"{NF[k]:.3f}", f"{adj[k]:.1f}", f"{adj[k]:.1f}" if c == "best" else "", "A", SCALE[s],
                  "; ".join(full[k]), UNPRICED[s], "see targets.csv", "levers; regeneration; tests", "D on A"])
for T in TARGETS:
    G.append(["roadmap", f"unground slag on a tidal shore, reaction needed for ${T:.0f}", "AI calculation", "mixed 2014-2025", f"{T*SNF:.1f}", f"{SNF}", f"{T:.1f}", "", "A", "1 (assumed)", "loading and haul; monitoring with Puro fee; 10% overhead",
              "permit; spreading; metals; slag purchase; baseline uptake", f"{SX[T][0]:.1%} of the slag must react in ten years; 3.6% in the land analog", "challenge", "D on A"])
write("ledger.csv", HEAD, G)
D = "2026-12-31"
SRC = [("levers", "../levers/README.md", "stacks, published values, conditions; waterfall.csv, targets.csv, ledger.csv read by the script"), ("regeneration", "../levers/regeneration/README.md", "lined pad about $8/t; jar and column pass marks"),
       ("contactor", "../levers/contactor/README.md", "rigid packing against hung sheets"), ("sorbent", "../levers/sorbent/README.md", "amine use 3-7.5 kg/t; prices"), ("operations", "../levers/operations/README.md", "upkeep rates"),
       ("learning", "../levers/learning/README.md", "start price, rates, cumulative tonnes"), ("plant", "../enrich/plant/README.md", "humidity-swing plant, kill marks, water price"), ("cycle", "../cycle/README.md", "free-energy cycles"),
       ("frontier", "../frontier/README.md", "routes and scale; routes.csv"), ("tests", "../tests/README.md", "current ranking M1, L1, E1, W1, H1; S1 retired; B1 run and set aside; tests.csv read by the script"), ("inplace", "../inplace/README.md", "thin lime, arid sites"),
       ("challenge", "../challenge/README.md", "slag to sea, seawater evidence cases; lines.csv read by the script"), ("slag_seawater", "../evidence/slag_seawater/README.md", "read through challenge"), ("biochar", "../biochar/README.md", "class B, outside targets"), ("sweep", "../sweep/README.md", "thirteen further candidates"), ("effluents", "../evidence/effluents/README.md", "test E1: hold"), ("soda_lakes", "../evidence/soda_lakes/README.md", "test B1: set aside"), ("waters", "../waters/README.md", "law section, effluent thresholds"), ("mrv", "../mrv/README.md", "monitoring cost"), ("ancillary", "../ancillary/README.md", "compression, storage, owner's costs"),
       ("claims", "../claims/README.md", "published prices, forecasts, deliveries"), ("microbial", "../microbial/README.md", "read through frontier and tests only"),
       ("airlab", "../../airlab/README.md", "published version of 30 Dec 2026: plant results"), ("bench", "../../airlab/bench/README.md", "published version: graft E thresholds"), ("factory", "../../airlab/factory/README.md", "published version: $12.44/kg, $9.97/t"),
       ("referee", "not in the repository", "AI referee's report on the summary, kept outside the repository")]
WEB = [("eisenberger2024", "https://arxiv.org/pdf/2411.15369", "preprint: 200 Pa contactor + 200 Pa routing, 5 m/s, 80% fan: 300 kWh/t for fans; about 400 with vacuum"),
       ("netl_qgess", "https://netl.doe.gov/projects/files/QGESSCostEstMethodforNETLAssessmentsofPowerPlantPerformance_022621.pdf", "Exhibit 3-7: TASC/TOC real 1.093 for a 3-year build (includes financing and escalation during construction)"),
       ("keith2018", "https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf", "capital recovery factor is applied to overnight capital cost: no interest during construction"),
       ("beuttler2019", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2019.00010/full", "projection: 400 kWh electrical and 1,600 kWh thermal per t; no fan split")]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[a, b, c + ("" if a == "referee" else " (repository note)"), D, "opened"] for a, b, c in SRC] + [[a, b, c, D, "opened"] for a, b, c in WEB])

# ------------------------------------------------------------ 9. targets on the reconciled stacks, 2025 dollars
# Added after the reconciliation. Writes two new files only; nothing above depends on it.
R = ("replication",)
Q = {}
for name, folder, col in (("a", "reconcile_machine", "usd_2025_per_net_t"), ("b", "reconcile_amine", "value_2025_usd_per_net_t_unless_noted")):
    for r in read(*R, folder, "quote.csv"): Q[name, r["item"].strip(), r["case"]] = float(r[col])
LOW = {(r["machine"], r["case"]): r for r in read(*R, "reconcile_lowest", "quote.csv")}
LIME = {(r["case"], r["climate"], r["area_ha"]): float(r["usd_per_net_t"]) for r in read(*R, "reconcile_lime", "quote.csv")}
RESIN, FILM = "humidity-swing resin", "hydroxide film, waste lime"
AI, CO = "RECONCILED all-in, class A", "RECONCILED capture only"
rec = {}                                                       # (stack, case) -> all-in, capture only
for c in CASES:
    for s in "ab": rec[s, c] = (Q[s, AI, c], Q[s, CO, c])
    for s, m in (("c", RESIN), ("d", FILM)): rec[s, c] = tuple(float(LOW[m, c][x]) for x in ("ruled_all_in", "ruled_capture"))
fan = Q["a", "sensitivity, all-in: fan contactor", "best"]
gas = Q["b", "sensitivity, all-in: heat from a gas boiler", "best"]
mine = float(LOW[RESIN, "best: water at 4.78 $/m3"]["ruled_all_in"])

print("\n9. RECONCILED STACKS (2025 dollars): ancillary share = (all-in - capture only) / all-in; what '$5 for capture only' means")
A9 = []
# The rebuilt after-capture lines were applied by their note to the calcium loop only: read the change in $/net t.
UP9 = {r["item"].split(",")[1].split(":")[0].strip(): float(r["frozen_low"] or r["frozen_central"]) for r in read("replication", "ancillary", "comparison.csv")
       if r["item"].startswith("machine all-in") and "at $30" not in r["item"]}
QN = {"a": "reconcile_machine", "b": "reconcile_amine", "c": "reconcile_lowest", "d": "reconcile_lowest"}
for s in "abcd":
    for c in CASES:
        full_, cap_ = rec[s, c]; anc = full_ - cap_
        low = ""                                               # owner's costs and decommissioning shrunk with the plant
        if (s, "line: decommissioning", c) in Q:
            own = "line: owner's costs" if s == "a" else "line: contingency and owner's costs"
            sc = Q[s, own, c] + Q[s, "line: decommissioning", c]
            low = f"{5 + anc - sc * (1 - 5 / cap_):.1f}"
        A9.append([FAMS["abcd".index(s)], c, f"{full_:.1f}", f"{cap_:.1f}", f"{anc:.1f}", f"{anc / full_:.3f}", low, f"{5 + anc:.1f}",
                   f"{full_ + UP9[c]:.1f}" if s == "a" else "", f"{(anc + UP9[c]) / (full_ + UP9[c]):.3f}" if s == "a" else "", "D on N",
                   f"replication/{QN[s]}/quote.csv" + ("; replication/ancillary/comparison.csv" if s == "a" else "")])
        print(f"  ({s}) {c:<11} all-in {full_:7.1f}; capture only {cap_:6.1f}; ancillary {anc:5.1f} = {anc / full_:4.0%}; $5 capture only = {low or '  - '} to {5 + anc:.1f} all-in")
# Sorbent use that lets the best amine stack meet a target, linear between two published sensitivities ($15/kg, 2019 dollars)
b3, b75, cyc3 = rec["b", "best"][0], Q["b", "sensitivity, all-in: early-plant use, 7.5 kg/t", "best"], Q["b", "CHECK: cycles to use 3 kg/t at 1.2 mol/kg", ""]
use = {T: 3 + (T - b3) * 4.5 / (b75 - b3) for T in (200, 150, 100)}
for T, u in use.items(): print(f"  amine best at ${T}: {f'{u:.1f} kg/t at $15/kg, about {cyc3 * 3 / u:,.0f} cycles' if u > 0 else 'impossible even with free sorbent'}")

# name: (documented, central, best, group). Carried figures point to the note that holds them.
SLAG = {r["case"]: float(r["usd_per_net_t"]) for r in read("replication", "reconcile_slag", "quote.csv") if r["case"] in ("CENTRAL", "FAVORABLE")}
SLAGT = {r["case"]: float(r["usd_per_net_t_time_charged"]) for r in read("replication", "reconcile_slag", "quote.csv") if r["case"] in ("CENTRAL", "FAVORABLE")}
MICB = next(float(r["value"]) for r in read("replication", "microbial", "checked.csv") if r["quantity"] == "best, protocol sampling")
                                                      # replication/microbial/README.md, checked best paper case, 13.8-30
def cell(*path_key):                                           # one value from a rebuild's checked CSV
    *path, key = path_key
    return next(r["value"] for r in read("replication", *path) if (r.get("quantity") or r.get("key")) == key)
ROCK = [float(x) for x in cell("croprock", "checked.csv", "checked_undiscounted").split(" / ")]        # central, best; 837 / 180 with the wait charged
WW = {n: (float(cell("effluent", "check.csv", f"check_central_{n}_consent_granted")), float(cell("effluent", "check.csv", f"check_best_{n}_consent_granted"))) for n in (20000, 100000, 500000)}
LCH = {r["case"]: float(r["value"]) for r in read("replication", "leachate", "check.csv") if r["quantity"] == "net" and r["value"] != "none"}
FINES = [float(cell("riverfines", "check.csv", k)) for k in ("cost: favorable, fines already fine enough (no mill)", "cost: favorable")]
# Last rebuilds: oxide looping (full machine stacks) and four small in-place cases
LOOP = {(r["variant"], r["case"]): r["checked"] for r in read("replication", "looping", "comparison.csv") if r["variant"] in ("caoh2_oxyfuel", "mgo_oxyfuel", "caoh2_electric")}
LNAME = {"caoh2_oxyfuel": "lime looping, gas kiln", "caoh2_electric": "lime looping, electric kiln", "mgo_oxyfuel": "magnesia looping, gas kiln"}
CWS = {c: float(next(r["usd_per_net_t"] for r in read("replication", "reconcile_slag", "quote.csv") if r["case"] == f"cooling water, {c}")) for c in ("CENTRAL", "FAVORABLE")}
TAIL = {r["key"]: float(r["value"]) for r in read("replication", "tailings", "check.csv") if r["key"] in ("a_central", "a_best", "b_central", "b_best", "c_best")}
YARD = {r["quantity"]: r["checked"] for r in read("replication", "limeyards", "comparison.csv")}
YHUM, YDRY = (float(x.split()[0]) for x in YARD["cost favorable, USD/net t"].split(";"))
ASH = next(r for r in read("replication", "ash", "check.csv") if r["key"] == "reconciled_usd_per_net_t")
# Not at 1 Mt/y, or no such site known: listed apart, never counted as reaching a target. (name, central, best)
SMALL = [*((f"wastewater, hypothetical {n // 1000} kt/y site with consent", *WW[n]) for n in WW), ("recirculated leachate, 0.1 Mt/y", LCH["central"], LCH["favorable"]), ("recirculated leachate, 0.4 Mt/y", None, LCH["favorable, programme 0.4 Mt/y"]),
         ("quarry fines in rivers, 50 kt/y, no mill", None, FINES[0]), ("quarry fines in rivers, 50 kt/y, with mill", None, FINES[1]),
         ("ground slag in one cooling-water outfall, 0.03-0.08 Mt/y", CWS["CENTRAL"], CWS["FAVORABLE"]), ("mine tailings in thinner lifts, one large mine", TAIL["a_central"], TAIL["a_best"]),
         ("mine tailings tilled, one large mine", TAIL["b_central"], TAIL["b_best"]), ("mine tailings with enzyme or microbes, paper only", None, TAIL["c_best"]),
         ("Estonian ash fields worked in place, at most 0.03 Mt/y", float(ASH["central"]), float(ASH["best"])),
         *((f"old lime yards tilled, {k}, 0.01-0.1 Mt/y", float(YARD["cost central, USD/net t"]), v) for k, v in (("humid", YHUM), ("dry", YDRY)))]
ROUTES = [("solid amine, saline storage", *(rec["b", c][0] for c in CASES), "machine"), ("calcium loop, saline storage", *(rec["a", c][0] for c in CASES), "machine"),
          *((LNAME[v], *(float(LOOP[v, c]) if LOOP[v, c] else None for c in CASES), "machine") for v in LNAME),
          ("resin into mineral waste", *(rec["c", c][0] for c in CASES), "machine on waste"), ("hydroxide film on waste lime", *(rec["d", c][0] for c in CASES), "machine on waste"),
          *((f"thin lime, {k}, 25,000 ha", *(LIME[c, k, "25000"] for c in ("documented", "central", "favorable")), "in place") for k in ("humid", "arid")),
          ("shore slag", None, SLAG["CENTRAL"], SLAG["FAVORABLE"], "in place"),
          ("farm microbes (effect and storage class unproven)", None, None, MICB, "in place"),
          ("crushed rock on cropland", None, ROCK[0], ROCK[1], "in place")]
# Left out: class B and ocean nutrients (replication/biomass, replication/ocean; not class A); the all-levers waste-lime stack (19.6 unlined, 32 lined; untested levers); the one real wastewater works (27-87, 15-24 kt/y); shore slag at $15 (small site only).
WHY = {200: ("a mature 1 Mt/y plant: installed contactor and pellet reactor costs, or amine lasting about 4,000 cycles (4.8 kg/t at $15/kg; the best value of $165 assumes 6,300) with nearly carbon-free heat; low-carbon power at $30/MWh", .16, "3-18%",
             "several unlike routes could meet it, and a solid-amine developer, not a loop vendor, projects $185-251 for 2035, but the central machine values are $421-740 (oxide looping, 186 at its best), $249 (loop; $260 on the rebuilt after-capture lines) and $371 (amine), and shore slag now costs about 130, or 165 with a time charge; crushed rock on cropland is 127 at best (180 with the wait charged) but 417 at central"),
       150: ("idle lime, or clean water in dry air beside slag; for shore slag, half of each 5 mm grain reacting in ten years", .06, "0.5-8%", "no waste-free machine reaches it even at best; crushed rock does at best only if 85% weathers in 30 years; at central values only thin lime and undiscounted shore slag do"),
       100: ("idle lime in a humid climate, workable 3 cm deep (10 cm gives $105-108), 6-9 Mt/y wet for 1 Mt/y net; or the waste-fed machines at best, the resin only with water cheaper than a desert plant has paid", .03, "0.3-5%", "one route is left at central values, humid thin lime, with no site"),
       50: ("the same lime with every main input favorable, or half of 20 mm slag lumps reacting and hundreds of km of new shore a year", .008, "0.05-2%", "nothing reaches it at central values any more"),
       20: ("every main lime input favorable at once, or the seller's column result holding in fields every year", .002, "below 0.5%", "one class A paper case is left, with no site")}
CHECKER = {200: "5% (2-10%)", 150: "2% (0.5-5%)", 100: "1% (0.2-3%)", 50: "0.2% (below 1%)", 20: "0.1% or less"}   # second session's judgment, README
for v, nm in LNAME.items():                                    # all-in only: that note gives no capture-only split
    for c in CASES: A9.append([nm + ", saline storage", c, LOOP[v, c] or "no net removal"] + [""] * 7 + ["D on N", "replication/looping/comparison.csv"])
write("stacks_reconciled.csv", ["stack", "case", "all_in_usd_2025_per_net_t", "capture_only", "ancillary", "ancillary_share",
      "five_capture_only_as_all_in_owner_costs_scaled", "five_capture_only_as_all_in_owner_costs_kept",
      "all_in_with_rebuilt_after_capture_lines", "ancillary_share_with_rebuilt_lines", "tag", "source"], A9)
EXIST = .5                                                     # unchanged judgment: a 1 Mt/y class A programme runs before 2040 at any cost
N9 = []
print("  judgment, not calculation: 0.5 that such an operation exists at any cost, times")
for T, (dep, p, rng, why) in WHY.items():
    hit = lambda i, g: "; ".join(f"{r[0]} {r[i]:.3g}" for r in ROUTES if r[4] == g and r[i] is not None and r[i] <= T) or "none"
    chance = f"{EXIST * p:.4f}"
    N9.append([T] + [hit(3, g) for g in ("machine", "machine on waste", "in place")] + [hit(2, g) for g in ("machine", "machine on waste", "in place")]
              + ["; ".join(f"{s[0]} {s[i]:.3g}" for s in SMALL if s[i] is not None and s[i] <= T) or "none" for i in (2, 1)]
              + [dep, EXIST, p, chance, rng, CHECKER[T], why, "costs D on N; chances J", "replication/reconcile_*/quote.csv; replication/{microbial,croprock,effluent,leachate,riverfines,looping,tailings,limeyards,ash}/README.md"])
    print(f"  ${T}: best {N9[-1][1:4]}; central {N9[-1][4:7]}; small or hypothetical {N9[-1][7:9]}; chance {EXIST}x{p} = {EXIST * p:.1%} ({rng})")
print(f"  shore slag with the time charge: central {SLAGT['CENTRAL']:.0f}, favorable {SLAGT['FAVORABLE']:.0f}; loop on rebuilt after-capture lines: " + ", ".join(f"{c} {rec['a', c][0] + UP9[c]:.0f}" for c in CASES))
hum = next(r for r in read("replication", "reconcile_lime", "quote.csv") if (r["case"], r["climate"], r["area_ha"]) == ("central", "humid", "5000"))
big = next(r for r in read("replication", "reconcile_lime", "quote.csv") if (r["case"], r["climate"], r["area_ha"]) == ("central", "humid", "25000"))
for h in (hum, big):
    ny = float(h["net_t_ha_y"]) * float(h["area_ha"]) / 1e6
    print(f"  humid thin lime, central, {h['area_ha']} ha: {ny:.2f} Mt/y net, {ny * float(h['wet_cake_t_per_net_t']):.1f} Mt/y wet cake; 1 Mt/y net needs {1e6 / float(h['net_t_ha_y']):,.0f} ha and {h['wet_cake_t_per_net_t']} Mt/y")
for T in (200, 150):                                           # rock, all in, dollars per tonne of rock: (target - monitoring) x net t per t rock
    print(f"  crushed rock at ${T}: at most ${(T - 17) * .219:.0f}/t of rock at the best weathering, ${(T - 30) * .125:.0f}/t at the central (their costs 24 and 48)")
print(f"  loop best with fans {fan:.0f}; amine best with gas heat {gas:.0f}; resin best with delivered desalinated water {mine:.0f}")
write("targets_reconciled.csv", ["target_usd_2025", "best_machine_without_scarce_waste", "best_machine_on_waste", "best_in_place", "central_machine_without_scarce_waste",
      "central_machine_on_waste", "central_in_place", "best_but_below_1_Mt_or_no_known_site", "central_but_below_1_Mt_or_no_known_site", "depends_on_not_shown", "judged_chance_operation_exists", "judged_chance_cost_given_exists", "judged_chance", "judged_range", "checker_judged_chance", "reason", "tag", "source"], N9)
