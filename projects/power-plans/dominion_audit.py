"""Reproducible quantitative audit of Dominion Energy Virginia & North Carolina's
2026 Integrated Resource Plan (filed October 15, 2026; VA SCC Case No. PUR-2026-00163;
NCUC full IRP under Rule R8-60).

Primary source:
- Dominion Energy 2026 Integrated Resource Plan (400 pp., filed Oct 15, 2026),
  SHA-256: 18bceec10f41683e72ef8d08cbfd770b5d173948719e1bcf29722674e0eb433a
  https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf

Usage:
  python3 projects/power-plans/dominion_audit.py
  python3 projects/power-plans/dominion_audit.py --verify-pdf <path_to_pdf>

Standalone mode uses Python standard library only. Optional --verify-pdf checks
key transcribed tables directly against the official PDF (requires pypdf).
"""

from __future__ import annotations

import argparse
import hashlib
import re

EXPECTED_PDF_SHA256 = "18bceec10f41683e72ef8d08cbfd770b5d173948719e1bcf29722674e0eb433a"

# Table 5-2 (PDF p. 56) & Table 5-3 (PDF p. 57):
# (sys_cost_b, grid_b, sup_b, trans_b, tot_cost_b, delta_b, capex_b, co2_2046_mt,
#  solar_mw, wind_mw, storage_mw, nuclear_mw, gas_mw, retire_mw)
PORTFOLIOS = {
    "Company Preferred Plan": (
        155.7, -2.2, 0.6, 29.4, 183.4, 0.0, 91.5, 47.0,
        21229, 3479, 3525, 2046, 8965, 0,
    ),
    "Forced Retirements by 2045": (
        168.4, -2.2, 0.6, 40.1, 206.9, 23.4, 224.0, 14.1,
        41329, 3400, 12750, 10566, 3083, -11590,
    ),
    "Forced Full Storage": (
        162.1, -2.2, 0.6, 29.4, 189.8, 6.3, 112.5, 48.2,
        21550, 3479, 14525, 1364, 7099, 0,
    ),
    "VA Staff: Without Targets": (
        116.7, -2.2, 0.6, 29.4, 144.5, -39.0, 61.3, 56.7,
        20400, 3400, 2100, 1364, 8965, 0,
    ),
    "VA Staff: DC Load Restriction": (
        131.2, -2.2, 0.6, 29.4, 159.0, -24.5, 66.6, 25.9,
        21229, 3400, 3675, 0, 4949, 0,
    ),
    "VA Staff: Selected Model Inputs": (
        156.3, -2.2, 0.6, 29.4, 184.0, 0.5, 92.6, 51.4,
        14509, 3479, 3325, 2046, 10793, 0,
    ),
    "NC Public Staff: Selected Build Limits": (
        155.8, -2.2, 0.6, 29.4, 183.5, 0.1, 91.7, 46.3,
        23629, 3479, 5325, 2046, 8965, 0,
    ),
}

# Figure 5-5 (PDF p. 63) & Figure 5-6 (PDF p. 64):
# Portfolio sensitivities on Company Preferred Plan: (tot_cost_b, delta_b)
SENSITIVITIES_COST = {
    "Company Preferred Plan":         (183.4,   0.0),
    "High Load Forecast":             (217.0,  33.6),
    "Low Load Forecast":              (155.4, -28.0),
    "Company Load Forecast":          (178.0,  -5.4),
    "Least-Cost RPS":                 (173.2, -10.2),
    "High Fuel Prices":               (203.9,  20.5),
    "Low Fuel Prices":                (173.3, -10.1),
    "High Capital Construction Cost": (187.1,   3.7),
    "Low Capital Construction Cost":  (178.7,  -4.7),
}

# Figure 5-5 Load Forecast Sensitivities MW additions: (solar, wind, storage, gas, nuclear)
LOAD_SENS_MW = {
    "High Load":             (21829, 3479, 4300, 8965, 5624),
    "Low Load":              (21721, 3400, 4925, 4949, 1364),
    "Company Load Forecast": (21229, 3479, 3725, 8965, 2046),
    "Company Preferred":     (21229, 3479, 3525, 8965, 2046),
}

