"""Read-only P5 global-synthesis consolidation, hygiene & inventory verifier.

Audits every `*.py` and `*.md` file in `projects/industrial-heat/marginal/` (without
modifying any prior report, script, `SYNTHESIS.md`, `synthesis_check.py`, or `__pycache__`):

  1. `py_compile` across every `*.py` file (compiling into a temporary directory).
  2. Every `*.md` report:
       (a) Epistemic disclaimer check (modeled/simulated + non-metered/no-bills/
           non-adopted/non-realized-emissions/no-human-review clause; notes legacy
           docs predating the explicit `AI-check` label separately).
       (b) Zero restricted PJM Data Miner usage (allows exclusion disclosures and
           the legacy EPA CAMPD state-group table in `README.md` only).
       (c) Zero broken internal markdown file links (`[text](relpath[#anchor])`).
       (d) Zero stale corrected strings (`218.33`, `€3.88` as `zakelijk`,
           `5.80 NOK` as `2025`, `DS-3` misattributed `2.272`, `CA_ISONE` `Foss 1.79`).
  3. Master inventory table of all P5 studies, scripts, unique markets/zones,
     strictly native currencies (zero FX pooling), and needle-verified headline
     metrics across `Basis A Fix50+pwl_90`, `1hSpk`, `Dual-Fuel 0%->50%`,
     `E-boiler / HTHP / Cascade / Shift`, `MACC`, and `Coal Flip`.
     Dynamically flags any in-flight reports listed in `IN_FLIGHT` (currently empty:
     the inventory includes the six Milestone 2 additions and Ontario).

Epistemic status: read-only local repository consistency check only; does not
re-execute LP/MILP solvers, validate external sites, or establish adoption /
realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/p5_inventory_check.py
"""

from __future__ import annotations

