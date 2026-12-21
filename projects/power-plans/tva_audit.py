#!/usr/bin/env python3
"""Archived 17 December audit of preliminary and superseded TVA files.

Use tva_final.py for current evidence. Revised battery and gas data and the
unrounded metrics invalidate parts of the old comparison, including P95 ranks.
This module retains the reader, older inputs and checks for reproducibility.

Original scope: quantitative audit of the Tennessee Valley Authority (TVA) Final 2026 IRP
and its linkage to the New Build Capacity 2032 EIS (FR Doc. 2026-25259).

Primary public sources (all HTTP 200 direct downloads, verified 17 December 2026):
- TVA 2026 IRP Volume 1 (Preliminary Final, 18 June 2026, 242 pp.; Board-approved Aug 2026):
  https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-irp/prelimfinal-2026-irp-vol-1_20260618.pdf
- Official Final 2026 IRP Excel Data Tables (1-5):
  1: .../2026-irp/data-files/1---tva-final-2026-irp_load-and-commodity-forecast-tables.xlsx
  2: .../2026-irp/data-files/2---tva-final-2026-irp_resource-cost-estimates.xlsx
  3: .../2026-irp/data-files/3---tva-final-2026-irp_incremental-capacity-tables.xlsx
  4: .../2026-irp/data-files/4---tva-final-2026-irp_total-capacity-tables.xlsx
  5: .../2026-irp/data-files/5---tva-final-2026-irp_total-energy-and-co2-emissions-tables.xlsx
- TVA Notice of Intent, New Build Capacity 2032 EIS (FR Doc. 2026-25259, 91 FR 81570-81571,
  published 11 Dec 2026; scoping comments due 29 Jan 2027):
  https://www.federalregister.gov/documents/full_text/xml/2026/12/11/2026-25259.xml

Usage:
  python3 -B projects/power-plans/tva_audit.py --historical
  python3 -B projects/power-plans/tva_audit.py --verify-data /path/to/tva_downloads
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import Dict, List, Tuple

# Primary-source SHA-256 checksums (downloaded 17 Dec 2026)
EXPECTED_SHA256 = {
    "1_load_commodity.xlsx": "5bc8e835702bf4888d896f2deb3ec2e5bfc919e43f1ac6ec12f26ef9fdbcece0",
    "2_resource_costs.xlsx": "8fff775e4b89fe134fbf8787668b6c513d062158d8c3d1b48121e1d04c877224",
    "tva_cap_tables.xlsx": "91a9eea20f6494e8e89a1e8774ff83b36b2971824476466103b0e8aca78c5935",
    "4_total_capacity.xlsx": "1ccbbd8a4aa7dfc575a095794708632745332360238ea68434d7a892e1200517",
    "5_energy_co2.xlsx": "1c47a7e4196fbcc15521e42bc6285e63fc05cd0325230301d773dc1846388946",
    "tva_vol1.pdf": "20844b72944a6276cc0232411ed03bbdd1c11c385bf4addd58917c0ab9f37506",
    "fr_2026_25259.xml": "aab3885ff333ae40170b4c4b760c23fe74e6a2a036f4d8d935d7a3aa9c5630de",
}

PORTFOLIOS = ["1A", "1B", "1C", "2A", "2B", "2C", "3A", "3B", "3C"]

# Vol 1 Tables 3-2 to 3-5, Appendix I-2, Appendix J-2 (2026-2050 study period; 7% discount rate)
# Columns: pvrr_b, sac_mwh, trc_b, risk_benefit, risk_exp_b, water_gal_mwh,
#          co2_avg_mt, co2_int_lbs_mwh, op_cost_stab_pct, p95_unserved, exp_curtail
SCORECARD: Dict[str, Dict[str, float]] = {
    "1A": dict(pvrr=189.0, sac=78.0, trc=190.0, rb=2.19, re=32.8, water=294.0, co2_avg=52.0, co2_int=542.0, ocs=8.82, p95_ue=2.2e-5, curt=1.0e-9),
    "1B": dict(pvrr=200.0, sac=83.0, trc=201.0, rb=2.10, re=26.5, water=327.0, co2_avg=47.0, co2_int=489.0, ocs=7.64, p95_ue=4.9e-5, curt=8.7e-9),
    "1C": dict(pvrr=194.0, sac=80.0, trc=195.0, rb=2.18, re=29.6, water=289.0, co2_avg=49.0, co2_int=513.0, ocs=7.74, p95_ue=7.6e-5, curt=0.0),
    "2A": dict(pvrr=257.0, sac=96.0, trc=258.0, rb=2.17, re=31.1, water=331.0, co2_avg=49.0, co2_int=466.0, ocs=7.71, p95_ue=6.2e-5, curt=3.7e-4),
    "2B": dict(pvrr=262.0, sac=98.0, trc=263.0, rb=2.17, re=29.4, water=345.0, co2_avg=46.0, co2_int=445.0, ocs=7.36, p95_ue=5.5e-5, curt=4.6e-4),
    "2C": dict(pvrr=261.0, sac=98.0, trc=263.0, rb=2.11, re=28.6, water=328.0, co2_avg=46.0, co2_int=447.0, ocs=6.92, p95_ue=6.8e-5, curt=5.2e-4),
    "3A": dict(pvrr=218.0, sac=93.0, trc=218.0, rb=1.98, re=22.4, water=328.0, co2_avg=35.0, co2_int=382.0, ocs=7.94, p95_ue=3.6e-8, curt=2.1e-4),
    "3B": dict(pvrr=218.0, sac=94.0, trc=219.0, rb=1.98, re=22.4, water=330.0, co2_avg=35.0, co2_int=385.0, ocs=8.01, p95_ue=1.1e-5, curt=1.8e-4),
    "3C": dict(pvrr=219.0, sac=94.0, trc=221.0, rb=1.94, re=20.9, water=312.0, co2_avg=33.0, co2_int=370.0, ocs=7.70, p95_ue=2.0e-5, curt=4.7e-4),
}

# Incremental Capacity Summary (GW Summer Net Dependable) from Workbook 3 & Table H-1
# Keys: (cc_31, ct_31, cc_40, ct_40, nuc_40, ren_40, sto_40, cc_50, ct_50, nuc_50, ren_50, sto_50)
INC_CAP_GW: Dict[str, Dict[str, float]] = {
    "1A": dict(cc31=2.146, ct31=1.8678, cc40=8.581, ct40=5.4398, nuc40=0.02, ren40=1.6509, sto40=1.0684, cc50=12.156, ct50=5.8818, nuc50=0.02, ren50=2.1161, sto50=2.1090, ut_sol31=1.0734, ut_sol40=1.0709, ut_sol50=1.3992),
    "1B": dict(cc31=2.146, ct31=1.8678, cc40=4.291, ct40=6.2878, nuc40=3.41, ren40=1.6509, sto40=1.8010, cc50=8.581, ct50=6.5038, nuc50=3.695, ren50=1.4815, sto50=1.6090, ut_sol31=1.0734, ut_sol40=1.0709, ut_sol50=0.7609),
    "1C": dict(cc31=2.146, ct31=1.8678, cc40=6.436, ct40=4.7158, nuc40=0.02, ren40=4.2376, sto40=4.3443, cc50=10.011, ct50=5.4148, nuc50=0.02, ren50=5.1201, sto50=5.4277, ut_sol31=1.3370, ut_sol40=3.0197, ut_sol50=3.5089),
    "2A": dict(cc31=2.146, ct31=1.8678, cc40=6.436, ct40=8.0918, nuc40=4.55, ren40=3.3535, sto40=2.6971, cc50=6.436, ct50=12.5068, nuc50=7.37, ren50=5.5177, sto50=2.5200, ut_sol31=2.0599, ut_sol40=1.9971, ut_sol50=4.6990),
    "2B": dict(cc31=2.146, ct31=1.8678, cc40=6.436, ct40=7.1718, nuc40=5.375, ren40=3.3535, sto40=3.2378, cc50=6.436, ct50=10.8158, nuc50=8.48, ren50=5.3307, sto50=3.0687, ut_sol31=2.0599, ut_sol40=1.9971, ut_sol50=4.7056),
    "2C": dict(cc31=2.146, ct31=1.8678, cc40=6.436, ct40=6.6998, nuc40=3.44, ren40=4.6992, sto40=5.0547, cc50=6.436, ct50=10.0148, nuc50=6.26, ren50=5.5964, sto50=5.9271, ut_sol31=2.0423, ut_sol40=3.0139, ut_sol50=4.5384),
    "3A": dict(cc31=2.146, ct31=1.8678, cc40=5.006, ct40=3.6358, nuc40=2.30, ren40=3.0312, sto40=2.1446, cc50=5.006, ct50=6.2878, nuc50=4.265, ren50=5.1351, sto50=1.9350, ut_sol31=1.7357, ut_sol40=2.2622, ut_sol50=4.6360),
    "3B": dict(cc31=2.146, ct31=1.8678, cc40=4.291, ct40=4.0778, nuc40=3.41, ren40=3.1154, sto40=2.4544, cc50=4.291, ct50=5.6608, nuc50=4.265, ren50=5.1401, sto50=2.3190, ut_sol31=1.7357, ut_sol40=2.3502, ut_sol50=4.6449),
    "3C": dict(cc31=2.146, ct31=1.8678, cc40=4.291, ct40=2.9478, nuc40=2.30, ren40=4.5136, sto40=4.5147, cc50=4.291, ct50=3.8318, nuc50=3.155, ren50=5.3964, sto50=5.4639, ut_sol31=1.7345, ut_sol40=3.1126, ut_sol50=4.2852),
}

# Total Capacity (Workbook 4: GW SND, except Renewables & Storage in Nameplate GW)
TOT_CAP_GW: Dict[str, Dict[str, float]] = {
    "1A": dict(ren30=5.0592, ren40=4.0288, ren48=2.0381, ren50=3.2229, sto40=3.0950, sto50=3.9500, coal26=6.252, coal40=0.0, sub26=40.5369, sub40=47.4752, sub50=49.2248),
    "1B": dict(ren30=5.0592, ren40=4.0288, ren48=1.7381, ren50=2.2729, sto40=3.8070, sto50=3.4500, coal26=6.252, coal40=0.0, sub26=40.5369, sub40=47.9293, sub50=48.5035),
    "1C": dict(ren30=5.2302, ren40=9.4558, ren48=11.3701, ren50=11.9939, sto40=7.5440, sto50=10.9040, coal26=6.252, coal40=0.0, sub26=40.5369, sub40=54.4142, sub50=62.5455),
    "2A": dict(ren30=5.0592, ren40=6.7738, ren48=14.7141, ren50=18.2209, sto40=4.7940, sto50=4.4070, coal26=6.252, coal40=0.0, sub26=40.5405, sub40=56.7982, sub50=72.9827),
    "2B": dict(ren30=5.0592, ren40=6.7738, ren48=14.8141, ren50=17.3209, sto40=5.3940, sto50=5.0070, coal26=6.252, coal40=0.0, sub26=40.5405, sub40=57.6592, sub50=72.5039),
    "2C": dict(ren30=5.4542, ren40=13.5208, ren48=22.2901, ren50=25.1099, sto40=9.5770, sto50=13.4610, coal26=6.252, coal40=0.0, sub26=40.5405, sub40=66.2781, sub50=85.8773),
    "3A": dict(ren30=5.0592, ren40=6.1898, ren48=10.7861, ren50=12.2939, sto40=4.1540, sto50=3.7760, coal26=6.252, coal40=0.0, sub26=40.5362, sub40=47.2532, sub50=55.3996),
    "3B": dict(ren30=5.0592, ren40=6.3398, ren48=10.8861, ren50=12.3939, sto40=4.5040, sto50=4.1760, coal26=6.252, coal40=0.0, sub26=40.5362, sub40=48.8555, sub50=54.9878),
    "3C": dict(ren30=5.0592, ren40=11.4908, ren48=17.7291, ren50=19.5109, sto40=7.9610, sto50=11.0620, coal26=6.252, coal40=0.0, sub26=40.5362, sub40=55.2332, sub50=66.0525),
}

# Cumulative 2026-2050 Generation (TWh) & Direct CO2 Emissions (Million Short Tons, 2,000 lb/ton) from Workbook 5
SHORT_TON_TO_METRIC = 0.90718474
ENERGY_CO2: Dict[str, Dict[str, float]] = {
    "1A": dict(tot_twh=5063.4, nuc_twh=1682.7, coal_twh=338.8, gas_twh=2280.3, ren_twh=199.7, sto_twh=74.2, eedr_twh=68.7, gas50=122.9, ren50=6.34, sub50=220.0, cum_co2=1297.9036, co2_50=49.3586, avg_yr_int=541.90),
    "1B": dict(tot_twh=5063.8, nuc_twh=2082.6, coal_twh=347.3, gas_twh=1883.8, ren_twh=194.7, sto_twh=74.2, eedr_twh=62.2, gas50=95.0, ren50=4.26, sub50=219.8, cum_co2=1166.5674, co2_50=38.8259, avg_yr_int=488.68),
    "1C": dict(tot_twh=5109.6, nuc_twh=1682.7, coal_twh=341.7, gas_twh=2057.4, ren_twh=423.8, sto_twh=114.4, eedr_twh=70.6, gas50=105.6, ren50=23.89, sub50=224.2, cum_co2=1215.2454, co2_50=42.3547, avg_yr_int=512.51),
    "2A": dict(tot_twh=5727.6, nuc_twh=2383.3, coal_twh=393.4, gas_twh=1917.7, ren_twh=435.3, sto_twh=108.3, eedr_twh=70.7, gas50=70.2, ren50=39.28, sub50=264.7, cum_co2=1218.3974, co2_50=29.1256, avg_yr_int=465.56),
    "2B": dict(tot_twh=5740.4, nuc_twh=2502.6, coal_twh=391.7, gas_twh=1804.2, ren_twh=433.4, sto_twh=119.2, eedr_twh=70.4, gas50=64.9, ren50=35.92, sub50=266.0, cum_co2=1160.7276, co2_50=26.4230, avg_yr_int=445.20),
    "2C": dict(tot_twh=5817.6, nuc_twh=2284.9, coal_twh=392.6, gas_twh=1804.4, ren_twh=654.2, sto_twh=185.9, eedr_twh=76.7, gas50=67.6, ren50=51.78, sub50=274.7, cum_co2=1157.0548, co2_50=27.1987, avg_yr_int=446.97),
    "3A": dict(tot_twh=4844.7, nuc_twh=2111.6, coal_twh=214.9, gas_twh=1568.4, ren_twh=367.4, sto_twh=91.9, eedr_twh=70.5, gas50=49.4, ren50=25.83, sub50=203.8, cum_co2=868.0771, co2_50=19.6109, avg_yr_int=381.55),
    "3B": dict(tot_twh=4845.1, nuc_twh=2122.9, coal_twh=223.8, gas_twh=1543.9, ren_twh=371.1, sto_twh=92.7, eedr_twh=70.0, gas50=49.2, ren50=26.09, sub50=204.0, cum_co2=876.8888, co2_50=19.9502, avg_yr_int=385.36),
    "3C": dict(tot_twh=4911.3, nuc_twh=2022.1, coal_twh=220.0, gas_twh=1475.6, ren_twh=553.0, sto_twh=149.7, eedr_twh=70.7, gas50=45.3, ren50=39.76, sub50=211.5, cum_co2=836.6093, co2_50=17.8713, avg_yr_int=370.29),
}

# Vol 1 Tables 3-6 (through 2040) and 3-7 (through 2050 + PVRR delta in $B; baseline 1A=$189B except Supercharged vs 2A=$257B)
SENSITIVITIES = [
    dict(name="Supercharged Growth (vs 2A)", base="2A", cc40=6.4, ct40=5.3, nuc40=0.0, sol40=0.5, sto40=1.1, cc50=10.0, ct50=7.5, nuc50=0.0, sol50=0.1, sto50=1.1, pvrr_delta=56.7),
    dict(name="Low Growth", base="1A", cc40=-1.4, ct40=-0.9, nuc40=0.0, sol40=0.0, sto40=0.5, cc50=-1.4, ct50=-1.4, nuc50=0.0, sol50=-0.7, sto50=-0.8, pvrr_delta=-8.1),
    dict(name="Lower renewable & storage costs", base="1A", cc40=-2.1, ct40=1.7, nuc40=0.0, sol40=2.3, sto40=0.7, cc50=-3.6, ct50=3.4, nuc50=0.0, sol50=3.2, sto50=0.4, pvrr_delta=-1.7),
    dict(name="Lower gas resource costs", base="1A", cc40=0.7, ct40=-0.5, nuc40=0.0, sol40=0.0, sto40=0.5, cc50=1.4, ct50=-0.5, nuc50=0.0, sol50=-0.5, sto50=-0.8, pvrr_delta=-5.0),
    dict(name="Earlier coal end of life (by 2034)", base="1A", cc40=0.0, ct40=0.0, nuc40=0.0, sol40=0.0, sto40=0.0, cc50=0.0, ct50=0.0, nuc50=0.0, sol50=0.0, sto50=0.0, pvrr_delta=1.6),
    dict(name="Later coal end of life (thru 2039)", base="1A", cc40=0.0, ct40=0.0, nuc40=0.0, sol40=0.0, sto40=0.0, cc50=0.0, ct50=0.0, nuc50=0.0, sol50=0.0, sto50=0.0, pvrr_delta=-1.1),
    dict(name="Higher EE availability & deployment", base="1A", cc40=-0.7, ct40=-0.5, nuc40=0.0, sol40=0.0, sto40=0.9, cc50=0.0, ct50=-0.9, nuc50=0.0, sol50=-1.0, sto50=-0.4, pvrr_delta=9.8),
    dict(name="Higher natural gas prices (+2 sigma)", base="1A", cc40=-3.6, ct40=-0.8, nuc40=3.4, sol40=2.4, sto40=1.3, cc50=-7.2, ct50=1.7, nuc50=5.4, sol50=3.1, sto50=0.0, pvrr_delta=44.9),
    dict(name="Lower natural gas prices (-2 sigma)", base="1A", cc40=-2.1, ct40=2.4, nuc40=0.0, sol40=0.0, sto40=0.7, cc50=-1.4, ct50=2.1, nuc50=0.0, sol50=-0.9, sto50=-0.6, pvrr_delta=-23.6),
]

# Scenario load & commodity key benchmarks from Workbook 1
SCEN_BENCHMARKS = {
    "1": dict(en26=174586.0, en40=202461.0, en50=216047.0, gas26=4.1318, gas30=3.8835, gas40=5.5244, gas50=9.8271),
    "2": dict(en26=177529.0, en40=232109.0, en50=256278.0, gas26=4.1318, gas30=5.5770, gas40=8.5233, gas50=16.6621),
    "3": dict(en26=173803.0, en40=190950.0, en50=196517.0, gas26=4.1318, gas30=3.8840, gas40=6.3495, gas50=10.1783, tax32=50.60, tax40=80.90, tax50=96.1802),
}

# Resource overnight capital costs & OBBB ITC cliffs from Workbook 2 ($/kW)
RESOURCE_COSTS = dict(
    solar_pre_2026=1697.8,
    solar_net_2031=1279.1,
    solar_net_2032=1812.2,
    solar_net_2050=1696.2,
    bess4_pre_2026=2158.5,
    bess4_net_2031=1626.2,
    bess4_net_2035=1757.9,
    bess4_net_2038=2664.6,
    bess4_net_2040=2783.3,
    bess4_net_2050=3498.0,
    cc_pre_2026=2148.0,
    cc_2032=2363.1,
    cc_2040=2769.8,
    cc_2050=3481.1,
    ct_pre_2026=1161.0,
    smr_foak_pre_2026=17262.5,
    smr_noak_pre_2026=8743.0,
    apwr_pre_2026=14235.0,
)

# Table 2-2 baseline coal firm supply reductions (MW Summer NDC)
COAL_RETIRE_MW = {2028: 1114, 2032: 434, 2035: 2663, 2040: 2041}

# Workbook 3 Natural Gas detail tab anomaly (MW SND) for 1A and 1B
NG_TAB_ANOMALY = dict(
    cc_2027=1431.0,
    cc_2028=0.0,
    cc_2029=1431.0,
    cc_2040=3576.0,
    sub_2040=9374.0,
    cc_2050=6436.0,
    sub_2050=12500.0,
)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _col_to_idx(col_str: str) -> int:
    idx = 0
    for ch in col_str:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def read_xlsx_stdlib(path: str) -> Dict[str, Dict[int, Dict[int, object]]]:
    """Minimal pure-stdlib XLSX sheet reader."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        sst: List[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                sst.append("".join(t.text or "" for t in si.findall(".//m:t", ns)))
        rels = {
            el.attrib["Id"]: el.attrib["Target"]
            for el in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        }
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        out: Dict[str, Dict[int, Dict[int, object]]] = {}
        for s in wb.findall(".//m:sheet", ns):
            name = s.attrib["name"]
            rid = s.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            tgt = rels[rid]
            if not tgt.startswith("xl/"):
                tgt = "xl/" + tgt.lstrip("/")
            sroot = ET.fromstring(z.read(tgt))
            rows: Dict[int, Dict[int, object]] = {}
            for row in sroot.findall(".//m:sheetData/m:row", ns):
                ridx = int(row.attrib["r"])
                rdict: Dict[int, object] = {}
                for c in row.findall("m:c", ns):
                    m = re.match(r"([A-Z]+)(\d+)", c.attrib["r"])
                    if not m:
                        continue
                    cidx = _col_to_idx(m.group(1))
                    t = c.attrib.get("t")
                    v = c.find("m:v", ns)
                    if t == "s" and v is not None:
                        val: object = sst[int(v.text or "0")]
                    elif t == "inlineStr":
                        val = "".join(x.text or "" for x in c.findall(".//m:t", ns))
                    elif t == "str" and v is not None:
                        val = v.text or ""
                    elif t == "b" and v is not None:
                        val = bool(int(v.text or "0"))
                    elif v is not None and v.text is not None:
                        try:
                            fv = float(v.text)
                            val = int(fv) if fv.is_integer() and "." not in v.text else fv
                        except ValueError:
                            val = v.text
                    else:
                        continue
                    rdict[cidx] = val
                if rdict:
                    rows[ridx] = rdict
            out[name] = rows
        return out


