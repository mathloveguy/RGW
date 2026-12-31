#!/usr/bin/env python3
"""Desk check D7: bought acid at Keqiao dyeing works and Chinese ammonia-soda works.

Stdlib only, deterministic (seed 20261231). Money in 2025 USD, tonnes CO2.
"t CO2-eq" = one mole of CO2 per equivalent of alkali destroyed (alkali_bound's basis).
The cost model is ../consent_e20/consent_e20.py's restatement of the site note, imported and
not changed; only the alkali load is replaced. Tags: S read in an opened source, N sibling
note, D derived, A assumed, U search summary or unopened.
Writes works.csv, jiangbin_balance.csv, results.csv, ledger.csv, sources.csv.
Corrected by a second AI session on 1 January 2027 (see the last README section).
"""
import csv
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "..", "consent_e20"),
           os.path.join(HERE, "..", "..", "..", "..", "projects", "carbon-capture", "routes", "consent_e20")):
    if os.path.isfile(os.path.join(_p, "consent_e20.py")):
        sys.path.insert(0, os.path.abspath(_p))
        break
import consent_e20 as C  # noqa: E402

PF, PP, SHARE = 0.02, 0.10, C.CHECK_SHARE          # settled consent chances [N consent_e20]
M_CO2 = 44.01
SIZES = {100: 152_000, 50: 342_000, 20: 1_060_000}  # consent_e20/thresholds.csv, settled [N]


def acid_eq(t, strength, molar, protons):
    """million equivalents a year in t tonnes of acid"""
    return t * strength * protons / molar


def co2eq(meq):
    return meq * M_CO2                              # t CO2-eq from million eq


def h2so4(t, strength=0.98):
    return acid_eq(t, strength, 98.08, 2)


sig = C.sig

# ------------------------------------------------------------------ documented purchases and doses
TONG = h2so4(450)                                   # Tongsheng mill, 98 % acid [S EIA]
YICHUAN = h2so4(190)                                # Yichuan mill [S EIA]
HENG = h2so4(2358, 0.28) + acid_eq(112, 0.21, 36.46, 1)          # Hengchen mill, planned [S EIA]
HENG_BASE = acid_eq(1860, 0.30, 40.0, 1) + acid_eq(558, 0.99, 40.0, 1)   # same table, lye and flakes
TONG_M3, YICHUAN_M3, HENG_M3 = 3.7637e6, 4.3570e6, 3.4499e6      # wastewater sent to sewer, m3/y [S]
CLUSTER_M3 = 170e6                                  # Keqiao dyeing wastewater a year [N alkali_bound]
MILL_DOSE = [TONG * 1e6 / TONG_M3, YICHUAN * 1e6 / YICHUAN_M3, HENG * 1e6 / HENG_M3]  # eq/m3

# Jiangbin: every chemical award labelled for 2026 [S]; delivery periods and strengths are not published [A]
JB_ACID_LOT = {"stage 1, Jan 2026": 35_200, "stage 1 again, May 2026": 15_600,
               "stage 2 lot 1, Aug 2026": 20_000, "stage 2 lot 2, Dec 2026": 13_000}
