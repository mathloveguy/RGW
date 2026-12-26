#!/usr/bin/env python3
"""Arithmetic and a permit test for FEEDSTOCK.md.

  python3 -I feedstock.py                         # tonnes of CO2e from the panels' own quantities
  python3 -I feedstock.py permits <dir> [ids]     # which pollutants each saved permit names (CSV on stdout)

<dir> holds one folder per permit, as saved by
`python3 -I ../industrial-n2o/permit_reports.py fetch <dataid> <dir>/<label>`.
[ids] is an optional text file of "label dataid" lines, used only to print the record address.

Every quantity below is copied from a document named beside it. The warming values (100 years)
are those of Regulation (EU) 2024/590, Annex I, which takes them from the IPCC's sixth report.
"""
import csv, os, re, sys

WORLD_2025 = 58.4e9          # t CO2e, the figure used across this repository for 2025. As we understand it, it counts
                             # the climate convention's gases and leaves ozone-depleting gases out, so shares are for scale
GWP = {"HCFC-22": 1960, "CCl4": 2200, "HCFC-142b": 2300, "CFC-113": 6520,
       "CFC-115": 9600, "CFC-13": 16200, "CFC-114": 9430}
# Not in the EU annex: Scientific Assessment of Ozone Depletion 2022, Annex Table A-5 (printed pp. 448-449)
GWP_MINOR = {"CFC-112a": 3550, "CFC-113a": 3930, "CFC-114a": 7410}

# 2026 TEAP Progress Report, vol. 1, Table 5.1 (printed p. 55): feedstock use in 2024, tonnes
FEEDSTOCK_2024 = {"HCFC-22": 990_395, "CCl4": 343_035, "HCFC-142b": 314_881, "total ODS": 1_947_949,
                  "methyl chloroform": 46_667}
# The one gas with no old equipment holding it, so that the air shows feedstock losses alone
# (2022 assessment, Box 7-2, printed p. 400). Emissions in 2024: 2026 summary, printed p. 29.
METHYL_CHLOROFORM_EMITTED_2024 = (1_600, 700)        # t, plus or minus
# 2024 TEAP Progress Report, vol. 1, Table 5-9 (printed p. 63): share of production emitted
FACTOR = {"low": 0.015, "most likely": 0.036, "high": 0.061}
# Scientific Assessment of Ozone Depletion 2026, Executive Summary (printed pp. 28-29)
CCL4_RATE = 0.043            # "about 4.3%" for processes related to feedstock uses
CCL4_ALL_SOURCES_2024 = 44_000   # t, +-14,000
MINOR_CFCS_2024 = 7_100      # t, summed CFC-13, -112a, -113a, -114a, -115
CFC115_2024, CFC13_2024 = 1_400, 430
CFC113_2024 = (4_000, 2_000)     # t, plus or minus: world emissions (printed p. 28). The technology panel
                                 # calls the gas "only used as feedstock", with nothing left in old equipment
                                 # (2024 report, printed p. 67)
# 2024 TEAP Progress Report, Table 5-11 (printed p. 65): CFC-114a emitted in 2020, used here for the 2024 split
CFC114A_2020 = 800
# HCFC-142b in the air: 19,000 +- 4,000 t in 2020 (2022 assessment, Table 1-1, printed p. 67), and a fall
# of 13% from 2020 to 2024 (2026 summary, printed p. 29)
HCFC142B_WORLD_2020, HCFC142B_FALL = 19_000, 0.13
# The one plant measured with a tracer gas: Dordrecht (Netherlands), 2022, HCFC-22 lost as a share of HCFC-22 made,
# whole site. Rust and others 2024 (Nature 633, 96), as a campaign group's table reports it; see FEEDSTOCK_EU.md
DORDRECHT_RATE = {"low": 0.0016, "central": 0.0025, "high": 0.0032}
# TEAP, September 2026, vol. 3 (printed p. 14): HCFC-22 emitted from feedstock use in 2024
HCFC22_LEAK_2024 = 35_000


def mt(x):
    return f"{x / 1e6:6.1f} Mt CO2e ({100 * x / WORLD_2025:.2f}% of world emissions)"


