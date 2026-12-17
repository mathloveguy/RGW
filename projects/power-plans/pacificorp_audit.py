"""Reproducible quantitative audit of PacifiCorp's 2027 IRP Draft (Nov 30, 2026)
and 2027 IRP Draft Workpapers (uploaded Dec 15, 2026 05:43:11 GMT).

Primary sources:
- Volume I Draft (Nov 30, 2026), SHA-256:
  7cfda9da499144ed585949ff5a65459b3cad536d00e8676333077f4b444cfe20
  https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf
- Volume III Draft (Nov 30, 2026), SHA-256:
  85fc630b0d6ac66a917e5c426bc559846425f888aebdcec8ca7327120e3348de
  https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf
- 2027 IRP Draft Workpapers.zip (uploaded 15 Dec 2026; 585,999,876 bytes,
  286 XLSB files; 60 official Phase III ST Cost Summaries across 12 portfolios
  x 5 price-policy dispatches, plus Phase I P0-P4 runs; Last-Modified varies
  by CDN origin mirror on 15 Dec 2026, e.g. 00:05:48 / 05:43:11 GMT):
  https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip

Usage:
  python3 projects/power-plans/pacificorp_audit.py
  python3 projects/power-plans/pacificorp_audit.py --verify-xlsb <dir_with_st_xlsb>
      [--phase1-dir <dir_with_phase1_st_xlsb>]

Uses Python standard library only. Built-in BIFF12 (.xlsb) reader verifies every
embedded table value directly against PacifiCorp's workpapers when --verify-xlsb
is supplied.
"""

from __future__ import annotations

import argparse
import glob
import os
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile

DISCOUNT_RATE = 0.0633
YEARS = tuple(range(2027, 2047))
SCENARIOS = ("LN", "MN", "MM", "SC", "HH")
ELIGIBLE_11 = (
    "Base MN",
    "Base MM-CA",
    "Base LN",
    "No New Gas",
    "BDG Retire",
    "BDG GCV",
    "Base SC",
    "No Future Tech",
    "Base HH",
    "No KU1",
    "MN Hunter Retire",
)

# Exact 2027-2046 annual ST-model CO2 (short tons) from Emissions_Summary ('Co2')
# for Base MN and all five lower-CO2 eligible portfolios dispatched under MN.
MN_DISPATCH_ANNUAL_CO2_TONS = {
    "Base MN": (
        27719832.97, 29663329.95, 29695911.91, 25384926.30, 26296654.16,
        24033476.74, 23008417.64, 23072698.23, 22903399.59, 22968258.73,
        22766672.95, 23083155.38, 22774277.98, 21325321.24, 22280063.44,
        22506290.52, 22898098.65, 23632809.47, 23800215.64, 24666124.89,
    ),
    "Base SC": (
        26233283.41, 27837433.81, 28015701.23, 19034330.24, 17897312.04,
        16626300.45, 16097568.07, 16013806.04, 15696493.46, 14213246.47,
        13933000.80, 14105817.41, 14124924.86, 13589670.30, 13843533.30,
        13947241.85, 14357113.61, 15102758.10, 15267769.31, 15303691.06,
    ),
    "Base HH": (
        26238416.02, 27834804.55, 28009054.09, 18815491.49, 17717840.21,
        16519783.50, 16223801.08, 16092387.69, 15886287.68, 15796193.56,
        13086487.42, 13332982.53, 13423885.67, 12764919.70, 13375755.67,
        12996477.73, 13393824.51, 14146305.75, 14446356.76, 14649057.37,
    ),
    "BDG GCV": (
        28127265.71, 30032976.60, 30041869.57, 25290437.64, 24107621.09,
        22116557.87, 21317217.56, 21124943.90, 20888310.60, 20779371.12,
        20884466.77, 20667576.79, 20522241.74, 19394400.34, 20574888.53,
        20701308.38, 21126025.48, 21505842.73, 21592421.11, 22377749.32,
    ),
    "BDG Retire": (
        28123550.05, 30032040.82, 30042523.07, 25624522.78, 26699347.46,
        24390730.07, 21392539.09, 21225720.75, 20874188.66, 20776591.70,
        21005407.54, 20899451.43, 20790238.58, 19167253.85, 20449922.12,
        20607353.47, 21021186.20, 21420048.23, 21609551.05, 22324223.61,
    ),
    "MN Hunter Retire": (
        28123550.33, 30032040.69, 30040736.55, 25629390.25, 23319822.62,
        21974844.97, 21347987.07, 21245467.02, 21022637.49, 20869249.04,
        20927403.57, 21095428.45, 20977538.77, 20311886.82, 21485018.29,
        21591470.51, 21877434.76, 22374619.50, 22299721.44, 23184013.37,
    ),
}

