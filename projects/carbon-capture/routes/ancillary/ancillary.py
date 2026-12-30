#!/usr/bin/env python3
"""Ancillary-cost ledger for air capture at <= $5 per net tonne. Stdlib only, no network.
Writes ledger.csv and items.csv beside this file. Tags: S source, D derived, A assumed, U unverified."""
import csv, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
# US GDP deflator, World Bank NY.GDP.DEFL.ZS (2020=100), opened 31 Dec 2026 [S]
DEFL = {2002: 71.661727, 2005: 77.394545, 2013: 89.934378, 2018: 97.070984, 2019: 98.673107, 2022: 112.000017,
        2023: 116.144258, 2024: 119.027387, 2025: 122.361625}
GBP_2024 = 1.0823805 / 0.8466166   # USD per GBP, 2024 average = 1.2785, ECB annual reference rates [S]
EUR_2025 = 1.12998 # USD per EUR, 2025 average, ECB [S]

def usd25(x, year):
    return x * DEFL[2025] / DEFL[year]

def crf(r, n):
    return r / (1 - (1 + r) ** -n)

# ---------- compression (McCollum & Ogden 2006 equations and constants) ----------
Z = [0.995, 0.985, 0.970, 0.935, 0.845]
K = [1.277, 1.286, 1.309, 1.379, 1.704]

def comp_kwh(p_out, stages):
    """kWh per tonne CO2, 0.1 MPa to p_out (MPa), compressor only, eta 0.75, 40 C inlet."""
    cr = (p_out / 0.1) ** (1 / stages)
    j = 0.0
    for z, k in zip(Z[:stages], K[:stages]):
        j += 1000 * z * 8.314 * 313.15 / (44.01 * 0.75) * k / (k - 1) * (cr ** ((k - 1) / k) - 1)
    return j / 3600.0          # kJ/t -> kWh/t

def pump_kwh(p_in, p_out, rho, eta=0.75):
    return (p_out - p_in) * 1e6 * (1000 / rho) / eta / 3.6e6   # per tonne of fluid

def compression(p_out, stages, pump_to, mt=1.0, cf=0.9, price=0.03, rate_crf=None):
    """Return dict of $/t (2025) for compressing mt million t/yr."""
    rate_crf = rate_crf or crf_base
    flow_day = mt * 1e6 / (365 * cf)                 # t per operating day at full flow
    kwh = comp_kwh(p_out, stages) + (pump_kwh(p_out, pump_to, 630) if pump_to else 0)
    kw = kwh * flow_day / 24
    ntrain = max(1, math.ceil(comp_kwh(p_out, stages) * flow_day / 24 / 40000))
    m = flow_day * 1000 / 86400 / ntrain             # kg/s per train
    capex05 = m * ntrain * (0.13e6 * m ** -0.71 + 1.40e6 * m ** -0.60 * math.log(p_out / 0.1))
    if pump_to:
        capex05 += 1.11e6 * (pump_kwh(p_out, pump_to, 630) * flow_day / 24 / 1000) + 0.07e6
    capex = usd25(capex05, 2005)
    fixed = capex * (rate_crf + 0.04) / (mt * 1e6)   # O&M factor 4 %/y (McCollum)
    energy = kwh * price
    return dict(kwh=kwh, kw=kw, capex=capex, capital_om=fixed, energy=energy, total=fixed + energy)

crf_base = 0.075

