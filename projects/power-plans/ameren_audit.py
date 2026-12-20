#!/usr/bin/env python3
"""Reproducible audit of Ameren Missouri's 2026 Integrated Resource Plan (IRP).

Primary source:
  Union Electric Company d/b/a Ameren Missouri, 2026 Utility Resource Filing
  pursuant to 20 CSR 4240-Chapter 22, filed 28 September 2026 with the Missouri
  Public Service Commission (MoPSC Case No. EO-2027-0098).
  Statutory 150-day Staff/OPC/intervenor report window (20 CSR 4240-22.080(7)-(8)):
  25 February 2027 (subject to Commission scheduling orders).

  Direct public PDF downloads (MoPSC EFIS, HTTP 200):
    Ch 1  Executive Summary (891848)   : https://efis.psc.mo.gov/Document/Display/891848
    Ch 2  Planning Env. Pub (891851)   : https://efis.psc.mo.gov/Document/Display/891851
    Ch 5  Env. Compliance   (891858)   : https://efis.psc.mo.gov/Document/Display/891858
    Ch 9  IRP & Risk Pub.   (891875)   : https://efis.psc.mo.gov/Document/Display/891875
    Ch 9  Appendix A Pub.   (891877)   : https://efis.psc.mo.gov/Document/Display/891877
    Ch 10 Strategy Sel. Pub (891884)   : https://efis.psc.mo.gov/Document/Display/891884
    Ch 10 Appendix A        (891878)   : https://efis.psc.mo.gov/Document/Display/891878

Usage:
  python3 -B projects/power-plans/ameren_audit.py
  python3 -B projects/power-plans/ameren_audit.py --verify-pdf-dir workspace/agy/power-plans/ameren_2026
"""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

EXPECTED_SHA256 = {
    "ch1_exec_summary.pdf": "0089d0107a97c1c429d8c13b1ee1eae4598d96bc9f503814c09cbaf85d1eed7e",
    "ch2_env_public.pdf": "fcd3f1593b239c8d79552381f7bba4b8483dc43b028c1f91878da09546849af2",
    "ch5_env.pdf": "811af0b19a81af5a451624f7c291d156386c58f9461c057f28a24f155f5767a0",
    "ch9_irp_risk_public.pdf": "f1804fa909c8adeb3dc68ec54f460221cdfa18c7c3d68239c4f66d6d0e45a104",
    "ch9_appA_public.pdf": "9cacd9550a7a7736deb72dcc69d061430c23257724604c4bb7cf1b32a0b8b759",
    "ch10_strategy_public.pdf": "2d4db8d860b5fef17815b1d0e9516492ebffe14452a452ebc0ecbc173cde3663",
    "ch10_appA.pdf": "725dac91e1379cea76482d5bb98ddcaeef28e192442a2db65a976193f7953b2a",
}

WACC = 0.0696  # Ch 2 p. 3: 48.03% debt, 51.97% equity, 9.5% allowed ROE
METRIC_TO_SHORT_TON = 1.0 / 0.90718474
SHORT_PER_METRIC_PRICE = 0.90718474
HORIZON_YEARS = 30  # 2027-2056 PVRR horizon (Ch 9 App A Fig 9A.16)

# Ch 2 Table 2.9 (p. 13): Natural Gas Price Assumptions (Real 2025 $/MMBtu, 2027-2046)
GAS_REAL_2025 = {
    "High": [4.19, 4.51, 5.00, 5.94, 6.61, 7.29, 7.62, 7.82, 7.97, 8.25,
             8.31, 8.21, 8.37, 8.40, 8.46, 8.44, 8.33, 8.55, 8.63, 8.77],
    "Base": [2.66, 2.76, 2.92, 3.11, 3.26, 3.74, 4.16, 4.40, 4.50, 4.50,
             4.45, 4.39, 4.33, 4.35, 4.44, 4.52, 4.67, 4.77, 4.84, 4.94],
    "Low":  [2.06, 2.17, 2.25, 2.36, 2.47, 2.74, 2.83, 2.87, 2.91, 2.92,
             2.90, 2.90, 2.91, 2.97, 3.02, 3.05, 3.04, 3.01, 3.03, 3.06],
}

