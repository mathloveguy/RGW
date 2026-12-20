#!/usr/bin/env python3
"""Cross-sector methane abatement engineering & cost curves (Coal VAM, Landfills, O&G).

Evaluates primary published engineering cost formulas and MACC annexes on a unified
IPCC AR6 Table 7.15 basis (explicitly separating fossil 29.8 / 82.5 vs non-fossil
27.0 / 79.7, GWP100 vs GWP20, gross vs net of combustion/oxidation & grid CO2, capital
vs O&M, discount rate 3%/7%/12%, nominal vs CPI-U escalated 2025$ vs +35% stress test,
and with vs without recovered-gas revenue):

  1. Coal VAM RTO & Drained Gas: EPA CMOP v3.1 (XML-verified), EPA 2022 State Non-CO2
     MACC (COL), EPA July 2025 State ENERGY MACC cross-check, and IEA GMT 2026 doc table.
  2. Landfills (GCCS greenfield C&F, infill/expansion on already-equipped sites,
     engineered biocover / intermediate cover oxidation upgrades, and energy recovery):
     EPA LMOP LFGcost-Web v3.6 (XML-verified), EPA-430-R-19-012 p. 266 / Table 5-68,
     and EPA 2022 State Non-CO2 MACC (LAN).
  3. Midstream & Repeat O&G Leak Repair (LDAR, blowdowns, rod packing, wet-to-dry seals,
     VRU, pneumatics, flare efficiency): IEA Methane Abatement Model (CC BY-SA 4.0
     raw CSVs & formulas), EPA 2022 State Non-CO2 MACC (GAS), and EPA NSPS OOOOb / EG
     OOOOc Final Rule RIA (EPA-452/R-23-013, Tables 2-9 & 2-11).
  4. Quantitative demonstration of why a single satellite snapshot (e.g., 1,000 kg/h)
     cannot assign exact annual avoided mass or $/tCO2e per facility without dated
     operating-state, flow/concentration, cover-area, and gas-ownership logs.

Outputs aggregate engineering benchmarks only (zero coordinates or facility names).
Invoke with `python3 -B projects/methane-repairs/costs.py --data-dir <CACHE_DIR>`.
"""

import argparse
import csv
import io
import math
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

# --- Verified physical & GWP constants ---
SHORT_TO_METRIC = 0.90718474     # 1 U.S. short ton = 0.90718474 metric tonnes
OX_CO2_PER_CH4 = 44.0095 / 16.0425  # Stoichiometric CO2 per t CH4 (~2.7433; EPA uses 2.75)
OX_CO2_EPA = 2.75
CH4_T_PER_MCF_CMOP = 0.01926     # EPA CMOP v3.1 (68 F, 1 atm)
CH4_KG_PER_M3_IEA = 0.6797       # IEA GMT 2026 p. 29
CH4_MMBTU_PER_KT_IEA = (35.9 / 1.055056) / CH4_KG_PER_M3_IEA * 1000.0  # ~50,061 MMBtu/kt (IEA constants.py)

# Global Warming Potentials (100-yr and 20-yr)
GWP100_AR4 = 25.0                # EPA GHGRP RY2023 & EPA 2022 Non-CO2 Annex
GWP100_AR5 = 28.0                # EPA OOOOb Final Rule RIA (Dec 2023)
GWP100_FOSSIL = 29.8             # IPCC AR6 WG1 Table 7.15 fossil CH4 (coal, O&G)
GWP20_FOSSIL = 82.5              # IPCC AR6 WG1 Table 7.15 fossil CH4 (coal, O&G)
GWP100_NONFOSSIL = 27.0          # IPCC AR6 WG1 Table 7.15 non-fossil CH4 (landfills)
GWP20_NONFOSSIL = 79.7           # IPCC AR6 WG1 Table 7.15 non-fossil CH4 (landfills)

# BLS CPI-U U.S. City Average, All Items (1982-84 = 100)
# Note: 2025 is the published 11-month average (Oct 2025 omitted during funding lapse).
CPI_U = {
    2010: 218.056,
    2013: 232.957,
    2015: 237.017,
    2017: 245.120,
    2019: 255.657,
    2023: 304.702,
    2024: 313.689,
    2025: 321.943,
}
US_GRID_EF = 0.37                # tCO2/MWh (recent U.S. average; matching ABATEMENT.md)
CMOP_GRID_EF = 0.59              # tCO2/MWh (CMOP v3.1 default9)
ACRE_TO_M2 = 4046.8564224
YD2_PER_ACRE = 4840.0
FT_TO_YD = 1.0 / 3.0


def crf(r: float, n: float) -> float:
    if r == 0.0:
        return 1.0 / n
    return r * (1.0 + r) ** n / ((1.0 + r) ** n - 1.0)


def cpi_mult(base_yr: int, target_yr: int = 2025) -> float:
    return CPI_U[target_yr] / CPI_U[base_yr]


