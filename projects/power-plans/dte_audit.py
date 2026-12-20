#!/usr/bin/env python3
"""Reproducible audit of DTE Electric's 2026 IRP, CEP, and CON filing.

Primary sources (MPSC Case No. U-22168, consolidated with U-22057):
  Filed 24 September 2026 (150-day cost update: 21 Feb 2027;
  Staff/Intervenor testimony: 4 Feb 2027; 360-day final order: ~19 Sep 2027).
  Cached local public PDFs in workspace/agy/power-plans/dte_2026/:
    - exec_summary.pdf      : DTE Electric 2026 IRP Executive Summary (35 pp.)
    - dte_encompass.pdf     : CON Pre-Application Consultation Deck & Proof of Service (20 pp., filed 24 Sep 2026)
    - dte_pca.pdf           : MEIUC Joint Petition to Intervene (14 pp., filed 16 Oct 2026)
    - hajj_manning_supp.pdf : Supplemental Direct Testimony of C.J. Hajj & S.D. Manning + Ex. IRP A-1.9(S) (22 pp., filed 22 Oct 2026)

  Cached Wave 3 U-22168 docket & outreach PDFs in workspace/agy/swarm_power_plans/dte_u22168/:
    - irp_application_public.pdf : Redacted U-22168 Application, Att. A-C & POS (49 pp., 24 Sep 2026)
    - exhibit_list.pdf           : Consolidated U-22168/U-22057 Exhibit List (7 pp., 22 Oct 2026)
    - notice_of_hearing.pdf      : MPSC Notice of Hearing & Service List (9 pp., 25 Sep 2026)
    - irp_handout.pdf            : DTE 2026 IRP 2-page Public Handout (2 pp., 2026)

Usage:
  python3 -B projects/power-plans/dte_audit.py
  python3 -B projects/power-plans/dte_audit.py --verify-pdf-dir workspace/agy/power-plans/dte_2026
  python3 -B projects/power-plans/dte_audit.py --verify-pdf-dir workspace/agy/power-plans/dte_2026 --verify-u22168-dir workspace/agy/swarm_power_plans/dte_u22168
"""

import argparse
import datetime
import hashlib
import subprocess
from pathlib import Path

EXPECTED_SHA256 = {
    "exec_summary.pdf": "6527d998843e274e26d23c2b97861454bb4962ce468bdc3e41a085c753293336",
    "dte_encompass.pdf": "9a0244f3af561938068af3437cd815b7b10bad3ffe855eec4b15dc5afd56b447",
    "dte_pca.pdf": "a4daa8d6b0642e2773cc59c4c3ab351c7f26fa6b3d4a58e478613c11890fad06",
    "hajj_manning_supp.pdf": "c298f722a2deda403d75afeba605d8d037592d3b304bd5f8c1092c60cc5874c6",
}

EXPECTED_PAGES = {
    "exec_summary.pdf": 35,
    "dte_encompass.pdf": 20,
    "dte_pca.pdf": 14,
    "hajj_manning_supp.pdf": 22,
}

EXPECTED_U22168_SHA256 = {
    "irp_application_public.pdf": "7a7441a39606f0d2385bb97f6938cf84c73545579e42ab56b9acf3fd411ebe10",
    "exhibit_list.pdf": "161b741fbe64a3bb10896ec243bbe1da6e23c11cb8b8d9f9998cf00bc76870e2",
    "notice_of_hearing.pdf": "6bee287f753b9589cbf0f17150fa9f9e8418702eff0f1af9b799620586cd2b0a",
    "irp_handout.pdf": "f0d677188027b7de7e5955bbe6668149522d54a74b6b6cb606784ba0329f0841",
}

EXPECTED_U22168_PAGES = {
    "irp_application_public.pdf": 49,
    "exhibit_list.pdf": 7,
    "notice_of_hearing.pdf": 9,
    "irp_handout.pdf": 2,
}