# Ch 2 Table 2.10 (p. 19): Carbon Dioxide Emissions Price Assumptions (Real 2025 $/metric ton)
CO2_REAL_2025 = {
    "Low":  [0.75, 0.75, 0.75, 1.25, 2.19, 2.97, 4.19, 4.20, 5.04, 5.05,
             5.07, 5.08, 5.10, 5.81, 5.83, 5.84, 5.86, 5.87, 5.89, 5.91],
    "Mid":  [0.96, 0.97, 0.99, 1.60, 3.48, 4.99, 8.62, 8.85, 10.26, 11.16,
             11.46, 11.78, 12.10, 13.93, 14.31, 14.71, 15.12, 15.54, 15.98, 16.42],
    "High": [1.28, 1.33, 1.37, 2.60, 13.43, 14.70, 22.56, 24.05, 28.35, 31.90,
             34.00, 36.25, 38.64, 43.40, 46.27, 49.34, 52.62, 56.13, 59.89, 63.90],
}

# Ch 9 Table 9.1 (p. 2): Callaway License Extension vs Replacement Generation (1,200 MW, $M PVRR)
TABLE_9_1 = {
    "License Extension": -967,
    "New Nuclear": 6613,
    "New CC": 397,
    "New CC w/CCS": 2089,
}

# Ch 2 Figure 2.5 (p. 20) vs Ch 9 Figure 9.8 (p. 26): 15 scenario probabilities
SCENARIO_BRANCHES = [
    # (scen, load_p, co2_p, gas_p, fig2_5_printed, fig9_8_printed)
    (1,  0.20, 0.24, 1.00, 4.8, 4.8),
    (2,  0.20, 0.57, 0.10, 1.1, 1.1),
    (3,  0.20, 0.57, 0.80, 9.1, 9.1),
    (4,  0.20, 0.57, 0.10, 1.1, 1.1),
    (5,  0.20, 0.19, 1.00, 3.8, 3.8),
    (6,  0.60, 0.24, 1.00, 14.4, 14.4),
    (7,  0.60, 0.57, 0.10, 3.4, 3.4),
    (8,  0.60, 0.57, 0.80, 27.4, 27.4),
    (9,  0.60, 0.57, 0.10, 3.4, 3.4),
    (10, 0.60, 0.19, 1.00, 11.4, 11.4),
    (11, 0.20, 0.24, 1.00, 4.8, 0.0),   # DEFECT in Fig 9.8: printed 0.0% instead of 4.8%
    (12, 0.20, 0.57, 0.10, 1.1, 1.1),
    (13, 0.20, 0.57, 0.80, 9.1, 9.1),
    (14, 0.20, 0.57, 0.10, 1.1, 1.1),
    (15, 0.20, 0.19, 1.00, 3.8, 3.8),
]

# Ch 9 Table 9.12 (p. 25-26): Integration PVRR & Project Cost sensitivity ($M) for A-Z
TABLE_9_12 = {
    "A":  (98520,  166, -3470, 5130),
    "B":  (145220, 494, -6556, 11494),
    "C":  (141422, 438, -5952, 10332),
    "D":  (139373, 430, -5722, 10021),
    "E":  (125605, 358, -4676, 8253),
    "F":  (161676, 571, -7799, 13504),
    "G":  (142318, 472, -6288, 11006),
    "H":  (141919, 466, -6222, 10882),
    "I":  (141373, 461, -6141, 10754),
    "J":  (142852, 466, -6284, 10947),
    "K":  (141997, 460, -6123, 10718),
    "L":  (142743, 452, -6395, 10916),
    "M":  (140974, 456, -6075, 10630),
    "N":  (125811, 382, -5044, 8869),
    "O":  (159299, 543, -7585, 13013),
    "P":  (143140, 533, -6756, 12085),
    "Q":  (134341, 388, -4157, 8033),
    "R":  (139187, 450, -5941, 10445),
    "S":  (139083, 449, -5919, 10413),
    "T":  (140636, 456, -6075, 10630),
    "U":  (141029, 456, -6075, 10630),
    "V":  (142542, 465, -6311, 10963),
    "W":  (141479, 456, -6119, 10683),
    "X":  (141535, 456, -6119, 10683),
    "Y":  (129937, 431, -5540, 9852),
    "Z":  (145416, 486, -6595, 11455),
}