JB_HIGH_T = sum(JB_ACID_LOT.values())
JB_LOW_T = JB_HIGH_T - 15_600                       # if the May re-tender replaced undelivered January acid [A]
JB_MODE_T = (JB_LOW_T + JB_HIGH_T) / 2
JB = [h2so4(JB_LOW_T, 0.925), h2so4(JB_MODE_T, 0.95), h2so4(JB_HIGH_T, 0.98)]   # million eq
LYE1 = (54.46e6 / 842, 54.46e6 / 737)               # stage 1: only the value is published; 2026 prices bracket it [D on S]
LYE2, LYE_CARRY = 65_000, 52_000                    # stage 2 [S]; 2025's stage 4, awarded March 2026 (43.784 M / 842) [D on S]
LYE_T = (LYE1[0] + LYE2, sum(LYE1) / 2 + LYE2, LYE1[1] + LYE2 + LYE_CARRY)
LYE = [acid_eq(t, x, 40.0, 1) for t, x in zip(LYE_T, (0.30, 0.31, 0.32))]
JB_LIME = acid_eq(5_500 + 4_000, 0.90, 74.09, 2)    # both 2026 stages [S]; purity [A]
JB_BASE = [x + JB_LIME for x in LYE]
# solid ferrous sulfate: value / unit price; stage 1 publishes value only (stage 2 price used) [D on S]
FE_T = (9.48e6 / 937 + 11.85e6 / 943 + 3.3768e6 / 918) + (10.307e6 / 937 + 14.9937e6 / 943 + 3.672e6 / 918) \
    + (15.5106e6 / 1231 + 24.063e6 / 1234 + 4.7628e6 / 1134)
FE = [acid_eq(FE_T, x, 278.01, 2) for x in (0.85, 0.92, 1.0)]    # taken as FeSO4.7H2O [A]; 2 H+ per Fe oxidized, hydrolysed
JB_H2O2_T = 31_000 + 28_000                         # both 2026 stages [S]
H2O2_PER_FE = JB_H2O2_T * 0.275 / 34.01 / (FE_T * 0.92 / 278.01)     # mole ratio; 27.5 % [A]
NET_ACID = [JB[0] - JB_BASE[2], JB[1] - JB_BASE[1], JB[2] - JB_BASE[0]]       # sulfuric acid less bought base
NET_ALL = [NET_ACID[k] + FE[k] for k in range(3)]   # with iron acidity
SW_CEIL = h2so4(4 * 7_000)                          # Shaoxing Water: 7,000 t is one lot [S]; two lots, two stages [A]

MILL_CEIL = max(MILL_DOSE) * CLUSTER_M3 / 1e6       # million eq: every m3 at the highest sampled dose [A]
CLUSTER_CEIL = JB[2] + SW_CEIL + MILL_CEIL


def soda_meq(flow_m3, meq_per_l):
    return flow_m3 * meq_per_l / 1e6                # million eq


# clear distiller liquor: flow [S]; alkalinity acid would destroy, eq per m3 (= meq/L) [A]:
# 1 (pH 11), mode 3 (pH 11.5), 21.6 (800 mg/L Ca(OH)2 still dissolved, U)
SODA_ALK = (1.0, 3.0, 21.6)
FLOW_LYG, FLOW_SANYOU = 12e6, 23e6                  # m3/y [S yard capacity]; [D 2.3 Mt x 10 m3/t, A]
LYG = [soda_meq(FLOW_LYG, a) for a in SODA_ALK]
SANYOU = [soda_meq(FLOW_SANYOU, a) for a in SODA_ALK]
SANYOU_CHEM = 2.3e6 * 80e3 / 56.08 * 2 / 1e6        # all 80 kg CaO/t of the manual's high value [N]


# ------------------------------------------------------------------ expected cost
def worlds(load, n=C.N):
    """load = (low, mode, high) million eq or a single number; one world per draw"""
    rng, lrng = random.Random(C.SEED), random.Random(C.SEED + 1)
    out, keep = [], C.PAPER_MEQ
    for _ in range(n):
        x = load if isinstance(load, float) else C.tri(lrng, *load)
        C.PAPER_MEQ = x
        out.append(C.world(rng, True))
    C.PAPER_MEQ = keep
    return out


def expected(load, pf=PF, pp=PP, extra=1.0):
    ws = worlds(load)
    if extra != 1.0:                                # estuary penalty on tonnes only
        ws = [(w[0], w[1] * extra) + w[2:] for w in ws]
    m = C.means(ws, SHARE)
    e, net, _, _ = C.mix(m, pf, pp, 0.0)
    sp = C.spread(ws, pf, pp, SHARE, 0.0)
    return e, net, sp