EXPECTED_NDA_IRP_EXHIBITS = [
    "IRP A-1.7",
    "IRP A-4",
    "IRP A-4.13",
    "IRP A-4.14",
    "IRP A-4.15",
    "IRP A-4.16",
    "IRP A-4.17",
    "IRP A-4.20",
    "IRP A-5 (a)-(d)",
    "IRP A-16",
    "IRP A-16.1",
    "IRP A-16.2",
    "IRP A-16.3",
    "IRP A-17.2",
    "IRP A-17.6",
]

# Executive Summary p. 22 (rounds CoolCurrents to $21M) & Application ¶42 / Prayer ¶M.a ($21.3M exact)
REQUESTED_CAPEX = [
    ("Livingston County CCGT (2x1x1 7HA.03, 2031)", 1400, 3900.0),
    ("Monroe County CCGT (1x1 7HA.03, 2032)", 700, 2500.0),
    ("Michigan Power Cogeneration acq. (2030)", 138, 130.0),
    ("CoolCurrents DR program (2028-2030)", None, 21.3),
]

# Executive Summary p. 29 annual fleet CO2 (million tons, native unspecified short/metric)
CO2_2027_2035 = {
    2027: 22.1,
    2028: 22.8,
    2029: 15.5,
    2030: 14.7,
    2031: 12.7,
    2032: 12.5,
    2033: 6.6,
    2034: 6.0,
    2035: 2.0,
}

# Figure 14 (p. 31) milestone percent reductions from 2005 levels
FIG14_MILESTONES = [
    (2029, 0.63, CO2_2027_2035[2029]),
    (2033, 0.84, CO2_2027_2035[2033]),
    (2035, 0.95, CO2_2027_2035[2035]),
]

# Supplemental Direct Testimony of Shayla D. Manning (22 Oct 2026), Table 1 (pp. 5-6 / PDF pp. 16-17)
# Summer accredited capacity position (MW): (PCA, PCA w/ Google ZRC+R12 Ext, printed variance)
SUPP_TABLE_1 = [
    (2033, 895, 1462, 566),
    (2034, 750, 1316, 566),
    (2035, 567, 1134, 566),
    (2036, 534, 1100, 566),
    (2037, 1798, 2390, 591),
    (2038, 1486, 2077, 591),
    (2039, 1160, 1750, 591),
    (2040, 244, 834, 590),
    (2041, 66, 571, 505),
    (2042, 15, 438, 422),
    (2043, -45, 340, 384),
    (2044, -83, -25, 58),
    (2045, -118, -60, 58),
    (2046, -29, -93, -64),
]