# Full 12x5 Phase III Unadjusted ST System Cost ($ millions, NPV at 6.33% year-end).
# Base MM-CA uses official Table 9.1 / Figs 9.6-9.9 LT run 348291 (MN dispatch 348921),
# distinct from earlier draft LT run 345581 ($11.72M ENS) also present in the ZIP.
ST_MATRIX_SM = {
    "Base MN":          {"LN": 33017.9812, "MN": 35058.645006, "MM": 43125.9386, "SC": 63518.6763, "HH": 49352.1315},
    "Base MM-CA":       {"LN": 33039.1890, "MN": 35480.6504, "MM": 43124.7833, "SC": 63477.8276, "HH": 49333.2704},
    "Base LN":          {"LN": 32927.3902, "MN": 35433.0192, "MM": 43135.0717, "SC": 63917.0684, "HH": 49481.8478},
    "No New Gas":       {"LN": 33002.9889, "MN": 35553.4752, "MM": 43207.7354, "SC": 63362.6885, "HH": 49365.4968},
    "BDG Retire":       {"LN": 33402.4078, "MN": 36208.6439, "MM": 43427.5816, "SC": 63197.0008, "HH": 49506.2477},
    "BDG GCV":          {"LN": 33379.0849, "MN": 36403.9186, "MM": 43559.9291, "SC": 62887.1240, "HH": 49489.5912},
    "Base SC":          {"LN": 34781.0001, "MN": 37280.8572, "MM": 42359.3537, "SC": 58000.0508, "HH": 46776.8649},
    "No Future Tech":   {"LN": 34739.7913, "MN": 37611.5503, "MM": 45861.5463, "SC": 67054.6387, "HH": 52395.5899},
    "Base HH":          {"LN": 36016.2871, "MN": 38284.1602, "MM": 43078.6609, "SC": 58377.0952, "HH": 47409.4198},
    "No KU1":           {"LN": 35347.4865, "MN": 38224.0785, "MM": 46330.5339, "SC": 67178.8038, "HH": 52755.9132},
    "MN Hunter Retire": {"LN": 34442.5069, "MN": 37176.7147, "MM": 44579.2117, "SC": 64504.0552, "HH": 50614.6559},
    "No WA Sale":       {"LN": 36216.1415, "MN": 38860.1437, "MM": 46690.1946, "SC": 65967.8097, "HH": 52725.0741},
}

# Phase III MN-dispatch summary fields from Cost Summary + Emissions_Summary:
# (st_m, risk_sys_m, tot_m, ens_m, ens_gwh, coal_cost_m, gas_cost_m, build_cost_m,
#  coal_gwh, conv_gwh, gas_gwh, solar_gwh, wind_gwh, ee_gwh, other_gwh, co2_tons)
MN_PHASE3_DETAIL = {
    "Base MN":          (35058.645006, 36181.3169, 42482.5308,  2.4183,  6.8694, 10090.59, 6639.67,  7054.22, 352341.7, 12250.5, 180328.5, 313120.2, 257645.9, 137955.8, 177845.5, 484479936.39),
    "Base MM-CA":       (35480.6504, 36214.2207, 42468.4385,  3.0302,  7.2705, 10165.27, 6660.33,  6921.34, 355855.9, 12538.5, 180924.9, 323593.3, 248036.2, 140214.8, 168435.8, 488798674.73),
    "Base LN":          (35433.0192, 36171.1866, 42565.9517,  3.2435,  9.2204, 10287.35, 6816.07,  6912.27, 362301.5, 12272.5, 190007.4, 313103.0, 252040.9, 135610.9, 171718.7, 498003712.07),
    "No New Gas":       (35553.4752, 36306.3578, 42826.9961,  3.1345,  8.0806, 10154.61, 6741.87,  6813.62, 356665.2, 12122.8, 185503.4, 314100.8, 249566.4, 138606.9, 171520.5, 491081197.05),
    "BDG Retire":       (36208.6439, 36957.7748, 43443.9649,  9.2271, 24.3554,  9058.44, 7694.64,  7172.37, 318340.1, 15955.7, 215534.7, 320973.8, 243199.2, 139063.5, 171372.7, 458476390.53),
    "BDG GCV":          (36403.9186, 37194.7207, 43764.3072, 12.2882, 31.9960,  8840.72, 8164.01,  7314.16, 309428.4, 17452.3, 222833.0, 333376.9, 235838.6, 138987.8, 165700.7, 453173492.83),
    "Base SC":          (37280.8572, 38021.0770, 44581.2540,  3.3777,  8.0999,  7462.43, 7148.98, 10513.53, 234335.7, 19848.6, 179466.5, 322859.4, 338607.4, 142037.8, 201411.2, 341240995.83),
    "No Future Tech":   (37611.5503, 38519.8149, 45456.4475,  2.3226,  5.3976, 10378.73, 7375.78,  6916.27, 360538.7, 15438.7, 206046.5, 313805.5, 286127.1, 139009.5,  92737.9, 504685303.85),
    "Base HH":          (38284.1602, 38951.9597, 45468.6564, 14.4594, 36.7659,  7544.32, 6834.50, 11987.50, 232056.5, 16758.6, 167718.1, 353176.4, 317797.1, 140707.0, 227679.5, 334750112.99),
    "No KU1":           (38224.0785, 39069.1999, 46050.5680,  7.2430, 18.3282,  9938.03, 7454.63,  7887.35, 354449.8, 16316.5, 207521.3, 351365.3, 238873.3, 138988.0, 112302.8, 498528701.84),
    "MN Hunter Retire": (37176.7147,       None,       None,  7.0562, 18.1966,  8351.13, 7857.84,  7870.12, 312341.3, 22983.8, 206731.3, 351110.8, 237971.6, 138988.0, 154468.4, 459730261.51),
    "No WA Sale":       (38860.1437,       None,       None,  0.4843,  0.7325,  9882.56, 7294.29,  7970.61, 351005.1,  8015.4, 205798.8, 348172.6, 272054.2, 146264.8, 158632.8, 487838296.60),
}