MODE_COSTS = {"desk": 2.0e5, "permit": 2e6, "capex": 3e6, "mrv1": 5.5e5, "fte1": 1.5, "ovh": 0.20,
              "var": 1.0, "cond_mrv": 1.5, "protocol": 1.0e6}
LOW_COSTS = {"desk": 1.0e5, "permit": 0.5e6, "capex": 1e6, "mrv1": 3.0e5, "fte1": 0.5, "ovh": 0.10,
             "var": 0.2, "cond_mrv": 1.2, "protocol": 0.3e6}


def settled(meq, costs, hyd, eta, leak=1.0):
    """consent granted in full (not E20): cost per net tonne and net t/y"""
    chem = hyd + (1 - hyd) * 0.41
    net = meq * 1e6 * C.MCO2 * chem * eta * leak * 0.95
    w = (costs, net, meq * 1e3, False, False, 0.0, 0.0)
    cost, n, _ = C.outcome(w, "full", SHARE)
    return cost / n, n


WORKS_COLS = ["works", "what_neutralizes", "acid_documented", "alkali_destroyed_documented_t_co2eq_y",
              "ceiling_t_co2eq_y", "share_of_usd100_size_ceiling", "share_of_usd50_size_ceiling",
              "receiving_water", "tag", "source_keys"]


def works_rows():
    def r(name, what, acid, doc, ceil, water, tag, keys):
        return [name, what, acid, doc, "" if ceil is None else sig(ceil),
                "" if ceil is None else sig(ceil / SIZES[100]), "" if ceil is None else sig(ceil / SIZES[50]),
                water, tag, keys]
    return [
        r("Jiangbin pretreatment and No.2 plant, Keqiao",
          "bought sulfuric acid; also ferrous sulfate, hydrogen peroxide, lye and lime (Fenton-type treatment inferred)",
          "2026 awards: 35,200 + 15,600 + 20,000 + 13,000 t; 2025 stage 1: 16,000 t",
          sig(co2eq(JB[0])) + " to " + sig(co2eq(JB[2])) + " gross; none shown releasable while the Fenton-type step runs", co2eq(JB[2]),
          "piped on to Shaoxing Water or to an outfall in the Qiantang estuary", "S awards; D; A yearly total",
          "jb_acid_2026;jb_acid_2026_s1;jb_acid_2026_s1b;jb_acid_2026_s2l1;jb_lye_2026_s2;jb_lime_2026;keqiao_pa"),
        r("Shaoxing Water Treatment (main plant), Keqiao",
          "Fenton with air flotation; buys sulfuric acid, ferrous sulfate, hydrogen peroxide and lye",
          "7,000 t (2027 stage 1, lot 1); other lots not found", sig(co2eq(h2so4(7_000))) + " gross (one lot)", co2eq(SW_CEIL), "Qiantang estuary; outlet pH 6.4-6.6 (Sept 2017)", "S",
          "tongsheng_eia;sw_acid_2027;sw_feso4_2023;sw_lye_2027"),
        r("Tongsheng dyeing mill, Keqiao", "sulfuric acid to precipitate terephthalic acid from weight-reduction water",
          "450 t/y of 98 % (40 % in the existing plant)", sig(co2eq(TONG)), co2eq(TONG), "sewer to Jiangbin (limit pH 6-11)",
          "S; D", "tongsheng_eia"),
        r("Yichuan textile mill, Keqiao", "sulfuric acid (terephthalic acid step); 30 % lye 9,000 t/y bought for dyeing",
          "190 t/y of 98 %", sig(co2eq(YICHUAN)), co2eq(YICHUAN), "sewer to Jiangbin (limit pH 6-11)", "S; D", "yichuan_eia"),
        r("Hengchen dyeing mill, Keqiao",
          "dilute sulfuric and hydrochloric acid at its treatment station; lye and flake caustic bought for the same station",
          "2,358 t/y of 28 % H2SO4 and 112 t/y of 21 % HCl (planned)",
          sig(co2eq(HENG)) + " gross; less than its added base of " + sig(co2eq(HENG_BASE)), co2eq(HENG),
          "sewer to Jiangbin", "S; D", "hengchen_eia"),
        r("Yinan dyeing mill, Keqiao", "98 % sulfuric acid in its equalization tank", "quantity blanked in the public file",
          "not published", None, "sewer to Jiangbin (limit pH 6-11)", "S", "yinan_eia"),
        r("all Keqiao (both plants and all mills, one notional works)", "ceiling on assumptions", "",
          "", co2eq(CLUSTER_CEIL), "", "D on A", "tongsheng_eia;yichuan_eia;hengchen_eia;jb_acid_2026"),
        r("Lianyungang Soda (1.2 Mt/y; status today not confirmed)",
          "acid dosing at the waste-yard overflow, added for environmental management; hydrochloric acid tank",
          "quantity not published", "not published", co2eq(LYG[2]), "Xishu New River, then the sea; salt pans",
          "S; D on A", "lyg_pa"),
        r("Sanyou soda, Tangshan headquarters (2.3 Mt/y)",
          "clear liquor settled; company said it doses acid (2012); 2025 report: waste-acid neutralization project",
          "quantity not published", "not published", co2eq(SANYOU[2]), "Bohai Sea; salt pans", "S; D on A",
          "sanyou_2012;sanyou_ar2025"),
        r("Sanyou soda, chemical ceiling", "all alkali at 80 kg CaO per t destroyed by bought acid", "", "",
          co2eq(SANYOU_CHEM), "", "D on A", "sanyou_ar2025;manual_n"),
        r("Haihua soda, Weifang (1.2 Mt/y ammonia-soda line)", "nothing found on acid; line to be replaced by a no-waste-liquor process",
          "none found", "not published", None, "Laizhou Bay area", "S", "haihua_2026"),
        r("Fatou and Kunlun soda, Qinghai", "distiller waste to evaporation yards; no acid found", "none found", "0 found",
          None, "inland ponds, one leaking", "S", "caixin_qinghai"),
    ]