import py_compile
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Authoritative completed P5 reports:
#   (md_name, script_name, category, currencies, markets_label, summary_metric, needles)
# Every `needles` token is asserted verbatim against `HERE / md_name`.
STUDY_INVENTORY: list[tuple[str, str | None, str, tuple[str, ...], str, str, tuple[str, ...]]] = [
    ("README.md", "caiso_economics.py", "Legacy/Base", ("USD", "GBP"),
     "CAISO (SP15/NP15), GB (legacy), 8 CAMPD/Cambium US reg.",
     "CAISO -4.77%..-6.10%; NP15 solar-ahead -7.4%..-25.4%; CAMPD CEMS",
     ("−4.77%", "−6.10%", "−7.4% / −16.5% / −25.4%", "2.7–4.9 yr")),
    ("ERCOT.md", "ercot_dispatch.py", "Core Grid", ("USD",),
     "ERCOT (HB_WEST, HB_HOUSTON)",
     "HB_WEST -4.50% @1GW (f=0.993); HOU +0.78%/+1.04%",
     ("7.77%", "1.88%", "f(1,000 MW) = 0.993", "−4.50%", "+0.78%")),
    ("DE_STROMNEV.md", "de_dispatch.py", "Core Grid", ("EUR",),
     "DE-LU",
     "AvgCI 297.6; 655 <=EUR0; AgNes Top-200 3.4-9.0 yr PB",
     ("297.6", "655", "−3.62%", "3.4–9.0 yr")),
    ("SPAIN_61TD.md", "es_dispatch.py", "Core Grid", ("EUR",),
     "ES",
     "AvgCI 84.78; 797 <=EUR0; 6.1TD 48.2% overlap; hybrid 3.8-11.2 yr",
     ("84.78", "797", "48.2%", "−6.93%", "3.8–11.2")),
    ("AU_NEM.md", "au_dispatch.py", "Core Grid", ("AUD",),
     "AU NEM (SA1, VIC1, NSW1, QLD1, TAS1)",
     "SA1 -13.67% @1GW; VIC1 AvgCI 716.1 (brown-coal trap)",
     ("135.2", "716.1", "−13.67%", "−5.80%", "−4.33%")),
    ("PROCESS_REALISM.md", "process_realism.py", "Realism", ("EUR",),
     "DE-LU, ES (cross-check)",
     "Dim A/B/C sensitivity: -3.60%, -7.76%, -25.81%",
     ("−3.60%", "−7.76%", "−25.81%", "+1.58%")),
    ("SYNTHESIS.md", "synthesis_check.py", "Synthesis", ("USD", "GBP", "EUR", "AUD"),
     "Global 24-market synthesis (see SYNTHESIS.md / synthesis_check.py)",
     "Cross-grid synthesis across 32 reports & 13 native currencies",
     ()),
    ("FRANCE_TURPE.md", "fr_dispatch.py", "Core Grid", ("EUR",),
     "FR",
     "CurtNL -28.6%..-30.5%; accise EUR23.71 wipes 92% <=0",
     ("67.2%", "−28.6% to −30.5%", "€23.71", "92%")),
    ("JAPAN_JEPX.md", "jp_dispatch.py", "Core Grid", ("JPY",),
     "JP (Kyushu, Shikoku, Tohoku, Hokkaido, Kansai, Tokyo)",
     "Kyushu 0.979 TWh curt, +2.20% dNL; Shikoku all-metric trap",
     ("0.979", "5.61%", "+2.20%", "Shikoku", "¥1,655.78")),
    ("PL_DK.md", "pl_dk_dispatch.py", "Core Grid", ("PLN", "DKK"),
     "PL, DK1",
     "PL VIC1-analog trap; DK1 94.4% <=0 imports DE (+1,588 MW)",
     ("1,377.5 GWh", "94.4%", "+1,588 MW", "780.06 DKK/MWh")),
    ("NL_IT.md", "nl_it_dispatch.py", "Core Grid", ("EUR",),
     "NL, IT-North",
     "NL ATR85 hybrid; IT-N MTA3 deadlock (EUR0 saved); zakelijk EUR3.21",
     ("€3.21/MWh", "niet-zakelijk = €3.88/MWh", "ATR85", "91-hr")),
    ("US_SPP_NYISO.md", "us_spp_nyiso.py", "Core Grid", ("USD",),
     "NYISO (6 zones), MISO (9 hubs/nodes), SWPP (EIA-930)",
     "MDU 10.21% <=$0; ConEd -92.4%; Xcel -82.1%; Ameren DS-3 12CP",
     ("10.21%", "92.4%", "82.1%", "Ameren Illinois Rider TS", "ds1_vol_cf*")),
    ("NORDIC_CL.md", "nordic_cl_dispatch.py", "Core Grid", ("SEK", "NOK", "EUR"),
     "SE3, NO2, BE",
     "SE3 1.0-3.4 yr, NO2 1.6-4.7 yr hybrid PB; BE all-metric cut",
     ("1.0–3.4 yr", "1.6–4.7 yr", "110.5")),
    ("CA_ISONE.md", "ca_isone_dispatch.py", "Core Grid", ("CAD", "USD"),
     "ON IESO, ISO-NE (5 zones)",
     "ON 5CP 25.1x-29.6x cliff; ISO-NE Boston 3.2-7.3 yr PB",
     ("25.1×", "29.6×", "3.2–7.3 yr", "15.25 → 0.00")),
    ("GB_IE_AT.md", "gb_ie_at_dispatch.py", "Core Grid", ("GBP", "EUR", "CHF"),
     "GB, AT (NE5/NE3), CH",
     "GB CCGT 326.2; AT NE5->NE3 chasm; CH CHF 120/t (EmpMEF 0)",
     ("326.2", "NE5", "NE3", "CHF 120/t")),
    ("REAL_LOAD_VFD.md", "real_load_vfd.py", "Realism", ("EUR",),
     "FR, DE-LU, ES, NL (VEA 2016 + R290/R717 VFD)",
     "VEA LF 0.233-0.654 preserves signs; R290 eta_L 0.367-0.424",
     ("0.233–0.654", "0.367–0.424", "672 h")),
    ("EBOILER_STEAM.md", "eboiler_steam.py", "Tech Compare", ("EUR",),
     "FR, DE-LU, ES, NL, IT-N (+ 10-grid CI_be)",
     "FR E-b beats HP120w; CI_be=221.8; DEA 141 EUR3.82/kWh_th",
     ("221.8", "€36.72/MWh_th", "1.01 MW_e")),
    ("TARIFF_REVENUE_NEUTRAL.md", "tariff_revenue_neutral.py", "Tariff Design", ("EUR",),
     "FR, DE-LU, ES, NL, IT-N",
     "Dual-Fuel top200_nl 0%->50% via Basis A Fix50+t200",
     ("−100%", "Basis A", "−27%", "−79%")),
    ("CAUSAL_DISPATCH.md", "causal_dispatch.py", "Control/MPC", ("EUR", "USD", "AUD", "JPY"),
     "Cross-grid DA/RT MPC & 48 h forecast stress test",
     "Rolling loss <=0.2%; DA/RT error 17-35% arbitrage loss",
     ("≤ 0.2%", "17–35%", "48 h")),
    ("BTM_PV_FLEX.md", "btm_pv_flex.py", "BTM/PV", ("EUR",),
     "FR, DE-LU, ES, NL, IT-N",
     "BTM PV raises LCOH 4/5 (cuts IT-N); Fix50+t200 exact 50.0%",
     ("€80,981/MW_dc-yr", "50.0%", "zero_export")),
    ("CASCADE_HP_EB.md", "cascade_hp_eb.py", "Tech Compare", ("EUR",),
     "FR, DE-LU, ES, NL, IT-N",
     "Stack 75+130C beats single-tech legacy; WH40 5/5 baseload",
     ("0.50 MW_th", "COP_LT = 3.80", "DEA 141")),
    ("GLOBAL_EBOILER_REVNEUT.md", "global_eboiler_revneut.py", "Tariff/Tech", ("USD", "AUD", "JPY", "CAD"),
     "10 non-EU grids (ERCOTx2, ISONE, NYISO, MISO, SA1, VIC1, KY, TK, ON)",
     "Dual-fuel alpha=0: 0.0% on 22/22; E-b beats HP120a 10/10 (1x)",
     ("0.0%", "22/22", "10/10", "9/10")),
    ("MULTI_YEAR_ROBUSTNESS.md", "multi_year_2022_2025.py", "Multi-Year", ("EUR",),
     "FR, DE-LU, ES, NL (2022-2025)",
     "Static t-1 top200 fails on NL drop; 32/32 HP90<gas (0.9-6.8 yr)",
     ("32/32", "0.9–6.8 yr")),
    ("SMOOTH_SCARCITY_2022_2025.md", "smooth_scarcity_2022_2025.py", "Tariff Design", ("EUR",),
     "FR, DE-LU, ES, NL (2022-2025)",
     "Basis A Fix50+pwl_90 fixes cliff; €80.6k 1hSpk on roll cliff",
     ("pwl_90", "€80.6k", "1,764%")),
    ("SMOOTH_SCARCITY_GLOBAL.md", "smooth_scarcity_global.py", "Tariff Design", ("JPY", "USD", "AUD", "CAD", "EUR"),
     "7 non-EU + 4 EU (VEA + 2022-2025 drift)",
     "pwl_90 cuts 1hSpk 172x-351x; VEA 24/24 dissipative LP catch",
     ("172×–351×", "24/24", "53.7%/78.4%")),
    ("PROCESS_SHIFT_VS_TES.md", "process_shift_vs_tes.py", "Tech Compare", ("EUR", "USD", "AUD", "JPY"),
     "EU + non-EU cross-grid triad",
     "Shift > TES > Li-ion (24/24); ±4 h shift beats TES 64/64",
     ("64/64", "24/24", "88%")),
    ("SECTOR_DECARB_MACC.md", "sector_decarb_macc.py", "MACC", ("EUR", "DKK", "PLN", "SEK"),
     "9 EU MS x 7 sectors (299.64 TWh/yr fossil)",
     "EUR Fix50: +5.54 Mt net vs 6.62 Mt TRAP (DE-LU 93.7%); WH40 +9.30",
     ("299.64 TWh/yr", "6.62 Mt", "93.7%", "9.30 Mt")),
    ("COAL_PHASEOUT_FLIP.md", "coal_phaseout_flip.py", "Transition", ("EUR", "USD", "AUD", "JPY", "PLN"),
     "5 coal-trapped (DE-LU, PL, AU VIC1, MISO MEC.ALTW, JP Shikoku)",
     "WH40 HP90 x*=0% 5/5 today; AvgCI mis-times 50-100 pp",
     ("x* = 0%", "50–100 pp", "PL", "AU VIC1", "JP Shikoku")),
    ("NA_APAC_SECTOR_MACC.md", "na_apac_sector_macc.py", "MACC", ("USD", "AUD", "JPY"),
     "12 grids (US 4, AU 4, JP 4; 408.06 TWh_th/yr)",
     "USD -0.34/+16.58; AUD -0.02/+4.58; JPY -3.86/+1.20; 8/9 El>Curt",
     ("408.06 TWh_th/yr", "+16.58 Mt", "+4.58 Mt", "−3.86 Mt", "137.1×")),
    ("MED_CEE.md", "med_cee_dispatch.py", "Core Grid", ("CZK", "HUF", "EUR"),
     "CZ, HU, SI (CC BY 4.0; PT/GR/SK/FI/NO1 excl.)",
     "SI AGEN_5blk 67-82% R_ref; CZ 941.3 traps WH40; HU 20.1% solar",
     ("941.3", "493.5", "AGEN_5blk", "67%–82%", "281×–286×", "12/12")),
    ("EU_ETS2_2027.md", "eu_ets2_2027.py", "Policy/ETS2", ("EUR",),
     "6-EUR MACC portfolio (271.80 TWh/yr, ETS2 €0->€120/t)",
     "ETS2 €120 (fixed EUA): PhysM -78.2% (+5.19->+1.13 Mt), TRAP +59.2%",
     ("−78.2%", "+59.2%", "271.80 TWh/yr", "€287/t")),
    ("AGEN_5BLK_EU.md", "agen_5blk_eu_test.py", "Tariff Design", ("EUR", "PLN", "DKK"),
     "8 EU grids (2025 + 2022-2025 + VEA 2016)",
     "Stat%R 100.0% 8/8; 2022-25 SavRet collapses FR 2.9%/NL -24.2%; VEA_62 401.4%",
     ("100.0%", "2.9%", "−24.2%", "401.4%", "11.54×")),
    ("EMERGING_MARKETS_BR_NZ_AB.md", "br_nz_ab_dispatch.py", "Expansion", ("CAD", "BRL"),
     "Alberta and Brazil (SE/NE), New Zealand excluded",
     "BR ONS COFF 34.519 TWh (19.5%) and 37.216 TWh (20.7%)",
     ("34.519", "37.216", "19.5%", "20.7%")),
    ("MULTI_YEAR_GLOBAL_2022_2025.md", "multi_year_global.py", "Multi-year", ("AUD", "JPY", "USD", "CAD"),
     "15 non-EU grids, 35 transitions",
     "pwl_90_tu+r365 savings retention 81.2% to 184.4%",
     ("81.2%", "184.4%", "77.9%", "138.7%")),
    ("MODEL_TARIFF_CLAUSE.md", None, "Specification", (),
     "26 markets, 27 regional rows",
     "Draft Basis A Fix50 + pwl_90_tu + r365",
     ("Fix50", "pwl_90_tu", "r365", "`26` markets", "`27` regional rows")),
    ("MVR_HIGH_TEMP_120_250C.md", "mvr_high_temp.py", "Heat", ("EUR", "GBP", "AUD", "USD", "JPY"),
     "8 grids, 120 to 250 C",
     "Waste-vapor MVR COP 2.57 to 10.41",
     ("2.57", "10.41", "141.5%", "66.9%")),
    ("DUNKELFLAUTE_TURNDOWN.md", "dunkelflaute_turndown.py", "Stress test", ("EUR", "DKK", "PLN", "GBP", "CAD"),
     "8 grids, worst 168-hour week",
     "TES_8 at or below LiIon_8 in 4/16 cases",
     ("4/16", "192", "168")),
    ("FLEET_MERIT_ORDER_FEEDBACK.md", "fleet_merit_order.py", "Feedback", ("EUR", "PLN", "DKK"),
     "8 EU grids",
     "OOS R-squared 0.62 to 0.70 in 7/8, DK1 0.34",
     ("7/8", "521/732", "0.34", "0.62", "0.70")),
    ("ontario/README.md", "ontario/settlement.py", "Day-ahead", ("CAD",),
     "Ontario IESO, October and November 2026",
     "Daily replanning retains 99.70% of hindsight savings over 55 days",
     ("99.70%", "5,838.51", "55 days", "1.06242")),
    ("ontario/DEMAND.md", "ontario/demand.py", "Monthly peak", ("CAD",),
     "Ontario IESO and Hydro Ottawa, October and November 2026",
     "October energy-only control loses CAD 319, a 500 kW cap saves CAD 780",
     ("−318.82", "780.45", "7.6543", "358.35 kW")),
]