# Ch 9 App A Table 9A.7 (p. 11): DSM Participant Costs ($1000s), 2027-2046 (t=1..20)
DSM_PARTICIPANT_KUSD = {
    "RAP_EE": [20585, 25226, 27402, 29906, 31542, 34717, 36378, 37987, 38532, 38673,
               39539, 39660, 38854, 36582, 34076, 45279, 45568, 49111, 45203, 44133],
    "MAP_EE": [0, 0, 0, 102, 109, 417, 635, 685, 782, 1049,
               4261, 4998, 5958, 6043, 5966, 17843, 18888, 17807, 18532, 18523],
    "LTR_EE": [5076, 5933, 6479, 6777, 6841, 7013, 6762, 6459, 6203, 5941,
               6547, 6514, 6509, 6167, 6270, 11268, 11629, 12112, 12144, 11740],
    "LTR25_EE": [10196, 12133, 12939, 13604, 13887, 14638, 14710, 14892, 14800, 14668,
                 15200, 15273, 15045, 14251, 13618, 20221, 20635, 22324, 20678, 20003],
    "RAP_DR": [111, 257, 413, 275, 100, 33, 15, 11, 9, 10, 10, 10, 10, 10, 11, 10, 11, 11, 11, 12],
    "MAP_DR": [196, 454, 730, 487, 177, 58, 26, 18, 17, 17, 17, 17, 18, 18, 18, 19, 19, 20, 20, 21],
}

# Ch 9 App A Table 9A.8 (p. 67): Expected Values for all 29 Plans
# (pvrr_mm, pvrr_inc_mm, lev_rate_ckwh, max_yr_inc_pct, pv_part_cost_mm, pv_env_mm, avg_co2_mmt, roe_pct, fcf_mm, jobs)
TABLE_9A_8 = {
    "A":  (99107,  99242,  23.67, 31, 76, 1674, 10, 11.2, 10323, 24955),
    "B":  (146462, 146474, 18.22, 22, 76, 3607, 17, 10.7, 5995,  32483),
    "C":  (142672, 142807, 17.88, 22, 76, 3553, 17, 10.8, 7385,  37040),
    "D":  (140653, 140895, 18.07, 23, 76, 3509, 17, 10.8, 7692,  53120),
    "E":  (126686, 126821, 19.02, 26, 76, 2820, 14, 10.9, 8740,  32040),
    "F":  (163098, 163233, 17.54, 19, 76, 4063, 19, 10.5, 4503,  45326),
    "G":  (143522, 143657, 17.99, 21, 76, 3325, 16, 10.8, 6878,  39388),
    "H":  (143123, 143258, 17.94, 21, 76, 3395, 17, 10.7, 6867,  39928),
    "I":  (142581, 142716, 17.87, 23, 76, 3476, 17, 10.7, 6828,  40072),
    "J":  (144019, 144154, 18.05, 20, 76, 3054, 15, 10.8, 6950,  38508),
    "K":  (143191, 143326, 17.95, 22, 76, 3448, 16, 10.7, 6802,  41223),
    "L":  (143943, 144078, 18.04, 22, 76, 5201, 17, 10.7, 6666,  41762),
    "M":  (142182, 142317, 17.82, 23, 76, 3545, 17, 10.7, 6817,  40612),
    "N":  (126872, 127007, 19.05, 26, 76, 2818, 14, 10.8, 8115,  37288),
    "O":  (160699, 160834, 17.28, 19, 76, 4023, 19, 10.6, 4695,  46063),
    "P":  (144367, 144502, 18.10, 23, 76, 3537, 17, 10.6, 5830,  42067),
    "Q":  (135477, 135612, 16.98, 11, 76, 3733, 18, 10.8, 8903,  21879),
    "R":  (140411, 140595, 17.83, 23, 76, 3511, 17, 10.8, 7132,  44320),
    "S":  (140357, 140599, 18.03, 23, 76, 3508, 17, 10.8, 7132,  57009),
    "T":  (141867, 142014, 17.84, 23, 76, 3545, 17, 10.7, 6823,  41740),
    "U":  (142248, 142397, 17.83, 23, 76, 3545, 17, 10.7, 6818,  40697),
    "V":  (143747, 143759, 17.88, 22, 76, 3596, 17, 10.7, 6527,  33382),
    "W":  (142675, 142782, 17.75, 22, 76, 3553, 17, 10.7, 6854,  34697),
    "X":  (142742, 142863, 17.75, 22, 76, 3553, 17, 10.7, 6855,  34782),
    "Y":  (131232, 131367, 18.31, 24, 76, 3449, 17, 10.9, 7979,  38521),
    "Z":  (146850, 146985, 17.43, 21, 76, 3842, 18, 10.8, 6792,  41244),
    "AA": (143143, 143277, 17.94, 23, 76, 2975, 15, 10.7, 6923,  39066),
    "BB": (146530, 146664, 18.37, 22, 76, 4269, 20, 10.7, 7570,  38853),
    "CC": (139825, 139960, 17.53, 24, 76, 2895, 15, 10.8, 7719,  37966),
}