RES_COLS = ["deployment", "case", "usd_per_net_t", "net_t_per_yr", "p10", "median", "p90",
            "share_no_removal", "share_le_20", "share_le_50", "share_le_100", "what_it_assumes"]
EMPTY = [""] * 7


def results():
    rows = []
    JBN = "Jiangbin (Keqiao)"
    rows.append([JBN, "carried result (also documented-worst)", "no net removal", "0"] + EMPTY +
                ["Fenton-type step kept: its acid cannot be left out, so no alkalinity is freed"])
    e, n = settled(JB[1], MODE_COSTS, 0.875, 0.70)
    rows.append([JBN, "PAPER sensitivity: acid alone, consent held (not E20)", sig(e), sig(n)] + EMPTY +
                ["76,000 t/y acid; treatment assumed to need none of it; central costs"])
    e, n = settled(JB[2], LOW_COSTS, 1.0, 0.80)
    rows.append([JBN, "PAPER sensitivity: acid alone, every input at its best, consent held (not E20)", sig(e), sig(n)]
                + EMPTY + ["83,800 t/y of 98 % acid; no leakage; treatment assumed to need none of it"])

    def add(dep, case, load, note, **kw):
        e, n, sp = expected(load, **kw)
        rows.append([dep, case, sig(e), sig(n)] + [sp[k] for k in (
            "p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100")] + [note])

    add(JBN, "PAPER sensitivity: acid alone, 2/10/88", tuple(JB),
        "not a deployment: removes the treatment's acid at no cost and ignores bought base")
    add(JBN, "PAPER sensitivity: acid alone, 0.3/3/96.7", tuple(JB), "as above; low consent set", pf=0.003, pp=0.03)
    net = (max(NET_ALL[0], 0.0), NET_ALL[1], NET_ALL[2])
    add(JBN, "PAPER sensitivity: all chemicals netted, 2/10/88", net,
        "Fenton-type step replaced at no cost; acid plus iron acidity less bought base")
    add(JBN, "PAPER sensitivity: all chemicals netted, first phase only, 0.3/3/96.7", tuple(x / 2 for x in net),
        "as above; only the half that does not pass through Shaoxing Water's own Fenton step", pf=0.003, pp=0.03)
    add("Lianyungang Soda", "expected (E20)", tuple(LYG), "load from yard flow and assumed alkalinity; no acid tonnage published")
    add("Sanyou Tangshan", "expected (E20)", tuple(SANYOU), "load from assumed flow and alkalinity; may use its own waste acid")
    add("hypothetical: all Keqiao acid at one works", "expected (E20)", float(CLUSTER_CEIL), "ceiling on assumptions; no such works")
    add("hypothetical: all Keqiao acid at one works", "consent held (not E20)", float(CLUSTER_CEIL), "no such works",
        pf=1.0, pp=0.0)
    return rows


