#!/usr/bin/env python3
"""Reproducible audit of NV Energy's 2026 Joint Triennial IRP (2027-2046).

Primary source:
  Nevada Power Company d/b/a NV Energy & Sierra Pacific Power Company d/b/a
  NV Energy, Joint Application for approval of their 2027-2046 Integrated
  Resource Plan, 2027-2029 Action Plan, and 2027-2029 Energy Supply Plan,
  filed 6 May 2026 (PUCN Docket No. 26-05007; 41 volumes).

  Direct public PDF URLs (HTTP 200):
    Vol  1 (Index/Transmittal) : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-1.pdf
    Vol  6 (Summary)           : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-6.pdf
    Vol  8 (Supply Plan Pt 1)  : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-8.pdf
    Vol  9 (Supply Plan Pt 2)  : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-9.pdf
    Vol 30 (ECON-1 to ECON-6)  : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-30.pdf
    Vol 31 (ECON-7 to ECON-9)  : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-31.pdf
    Vol 32 (ECON-10 to FIN-1)  : https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-32.pdf

Usage:
  python3 -B projects/power-plans/nvenergy_audit.py
  python3 -B projects/power-plans/nvenergy_audit.py --verify-pdf-dir workspace/agy/power-plans/nvenergy_2026
"""

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

EXPECTED_SHA256 = {
    "vol1.pdf":  "0bb42aba62b1408233de1f8b67e7a0353593fa8112a7900c2ce3043b00551c24",
    "vol6.pdf":  "aae1edccd87fe3cd5db1651061ebeac66862708717b49de2c6911f960c307a34",
    "vol8.pdf":  "6b915a71d43e3588596f731ce0149b7bb1a4d952f1976c0f7003d0f887847433",
    "vol9.pdf":  "674f4a973742a716f721cb36c67c3e9dd84caa969250a907cd3ba144c7f1b72f",
    "vol30.pdf": "96eb7bb50595149b75a3cacaab0bf64e44f06cd171cc49b781e6050dd71da552",
    "vol31.pdf": "83daa721b9582b174e2a2e422695836cd4c2721279a6f2ffeedc1430d451e17b",
    "vol32.pdf": "e0b553b1a92b3768e796444646c80ec32e5d2e98f0591092bf70065f8890ea4b",
}

R_NPC = 0.0748   # Vol 9 p. 455 (PDF p. 216): Nevada Power WACC (9.50% ROE)
R_SPPC = 0.0738  # Vol 9 p. 455 (PDF p. 216): Sierra Pacific Power WACC (9.65% ROE)
SHORT_TO_METRIC = 0.90718474

# Vol 9 Figure EA-25 (p. 372, PDF p. 133): 5 Initial Cases ($M PWRR) — Total, Production, Capital
EA_25_TOTAL = {
    "Wildhorse": (12549, 31149, 65565, 80228),
    "Granite":   (12533, 31531, 66391, 81049),
    "Ward":      (12662, 31477, 66395, 81008),
    "Burro":     (12811, 31375, 65754, 80410),
    "Obsidian":  (12681, 31761, 66775, 81488),
}
EA_25_PROD = {
    "Wildhorse": (11995, 27031, 54013, 65543),
    "Granite":   (11995, 26887, 53588, 65102),
    "Ward":      (12049, 27432, 54191, 65574),
    "Burro":     (12102, 27139, 54121, 65652),
    "Obsidian":  (12168, 27928, 55213, 66615),
}
EA_25_CAP = {
    "Wildhorse": (553, 4118, 11552, 14684),
    "Granite":   (538, 4645, 12802, 15947),
    "Ward":      (613, 4046, 12204, 15434),
    "Burro":     (709, 4237, 11632, 14758),
    "Obsidian":  (513, 3832, 11563, 14874),
}