# Table 5-4 (PDF p. 58) build limits relevant to binding-cap checks
PREF_GAS_CC_CAP_MW = 2 * 3083   # 6,166 MW (Two 2x1 CC, max 2 units)
PREF_GAS_CT_CAP_MW = 3 * 933    # 2,799 MW (2X Advanced CT, max 3 units)
PREF_UTIL_SOLAR_ANNUAL_CAP_MW = 1200
NC_UTIL_SOLAR_ANNUAL_CAP_MW = 1500

# Appendix 1 (PDF p. 103, 105, 109) annual utility-scale solar additions (MW), 2027-2046
UTIL_SOLAR_2027_2046 = {
    "Company Preferred Plan": (
        0, 0, 0, 1380, 1148, 1148, 1148, 1148, 1208, 1148,
        1148, 1208, 1156, 1200, 1200, 1200, 1200, 1200, 1200, 1200,
    ),
    "Forced Full Storage": (
        0, 0, 0, 1380, 1148, 1148, 1148, 1148, 1208, 1148,
        1148, 1208, 1156, 1200, 1200, 1200, 1200, 1200, 1200, 1200,
    ),
    "NC Public Staff: Selected Build Limits": (
        0, 0, 0, 840, 1148, 1148, 1148, 1148, 1208, 1148,
        1448, 1448, 1456, 1500, 1500, 1500, 1500, 1500, 1500, 1500,
    ),
}

# Appendix 1 (PDF p. 103, 105, 109) 2046 market capacity (MW) and net energy purchases (GWh)
MKT_2046 = {
    "Company Preferred Plan":                (1800, 16392),
    "Forced Retirements by 2045":            (3000, -5353),
    "Forced Full Storage":                   (   0, 17851),
    "NC Public Staff: Selected Build Limits":(1200, 13180),
}

# Existing coal units: Appendix 4K-1 (PDF p. 341, Summer MW, COD, State),
# Figure 5-4 (PDF p. 62, 20-yr cash-flow NPV $M at plant level),
# Appendix 4K-3 (PDF p. 348, actual 2023-2025 and projected 2026-2046 NCF %).
COAL_UNITS = {
    "Clover 1": {
        "state": "VA", "cod": 1995, "summer_mw": 198, "plant": "Clover",
        "ncf_23_25": (3, 12, 22),
        "ncf_26_46": (37, 21, 22, 25, 20, 15, 19, 20, 5, 10, 1, 2, 5, 7, 11, 9, 11, 15, 15, 22, 23),
    },
    "Clover 2": {
        "state": "VA", "cod": 1996, "summer_mw": 176, "plant": "Clover",
        "ncf_23_25": (4, 11, 21),
        "ncf_26_46": (31, 30, 21, 26, 22, 20, 21, 21, 6, 12, 1, 2, 6, 8, 12, 11, 12, 16, 17, 24, 26),
    },
    "Virginia City Hybrid": {
        "state": "VA", "cod": 2012, "summer_mw": 508, "plant": "Virginia City",
        "ncf_23_25": (14, 20, 38),
        "ncf_26_46": (38, 30, 30, 29, 24, 22, 22, 25, 8, 18, 8, 8, 12, 16, 22, 17, 20, 25, 26, 32, 34),
    },
    "Mount Storm 1": {
        "state": "WV", "cod": 1965, "summer_mw": 470, "plant": "Mt Storm",
        "ncf_23_25": (21, 29, 32),
        "ncf_26_46": (53, 55, 47, 55, 77, 60, 78, 79, 78, 79, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61, 61),
    },
    "Mount Storm 2": {
        "state": "WV", "cod": 1966, "summer_mw": 483, "plant": "Mt Storm",
        "ncf_23_25": (25, 24, 35),
        "ncf_26_46": (54, 53, 56, 60, 47, 80, 66, 63, 81, 84, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67),
    },
    "Mount Storm 3": {
        "state": "WV", "cod": 1973, "summer_mw": 455, "plant": "Mt Storm",
        "ncf_23_25": (29, 36, 25),
        "ncf_26_46": (60, 54, 57, 49, 80, 62, 58, 71, 80, 84, 68, 68, 68, 68, 68, 67, 67, 67, 67, 67, 67),
    },
}
COAL_PLANT_CASHFLOW_NPV_M = {"Clover": 783, "Virginia City": 579, "Mt Storm": 6708}
MT_STORM_3_UPRATE_2030_MW = 14  # PDF p. 53 & Appendix 4K-7 p. 354
MT_STORM_NAMEPLATE_MW = {"Mount Storm 1": 570.2, "Mount Storm 2": 570.2, "Mount Storm 3": 522.0}  # App. 4J p. 338