def verify_cmop_xml(xlsm_path: Path) -> dict:
    """Verify EPA CMOP v3.1 StandaloneVAM input defaults directly from workbook XML."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsm_path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        rid = next(
            sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            for sh in wb.findall(".//s:sheet", ns)
            if sh.attrib["name"] == "Inputs"
        )
        target = ("xl/" + rmap[rid].lstrip("/")).replace("xl/xl/", "xl/")
        root = ET.fromstring(z.read(target))
        tags = {}
        for row in root.findall(".//s:sheetData/s:row", ns):
            cells = {}
            for c in row.findall("s:c", ns):
                col = re.sub(r"[0-9]+", "", c.attrib["r"])
                v = c.find("s:v", ns)
                if v is None:
                    continue
                cells[col] = ss[int(v.text)] if c.attrib.get("t") == "s" else (v.text or "")
            tag = cells.get("F", "").strip()
            if tag:
                tags[tag] = (cells.get("D", "").strip(), cells.get("G", "").strip())
    assert tags["user23"][1] == "[20-25]"
    assert tags["user24"][1] == "[1.00-1.60]"
    assert tags["user26"][1] == "[3-5]"
    assert tags["user27"][1] == "[0.05-0.10]"
    assert float(tags["default33"][0]) == 8000.0
    assert float(tags["user16"][0]) == 10.0
    assert float(tags["default26"][0]) == 12.0
    assert float(tags["default9"][0]) == 0.59
    return tags


def verify_lfgcost_cf_xml(zip_path: Path) -> dict:
    """Verify EPA LMOP LFGcost-Web v3.6 C&F sheet unit costs directly from workbook XML."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(zip_path) as outer:
        xlsm = outer.read("LFGcost-WebV3.6.xlsm")
    with zipfile.ZipFile(io.BytesIO(xlsm)) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        rid = next(
            sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            for sh in wb.findall(".//s:sheet", ns)
            if sh.attrib["name"] == "C&F"
        )
        target = ("xl/" + rmap[rid].lstrip("/")).replace("xl/xl/", "xl/")
        root = ET.fromstring(z.read(target))
        vals = {}
        for row in root.findall(".//s:sheetData/s:row", ns):
            for c in row.findall("s:c", ns):
                ref = c.attrib["r"]
                v = c.find("s:v", ns)
                if v is not None:
                    vals[ref] = ss[int(v.text)] if c.attrib.get("t") == "s" else (v.text or "")
    assert "2013" in vals["D3"], vals["D3"]
    assert float(vals["D4"]) == 20000.0
    assert float(vals["D5"]) == 4675.0  # (65 - 10) * 85
    assert float(vals["D6"]) == 17000.0
    assert "0.61" in vals["D7"] and "4,600" in vals["D7"]
    assert float(vals["D8"]) == 700.0
    assert float(vals["D9"]) == 2600.0
    assert float(vals["D10"]) == 5100.0
    assert float(vals["D18"]) == 0.002
    assert float(vals["D14"]) == 65.0
    return {
        "mob": float(vals["D4"]),
        "well_rate_per_ft": 85.0,
        "well_head_gather": float(vals["D6"]),
        "flare_coeff": 4600.0,
        "flare_exp": 0.61,
        "eng_per_well": float(vals["D8"]),
        "om_per_well": float(vals["D9"]),
        "om_per_flare": float(vals["D10"]),
        "elec_kwh_per_ft3": float(vals["D18"]),
        "default_depth_ft": float(vals["D14"]),
        "elec_price_kwh": float(vals["D11"]),
    }


def vam_rto_cost(conc_pct: float, r: float = 0.12, cost_mult: float = 1.0, grid_ef: float = US_GRID_EF,
                 capex_cfm: float = 22.5, om_cfm: float = 1.30, reloc_cfm: float = 4.0,
                 reloc_yr: float = 10.0, blower_kwh_mcf: float = 0.075, elec_mwh: float = 70.0,
                 hrs: float = 8000.0, life: int = 10, dre: float = 0.95) -> dict:
    """EPA CMOP v3.1 StandaloneVAM per 1,000 cfm (1 Mcfm)."""
    capex_tot = 1000.0 * capex_cfm * cost_mult * 1.05 * 1.05
    ann_cap = capex_tot * crf(r, life)
    ann_om = 1000.0 * om_cfm * cost_mult
    mcf_yr = 60.0 * hrs
    mwh_yr = mcf_yr * blower_kwh_mcf / 1000.0
    ann_elec = mwh_yr * elec_mwh * cost_mult
    ann_reloc = (1000.0 * reloc_cfm * cost_mult / reloc_yr) if reloc_yr else 0.0
    tot_ann = ann_cap + ann_om + ann_elec + ann_reloc
    ch4_ab = mcf_yr * (conc_pct / 100.0) * CH4_T_PER_MCF_CMOP * dre
    ox_co2 = ch4_ab * OX_CO2_EPA
    elec_co2 = mwh_yr * grid_ef
    net100 = ch4_ab * GWP100_FOSSIL - ox_co2 - elec_co2
    net20 = ch4_ab * GWP20_FOSSIL - ox_co2 - elec_co2
    return {
        "tot_ann": tot_ann, "cap_share": ann_cap / tot_ann, "om_elec_share": (ann_om + ann_elec + ann_reloc) / tot_ann,
        "ch4_ab": ch4_ab, "elec_co2_pct": 100.0 * elec_co2 / (ch4_ab * GWP100_FOSSIL),
        "tch4": tot_ann / ch4_ab,
        "g100_gross": tot_ann / (ch4_ab * GWP100_FOSSIL),
        "g100_net": tot_ann / net100,
        "g20_gross": tot_ann / (ch4_ab * GWP20_FOSSIL),
        "g20_net": tot_ann / net20,
    }


def iea_coal_vam_cost(ch4_kt_yr: float, r: float = 0.08, capex_mult: float = 1.0,
                      capex_usd: float = 10.8e6, opex_usd: float = 1.2e6, life: int = 15,
                      dre: float = 0.95) -> dict:
    """IEA GMT 2026 Doc p. 27-28 typical U.S. coal mine VAM oxidation benchmark (2025 USD)."""
    # Note: GMT 2026 scales CAPEX above 10 kt CH4/yr; evaluate <=10 kt directly.
    ann_cap = capex_usd * capex_mult * crf(r, life)
    ann_om = opex_usd
    tot_ann = ann_cap + ann_om
    ch4_ab = ch4_kt_yr * 1000.0 * dre
    net100 = ch4_ab * (GWP100_FOSSIL - OX_CO2_EPA)
    net20 = ch4_ab * (GWP20_FOSSIL - OX_CO2_EPA)
    return {
        "tot_ann": tot_ann, "cap_share": ann_cap / tot_ann,
        "tch4": tot_ann / ch4_ab,
        "g100_gross": tot_ann / (ch4_ab * GWP100_FOSSIL),
        "g100_net": tot_ann / net100,
        "g20_net": tot_ann / net20,
    }