LED_COLS = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
            "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
            "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
            "source_keys", "tag"]


def ledger(rows):
    out = []
    for r in rows:
        dep, case, e, n = r[0], r[1], r[2], r[3]
        var = (case + ": " + dep) if case.startswith("expected") else (dep + "; " + case)
        paper = dep.startswith("hypothetical") or case.startswith("PAPER")
        num = "" if e == "no net removal" else e
        p10 = r[4] if r[4] not in ("", "no removal") else ""
        miss = ("consent not held (weights are AI judgment); uptake unmeasured; storage class A not shown for a "
                "river or estuary discharge; no registry method for leaving acid out; Chinese costs not used")
        if paper:
            miss = "PAPER CASE: " + ("no such works; " if dep.startswith("hypo") else "not an available deployment; ") + miss
        elif num and float(num) <= 20:
            miss = "site documented but alkali load assumed; " + miss
        out.append(["alkaline wastewater released without acid (class A)", var,
                    "AI model on public procurement and permit files; judged consent", 2025, "", "", num, p10, "A",
                    "" if n in ("", "0") else sig(float(n) / 1e6),
                    "desk work; application (also when refused); method development; capital; closure; O&M; "
                    "monitoring; staff; overhead; registry; acid leakage; CaCO3 loss",
                    miss + "; " + r[-1], "load far below the passing size; consent; base bought alongside acid",
                    "jb_acid_2026_s1;jb_acid_2026;jb_lye_2026_s2;lyg_pa;sanyou_2012;consent_e20", "D on A"])
    return out