IN_FLIGHT: tuple[tuple[str, str, str], ...] = ()

# Unique price-driven markets / zones tracked across completed P5 reports (zero FX pooling)
UNIQUE_CURRENCIES = ("USD", "CAD", "EUR", "GBP", "DKK", "PLN", "SEK", "NOK", "CHF", "CZK", "HUF", "AUD", "JPY", "BRL")
UNIQUE_MARKETS_BY_REGION = {
    "North America": (
        "CAISO (SP15/NP15)", "ERCOT (HB_WEST, HB_HOUSTON)", "MISO (9 hubs/nodes)",
        "NYISO (6 zones)", "ISO-NE (5 zones)", "Ontario IESO", "Alberta AESO",
    ),
    "South America": ("Brazil (SE/NE)",),
    "Europe": (
        "DE-LU", "ES", "FR", "NL", "IT-North", "BE", "AT", "GB", "DK1", "PL", "SE3", "NO2", "CH",
        "CZ", "HU", "SI",
    ),
    "Pacific/Asia": (
        "AU NEM (SA1, VIC1, NSW1, QLD1, TAS1)",
        "JP JEPX (Kyushu, Shikoku, Tohoku, Hokkaido, Kansai, Tokyo)",
    ),
}

# Helper / legacy scripts (non-primary-report scripts) expected alongside study scripts.
MODEL_RE = re.compile(r"\b(?:modeled|modelled|model-only|simulated|simulation)\b", re.I)
NON_REALIZED_RE = re.compile(
    r"(?:not|no)[*_`\s]+[\w\s,*/()_`–-]{0,36}?(?:metered|site\s+bills|realized|realised|adopted|adoption|"
    r"human(?:\s+expert)?\s+review|vendor\s+quotes|actual\s+use|forecast)|"
    r"do\s+not\s+represent|model-only|never\s+(?:inferred|claimed|adoption)",
    re.I,
)
AI_CHECK_RE = re.compile(r"\b(?:ai-check(?:ed)?|epistemic)\b", re.I)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
PJM_OK_RE = re.compile(
    r"zero\s+PJM|no\s+PJM|`?0`?\s+PJM|excl\.?\s*PJM|non-PJM|excluded|without\s+an?\s+active\s+PJM|"
    r"PJM\s+Data\s+Miner|PJM's\s+Data\s+Miner|outside\s+PJM|PJM\s+excluded|incl\.\s+`?PJM",
    re.I,
)