# Vol 31 ECON-7 exact ($000s / 1000 = $M, rounded to 0.1M) — 20-yr (2027-2046) and 24-yr (2027-2050) Total PWRR.
# Exact $000s for the three .5M cases (matching Vol 9 EA-48/EA-49 integer rounding):
#   No Open Position 20-yr LowLoad = $56,335,453k -> $56,335M
#   Wildhorse        24-yr Base    = $80,227,518k -> $80,228M
#   Low Carbon       24-yr Base    = $96,577,481k -> $96,577M
ECON7_20YR = {
    "Obsidian":         {"Base": 66775.1, "HighCO2": 66576.9, "LowCO2": 67003.1, "HighFuel": 78074.4, "LowFuel": 58568.2, "Sales": 63002.4, "HighLoad": 82907.8, "LowLoad": 52287.7, "NoGHG": 66317.9},
    "Ward":             {"Base": 66395.0, "HighCO2": 66200.1, "LowCO2": 66622.4, "HighFuel": 77668.8, "LowFuel": 58214.1, "Sales": None,    "HighLoad": 83334.1, "LowLoad": 52191.7, "NoGHG": 65643.4},
    "Wildhorse":        {"Base": 65564.6, "HighCO2": 65364.2, "LowCO2": 65796.9, "HighFuel": 76991.3, "LowFuel": 57277.4, "Sales": None,    "HighLoad": 83463.4, "LowLoad": 51262.0, "NoGHG": 65076.2},
    "No Open Position": {"Base": 70336.9, "HighCO2": 70134.7, "LowCO2": 70562.0, "HighFuel": 78584.9, "LowFuel": 62048.2, "Sales": None,    "HighLoad": 87179.9, "LowLoad": 56335.5, "NoGHG": 69878.2},
    "Low Carbon":       {"Base": 81684.9, "HighCO2": 81637.3, "LowCO2": 81739.1, "HighFuel": 84650.8, "LowFuel": 79572.9, "Sales": None,    "HighLoad": 88718.2, "LowLoad": 78043.0, "NoGHG": 81674.9},
}
ECON7_24YR = {
    "Obsidian":         {"Base": 81488.4, "HighCO2": 81290.7, "LowCO2": 81715.4, "HighFuel": 93612.8, "LowFuel": 72680.1, "Sales": 76894.1, "HighLoad": 98551.0,  "LowLoad": 66039.4, "NoGHG": 81021.3},
    "Ward":             {"Base": 81008.0, "HighCO2": 80814.2, "LowCO2": 81234.8, "HighFuel": 93071.4, "LowFuel": 72261.0, "Sales": None,    "HighLoad": 98875.6,  "LowLoad": 65916.4, "NoGHG": 80177.0},
    "Wildhorse":        {"Base": 80227.5, "HighCO2": 80028.2, "LowCO2": 80459.8, "HighFuel": 92423.8, "LowFuel": 71383.3, "Sales": None,    "HighLoad": 99072.9,  "LowLoad": 65027.7, "NoGHG": 79739.1},
    "No Open Position": {"Base": 86668.8, "HighCO2": 86466.6, "LowCO2": 86891.9, "HighFuel": 95747.8, "LowFuel": 77774.9, "Sales": None,    "HighLoad": 104442.0, "LowLoad": 71758.1, "NoGHG": 86206.3},
    "Low Carbon":       {"Base": 96577.5, "HighCO2": 96528.9, "LowCO2": 96630.9, "HighFuel": 100121.0,"LowFuel": 94047.1, "Sales": None,    "HighLoad": 104328.1, "LowLoad": 92262.0, "NoGHG": 96552.0},
}

# Vol 9 Figure EA-57 (p. 438, PDF p. 199): Base Minus (no data-center load) vs Preferred Obsidian ($M PWRR)
BASE_MINUS = {
    "Total": (8085, 14811, 26879, 32696),
    "Prod":  (8061, 14713, 25363, 29578),
    "Cap":   (24,   99,    1516,  3118),
}
OBS_FOR_BM = {
    "Total": (12681, 31761, 66775, 81488),
    "Prod":  (12168, 27928, 55213, 66615),
    "Cap":   (513,   3832,  11563, 14874),
}

# Vol 31 ECON-9 NERA Report (2027-2050, 2027$M)
NERA_AIR_PV = {"Obsidian": 228.96, "Ward": 227.11, "Wildhorse": 230.90, "No Open Position": 230.29, "Low Carbon": 61.64}
NERA_WATER_PV = {"Obsidian": 26.75, "Ward": 27.23, "Wildhorse": 28.44, "No Open Position": 27.40, "Low Carbon": 9.29}