# Ch 10 Table 10.5 (p. 22): EVBI Analysis Results ($M PVRR)
# (pwa, c_low, c_base, c_high, g_low, g_base, g_high, l_low, l_base, l_high, p_low, p_base, p_high)
TABLE_10_5 = {
    "A":  (99107,  98213,  98849,  101010, 97473,  99108,  100715, 95009,  99239,  102806, 95471,  98941,  104070),
    "B":  (146462, 144313, 146130, 150172, 139863, 146302, 155536, 142364, 146594, 150161, 139412, 145968, 157462),
    "C":  (142672, 140294, 142280, 146854, 136162, 142528, 151436, 138575, 142805, 146372, 136283, 142234, 152566),
    "D":  (140653, 138396, 140263, 144677, 134357, 140514, 149107, 136556, 140786, 144353, 134501, 140223, 150245),
    "E":  (126686, 124530, 126247, 130726, 121936, 126620, 132453, 122588, 126818, 130385, 121652, 126328, 134581),
    "F":  (163098, 160559, 162773, 167283, 154651, 162885, 174857, 159001, 163231, 166798, 154729, 162528, 176032),
    "G":  (143522, 141733, 143277, 146518, 137354, 143334, 152624, 139425, 143655, 147222, 136763, 143050, 154056),
    "H":  (143123, 141294, 142854, 146241, 137065, 142947, 151918, 139025, 143256, 146823, 136435, 142657, 153539),
    "I":  (142581, 140632, 142276, 145960, 136653, 142417, 151069, 138484, 142714, 146281, 135979, 142120, 152874),
    "J":  (144019, 142285, 143797, 146875, 137744, 143832, 153198, 139921, 144152, 147719, 137269, 143553, 154500),
    "K":  (143191, 141306, 142931, 146350, 136935, 143003, 152365, 139093, 143323, 146890, 136609, 142731, 153450),
    "L":  (143943, 141962, 143619, 147417, 138111, 143790, 152156, 139845, 144076, 147643, 137096, 143491, 154407),
    "M":  (142182, 140192, 141853, 145683, 136364, 142030, 150362, 138084, 142315, 145882, 135651, 141726, 152357),
    "N":  (126872, 125119, 126512, 130168, 122917, 126796, 132020, 122775, 127005, 130572, 121446, 126490, 135359),
    "O":  (160699, 158279, 160353, 164794, 152877, 160496, 171673, 156601, 160831, 164398, 152571, 160156, 173169),
    "P":  (144367, 142443, 144065, 147702, 138644, 144224, 152316, 140269, 144500, 148067, 137078, 143834, 155919),
    "Q":  (135477, 133381, 135172, 139040, 128975, 135310, 144583, 131379, 135610, 139177, 130933, 135089, 143123),
    "R":  (140411, 138454, 140086, 143856, 134689, 140263, 148431, 136313, 140544, 144111, 134019, 139961, 150406),
    "S":  (140357, 138465, 140025, 143745, 134721, 140211, 148267, 136260, 140490, 144057, 133989, 139908, 150321),
    "T":  (141867, 139889, 141534, 145363, 136063, 141716, 150011, 137769, 141999, 145566, 135336, 141411, 152041),
    "U":  (142248, 140254, 141916, 145762, 136420, 142096, 150436, 138150, 142380, 145947, 135717, 141792, 152422),
    "V":  (143747, 141705, 143415, 147319, 137810, 143594, 152061, 139649, 143879, 147446, 136971, 143281, 154245),
    "W":  (142675, 140607, 142348, 146270, 136744, 142523, 150980, 138578, 142808, 146375, 136100, 142219, 152902),
    "X":  (142742, 140669, 142412, 146350, 136801, 142589, 151054, 138644, 142874, 146441, 136167, 142285, 152968),
    "Y":  (131232, 129586, 130924, 134238, 126459, 131088, 138244, 127135, 131365, 134932, 125261, 130801, 140653),
    "Z":  (146850, 144657, 146477, 150740, 140369, 146666, 156182, 142752, 146983, 150550, 139768, 146364, 157819),
    "AA": (143143, 140599, 142631, 147889, 137364, 143063, 150165, 139045, 143275, 146842, 136041, 142810, 152903),
    "BB": (146530, 143935, 146041, 151272, 139996, 146304, 156566, 142432, 146662, 150229, 139493, 146137, 156708),
    "CC": (139825, 137375, 139411, 144163, 134478, 139737, 146540, 135728, 139958, 143525, 133552, 139529, 148469),
}
EVBI_PRINTED = [42082, 43431, 45844, 38689, 43419, 50721, 43566, 43566, 43566, 40812, 43294, 48496]