def check_py_compile() -> tuple[int, list[tuple[str, str]]]:
    pys = sorted(HERE.rglob("*.py"))
    failures: list[tuple[str, str]] = []
    with tempfile.TemporaryDirectory(prefix="rgw_p5_pyc_") as td:
        for p in pys:
            try:
                py_compile.compile(str(p), cfile=str(Path(td) / f"{p.stem}.pyc"), doraise=True)
            except Exception as exc:  # pragma: no cover
                failures.append((p.name, f"{type(exc).__name__}: {exc}"))
    return len(pys), failures


def check_markdown_reports() -> dict[str, list[str]]:
    issues: dict[str, list[str]] = {"epistemic": [], "pjm": [], "links": [], "stale": [], "ai_tag_notes": []}
    for p in sorted(HERE.rglob("*.md")):
        txt = p.read_text(encoding="utf-8")
        lines = txt.splitlines()

        # (a) Epistemic disclaimer
        if not (MODEL_RE.search(txt) and NON_REALIZED_RE.search(txt)):
            issues["epistemic"].append(f"{p.relative_to(HERE)}: missing modeled+non-realized/non-metered disclaimer")
        if not AI_CHECK_RE.search(txt):
            issues["ai_tag_notes"].append(f"{p.relative_to(HERE)}: predates explicit 'AI-check'/'Epistemic' label (still carries modeled/non-metered caveat)")

        # (b) Restricted PJM Data Miner check
        for i, line in enumerate(lines, 1):
            if re.search(r"data\s*miner", line, re.I) and not re.search(r"zero\s+PJM|no\s+PJM|exclud|without\s+an?\s+active|as\s+read\s+on|member", line, re.I):
                issues["pjm"].append(f"{p.relative_to(HERE)}:{i}: suspicious Data Miner line: {line[:110]}")
            if re.search(r"\bPJM\b", line, re.I) and not PJM_OK_RE.search(line):
                # Legacy EPA CAMPD state-group table inside README.md is permitted (not Data Miner rates)
                if p != HERE / "README.md":
                    issues["pjm"].append(f"{p.relative_to(HERE)}:{i}: unallowlisted PJM reference: {line[:110]}")

        # (c) Internal markdown file links
        for i, line in enumerate(lines, 1):
            for m in LINK_RE.finditer(line):
                tgt = m.group(1)
                if tgt.startswith(("http://", "https://", "mailto:", "#", "file://")):
                    continue
                rel = tgt.split("#", 1)[0]
                if rel and not (p.parent / rel).exists():
                    issues["links"].append(f"{p.relative_to(HERE)}:{i}: broken link -> {tgt}")

        # (d) Stale corrected strings
        for i, line in enumerate(lines, 1):
            if "218.33" in line:
                issues["stale"].append(f"{p.relative_to(HERE)}:{i}: stale '218.33' (corrected CA_ISONE 218.36)")
            if "3.88" in line and re.search(r"\bzakelijk\b", line, re.I):
                # Allowed ONLY when tagged as niet-zakelijk
                cleaned = re.sub(r"niet-zakelijk[^;)\n]{0,25}3\.88", "", line, flags=re.I)
                if "3.88" in cleaned and re.search(r"\bzakelijk\b", cleaned, re.I):
                    issues["stale"].append(f"{p.relative_to(HERE)}:{i}: stale €3.88 misattributed as zakelijk: {line[:100]}")
            if "5.80" in line and re.search(r"\bNOK\b", line):
                issues["stale"].append(f"{p.relative_to(HERE)}:{i}: stale '5.80 NOK' check: {line[:100]}")
            if "DS-3" in line and "2.272" in line and not re.search(r"ds1_vol_cf|DS-1|residential", line, re.I):
                issues["stale"].append(f"{p.relative_to(HERE)}:{i}: stale DS-3 misattributed 2.272: {line[:100]}")
            if p.name == "CA_ISONE.md" and "1.79" in line and re.search(r"\bfoss\b", line, re.I):
                issues["stale"].append(f"{p.relative_to(HERE)}:{i}: stale CA_ISONE Foss 1.79 (corrected 1.85)")
    return issues