# ---------- documented inputs, converted to 2025 USD ----------
ipcc_store = usd25(0.5, 2002)       # IPCC SRCCS 2005 Table TS.9: geological storage $0.5-8 (2002$)
ipcc_mon = (usd25(0.1, 2002), usd25(0.3, 2002))   # same table: monitoring $0.1-0.3, additional
ipcc_floor = ipcc_store + ipcc_mon[0]
ipcc_t100 = usd25(1.0, 2002) * 100 / 250          # same table: $1 per 250 km at 40 Mt/y; linear in length [A]
gccsi = (usd25(2, 2024), usd25(10, 2024))         # GCCSI Dec 2025, onshore, good reservoir, open / closed; dollar year not stated, 2024 [A]
npc_floor = usd25(1, 2013)          # NPC 2019 ch.7 Table 7-2: $1-18 (2013$); the $1 is the IPCC 2005 low end
npc_se = usd25(3, 2019)             # NPC ch.7: SE US preliminary "as low as $3"
netl_best = usd25(5.97, 2023)       # NETL AGU24: Frio2 Texas, 4.3 Mt/y
netl_opt = usd25(5.49, 2023)        # NETL AGU24: Mt Simon3 all inputs optimistic
netl_ms1 = usd25(9.65, 2023)        # NETL QGESS: Mt Simon3 at 1.42 Mt/y
netl_t100 = (usd25(1.58, 2023), usd25(2.42, 2023))       # 100 km at 4.31 Mt/y
netl_ts = (usd25(10.00, 2023), usd25(16.48, 2023))       # guideline transport+storage
# McCollum app. table, 100 km, 2005$, MIT column, 2000 and 4000 t/d; interpolate log-log to 1 Mt/y
flow1 = 1e6 / (365 * 0.8)
exp = math.log(2.50 / 3.95) / math.log(2)
mc_t100 = usd25(3.95 * (flow1 / 2000) ** exp, 2005)
t10 = mc_t100 / 10                   # [A] cost proportional to length for a 10 km line
puro = 0.75 * EUR_2025              # Puro service fee tier 1-2 million CORC/y
verra = 0.23                        # Verra VCU issuance levy
mrv_min_min = usd25(15.2 * GBP_2024, 2024) # LSE appendix: mineralisation, Frontier 2022, one data point (text rounds to 16)
mrv_low_one = usd25(4 * GBP_2024, 2024)    # LSE Fig 3.2a: bottom of the survey range for ERW and for OAE, read off the figure at about GBP 4
mrv_oae = usd25(22 * GBP_2024, 2024)       # LSE: ocean alkalinity, survey mean of 2 respondents
mrv_min_gri = usd25(32 * GBP_2024, 2024)   # LSE: mineralisation, Grantham 2024
mrv_erw = usd25(42 * GBP_2024, 2024)       # LSE: ERW, Grantham 2024
mrv_daccs = usd25(2 * GBP_2024, 2024)      # LSE: DACCS, Grantham 2024
wood_vault = (usd25(12, 2022), usd25(18, 2022))   # Zeng & Hausmann 2022, $/tCO2
vault_total_low = usd25(10, 2022)   # Zeng & Hausmann abstract: whole chain $10-50/tCO2
feed = {p: usd25(p, 2022) / (0.90718 * 0.50 * 44 / 12) for p in (40, 70)}  # 50 % C [A]

c15 = compression(7.38, 5, 15.0)
c15_typ = compression(7.38, 5, 15.0, price=0.06)
c25 = compression(2.5, 4, None)
# NETL 2023 (DOE/NETL-2023/3907) natural gas processing case: compression 23.5 -> 2,215 psia with vendor quote,
# glycol dehydration, cooling, electrical plant, owner's costs, tax, labour. Dec 2018 $.
netl_kwh = 6120 * 8760 / 649255                   # total auxiliary load / CO2 at 100 % capacity factor
def netl_comp(coc18, price):                      # replace NETL's $5.0 power line by today's price
    return usd25(coc18 - 5.0, 2018) + netl_kwh * price
netl_055 = usd25(16.1, 2018)                      # as published, 0.55 Mt/y captured, $60/MWh
netl_1 = (netl_comp(14.1, 0.03), netl_comp(14.1, 0.06))   # Exhibit 5-37 read at 1.18 Mt/y available = 1 Mt/y at 85 %
netl_2 = netl_comp(12.2, 0.03)                    # same figure, right-hand end, 2.1 Mt/y captured
teg = usd25(0.58, 2018)                           # glycol make-up line, already inside the NETL total
water_kwh = 25 * pump_kwh(0, 2.5, 1000)     # 25 t water per t CO2 to 2.5 MPa, no lift
mode2_energy = (water_kwh + c25["kwh"]) * 0.03
mode2_floor = c25["capital_om"] + mode2_energy