# Appendix 4I-2 (PDF p. 320), Appendix 4I-3 (PDF p. 321), and Appendix 4I-17 (PDF p. 335)
# (year, hh_base, hh_high, hh_low, z5_base, z5_high, z5_low, rggi_base)
COMMODITY_4I = (
    (2026, 3.25,  3.25, 3.25, 3.85,  3.85,  4.89, 47.62),
    (2027, 3.40,  3.41, 3.40, 4.37,  4.38,  4.87, 44.99),
    (2028, 3.92,  4.81, 3.41, 4.66,  5.55,  4.93, 40.48),
    (2029, 4.43,  7.03, 3.13, 4.68,  7.28,  5.00, 34.42),
    (2030, 4.66,  7.67, 3.29, 4.71,  7.72,  5.26, 35.83),
    (2031, 4.98,  8.21, 3.49, 5.01,  8.23,  8.23, 38.34),
    (2032, 5.31,  8.95, 3.92, 5.29,  8.93,  8.93, 41.02),
    (2033, 5.55,  9.35, 3.97, 5.53,  9.34,  9.34, 43.89),
    (2034, 5.77,  9.76, 3.95, 5.74,  9.73,  9.73, 46.96),
    (2035, 6.01, 10.30, 4.09, 6.00, 10.29, 10.29, 50.25),
    (2036, 6.24, 11.13, 4.28, 6.24, 11.13, 11.13, 53.77),
    (2037, 6.48, 11.94, 4.38, 6.47, 11.93, 11.93, 57.53),
    (2038, 6.73, 12.45, 4.34, 6.74, 12.46, 12.46, 57.87),
    (2039, 6.99, 13.10, 4.32, 6.98, 13.09, 13.09, 60.63),
    (2040, 7.27, 13.57, 4.31, 7.21, 13.50, 13.50, 63.58),
    (2041, 7.63, 14.76, 4.28, 7.54, 14.66, 14.66, 66.72),
    (2042, 8.01, 15.63, 4.23, 7.90, 15.52, 15.52, 70.03),
    (2043, 8.40, 16.31, 4.21, 8.21, 16.13, 16.13, 73.52),
    (2044, 8.81, 17.04, 4.21, 8.58, 16.81, 16.81, 77.25),
    (2045, 9.23, 18.06, 4.24, 8.97, 17.80, 17.80, 81.16),
    (2046, 9.45, 18.95, 4.27, 9.27, 18.77, 18.77, 85.27),
)