W = "https://shaoxingwater.com/?type=newsinfo&S_id="
Z = "https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/"
SOURCES = [
 ("jb_acid_2025", W + "14020", "Jiangbin 2025 stage 1 concentrated sulfuric acid: 16,000 t at 514 yuan, 14 Feb 2025", "opened"),
 ("jb_acid_2026", W + "15231", "Jiangbin 2026 stage 2, lot 2: 13,000 t at 947 yuan, 2 Dec 2026", "opened"),
 ("jb_h2o2_2025", "https://shaoxingwater.com/amp.php?S_id=14056&type=newsinfo", "Jiangbin hydrogen peroxide 18,000 t at 950 yuan", "opened"),
 ("jb_lye_2027", W + "15317", "Jiangbin 2027 stage 1 liquid caustic: 39,000 t at 629 yuan; strength not stated", "opened"),
 ("jb_lime_2026", W + "15108", "Jiangbin 2026 stage 2 calcium hydroxide: 4,000 t", "opened"),
 ("jb_feso4_2025", W + "14034", "Jiangbin solid ferrous sulfate award 13.1 million yuan; tonnage not on the page", "opened"),
 ("jb_acid_2026_s1", W + "14736", "Jiangbin 2026 stage 1 acid: 35,200 t at 1,132 yuan, 20 Jan 2026", "opened by second session"),
 ("jb_acid_2026_s1b", W + "14945", "Jiangbin 2026 stage 1 acid, second tender: 15,600 t at 2,095 yuan, 26 May 2026", "opened by second session"),
 ("jb_acid_2026_s2l1", W + "15052", "Jiangbin 2026 stage 2 acid, lot 1: 20,000 t at 1,936 yuan, Aug 2026", "opened by second session"),
 ("jb_lye_2026_s1", W + "14921", "Jiangbin 2026 stage 1 lye: 54.46 million yuan; no tonnage", "opened by second session"),
 ("jb_lye_2026_s2", W + "15086", "Jiangbin 2026 stage 2 lye: 65,000 t at 737 yuan", "opened by second session"),
 ("jb_lye_s4", W + "14803", "Jiangbin stage 4 lye, 3 March 2026: 842 yuan/t, 43.784 million yuan (52,000 t)", "opened by second session"),
 ("jb_lime_2026_s1", W + "14776", "Jiangbin 2026 stage 1 calcium hydroxide: 5,500 t", "opened by second session"),
 ("jb_h2o2_2026_s1", W + "14746", "Jiangbin 2026 stage 1 hydrogen peroxide: 31,000 t at 787 yuan", "opened by second session"),
 ("jb_h2o2_2026_s2", W + "15085", "Jiangbin 2026 stage 2 hydrogen peroxide: 28,000 t at 880 yuan", "opened by second session"),
 ("jb_feso4_2026_s1", W + "14915", "Jiangbin 2026 stage 1 ferrous sulfate, lot 1 (lots 2, 3: S_id 14916, 14917): 9.48, 11.85, 3.3768 million yuan", "opened by second session"),
 ("jb_feso4_2026_s2", W + "15010", "stage 2, lot 1 (lots 2, 3: S_id 15009, 15008): 10.307 million at 937, 14.9937 at 943, 3.672 at 918 yuan/t", "opened by second session"),
 ("jb_feso4_2026_s3", W + "15202", "stage 3, lot 1 (lots 2, 3: S_id 15203, 15204): 15.5106 million at 1,231, 24.063 at 1,234, 4.7628 at 1,134; the 19,500 t printed for lots 1 and 3 does not match value/price", "opened by second session"),
 ("sw_acid_2027", W + "15214", "Shaoxing Water 2027 stage 1 concentrated sulfuric acid, lot 1: 7,000 t at 1,042 yuan, Nov 2026", "opened by second session"),
 ("jb_acid_2024", "http://www.china-zbycg.com/guest/info/4/438/257.html", "2024 tender: 9,800 t acid, six months, No.2 plant (search summary)", "could_not_open (timed out)"),
 ("sw_feso4_2023", W + "12737", "Shaoxing Water liquid ferrous sulfate: 260,000 t at 145 yuan, 2023", "opened"),
 ("sw_feso4_2026", W + "15304", "Shaoxing Water solid ferrous sulfate 13,500 t and 9,000 t, Dec 2026", "opened"),
 ("sw_lye_2027", W + "15232", "Shaoxing Water 2027 stage 1 liquid caustic 15,000 t", "opened"),
 ("sw_listing", "https://shaoxingwater.com/amp.php?type=news&S_id=140&page=3", "tender list; pages 1-60 of 295 read by second session (back to October 2025)", "opened (part)"),
 ("keqiao_pa", W + "8145", "Jiangbin 400,000 t/d post-assessment notice: phase 1 to the Qiantang via outfall pipe, phase 2 to Shaoxing Water", "opened"),
 ("tongsheng_eia", Z + "web2944/site/attach/0/e94a2e4f00a04e5fae2dfc54fd9358b1.pdf", "2018 EIA: acid 450 t/y; Jiangbin inlet pH 6-11, outlet 6-9; GB4287 limits 6-9; Shaoxing Water Fenton and outlet pH; mercerizing caustic recovery unit", "opened"),
 ("yinan_eia", Z + "web3001/site/attach/0/ab1f389f2a6644128526becf623c466d.pdf", "2024 EIA: acid used in equalization tank; quantities blank; Jiangbin self-monitoring pH within 6-9; phase 2 is conditioning, coagulation and oxidation ditch, phase 1 has ozone; both reach the Qiantang", "opened"),
 ("hengchen_eia", "https://jzweb-wy4.oss-cn-hangzhou.aliyuncs.com/u/2029227/ueditor/file/1015/2029227/1774581414584548.pdf", "2026 EIA: reagent table, wastewater volume, mercerizing recovery 300 t/d; no by-product acid allowed", "opened"),
 ("yichuan_eia", Z + "web3001/site/attach/0/0dd0b4a8409344148781b2db161a56bc.pdf", "2021 EIA: acid 190 t/y, lye 9,000 t/y, ferrous sulfate 2,800 t/y", "opened"),
 ("hongda_eia", Z + "web3001/site/attach/0/1279f97df3334ae4b06a25f6328a0f49.pdf", "approval letter; no acid figure", "opened (not used)"),
 ("keqiao_news_n", "https://www.chinanews.com.cn/sh/2026/03-06/10582351.shtml", "820,000 t/d capacity, over 170 Mt/y (read by alkali_bound)", "sibling note"),
 ("lyg_pa", "https://www.lygjc.com/new_detail/id/367.html", "2021 post-assessment notice: 1.2 Mt/y, yard 12 million m3/y, acid neutralization at overflow, HCl tank", "opened"),
 ("lyg_2014", "http://district.ce.cn/newarea/roll/201402/26/t20140226_2377272.shtml", "2014 press: about 8.5 million m3/y of strongly alkaline liquor to salt pans", "opened (curl)"),
 ("sanyou_2012", "https://finance.sina.cn/sa/2012-05-18/detail-ikftpnnx8049304.d.html?from=wap", "company: system pH 9-11, acid-dosing unit on discharged clear liquor, over 9 m3 waste per t", "opened"),
 ("sanyou_ar2025", "http://file.finance.sina.com.cn/211.154.219.97:9494/MRGG/CNSESH_STOCK/2026/2026-4/2026-04-25/12180724.PDF", "2025 annual report: soda 2.3 + 1.1 Mt/y; waste-acid neutralization project; no tonnage", "opened"),
 ("haihua_2026", "https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-02-26/c1701bf2-0482-4c46-b2b1-23c95a6156f2.PDF", "replace 1.2 Mt/y ammonia-soda line; new process has no waste liquor", "opened"),
 ("caixin_qinghai", "https://science.caixin.com/2023-12-02/102142278.html", "Fatou and Kunlun distiller-waste yards; leakage", "opened"),
 ("qinghai_gov", "http://www.qinghai.gov.cn/zwgk/system/2026/06/23/030102471.shtml", "Wucai soda waste handling", "could_not_open (timed out)"),
 ("soda_std_2008", "https://www.mee.gov.cn/gkml/hbb/bgth/200910/W020081105585763202474.pdf", "soda clean-production standard notes: about 10 m3 waste per t; clear liquor to CaCl2 or discharge", "opened"),
 ("manual_n", "https://environmentclearance.nic.in/writereaddata/Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf", "7-20-80 kg CaO per t (read by sibling notes)", "sibling note"),
 ("soda_freelime", "https://patents.google.com/patent/CN106365179B/zh", "500-800 mg/L Ca(OH)2 in distiller waste (search summary)", "search summary only"),
 ("keqiao_fenton_dosing", "https://ggb.sx.gov.cn/art/2022/9/6/art_1518854_58974188.html", "Jiangbin 120,000 t/d deep treatment lists a Fenton dosing room (search summary)", "could_not_open (timed out)"),
 ("fenton_paper", "http://zggsps.paperonce.org/OA/pdfdow.aspx?Sid=202215011", "Fenton at a Shaoxing dyeing plant", "could_not_open (timed out)"),
 ("fenton_paper2", "http://zggsps.paperonce.org/Upload/PaperUpLoad/c8cea522-9c24-4af1-952d-64cc7993d177.pdf", "2026 Shaoxing paper", "could_not_open (timed out)"),
 ("ixbang", "https://www.ixbang.com/bdrc/1002566-r330603/", "tender index; bot check, not retried", "could_not_open"),
 ("lyg_people", "http://js.people.com.cn/n2/2022/0526/c360303-35287787.html", "waste-yard project; certificate error", "could_not_open"),
 ("sanyou_site", "http://www.sanyou-chem.com.cn/sygfx/contents/1731/51914.html", "company news", "could_not_open (timed out)"),
 ("hubei_std", "http://sthjt.hubei.gov.cn/hjsj/hbbz/qthjbhbz/qjscbz/hjschb/201107/P020110701552760950892.pdf", "soda clean-production standard; text not readable", "opened (not used)"),
 ("gb31573", "https://cirs-group.com/files/attach/uploads/soft/150804/GB31573-2015.pdf", "inorganic chemicals discharge standard; encrypted, not read", "opened (not used)"),
]