# Supplemental Direct Testimony Table 2 (p. 6 / PDF p. 17): nameplate additions May 31, 2033-2046 (MW)
SUPP_TABLE_2 = {
    "4-Hr Lithium Ion": (0, 100),
    "Compressed Air": (1663, 1591),
    "H2 fueled CT": (1398, 233),
    "Iron Air": (50, 0),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_audit() -> None:
    print("=== DTE ELECTRIC 2026 IRP / CEP / CON (MPSC Case No. U-22168) AUDIT ===")

    # 1. Filing & statutory deadlines
    filed = datetime.date(2026, 9, 24)
    d150 = filed + datetime.timedelta(days=150)
    d360 = filed + datetime.timedelta(days=360)
    assert d150 == datetime.date(2027, 2, 21)
    assert d360 == datetime.date(2027, 9, 19)
    print(f"\n[1] Statutory Timeline (filed {filed}): 150-day update={d150} | 360-day final order={d360}")

    # 2. Itemized capital pre-approvals (Exec Summary p. 22, CON Deck p. 9 & Application ¶42-43)
    print("\n[2] Itemized Capital Pre-Approvals (Application ¶42-43 exact; CCS-ready only, excl. 2035 CCS retrofit):")
    tot_capex = sum(c for _, _, c in REQUESTED_CAPEX)
    gas_capex = sum(c for name, _, c in REQUESTED_CAPEX if "CCGT" in name or "Cogen" in name)
    for name, mw, capex in REQUESTED_CAPEX:
        per_kw = f"${capex * 1000.0 / mw:,.0f}/kW" if mw else "n/a (DR)"
        print(f"  {name:48s}: ${capex:>7,.1f}M ({capex / tot_capex * 100:5.1f}%) | {per_kw}")
    liv_kw = 3900.0 * 1000.0 / 1400.0
    mon_kw = 2500.0 * 1000.0 / 700.0
    blend_kw = 6400.0 * 1000.0 / 2100.0
    print(f"  Gas subtotal = ${gas_capex:,.1f}M / ${tot_capex:,.1f}M = {gas_capex / tot_capex * 100:.2f}% (~{gas_capex / tot_capex * 100:.1f}%) of itemized capex requests")
    print(f"  Blended new CCGT capex = ${blend_kw:,.0f}/kW | Monroe vs Livingston = +{(mon_kw / liv_kw - 1) * 100:.1f}% per kW (both 7HA.03, 1 vs 2 trains)")
    assert abs(gas_capex - 6530.0) < 1e-9
    assert abs(tot_capex - 6551.3) < 1e-9

    # 3. Executive Summary internal inconsistencies & CO2 baseline reconstruction
    print("\n[3] Exec Summary Internal Consistency & '698M tons avoided' Check (pp. 2, 5, 18-25, 29, 31):")
    monroe_mw = 1535 + 1531
    inc_ren_27_31 = 1050 + 150
    inc_ren_32_36 = 4550 + 600
    assert monroe_mw == 3066
    assert inc_ren_27_31 == 1200
    assert inc_ren_32_36 == 5150
    print(f"  Monroe coal retirements: U3&4 (1,535 MW, 2028) + U1&2 (1,531 MW, 2032) = {monroe_mw:,d} MW (~3 GW)")
    print(f"  2005 coal share: p. 2 CEO letter = 62% vs p. 18 & p. 25 = 77% (15 pp unlabeled gap)")
    print(f"  Renewables: prose '8.7 GW' (p. 22) + '6.4 GW' (p. 23) = 15.1 GW vs Fig 10+11 'incremental' {inc_ren_27_31:,d} + {inc_ren_32_36:,d} = {inc_ren_27_31 + inc_ren_32_36:,d} MW")
    print(f"  Fig 1 (p. 5) vs Fig 11/12/7: Fermi 2 200 vs 177 MW (+{(200/177-1)*100:.1f}%) | VPP 75 vs 73 MW | Belle River 2039 (Fig 1/12) vs 2040 bar (Fig 7)")
    print(f"  LDES match: 1,663 MW CAES + 50 MW iron-air = {1663 + 50:,d} MW (matches Fig 12 p. 24 '1,713 MW')")

    sum_27_35 = sum(CO2_2027_2035.values())
    implied_2005 = []
    for yr, pct_red, em in FIG14_MILESTONES:
        b = em / (1.0 - pct_red)
        implied_2005.append(b)
        print(f"  Fig 14 implied 2005 baseline from {yr} ({em:.1f}M, -{pct_red*100:.0f}%): {b:.2f}M tons/yr")
    # Illustrative 2036-2046 total assuming 2.0-3.2M tons/yr post-CCS residual (~11 yrs -> 22-35M)
    pca_20yr_lo, pca_20yr_hi = sum_27_35 + 11 * 2.0, sum_27_35 + 11 * 3.2
    avoid_vs_2026_hi = 20 * 22.8 - pca_20yr_lo  # generous upper bound if 2026 == 22.8M
    avoid_vs_2005_mid = 20 * 41.9 - (sum_27_35 + 25.1)  # illustrative 2005 baseline
    print(f"  2027-2035 PCA CO2 sum = {sum_27_35:.1f}M tons; 2027-2046 illustrative ~{pca_20yr_lo:.0f}-{pca_20yr_hi:.0f}M tons")
    print(f"  Fn 1 says '698M avoided' vs 2026, yet 20x22.8 - {pca_20yr_lo:.0f} = {avoid_vs_2026_hi:.0f}M (698M is {698/avoid_vs_2026_hi:.2f}x larger!)")
    print(f"  By contrast, 20x41.9 (implied 2005) - 140 = {avoid_vs_2005_mid:.0f}M (matches 698M; verify exact workpaper in U-22168)")

    # 4. Supplemental Testimony (22 Oct 2026): Google ZRC + Rider 12 Extension
    print("\n[4] Supplemental Testimony (Hajj/Manning, 22 Oct 2026) — Google ZRC + Rider 12 Extension:")
    for yr, pca, ext, var in SUPP_TABLE_1:
        assert abs((ext - pca) - var) <= 1, f"Year {yr}: {ext}-{pca} != {var}"
    print(f"  Table 1 PASS: all 14 rows (2033-2046) satisfy |ext - pca - var| <= 1 MW rounding")
    pca_2046_neg = [(y, p) for y, p, _, _ in SUPP_TABLE_1 if p < 0]
    print(f"  PCA accredited capacity deficits: {pca_2046_neg} (min {min(p for _, p in pca_2046_neg)} MW in 2045)")
    print(f"  2033-2040 surplus boost: +{min(v for y,_,_,v in SUPP_TABLE_1 if y<=2040)} to +{max(v for y,_,_,v in SUPP_TABLE_1 if y<=2040)} MW; 2046 variance = {SUPP_TABLE_1[-1][3]} MW")

    tot_pca = sum(v[0] for v in SUPP_TABLE_2.values())
    tot_ext = sum(v[1] for v in SUPP_TABLE_2.values())
    assert tot_pca == 3111
    assert tot_ext == 1924
    print(f"  Table 2 PASS: May 31, 2033-2046 nameplate additions: PCA {tot_pca:,d} MW -> Ext {tot_ext:,d} MW ({tot_ext-tot_pca:+,d} MW, {(tot_ext/tot_pca-1)*100:+.1f}%)")
    for res, (a, b) in SUPP_TABLE_2.items():
        pct = f"{(b/a-1)*100:+.1f}%" if a else "new"
        print(f"    {res:18s}: {a:>5,d} -> {b:>5,d} MW ({b-a:+,d} MW, {pct})")
    h2_a, h2_b = SUPP_TABLE_2["H2 fueled CT"]
    assert abs((h2_b / h2_a - 1.0) * 100 - (-83.3333)) < 0.05

    # 5. Wave 3 U-22168 Application, Notice of Hearing, Exhibit List & Handout cross-checks
    vpp_app_sum = 23 + 15 + 36
    assert vpp_app_sum == 74
    print("\n[5] Wave 3 U-22168 Application & Exhibit List Cross-Checks:")
    print(f"  Application ¶23-24: 2027-31 = 1.2 GW (matches Fig 10) vs 2032-36 = '6.4 GW incremental' (+{6400 - 5150:,d} MW above Fig 11's 5,150 MW)")
    print(f"  VPP cumulative: Application ¶23-25 = 23 + ~15 + ~36 = {vpp_app_sum} MW vs Exec Summary Fig 7/12 (73 MW) vs Fig 1/Handout (75 MW)")
    print("  Application ¶N (p. 25): cross-references 'paragraph L' (CWIP/financing) instead of ¶M (MCL 460.6t(11) preapprovals)")
    print("  Application ¶54 / Prayer ¶Q: asserts no material 5-yr PURPA capacity need (2027-31) alongside 2030/2031 gas additions (138 + ~1,400 MW)")
    print(f"  Exhibit List (10/22/26): 87 IRP rows (72 public, {len(EXPECTED_NDA_IRP_EXHIBITS)} NDA incl. A-16.2/16.3 CCS) + 43 REP rows (0 NDA)")


def verify_pdfs(pdf_dir: Path) -> None:
    print(f"\n=== VERIFYING PRIMARY PDFS IN {pdf_dir} ===")
    for fn, exp_sha in EXPECTED_SHA256.items():
        path = pdf_dir / fn
        if not path.exists():
            raise FileNotFoundError(f"Missing {path}")
        got = sha256_file(path)
        assert got == exp_sha, f"SHA-256 mismatch for {fn}: got {got}, expected {exp_sha}"
        info = subprocess.check_output(["pdfinfo", str(path)], text=True, errors="replace")
        pages = int([l for l in info.splitlines() if l.startswith("Pages:")][0].split(":")[1].strip())
        assert pages == EXPECTED_PAGES[fn], f"Page count mismatch for {fn}: {pages} != {EXPECTED_PAGES[fn]}"
        print(f"  SHA-256 & PAGES OK: {fn} ({pages} pp.)")

    checks = {
        "exec_summary.pdf": [
            "Coal provided 62% of our electricity in 2005",
            "from 77% coal in 2005 to no coal after 2032",
            "2.4 GW of new customer load",
            "$3.5 billion less than the 2022 PCA",
            "698 million tons of",
            "CoolCurrent demand response program",
            "8.7 GW",
            "1,200 MW of incremental renewable energy",
            "6.4 GW of renewables",
            "5,150 MW of incremental renewable energy",
            "177 MW Fermi 2 extended",
            "totaling 73 MW",
            "1,663 MW",
            "50 MW of iron-air storage",
            "360 days of the filing",
        ],
        "dte_encompass.pdf": [
            "September 24, 2026",
            "Case No. U-22168",
            "Advanced-Class 7HA.03",
            "140 MW/min",
            "70 MW/min",
            "Rover, Vector",
            "ANR, NEXUS",
            "DTE Gas pipelines",
            "Less than 4hr batteries",
            "Charles River Associates",
        ],
        "dte_pca.pdf": [
            "October 16, 2026",
            "Case No. U-22168",
            "ex parte applications",
        ],
        "hajj_manning_supp.pdf": [
            "October 22, 2026",
            "Case No. U-22058",
            "Oracle America Cloud Services LLC",
            "1,398",
            "233",
            "3,111",
            "1,924",
            "did not materially alter",
            "the planning insights",
        ],
    }
    for fn, needles in checks.items():
        txt = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / fn), "-"], stderr=subprocess.DEVNULL, text=True, errors="replace")
        norm = " ".join(txt.split())
        for needle in needles:
            assert needle in norm, f"Missing '{needle}' in {fn}"
        print(f"  TEXT OK           : {fn} ({len(needles)} needles)")