def lfg_gccs_flare_cost(acres: float, flow_cfm: float, depth_ft: float = 65.0,
                        r: float = 0.07, life: int = 15, ch4_frac: float = 0.50,
                        dre: float = 0.98, cost_mult: float = 1.0, elec_kwh: float = 0.103,
                        grid_ef: float = US_GRID_EF, include_flare: bool = True,
                        infill_wells: float | None = None, abated_t_override: float | None = None) -> dict:
    """EPA LMOP LFGcost-Web v3.6 C&F formulas (raw 2013 USD).

    If `infill_wells` is set and `include_flare=False`, models incremental infill GCCS
    expansion tying into an existing header/flare (no flare CAPEX/O&M).
    """
    n_wells = infill_wells if infill_wells is not None else acres
    cap_mob = 20000.0 * cost_mult
    cap_wells = ((depth_ft - 10.0) * 85.0) * n_wells * cost_mult
    cap_head = 17000.0 * n_wells * cost_mult
    cap_flare = ((flow_cfm ** 0.61) * 4600.0 * cost_mult) if include_flare else 0.0
    cap_eng = 700.0 * n_wells * cost_mult
    cap_tot = cap_mob + cap_wells + cap_head + cap_flare + cap_eng

    ann_cap = cap_tot * crf(r, life)
    ann_om_coll = 2600.0 * n_wells * cost_mult
    ann_om_flare = (5100.0 * cost_mult) if include_flare else 0.0
    ft3_yr = flow_cfm * 60.0 * 8760.0
    kwh_yr = ft3_yr * 0.002  # LFGcost C&F D18: 0.002 kWh / ft3
    ann_elec = kwh_yr * elec_kwh * cost_mult
    tot_ann = ann_cap + ann_om_coll + ann_om_flare + ann_elec

    # Standard CH4 density at 68 F, 1 atm: 0.01926 t CH4 / Mcf = 1.926e-5 t CH4 / ft3
    if abated_t_override is not None:
        ch4_ab = abated_t_override
    else:
        ch4_ab = (ft3_yr / 1000.0) * ch4_frac * CH4_T_PER_MCF_CMOP * dre
    elec_co2 = (kwh_yr / 1000.0) * grid_ef
    ox_co2 = ch4_ab * OX_CO2_EPA

    # Non-fossil biogenic accounting: combustion CO2 is biogenic-neutral (net = CH4 - elec CO2).
    # Also compute conservative fossil-style oxidation-subtracted sensitivity!
    net100_bio = ch4_ab * GWP100_NONFOSSIL - elec_co2
    net20_bio = ch4_ab * GWP20_NONFOSSIL - elec_co2
    net100_ox = ch4_ab * GWP100_NONFOSSIL - ox_co2 - elec_co2
    return {
        "cap_tot": cap_tot, "ann_cap": ann_cap, "ann_om": ann_om_coll + ann_om_flare,
        "ann_elec": ann_elec, "tot_ann": tot_ann, "cap_share": ann_cap / tot_ann,
        "ch4_ab": ch4_ab, "elec_co2_pct": 100.0 * elec_co2 / (ch4_ab * GWP100_NONFOSSIL),
        "tch4": tot_ann / ch4_ab,
        "g100_net_bio": tot_ann / net100_bio,
        "g100_net_ox": tot_ann / net100_ox,
        "g20_net_bio": tot_ann / net20_bio,
    }


def biocover_cost(area_acres: float, flux_g_m2_d: float, ox_eff: float,
                  capex_per_m2_2010: float = 6.0e6 / (100.0 * ACRE_TO_M2),
                  om_frac: float = 0.001, life: int = 50, r: float = 0.07,
                  cost_mult: float = 1.0) -> dict:
    """EPA-430-R-19-012 p. 266 Enhanced Oxidation / Biocover formula (raw 2010 USD)."""
    area_m2 = area_acres * ACRE_TO_M2
    cap_tot = area_m2 * capex_per_m2_2010 * cost_mult
    ann_cap = cap_tot * crf(r, life)
    ann_om = cap_tot * om_frac
    tot_ann = ann_cap + ann_om
    # t CH4 oxidized / yr = area_m2 * flux (g/m2/d) * 365 d/yr * ox_eff / 1e6 g/t
    ch4_ab = area_m2 * flux_g_m2_d * 365.0 * ox_eff / 1.0e6
    net100_bio = ch4_ab * GWP100_NONFOSSIL
    net100_ox = ch4_ab * (GWP100_NONFOSSIL - OX_CO2_EPA)
    net20_bio = ch4_ab * GWP20_NONFOSSIL
    return {
        "cap_tot": cap_tot, "cap_m2": capex_per_m2_2010 * cost_mult, "tot_ann": tot_ann,
        "cap_share": ann_cap / tot_ann, "ch4_ab": ch4_ab,
        "tch4": tot_ann / ch4_ab,
        "g100_net_bio": tot_ann / net100_bio,
        "g100_net_ox": tot_ann / net100_ox,
        "g20_net_bio": tot_ann / net20_bio,
    }


def epa_2022_macc_summary(zip_path: Path, year: str = "2025") -> dict:
    agg = defaultdict(lambda: [0.0, 0.0, []])
    with zipfile.ZipFile(zip_path) as z:
        with z.open("state_level_nonco2_maccs-030822.csv") as f:
            for row in csv.DictReader(io.TextIOWrapper(f, "utf-8-sig")):
                if row["Year"] == year and row["Source"] in ("COL", "GAS", "LAN"):
                    q = float(row["Q_ch4"] or 0.0)
                    p = float(row["P"] or 0.0)
                    k = (row["Source"], row["Tech"], row["Tech_long"])
                    agg[k][0] += q
                    agg[k][1] += q * p
                    if q > 0.0:
                        agg[k][2].append((p, q))
    out = {}
    for k, (q, pq, pts) in agg.items():
        if q <= 0.0:
            continue
        pts.sort()
        cum, med = 0.0, 0.0
        for p, w in pts:
            cum += w
            if cum >= 0.5 * q:
                med = p
                break
        out[k] = {
            "q_mt_ar4": q,
            "wavg_ar4": pq / q,
            "med_ar4": med,
            "le0_pct": 100.0 * sum(w for p, w in pts if p <= 0.0) / q,
            "le10_pct": 100.0 * sum(w for p, w in pts if p <= 10.0) / q,
        }
    return out