# Ch 10 Appendix A Scorecard (21 scored Base-LL plans)
# (Portfolio Balance, Financial/Reg, Customer Sat, Econ Dev, Cost, Printed Overall)
SCORECARD = {
    "M":  (3, 3, 5, 4, 4, 3.85),
    "U":  (3, 3, 5, 4, 4, 3.85),
    "R":  (4, 2, 5, 4, 4, 3.80),
    "Q":  (2, 4, 5, 1, 5, 3.75),
    "I":  (4, 3, 5, 4, 3, 3.70),
    "G":  (5, 4, 4, 3, 3, 3.70),
    "T":  (3, 2, 5, 4, 4, 3.65),
    "H":  (4, 4, 4, 3, 3, 3.55),
    "S":  (4, 2, 3, 5, 4, 3.55),
    "K":  (3, 3, 4, 4, 3, 3.35),
    "J":  (5, 4, 3, 3, 2, 3.20),
    "AA": (3, 3, 4, 3, 3, 3.20),
    "D":  (3, 1, 2, 5, 4, 3.00),
    "L":  (3, 2, 3, 4, 3, 2.95),
    "W":  (2, 3, 4, 2, 3, 2.90),
    "X":  (2, 3, 4, 2, 3, 2.90),
    "C":  (2, 2, 4, 3, 3, 2.85),
    "P":  (3, 2, 3, 4, 2, 2.65),
    "V":  (2, 2, 3, 2, 3, 2.50),
    "BB": (3, 3, 3, 3, 1, 2.40),
    "B":  (1, 1, 0, 2, 1, 0.95),
}
W_APP_A = (0.15, 0.20, 0.20, 0.15, 0.30)      # Ch 10 Appendix A
W_TABLE_10_1 = (0.20, 0.20, 0.15, 0.15, 0.30) # Ch 10 Table 10.1 (p. 3)