# ---------- storage modes: ancillaries per GROSS tonne ----------
# Hard floor: reversible isothermal compression of ideal gas at 298 K (no losses, no capital), cheap power
def iso_kwh(p_out):
    return 8.314 * 298.15 * math.log(p_out / 0.1) / 44.01 * 1000 / 3600

P_CHEAP = 0.02      # $/kWh [A]
hard_i = iso_kwh(15.0) * P_CHEAP
hard_ii = (iso_kwh(2.5) + 25 * 2.5e6 / 3.6e6) * P_CHEAP     # plus reversible pumping of 25 t water

NF_BEST, NF_TYP = 0.97, 0.85   # Terlouw: up to 97 %; typical low-carbon [A] near Deutz 85.4 %

def budget(anc, nf):
    """Largest capture cost per gross tonne that still gives $5 per net tonne."""
    return 5.0 * nf - anc

modes = [
 # key, label, floor ancillaries, floor contents, typical ancillaries, typical contents, durability
 ("i_saline_hard_floor", "compressed CO2 to saline aquifer, thermodynamic compression floor (not buildable)",
  hard_i + ipcc_floor + verra, "reversible compression energy only at $0.02/kWh; IPCC storage + monitoring floor; Verra levy",
  c15["total"] + ipcc_floor + verra, "McCollum bare compressor; IPCC storage floor; Verra levy", "A"),
 ("i_saline_best_literature", "compressed CO2 to saline aquifer, lowest literature storage",
  c15["total"] + ipcc_floor + verra,
  "bare compressor to 15 MPa; capture on the storage site (no trunk line); IPCC storage + monitoring floor; Verra levy",
  netl_1[1] + netl_ts[0] + puro, "NETL complete compression plant; NETL guideline transport+storage; Puro fee", "A"),
 ("i_saline_netl_best_site", "compressed CO2 to saline aquifer, best NETL modeled site",
  c15["total"] + netl_best + verra, "compression; NETL best formation at 4.3 Mt/y; co-located; Verra levy",
  netl_1[1] + netl_ms1 + t10 + puro, "NETL complete compression plant; Mt Simon at 1.4 Mt/y; 10 km line; Puro fee", "A"),
 ("ii_dissolved_basalt", "CO2 dissolved in water, injected into basalt",
  mode2_floor + verra, "compression to 2.5 MPa; water pumping; Verra levy; wells and monitoring NOT priced",
  usd25(25, 2023), "Carbfix '<$25/t' Hellisheidi (includes mixed-gas capture; dollar year assumed 2023)", "A"),
 ("iii_in_place_today", "mineral or bicarbonate formed in place, documented MRV",
  mrv_low_one + verra, "lowest single survey answer for weathering or ocean alkalinity MRV (self-reported); Verra levy",
  mrv_erw + puro, "ERW MRV (Grantham 2024); Puro fee", "A"),
 ("iii_in_place_target", "same, IF model-based MRV reached $0.50/t (not demonstrated)",
  0.50 + verra, "assumed $0.50 MRV; Verra levy", 1.00 + puro, "assumed $1 MRV; Puro fee", "A"),
 ("iv_biomass_burial", "biomass burial (the biomass is the capture)",
  vault_total_low + verra, "bottom of the authors' whole-chain range; Verra levy; MRV not added",
  wood_vault[1] + feed[40] + puro, "wood vault; $40/dry ton residue; Puro fee", "B"),
]

COLS = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,"
        "net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
srcmap = {"i_saline_hard_floor": "srccs;verra;mccollum", "i_saline_best_literature": "mccollum;srccs;netl_ind;netl_qts;verra;puro", "i_saline_netl_best_site": "netl_agu;netl_qts;mccollum;netl_ind",
          "ii_dissolved_basalt": "carbfix;unconfined;mccollum", "iii_in_place_today": "lse;verra;puro",
          "iii_in_place_target": "lse", "iv_biomass_burial": "zeng_cbm;bt23;bt23_search"}