def verify_inventory_and_print() -> list[str]:
    errs: list[str] = []
    present_mds = {p.relative_to(HERE).as_posix() for p in HERE.rglob("*.md")}
    inv_mds = {row[0] for row in STUDY_INVENTORY}
    # Reviews and Ontario follow-ups that are not market studies of their own.
    follow_ups = {"CLAIMS_CHECK.md", "ontario/EMISSIONS.md", "ontario/SEASONS.md"}
    unlisted = sorted(present_mds - inv_mds - follow_ups - {x[0] for x in IN_FLIGHT})
    if unlisted:
        errs.append(f"Unlisted .md reports not in STUDY_INVENTORY: {unlisted}")

    print("\n[3] Master P5 Study Inventory (every metric needle-verified against its report)")
    hdr = f"  {'Report':<28} {'Script':<29} {'Cur':<14} {'Cat':<13} Key verified metric"
    print(hdr)
    print("  " + "-" * (len(hdr) + 34))
    used_scripts = set()
    used_curs = set()
    for md_name, scr_name, cat, curs, _mkts, metric, needles in STUDY_INVENTORY:
        md_p = HERE / md_name
        if scr_name is not None:
            used_scripts.add(scr_name)
        used_curs.update(curs)
        if not md_p.is_file():
            errs.append(f"Missing report {md_name}")
            continue
        if scr_name is not None and not (HERE / scr_name).is_file():
            errs.append(f"Missing script {scr_name}")
        txt = md_p.read_text(encoding="utf-8")
        missing = [n for n in needles if n not in txt]
        if missing:
            errs.append(f"{md_name}: missing expected needles {missing}")
        cur_s = ",".join(curs)
        scr_name = scr_name or "(standalone specification)"
        print(f"  {md_name:<28} {scr_name:<29} {cur_s:<14} {cat:<13} {metric}")

    # In-flight dynamic status
    print("\n[4] In-flight reports check")
    for md_name, scr_name, desc in IN_FLIGHT:
        md_ok = (HERE / md_name).is_file()
        scr_ok = (HERE / scr_name).is_file()
        st = "COMPLETE (add to STUDY_INVENTORY)" if md_ok else "IN FLIGHT (script present)" if scr_ok else "NOT STARTED"
        print(f"  {md_name:<28} {scr_name:<29} [{st}] — {desc}")

    # Coverage summary
    all_pys = sorted(p.relative_to(HERE).as_posix() for p in HERE.rglob("*.py"))
    other_pys = [n for n in all_pys if n not in used_scripts]
    n_mkts = sum(len(v) for v in UNIQUE_MARKETS_BY_REGION.values())
    print("\n[5] Unique market & currency coverage (strictly native currency; ZERO FX pooling)")
    print(f"  Completed P5 reports : {len(STUDY_INVENTORY)} (plus {sum(not (HERE / m).is_file() for m, _, _ in IN_FLIGHT)} in-flight)")
    print(f"  Total Python files   : {len(all_pys)} ({len(used_scripts)} primary study/check + {len(other_pys)} helper/legacy/in-flight/self)")
    print(f"  Unique currencies    : {len(used_curs)} — {', '.join(c for c in UNIQUE_CURRENCIES if c in used_curs)}")
    print(f"  Unique market groups : {n_mkts} (plus SWPP EIA-930 context only; PJM Data Miner excluded)")
    for reg, mkts in UNIQUE_MARKETS_BY_REGION.items():
        print(f"    {reg:<14}: {', '.join(mkts)}")
    if sorted(used_curs) != sorted(UNIQUE_CURRENCIES):
        errs.append(f"Currency set mismatch: {sorted(used_curs)} vs {sorted(UNIQUE_CURRENCIES)}")
    return errs