BASE_LL_PLANS = [p for p in TABLE_10_5 if p not in ("A", "E", "F", "N", "O", "Y", "Z")]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_audit() -> None:
    print("=== AMEREN MISSOURI 2026 IRP (MoPSC Case No. EO-2027-0098) AUDIT ===")

    # 1. Verify Table 9.1 Callaway extension vs replacement
    ext = TABLE_9_1["License Extension"]
    print("\n[1] Callaway License Extension (Ch 9 Table 9.1, 1,200 MW, $M PVRR):")
    for k, v in TABLE_9_1.items():
        print(f"  {k:20s}: ${v:>6,d}M  (vs Ext: +${v - ext:,d}M)")
    ccs_delta = TABLE_9_1["New CC w/CCS"] - TABLE_9_1["New CC"]
    assert TABLE_9_1["New CC"] - ext == 1364
    print(f"  1,200 MW New CC w/CCS minus New CC = +${ccs_delta:,d}M PVRR (vs Ch 9 p. 14 'no major capital expenditures for CCS' for 6,300 MW of new CCs = 5.25x capacity)")

    # 2. Gas & Carbon price inputs (Ch 2 Tables 2.9 & 2.10)
    print("\n[2] Commodity Price Inputs (Real 2025$):")
    g_hi_46, g_bs_46, g_lo_46 = GAS_REAL_2025["High"][-1], GAS_REAL_2025["Base"][-1], GAS_REAL_2025["Low"][-1]
    g_up, g_dn = g_hi_46 - g_bs_46, g_bs_46 - g_lo_46
    print(f"  2046 Real Gas: Low ${g_lo_46:.2f} | Base ${g_bs_46:.2f} | High ${g_hi_46:.2f}/MMBtu -> +{g_up:.2f} / -{g_dn:.2f} ({g_up/g_dn:.2f}:1 upside skew)")
    print(f"  CO2 Price (Real 2025 $/metric t): Low ${CO2_REAL_2025['Low'][0]:.2f}->${CO2_REAL_2025['Low'][-1]:.2f} | Mid ${CO2_REAL_2025['Mid'][0]:.2f}->${CO2_REAL_2025['Mid'][-1]:.2f} | High ${CO2_REAL_2025['High'][0]:.2f}->${CO2_REAL_2025['High'][-1]:.2f}")
    print(f"  2046 Mid CO2 short-ton equiv: ${CO2_REAL_2025['Mid'][-1]*SHORT_PER_METRIC_PRICE:.2f}/short t; High: ${CO2_REAL_2025['High'][-1]*SHORT_PER_METRIC_PRICE:.2f}/short t")

    # 3. Verify Table 9.12 Project Cost PWA = 0.10*Low + 0.10*High
    print("\n[3] Ch 9 Table 9.12 Project Cost PWA Check (0.10*Low + 0.80*0 + 0.10*High):")
    max_pwa_err = 0.0
    for p, (ip, pwa, lo, hi) in TABLE_9_12.items():
        calc = 0.10 * lo + 0.10 * hi
        err = abs(calc - pwa)
        max_pwa_err = max(max_pwa_err, err)
        assert err <= 1.0, f"Plan {p}: calc={calc} vs printed={pwa}"
    print(f"  PASS: all 26 rows within ${max_pwa_err:.2f}M (max rounding <= $0.5M expected)")

    # 4. Verify Figure 2.5 vs Figure 9.8 probability tree defect
    print("\n[4] Probability Tree Defect (Ch 2 Fig 2.5 vs Ch 9 Fig 9.8):")
    exact_sum = sum(lp * cp * gp for _, lp, cp, gp, _, _ in SCENARIO_BRANCHES)
    f25_sum = sum(x[4] for x in SCENARIO_BRANCHES)
    f98_sum = sum(x[5] for x in SCENARIO_BRANCHES)
    assert abs(exact_sum - 1.0) < 1e-12
    assert abs(f98_sum - 95.0) < 1e-9
    print(f"  Exact sum: {exact_sum*100:.2f}% | Fig 2.5 printed sum: {f25_sum:.1f}% (Scen 11 = 4.8%) | Fig 9.8 printed sum: {f98_sum:.1f}% (Scen 11 = 0.0%!)")

    # 5. Verify Table 9A.8 vs Table 9A.7 DSM Participant Cost bug
    print("\n[5] Ch 9 App A Table 9A.7 vs Table 9A.8 DSM Participant Cost Check (PV @ 6.96%, t=1..20):")
    def pv_end(arr):
        return sum(v / (1.0 + WACC) ** (i + 1) for i, v in enumerate(arr)) / 1000.0
    pv_ltr_rap = pv_end(DSM_PARTICIPANT_KUSD["LTR_EE"]) + pv_end(DSM_PARTICIPANT_KUSD["RAP_DR"])
    pv_rap_rap = pv_end(DSM_PARTICIPANT_KUSD["RAP_EE"]) + pv_end(DSM_PARTICIPANT_KUSD["RAP_DR"])
    pv_map_map = pv_end(DSM_PARTICIPANT_KUSD["MAP_EE"]) + pv_end(DSM_PARTICIPANT_KUSD["MAP_DR"])
    pv_ltr25_rap = pv_end(DSM_PARTICIPANT_KUSD["LTR25_EE"]) + pv_end(DSM_PARTICIPANT_KUSD["RAP_DR"])
    all_9a8_part = {v[4] for v in TABLE_9A_8.values()}
    assert all_9a8_part == {76}
    print(f"  LTR_EE + RAP_DR PV   = ${pv_ltr_rap:.2f}M (matches $76M printed across ALL 29 rows of Table 9A.8!)")
    print(f"  RAP_EE + RAP_DR PV   = ${pv_rap_rap:.2f}M ({pv_rap_rap/pv_ltr_rap:.2f}x LTR+RAP)")
    print(f"  LTR25_EE + RAP_DR PV = ${pv_ltr25_rap:.2f}M ({pv_ltr25_rap/pv_ltr_rap:.2f}x LTR+RAP)")
    print(f"  MAP_EE + MAP_DR PV   = ${pv_map_map:.2f}M ({pv_map_map/pv_ltr_rap:.2f}x LTR+RAP)")

    # 6. Verify Table 10.5 EVBI defect (Plan C - Plan A, plus Base-LL dominance of Plan Q)
    print("\n[6] Ch 10 Table 10.5 EVBI Defect & Dominance Audit:")
    row_c, row_a, row_m, row_q = TABLE_10_5["C"], TABLE_10_5["A"], TABLE_10_5["M"], TABLE_10_5["Q"]
    c_minus_a = [row_c[j] - row_a[j] for j in range(1, 13)]
    max_evbi_diff = max(abs(a - b) for a, b in zip(c_minus_a, EVBI_PRINTED))
    assert max_evbi_diff <= 1
    print(f"  Printed EVBI == (Plan C - Plan A) in all 12/12 columns (max rounding diff = ${max_evbi_diff}M)")
    # Check Q dominates every Base-LL plan in all 12 columns
    m_minus_q = [row_m[j] - row_q[j] for j in range(13)]
    assert all(row_q[j] < row_m[j] for j in range(13))
    for p in BASE_LL_PLANS:
        if p == "Q":
            continue
        assert all(row_q[j] < TABLE_10_5[p][j] for j in range(13)), f"Q failed to beat {p}"
    print(f"  Plan Q (No New Nuke) strictly dominates ALL {len(BASE_LL_PLANS)-1} other Base-LL plans in ALL 13/13 columns of Table 10.5!")
    print(f"  True EVBI within Base-LL set = $0M (Plan Q wins every column).")
    print(f"  Plan M minus Plan Q across Table 10.5: PWA +${m_minus_q[0]:,d}M | range +${min(m_minus_q[1:]):,d}M to +${max(m_minus_q[1:]):,d}M")

    # 7. Check probability-weighted checks on Plan M in Table 10.5
    w_c, w_g, w_l, w_p = (0.24, 0.57, 0.19), (0.057, 0.886, 0.057), (0.20, 0.60, 0.20), (0.10, 0.80, 0.10)
    # Exact gas probabilities from Fig 2.5: Low = 0.57*0.10=0.057, Base = 0.24+0.19+0.57*0.80=0.886, High = 0.057
    assert abs(sum(w_g) - 1.0) < 1e-12
    print(f"\n[7] Table 10.5 Exact Marginal Probabilities & Plan M Risk Asymmetry:")
    print(f"  Gas printed rounded 6%/89%/6% (=101%) vs exact Fig 2.5 marginals: 5.7% / 88.6% / 5.7% (=100.0%)")
    for lbl, idxs, ws in [("Carbon", (1, 2, 3), w_c), ("Gas", (4, 5, 6), w_g), ("Load", (7, 8, 9), w_l), ("ProjectCost", (10, 11, 12), w_p)]:
        ew = sum(w * row_m[i] for w, i in zip(ws, idxs))
        up = row_m[idxs[2]] - row_m[idxs[1]]
        dn = row_m[idxs[1]] - row_m[idxs[0]]
        ratio = f"{up/dn:.2f}:1" if dn else "n/a"
        print(f"  Plan M {lbl:11s}: weighted=${ew:,.0f}M (PWA=${row_m[0]:,d}M, diff=${ew-row_m[0]:+,.0f}M) | +{up:,d} / -{dn:,d} ({ratio})")

    # 8. Key pairwise comparisons & implied $/metric tCO2 (30-year horizon 2027-2056)
    print("\n[8] Key Pairwise Comparisons (Table 9A.8, 30-yr 2027-2056 PVRR; Avg CO2 rounded to int MM t/yr):")
    pairs = [
        ("M vs Q (New Nuke)",       "M", "Q"),
        ("J vs M (Labadie 2036)",   "J", "M"),
        ("H vs M (Lab. 2u 2036)",   "H", "M"),
        ("I vs M (Sioux 2031)",     "I", "M"),
        ("G vs M (Sx31+Lb36-42)",   "G", "M"),
        ("S vs M (EE/DR MAP)",      "S", "M"),
        ("R vs M (EE RAP)",         "R", "M"),
        ("AA vs M (SC no CC*)",     "AA", "M"),
        ("CC vs M (No Repl. CC*)",  "CC", "M"),
        ("B vs V (RES Only, MEEIA4)", "B", "V"),
        ("M vs A (Base LL vs No LL)", "M", "A"),
        ("M vs N (Base LL vs Low LL)", "M", "N"),
        ("O vs M (High LL vs Base)", "O", "M"),
        ("Y vs M (Base->Low LL)",   "Y", "M"),
    ]
    for label, p1, p2 in pairs:
        a, b = TABLE_9A_8[p1], TABLE_9A_8[p2]
        dp = a[0] - b[0]
        denv = a[5] - b[5]
        dco2_yr = a[6] - b[6]
        dc_30 = dco2_yr * HORIZON_YEARS
        if dco2_yr != 0:
            # Rounding interval for two integer-rounded annual averages
            lo_yr = max(0.0, abs(dco2_yr) - 1.0)
            hi_yr = abs(dco2_yr) + 1.0
            if dc_30 < 0:
                ub = f"${dp / (lo_yr * HORIZON_YEARS):.2f}/t" if lo_yr > 0 else "unbounded"
                lb = f"${dp / (hi_yr * HORIZON_YEARS):.2f}/t"
                tag = "abatement" if dp >= 0 else "cost-saving abatement"
                cost_per_t = f"${dp / (-dc_30):.2f}/t {tag} (rng {lb} to {ub})"
            else:
                if dp < 0:
                    cost_per_t = f"${-dp / dc_30:.2f}/t saved per +tCO2"
                else:
                    cost_per_t = f"+${dp / dc_30:.2f}/t extra (+cost & +CO2)"
        else:
            cost_per_t = "dCO2~0 (int)"
        print(f"  {label:28s}: dPVRR={dp:+8,d}M | dRate={a[2]-b[2]:+5.2f}c | dMaxYr={a[3]-b[3]:+3d}% | dEnv={denv:+7,d}M | dCO2={dco2_yr:+3d}Mt/yr | {cost_per_t}")

    # 9. Verify Ch 10 Appendix A vs Table 10.1 scorecard weight swap
    print("\n[9] Ch 10 Scorecard Weight-Swap Check (Table 10.1 vs Appendix A):")
    for p, row in SCORECARD.items():
        s_appa = sum(w * x for w, x in zip(W_APP_A, row[:5]))
        assert abs(s_appa - row[5]) < 1e-9, f"Plan {p}: {s_appa} != {row[5]}"
    print("  PASS: all 21/21 printed scores match Appendix A weights (15/20/20/15/30) EXACTLY.")
    re_t101 = sorted(
        [(p, sum(w * x for w, x in zip(W_TABLE_10_1, row[:5])), row[5]) for p, row in SCORECARD.items()],
        key=lambda t: (-round(t[1], 6), -t[2], t[0]),
    )
    print("  Top 10 under Table 10.1 weights (20/20/15/15/30) vs printed Appendix A (15/20/20/15/30):")
    for p, s_new, s_old in re_t101[:10]:
        print(f"    Plan {p:2s}: Table 10.1 = {s_new:.2f} | App A / Table 10.2 = {s_old:.2f} (diff = {s_new-s_old:+.2f})")

    # 10. Verify Table 9A.8 PVRR w/ Incentives delta and Table 9.12 vs Table 9A.8 shift
    print("\n[10] Table 9.12 Integration PVRR vs Table 9A.8 Risk-Adjusted Expected PVRR:")
    shifts = [TABLE_9A_8[p][0] - TABLE_9_12[p][0] for p in TABLE_9_12]
    print(f"  Risk-adj expected minus Integration PVRR: min=+${min(shifts):,d}M, max=+${max(shifts):,d}M (Plan M: +${TABLE_9A_8['M'][0]-TABLE_9_12['M'][0]:,d}M; Plan Q: +${TABLE_9A_8['Q'][0]-TABLE_9_12['Q'][0]:,d}M)")