def arithmetic():
    print("HCFC-22 leaked from feedstock use, 2024 (panel's estimate, 35,000 t):")
    print("  ", mt(HCFC22_LEAK_2024 * GWP["HCFC-22"]))
    for k, f in FACTOR.items():
        print(f"   at the {k} factor ({100 * f:.1f}%):", mt(FEEDSTOCK_2024["HCFC-22"] * f * GWP["HCFC-22"]))
    print("Carbon tetrachloride:")
    print("   all sources, 44,000 t:       ", mt(CCL4_ALL_SOURCES_2024 * GWP["CCl4"]))
    print("   +-14,000 t is +-             ", mt(14_000 * GWP["CCl4"]))
    print("   4.3% of feedstock use:       ", mt(FEEDSTOCK_2024["CCl4"] * CCL4_RATE * GWP["CCl4"]),
          f"= {FEEDSTOCK_2024['CCl4'] * CCL4_RATE:,.0f} t")
    e, pm = METHYL_CHLOROFORM_EMITTED_2024
    made = FEEDSTOCK_2024["methyl chloroform"]
    print(f"Methyl chloroform, the tracer: {e:,} +- {pm} t emitted over {made:,} t made for feedstock = "
          f"{100 * e / made:.1f}% ({100 * (e - pm) / made:.1f}-{100 * (e + pm) / made:.1f}%)")
    print("HCFC-142b at the general 3.6% (the 2022 assessment applied 2-4% to it):")
    print("  ", mt(FEEDSTOCK_2024["HCFC-142b"] * FACTOR["most likely"] * GWP["HCFC-142b"]))
    world_142b = HCFC142B_WORLD_2020 * (1 - HCFC142B_FALL)
    at36 = FEEDSTOCK_2024["HCFC-142b"] * FACTOR["most likely"]
    print(f"   that is {at36:,.0f} t, against about {world_142b:,.0f} t of the gas in the air from all sources "
          f"({100 * at36 / world_142b:.0f}%)")
    e113, pm113 = CFC113_2024
    print(f"CFC-113, {e113:,} +- {pm113:,} t in the air:", mt(e113 * GWP["CFC-113"]),
          f"+- {pm113 * GWP['CFC-113'] / 1e6:.1f} Mt")
    rest = MINOR_CFCS_2024 - CFC115_2024 - CFC13_2024 - CFC114A_2020
    known = (CFC115_2024 * GWP["CFC-115"] + CFC13_2024 * GWP["CFC-13"]
             + CFC114A_2020 * GWP_MINOR["CFC-114a"])
    # the assessment gives no split of CFC-113a and CFC-112a, only that CFC-113a dominates the sum
    rest_lo = rest * GWP_MINOR["CFC-112a"]
    rest_hi = rest * GWP_MINOR["CFC-113a"]
    print(f"Minor CFCs, 7,100 t: CFC-115 and CFC-13 give "
          f"{(CFC115_2024 * GWP['CFC-115'] + CFC13_2024 * GWP['CFC-13']) / 1e6:.1f} Mt; CFC-114a at its 2020 level of")
    print(f"   {CFC114A_2020} t gives {CFC114A_2020 * GWP_MINOR['CFC-114a'] / 1e6:.1f} Mt; the other {rest:,} t "
          "at CFC-112a's value, or at CFC-113a's:")
    print("   ", mt(known + rest_lo), "to", mt(known + rest_hi))
    all_ods = FEEDSTOCK_2024["total ODS"] * FACTOR["most likely"]
    print(f"All feedstock ODS at 3.6%: {all_ods:,.0f} t of gas. At HCFC-22's value, as a floor for scale:")
    print("  ", mt(all_ods * GWP["HCFC-22"]))

    ccl4 = FEEDSTOCK_2024["CCl4"] * CCL4_RATE * GWP["CCl4"]
    air_lo = ccl4 + e113 * GWP["CFC-113"] + known + rest_lo
    air_hi = ccl4 + e113 * GWP["CFC-113"] + known + rest_hi
    print("\nPart seen in the air (CFC-113, five minor CFCs):")
    print("   ", mt(air_lo - ccl4), "to", mt(air_hi - ccl4))
    print("Carbon tetrachloride at the assessment's 4.3% (a factor; the air shows all sources together):")
    print("   ", mt(ccl4))
    hcfc_panel = (HCFC22_LEAK_2024 * GWP["HCFC-22"]
                  + FEEDSTOCK_2024["HCFC-142b"] * FACTOR["most likely"] * GWP["HCFC-142b"])
    print("Part that rests on the general factor (HCFC-22 and HCFC-142b):")
    print("    at the panels' 3.6%:            ", mt(hcfc_panel))
    for k, r in DORDRECHT_RATE.items():
        x = (FEEDSTOCK_2024["HCFC-22"] * GWP["HCFC-22"] + FEEDSTOCK_2024["HCFC-142b"] * GWP["HCFC-142b"]) * r
        print(f"    at Dordrecht's rate, {k} ({100 * r:.2f}%):", mt(x),
              f"; HCFC-22 alone {FEEDSTOCK_2024['HCFC-22'] * r:,.0f} t")
    d = (FEEDSTOCK_2024["HCFC-22"] * GWP["HCFC-22"] + FEEDSTOCK_2024["HCFC-142b"] * GWP["HCFC-142b"]) \
        * DORDRECHT_RATE["central"]
    print("Sum used in the note, direct warming only: air part plus carbon tetrachloride plus the HCFCs at")
    print("Dordrecht's rate, to the same with the HCFCs at 3.6%:")
    print("   ", mt(air_lo + d), "to", mt(air_hi + hcfc_panel))
    base = FEEDSTOCK_2024["HCFC-22"] * GWP["HCFC-22"] + FEEDSTOCK_2024["HCFC-142b"] * GWP["HCFC-142b"]
    print("Other cases for the two HCFCs (the sum above is two cases, not an uncertainty range):")
    for label, r in (("the panels' low value, 1.5%", 0.015), ("production plus conversion, 3.1%", 0.031),
                     ("the panels' high value, 6.1%", 0.061)):
        print(f"    at {label}: the two HCFCs {base * r / 1e6:.0f} Mt; sum {(air_lo + base * r) / 1e6:.0f} "
              f"to {(air_hi + base * r) / 1e6:.0f} Mt CO2e")

    # Rough check against Reimann et al. 2026 (Nature Communications 17:3190), who put the gap between
    # today's loss rates and 0.5% at "around 300 Tg CO2-eq." a year in 2050 (p. 5). Growth of feedstock
    # use is theirs (Table 1): HCFC-22 +4% a year to 2050; CCl4 +4% to 2034, then flat;
    # HCFC-142b +6% to 2034, then +4% to 2050. Only these three gases are carried forward here.
    growth = {"HCFC-22": 1.04 ** 26, "CCl4": 1.04 ** 10, "HCFC-142b": 1.06 ** 10 * 1.04 ** 16}
    rate = {"HCFC-22": FACTOR["most likely"], "CCl4": CCL4_RATE, "HCFC-142b": FACTOR["most likely"]}
    gap24 = sum(FEEDSTOCK_2024[g] * (rate[g] - 0.005) * GWP[g] for g in growth)
    gap50 = sum(FEEDSTOCK_2024[g] * growth[g] * (rate[g] - 0.005) * GWP[g] for g in growth)
    print("Gap between today's rates and 0.5%, three largest gases only:")
    print(f"    2024: {gap24 / 1e6:.0f} Mt CO2e;  2050 at the paper's growth rates: {gap50 / 1e6:.0f} Mt CO2e (paper: around 300)")