# Published Volume I Table 9.1 integers/tenths for cross-check:
# (st_m, risk_sys_m, tot_m, co2_kt, ens_m)
VOL1_TABLE_9_1 = {
    "Base MN":          (35059, 36181, 42483, 484480,  2.4),
    "No KU1":           (38224, 39069, 46051, 498529,  7.2),
    "BDG GCV":          (36404, 37195, 43764, 453173, 12.3),
    "Base HH":          (38284, 38952, 45469, 334750, 14.5),
    "BDG Retire":       (36209, 36958, 43444, 458476,  9.2),
    "No Future Tech":   (37612, 38520, 45456, 504685,  2.3),
    "No New Gas":       (35553, 36306, 42827, 491081,  3.1),
    "Base SC":          (37281, 38021, 44581, 341241,  3.4),
    "Base LN":          (35433, 36171, 42566, 498004,  3.2),
    "Base MM-CA":       (35481, 36214, 42468, 488799,  3.0),
    "MN Hunter Retire": (37177,  None,  None, 459730,  7.1),
    "No WA Sale":       (38860,  None,  None, 487838,  0.5),
}

# Published Volume I p. 187 prose / Figure 9.5 Note 8 values: (pct_rounded, dollar_per_ton)
VOL1_P187_PROSE = {
    "Base HH": (27, 43),
    "Base SC": (26, 31),
    "BDG GCV": (5, 92),
}

# Matched Phase I (System, before Phase II/III state situs policies) ST Cost Summaries
# for deferred All Coal Retire vs Base MN across Phases P0-P4:
# (st_m, ens_m, coal_cost_m, gas_cost_m, build_cost_m, co2_tons, co2_pv_tons)
PHASE1_COALRETIRE = {
    ("P0", "MN"):            (27956.1028, 0.6111, 9852.19,  6989.56, 1485.61, 484969262.88, 275095166.26),
    ("P0", "AllCoalRetire"): (31228.7258, 0.2634, 4467.56, 12553.04, 3639.23, 327062745.91, 199451181.03),
    ("P1", "MN"):            (27686.9013, 0.7286, 9949.06,  7044.63, 1058.32, 496113621.12, 281315351.37),
    ("P1", "AllCoalRetire"): (30734.5832, 0.6309, 4514.10, 11808.67, 3692.99, 322171325.11, 197350547.59),
    ("P2", "MN"):            (27783.7994, 0.5954, 9831.92,  6924.62, 1459.23, 483154555.71, 274324311.74),
    ("P2", "AllCoalRetire"): (30595.8521, 0.0019, 4418.11, 11325.61, 4552.35, 306978793.35, 190024833.34),
    ("P3", "MN"):            (27667.3581, 0.6757, 9840.52,  6918.56, 1386.32, 486448317.10, 276340270.93),
    ("P3", "AllCoalRetire"): (30824.2423, 0.7638, 4508.80, 11847.51, 3681.52, 322547018.03, 197384256.96),
    ("P4", "MN"):            (27784.3680, 0.5915, 9854.70,  6937.02, 1348.43, 486589321.36, 276044060.57),
    ("P4", "AllCoalRetire"): (30550.0612, 0.0026, 4439.72, 11290.00, 4400.03, 308050836.41, 190599558.29),
}

# Phase I P4 Generator_by_Category deltas (AllCoalRetire minus MN):
# (d_gen_twh, d_nom_fuel_b, d_2046_mw)
PHASE1_P4_GEN_DELTA = {
    "Coal":             (-195.49, -8.219, -3364),
    "New Gas":          ( +80.92, +4.238, +1262),
    "Gas":              ( +17.86, +1.448,     0),
    "Coal-Conversions": ( +20.99, +1.637, +1208),
    "New Solar":        ( +47.26,  0.000, +1195),
    "New Geothermal":   ( +35.93,  0.000,  +374),
}


def pv_year_end(series, r=DISCOUNT_RATE):
    """Standard Excel NPV(r, c1:c20) = sum_{t=1..20} c_t / (1 + r)^t."""
    return sum(v / ((1.0 + r) ** t) for t, v in enumerate(series, start=1))


# ---------- Minimal pure-stdlib BIFF12 (.xlsb) reader for live verification ----------

def _read_varint(buf, pos):
    val = 0
    for i in range(4):
        b = buf[pos]
        pos += 1
        val |= (b & 0x7F) << (7 * i)
        if not (b & 0x80):
            break
    return val, pos


def _read_rec_id(buf, pos):
    b1 = buf[pos]
    pos += 1
    if b1 & 0x80:
        b2 = buf[pos]
        pos += 1
        return (b1 & 0x7F) | ((b2 & 0x7F) << 7), pos
    return b1, pos


def _iter_records(data):
    pos, n = 0, len(data)
    while pos < n:
        rid, pos = _read_rec_id(data, pos)
        rlen, pos = _read_varint(data, pos)
        yield rid, data[pos : pos + rlen]
        pos += rlen


def _decode_rk(rk):
    fx100 = bool(rk & 1)
    if rk & 2:
        val = float(struct.unpack("<i", struct.pack("<I", rk))[0] >> 2)
    else:
        val = struct.unpack("<d", struct.pack("<II", 0, rk & 0xFFFFFFFC))[0]
    return val / 100.0 if fx100 else val


def _read_xlwide(pl, pos):
    cch = struct.unpack_from("<I", pl, pos)[0]
    pos += 4
    return pl[pos : pos + 2 * cch].decode("utf-16le", errors="replace"), pos + 2 * cch