rows, summary = [], []
for key, label, fl, ftxt, ty, ttxt, dur in modes:
    left_f, left_t = budget(fl, NF_BEST), budget(ty, NF_TYP)
    summary.append((key, fl, ty, fl / NF_BEST, ty / NF_TYP, left_f, left_t))
    missing = "capture cost; overheads on capture plant"
    if key == "ii_dissolved_basalt":
        missing += "; water supply lift, wells, monitoring"
    rows.append(dict(route="ancillary", variant=key, evidence_class="AI calculation from models and fee schedules",
        basis_year=2025, gross_cost_usd_per_t=f"{fl:.2f}-{ty:.2f}", net_factor=f"{NF_BEST}-{NF_TYP}",
        net_cost_usd_per_net_t=f"{fl/NF_BEST:.2f}-{ty/NF_TYP:.2f}",
        lowest_credible_usd_per_net_t=f"{fl/NF_BEST:.2f}", durability_class=dur,
        scale_mt_per_yr_at_that_cost="", items_included=f"floor: {ftxt} | typical: {ttxt}",
        items_missing=missing, binding_constraint=label, source_keys=srcmap[key], tag="D"))
with open(HERE / "ledger.csv", "w", newline="") as f:
    w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)

# ---------- item table ----------
items = [
 ("compression to 15 MPa, 1 Mt/y, bare compressor model", c15["total"], c15_typ["total"], "mccollum", "D"),
 ("compression to 15 MPa, 1 Mt/y, complete plant with dehydration (starts at 0.16 MPa)", netl_1[0], netl_1[1], "netl_ind", "D"),
 ("compression, complete plant, NETL as published at 0.55 Mt/y", "", netl_055, "netl_ind", "S"),
 ("compression to 2.5 MPa + 25 t water/t pumped", mode2_floor, mode2_floor + (water_kwh + c25["kwh"]) * 0.03, "mccollum;unconfined", "D"),
 ("dehydration: glycol make-up (inside the NETL plant total)", teg, "", "netl_ind", "S"),
 ("transport: none (capture at storage site) / 10 km line", 0.0, t10, "mccollum", "A"),
 ("transport: 100 km pipeline (lowest at 40 Mt/y)", ipcc_t100, mc_t100, "srccs;netl_qts;mccollum", "S/D"),
 ("saline storage, IPCC 2005 low end + monitoring", ipcc_floor, "", "srccs", "S"),
 ("saline storage, GCCSI 2025 onshore good reservoir, 50-y monitoring (open / closed)", gccsi[0], gccsi[1], "gccsi", "S"),
 ("saline storage, NPC SE-US preliminary", npc_se, "", "npc7", "S"),
 ("saline storage incl. Class VI, 50-y care, financial assurance: NETL best site / Mt Simon 1.4 Mt/y", netl_best, netl_ms1, "netl_agu;netl_qts", "S"),
 ("saline storage, NETL Mt Simon, all inputs optimistic", netl_opt, "", "netl_agu", "S"),
 ("state stewardship fee, Ohio / Colorado (search summary only)", 0.03, 0.08, "state_fee", "U"),
 ("registry issuance", verra, puro, "verra;puro", "S"),
 ("registry, Puro retirement fee unless waived", "", 0.25 * EUR_2025, "puro", "S"),
 ("registry, Isometric buyer fee at 50-75 kt/y (pathway not shown)", "", 8.0, "isometric", "S"),
 ("monitoring of geologic storage (not added to mode i except in the IPCC floor)", ipcc_mon[0], usd25(63*GBP_2024, 2024), "srccs;lse", "S"),
 ("MRV mineralisation (type not stated; one data point each)", mrv_min_min, mrv_min_gri, "lse", "S"),
 ("MRV ocean alkalinity (lowest respondent / mean)", mrv_low_one, mrv_oae, "lse", "S"),
 ("MRV enhanced weathering (lowest respondent / Frontier 2024 mean)", mrv_low_one, usd25(205*GBP_2024, 2024), "lse", "S"),
 ("MRV enhanced weathering, survey mean", mrv_erw, "", "lse", "S"),
 ("biomass burial, whole chain, authors' range", vault_total_low, usd25(50, 2022), "zeng_cbm", "S"),
 ("biomass burial facility", wood_vault[0], wood_vault[1], "zeng_cbm", "S"),
 ("biomass residue at $40 / $70 per dry short ton", feed[40], feed[70], "bt23_search;bt23", "U"),
]
with open(HERE / "items.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["item", "lowest_2025usd_per_t", "typical_or_upper_2025usd_per_t", "source_keys", "tag"])
    for it in items:
        w.writerow([it[0]] + [f"{v:.2f}" if isinstance(v, float) else v for v in it[1:3]] + list(it[3:]))

if __name__ == "__main__":
    print("compression 15 MPa low/typ:", {k: round(v, 2) for k, v in c15.items()}, round(c15_typ["total"], 2))
    print("compression 2.5 MPa:", {k: round(v, 2) for k, v in c25.items()}, "water kWh", round(water_kwh, 1), "mode ii floor", round(mode2_floor, 2))
    print("hard floors: kWh %.1f / %.1f; $%.2f / %.2f" % (iso_kwh(15), iso_kwh(2.5), hard_i, hard_ii))
    print("NETL plant: kWh/t %.1f; as published 2025$ %.2f; 1 Mt/y %.2f / %.2f; 2.1 Mt/y %.2f; TEG %.2f" % (netl_kwh, netl_055, *netl_1, netl_2, teg))
    print("IPCC storage %.2f monitoring %.2f-%.2f floor %.2f transport100 %.2f; GCCSI %.2f-%.2f; MRV one respondent %.2f OAE mean %.2f; vault total %.2f" %
          (ipcc_store, *ipcc_mon, ipcc_floor, ipcc_t100, *gccsi, mrv_low_one, mrv_oae, vault_total_low))
    print("conversions: npc floor %.2f se %.2f netl best %.2f opt %.2f ms1 %.2f t100 %.2f-%.2f ts %.2f-%.2f mc100 %.2f t10 %.2f" %
          (npc_floor, npc_se, netl_best, netl_opt, netl_ms1, *netl_t100, *netl_ts, mc_t100, t10))
    print("puro %.2f MRV min %.2f %.2f erw %.2f daccs %.2f vault %.2f-%.2f feed %.2f %.2f" %
          (puro, mrv_min_min, mrv_min_gri, mrv_erw, mrv_daccs, *wood_vault, feed[40], feed[70]))
    print("mode: floor/gross, typ/gross, floor/net, typ/net, left floor, left typ")
    for s in summary:
        print(s[0], *[round(x, 2) for x in s[1:]])
    print("CRF")
    for r in (0.02, 0.0428, 0.05, 0.075, 0.10, 0.125):
        print(f"  r={r:.4f}", " ".join(f"n={n}:{crf(r, n)*100:.2f}%" for n in (15, 20, 30, 45)))
    # overheads and the largest affordable plant cost
    for label, proc, proj, own in (("mature low", 0.0, 0.15, 0.202), ("mature high", 0.10, 0.30, 0.202)):
        print("overnight multiplier on installed cost,", label, round((1 + proc) * (1 + proj) * (1 + own), 2))
    base = 1.202 * 0.075 + 0.02 + 0.02
    print(f"study baseline CRF 7.5%: $3/t buys TPC <= ${3/base:.0f} per t/y")
    for r_, n_ in ((0.0428, 45), (0.075, 20), (0.125, 20)):
        charge = 1.202 * crf(r_, n_) + 0.02 + 0.02   # 2 % tax+insurance [S], 2 % maintenance [A]
        print(f"CRF {crf(r_, n_)*100:.2f}%: annual charge {charge*100:.1f}% of TPC; "
              + "; ".join(f"${b}/t buys TPC <= ${b/charge:.0f} per t/y" for b in (1, 3, 4)))