def verify_pdfs(pdf_dir: Path) -> None:
    print(f"\n=== VERIFYING PRIMARY PDFS IN {pdf_dir} ===")
    for fn, exp in EXPECTED_SHA256.items():
        path = pdf_dir / fn
        if not path.exists():
            raise FileNotFoundError(f"Missing {path}")
        got = sha256_file(path)
        assert got == exp, f"SHA-256 mismatch for {fn}: got {got}, expected {exp}"
        print(f"  SHA-256 OK: {fn}")
    checks = [
        ("ch2_env_public.pdf", ["6.96%", "48.03%", "51.97%", "9.5%", "20.5%", "14.0%"]),
        ("ch5_env.pdf", ["September 14, 2026", "Phase II CCS"]),
        ("ch9_irp_risk_public.pdf", ["no major capital expenditures for CCS", "Table 9.12 Additional Alternative Resource Plans", "Table 9.12 Critical Independent Uncertain Factors"]),
        ("ch10_strategy_public.pdf", ["Figure 10.8 presents our key contingency options", "1,400 MW", "2,800 MW", "500 MW of natural gas fuel cells"]),
    ]
    for fn, needles in checks:
        txt = subprocess.check_output(["pdftotext", "-layout", str(pdf_dir / fn), "-"], text=True, errors="replace")
        norm = " ".join(txt.split())
        for needle in needles:
            assert needle in norm, f"Missing '{needle}' in {fn}"
        print(f"  TEXT OK   : {fn} ({len(needles)} needles)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-pdf-dir", type=Path, help="Verify SHA-256 and text assertions against downloaded EFIS PDFs")
    args = ap.parse_args()
    run_audit()
    if args.verify_pdf_dir:
        verify_pdfs(args.verify_pdf_dir)


if __name__ == "__main__":
    main()