def parse_xlsb(path):
    with zipfile.ZipFile(path) as z:
        rels = {
            el.attrib["Id"]: el.attrib["Target"]
            for el in ET.fromstring(z.read("xl/_rels/workbook.bin.rels"))
        }
        sheets = []
        for rid, pl in _iter_records(z.read("xl/workbook.bin")):
            if rid == 0x009C:
                rel_id, pos = _read_xlwide(pl, 8)
                name, _ = _read_xlwide(pl, pos)
                tgt = rels.get(rel_id, "")
                if not tgt.startswith("xl/"):
                    tgt = "xl/" + tgt.lstrip("/")
                sheets.append((name, tgt))
        sst = []
        if "xl/sharedStrings.bin" in z.namelist():
            for rid, pl in _iter_records(z.read("xl/sharedStrings.bin")):
                if rid == 0x0013:
                    s, _ = _read_xlwide(pl, 1)
                    sst.append(s)
        out = {}
        for name, tgt in sheets:
            if tgt not in z.namelist():
                continue
            rows, cur = {}, -1
            for rid, pl in _iter_records(z.read(tgt)):
                if rid == 0x0000:
                    cur = struct.unpack_from("<I", pl, 0)[0]
                elif rid in (0x0002, 0x0004, 0x0005, 0x0006, 0x0007, 0x0008, 0x0009, 0x000A):
                    col = struct.unpack_from("<I", pl, 0)[0]
                    if rid == 0x0002:
                        val = _decode_rk(struct.unpack_from("<I", pl, 8)[0])
                    elif rid in (0x0005, 0x0009):
                        val = struct.unpack_from("<d", pl, 8)[0]
                    elif rid == 0x0007:
                        val = sst[struct.unpack_from("<I", pl, 8)[0]]
                    elif rid in (0x0006, 0x0008):
                        val, _ = _read_xlwide(pl, 8)
                    else:
                        val = bool(pl[8])
                    rows.setdefault(cur, {})[col] = val
            out[name] = rows
        return out