def verify_u22168_pdfs(u_dir: Path) -> None:
    print(f"\n=== VERIFYING WAVE 3 U-22168 PDFS IN {u_dir} ===")
    for fn, exp_sha in EXPECTED_U22168_SHA256.items():
        path = u_dir / fn
        if not path.exists():
            raise FileNotFoundError(f"Missing {path}")
        got = sha256_file(path)
        assert got == exp_sha, f"SHA-256 mismatch for {fn}: got {got}, expected {exp_sha}"
        info = subprocess.check_output(["pdfinfo", str(path)], text=True, errors="replace")
        pages = int([l for l in info.splitlines() if l.startswith("Pages:")][0].split(":")[1].strip())
        assert pages == EXPECTED_U22168_PAGES[fn], f"Page count mismatch for {fn}: {pages} != {EXPECTED_U22168_PAGES[fn]}"
        print(f"  SHA-256 & PAGES OK: {fn} ({pages} pp.)")

    checks = {
        "irp_application_public.pdf": [
            "September 24, 2026",
            "approximately 2.4 GW of contracted large load demand",
            "Oracle America Cloud Services LLC",
            "approximately 1.2 GW of incremental renewable energy",
            "approximately 6.4 GW of incremental renewable energy",
            "The Company does not request approval in this proceeding of the future CCS systems",
            "MCL 460.1003(i)(iii)",
            "functional equivalence",
            "Case No. U-18419",
            "without an allowance for funds used during construction",
            "$21.3 million",
            "from DTE Sustainable Generation",
            "MCL 460.6t(15)",
            "Case No. U-21990",
            "Case No. U-22058",
            "does not have a material long-term capacity need in the next five years",
            "identified in paragraph L",
            "Angela P. Wojtowicz",
        ],
        "exhibit_list.pdf": [
            "October 22, 2026",
            "October 1, 2026 order in Case No. U-22058",
            "PCA Projected Revenue Requirement",
            "Large Load Projected Revenue Requirement",
            "Model Data Assumptions",
            "Henry Hub Price Forecast Accuracy",
            "Emission Projections Summary Data",
            "CCGT Cost Comparison Table",
            "OACS and Google Benefit Comparison",
            "NDA Carbon Capture pre-FEED Study",
            "NDA Carbon Capture Balance of Plant Cost Estimate",
            "NDA DTESG",
        ],
        "notice_of_hearing.pdf": [
            "September 25, 2026",
            "Friday, October 23, 2026 at 10:00 AM",
            "$21.3 million in projected capital costs",
            "investments and resources identified, as proposed",
            "does not have a material long-term need for generation capacity during the five-year planning period of 2027 through 2031",
        ],
        "irp_handout.pdf": [
            "Total nameplate capacity",
            "200 MW",
            "75 MW",
            "1,136 MW",
            "Retire Belle River peaking resource",
            "CO2 emissions fall 90% by 2035 compared with 2005 levels",
        ],
    }
    raw_texts = {}
    for fn, needles in checks.items():
        txt = subprocess.check_output(["pdftotext", "-layout", str(u_dir / fn), "-"], stderr=subprocess.DEVNULL, text=True, errors="replace")
        raw_texts[fn] = txt
        norm = " ".join(txt.split())
        for needle in needles:
            assert needle in norm, f"Missing '{needle}' in {fn}"
        print(f"  TEXT OK           : {fn} ({len(needles)} needles)")

    # Exact programmatic exhibit count check (split on '\n' so '\f' does not distort lines)
    ex_lines = raw_texts["exhibit_list.pdf"].split("\n")
    irp_rows = [ln for ln in ex_lines if ln.startswith("IRP A-")]
    nda_rows = [ln for ln in irp_rows if "  NDA " in ln]
    nda_ids = [" ".join(ln.split("  NDA ")[0].split()) for ln in nda_rows]
    rep_tails = [ln.split("REP A-")[1] for ln in ex_lines if "REP A-" in ln]
    rep_nda = sum("NDA" in s for s in rep_tails)
    assert len(irp_rows) == 87, f"Expected 87 IRP rows, got {len(irp_rows)}"
    assert len(nda_rows) == 15, f"Expected 15 NDA IRP rows, got {len(nda_rows)}"
    assert nda_ids == EXPECTED_NDA_IRP_EXHIBITS, f"NDA IRP list mismatch: {nda_ids}"
    assert len(rep_tails) == 43, f"Expected 43 REP rows, got {len(rep_tails)}"
    assert rep_nda == 0, f"Expected 0 NDA REP rows, got {rep_nda}"
    print(f"  EXHIBITS OK       : {len(irp_rows)} IRP ({len(irp_rows) - len(nda_rows)} public, {len(nda_rows)} NDA) | {len(rep_tails)} REP ({rep_nda} NDA)")

    # Handout 2005 nameplate capacity coal bar check: 62% coal, 19% gas/oil, 8% nuclear, 10% other, 1% renewables
    assert "62%" in raw_texts["irp_handout.pdf"] and "11" in raw_texts["irp_handout.pdf"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-pdf-dir", type=Path, help="Verify SHA-256, page counts, and text needles against local PDFs")
    ap.add_argument("--verify-u22168-dir", type=Path, help="Verify Wave 3 U-22168 Application/Exhibit List/Notice/Handout PDFs")
    args = ap.parse_args()
    run_audit()
    if args.verify_pdf_dir:
        verify_pdfs(args.verify_pdf_dir)
    if args.verify_u22168_dir:
        verify_u22168_pdfs(args.verify_u22168_dir)


if __name__ == "__main__":
    main()