def write(name, cols, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def balance():
    def row(name, v, unit, basis):
        return [name] + [sig(x) for x in v] + [unit, basis]
    M = "million eq/y"
    return [
        row("sulfuric acid awarded for 2026", (JB_LOW_T, JB_MODE_T, JB_HIGH_T), "t/y", "S; low if the May tender replaced January acid"),
        row("liquid caustic for 2026", LYE_T, "t/y", "D on S; high adds the 52,000 t awarded in March"),
        row("acid", JB, M, "D on S; strength A"),
        row("bought base (lye and lime)", JB_BASE, M, "D on S; strength A"),
        row("acid less bought base", NET_ACID, M, "D on S, A"),
        row("iron acidity", FE, M, "D on S, A"),
        row("acid plus iron acidity less base", NET_ALL, M, "D on S, A"),
        row("same, as CO2-eq", [co2eq(x) for x in NET_ALL], "t CO2-eq/y", "D; needs the Fenton-type step gone"),
        row("acid alone, as CO2-eq", [co2eq(x) for x in JB], "t CO2-eq/y", "D"),
        ["hydrogen peroxide per iron", "", sig(H2O2_PER_FE), "", "mol/mol", "D on S; peroxide strength 27.5 % A"],
    ]


def main():
    wr = works_rows()
    rr = results()
    write("works.csv", WORKS_COLS, wr)
    write("jiangbin_balance.csv", ["item", "low", "central", "high", "unit", "basis"], balance())
    write("results.csv", RES_COLS, rr)
    write("ledger.csv", LED_COLS, ledger(rr))
    write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"],
          [(k, u, t, "2027-01-01", s) for k, u, t, s in SOURCES])
    print("mill doses eq/m3", [sig(x) for x in MILL_DOSE], "mill ceiling t", sig(co2eq(MILL_CEIL)))
    print("JB t CO2eq", [sig(co2eq(x)) for x in JB], "acid Meq", [sig(x) for x in JB],
          "base", [sig(x) for x in JB_BASE])
    for r in balance():
        print(r)
    print("cluster", sig(co2eq(CLUSTER_CEIL)), "LYG", [sig(co2eq(x)) for x in LYG],
          "SY", [sig(co2eq(x)) for x in SANYOU], sig(co2eq(SANYOU_CHEM)))
    for r in wr:
        print(r[0], "|", r[3], "|", r[4], r[5])
    for r in rr:
        print(r[:11])


if __name__ == "__main__":
    main()