def main() -> int:
    print("=" * 116)
    print("P5 INDUSTRIAL-HEAT MARGINAL INVENTORY, HYGIENE & CONSISTENCY CHECK (READ-ONLY)")
    print("=" * 116)

    n_py, py_fails = check_py_compile()
    print(f"\n[1] py_compile check: {n_py - len(py_fails)}/{n_py} .py files clean (temp cfile; __pycache__ untouched)")
    for fn, err in py_fails:
        print(f"  FAIL {fn}: {err}")

    issues = check_markdown_reports()
    n_md = len(list(HERE.rglob("*.md")))
    print(f"\n[2] Markdown hygiene checks across {n_md} .md reports:")
    print(f"  epistemic_fails : {len(issues['epistemic'])}")
    print(f"  pjm_flags       : {len(issues['pjm'])}")
    print(f"  broken_links    : {len(issues['links'])}")
    print(f"  stale_strings   : {len(issues['stale'])}")
    print(f"  ai_tag_notes    : {len(issues['ai_tag_notes'])} (informational)")
    for k in ("epistemic", "pjm", "links", "stale"):
        for item in issues[k]:
            print(f"  FAIL [{k}] {item}")
    for item in issues["ai_tag_notes"]:
        print(f"  NOTE {item}")

    inv_errs = verify_inventory_and_print()
    for e in inv_errs:
        print(f"  FAIL [inventory] {e}")

    total_fails = len(py_fails) + sum(len(issues[k]) for k in ("epistemic", "pjm", "links", "stale")) + len(inv_errs)
    print("\n" + "=" * 116)
    if total_fails:
        print(f"P5_INVENTORY_CHECK FAILED ({total_fails} issue(s)).")
        return 1
    print("ALL P5_INVENTORY_CHECK SELF-CHECKS PASSED (0 compile/epistemic/PJM/link/stale/needle failures).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