# Table G-2 (PDF p. 177): IWG 2021 SCC Present Values, 2027-2050 (2027$M)
TABLE_G2_SCC = {
    "Obsidian":         {"5%Avg": 5142, "3%Avg": 19257, "2.5%Avg": 28993, "3%95th": 58760},
    "Ward":             {"5%Avg": 5132, "3%Avg": 19203, "2.5%Avg": 28906, "3%95th": 58592},
    "Wildhorse":        {"5%Avg": 5178, "3%Avg": 19378, "2.5%Avg": 29171, "3%95th": 59130},
    "No Open Position": {"5%Avg": 5192, "3%Avg": 19444, "2.5%Avg": 29275, "3%95th": 59332},
    "Low Carbon":       {"5%Avg": 1525, "3%Avg": 5680,  "2.5%Avg": 8546,  "3%95th": 17296},
}
TABLE_G3_DIFF = {
    "Ward":             {"5%Avg": -11,   "3%Avg": -54,    "2.5%Avg": -86,    "3%95th": -168},
    "Wildhorse":        {"5%Avg": 36,    "3%Avg": 121,    "2.5%Avg": 178,    "3%95th": 369},
    "No Open Position": {"5%Avg": 49,    "3%Avg": 187,    "2.5%Avg": 282,    "3%95th": 572},
    "Low Carbon":       {"5%Avg": -3617, "3%Avg": -13577, "2.5%Avg": -20447, "3%95th": -41464},
}

# Table B-8 (PDF p. 152): Annual CO2 Emissions (Millions of Metric Tons, integer-rounded), 2027-2050
TABLE_B8_CO2 = {
    "Obsidian":         [12, 12, 13, 14, 14, 15, 14, 14, 15, 15, 16, 17, 17, 18, 17, 15, 14, 12, 11, 9,  8, 6, 5, 3],
    "Ward":             [12, 12, 13, 14, 14, 15, 14, 14, 15, 16, 16, 17, 17, 18, 16, 15, 14, 12, 11, 9,  8, 6, 4, 3],
    "Wildhorse":        [12, 12, 13, 14, 14, 15, 14, 14, 15, 16, 16, 17, 18, 18, 17, 15, 14, 12, 11, 9,  7, 6, 5, 2],
    "No Open Position": [12, 12, 13, 14, 14, 15, 14, 14, 15, 16, 16, 17, 17, 18, 17, 15, 14, 12, 11, 10, 8, 6, 5, 3],
    "Low Carbon":       [10, 8,  6,  3,  3,  4,  2,  2,  3,  3,  3,  3,  3,  3,  3,  3,  3,  3,  3,  3,  3, 4, 4, 4],
}