def verify_against_xlsb(st_dir, phase1_dir=None):
    """Verify every embedded Phase III (and optional Phase I) value against raw XLSB files."""
    patterns = {
        "Base MN":          "PhaseIII.PRM.2606MN.{S}.341163",
        "Base MM-CA":       ("PhaseIII.PRM.2606MM.MN.348921", "PhaseIII.PRM.2606MM.{S}.348291"),
        "Base LN":          "PhaseIII.PRM.2606LN.{S}.343509",
        "No New Gas":       "PhaseIII.NNG.2606MN.{S}.343413",
        "BDG Retire":       "PhaseIII-BDGRetire.PRM.2606MN.{S}.342792",
        "BDG GCV":          "PhaseIII.BDGGCV.2606MN.{S}.343417",
        "Base SC":          "PhaseIII.PRM.2606SC.{S}.342767",
        "No Future Tech":   "PhaseIII.NFT.2606MN.{S}.343414",
        "Base HH":          "PhaseIII.PRM.2606HH.{S}.342345",
        "No KU1":           "PhaseIII.NoKU1.2606MN.{S}.345582",
        "MN Hunter Retire": "PhaseIII-HTRRetire.PRM.2606MN.{S}.343510",
        "No WA Sale":       "PhaseIII.NoSale.2606MN.{S}.341843",
    }
    checked = 0
    for port, pat in patterns.items():
        for sc in SCENARIOS:
            pstr = (pat[0] if sc == "MN" else pat[1].format(S=sc)) if isinstance(pat, tuple) else pat.format(S=sc)
            hits = glob.glob(os.path.join(st_dir, f"*{pstr}*.xlsb"))
            assert len(hits) == 1, f"Expected 1 file for {port}/{sc} ({pstr}), found {hits}"
            wb = parse_xlsb(hits[0])
            cs = wb["Cost Summary"]
            disc = cs[1][2]
            assert abs(disc - DISCOUNT_RATE) < 1e-12, f"Unexpected discount rate {disc}"
            ycols = sorted(c for c, v in cs[4].items() if isinstance(v, (int, float)) and 2020 <= v <= 2060)
            items = {}
            for r in sorted(cs):
                lbl = cs[r].get(1)
                if isinstance(lbl, str) and isinstance(cs[r].get(2), (int, float)):
                    items[lbl.strip()] = (float(cs[r][2]), [float(cs[r].get(c, 0.0)) for c in ycols])
            # Verify Excel NPV(0.0633, 2027..2046) == year-end discounting on Total System Cost
            st_npv, st_ann = items["Total System Cost"]
            assert abs(pv_year_end(st_ann, disc) - st_npv) < 1e-6, f"NPV formula mismatch in {hits[0]}"
            assert abs(st_npv - ST_MATRIX_SM[port][sc]) < 1e-3, f"ST mismatch {port}/{sc}: {st_npv}"
            if sc == "MN":
                det = MN_PHASE3_DETAIL[port]
                assert abs(st_npv - det[0]) < 1e-3
                if det[1] is not None:
                    assert abs(items["Risk Adjusted System Cost"][0] - det[1]) < 1e-3
                if det[2] is not None:
                    assert abs(items["Risk Adjusted System Cost - with End Effects"][0] - det[2]) < 1e-3
                assert abs(items["Energy not Served"][0] - det[3]) < 1e-3
                ens_s = wb["ENS_DumpEnergy_Shortage"]
                ens_gwh = sum(
                    float(ens_s[r].get(2, 0.0))
                    for r in ens_s
                    if r > 0 and isinstance(ens_s[r].get(8), (int, float))
                )
                assert abs(ens_gwh - det[4]) < 1e-3, f"ENS GWh mismatch {port}: {ens_gwh} vs {det[4]}"
                assert abs(items["Coal Generator Costs"][0] - det[5]) < 0.05
                assert abs(items["Gas Generator Costs *"][0] - det[6]) < 0.05
                assert abs(items["Build Costs"][0] - det[7]) < 0.05
                for idx, gkey in (
                    (8, "Coal"), (9, "Coal-Gas Conversions"), (10, "Gas"),
                    (11, "Solar"), (12, "Wind"), (13, "DSM-EE"), (14, "Other System"),
                ):
                    assert abs(items[gkey][0] - det[idx]) < 0.15, f"GWh mismatch {port}/{gkey}"
                em = wb["Emissions_Summary"]
                co2_ann = {
                    int(em[r][5]): float(em[r].get(8, 0.0))
                    for r in em
                    if r > 0 and em[r].get(2) == "Co2" and isinstance(em[r].get(5), (int, float))
                }
                co2_list = [co2_ann[i] for i in range(1, 21)]
                assert abs(sum(co2_list) - det[15]) < 0.05
                if port in MN_DISPATCH_ANNUAL_CO2_TONS:
                    for yr_i, (a, b) in enumerate(zip(co2_list, MN_DISPATCH_ANNUAL_CO2_TONS[port])):
                        assert abs(a - b) < 0.05, f"CO2 mismatch {port} yr {yr_i}: {a} vs {b}"
            checked += 1

    if phase1_dir:
        p4_gbc = {}
        for ph in ("P0", "P1", "P2", "P3", "P4"):
            for key, pat in (("MN", f"*System.PRM.2606MN.MN*Phase {ph} *.xlsb"),
                             ("AllCoalRetire", f"*System-CoalRetire.PRM.2606MN.MN*Phase {ph} *.xlsb")):
                hits = glob.glob(os.path.join(phase1_dir, pat)) or glob.glob(os.path.join(st_dir, pat))
                assert len(hits) == 1, f"Missing Phase I {ph} {key}: {hits}"
                wb = parse_xlsb(hits[0])
                cs = wb["Cost Summary"]
                items = {
                    cs[r][1].strip(): float(cs[r][2])
                    for r in cs
                    if isinstance(cs[r].get(1), str) and isinstance(cs[r].get(2), (int, float))
                }
                em = wb["Emissions_Summary"]
                co2_ann = [
                    float(em[r].get(8, 0.0))
                    for r in sorted(em)
                    if r > 0 and em[r].get(2) == "Co2" and isinstance(em[r].get(5), (int, float))
                ]
                exp = PHASE1_COALRETIRE[(ph, key)]
                assert abs(items["Total System Cost"] - exp[0]) < 1e-3
                assert abs(items["Energy not Served"] - exp[1]) < 1e-3
                assert abs(items["Coal Generator Costs"] - exp[2]) < 0.05
                assert abs(items["Gas Generator Costs *"] - exp[3]) < 0.05
                assert abs(items["Build Costs"] - exp[4]) < 0.05
                assert abs(sum(co2_ann) - exp[5]) < 0.05
                assert abs(pv_year_end(co2_ann) - exp[6]) < 0.05
                if ph == "P4":
                    gbc = wb["Generator_by_Category"]
                    gen, fuel, cap46 = {}, {}, {}
                    for r in gbc:
                        if r == 0:
                            continue
                        cat = str(gbc[r].get(1, ""))
                        g = gbc[r].get(5, 0.0)
                        fc = gbc[r].get(9, 0.0)
                        yr = gbc[r].get(29)
                        cp = gbc[r].get(28, 0.0)
                        if isinstance(g, (int, float)):
                            gen[cat] = gen.get(cat, 0.0) + g
                        if isinstance(fc, (int, float)):
                            fuel[cat] = fuel.get(cat, 0.0) + fc
                        if yr == 2046 and isinstance(cp, (int, float)):
                            cap46[cat] = cap46.get(cat, 0.0) + cp
                    p4_gbc[key] = (gen, fuel, cap46)
                checked += 1
        for cat, (eg, ef, ec) in PHASE1_P4_GEN_DELTA.items():
            dg = (p4_gbc["AllCoalRetire"][0].get(cat, 0.0) - p4_gbc["MN"][0].get(cat, 0.0)) / 1e3
            df = (p4_gbc["AllCoalRetire"][1].get(cat, 0.0) - p4_gbc["MN"][1].get(cat, 0.0)) / 1e6
            dc = p4_gbc["AllCoalRetire"][2].get(cat, 0.0) - p4_gbc["MN"][2].get(cat, 0.0)
            assert abs(dg - eg) < 0.02, f"P4 GWh delta {cat}: {dg} vs {eg}"
            assert abs(df - ef) < 0.005, f"P4 fuel delta {cat}: {df} vs {ef}"
            assert abs(dc - ec) < 1.0, f"P4 MW delta {cat}: {dc} vs {ec}"
    print(f"[XLSB VERIFY PASS] Verified {checked} raw Dec 15, 2026 PacifiCorp XLSB workpapers (all cost/GWh/ENS/CO2/P4 fields, NPV <1e-6).")