def iea_og_unit_costs(iea_dir: Path, r: float = 0.08, gas_price_mmbtu: float = 0.0) -> tuple[list, list, list]:
    """Reproduce IEA j_4_1_cost_calc.py & j_4_2_cost_calc_ldar.py U.S.-base unit costs.

    Uses countryGuide=1.0 base factors (U.S. base capital/labour before tariff/region scaler)
    so unit formulas can be compared directly without conflating regional markups; also
    handles the swapped duplicate VRU rows at the bottom of redtechGuide.csv cleanly.
    """
    ch4_at_well = 0.83
    ch4_in_pipe = 0.98
    mmbtu_per_kt = CH4_MMBTU_PER_KT_IEA

    rt_rows = []
    seen = set()
    skipped_dups = []
    with open(iea_dir / "redtechGuide.csv", encoding="utf-8") as f:
        for row_idx, row in enumerate(csv.DictReader(f, delimiter=";"), 2):
            name = row["redtech"].strip()
            reason = row["reason"].strip()
            # Upstream redtechGuide.csv rows 49-50 ("Incomplete-flare") swap VRU standard/challenging
            # values vs rows 13-14 ("Vented"). Exclude duplicate redtech names after first occurrence.
            if name in seen:
                skipped_dups.append((row_idx, name, reason))
                continue
            seen.add(name)
            vol_kt = float(row["reduction_volume_kt"] or 0.0)
            if vol_kt <= 0.0:
                continue
            cap = float(row["base_capital"] or 0.0)
            om = float(row["base_operating"] or 0.0)
            life = float(row["project_life_years"] or 10.0)
            sal = row["is_gas_salable"].strip().lower() == "true"
            ann_cap = cap * crf(r, life)
            ann_gross = ann_cap + om
            rev = (vol_kt / ch4_at_well * gas_price_mmbtu * mmbtu_per_kt) if sal else 0.0
            ann_net = ann_gross - rev
            tch4_g = ann_gross / (vol_kt * 1000.0)
            tch4_n = ann_net / (vol_kt * 1000.0)
            rt_rows.append({
                "name": name, "cat": row["redtech_cat"], "sal": sal, "life": life,
                "vol_t": vol_kt * 1000.0, "cap": cap, "om": om,
                "cap_share": ann_cap / ann_gross if ann_gross > 0 else 0.0,
                "tch4_gross": tch4_g, "tch4_net": tch4_n,
                "g100_gross": tch4_g / GWP100_FOSSIL, "g100_net": tch4_n / GWP100_FOSSIL,
                "g20_gross": tch4_g / GWP20_FOSSIL, "g20_net": tch4_n / GWP20_FOSSIL,
            })

    ldar_rows = []
    with open(iea_dir / "LDARGuide.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter=";"):
            name = row["redtech"].strip()
            sec = row["sector"].strip()
            if name == "Daily LDAR":
                continue  # Requires Kayrros event-leak table (j_4_3)
            em_kt = float(row["Emissions per site (kt)"])
            red = float(row["Reduction Ratio"])
            life = float(row["Project Life"])
            t_trav = float(row["Travel time"])
            t_fix = float(row["Hours to fix leak"])
            cap0 = float(row["Base Capital"])
            lab0 = float(row["Base Labour"])
            hrs_yr = float(row["Yearly Working Hours"])
            t_trn = float(row["Initial Training Hours"])
            is_con = row["Is Contractor"].strip().lower() == "true"
            fee = float(row["Contractor Fee"])
            sal = row["is_gas_salable"].strip().lower() == "true"

            training = lab0 / hrs_yr * t_trn
            cap = cap0 + training
            ann_cap = cap * crf(r, life)
            mod_lab = lab0 * (1.0 + fee) if is_con else lab0
            # Per-site basis (sites_to_visit=1, leaks_to_fix=red)
            insp_cost = (t_trav / hrs_yr) * (ann_cap + mod_lab)
            fix_cost = t_fix * red * mod_lab / hrs_yr
            tot_cost = insp_cost + fix_cost
            rec_kt = em_kt * red
            ch4_frac = ch4_in_pipe if "downstream" in sec.lower() else ch4_at_well
            rev = (gas_price_mmbtu * rec_kt * mmbtu_per_kt / ch4_frac) if sal else 0.0
            net_cost = tot_cost - rev
            tch4_g = tot_cost / (rec_kt * 1000.0)
            tch4_n = net_cost / (rec_kt * 1000.0)
            ldar_rows.append({
                "name": f"{name} ({sec})", "em_t": em_kt * 1000.0, "rec_t": rec_kt * 1000.0,
                "tch4_gross": tch4_g, "tch4_net": tch4_n,
                "g100_gross": tch4_g / GWP100_FOSSIL, "g100_net": tch4_n / GWP100_FOSSIL,
                "g20_gross": tch4_g / GWP20_FOSSIL, "g20_net": tch4_n / GWP20_FOSSIL,
                "sal": sal,
            })
    return rt_rows, ldar_rows, skipped_dups


def run_unit_checks():
    assert abs(crf(0.0, 10) - 0.1) < 1e-12
    # Standard loan check: PMT(12%, 10, 1) = 0.176984164...
    assert abs(crf(0.12, 10) - 0.176984164) < 1e-7
    assert abs(crf(0.07, 15) - 0.109794625) < 1e-7
    # Exact biocover math check: 100 acres = 484,000 yd2 * 1 yd * ($3 + 0.32*$5) = $2,226,400 materials+earth
    mat_earth = 100.0 * YD2_PER_ACRE * (3.0 * FT_TO_YD) * (3.0 + 0.32 * 5.0)
    assert abs(mat_earth - 2_226_400.0) < 1.0
    # Verify CPI-U ratios
    assert abs(cpi_mult(2013, 2025) - 321.943 / 232.957) < 1e-12


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", required=True, help="cache directory with primary files")
    args = ap.parse_args()
    d = Path(args.data_dir)
    run_unit_checks()

    print("=== 0. Verified Primary Input Checks ===")
    cmop_tags = verify_cmop_xml(d / "cmop_us_model_v31.xlsm")
    lfg_vals = verify_lfgcost_cf_xml(d / "lfgcost_v36.zip")
    print(f"CMOP v3.1 XML OK: CAPEX={cmop_tags['user23'][1]}/cfm, OM={cmop_tags['user24'][1]}/cfm-yr, reloc={cmop_tags['user26'][1]}/cfm, grid_def={cmop_tags['default9'][0]}")
    print(f"LFGcost v3.6 XML OK (2013$): mob=${lfg_vals['mob']:.0f}, well=${lfg_vals['well_rate_per_ft']:.0f}/ft (65ft=${(65-10)*85:.0f}), head=${lfg_vals['well_head_gather']:.0f}/well, eng=${lfg_vals['eng_per_well']:.0f}/well, OM=${lfg_vals['om_per_well']:.0f}/well + ${lfg_vals['om_per_flare']:.0f}/flare, elec={lfg_vals['elec_kwh_per_ft3']} kWh/ft3, elec$=${lfg_vals['elec_price_kwh']:.3f}/kWh")
    print(f"CPI-U multipliers to 2025 (321.943, 11-mo avg): 2010->{cpi_mult(2010):.3f}x | 2013->{cpi_mult(2013):.3f}x | 2015->{cpi_mult(2015):.3f}x | 2017->{cpi_mult(2017):.3f}x | 2019->{cpi_mult(2019):.3f}x")
    print(f"Stoichiometric OX CO2/CH4: exact={OX_CO2_PER_CH4:.4f}, EPA={OX_CO2_EPA:.2f}")

    # 1. Coal VAM RTO (EPA CMOP v3.1 + IEA GMT 2026)
    print("\n=== 1A. Coal VAM RTO (EPA CMOP v3.1 Formulas; AR6 Fossil 29.8 / 82.5; Net of Ox + Grid CO2) ===")
    for conc in (0.3, 0.5, 0.7, 0.9):
        n12 = vam_rto_cost(conc, r=0.12, cost_mult=1.0)
        s12 = vam_rto_cost(conc, r=0.12, cost_mult=1.35)
        s07 = vam_rto_cost(conc, r=0.07, cost_mult=1.35)
        s03 = vam_rto_cost(conc, r=0.03, cost_mult=1.35)
        print(
            f"  {conc:.1f}% CH4 | cap={100*n12['cap_share']:4.1f}% | elec_CO2={n12['elec_co2_pct']:.2f}% | "
            f"nom12%: ${n12['tch4']:5.0f}/tCH4 (${n12['g100_net']:5.2f}/tCO2e100, ${n12['g20_net']:4.2f}/tCO2e20) | "
            f"+35% 12%: ${s12['tch4']:5.0f}/tCH4 (${s12['g100_net']:5.2f}, ${s12['g20_net']:4.2f}) | "
            f"+35% 7%: ${s07['g100_net']:5.2f} | +35% 3%: ${s03['g100_net']:5.2f}"
        )
    print("\n=== 1B. Coal VAM Oxidation (IEA GMT 2026 Doc p.27-28; 2025 USD; 8% DR; 15 yr; 95% DRE) ===")
    for ch4_kt in (2.5, 5.0, 10.0):
        u = iea_coal_vam_cost(ch4_kt, r=0.08, capex_mult=1.0)
        ru = iea_coal_vam_cost(ch4_kt, r=0.08, capex_mult=2.0)  # Russia/Kazakhstan dust penalty
        print(
            f"  Mine {ch4_kt:4.1f} kt CH4/yr | U.S. base (cap={100*u['cap_share']:4.1f}%): ${u['tch4']:5.0f}/tCH4 "
            f"(${u['g100_net']:5.2f}/tCO2e100 net, ${u['g20_net']:4.2f}/tCO2e20 net) | "
            f"2x CAPEX (RUS/KAZ dust): ${ru['g100_net']:5.2f}/tCO2e100 net"
        )

    # 2. Landfill GCCS Greenfield, Infill Expansion, & Biocover
    print("\n=== 2A. Landfill Greenfield GCCS + Enclosed Flare (EPA LFGcost-Web v3.6; AR6 Non-Fossil 27.0 / 79.7) ===")
    m13_25 = cpi_mult(2013, 2025)
    for acres, flow_cfm, lbl in [
        (25, 250, "Small (25 ac, 250 cfm)"),
        (50, 500, "Medium (50 ac, 500 cfm)"),
        (100, 1200, "Large (100 ac, 1,200 cfm)"),
        (200, 3000, "Super-emitter (200 ac, 3,000 cfm)"),
    ]:
        n7 = lfg_gccs_flare_cost(acres, flow_cfm, r=0.07, cost_mult=1.0)
        c7 = lfg_gccs_flare_cost(acres, flow_cfm, r=0.07, cost_mult=m13_25)
        c3 = lfg_gccs_flare_cost(acres, flow_cfm, r=0.03, cost_mult=m13_25)
        s25_35 = lfg_gccs_flare_cost(acres, flow_cfm, r=0.07, cost_mult=m13_25 * 1.35)
        s25_12 = lfg_gccs_flare_cost(acres, flow_cfm, r=0.12, cost_mult=m13_25 * 1.35)
        print(
            f"  {lbl:34s} | ch4_ab={n7['ch4_ab']:5.0f} t/yr | cap={100*n7['cap_share']:4.1f}% elec_CO2={n7['elec_co2_pct']:.2f}% | "
            f"2013$ 7%: ${n7['tch4']:5.0f}/tCH4 (${n7['g100_net_bio']:5.2f} bio / ${n7['g100_net_ox']:5.2f} ox, ${n7['g20_net_bio']:4.2f} g20) | "
            f"2025$ CPI 7%: ${c7['g100_net_bio']:5.2f} bio / ${c7['g100_net_ox']:5.2f} ox, ${c7['g20_net_bio']:4.2f} g20 (3%: ${c3['g100_net_bio']:4.2f}) | "
            f"2025$+35% 7%/12%: ${s25_35['g100_net_bio']:5.2f}/${s25_12['g100_net_bio']:5.2f}"
        )

    print("\n=== 2B. Incremental GCCS Infill / Expansion on Already-Equipped Landfill (no new flare; 2025$ CPI 1.382x, 7% DR, 15 yr) ===")
    # Model a typical detected large open landfill: G_mod = 18,496 t CH4/yr (ABATEMENT.md median!)
    # and medium site: G_mod = 5,000 t CH4/yr. Add 0.25-0.50 infill wells/acre over 50-100 active acres.
    for g_mod, add_wells, add_ce_pp, lbl in [
        (18496.0, 20, 5.0,  "Large open (G=18.5kt), +20 wells, +5 pp CE"),
        (18496.0, 20, 10.0, "Large open (G=18.5kt), +20 wells, +10 pp CE"),
        (18496.0, 35, 10.0, "Large open (G=18.5kt), +35 wells, +10 pp CE"),
        (18496.0, 35, 15.0, "Large open (G=18.5kt), +35 wells, +15 pp CE"),
        (5000.0,  15, 5.0,  "Med open   (G=5.0kt),  +15 wells, +5 pp CE"),
        (5000.0,  15, 10.0, "Med open   (G=5.0kt),  +15 wells, +10 pp CE"),
    ]:
        ab_t = g_mod * (add_ce_pp / 100.0) * 0.98
        # Marginal blower LFG cfm at 50% CH4: ab_t / 0.98 / 0.01926 / 0.50 * 1000 / (60*8760)
        add_cfm = (ab_t / 0.98 / CH4_T_PER_MCF_CMOP / 0.50) * 1000.0 / (60.0 * 8760.0)
        res_c = lfg_gccs_flare_cost(0, add_cfm, r=0.07, cost_mult=m13_25, include_flare=False, infill_wells=add_wells, abated_t_override=ab_t)
        res_12 = lfg_gccs_flare_cost(0, add_cfm, r=0.12, cost_mult=m13_25 * 1.35, include_flare=False, infill_wells=add_wells, abated_t_override=ab_t)
        print(
            f"  {lbl:44s} | +{ab_t:4.0f} t/yr | cap={100*res_c['cap_share']:4.1f}% | "
            f"2025$ 7%: ${res_c['tch4']:5.0f}/tCH4 (${res_c['g100_net_bio']:5.2f} bio / ${res_c['g100_net_ox']:5.2f} ox, ${res_c['g20_net_bio']:4.2f} g20) | "
            f"+35% 12%: ${res_12['g100_net_bio']:5.2f}"
        )

    print("\n=== 2C. Landfill Biocover / Intermediate-Cover Oxidation (EPA-430-R-19-012 p.266: $6M/100 ac = $14.83/m2 2010$) ===")
    m10_25 = cpi_mult(2010, 2025)
    base_m2 = 6.0e6 / (100.0 * ACRE_TO_M2)
    for flux, ox_eff, life, lbl in [
        (2.0,  0.44, 50, "Low flux (2 g/m2/d), 44% ox, 50 yr (EPA final)"),
        (5.0,  0.44, 50, "Mod flux (5 g/m2/d), 44% ox, 50 yr (EPA final)"),
        (10.0, 0.44, 10, "Intermed. (10 g/m2/d), 44% ox, 10 yr (active cell)"),
        (10.0, 0.70, 10, "Intermed. (10 g/m2/d), 70% ox, 10 yr (compost)"),
        (20.0, 0.80, 10, "Hotspot   (20 g/m2/d), 80% ox, 10 yr (biowindow)"),
        (20.0, 0.80, 5,  "Hotspot   (20 g/m2/d), 80% ox, 5 yr  (short cell)"),
    ]:
        n7 = biocover_cost(100.0, flux, ox_eff, base_m2, life=life, r=0.07, cost_mult=1.0)
        c7 = biocover_cost(100.0, flux, ox_eff, base_m2, life=life, r=0.07, cost_mult=m10_25)
        hi7 = biocover_cost(100.0, flux, ox_eff, 30.0 / m10_25, life=life, r=0.07, cost_mult=m10_25)  # $30/m2 2025$
        print(
            f"  {lbl:50s} | ab={n7['ch4_ab']:4.0f} t/yr | "
            f"2010$ 7%: ${n7['g100_net_bio']:5.2f} bio (${n7['g100_net_ox']:5.2f} ox) | "
            f"2025$ 7% ($21.9/m2): ${c7['g100_net_bio']:5.2f} (${c7['g20_net_bio']:4.2f} g20) | "
            f"$30/m2: ${hi7['g100_net_bio']:5.2f}"
        )

    # 3. EPA 2022 State Non-CO2 MACC (COL, LAN, GAS) on AR6 basis (nominal 2015/2017$ + CPI 2025$ + 35%)
    m16_25 = CPI_U[2025] / (0.5 * (CPI_U[2015] + CPI_U[2017]))
    print(f"\n=== 3. EPA 2022 State Non-CO2 MACC (Year=2025, 2015/2017 USD [mid CPI->2025={m16_25:.3f}x], 5% real DR, AR4=25 -> AR6) ===")
    macc = epa_2022_macc_summary(d / "epa_nonco2_annex.zip", year="2025")
    for src, g100, g20, ox_sub, keep in [
        ("COL", GWP100_FOSSIL, GWP20_FOSSIL, OX_CO2_EPA, ("SAV", "G", "P", "OF", "CD", "MB", "SV")),
        ("LAN", GWP100_NONFOSSIL, GWP20_NONFOSSIL, 0.0, ("F", "D", "E", "T", "R", "CE")),
        ("GAS", GWP100_FOSSIL, GWP20_FOSSIL, 0.0, ("IMTS", "IMDS", "IMPP", "IMTC", "DSCC", "RCSP", "RCSR", "RCSRR", "FGR", "PEC", "FTSD", "RECR", "PLW", "CATC")),
    ]:
        print(f"  -- Source: {src} (AR6 {'non-fossil 27.0/79.7' if src=='LAN' else 'fossil 29.8/82.5'}, ox_sub={ox_sub:.2f}) --")
        rows = [(k, v) for k, v in macc.items() if k[0] == src and k[1] in keep]
        rows.sort(key=lambda x: -x[1]["q_mt_ar4"])
        for (_, tech, tl), v in rows:
            tch4 = v["wavg_ar4"] * GWP100_AR4
            g100_v = tch4 / (g100 - ox_sub)
            g20_v = tch4 / (g20 - ox_sub)
            g100_35 = g100_v * 1.35
            print(
                f"    {tech:6s} | {v['q_mt_ar4']:5.2f} Mt_AR4 | AR4=${v['wavg_ar4']:6.2f} | "
                f"${tch4:7.0f}/tCH4 | AR6 g100=${g100_v:6.2f} (2025$=${g100_v*m16_25:6.2f}, +35%=${g100_35:6.2f}) | g20=${g20_v:6.2f} | "
                f"<=0:{v['le0_pct']:4.0f}% | {tl[:36]}"
            )

    # 3B. Optional cross-check: EPA July 2025 State ENERGY MACC (COL tech-by-tech ratio & GAS note)
    e25_csv = d / "epa2025" / "macc_state_results_raw_ENERGY.csv"
    if e25_csv.exists():
        print("\n=== 3B. EPA 2022 -> July 2025 State ENERGY MACC Shift (Year=2025, nominal annex units) ===")
        st_map = {
            "Alabama": "AL", "Arkansas": "AR", "Colorado": "CO", "Illinois": "IL", "Indiana": "IN",
            "Kentucky": "KY", "New_Mexico": "NM", "Ohio": "OH", "Oklahoma": "OK",
            "Pennsylvania": "PA", "Utah": "UT", "Virginia": "VA", "West_Virginia": "WV",
        }
        c22 = defaultdict(lambda: [0.0, 0.0])
        with zipfile.ZipFile(d / "epa_nonco2_annex.zip") as z:
            with z.open("state_level_nonco2_maccs-030822.csv") as f:
                for row in csv.DictReader(io.TextIOWrapper(f, "utf-8-sig")):
                    if row["Year"] == "2025" and row["Source"] == "COL":
                        q = float(row["Q_ch4"] or 0.0)
                        if q > 0.0:
                            k = (row["Tech"], st_map.get(row["State"], row["State"]))
                            c22[k][0] += q
                            c22[k][1] += q * float(row["P"] or 0.0)
        c25 = defaultdict(lambda: [0.0, 0.0])
        g25 = defaultdict(lambda: [0.0, 0.0])
        with open(e25_csv, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row["year"] != "2025":
                    continue
                q = float(row["q_ch4"] or 0.0)
                if q <= 0.0:
                    continue
                p = float(row["p"] or 0.0)
                if row["source"] == "COL":
                    c25[(row["tech"], row["state"])][0] += q
                    c25[(row["tech"], row["state"])][1] += q * p
                elif row["source"] == "GAS":
                    g25[row["tech"]][0] += q
                    g25[row["tech"]][1] += q * p
        for tech in ("SAV", "G", "P", "OF", "CD", "MB", "SV"):
            s22 = {st: v for (t, st), v in c22.items() if t == tech}
            s25 = {st: v for (t, st), v in c25.items() if t == tech}
            q22 = sum(v[0] for v in s22.values())
            q25 = sum(v[0] for v in s25.values())
            w22 = sum(v[1] for v in s22.values()) / q22 if q22 else 0.0
            w25 = sum(v[1] for v in s25.values()) / q25 if q25 else 0.0
            ratios = sorted(
                (s25[st][1] / s25[st][0]) / (s22[st][1] / s22[st][0])
                for st in (set(s22) & set(s25))
                if abs(s22[st][1] / s22[st][0]) > 0.1
            )
            r_str = (
                f"overlap n={len(ratios)} state ratio [{ratios[0]:.3f}, med {ratios[len(ratios)//2]:.3f}, {ratios[-1]:.3f}]"
                if ratios else "no overlap"
            )
            print(
                f"  COL {tech:4s}: 2022 q={q22:5.2f} (${w22:5.2f}) -> 2025 q={q25:5.2f} (${w25:5.2f}, wavg {w25/w22 if w22 else 0:.3f}x) | {r_str}"
            )
        print(f"  GAS 2025 uses {len(g25)} aggregated tech codes (not 1-to-1 with 2022 codes); note LAN lives in separate xlsx inside 891 MB zip.")

    # 4. IEA GMT 2026 O&G Unit Costs (CC BY-SA 4.0)
    print("\n=== 4. IEA Methane Abatement Model O&G Unit Costs (U.S. Base, 8% DR, Gross vs Net @$3/MMBtu; AR6 Fossil) ===")
    rt_g, ldar_g, skipped = iea_og_unit_costs(d / "iea", r=0.08, gas_price_mmbtu=0.0)
    rt_n, ldar_n, _ = iea_og_unit_costs(d / "iea", r=0.08, gas_price_mmbtu=3.0)
    print(f"  [Skipped {len(skipped)} duplicate redtechGuide.csv rows, incl. swapped VRU rows: {[x for x in skipped if 'Vapor Recovery' in x[1]]}]")
    rt_nmap = {x["name"]: x for x in rt_n}
    ld_nmap = {x["name"]: x for x in ldar_n}
    key_rt = {
        "Blowdown Capture (per Compressor)",
        "Blowdown Capture (per Plant)",
        "Temporary mobile and inline compression",
        "Improve flaring-Portable",
        "Improve flaring-Completion",
        "Install Vapor Recovery Units",
        "Install Vapor Recovery Units - challenging settings",
        "Install Plunger Lift Systems in Gas Wells",
        "Replace with Instrument Air Systems",
        "Replace Kimray Pumps with Electric Pumps",
        "Replace Pneumatic Chemical Injection Pumps with Electric Pumps",
        "Replacement of Reciprocating Compressor Rod Packing",
        "Wet Seal Degassing Recovery System for Centrifugal Compressor",
        "Wet Seal Retrofit to Dry Seal Compressor",
        "Install electronic flare ignition devices",
        "Install flare monitoring device",
    }
    print("  -- Equipment & Process Retrofits (redtechGuide.csv, CC BY-SA 4.0) --")
    for x in rt_g:
        if x["name"] in key_rt:
            xn = rt_nmap[x["name"]]
            print(
                f"    {x['name'][:46]:46s} | vol={x['vol_t']:6.1f} t/yr | cap={100*x['cap_share']:4.0f}% | "
                f"gross=${x['tch4_gross']:6.0f}/tCH4 (${x['g100_gross']:5.2f} g100, ${x['g20_gross']:4.2f} g20) | "
                f"net@$3=${xn['g100_net']:6.2f}"
            )
    print("  -- LDAR Programs (LDARGuide.csv, CC BY-SA 4.0) --")
    for x in ldar_g:
        if any(k in x["name"] for k in ("Conventional", "Downstream")) and "abandoned" not in x["name"].lower():
            xn = ld_nmap[x["name"]]
            print(
                f"    {x['name'][:40]:40s} | rec={x['rec_t']:4.1f} t/yr | "
                f"gross=${x['tch4_gross']:6.0f}/tCH4 (${x['g100_gross']:5.2f} g100, ${x['g20_gross']:4.2f} g20) | "
                f"net@$3=${xn['g100_net']:6.2f}"
            )

    # 4B. IEA Regional Gas-Price & Discount-Rate Sensitivity (using cached regionGasPricesFactors.csv)
    rgp_csv = d / "iea" / "regionGasPricesFactors.csv"
    if rgp_csv.exists():
        print("\n=== 4B. IEA O&G Gas-Price ($1-$6/MMBtu wellhead) & Discount-Rate (3/7/12%) Sensitivity (AR6 Fossil 29.8) ===")
        print("  -- Regional wellhead deductions from cached regionGasPricesFactors.csv (eff_price = max(0, (1+factor)*hub + fixed_red)) --")
        tiers = defaultdict(list)
        with open(rgp_csv, encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter=";"):
                fac = float(row["factor"])
                fred = float(row["fixed_red"])
                tiers[(fac, fred)].append(row["regions_name"])
        for (fac, fred), regs in sorted(tiers.items(), key=lambda x: -x[0][1]):
            ex_hub = (3.0 - fred) / (1.0 + fac) if (1.0 + fac) > 0 else 0.0
            print(f"    factor={fac:+.2f}, fixed_red={fred:+.1f} $/MMBtu (hub needed for $3 wellhead: ${ex_hub:.2f}) | {len(regs):2d} regions e.g. {', '.join(regs[:4])}")

        print("  -- Net $/tCO2e100 at 8% DR across wellhead gas prices $0/$1/$2/$3/$4/$6/MMBtu (+ break-even & 3/7/12% gross) --")
        sel_rt = [
            "Improve flaring-Portable",
            "Replace Pneumatic Chemical Injection Pumps with Electric Pumps",
            "Blowdown Capture (per Compressor)",
            "Install Vapor Recovery Units",
            "Replace with Instrument Air Systems",
            "Wet Seal Retrofit to Dry Seal Compressor",
            "Install flare monitoring device",
            "Install Vapor Recovery Units - challenging settings",
        ]
        sel_ld = [
            "Quarterly LDAR (Conventional)",
            "Quarterly LDAR (Downstream)",
            "Continuous LDAR (Conventional)",
            "Continuous LDAR (Downstream)",
        ]
        prices = (0.0, 1.0, 2.0, 3.0, 4.0, 6.0)
        by_p = {}
        for gp in prices:
            rg, lg, _ = iea_og_unit_costs(d / "iea", r=0.08, gas_price_mmbtu=gp)
            by_p[gp] = {x["name"]: x for x in rg + lg}
        by_r = {}
        for dr in (0.03, 0.07, 0.12):
            rg, lg, _ = iea_og_unit_costs(d / "iea", r=dr, gas_price_mmbtu=0.0)
            by_r[dr] = {x["name"]: x for x in rg + lg}
        for nm in sel_rt + sel_ld:
            vals = [by_p[gp][nm]["g100_net"] for gp in prices]
            g3, g7, g12 = (by_r[dr][nm]["g100_gross"] for dr in (0.03, 0.07, 0.12))
            sal = by_p[0.0][nm]["sal"]
            if sal:
                slope = (by_p[1.0][nm]["g100_net"] - by_p[0.0][nm]["g100_net"])
                be_str = f"${-by_p[0.0][nm]['g100_net']/slope:.2f}" if slope < 0 else "n/a"
            else:
                be_str = "not salable"
            v_str = " / ".join(f"{v:6.2f}" for v in vals)
            print(f"    {nm[:42]:42s} | net($0..$6): {v_str} | BE={be_str:>11s} | gross(3/7/12%): {g3:5.2f}/{g7:5.2f}/{g12:5.2f}")

    # 5. EPA NSPS OOOOb / EG OOOOc Final Rule RIA (EPA-452/R-23-013, Tables 2-9 & 2-11)
    print("\n=== 5. EPA NSPS OOOOb / EG OOOOc Final Rule RIA Portfolio Benchmark (2019 USD, 7% DR, AR5=28 -> AR6 Fossil) ===")
    m19_25 = cpi_mult(2019, 2025)
    for yr, ch4_st, gross_m, net_m in [
        (2028, 4_900_000, 3600.0, 2500.0),
        (2030, 5_000_000, 3900.0, 2600.0),
        (2038, 5_200_000, 4600.0, 3200.0),
    ]:
        ch4_mt = ch4_st * SHORT_TO_METRIC
        tg_19 = gross_m * 1e6 / ch4_mt
        tn_19 = net_m * 1e6 / ch4_mt
        print(
            f"  {yr}: {ch4_mt/1e6:.2f} Mt CH4/yr | gross=${tg_19:5.0f}/tCH4 2019$ (${tg_19/GWP100_FOSSIL:5.2f} g100, ${tg_19*m19_25/GWP100_FOSSIL:5.2f} in 2025$) | "
            f"net=${tn_19:5.0f}/tCH4 2019$ (${tn_19/GWP100_FOSSIL:5.2f} g100, ${tn_19*m19_25/GWP100_FOSSIL:5.2f} in 2025$)"
        )

    # 6. Satellite-Snapshot Cost-Assignment Impossibility (1,000 kg/h single detection)
    print("\n=== 6. Why a Single 1,000 kg/h Satellite Snapshot Cannot Assign Per-Facility Cost or Avoided Mass ===")
    # Coal: 1,000 kg/h = 8,760 t CH4/yr if continuous; VAM RTO $/tCO2e100 swings 3.0x on conc 0.3%->0.9%
    v03 = vam_rto_cost(0.3, r=0.12, cost_mult=1.35)["g100_net"]
    v09 = vam_rto_cost(0.9, r=0.12, cost_mult=1.35)["g100_net"]
    print(f"  Coal VAM (1,000 kg/h): conc 0.3% vs 0.9% (+35%, 12% DR) -> ${v03:.2f} vs ${v09:.2f}/tCO2e100 ({v03/v09:.2f}x spread); duty/reloc adds more.")
    # Landfill: +5 pp vs +15 pp CE gain on G_mod=18.5kt (infill, scaled marginal blower CFM matching §2B)
    ab5 = 18496.0 * 0.05 * 0.98
    ab15 = 18496.0 * 0.15 * 0.98
    cfm5 = (ab5 / 0.98 / CH4_T_PER_MCF_CMOP / 0.50) * 1000.0 / (60.0 * 8760.0)
    cfm15 = (ab15 / 0.98 / CH4_T_PER_MCF_CMOP / 0.50) * 1000.0 / (60.0 * 8760.0)
    lf5 = lfg_gccs_flare_cost(0, cfm5, r=0.07, cost_mult=m13_25, include_flare=False, infill_wells=25, abated_t_override=ab5)["g100_net_bio"]
    lf15 = lfg_gccs_flare_cost(0, cfm15, r=0.07, cost_mult=m13_25, include_flare=False, infill_wells=25, abated_t_override=ab15)["g100_net_bio"]
    bio_lo = biocover_cost(100.0, 20.0, 0.80, base_m2, life=50, r=0.07, cost_mult=m10_25)["g100_net_bio"]
    bio_hi = biocover_cost(100.0, 2.0, 0.44, base_m2, life=5, r=0.07, cost_mult=m10_25)["g100_net_bio"]
    print(f"  Landfill infill (+25 wells, {cfm5:.1f}/{cfm15:.1f} cfm): +5pp vs +15pp CE -> ${lf5:.2f} vs ${lf15:.2f}/tCO2e100 ({lf5/lf15:.2f}x spread); biocover 2..20 g/m2/d & 5..50 yr -> ${bio_lo:.2f}..${bio_hi:.2f} ({bio_hi/bio_lo:.1f}x spread).")
    # O&G: 1,000 kg/h snapshot lasting 1 day (24 t) vs 17 days (408 t) vs 365 days (8,760 t)
    for fix_cost in (1000.0, 10000.0, 100000.0):
        vals = [fix_cost / (1.0 * d_dur * 24.0) for d_dur in (1, 17, 365)]
        print(f"  O&G repair (${fix_cost:,.0f} one-off): 1d / 17d / 365d duration -> ${vals[0]:7.2f} / ${vals[1]:6.2f} / ${vals[2]:5.2f} per tCH4 (365x mass spread!)")


if __name__ == "__main__":
    main()