ODS_NAMES = {            # names as they appear in permits -> what they are
    "四氯甲烷": "carbon tetrachloride", "四氯化碳": "carbon tetrachloride",
    "三氯三氟乙烷": "CFC-113", "二氯四氟乙烷": "CFC-114", "四氯二氟乙烷": "CFC-112",
    "二氟一氯甲烷": "HCFC-22", "一氯二氟甲烷": "HCFC-22", "氯二氟甲烷": "HCFC-22",
    "二氟一氯乙烷": "HCFC-142b", "一氯二氟乙烷": "HCFC-142b", "三氟甲烷": "HFC-23",
    "一氟三氯甲烷": "CFC-11", "三氯氟甲烷": "CFC-11", "二氟二氯甲烷": "CFC-12", "二氯二氟甲烷": "CFC-12",
    "五氟一氯乙烷": "CFC-115", "一氯五氟乙烷": "CFC-115", "氯五氟乙烷": "CFC-115",
    "甲基氯仿": "methyl chloroform", "三氯乙烷": "trichloroethane",
}
HCFC22_NAMES = ("R22(", "R22（", "HCFC-22", "二氟一氯甲烷", "一氯二氟甲烷", "氯二氟甲烷")


def permits(root, idfile=None):
    ids = dict(l.split()[:2] for l in open(idfile, encoding="utf8") if l.strip()) if idfile else {}
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["company", "licence", "permit_record", "names_hcfc22", "controlled_gases_named_at_outlets",
                "fugitive_voc_entry", "ldar_named_in_fugitive_table", "hcfc22_named_in_fugitive_table",
                "site_fugitive_voc_cap_t_per_year", "hcfc22_unit_seal_caps_t_per_year"])
    for label in sorted(os.listdir(root)):
        air = os.path.join(root, label, "air.html.txt")
        if not os.path.isfile(air):
            continue
        text = open(air, encoding="utf8", errors="replace").read()
        cut = text.find("大气无组织排放许可条件")
        organised, fugitive = (text[:cut], text[cut:]) if cut > 0 else (text, "")
        named = {}
        for line in organised.split("\n"):
            c = [x.strip() for x in line.split("|")]
            if len(c) >= 4 and re.match(r"^(DA|MF)\d+", c[0]):
                for zh, en in ODS_NAMES.items():
                    if zh in c[2]:
                        limit = c[3] if re.match(r"^\d", c[3]) else "no limit value"
                        named.setdefault(f"{en} ({limit})", []).append(c[0])
        for line in text.split("\n"):                       # a site-boundary row has no outlet id
            c = [x.strip() for x in line.split("|")]
            if c and c[0] == "厂界" and len(c) > 1:
                for zh, en in ODS_NAMES.items():
                    if zh in c[1]:
                        named.setdefault(f"{en} (site boundary)", []).append("boundary")
        fug_voc = bool(re.search(r"\|\s*(挥发性有机物|非甲烷总烃|非甲烷碳氢化合物[^|]*)\s*\|", fugitive))
        ldar = bool(re.search(r"LDAR|泄漏检测", fugitive))
        # The fugitive table: HCFC-22 by any of its names in any column, the site's cap on organic
        # vapours, and caps on seal leaks at units whose name contains F22 or R22
        in_fug = "no"
        for line in fugitive.split("\n"):
            c = [x.strip() for x in line.split("|")]
            if c and c[0] == "厂界" and any(n in line for n in HCFC22_NAMES):
                in_fug = "yes, site-boundary row"
        m = re.search(r"全厂无组织排放总计[\s\S]{0,400}?VOCs\s*\|\s*([0-9.]+)", fugitive)
        site_cap = m.group(1) if m else ""
        unit_caps = []
        for line in fugitive.split("\n"):
            c = [x.strip() for x in line.split("|")]
            for i, cell in enumerate(c):
                if re.search(r"(F22|R22)装置", cell) and i + 1 < len(c) and re.fullmatch(r"\d+(\.\d+)?", c[i + 1]):
                    unit_caps.append(f"{cell}: {c[i + 1]}")
        hcfc22 = any(k.startswith("HCFC-22") for k in named)
        name, licence = label, ""
        summ = os.path.join(root, label, "summary.html.txt")
        if os.path.isfile(summ):
            s = open(summ, encoding="utf8", errors="replace").read()
            m = re.search(r"许可信息公开内容\s*(\S+)", s)
            name = m.group(1) if m else label
            m = re.search(r"\n([0-9A-Z]{18}\d{3}[A-Z])\s*\|", s)
            licence = m.group(1) if m else ""
        rec = ""
        did = ids.get(label) or (open(os.path.join(root, label, "dataid.txt")).read().strip()
                                 if os.path.isfile(os.path.join(root, label, "dataid.txt")) else "")
        if did:
            rec = "https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContent&dataid=" + did
        w.writerow([name, licence, rec, "yes" if hcfc22 else "no",
                    "; ".join(f"{k}: {', '.join(sorted(set(v)))}" for k, v in sorted(named.items())) or "none",
                    "yes" if fug_voc else "no", "yes" if ldar else "no", in_fug, site_cap,
                    "; ".join(dict.fromkeys(unit_caps))])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        arithmetic()
    elif a[0] == "permits" and len(a) in (2, 3):
        permits(a[1], a[2] if len(a) == 3 else None)
    else:
        sys.exit(__doc__)