def run_audit():
    print("=== 1. EXACT RECONCILIATION: DEC 15 WORKPAPERS vs VOL I TABLE 9.1 ===")
    for port, (t_st, t_ra, t_tot, t_co2_kt, t_ens) in VOL1_TABLE_9_1.items():
        d = MN_PHASE3_DETAIL[port]
        assert round(d[0]) == t_st, f"ST mismatch {port}: {d[0]} vs {t_st}"
        if t_ra is not None:
            assert round(d[1]) == t_ra, f"RiskAdj mismatch {port}: {d[1]} vs {t_ra}"
        if t_tot is not None:
            assert round(d[2]) == t_tot, f"Tot mismatch {port}: {d[2]} vs {t_tot}"
        assert round(d[15] / 1e3) == t_co2_kt, f"CO2 mismatch {port}: {d[15]/1e3} vs {t_co2_kt}"
        assert round(d[3], 1) == t_ens, f"ENS mismatch {port}: {d[3]} vs {t_ens}"
    print("All 12 rows x 5 columns of Vol I Table 9.1 match Dec 15 ST Cost Summaries to exact rounding.")

    print("\n=== 2. EXACT RESOLUTION OF VOL I P. 187 / NOTE 8 (YEAR-END 6.33% PV CO2) ===")
    mn_co2_raw = sum(MN_DISPATCH_ANNUAL_CO2_TONS["Base MN"])
    mn_co2_pv = pv_year_end(MN_DISPATCH_ANNUAL_CO2_TONS["Base MN"])
    mn_st = MN_PHASE3_DETAIL["Base MN"][0]
    mn_tot = MN_PHASE3_DETAIL["Base MN"][2]
    mn_risk_adj = MN_PHASE3_DETAIL["Base MN"][1] - mn_st
    mn_end_eff = mn_tot - MN_PHASE3_DETAIL["Base MN"][1]
    print(f"Base MN: 2027-46 CO2 = {mn_co2_raw/1e6:.4f} Mt raw | {mn_co2_pv/1e6:.4f} Mt PV (r=6.33% year-end)")
    print(
        f"Base MN: ST = ${mn_st:.2f}M, RiskAdj = ${mn_risk_adj:.2f}M, "
        f"EndEff = ${mn_end_eff:.2f}M, TotPVRR = ${mn_tot:.2f}M"
    )

    pv_drops = {}
    raw_drops = {}
    print(
        f"{'Portfolio':18s} | {'dST($M)':>8s} | {'dTot($M)':>8s} | {'RawCut%':>7s} | {'PVCut%':>6s} | "
        f"{'$/t_ST_PV':>9s} | {'$/t_ST_Raw':>10s} | {'$/t_Tot_PV':>10s} | {'$/t_Tot_Raw':>11s}"
    )
    for port in ("Base HH", "Base SC", "BDG GCV", "BDG Retire", "MN Hunter Retire"):
        ann = MN_DISPATCH_ANNUAL_CO2_TONS[port]
        raw_cut = mn_co2_raw - sum(ann)
        pv_cut = mn_co2_pv - pv_year_end(ann)
        raw_drops[port] = raw_cut
        pv_drops[port] = pv_cut
        det = MN_PHASE3_DETAIL[port]
        d_st = det[0] - mn_st
        d_tot = (det[2] - mn_tot) if det[2] is not None else None
        raw_pct = 100.0 * raw_cut / mn_co2_raw
        pv_pct = 100.0 * pv_cut / mn_co2_pv
        cpt_st_pv = d_st * 1e6 / pv_cut
        cpt_st_raw = d_st * 1e6 / raw_cut
        if port in VOL1_P187_PROSE:
            exp_pct, exp_cpt = VOL1_P187_PROSE[port]
            assert round(pv_pct) == exp_pct, f"{port} PV% {pv_pct} != {exp_pct}"
            assert round(cpt_st_pv) == exp_cpt, f"{port} $/t {cpt_st_pv} != {exp_cpt}"
        tot_pv_s = f"{d_tot*1e6/pv_cut:10.2f}" if d_tot is not None else f"{'n/a':>10s}"
        tot_raw_s = f"{d_tot*1e6/raw_cut:11.2f}" if d_tot is not None else f"{'n/a':>11s}"
        d_tot_s = f"{d_tot:8.2f}" if d_tot is not None else f"{'n/a':>8s}"
        print(
            f"{port:18s} | {d_st:8.2f} | {d_tot_s} | {raw_pct:6.2f}% | {pv_pct:5.2f}% | "
            f"${cpt_st_pv:8.2f} | ${cpt_st_raw:9.2f} | {tot_pv_s} | {tot_raw_s}"
        )

    sc_hh_raw = 100.0 * raw_drops["Base SC"] / raw_drops["Base HH"]
    sc_hh_pv = 100.0 * pv_drops["Base SC"] / pv_drops["Base HH"]
    assert 95.6 < sc_hh_raw < 95.7 and 96.75 < sc_hh_pv < 96.85
    sc_risk_adj = MN_PHASE3_DETAIL["Base SC"][1] - MN_PHASE3_DETAIL["Base SC"][0]
    sc_end_eff = MN_PHASE3_DETAIL["Base SC"][2] - MN_PHASE3_DETAIL["Base SC"][1]
    hh_risk_adj = MN_PHASE3_DETAIL["Base HH"][1] - MN_PHASE3_DETAIL["Base HH"][0]
    hh_end_eff = MN_PHASE3_DETAIL["Base HH"][2] - MN_PHASE3_DETAIL["Base HH"][1]
    sc_bridge = (sc_risk_adj - mn_risk_adj) + (sc_end_eff - mn_end_eff)
    hh_bridge = (hh_risk_adj - mn_risk_adj) + (hh_end_eff - mn_end_eff)
    assert abs((MN_PHASE3_DETAIL["Base SC"][0] - mn_st) + sc_bridge - (MN_PHASE3_DETAIL["Base SC"][2] - mn_tot)) < 1e-3
    assert abs((MN_PHASE3_DETAIL["Base HH"][0] - mn_st) + hh_bridge - (MN_PHASE3_DETAIL["Base HH"][2] - mn_tot)) < 1e-3
    print(f"Exact SC / HH CO2-cut share: {sc_hh_raw:.2f}% (undiscounted), {sc_hh_pv:.2f}% (PV-weighted at 6.33%)")
    print(
        f"dST -> dTot PVRR bridge (Base SC vs MN): dST ${MN_PHASE3_DETAIL['Base SC'][0]-mn_st:+.2f}M "
        f"+ dRiskAdj ${sc_risk_adj - mn_risk_adj:+.2f}M (${sc_risk_adj:.2f}M vs ${mn_risk_adj:.2f}M) "
        f"+ dEndEff ${sc_end_eff - mn_end_eff:+.2f}M (${sc_end_eff:.2f}M vs ${mn_end_eff:.2f}M) "
        f"= dTotPVRR ${MN_PHASE3_DETAIL['Base SC'][2]-mn_tot:+.2f}M (net bridge ${sc_bridge:+.2f}M)"
    )
    print(
        f"dST -> dTot PVRR bridge (Base HH vs MN): dST ${MN_PHASE3_DETAIL['Base HH'][0]-mn_st:+.2f}M "
        f"+ dRiskAdj ${hh_risk_adj - mn_risk_adj:+.2f}M (${hh_risk_adj:.2f}M vs ${mn_risk_adj:.2f}M) "
        f"+ dEndEff ${hh_end_eff - mn_end_eff:+.2f}M (${hh_end_eff:.2f}M vs ${mn_end_eff:.2f}M) "
        f"= dTotPVRR ${MN_PHASE3_DETAIL['Base HH'][2]-mn_tot:+.2f}M (net bridge ${hh_bridge:+.2f}M)"
    )

    print("\n=== 3. FULL 11-ELIGIBLE x 5-SCENARIO ST COST & REGRET MATRIX ($M NPV) ===")
    min_by_sc = {s: min(ST_MATRIX_SM[p][s] for p in ELIGIBLE_11) for s in SCENARIOS}
    scens_no_sc = ("LN", "MN", "MM", "HH")
    print(
        f"{'Portfolio':18s} | {'LN':>8s} | {'MN':>8s} | {'MM':>8s} | {'HH':>8s} | {'SC':>8s} | "
        f"{'Mean5':>8s} | {'MaxReg5':>8s} | {'Mean4*':>8s} | {'MaxReg4*':>8s}"
    )
    means5, maxreg5, means4, maxreg4 = {}, {}, {}, {}
    for p in ELIGIBLE_11:
        row = ST_MATRIX_SM[p]
        m5 = sum(row[s] for s in SCENARIOS) / 5.0
        r5 = max(row[s] - min_by_sc[s] for s in SCENARIOS)
        m4 = sum(row[s] for s in scens_no_sc) / 4.0
        r4 = max(row[s] - min_by_sc[s] for s in scens_no_sc)
        means5[p], maxreg5[p], means4[p], maxreg4[p] = m5, r5, m4, r4
        print(
            f"{p:18s} | {row['LN']:8.1f} | {row['MN']:8.1f} | {row['MM']:8.1f} | {row['HH']:8.1f} | "
            f"{row['SC']:8.1f} | {m5:8.1f} | {r5:8.1f} | {m4:8.1f} | {r4:8.1f}"
        )
    print("(*Mean4 / MaxReg4 exclude the SC price-policy scenario, evaluating only {LN, MN, MM, HH}.)")

    # Key assertions on multi-scenario dominance and regret
    assert min(means5, key=means5.get) == "Base SC", "Base SC must win 5-scenario equal-weight mean"
    assert min(maxreg5, key=maxreg5.get) == "Base SC", "Base SC must win 5-scenario minimax regret"
    assert min(maxreg4, key=maxreg4.get) == "Base SC", "Base SC must win 4-scenario minimax regret (excluding SC)"
    for sc in SCENARIOS:
        assert ST_MATRIX_SM["Base SC"][sc] < ST_MATRIX_SM["Base HH"][sc], f"SC must strictly dominate HH in {sc}"

    sc_vs_mn = {s: ST_MATRIX_SM["Base SC"][s] - ST_MATRIX_SM["Base MN"][s] for s in SCENARIOS}
    sc_vs_hh = {s: ST_MATRIX_SM["Base SC"][s] - ST_MATRIX_SM["Base HH"][s] for s in SCENARIOS}
    print("\nBase SC minus Base MN ($M):", ", ".join(f"{s}: {sc_vs_mn[s]:+.1f}" for s in SCENARIOS))
    print("Base SC minus Base HH ($M):", ", ".join(f"{s}: {sc_vs_hh[s]:+.1f}" for s in SCENARIOS))
    print(
        f"5-scenario equal-weight mean advantage of Base SC over Base MN: "
        f"${means5['Base SC'] - means5['Base MN']:+.1f}M"
    )
    print(
        f"4-scenario (excl. SC) equal-weight mean gap (Base SC - Base MN): "
        f"${means4['Base SC'] - means4['Base MN']:+.1f}M ({100*(means4['Base SC']-means4['Base MN'])/means4['Base MN']:+.2f}%)"
    )
    print(
        f"Max regret reduction (Base SC vs Base MN): "
        f"5-scen ${maxreg5['Base SC']:.1f}M vs ${maxreg5['Base MN']:.1f}M "
        f"({100*(1 - maxreg5['Base SC']/maxreg5['Base MN']):.1f}% lower); "
        f"4-scen ${maxreg4['Base SC']:.1f}M vs ${maxreg4['Base MN']:.1f}M "
        f"({100*(1 - maxreg4['Base SC']/maxreg4['Base MN']):.1f}% lower)"
    )
    # Two-state breakeven probability p for Base SC to beat Base MN vs MN ($0 CO2)
    for alt in ("MM", "HH", "SC"):
        p_be = sc_vs_mn["MN"] / (sc_vs_mn["MN"] - sc_vs_mn[alt])
        print(f"Two-state expected-cost breakeven probability p({alt} vs MN) for Base SC: {100*p_be:.1f}%")

    print("\n=== 4. 20-YEAR GENERATION & COST SHIFT: BASE SC & NO NEW GAS vs BASE MN (MN DISPATCH) ===")
    mn = MN_PHASE3_DETAIL["Base MN"]
    for p in ("Base SC", "Base HH", "No New Gas"):
        r = MN_PHASE3_DETAIL[p]
        print(
            f"{p:12s} vs MN: Coal {r[8]-mn[8]:+9.1f} GWh ({100*(r[8]-mn[8])/mn[8]:+5.1f}%, cost {r[5]-mn[5]:+8.1f}$M) | "
            f"GasConv {r[9]-mn[9]:+7.1f} GWh | Gas {r[10]-mn[10]:+7.1f} GWh (cost {r[6]-mn[6]:+7.1f}$M) | "
            f"Wind {r[12]-mn[12]:+8.1f} GWh | Solar {r[11]-mn[11]:+7.1f} GWh | Other {r[14]-mn[14]:+8.1f} GWh | "
            f"EE {r[13]-mn[13]:+6.1f} GWh | ENS {r[3]-mn[3]:+5.2f}$M ({r[4]-mn[4]:+5.2f} GWh)"
        )

    print("\n=== 5. PHASE I (SYSTEM P0-P4) AUDIT OF DEFERRED ALL COAL RETIRE vs MATCHED MN ===")
    print("Note: Phase I precedes Phase II/III state situs policies, stochastic risk, and end effects.")
    for ph in ("P0", "P1", "P2", "P3", "P4"):
        m = PHASE1_COALRETIRE[(ph, "MN")]
        c = PHASE1_COALRETIRE[(ph, "AllCoalRetire")]
        d_st = c[0] - m[0]
        d_co2_raw = m[5] - c[5]
        d_co2_pv = m[6] - c[6]
        print(
            f"  {ph}: dST=${d_st:+7.1f}M | CoalCost {c[2]-m[2]:+7.1f}$M | GasCost {c[3]-m[3]:+7.1f}$M | "
            f"ENS ${c[1]:.3f}M (vs MN ${m[1]:.3f}M) | CO2 cut {d_co2_raw/1e6:5.1f} Mt ({100*d_co2_raw/m[5]:4.1f}% raw, "
            f"{100*d_co2_pv/m[6]:4.1f}% PV) | ${d_st*1e6/d_co2_raw:5.2f}/t raw, ${d_st*1e6/d_co2_pv:5.2f}/t PV"
        )
    tot_gas_twh = (
        PHASE1_P4_GEN_DELTA["New Gas"][0]
        + PHASE1_P4_GEN_DELTA["Gas"][0]
        + PHASE1_P4_GEN_DELTA["Coal-Conversions"][0]
    )
    new_ext_share = 100.0 * (PHASE1_P4_GEN_DELTA["New Gas"][0] + PHASE1_P4_GEN_DELTA["Gas"][0]) / tot_gas_twh
    conv_share = 100.0 * PHASE1_P4_GEN_DELTA["Coal-Conversions"][0] / tot_gas_twh
    print(
        f"  P4 replacement mix (AllCoalRetire - MN): Coal {PHASE1_P4_GEN_DELTA['Coal'][0]:+.2f} TWh "
        f"({PHASE1_P4_GEN_DELTA['Coal'][2]:+,d} MW by 2046) replaced by +{tot_gas_twh:.2f} TWh total gas "
        f"[New Gas {PHASE1_P4_GEN_DELTA['New Gas'][0]:+.2f} TWh (+{PHASE1_P4_GEN_DELTA['New Gas'][2]:,d} MW, "
        f"+${PHASE1_P4_GEN_DELTA['New Gas'][1]:.3f}B nom fuel) + existing Gas {PHASE1_P4_GEN_DELTA['Gas'][0]:+.2f} TWh "
        f"= {new_ext_share:.1f}% of extra gas; Coal-Gas Conversions {PHASE1_P4_GEN_DELTA['Coal-Conversions'][0]:+.2f} TWh "
        f"(+{PHASE1_P4_GEN_DELTA['Coal-Conversions'][2]:,d} MW, +${PHASE1_P4_GEN_DELTA['Coal-Conversions'][1]:.3f}B nom fuel) "
        f"= {conv_share:.1f}%], plus New Solar {PHASE1_P4_GEN_DELTA['New Solar'][0]:+.2f} TWh and "
        f"New Geothermal {PHASE1_P4_GEN_DELTA['New Geothermal'][0]:+.2f} TWh."
    )


def main():
    ap = argparse.ArgumentParser(description="Audit PacifiCorp 2027 IRP Draft and Dec 15, 2026 ST workpapers.")
    ap.add_argument("--verify-xlsb", metavar="DIR", help="Directory containing extracted Phase III ST .xlsb files")
    ap.add_argument("--phase1-dir", metavar="DIR", help="Optional directory containing Phase I P0-P4 ST .xlsb files")
    args = ap.parse_args()
    if args.verify_xlsb:
        verify_against_xlsb(args.verify_xlsb, args.phase1_dir)
    run_audit()


if __name__ == "__main__":
    main()