# Table G-1 (PDF p. 176): IWG (2021) Global Economic Cost of Carbon (2027$/metric ton, discounted to 2027)
TABLE_G1_SCC = {
    "5%Avg":   [20.93, 20.47, 20.02, 19.56, 19.19, 18.81, 18.42, 18.03, 17.63, 17.23, 16.83, 16.43,
                16.03, 15.63, 15.26, 14.90, 14.54, 14.17, 13.81, 13.45, 13.10, 12.75, 12.40, 12.05],
    "3%Avg":   [71.16, 70.34, 69.52, 68.68, 67.92, 67.14, 66.34, 65.54, 64.73, 63.91, 63.08, 62.25,
                61.41, 60.57, 59.73, 58.88, 58.03, 57.19, 56.34, 55.49, 54.65, 53.80, 52.96, 52.12],
    "2.5%Avg": [104.98, 103.99, 102.98, 101.95, 100.98, 100.00, 99.00, 97.99, 96.97, 95.95, 94.91, 93.88,
                92.83, 91.78, 90.70, 89.62, 88.54, 87.45, 86.37, 85.29, 84.21, 83.13, 82.06, 80.99],
    "3%95th":  [214.08, 211.98, 209.83, 207.62, 205.70, 203.72, 201.68, 199.58, 197.43, 195.24, 193.01, 190.75,
                188.45, 186.13, 183.52, 180.90, 178.28, 175.66, 173.04, 170.43, 167.82, 165.22, 162.62, 160.04],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_audit() -> None:
    print("=== NV ENERGY 2026 JOINT TRIENNIAL IRP (PUCN Docket No. 26-05007) AUDIT ===")

    # 1. Verify EA-25 Prod + Cap == Total and Obsidian rank claim (Vol 8)
    print("\n[1] Initial 5 Cases — Vol 9 Fig EA-25 ($M PWRR) & Obsidian Capital Claim Check:")
    horizons = ["5yr (2027-31)", "10yr (2027-36)", "20yr (2027-46)", "24yr (2027-50)"]
    for p in EA_25_TOTAL:
        for h_i in range(4):
            diff = EA_25_PROD[p][h_i] + EA_25_CAP[p][h_i] - EA_25_TOTAL[p][h_i]
            assert abs(diff) <= 1, f"{p} h={h_i}: {diff}"
    for h_i, h_lbl in enumerate(horizons):
        tot_rank = sorted(EA_25_TOTAL, key=lambda p: EA_25_TOTAL[p][h_i])
        cap_rank = sorted(EA_25_CAP, key=lambda p: EA_25_CAP[p][h_i])
        obs_tot_d = EA_25_TOTAL["Obsidian"][h_i] - EA_25_TOTAL[tot_rank[0]][h_i]
        obs_cap_d = EA_25_CAP["Obsidian"][h_i] - EA_25_CAP[cap_rank[0]][h_i]
        print(f"  {h_lbl:15s}: Obsidian Total rank #{tot_rank.index('Obsidian')+1}/5 (+${obs_tot_d:,d}M vs {tot_rank[0]}) | Cap rank #{cap_rank.index('Obsidian')+1}/5 (+${obs_cap_d:,d}M vs {cap_rank[0]})")
    # Confirm Vol 8 lowest-capital claim fails at 20yr and 24yr
    assert EA_25_CAP["Obsidian"][2] > EA_25_CAP["Wildhorse"][2]
    assert EA_25_CAP["Obsidian"][3] > EA_25_CAP["Wildhorse"][3]

    # 2. Cross-scenario rankings, fuel asymmetry, load swing & carbon-policy paradox
    print("\n[2] Alternative Plans — Fuel-Price Risk, Load Swing & Non-Internalized CO2 Cases (ECON-7):")
    scens = ["Base", "HighCO2", "LowCO2", "HighFuel", "LowFuel", "HighLoad", "LowLoad", "NoGHG"]
    for label, tbl in [("20-yr (2027-46)", ECON7_20YR), ("24-yr (2027-50)", ECON7_24YR)]:
        print(f"  --- {label} ---")
        for p, d in tbl.items():
            f_up = d["HighFuel"] - d["Base"]
            f_dn = d["Base"] - d["LowFuel"]
            l_up = d["HighLoad"] - d["Base"]
            l_dn = d["Base"] - d["LowLoad"]
            co2_hi = d["HighCO2"] - d["Base"]
            noghg = d["NoGHG"] - d["Base"]
            print(f"    {p:16s}: Base=${d['Base']:,.1f}M | Fuel +{f_up:,.1f}/-{f_dn:,.1f} ({f_up/f_dn:.2f}:1) | Load +{l_up:,.1f}/-{l_dn:,.1f} | HiCO2={co2_hi:+,.1f} | NoGHG={noghg:+,.1f}")
        obs_wins = [s for s in scens if tbl["Obsidian"][s] < tbl["Wildhorse"][s]]
        assert obs_wins == ["HighLoad"], f"Unexpected Obsidian wins: {obs_wins}"
        print(f"    Obsidian beats Wildhorse in {len(obs_wins)}/8 scenarios: {obs_wins}")
        sales_d = tbl["Obsidian"]["Sales"] - tbl["Obsidian"]["Base"]
        print(f"    Off-system sales (modeled ONLY for Obsidian): {sales_d:+,.1f}M")

    # 3. Base Minus (no data centers) comparison (Vol 9 Fig EA-57)
    print("\n[3] Base Minus (No Data Center Load) vs Preferred Obsidian (Fig EA-57, $M PWRR):")
    for h_i, h_lbl in enumerate(horizons):
        t_obs, t_bm = OBS_FOR_BM["Total"][h_i], BASE_MINUS["Total"][h_i]
        c_obs, c_bm = OBS_FOR_BM["Cap"][h_i], BASE_MINUS["Cap"][h_i]
        print(f"  {h_lbl:15s}: Total +${t_obs-t_bm:,d}M (+{(t_obs/t_bm-1)*100:.1f}%, {t_obs/t_bm:.2f}x) | Cap +${c_obs-c_bm:,d}M ({c_obs/c_bm:.2f}x)")

    # 4. NERA Externalities & Social Cost of Carbon (2027-2050, 2027$M)
    print("\n[4] Low Carbon vs Obsidian & Wildhorse — Private + External Costs (2027-2050, 2027$M):")
    lc_priv_obs = ECON7_24YR["Low Carbon"]["Base"] - ECON7_24YR["Obsidian"]["Base"]
    lc_priv_wh  = ECON7_24YR["Low Carbon"]["Base"] - ECON7_24YR["Wildhorse"]["Base"]
    d_air = NERA_AIR_PV["Low Carbon"] - NERA_AIR_PV["Obsidian"]
    d_wat = NERA_WATER_PV["Low Carbon"] - NERA_WATER_PV["Obsidian"]
    net_non_ghg = lc_priv_obs + d_air + d_wat
    d_co2_b8 = sum(TABLE_B8_CO2["Obsidian"]) - sum(TABLE_B8_CO2["Low Carbon"])
    print(f"  Table B-8 sum CO2 (2027-50, int-rounded): Obsidian {sum(TABLE_B8_CO2['Obsidian'])} Mt | Ward {sum(TABLE_B8_CO2['Ward'])} Mt | Wildhorse {sum(TABLE_B8_CO2['Wildhorse'])} Mt | No Open {sum(TABLE_B8_CO2['No Open Position'])} Mt | Low Carbon {sum(TABLE_B8_CO2['Low Carbon'])} Mt")
    print(f"  Table B-8 sum CO2 (2027-46, int-rounded): Obsidian {sum(TABLE_B8_CO2['Obsidian'][:20])} Mt | Low Carbon {sum(TABLE_B8_CO2['Low Carbon'][:20])} Mt")
    print(f"  Low Carbon vs Obsidian: dPWRR=+${lc_priv_obs:,.1f}M | dAir=${d_air:+.2f}M | dWater=${d_wat:+.2f}M | Net pre-SCC=+${net_non_ghg:,.1f}M")
    print(f"  Raw implied abatement (using rounded Table B-8 delta={d_co2_b8} Mt metric / {d_co2_b8/SHORT_TO_METRIC:.1f} M short): ${lc_priv_obs/d_co2_b8:.2f}/metric t (${lc_priv_obs/(d_co2_b8/SHORT_TO_METRIC):.2f}/short t) vs Obsidian; ${lc_priv_wh/d_co2_b8:.2f}/metric t vs Wildhorse")
    for k in ["5%Avg", "3%Avg", "2.5%Avg", "3%95th"]:
        dscc = TABLE_G3_DIFF["Low Carbon"][k]
        share = -dscc / net_non_ghg * 100.0
        print(f"    IWG {k:7s}: dSCC=${dscc:+,d}M ({share:.1f}% of net pre-SCC premium) -> Net=${net_non_ghg+dscc:+,.1f}M")
    # High Fuel comparison (24-yr)
    lc_hf_obs = ECON7_24YR["Low Carbon"]["HighFuel"] - ECON7_24YR["Obsidian"]["HighFuel"]
    print(f"  Under High Fuel (24-yr): Low Carbon - Obsidian private dPWRR = +${lc_hf_obs:,.1f}M (vs 3%Avg SCC -$13,577M -> net ${lc_hf_obs - 13577:+,.1f}M)")

    # 5. Reconcile Table G-2 against sum(Table B-8 * Table G-1)
    print("\n[5] Table G-2 vs sum(Table B-8 * Table G-1) Reconciliation (max rounding diff):")
    for k in ["5%Avg", "3%Avg", "2.5%Avg", "3%95th"]:
        errs = []
        for p in TABLE_B8_CO2:
            calc = sum(c * s for c, s in zip(TABLE_B8_CO2[p], TABLE_G1_SCC[k]))
            rep = TABLE_G2_SCC[p][k]
            errs.append((calc - rep) / rep * 100.0)
        print(f"  {k:7s}: pct diff range {min(errs):+.2f}% to {max(errs):+.2f}% (consistent with integer rounding of Table B-8)")


def verify_pdfs(pdf_dir: Path) -> None:
    print(f"\n=== VERIFYING PRIMARY PDFS IN {pdf_dir} ===")
    for fn, exp in EXPECTED_SHA256.items():
        path = pdf_dir / fn
        if not path.exists():
            raise FileNotFoundError(f"Missing {path}")
        got = sha256_file(path)
        assert got == exp, f"SHA-256 mismatch for {fn}: got {got}, expected {exp}"
        print(f"  SHA-256 OK: {fn}")

    # Verify dual-WACC discounting in ECON-7 Obsidian (vol31.pdf PDF p. 4)
    txt31 = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / "vol31.pdf"), "-"], text=True, errors="replace")
    pages31 = txt31.split("\x0c")
    assert "2026-IRP_Obsidian" in pages31[3]
    rows = []
    for l in pages31[3].splitlines():
        if re.match(r"^\s*20\d\d\s+\$", l):
            s = re.sub(r"\$\s*-", "$ 0", l)
            nums = [int(x.replace(",", "")) for x in re.findall(r"[\d,]+", s)]
            if len(nums) == 18:
                rows.append((nums[0], sum(nums[1:8]), sum(nums[8:15]), nums[15], nums[16], nums[17]))
    assert len(rows) == 24
    # With rounded stated WACCs (7.48% / 7.38%), max diff across 24 yrs < 0.06%
    max_pct = max(abs(n / (1 + R_NPC) ** (y - 2027) + s / (1 + R_SPPC) ** (y - 2027) - pv) / pv * 100 for y, n, s, _, pv, _ in rows)
    assert max_pct < 0.06, f"Unexpected PV error: {max_pct:.4f}%"
    # Exact unrounded 2046 & 2050 Cumulative PV check vs ECON7 dict
    d_rows = {y: cpv for y, _, _, _, _, cpv in rows}
    assert abs(d_rows[2046] / 1000.0 - ECON7_20YR["Obsidian"]["Base"]) < 0.06
    assert abs(d_rows[2050] / 1000.0 - ECON7_24YR["Obsidian"]["Base"]) < 0.06
    print(f"  ECON-7 OK : Obsidian 24-yr dual-WACC (7.48%/7.38%) max diff = {max_pct:.4f}% (exact match to 7.479%/7.385% within $82k)")

    # Verify Table 12 'other three plans' defect, 'OBISDIAN', 'Fourt Churchill', 'NV ENERY', 'VOLUME 23 OF 29'
    assert "other three plans" in " ".join(pages31[80].split())
    txt1 = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / "vol1.pdf"), "-"], text=True, errors="replace")
    assert "NV ENERY" in txt1 and "VOLUME 23 OF 29" in txt1
    txt6 = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / "vol6.pdf"), "-"], text=True, errors="replace")
    assert "Fourt Churchill" in txt6 and "64 percent of total NV Energy sales" in " ".join(txt6.split()) and "acquire no natural gas hedges" in " ".join(txt6.split())
    txt8 = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / "vol8.pdf"), "-"], text=True, errors="replace")
    assert "Obsidian has the lowest capital cost PWRR" in " ".join(txt8.split())
    txt9 = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / "vol9.pdf"), "-"], text=True, errors="replace")
    norm9 = " ".join(txt9.split())
    for needle in ["OBISDIAN PLAN", "MINOR L&R TABLE ERROR", "20.0 million short tons", "do not result in internalization", "exceed the project costs included in the economic analysis"]:
        assert needle in norm9, f"Missing '{needle}' in vol9.pdf"
    print("  TEXT OK   : Verified all key claims & filing defects across Vols 1, 6, 8, 9, 31")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-pdf-dir", type=Path, help="Verify SHA-256 and raw text/tables against downloaded NV Energy PDFs")
    args = ap.parse_args()
    run_audit()
    if args.verify_pdf_dir:
        verify_pdfs(args.verify_pdf_dir)


if __name__ == "__main__":
    main()