def verify_against_pdf(pdf_path):
    """Cross-check SHA-256 and key tables directly against the official PDF."""
    h = hashlib.sha256()
    with open(pdf_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    assert h.hexdigest() == EXPECTED_PDF_SHA256, f"SHA-256 mismatch: {h.hexdigest()}"

    import pypdf  # optional, only needed for --verify-pdf

    r = pypdf.PdfReader(pdf_path)
    assert len(r.pages) == 400

    # Check Appendix 4I-2 (p. 320), 4I-3 (p. 321), 4I-17 (p. 335)
    for page_idx, col_slice in ((319, (1, 2, 3)), (320, (4, 5, 6)), (334, (7,))):
        txt = r.pages[page_idx].extract_text() or ""
        by_yr = {}
        for ln in txt.splitlines():
            toks = ln.split()
            if len(toks) >= 4 and toks[0].isdigit() and 2026 <= int(toks[0]) <= 2046:
                by_yr[int(toks[0])] = [float(x) for x in toks[1:4]]
        assert len(by_yr) == 21, f"Expected 21 years on PDF p.{page_idx+1}, got {len(by_yr)}"
        for row in COMMODITY_4I:
            yr = row[0]
            for j, cidx in enumerate(col_slice):
                assert abs(by_yr[yr][j] - row[cidx]) < 1e-6, f"Mismatch p.{page_idx+1} {yr}"

    # Check Appendix 4K-3 (p. 348) coal NCF rows
    p348 = r.pages[347].extract_text() or ""
    for uname, info in COAL_UNITS.items():
        pat = "Virginia City Hybrid Energy Center" if uname == "Virginia City Hybrid" else uname
        m = re.search(rf"{re.escape(pat)}\s+([\d\s]+)", p348)
        assert m, f"Missing {pat} on PDF p.348"
        nums = [int(x) for x in m.group(1).split()[:24]]
        assert tuple(nums[:3]) == info["ncf_23_25"], f"NCF 23-25 mismatch for {uname}"
        assert tuple(nums[3:24]) == info["ncf_26_46"], f"NCF 26-46 mismatch for {uname}"

    # Check Appendix 1 (p. 103, 105, 109) annual utility solar additions
    for pnum, name in ((103, "Company Preferred Plan"),
                       (105, "Forced Full Storage"),
                       (109, "NC Public Staff: Selected Build Limits")):
        txt = r.pages[pnum - 1].extract_text() or ""
        sol_by_yr = {}
        for ln in txt.splitlines():
            toks = ln.split()
            if len(toks) >= 3 and toks[0].isdigit() and 2027 <= int(toks[0]) <= 2046:
                sol_by_yr[int(toks[0])] = int(toks[1].replace(",", ""))
        assert len(sol_by_yr) == 20
        actual = tuple(sol_by_yr[y] for y in range(2027, 2047))
        assert actual == UTIL_SOLAR_2027_2046[name], f"Solar mismatch on p.{pnum}"

    # Check Table 5-2 (p. 56) & Table 5-3 (p. 57) key rows across all 7 portfolios
    p56 = r.pages[55].extract_text() or ""
    p57 = r.pages[56].extract_text() or ""
    port_order = list(PORTFOLIOS.keys())
    for label, page_txt, idx, is_int in (
        ("Total System Costs ($B)", p56, 0, False),
        ("Transmission", p56, 3, False),
        ("Total Portfolio Cost ($B)", p57, 4, False),
        ("Construction CAPEX ($B)", p57, 6, False),
        ("modeled year (2046)", p57, 7, False),
        ("Solar (MW)", p57, 8, True),
        ("Wind (MW)", p57, 9, True),
        ("Storage (MW)", p57, 10, True),
        ("Nuclear (MW)", p57, 11, True),
        ("Natural Gas (MW)", p57, 12, True),
        ("Retirements (MW)", p57, 13, True),
    ):
        m = re.search(re.escape(label) + r"[^\d\-]*([\-\d,\.\s]+)", page_txt)
        assert m, f"Missing row {label!r} in Table 5-2/5-3"
        raw_nums = re.findall(r"-?\d[\d,]*\.?\d*", m.group(1))
        # Skip superscript footnote numbers immediately attached to label (17, 18, 19, 20)
        if raw_nums and raw_nums[0] in ("17", "18", "19", "20") and len(raw_nums) >= 8:
            raw_nums = raw_nums[1:]
        vals = [int(x.replace(",", "")) if is_int else float(x.replace(",", "")) for x in raw_nums[:7]]
        exp = [PORTFOLIOS[k][idx] for k in port_order]
        assert vals == exp, f"Mismatch in {label}: got {vals} vs {exp}"

    # Check Figure 5-4 (p. 62) coal plant cash-flow NPVs
    p62 = r.pages[61].extract_text() or ""
    for plant, exp_npv in COAL_PLANT_CASHFLOW_NPV_M.items():
        m = re.search(rf"{re.escape(plant)}\s+\$([\d,]+)", p62)
        assert m and int(m.group(1).replace(",", "")) == exp_npv, f"Figure 5-4 mismatch for {plant}"

    # Check Figure 5-5 (p. 63) load sensitivity MW additions
    p63 = r.pages[62].extract_text() or ""
    for lname, exp_mw in LOAD_SENS_MW.items():
        pat = r"\s+".join(re.escape(w) for w in lname.split())
        m = re.search(pat + r"\s+([\d,\s]+)", p63)
        assert m, f"Missing {lname} in Figure 5-5"
        nums = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", m.group(1))[:5]]
        # Table columns on p.63 are Solar, Wind, Storage, Natural Gas, Nuclear
        assert tuple(nums) == exp_mw, f"Figure 5-5 mismatch for {lname}: {nums} vs {exp_mw}"

    # Check Figure 5-6 (p. 64) sensitivity costs
    p64 = r.pages[63].extract_text() or ""
    for sname, (exp_cost, exp_delta) in SENSITIVITIES_COST.items():
        m = re.search(re.escape(sname) + r"\s+(\d+\.\d)\s+(\(?[\d\.]+\)?|-)", p64)
        assert m, f"Missing {sname} in Figure 5-6"
        got_c = float(m.group(1))
        d_tok = m.group(2)
        got_d = 0.0 if d_tok == "-" else (-float(d_tok[1:-1]) if d_tok.startswith("(") else float(d_tok))
        assert abs(got_c - exp_cost) < 1e-6 and abs(got_d - exp_delta) < 1e-6, f"Figure 5-6 mismatch {sname}"

    print(
        "[PDF VERIFY PASS] SHA-256 matched and Tables 5-2/5-3, Figs 5-4/5-5/5-6, "
        "Tables 4I-2/4I-3/4I-17, 4K-3, and App. 1 verified."
    )


def run_audit():
    print("=== 1. PORTFOLIO ARITHMETIC, BUILD CAPS & FORCED FULL STORAGE BOOMERANG ===")
    pref = PORTFOLIOS["Company Preferred Plan"]
    for name, p in PORTFOLIOS.items():
        # Check Table 5-2 additive arithmetic within displayed 0.1B rounding
        calc_tot = p[0] + p[1] + p[2] + p[3]
        assert abs(calc_tot - p[4]) <= 0.11, f"Total mismatch {name}: {calc_tot} vs {p[4]}"
        assert abs((p[4] - pref[4]) - p[5]) <= 0.11, f"Delta mismatch {name}"
        tot_build = p[8] + p[9] + p[10] + p[11] + p[12]
        print(
            f"{name:38s} | NPV=${p[4]:5.1f}B ({p[5]:+5.1f}B) | Trans=${p[3]:4.1f}B | "
            f"CAPEX=${p[6]:5.1f}B | 2046 CO2={p[7]:4.1f}Mt | Gas={p[12]:5d}MW | "
            f"Solar={p[8]:5d}MW | Stor={p[10]:5d}MW | Build={tot_build/1000:4.1f}GW"
        )

    # Check gas build cap saturation (Table 5-4)
    assert pref[12] == PREF_GAS_CC_CAP_MW + PREF_GAS_CT_CAP_MW
    # Check solar build cap saturation (Appendix 1)
    pref_sol = UTIL_SOLAR_2027_2046["Company Preferred Plan"]
    ffs_sol = UTIL_SOLAR_2027_2046["Forced Full Storage"]
    nc_sol = UTIL_SOLAR_2027_2046["NC Public Staff: Selected Build Limits"]
    assert sum(pref_sol) == 20240 and ffs_sol == pref_sol
    assert all(x == PREF_UTIL_SOLAR_ANNUAL_CAP_MW for x in pref_sol[13:])  # 2040-2046 (7 yrs)
    assert all(x == NC_UTIL_SOLAR_ANNUAL_CAP_MW for x in nc_sol[13:])      # 2040-2046 (7 yrs)
    print(
        f"\nCap check: Company Preferred builds {pref[12]:,} MW gas = 100.0% of CC ({PREF_GAS_CC_CAP_MW:,} MW) + "
        f"Adv. CT ({PREF_GAS_CT_CAP_MW:,} MW) caps, and hits the {PREF_UTIL_SOLAR_ANNUAL_CAP_MW:,} MW/yr "
        f"utility-solar cap in all 7 post-VCEA years (2040-2046)."
    )

    ffs = PORTFOLIOS["Forced Full Storage"]
    nc = PORTFOLIOS["NC Public Staff: Selected Build Limits"]
    print(
        f"Forced Full Storage vs Preferred: +{ffs[10]-pref[10]:,} MW storage, identical utility solar "
        f"({sum(ffs_sol):,} MW; only +{ffs[8]-pref[8]} MW small solar), {ffs[11]-pref[11]:+,} MW nuclear, "
        f"{ffs[12]-pref[12]:+,} MW gas, 2046 cap purchases {MKT_2046['Company Preferred Plan'][0]:,} -> "
        f"{MKT_2046['Forced Full Storage'][0]:,} MW, 2046 net energy imports "
        f"{MKT_2046['Company Preferred Plan'][1]:,} -> {MKT_2046['Forced Full Storage'][1]:,} GWh "
        f"(+{MKT_2046['Forced Full Storage'][1]-MKT_2046['Company Preferred Plan'][1]:,} GWh), "
        f"NPV +${ffs[5]:.1f}B (+{100*ffs[5]/pref[4]:.2f}%), 2046 Company-only CO2 (Table 5-3 fn. 20) "
        f"{pref[7]:.1f} -> {ffs[7]:.1f} Mt ({ffs[7]-pref[7]:+.1f} Mt, {100*(ffs[7]-pref[7])/pref[7]:+.2f}%, "
        f"on top of extra PJM imports)."
    )
    print(
        f"NC Public Staff vs Preferred: +{nc[8]-pref[8]:,} MW solar (immediately hitting 1,500 MW/yr cap in "
        f"all 7 years 2040-2046), +{nc[10]-pref[10]:,} MW storage, NPV +${nc[5]:.1f}B (+{100*nc[5]/pref[4]:.2f}%), "
        f"2046 net energy imports {MKT_2046['Company Preferred Plan'][1]:,} -> "
        f"{MKT_2046['NC Public Staff: Selected Build Limits'][1]:,} GWh, 2046 CO2 {pref[7]:.1f} -> {nc[7]:.1f} Mt "
        f"({nc[7]-pref[7]:+.1f} Mt)."
    )

    print("\n=== 2. DATA-CENTER LOAD DOMINANCE, 2:1 FUEL RISK & TRANSMISSION CLIFF ===")
    dc = PORTFOLIOS["VA Staff: DC Load Restriction"]
    fr = PORTFOLIOS["Forced Retirements by 2045"]
    low_gas = LOAD_SENS_MW["Low Load"][3]
    assert dc[12] == low_gas == 4949
    gas_drop_pct = 100.0 * (pref[12] - dc[12]) / pref[12]
    hi_fuel_d = SENSITIVITIES_COST["High Fuel Prices"][1]
    lo_fuel_d = SENSITIVITIES_COST["Low Fuel Prices"][1]
    asym_ratio = hi_fuel_d / abs(lo_fuel_d)
    fuel_share_of_fr = 100.0 * hi_fuel_d / fr[5]
    trans_jump = fr[3] - pref[3]
    trans_share_of_fr = 100.0 * trans_jump / fr[5]
    print(
        f"Gas buildout drops {pref[12]:,} -> {dc[12]:,} MW (-{pref[12]-dc[12]:,} MW, -{gas_drop_pct:.1f}%) under "
        f"both Low Load (NPV -$28.0B) and VA Staff DC Load Restriction (NPV -$24.5B, 2046 CO2 "
        f"{pref[7]:.1f} -> {dc[7]:.1f} Mt, -{100*(pref[7]-dc[7])/pref[7]:.1f}%, 0 MW nuclear)."
    )
    print(
        f"Asymmetric fuel risk on Preferred Plan: High Fuel +${hi_fuel_d:.1f}B vs Low Fuel ${lo_fuel_d:.1f}B "
        f"({asym_ratio:.2f}:1 upside/downside ratio); High Fuel risk alone equals {fuel_share_of_fr:.1f}% "
        f"of the entire ${fr[5]:.1f}B NPV delta of Forced Retirements by 2045 (-{100*(pref[7]-fr[7])/pref[7]:.1f}% 2046 CO2)."
    )
    print(
        f"Table 5-2 Transmission cliff: flat at ${pref[3]:.1f}B across 6 portfolios spanning 33.3-48.0 GW of "
        f"new build, jumping +${trans_jump:.1f}B to ${fr[3]:.1f}B solely for Forced Retirements by 2045 "
        f"({trans_share_of_fr:.1f}% of its ${fr[5]:.1f}B NPV gap; System Cost gap is +${fr[0]-pref[0]:.1f}B)."
    )

    print("\n=== 3. MOUNT STORM (WV) COAL SURGE vs VIRGINIA IN-STATE COAL UNDER RGGI ===")
    # Capacity-weighted NCF and 2027-2046 energy (MWh -> TWh)
    for grp, state in (("Virginia coal (Clover 1-2 + Virginia City)", "VA"),
                       ("West Virginia coal (Mount Storm 1-3)", "WV")):
        units = [(k, v) for k, v in COAL_UNITS.items() if v["state"] == state]
        tot_mw = sum(v["summer_mw"] for _, v in units)
        act_w = sum(v["summer_mw"] * sum(v["ncf_23_25"]) / 3.0 for _, v in units) / tot_mw
        # 2027-2046 corresponds to indices 1..20 of ncf_26_46 (index 0 is 2026)
        proj_w = sum(v["summer_mw"] * sum(v["ncf_26_46"][1:]) / 20.0 for _, v in units) / tot_mw
        twh_20yr = sum(v["summer_mw"] * (sum(v["ncf_26_46"][1:]) / 100.0) * 8760.0 for _, v in units) / 1e6
        if state == "WV":
            # Include 14 MW Mount Storm 3 CIR uprate for 2030-2046 (indices 4..20 of ncf_26_46)
            ms3_up_twh = MT_STORM_3_UPRATE_2030_MW * (sum(COAL_UNITS["Mount Storm 3"]["ncf_26_46"][4:]) / 100.0) * 8760.0 / 1e6
            np_twh = sum(
                MT_STORM_NAMEPLATE_MW[k] * (sum(v["ncf_26_46"][1:]) / 100.0) * 8760.0 for k, v in units
            ) / 1e6
        else:
            ms3_up_twh = 0.0
            np_twh = 0.0
        print(
            f"{grp}: {tot_mw:,} MW summer | 2023-25 actual avg NCF = {act_w:.1f}% -> "
            f"2027-46 projected avg NCF = {proj_w:.1f}% ({proj_w/act_w:.2f}x) | "
            f"2027-46 implied gen (summer-MW basis) = {twh_20yr:.1f} TWh"
            + (f" ({twh_20yr + ms3_up_twh:.1f} TWh incl. +14 MW MS3 2030 uprate; {np_twh:.1f} TWh on 1,662.4 MW nameplate)" if ms3_up_twh else "")
        )
        for k, v in units:
            a = sum(v["ncf_23_25"]) / 3.0
            p = sum(v["ncf_26_46"][1:]) / 20.0
            age46 = 2046 - v["cod"]
            print(
                f"  {k:22s} ({v['cod']}, age {age46} in 2046, {v['summer_mw']:3d} MW): "
                f"2023-25 {a:4.1f}% -> 2027-46 {p:4.1f}% (min {min(v['ncf_26_46'][1:]):2d}%, "
                f"max {max(v['ncf_26_46'][1:]):2d}%, 2046 {v['ncf_26_46'][-1]:2d}%)"
            )

    # Plant-level summer-MW-weighted summary (matching Table in DOMINION_2026_IRP.md)
    print("  Plant-level summer-MW-weighted NCF & Fig. 5-4 cash-flow NPV:")
    for plant, unit_keys in (
        ("Clover", ("Clover 1", "Clover 2")),
        ("Virginia City", ("Virginia City Hybrid",)),
        ("Mt Storm", ("Mount Storm 1", "Mount Storm 2", "Mount Storm 3")),
    ):
        mw = sum(COAL_UNITS[u]["summer_mw"] for u in unit_keys)
        act = sum(COAL_UNITS[u]["summer_mw"] * sum(COAL_UNITS[u]["ncf_23_25"]) / 3.0 for u in unit_keys) / mw
        proj = sum(COAL_UNITS[u]["summer_mw"] * sum(COAL_UNITS[u]["ncf_26_46"][1:]) / 20.0 for u in unit_keys) / mw
        twh = sum(COAL_UNITS[u]["summer_mw"] * (sum(COAL_UNITS[u]["ncf_26_46"][1:]) / 100.0) * 8760.0 for u in unit_keys) / 1e6
        npv = COAL_PLANT_CASHFLOW_NPV_M[plant]
        print(
            f"    {plant:14s} ({mw:4d} MW summer): 2023-25 {act:4.1f}% -> 2027-46 {proj:4.1f}% "
            f"| {twh:5.1f} TWh | Fig. 5-4 NPV = ${npv:,}M (${npv/mw:.2f}M / summer MW)"
        )
    rggi_vals = [r[7] for r in COMMODITY_4I]
    print(
        f"  VA RGGI CO2 allowance price (App. 4I-17, nominal $): ${rggi_vals[0]:.2f}/t (2026), "
        f"2027-46 range ${min(rggi_vals[1:]):.2f}-${max(rggi_vals[1:]):.2f}/t "
        f"(low ${min(rggi_vals):.2f}/t in 2029 -> ${rggi_vals[-1]:.2f}/t in 2046); "
        f"Mount Storm sits in WV (outside RGGI & VCEA)."
    )

    print("\n=== 4. PRIMARY FILING DEFECT: APPENDIX 4I-3 (ZONE 5 DELIVERED GAS LOW FUEL CASE, NOMINAL $) ===")
    above_base_26_30 = [r for r in COMMODITY_4I if 2026 <= r[0] <= 2030 and r[6] > r[4]]
    eq_high_31_46 = [r for r in COMMODITY_4I if 2031 <= r[0] <= 2046 and r[6] == r[5]]
    hh_below_base_31_46 = [r for r in COMMODITY_4I if 2031 <= r[0] <= 2046 and r[3] < r[1]]
    assert len(above_base_26_30) == 5, "Expected Low > Base in all 5 years 2026-2030"
    assert len(eq_high_31_46) == 16, "Expected Low == High in all 16 years 2031-2046"
    assert len(hh_below_base_31_46) == 16, "Expected Henry Hub Low < Base in all 16 years 2031-2046"
    max_z5_gap = max(r[6] - r[3] for r in COMMODITY_4I if r[0] >= 2031)
    print(
        f"Verified Appendix 4I-3 anomaly (nominal $/MMBtu): Zone 5 Low Fuel > Base in all 5/5 years 2026-2030 "
        f"($4.89-$5.26 vs $3.85-$4.71/MMBtu) and Low Fuel == High Fuel to the exact cent in all "
        f"16/16 years 2031-2046 ($8.23 rising to $18.77/MMBtu), while Henry Hub (App. 4I-2, nominal $) "
        f"shows Low Fuel $3.49-$4.27/MMBtu (max divergence +${max_z5_gap:.2f}/MMBtu in 2046)."
    )


def main():
    ap = argparse.ArgumentParser(description="Audit Dominion Energy 2026 IRP (filed Oct 15, 2026).")
    ap.add_argument("--verify-pdf", metavar="PDF", help="Path to Dominion 2026 IRP PDF for direct verification")
    args = ap.parse_args()
    if args.verify_pdf:
        verify_against_pdf(args.verify_pdf)
    run_audit()


if __name__ == "__main__":
    main()