def _parse_blocks(rows: Dict[int, Dict[int, object]], suffix: str) -> Dict[str, Dict[str, List[float]]]:
    out: Dict[str, Dict[str, List[float]]] = {}
    cur = None
    for r in sorted(rows):
        first = str(rows[r].get(0, "")).strip()
        if suffix in first:
            cur = first.split(",")[0].strip()
            out[cur] = {}
        elif cur and first:
            out[cur][first] = [float(rows[r].get(c, 0.0)) for c in range(1, 26)]
    return out


def run_standalone_checks() -> None:
    print("TVA Final 2026 IRP Quantitative Audit (2026-2050, 7% discount rate, short tons)")
    print("=" * 88)

    # 1. Core 9-portfolio scorecard, stochastic P95/P5 bounds, CO2 & gas summary
    print("\n1. Nine Core Portfolios: Cost, Stochastic Tail Risk (P95 = Exp + RiskExp), CO2 (M short tons) & Gas")
    print(f"{'Port':4s} {'PVRR':>6s} {'RiskEx':>7s} {'P95':>7s} {'P5':>7s} {'R/B':>5s} {'OCS%':>6s} "
          f"{'CumCO2':>9s} {'2050CO2':>8s} {'Gas40':>6s} {'Gas50':>6s} {'Ren50NP':>8s} {'Sto50NP':>8s}")
    for p in PORTFOLIOS:
        sc = SCORECARD[p]
        ic = INC_CAP_GW[p]
        tc = TOT_CAP_GW[p]
        ec = ENERGY_CO2[p]
        p95 = sc["pvrr"] + sc["re"]
        p5 = sc["pvrr"] - sc["re"] / sc["rb"]
        gas40 = ic["cc40"] + ic["ct40"]
        gas50 = ic["cc50"] + ic["ct50"]
        # Assert scorecard average CO2 & unweighted CO2 intensity match Workbook 5 rounded integers
        assert round(ec["cum_co2"] / 25.0) == int(sc["co2_avg"]), f"CO2 avg mismatch for {p}"
        assert round(ec["avg_yr_int"]) == int(sc["co2_int"]), f"CO2 int mismatch for {p}"
        print(f"{p:4s} ${sc['pvrr']:5.0f}B ${sc['re']:5.1f}B ${p95:5.1f}B ${p5:5.1f}B "
              f"{sc['rb']:5.2f} {sc['ocs']:5.2f}% {ec['cum_co2']:8.1f}st {ec['co2_50']:7.2f}st "
              f"{gas40:6.2f} {gas50:6.2f} {tc['ren50']:7.2f}G {tc['sto50']:7.2f}G")

    # Key scorecard & tail-risk checks
    p95_1a = SCORECARD["1A"]["pvrr"] + SCORECARD["1A"]["re"]
    p95_1c = SCORECARD["1C"]["pvrr"] + SCORECARD["1C"]["re"]
    p95_3a = SCORECARD["3A"]["pvrr"] + SCORECARD["3A"]["re"]
    p95_3c = SCORECARD["3C"]["pvrr"] + SCORECARD["3C"]["re"]
    co2_cut_1c = ENERGY_CO2["1A"]["cum_co2"] - ENERGY_CO2["1C"]["cum_co2"]
    co2_cut_1b = ENERGY_CO2["1A"]["cum_co2"] - ENERGY_CO2["1B"]["cum_co2"]
    co2_cut_3c = ENERGY_CO2["1A"]["cum_co2"] - ENERGY_CO2["3C"]["cum_co2"]
    co2_cut_2a = ENERGY_CO2["1A"]["cum_co2"] - ENERGY_CO2["2A"]["cum_co2"]
    assert abs((p95_1c - p95_1a) - 1.8) < 1e-9
    assert p95_3c < p95_3a and abs((p95_3c - p95_3a) - (-0.5)) < 1e-9
    assert SCORECARD["1A"]["re"] == max(SCORECARD[p]["re"] for p in PORTFOLIOS)
    assert SCORECARD["1A"]["ocs"] == max(SCORECARD[p]["ocs"] for p in PORTFOLIOS)
    assert ENERGY_CO2["1A"]["cum_co2"] == max(ENERGY_CO2[p]["cum_co2"] for p in PORTFOLIOS)
    assert ENERGY_CO2["2A"]["cum_co2"] < ENERGY_CO2["1A"]["cum_co2"]
    assert abs(co2_cut_1c - 82.6582) < 1e-3
    assert abs(co2_cut_1b - 131.3362) < 1e-3
    assert abs(co2_cut_2a - 79.5062) < 1e-3
    assert abs(co2_cut_3c - 461.2943) < 1e-3

    print("\n   Key Scorecard Checks (CO2 in M short tons; metric MtCO2 = x 0.907185):")
    print(f"   - 1A has HIGHEST Risk Exposure (${SCORECARD['1A']['re']:.1f}B), WORST Op Cost Stability ({SCORECARD['1A']['ocs']:.2f}%),")
    print(f"     and HIGHEST cumulative CO2 ({ENERGY_CO2['1A']['cum_co2']:.2f} M short tons) of ALL 9 portfolios — exceeding High Growth 2A")
    print(f"     ({ENERGY_CO2['2A']['cum_co2']:.2f} M short tons, -{co2_cut_2a:.2f} M short tons / -{co2_cut_2a*SHORT_TON_TO_METRIC:.2f} MtCO2) despite 2A serving +{(ENERGY_CO2['2A']['tot_twh']/ENERGY_CO2['1A']['tot_twh']-1)*100:.1f}% more energy.")
    print(f"   - 1C vs 1A: +${SCORECARD['1C']['pvrr']-SCORECARD['1A']['pvrr']:.0f}B (+{(SCORECARD['1C']['pvrr']/SCORECARD['1A']['pvrr']-1)*100:.2f}%) expected PVRR, -${SCORECARD['1A']['re']-SCORECARD['1C']['re']:.1f}B risk exposure ->")
    print(f"     P95 gap narrows to +${p95_1c-p95_1a:.1f}B (+{(p95_1c/p95_1a-1)*100:.2f}%); cuts {co2_cut_1c:.2f} M short tons ({co2_cut_1c*SHORT_TON_TO_METRIC:.2f} MtCO2 metric)")
    print(f"     [${5000.0/co2_cut_1c:.1f}/short ton (${5000.0/(co2_cut_1c*SHORT_TON_TO_METRIC):.1f}/metric tCO2) exp; ${1800.0/co2_cut_1c:.1f}/short ton (${1800.0/(co2_cut_1c*SHORT_TON_TO_METRIC):.1f}/metric tCO2) P95].")
    print(f"   - 1B vs 1A: +${SCORECARD['1B']['pvrr']-SCORECARD['1A']['pvrr']:.0f}B expected PVRR, -${SCORECARD['1A']['re']-SCORECARD['1B']['re']:.1f}B risk exposure; cuts {co2_cut_1b:.2f} M short tons ({co2_cut_1b*SHORT_TON_TO_METRIC:.2f} MtCO2)")
    print(f"     [${11000.0/co2_cut_1b:.1f}/short ton (${11000.0/(co2_cut_1b*SHORT_TON_TO_METRIC):.1f}/metric tCO2) exp].")
    print(f"   - 3C vs 3A: BEATS 3A on P95 tail PVRR (${p95_3c:.1f}B vs ${p95_3a:.1f}B, -${p95_3a-p95_3c:.1f}B), Risk Exposure,")
    print(f"     R/B Ratio, Op Cost Stability, Water, and CO2 ({ENERGY_CO2['3C']['cum_co2']:.2f} M short tons = -{co2_cut_3c:.2f} M short tons / -{co2_cut_3c/ENERGY_CO2['1A']['cum_co2']*100:.1f}% vs 1A).")

    # Check Appendix J.7 unweighted vs energy-weighted CO2 intensity nuance
    wt_int_1a = ENERGY_CO2["1A"]["cum_co2"] * 2000.0 / (ENERGY_CO2["1A"]["tot_twh"] - ENERGY_CO2["1A"]["eedr_twh"])
    wt_int_2a = ENERGY_CO2["2A"]["cum_co2"] * 2000.0 / (ENERGY_CO2["2A"]["tot_twh"] - ENERGY_CO2["2A"]["eedr_twh"])
    print(f"   - Appendix J.7 formula nuance: Scorecard CO2 Intensity matches simple 25-yr arithmetic mean")
    print(f"     (1A={ENERGY_CO2['1A']['avg_yr_int']:.1f}->542, 2A={ENERGY_CO2['2A']['avg_yr_int']:.1f}->466 lbs/MWh), higher than")
    print(f"     total-energy-weighted ratios (1A={wt_int_1a:.1f}, 2A={wt_int_2a:.1f} lbs/MWh excluding EEDR).")

    # 2. Todd County EIS "7 to 26 GW" claim vs Core Portfolios & Sensitivities
    gas40_all = {p: INC_CAP_GW[p]["cc40"] + INC_CAP_GW[p]["ct40"] for p in PORTFOLIOS}
    cc40_all = {p: INC_CAP_GW[p]["cc40"] for p in PORTFOLIOS}
    ct40_all = {p: INC_CAP_GW[p]["ct40"] for p in PORTFOLIOS}
    committed31 = INC_CAP_GW["1A"]["cc31"] + INC_CAP_GW["1A"]["ct31"]
    for p in PORTFOLIOS:
        assert abs((INC_CAP_GW[p]["cc31"] + INC_CAP_GW[p]["ct31"]) - committed31) < 1e-6
    supercharged = SENSITIVITIES[0]
    sc_cc40 = INC_CAP_GW["2A"]["cc40"] + supercharged["cc40"]
    sc_ct40 = INC_CAP_GW["2A"]["ct40"] + supercharged["ct40"]
    sc_gas40 = sc_cc40 + sc_ct40
    assert abs(min(gas40_all.values()) - 7.2388) < 1e-4
    assert abs(max(gas40_all.values()) - 14.5278) < 1e-4
    assert abs(sc_gas40 - 26.2278) < 1e-4

    print("\n2. FR Doc. 2026-25259 (Todd County, KY EIS, due 29 Jan 2027) '7 to 26 GW' Gas Range Audit")
    print(f"   - Core 9 portfolios 2040 total gas additions: {min(gas40_all.values()):.2f} GW (3C) to {max(gas40_all.values()):.2f} GW (2A)")
    print(f"     [Gas CC: {min(cc40_all.values()):.2f}-{max(cc40_all.values()):.2f} GW; Gas CT: {min(ct40_all.values()):.2f}-{max(ct40_all.values()):.2f} GW].")
    print(f"   - 26 GW upper bound (Table 4-1: 13 GW CC + 13 GW CT) comes ONLY from adding extreme")
    print(f"     Supercharged Growth sensitivity to 2A: {sc_cc40:.2f} GW CC + {sc_ct40:.2f} GW CT = {sc_gas40:.2f} GW (+${supercharged['pvrr_delta']:.1f}B PVRR).")
    print(f"   - All 9 portfolios share {committed31:.3f} GW already committed by 2031 (2.146 CC + 1.868 CT).")
    print(f"     Uncommitted 2032-2040 gas across core portfolios: {min(gas40_all.values())-committed31:.2f} GW (3C) to {max(gas40_all.values())-committed31:.2f} GW (2A) [1A: {gas40_all['1A']-committed31:.2f} GW].")
    print("   - Individual 1A sensitivities cutting NET TOTAL 2040 gas MORE than Todd County Alt 1 (1.55 GW):")
    print(f"     * Low Growth: -2.30 GW net (-1.4 CC, -0.9 CT; PVRR -$8.1B)")
    print(f"     * Higher Natural Gas Prices (+2s): -4.40 GW net (-3.6 CC, -0.8 CT; PVRR +$44.9B)")
    print("   - Other 1A sensitivities displacing baseload CC or partial gas:")
    print(f"     * Lower Renewable & Storage Costs: -2.10 GW baseload CC (exceeding Todd County's ~750 MW CC), offset by +1.70 GW peaking CT -> -0.40 GW net gas by 2040 (-3.6 CC / +3.4 CT = -0.20 GW net by 2050); +2.3 Solar, +0.7 Storage (2040); PVRR -$1.7B")
    print(f"     * Higher EE Availability & Deployment: -1.20 GW net (-0.7 CC, -0.5 CT by 2040; PVRR +$9.8B)")

    # 3. Gas-price asymmetry & Coal End-of-Life sensitivity
    hi_gas = next(s for s in SENSITIVITIES if "Higher natural gas" in s["name"])
    lo_gas = next(s for s in SENSITIVITIES if "Lower natural gas" in s["name"])
    gas_asym = hi_gas["pvrr_delta"] / abs(lo_gas["pvrr_delta"])
    coal_early = next(s for s in SENSITIVITIES if "Earlier coal" in s["name"])
    coal_late = next(s for s in SENSITIVITIES if "Later coal" in s["name"])
    coal_sum = sum(COAL_RETIRE_MW.values())
    assert coal_sum == 6252
    assert abs(gas_asym - 1.90254237) < 1e-4

    print("\n3. Asymmetric Gas Risk, OBBB ITC Cliff, & Coal End-of-Life Sensitivity")
    print(f"   - Symmetric +/-2 sigma gas prices vs 1A ($189B): +${hi_gas['pvrr_delta']:.1f}B (+{hi_gas['pvrr_delta']/189*100:.1f}%) vs -${abs(lo_gas['pvrr_delta']):.1f}B (-{abs(lo_gas['pvrr_delta'])/189*100:.1f}%) -> {gas_asym:.2f}:1 upside asymmetry.")
    sol_jump_pct = (RESOURCE_COSTS["solar_net_2032"] / RESOURCE_COSTS["solar_net_2031"] - 1.0) * 100.0
    ren_drop_pct = (TOT_CAP_GW["1A"]["ren50"] / TOT_CAP_GW["1A"]["ren30"] - 1.0) * 100.0
    ren_share_50 = ENERGY_CO2["1A"]["ren50"] / ENERGY_CO2["1A"]["sub50"] * 100.0
    print(f"   - OBBB 2032 Solar/Wind ITC cliff (30%->0%): effective Solar PPA capital jumps +{sol_jump_pct:.1f}% (${RESOURCE_COSTS['solar_net_2031']:.0f}->${RESOURCE_COSTS['solar_net_2032']:.0f}/kW).")
    print(f"     In 1A, incremental Utility Solar freezes at 1,073 MW (2031) -> 1,071 MW (2040), ZERO net new utility solar")
    print(f"     for 17 straight years (2032-2048); total nameplate renewables shrink {ren_drop_pct:.1f}% (5.06->3.22 GW; 2.04 GW in 2048),")
    print(f"     falling to {ren_share_50:.2f}% of 2050 energy ({ENERGY_CO2['1A']['ren50']:.2f}/{ENERGY_CO2['1A']['sub50']:.1f} TWh).")
    print(f"   - High BESS capital/FOM assumptions: 4-hr Li-ion = ${RESOURCE_COSTS['bess4_pre_2026']:.0f}/kW (${RESOURCE_COSTS['bess4_pre_2026']/4:.0f}/kWh, 2026$ pre-ITC),")
    print(f"     escalating post-2038 ITC cliff to ${RESOURCE_COSTS['bess4_net_2040']:.0f}/kW (2040) and ${RESOURCE_COSTS['bess4_net_2050']:.0f}/kW (2050) + $44.87/kW-yr FOM.")
    print(f"   - Coal End-of-Life: All 9 core portfolios retire 100% of {coal_sum:,} MW coal by 2040 (Table 2-2).")
    print(f"     Extending all coal through 2039 saves ${abs(coal_late['pvrr_delta']):.1f}B ({abs(coal_late['pvrr_delta'])/189*100:.2f}% of 1A PVRR);")
    print(f"     retiring all coal early by 2034 adds +${coal_early['pvrr_delta']:.1f}B (+{coal_early['pvrr_delta']/189*100:.2f}%), full spread ${coal_early['pvrr_delta']-coal_late['pvrr_delta']:.1f}B (1.43%).")
    print("     No sensitivity models operating Cumberland/Kingston coal beyond 2039 despite Feb 2026 Board authorization.")

    # 4. Published Data-Integrity Anomalies
    diff_1a_40 = NG_TAB_ANOMALY["sub_2040"] - (INC_CAP_GW["1A"]["cc40"] + INC_CAP_GW["1A"]["ct40"]) * 1000.0
    diff_1a_50 = NG_TAB_ANOMALY["sub_2050"] - (INC_CAP_GW["1A"]["cc50"] + INC_CAP_GW["1A"]["ct50"]) * 1000.0
    diff_1b_40 = NG_TAB_ANOMALY["sub_2040"] - (INC_CAP_GW["1B"]["cc40"] + INC_CAP_GW["1B"]["ct40"]) * 1000.0
    diff_1b_50 = NG_TAB_ANOMALY["sub_2050"] - (INC_CAP_GW["1B"]["cc50"] + INC_CAP_GW["1B"]["ct50"]) * 1000.0
    assert abs(diff_1a_40 - (-4646.8)) < 0.2
    assert abs(diff_1a_50 - (-5537.8)) < 0.2
    assert abs(diff_1b_40 - (-1204.8)) < 0.2
    assert abs(diff_1b_50 - (-2584.8)) < 0.2

    print("\n4. Published Data-Integrity Anomalies in TVA Final 2026 IRP Files")
    print(f"   - Anomaly A (Workbook 3 'Natural Gas' detail tab vs 'Incremental Capacity Summary'):")
    print(f"     1A and 1B are verbatim duplicates across all 5 rows x 25 years (125 cells), understating")
    print(f"     1A gas by {diff_1a_40:+.1f} MW (-33.1%) in 2040 and {diff_1a_50:+.1f} MW (-30.7%) in 2050 (1B by {diff_1b_40:+.1f} / {diff_1b_50:+.1f} MW),")
    print(f"     and dipping Gas CC 1,431 MW (2027) -> 0 MW (2028) -> 1,431 MW (2029), while 1C-3C reconcile to 0.0 MW.")
    print(f"   - Anomaly B (Vol 1 Table H-2 vs Workbook 4 Total Capacity):")
    print(f"     Vol 1 Table H-2 labels every block 'SND GW' (summer net dependable GW) yet prints 2026 1A subtotal")
    print(f"     44.3 GW (Coal 6.6, Gas CC 9.3, Gas CT 8.7) vs Workbook 4's 40.54 GW (Coal 6.252 matching Table 2-2,")
    print(f"     Gas CC 8.495, Gas CT 7.093) — +3.76 to +3.88 GW higher across thermal/hydro, matching winter NDC.")

    print("\nAll standalone assertions passed.")


def verify_against_primary_data(data_dir: str) -> None:
    print(f"\nVerifying against primary downloads in: {data_dir}")
    print("-" * 88)

    # 1. Verify SHA-256 checksums for all present expected files (require all 5 XLSXs + Vol 1 PDF)
    required = [
        "1_load_commodity.xlsx",
        "2_resource_costs.xlsx",
        "tva_cap_tables.xlsx",
        "4_total_capacity.xlsx",
        "5_energy_co2.xlsx",
        "tva_vol1.pdf",
    ]
    for fname in required:
        fpath = os.path.join(data_dir, fname)
        if not os.path.isfile(fpath):
            raise FileNotFoundError(f"Missing required primary file: {fpath}")
        got = sha256_file(fpath)
        exp = EXPECTED_SHA256[fname]
        assert got == exp, f"SHA-256 mismatch for {fname}: got {got}, expected {exp}"
        print(f"  [SHA-256 OK] {fname}")

    fr_path = os.path.join(data_dir, "fr_2026_25259.xml")
    if os.path.isfile(fr_path):
        assert sha256_file(fr_path) == EXPECTED_SHA256["fr_2026_25259.xml"]
        xml_text = open(fr_path, encoding="utf-8").read()
        for needle in ["January 29, 2027", "EISX-455-00-000-1793716376", "7 to 26 gigawatts", "1,550 megawatt", "750 MW", "320 MW", "50 miles", "Todd County, Kentucky"]:
            assert needle in xml_text, f"Missing '{needle}' in fr_2026_25259.xml"
        print("  [FR XML OK]  fr_2026_25259.xml verified (dates, MW, pipeline, 7-26 GW claim)")

    # 2. Verify Workbook 1: Load & Commodity
    wb1 = read_xlsx_stdlib(os.path.join(data_dir, "1_load_commodity.xlsx"))
    for sc, sname in [("1", "Forecast Tables Scenario 1"), ("2", "Forecast Tables Scenario 2"), ("3", "Forecast Tables Scenario 3")]:
        rows = wb1[sname]
        def _get(prefix: str) -> List[float]:
            for r in rows:
                if str(rows[r].get(0, "")).strip().startswith(prefix):
                    return [float(rows[r][c]) for c in range(1, 26)]
            raise KeyError(prefix)
        en = _get("Energy Demand")
        ng = _get("Natural Gas Price")
        bm = SCEN_BENCHMARKS[sc]
        assert abs(en[0] - bm["en26"]) < 1.0 and abs(en[14] - bm["en40"]) < 1.0 and abs(en[24] - bm["en50"]) < 1.0
        assert abs(ng[0] - bm["gas26"]) < 1e-3 and abs(ng[4] - bm["gas30"]) < 1e-3
        assert abs(ng[14] - bm["gas40"]) < 1e-3 and abs(ng[24] - bm["gas50"]) < 1e-3
        if sc == "3":
            tax = _get("CO2 Emissions Tax")
            assert tax[5] == 0.0 and abs(tax[6] - bm["tax32"]) < 1e-2 and abs(tax[14] - bm["tax40"]) < 1e-2 and abs(tax[24] - bm["tax50"]) < 1e-2
    print("  [XLSX 1 OK]  Load & commodity forecasts verified across Scenarios 1-3")

    # 3. Verify Workbook 2: Resource Costs & ITC cliffs
    wb2 = read_xlsx_stdlib(os.path.join(data_dir, "2_resource_costs.xlsx"))
    rc = wb2["Resource Cost Estimates"]
    assert abs(float(rc[14][13]) - RESOURCE_COSTS["solar_pre_2026"]) < 0.2
    assert float(rc[20][33]) == 0.3 and float(rc[21][33]) == 0.0  # Solar ITC 30% in 2031 -> 0% in 2032
    assert float(rc[24][36]) == 0.3 and abs(float(rc[25][36]) - 0.225) < 1e-6 and float(rc[27][36]) == 0.0  # BESS ITC cliff
    assert float(rc[30][21]) == 0.3 and float(rc[33][21]) == 0.0  # Nuclear ITC cliff
    assert abs(float(rc[20][53]) - RESOURCE_COSTS["solar_net_2031"]) < 0.2
    assert abs(float(rc[21][53]) - RESOURCE_COSTS["solar_net_2032"]) < 0.2
    assert abs(float(rc[39][53]) - RESOURCE_COSTS["solar_net_2050"]) < 0.2
    assert abs(float(rc[14][16]) - RESOURCE_COSTS["bess4_pre_2026"]) < 0.2
    assert abs(float(rc[20][56]) - RESOURCE_COSTS["bess4_net_2031"]) < 0.2
    assert abs(float(rc[24][56]) - RESOURCE_COSTS["bess4_net_2035"]) < 0.2
    assert abs(float(rc[27][56]) - RESOURCE_COSTS["bess4_net_2038"]) < 0.2
    assert abs(float(rc[29][56]) - RESOURCE_COSTS["bess4_net_2040"]) < 0.2
    assert abs(float(rc[39][56]) - RESOURCE_COSTS["bess4_net_2050"]) < 0.2
    assert abs(float(rc[14][11]) - RESOURCE_COSTS["cc_pre_2026"]) < 0.2
    assert abs(float(rc[21][51]) - RESOURCE_COSTS["cc_2032"]) < 0.2
    assert abs(float(rc[29][51]) - RESOURCE_COSTS["cc_2040"]) < 0.2
    assert abs(float(rc[39][51]) - RESOURCE_COSTS["cc_2050"]) < 0.2
    assert abs(float(rc[14][1]) - RESOURCE_COSTS["smr_foak_pre_2026"]) < 0.5
    assert abs(float(rc[14][2]) - RESOURCE_COSTS["smr_noak_pre_2026"]) < 0.5
    assert abs(float(rc[14][3]) - RESOURCE_COSTS["apwr_pre_2026"]) < 0.5
    print("  [XLSX 2 OK]  Resource capital costs & OBBB ITC cliffs verified")

    # 4. Verify Workbook 3: Incremental Capacity + Natural Gas detail-tab anomaly
    wb3 = read_xlsx_stdlib(os.path.join(data_dir, "tva_cap_tables.xlsx"))
    inc_sum = _parse_blocks(wb3["Incremental Capacity Summary"], ", SND GW")
    inc_ren = _parse_blocks(wb3["Hydro and Renewables"], ", SND MW")
    inc_ng = _parse_blocks(wb3["Natural Gas"], ", SND MW")
    inc_sto = _parse_blocks(wb3["Storage"], ", SND MW")
    inc_nuc = _parse_blocks(wb3["Nuclear"], ", SND MW")
    inc_dsm = _parse_blocks(wb3["Demand-side"], ", SND MW")

    for p in PORTFOLIOS:
        ic = INC_CAP_GW[p]
        assert abs(inc_sum[p]["Gas CC"][5] - ic["cc31"]) < 1e-4
        assert abs(inc_sum[p]["CT"][5] - ic["ct31"]) < 1e-4
        assert abs(inc_sum[p]["Gas CC"][14] - ic["cc40"]) < 1e-4
        assert abs(inc_sum[p]["CT"][14] - ic["ct40"]) < 1e-4
        assert abs(inc_sum[p]["Nuclear"][14] - ic["nuc40"]) < 1e-4
        assert abs(inc_sum[p]["Renewables"][14] - ic["ren40"]) < 1e-4
        assert abs(inc_sum[p]["Storage"][14] - ic["sto40"]) < 1e-4
        assert abs(inc_sum[p]["Gas CC"][24] - ic["cc50"]) < 1e-4
        assert abs(inc_sum[p]["CT"][24] - ic["ct50"]) < 1e-4
        assert abs(inc_sum[p]["Nuclear"][24] - ic["nuc50"]) < 1e-4
        assert abs(inc_sum[p]["Renewables"][24] - ic["ren50"]) < 1e-4
        assert abs(inc_sum[p]["Storage"][24] - ic["sto50"]) < 1e-4
        assert abs(inc_ren[p]["Utility Solar"][5] / 1000.0 - ic["ut_sol31"]) < 1e-3
        assert abs(inc_ren[p]["Utility Solar"][14] / 1000.0 - ic["ut_sol40"]) < 1e-3
        assert abs(inc_ren[p]["Utility Solar"][24] / 1000.0 - ic["ut_sol50"]) < 1e-3
        # Check wind == 0 across all years for 7/9 portfolios (only 2A=190 MW & 2C=38 MW in 2050)
        if p not in ("2A", "2C"):
            assert max(inc_ren[p]["Wind"]) == 0.0
        # Verify other 4 detail sheets reconcile across all 25 years
        for y in range(25):
            assert abs((inc_ren[p]["Utility Solar"][y] + inc_ren[p]["Distributed Solar"][y] + inc_ren[p]["Wind"][y]) / 1000.0 - inc_sum[p]["Renewables"][y]) < 1e-3
            assert abs(inc_sto[p]["Total"][y] / 1000.0 - inc_sum[p]["Storage"][y]) < 1e-3
            assert abs(inc_nuc[p]["Total"][y] / 1000.0 - inc_sum[p]["Nuclear"][y]) <= 0.0051
            assert abs(inc_dsm[p]["Total"][y] / 1000.0 - (inc_sum[p]["EE"][y] + inc_sum[p]["DR"][y])) < 1e-3
        # Verify Natural Gas tab reconciles to 0.0 MW for 1C-3C
        if p not in ("1A", "1B"):
            for y in range(25):
                s_mw = (inc_sum[p]["Gas CC"][y] + inc_sum[p]["CT"][y]) * 1000.0
                assert abs(inc_ng[p]["Subtotal"][y] - s_mw) < 0.2, f"NG mismatch {p} y={y}"

    # Verify Anomaly A: 1A == 1B across all 125 cells on Natural Gas tab + exact values
    assert all(inc_ng["1A"][k] == inc_ng["1B"][k] for k in inc_ng["1A"])
    assert inc_ng["1A"]["Gas CC"][1] == NG_TAB_ANOMALY["cc_2027"]
    assert inc_ng["1A"]["Gas CC"][2] == NG_TAB_ANOMALY["cc_2028"]
    assert inc_ng["1A"]["Gas CC"][3] == NG_TAB_ANOMALY["cc_2029"]
    assert inc_ng["1A"]["Gas CC"][14] == NG_TAB_ANOMALY["cc_2040"]
    assert inc_ng["1A"]["Subtotal"][14] == NG_TAB_ANOMALY["sub_2040"]
    assert inc_ng["1A"]["Subtotal"][24] == NG_TAB_ANOMALY["sub_2050"]
    # Verify 1A zero net utility solar growth 2031-2048
    assert max(inc_ren["1A"]["Utility Solar"][6:23]) <= inc_ren["1A"]["Utility Solar"][5] + 0.1
    print("  [XLSX 3 OK]  Incremental capacity & Natural Gas tab Anomaly A verified across all 9 portfolios")

    # 5. Verify Workbook 4: Total Capacity
    wb4 = read_xlsx_stdlib(os.path.join(data_dir, "4_total_capacity.xlsx"))
    tot_all: Dict[str, Dict[str, List[float]]] = {}
    for sc in ("1", "2", "3"):
        tot_all.update(_parse_blocks(wb4[f"Capacity Table Scenario {sc}"], ", SND GW"))
    for p in PORTFOLIOS:
        tc = TOT_CAP_GW[p]
        assert abs(tot_all[p]["Renewables"][4] - tc["ren30"]) < 1e-3
        assert abs(tot_all[p]["Renewables"][14] - tc["ren40"]) < 1e-3
        assert abs(tot_all[p]["Renewables"][22] - tc["ren48"]) < 1e-3
        assert abs(tot_all[p]["Renewables"][24] - tc["ren50"]) < 1e-3
        assert abs(tot_all[p]["Storage"][14] - tc["sto40"]) < 1e-3
        assert abs(tot_all[p]["Storage"][24] - tc["sto50"]) < 1e-3
        assert abs(tot_all[p]["Coal"][0] - tc["coal26"]) < 1e-4
        assert max(tot_all[p]["Coal"][14:]) == 0.0
        assert abs(tot_all[p]["Subtotal"][0] - tc["sub26"]) < 1e-3
        assert abs(tot_all[p]["Subtotal"][14] - tc["sub40"]) < 1e-3
        assert abs(tot_all[p]["Subtotal"][24] - tc["sub50"]) < 1e-3
    print("  [XLSX 4 OK]  Total capacity (Summer NDC + Nameplate renewables/storage) verified")

    # 6. Verify Workbook 5: Energy & CO2
    wb5 = read_xlsx_stdlib(os.path.join(data_dir, "5_energy_co2.xlsx"))
    eng_all: Dict[str, Dict[str, List[float]]] = {}
    for sc in ("1", "2", "3"):
        eng_all.update(_parse_blocks(wb5[f"Energy Tables Scenario {sc}"], ", TWh"))
    co2_rows = wb5["CO2 Direct Emissions"]
    int_rows = wb5["CO2 Intensity"]
    co2_map = {str(co2_rows[r][0]).strip(): [float(co2_rows[r][c]) for c in range(1, 26)] for r in range(5, 14)}
    int_map = {str(int_rows[r][0]).strip(): [float(int_rows[r][c]) for c in range(1, 26)] for r in range(5, 14)}
    for p in PORTFOLIOS:
        ec = ENERGY_CO2[p]
        e = eng_all[p]
        assert abs(sum(e["Subtotal"]) - ec["tot_twh"]) < 0.2
        assert abs(sum(e["Nuclear"]) - ec["nuc_twh"]) < 0.2
        assert abs(sum(e["Coal"]) - ec["coal_twh"]) < 0.2
        assert abs(sum(e["Gas"]) - ec["gas_twh"]) < 0.2
        assert abs(sum(e["Renewables"]) - ec["ren_twh"]) < 0.2
        assert abs(sum(e["Storage"]) - ec["sto_twh"]) < 0.2
        assert abs(sum(e["EEDR"]) - ec["eedr_twh"]) < 0.2
        assert abs(e["Gas"][24] - ec["gas50"]) < 0.1
        assert abs(e["Renewables"][24] - ec["ren50"]) < 0.05
        assert abs(e["Subtotal"][24] - ec["sub50"]) < 0.1
        assert abs(sum(co2_map[p]) - ec["cum_co2"]) < 1e-3
        assert abs(co2_map[p][24] - ec["co2_50"]) < 1e-3
        assert abs(sum(int_map[p]) / 25.0 - ec["avg_yr_int"]) < 0.02
    print("  [XLSX 5 OK]  25-year energy mix, direct CO2, and CO2 intensity verified across all 9 portfolios")

    # 7. Verify Vol 1 PDF text (Scorecards, Sensitivities, Table 2-2, Table 4-1, Table H-2 Anomaly B)
    if shutil.which("pdftotext"):
        pdf_path = os.path.join(data_dir, "tva_vol1.pdf")
        txt = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
        for needle in [
            "Table 2-2: Significant Baseline Firm Supply Reductions",
            "6,252",
            "Table 3-2: Scenario 1 Scorecard (Reference)",
            "$189",
            "$200",
            "$194",
            "$32.8",
            "$26.5",
            "$29.6",
            "8.82%",
            "Table 3-3: Scenario 2 Scorecard (High Growth)",
            "$257",
            "$262",
            "$261",
            "$31.1",
            "$29.4",
            "$28.6",
            "Table 3-4: Scenario 3 Scorecard (Carbon Legislation)",
            "$218",
            "$219",
            "$22.4",
            "$20.9",
            "Table 3-6: Summary of Sensitivity Analysis",
            "-2.1",
            "+1.7",
            "Table 3-7: Summary of Sensitivity Analysis",
            "-3.6",
            "+3.4",
            "+$56.7",
            "+$44.9",
            "-$23.6",
            "-$1.7",
            "-$1.1 (later) to",
            "+$1.6 (earlier)",
            "4 to 13 GW",
            "3 to 13 GW",
            "Table H-2: Total Capacity Plan Tables",
            "Subtotal      44.3",
        ]:
            assert needle in txt, f"Missing expected Vol 1 PDF text: {needle!r}"
        print("  [VOL 1 OK]   Vol 1 PDF scorecards (Scen 1-3), sensitivities (incl. +1.7/+3.4 CT), Table 2-2, Table 4-1 & Table H-2 Anomaly B verified")
    else:
        print("  [VOL 1 SKIP] pdftotext not found; SHA-256 verified only")

    print("\nALL PRIMARY-SOURCE VERIFICATION CHECKS PASSED.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Reproduce the archived TVA audit. For current data use tva_final.py.")
    ap.add_argument("--historical", action="store_true", help="Replay the superseded December 17 snapshot.")
    ap.add_argument("--verify-data", metavar="DIR", help="Directory containing downloaded TVA XLSX/PDF/XML primary files.")
    args = ap.parse_args()

    if not (args.historical or args.verify_data):
        from tva_final import main as current
        current()
        return 0
    print("ARCHIVE ONLY. Superseded battery/gas data and invalid P95 inferences. See TVA_2026_IRP.md.")
    run_standalone_checks()
    if args.verify_data:
        verify_against_primary_data(args.verify_data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
