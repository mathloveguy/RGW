#!/usr/bin/env python3
"""Reproducible audit of Arizona Public Service (APS) 2026 Integrated Resource Plan.

Primary source:
  APS 2026 Integrated Resource Plan (708 pp., filed 30 October 2026, ACC Docket No. E-99999A-25-0058):
  https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/2026_IRP_PUBLIC_FINAL.pdf
  SHA-256: 559968d437122c7dc662720398f2627761d3c353d8f11a37c83bcdcd3d13a28d

Procedural timeline (APS Second Public Stakeholder Meeting Presentation, 12 Nov 2026, slide 37):
  https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/IRP-Second-Public-Stakeholder-Meeting-Presentation_11122026.pdf
  SHA-256: ee8dff29428b4294ee436cd24aeeb473dc6d511cc383679cfa730b57c21892d7

Usage:
  python3 -B projects/power-plans/aps_audit.py
  python3 -B projects/power-plans/aps_audit.py --verify-pdf <path-to-2026_IRP_PUBLIC_FINAL.pdf>
"""

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EXPECTED_PDF_SHA256 = "559968d437122c7dc662720398f2627761d3c353d8f11a37c83bcdcd3d13a28d"
WACC = 0.0718  # Table D-7 (Response to Rules, p. 145): after-tax weighted average cost of capital (7.18%)
METRIC_TO_SHORT_TON = 1.0 / 0.90718474  # 1 metric ton = 1.10231131 short tons
SHORT_PER_METRIC_PRICE = 0.90718474     # $/short ton = $/metric ton * 0.90718474
ACRE_FOOT_GALLONS = 325_851.43          # 1 acre-foot in U.S. gallons

SCENARIOS = [
    "#1 Base (FC 2031 Exit)",
    "#2 No New Gas Pipeline (Base)",
    "#3 Preferred (FC 2038 Extension)",
    "#4 High Fuel Prices (Base)",
    "#5 High Fuel Prices (FC 2038)",
    "#6 High Gas Capex (Base)",
    "#7 High Gas Capex (FC 2038)",
    "#8 Low Clean Capex (Base)",
    "#9 Low Clean Capex (FC 2038)",
    "#10 High Load Growth (FC 2038)",
    "#11 Low Load Growth (FC 2038)",
    "#12 Greater Regional Market Benefit (FC 2038)",
    "#13 Constrained Transmission (FC 2038)",
]

YEARS = [str(y) for y in range(2026, 2042)]

# Attachment F.1(B)(1) Summary (p. A-123): Total Revenue Requirements ($Millions) & CPW@7.18% (2026-2041)
REV_SUM = {
    '2026': [3411, 3406, 3413, 3410, 3412, 3410, 3413, 3411, 3413, 3425, 3414, 3413, 3412],
    '2027': [3955, 3942, 3960, 3972, 3977, 3956, 3960, 3956, 3960, 3971, 3960, 3959, 3958],
    '2028': [4447, 4409, 4456, 4482, 4492, 4446, 4455, 4447, 4456, 4473, 4456, 4456, 4454],
    '2029': [4792, 4729, 4804, 4889, 4901, 4792, 4805, 4792, 4804, 4829, 4780, 4804, 4803],
    '2030': [5249, 4756, 5268, 5415, 5435, 5250, 5268, 5249, 5267, 5442, 5156, 5267, 5266],
    '2031': [5576, 6513, 5654, 5788, 5888, 5576, 5653, 5544, 5653, 6444, 5346, 5511, 5652],
    '2032': [6455, 8116, 6315, 6758, 6588, 6511, 6314, 6385, 6290, 7420, 5487, 6295, 6315],
    '2033': [6942, 12226, 6685, 7274, 7007, 7326, 7006, 6799, 6648, 7837, 5509, 6500, 6680],
    '2034': [7260, 13629, 6899, 7681, 7325, 7828, 7209, 7105, 6864, 8029, 5503, 6727, 6896],
    '2035': [7576, 14572, 7225, 8086, 7516, 8039, 7415, 7397, 7011, 8754, 5513, 6896, 7074],
    '2036': [7847, 14779, 7616, 8458, 8079, 8678, 7958, 7653, 7389, 9419, 5580, 7198, 7614],
    '2037': [8085, 14718, 7699, 8692, 8317, 8887, 8186, 7845, 7586, 9596, 5639, 7318, 7752],
    '2038': [8128, 14493, 7996, 8803, 8756, 8954, 8906, 7894, 7951, 9981, 5890, 7693, 8119],
    '2039': [8191, 14352, 8014, 8934, 8864, 9372, 8937, 7955, 7869, 9918, 5617, 7761, 8441],
    '2040': [8244, 14182, 8125, 9035, 8985, 9389, 9070, 8016, 7982, 10019, 5795, 7881, 8483],
    '2041': [8319, 14180, 8210, 9256, 9493, 9458, 9135, 8095, 8068, 10200, 5889, 7963, 8583],
    '(2026-2041)': [56132, 82340, 55141, 59054, 58099, 59221, 57316, 55278, 54652, 63070, 46855, 53922, 55537],
}

# Attachment F.1(B)(2) (p. A-137): 2041 Annual Average System Cost ($/MWh)
AVG_COST_2041 = [109.4, 211.6, 107.9, 121.7, 124.8, 124.3, 120.1, 106.4, 106.1, 107.5, 108.9, 104.7, 112.8]

# Attachment F.1(B)(3) (p. A-138): Annual Natural Gas Burns (BCF)
GAS_BCF = {
    '2026': [75.3, 73.2, 74.7, 74.9, 74.9, 75.0, 75.2, 74.9, 74.9, 77.0, 75.2, 74.9, 74.4],
    '2027': [68.9, 67.2, 68.2, 66.9, 67.0, 68.9, 68.4, 68.9, 68.7, 71.4, 68.4, 68.5, 67.8],
    '2028': [74.1, 66.9, 74.4, 63.7, 63.8, 74.7, 74.2, 73.7, 74.5, 76.2, 74.1, 74.4, 75.0],
    '2029': [103.7, 92.5, 103.9, 88.4, 88.4, 104.0, 103.3, 104.0, 104.5, 109.9, 101.0, 103.1, 104.6],
    '2030': [154.0, 132.4, 153.4, 133.9, 134.1, 153.4, 153.5, 153.7, 153.9, 161.0, 143.8, 153.5, 153.5],
    '2031': [165.1, 94.9, 181.2, 133.3, 152.4, 165.2, 179.9, 159.1, 181.3, 219.7, 154.5, 180.6, 180.9],
    '2032': [186.0, 75.3, 190.2, 145.3, 152.6, 196.9, 190.9, 185.2, 190.4, 222.0, 162.8, 211.4, 193.5],
    '2033': [205.9, 61.3, 210.9, 159.0, 166.0, 208.0, 210.0, 203.9, 211.4, 242.4, 149.8, 226.8, 213.2],
    '2034': [219.7, 61.1, 225.0, 169.7, 178.1, 223.7, 225.0, 219.4, 225.8, 255.2, 139.9, 242.2, 228.3],
    '2035': [218.3, 35.0, 219.0, 153.0, 139.7, 213.9, 218.4, 217.9, 208.2, 273.4, 127.4, 234.4, 221.0],
    '2036': [227.6, 27.5, 230.0, 152.2, 143.7, 223.7, 211.6, 227.2, 209.7, 286.4, 122.2, 233.0, 218.1],
    '2037': [233.6, 28.7, 236.1, 159.0, 149.0, 230.3, 204.5, 233.8, 217.9, 293.2, 125.5, 231.3, 213.4],
    '2038': [241.5, 31.8, 226.8, 168.4, 161.7, 234.6, 204.0, 241.8, 227.0, 307.5, 135.4, 221.5, 170.0],
    '2039': [249.0, 36.3, 257.8, 179.4, 195.1, 212.3, 240.0, 249.1, 255.6, 349.3, 147.6, 250.8, 204.8],
    '2040': [253.4, 35.7, 262.6, 186.3, 202.1, 217.7, 244.7, 253.5, 260.6, 355.2, 148.6, 255.6, 211.0],
    '2041': [262.4, 43.7, 269.6, 196.7, 210.6, 228.4, 253.4, 261.6, 268.9, 364.2, 155.2, 263.1, 221.3],
}

# Attachment F.1(B)(4) (p. A-139): Annual CO2 Emissions (Metric Tons)
CO2_METRIC_TONS = {
    '2026': [8663205, 8734542, 8676454, 8641193, 8645730, 8693266, 8682993, 8675648, 8683506, 8894698, 8646474, 8678430, 8680661],
    '2027': [8642666, 8388324, 8624681, 8477527, 8484990, 8632972, 8629745, 8646330, 8632669, 8698860, 8637221, 8636661, 8611004],
    '2028': [8297592, 7991843, 8382565, 7725242, 7721546, 8401650, 8342570, 8295712, 8380694, 8359863, 8305025, 8307071, 8424724],
    '2029': [10312867, 9693001, 10313693, 9423132, 9435285, 10298721, 10276043, 10299066, 10341116, 10581579, 10138550, 10277560, 10358122],
    '2030': [13113076, 11886313, 13069268, 11980812, 11973355, 13073759, 13070246, 13091227, 13106987, 13440043, 12527436, 13078196, 13094663],
    '2031': [12606421, 8504033, 14554701, 10861713, 13013413, 12612890, 14481537, 12273215, 14543623, 16589543, 13093883, 14540253, 14570276],
    '2032': [10119498, 3896814, 14166503, 7939251, 12117021, 10678091, 14280161, 10078262, 14261463, 15784816, 12710911, 15314501, 14353448],
    '2033': [11197502, 3077987, 15295860, 8671150, 12971188, 11284300, 15227261, 11095836, 15309371, 17042999, 12003528, 16140819, 15412618],
    '2034': [11938249, 3078113, 16052620, 9236628, 13570905, 12127359, 16036325, 11924783, 16057575, 17671297, 11448002, 16942157, 16203816],
    '2035': [11876726, 1662754, 15732531, 8352712, 11690583, 11614185, 15696842, 11852460, 15220726, 18732596, 10792885, 16657284, 15840987],
    '2036': [12373082, 1253028, 16363311, 8309211, 11769448, 12136905, 15338337, 12355873, 15195583, 19321139, 10478575, 16529959, 15676106],
    '2037': [12692173, 1322841, 16649373, 8678841, 12170428, 12493488, 14947449, 12701314, 15669050, 19680823, 10645969, 16463350, 15450804],
    '2038': [13125457, 1487465, 15987628, 9182945, 12568827, 12739625, 14766932, 13136924, 15845741, 20298750, 10982377, 15457329, 13026699],
    '2039': [13523579, 1737397, 14000100, 9773691, 10639787, 11526935, 13029459, 13528652, 13882335, 18916538, 8045830, 13616762, 11122122],
    '2040': [13763398, 1697293, 14260720, 10151253, 11023605, 11821506, 13290012, 13772191, 14156631, 19239928, 8106559, 13875445, 11457361],
    '2041': [14249738, 2137963, 14637938, 10707939, 11476428, 12401361, 13760342, 14210968, 14599011, 19720167, 8463213, 14283623, 12011858],
}

# Attachment F.1(B)(5) (p. A-140): Annual Water Use (Acre-Feet)
WATER_AF = {
    '2026': [47332, 47402, 47440, 47368, 47395, 47376, 47390, 47369, 47376, 47913, 47336, 47388, 47447],
    '2027': [45906, 45529, 45923, 45911, 45894, 45902, 45916, 45918, 45899, 46349, 45931, 45944, 45945],
    '2028': [48699, 47856, 48789, 48743, 48719, 48793, 48756, 48721, 48788, 49265, 48736, 48714, 48807],
    '2029': [53829, 52023, 53834, 53719, 53700, 53806, 53805, 53822, 53840, 54541, 53568, 53841, 53840],
    '2030': [59080, 56135, 59078, 58896, 58861, 59067, 59035, 59093, 59115, 59873, 57815, 59079, 59090],
    '2031': [56130, 47369, 61673, 55598, 61794, 56157, 61670, 55045, 61660, 65860, 57798, 61695, 61711],
    '2032': [52117, 36180, 62000, 52493, 62758, 54686, 62110, 52266, 62107, 65734, 57362, 64691, 62418],
    '2033': [52743, 34407, 62925, 53691, 64488, 54221, 62761, 52518, 62730, 66641, 55829, 66391, 63281],
    '2034': [52850, 36819, 63970, 54579, 65559, 54677, 63947, 53098, 63947, 67567, 54252, 68237, 64454],
    '2035': [51994, 45206, 63815, 57198, 59400, 55945, 63867, 52092, 61981, 81090, 53212, 68018, 64251],
    '2036': [52044, 48531, 63029, 58244, 58379, 55417, 60709, 52069, 60390, 80462, 52329, 66040, 64057],
    '2037': [52709, 50233, 64059, 59051, 59309, 56424, 62130, 52722, 60541, 81655, 52482, 65347, 65326],
    '2038': [53043, 51473, 59971, 59324, 58487, 56433, 64592, 53124, 59519, 80480, 51802, 59491, 77535],
    '2039': [52785, 52478, 54127, 59115, 54327, 63757, 59024, 52831, 53797, 74462, 42609, 55551, 72790],
    '2040': [53496, 53672, 54996, 59520, 54774, 64286, 59891, 53567, 54751, 75595, 43215, 56505, 73700],
    '2041': [53594, 54279, 55306, 59312, 54560, 64017, 60049, 53795, 54855, 75916, 43491, 56817, 73281],
}

# Attachment F.1(B)(1) Individual Scenario CPW@7.18% ($Millions, pp. A-124..A-136)
# Columns: [Cap, Fuel, VarOM, FixFuelOM, NewTr, GenSub, DemP, EnP, PurSub, Sales, GasTr, ImpD, DEEE, Tot$M, $/MWh]
COMP_CPW = {
    1: [17025, 7242, 1113, 5815, 2076, 33271, 13829, 4579, 18408, 0, 2530, 974, 948, 56132, 101],
    2: [34067, 4383, 499, 9648, 12752, 61349, 14009, 4180, 18189, 0, 880, 974, 948, 82340, 161],
    3: [15694, 7953, 1223, 5798, 1493, 32161, 13796, 4732, 18527, 0, 2530, 974, 948, 55141, 99],
    4: [17546, 8499, 954, 5930, 1981, 34910, 13821, 5871, 19692, 0, 2530, 974, 948, 59054, 106],
    5: [16173, 9161, 1054, 5896, 1674, 33958, 13796, 5893, 19689, 0, 2530, 974, 948, 58099, 105],
    6: [20170, 7209, 1095, 6013, 1959, 36445, 13696, 4626, 18323, 0, 2530, 974, 948, 59221, 107],
    7: [18150, 7824, 1205, 5888, 1311, 34377, 13796, 4690, 18486, 0, 2530, 974, 948, 57316, 103],
    8: [16324, 7221, 1110, 5778, 1995, 32429, 13815, 4581, 18397, 0, 2530, 974, 948, 55278, 99],
    9: [15422, 7870, 1209, 5812, 1403, 31717, 13796, 4687, 18483, 0, 2530, 974, 948, 54652, 98],
    10: [19510, 9221, 1583, 7210, 1792, 39317, 13770, 4769, 18539, 0, 3292, 974, 948, 63070, 99],
    11: [12036, 6428, 796, 4728, 279, 24268, 13558, 4576, 18134, 0, 2530, 974, 948, 46855, 99],
    12: [14977, 8050, 1244, 5598, 1007, 30875, 13702, 4893, 18594, 0, 2530, 974, 948, 53922, 97],
    13: [16121, 7830, 1225, 6038, 1397, 32611, 13796, 4677, 18473, 0, 2530, 974, 948, 55537, 100],
}

# Attachment F.1(A)(1)-(13) (pp. A-97..A-122): 2041 Peak-Contribution MW (ELCC-accredited) & Energy Mix (GWh)
F1A_2041 = {
    1: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 0, 'fut_gas': 4978, 'fut_cc': 1127, 'fut_ct': 3852, 'fut_wind': 165, 'fut_solar': 565, 'fut_pvs': 2027, 'fut_storage': 979, 'fut_microgrid': 282, 'coal_32_38_gwh': 0, 'gas_41_gwh': 33813, 'nuc_41_gwh': 8876, 're_de_41_gwh': 35164, 'tot_41_gwh': 98165},
    2: {'peak_2041': 14082, 'res_2041': 1607, 'fut_smr': 1261, 'fut_gas': 1503, 'fut_cc': 0, 'fut_ct': 1503, 'fut_wind': 209, 'fut_solar': 703, 'fut_pvs': 2027, 'fut_storage': 1653, 'fut_microgrid': 282, 'coal_32_38_gwh': 0, 'gas_41_gwh': 5548, 'nuc_41_gwh': 17104, 're_de_41_gwh': 51282, 'tot_41_gwh': 90912},
    3: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 0, 'fut_gas': 4978, 'fut_cc': 1127, 'fut_ct': 3852, 'fut_wind': 244, 'fut_solar': 501, 'fut_pvs': 2027, 'fut_storage': 874, 'fut_microgrid': 282, 'coal_32_38_gwh': 29269, 'gas_41_gwh': 34676, 'nuc_41_gwh': 8957, 're_de_41_gwh': 33368, 'tot_41_gwh': 97967},
    4: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 291, 'fut_gas': 4649, 'fut_cc': 1127, 'fut_ct': 3523, 'fut_wind': 172, 'fut_solar': 582, 'fut_pvs': 2027, 'fut_storage': 974, 'fut_microgrid': 282, 'coal_32_38_gwh': 0, 'gas_41_gwh': 26464, 'nuc_41_gwh': 11386, 're_de_41_gwh': 36085, 'tot_41_gwh': 98124},
    5: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 97, 'fut_gas': 4978, 'fut_cc': 1127, 'fut_ct': 3852, 'fut_wind': 148, 'fut_solar': 599, 'fut_pvs': 2027, 'fut_storage': 846, 'fut_microgrid': 282, 'coal_32_38_gwh': 30112, 'gas_41_gwh': 27825, 'nuc_41_gwh': 9712, 're_de_41_gwh': 36782, 'tot_41_gwh': 97992},
    6: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 582, 'fut_gas': 4365, 'fut_cc': 1127, 'fut_ct': 3238, 'fut_wind': 238, 'fut_solar': 519, 'fut_pvs': 2027, 'fut_storage': 1061, 'fut_microgrid': 282, 'coal_32_38_gwh': 0, 'gas_41_gwh': 30203, 'nuc_41_gwh': 13844, 're_de_41_gwh': 34125, 'tot_41_gwh': 98241},
    7: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 291, 'fut_gas': 4649, 'fut_cc': 1127, 'fut_ct': 3523, 'fut_wind': 235, 'fut_solar': 491, 'fut_pvs': 2027, 'fut_storage': 925, 'fut_microgrid': 282, 'coal_32_38_gwh': 29252, 'gas_41_gwh': 32896, 'nuc_41_gwh': 11407, 're_de_41_gwh': 33127, 'tot_41_gwh': 98050},
    8: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 0, 'fut_gas': 4978, 'fut_cc': 1127, 'fut_ct': 3852, 'fut_wind': 165, 'fut_solar': 566, 'fut_pvs': 2027, 'fut_storage': 979, 'fut_microgrid': 282, 'coal_32_38_gwh': 0, 'gas_41_gwh': 33747, 'nuc_41_gwh': 8876, 're_de_41_gwh': 35133, 'tot_41_gwh': 98160},
    9: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 0, 'fut_gas': 4978, 'fut_cc': 1127, 'fut_ct': 3852, 'fut_wind': 235, 'fut_solar': 513, 'fut_pvs': 2027, 'fut_storage': 861, 'fut_microgrid': 282, 'coal_32_38_gwh': 29098, 'gas_41_gwh': 34558, 'nuc_41_gwh': 8876, 're_de_41_gwh': 33706, 'tot_41_gwh': 97963},
    10: {'peak_2041': 17542, 'res_2041': 1933, 'fut_smr': 485, 'fut_gas': 6763, 'fut_cc': 2253, 'fut_ct': 4510, 'fut_wind': 196, 'fut_solar': 476, 'fut_pvs': 2504, 'fut_storage': 889, 'fut_microgrid': 282, 'coal_32_38_gwh': 29159, 'gas_41_gwh': 47615, 'nuc_41_gwh': 13175, 're_de_41_gwh': 34360, 'tot_41_gwh': 117003},
    11: {'peak_2041': 12353, 'res_2041': 1497, 'fut_smr': 0, 'fut_gas': 2251, 'fut_cc': 0, 'fut_ct': 2251, 'fut_wind': 99, 'fut_solar': 425, 'fut_pvs': 2027, 'fut_storage': 785, 'fut_microgrid': 282, 'coal_32_38_gwh': 29200, 'gas_41_gwh': 19671, 'nuc_41_gwh': 8957, 're_de_41_gwh': 28943, 'tot_41_gwh': 76025},
    12: {'peak_2041': 15186, 'res_2041': 1014, 'fut_smr': 0, 'fut_gas': 4320, 'fut_cc': 1127, 'fut_ct': 3193, 'fut_wind': 189, 'fut_solar': 527, 'fut_pvs': 2027, 'fut_storage': 920, 'fut_microgrid': 282, 'coal_32_38_gwh': 29264, 'gas_41_gwh': 33930, 'nuc_41_gwh': 8957, 're_de_41_gwh': 33795, 'tot_41_gwh': 98159},
    13: {'peak_2041': 15186, 'res_2041': 1673, 'fut_smr': 1254, 'fut_gas': 3991, 'fut_cc': 1127, 'fut_ct': 2864, 'fut_wind': 190, 'fut_solar': 443, 'fut_pvs': 2027, 'fut_storage': 863, 'fut_microgrid': 282, 'coal_32_38_gwh': 29321, 'gas_41_gwh': 29485, 'nuc_41_gwh': 17272, 're_de_41_gwh': 32198, 'tot_41_gwh': 99230},
}

# Table 3-7 (p. 46): Overnight capital costs (2026$/kW)
TABLE_3_7_CAPEX = {
    "Advanced Large Nuclear": 6312,
    "Small Modular Reactor (SMR)": 8873,
    "Large Frame Combustion Turbine": 1394,
    "1x1 Combined Cycle": 2512,
    "BESS 6-Hr": 2299,
    "BESS 8-Hr": 2955,
    "Solar Single Axis Tracking": 1410,
    "Land-Based Wind": 1482,
}

# Table 6-2 (p. 92): Printed PVRR ($M) and 2041 Average System Generation Cost ($/MWh)
TABLE_6_2_PVRR = [56132, 82340, 55141, 59054, 58099, 59221, 57316, 55278, 54652, 63070, 46855, 53922, 55537]
TABLE_6_2_COST_2041 = [109, 212, 108, 122, 125, 124, 120, 106, 106, 107, 109, 105, 113]

# Table 6-3 (p. 120): Constrained Transmission PVRR comparison ($M)
TABLE_6_3 = {
    "preferred": (53648, 1493, 55141),
    "constrained": (54139, 1397, 55537),
    "printed_diff": (491, -95, 396),
}

# Chapter 6 additional sensitivities (p. 122)
SCENARIO_14_PIPELINE = {
    "forced_outage_rate_pct": 10,
    "no_pipeline_outage_ue_gwh": 0.0,
    "one_day_mttr_ue_gwh": 20.45,
    "four_day_mttr_ue_gwh": 135.24,
    "gas_storage_1day_ue_gwh": 0.0,
    "gas_storage_4day_ue_gwh": 13.98,
}
SCENARIO_15_NUCLEAR = {
    "occ_reduction_pct": 60,
    "threshold_occ_kw": 3198,
    "threshold_build_kw": 7153,
}


def run_audit() -> None:
    pvrrs = REV_SUM["(2026-2041)"]
    assert pvrrs == TABLE_6_2_PVRR, "F.1(B)(1) CPW must match Table 6-2 PVRR"

    # 1. Exact year-end discounting verification (t = 1..16 at 7.18% WACC) across all 13 scenarios
    disc_diffs = []
    for i in range(13):
        calc = sum(REV_SUM[str(2026 + t)][i] / ((1.0 + WACC) ** (t + 1)) for t in range(16))
        diff = calc - pvrrs[i]
        disc_diffs.append(diff)
        assert abs(diff) < 1.5, f"Discounting mismatch for {SCENARIOS[i]}: {diff:+.2f}"

    # 2. Component CPW reconciliation across all 13 F.1(B)(1) sub-tables
    for sid in range(1, 14):
        c = COMP_CPW[sid]
        assert abs(sum(c[0:5]) - c[5]) <= 1, f"GenSub mismatch for #{sid}"
        assert abs((c[6] + c[7]) - c[8]) <= 1, f"PurSub mismatch for #{sid}"
        assert abs((c[5] + c[8] + c[9] + c[10] + c[11] + c[12]) - c[13]) <= 1, f"Total mismatch for #{sid}"
        assert c[13] == pvrrs[sid - 1], f"Sub-table total mismatch vs summary for #{sid}"

    # 3. Four Corners 2031->2038 extension pairs: cost, CO2 (metric + short), gas burn, water
    fc_pairs = [
        ("Base (#1 vs #3)", 0, 2),
        ("High Fuel (#4 vs #5)", 3, 4),
        ("High Gas Capex (#6 vs #7)", 5, 6),
        ("Low Clean Capex (#8 vs #9)", 7, 8),
    ]
    print("=== 1. FOUR CORNERS EXTENSION (2031 -> 2038) ACROSS ALL FOUR SENSITIVITY PAIRS ===")
    for label, i_exit, i_ext in fc_pairs:
        dpvrr = pvrrs[i_exit] - pvrrs[i_ext]
        pct = 100.0 * dpvrr / pvrrs[i_exit]
        dco2_t = sum(CO2_METRIC_TONS[y][i_ext] - CO2_METRIC_TONS[y][i_exit] for y in YEARS)
        dco2_mt = dco2_t / 1e6
        dco2_31_38 = sum(CO2_METRIC_TONS[str(y)][i_ext] - CO2_METRIC_TONS[str(y)][i_exit] for y in range(2031, 2039)) / 1e6
        dco2_39_41 = sum(CO2_METRIC_TONS[str(y)][i_ext] - CO2_METRIC_TONS[str(y)][i_exit] for y in range(2039, 2042)) / 1e6
        pv_dco2_mt = sum(
            (CO2_METRIC_TONS[str(2026 + t)][i_ext] - CO2_METRIC_TONS[str(2026 + t)][i_exit]) / ((1.0 + WACC) ** (t + 1))
            for t in range(16)
        ) / 1e6
        dgas = sum(GAS_BCF[y][i_ext] - GAS_BCF[y][i_exit] for y in YEARS)
        dwat = sum(WATER_AF[y][i_ext] - WATER_AF[y][i_exit] for y in YEARS)
        raw_mt = dpvrr / dco2_mt
        raw_st = raw_mt * SHORT_PER_METRIC_PRICE
        pv_mt = dpvrr / pv_dco2_mt
        pv_st = pv_mt * SHORT_PER_METRIC_PRICE

        assert dpvrr > 0 and dco2_mt > 27.0 and dgas > 0 and dwat > 25_000, f"Unexpected sign in {label}"
        print(
            f"  {label:<27}: dPVRR(Exit-Ext)=+${dpvrr:,d}M ({pct:.2f}%) | "
            f"dCO2={dco2_mt:.3f} Mt metric ({dco2_mt * METRIC_TO_SHORT_TON:.3f}M short; "
            f"2031-38={dco2_31_38:.3f}, 2039-41={dco2_39_41:.3f}) | "
            f"raw=${raw_mt:.2f}/t (${raw_st:.2f}/st), PV@7.18%=${pv_mt:.2f}/t (${pv_st:.2f}/st) | "
            f"dGas(Ext-Exit)={dgas:+.1f} BCF | dWater={dwat:+,d} AF | "
            f"2041 $/MWh: Exit={AVG_COST_2041[i_exit]:.1f} vs Ext={AVG_COST_2041[i_ext]:.1f}"
        )

    # Specific exact checks on Base pair (#1 vs #3) and Low Clean pair (#8 vs #9) and High Fuel (#4 vs #5)
    assert pvrrs[0] - pvrrs[2] == 991
    assert sum(CO2_METRIC_TONS[y][2] - CO2_METRIC_TONS[y][0] for y in YEARS) == 30_272_717
    assert round(sum(GAS_BCF[y][2] - GAS_BCF[y][0] for y in YEARS), 1) == 45.3
    assert sum(WATER_AF[y][2] - WATER_AF[y][0] for y in YEARS) == 82_584
    assert F1A_2041[1]["fut_gas"] == F1A_2041[3]["fut_gas"] == 4978
    assert F1A_2041[1]["fut_cc"] == F1A_2041[3]["fut_cc"] == 1127
    assert F1A_2041[1]["fut_ct"] == F1A_2041[3]["fut_ct"] == 3852
    assert F1A_2041[3]["coal_32_38_gwh"] == 29_269
    assert pvrrs[7] - pvrrs[8] == 626
    assert AVG_COST_2041[3] < AVG_COST_2041[4]  # High Fuel 2041: #4 ($121.7) cheaper than #5 ($124.8)
    assert REV_SUM["2041"][4] - REV_SUM["2041"][3] == 237  # #5 is +$237M/yr costlier than #4 in 2041

    # Base #3 vs #1 component bridge
    c1, c3 = COMP_CPW[1], COMP_CPW[3]
    assert (c3[0] - c1[0], c3[4] - c1[4], c3[1] - c1[1], c3[2] - c1[2], c3[8] - c1[8]) == (-1331, -583, 711, 110, 119)

    # 4. #12 Greater Regional Market Benefit (WRAP) vs #3 Preferred
    wrap_savings = pvrrs[2] - pvrrs[11]
    assert wrap_savings == 1219 and wrap_savings > (pvrrs[0] - pvrrs[2])
    wrap_gas_cut = F1A_2041[3]["fut_gas"] - F1A_2041[12]["fut_gas"]
    assert wrap_gas_cut == 658
    wrap_res_cut = F1A_2041[3]["res_2041"] - F1A_2041[12]["res_2041"]
    assert wrap_res_cut == 659
    wrap_dco2 = sum(CO2_METRIC_TONS[y][11] - CO2_METRIC_TONS[y][2] for y in YEARS) / 1e6

    # 5. #11 Low Load Growth vs #3 Preferred: gas build cut vs sunk pipeline reservation
    low_load_gas_cut = F1A_2041[3]["fut_gas"] - F1A_2041[11]["fut_gas"]
    low_load_gas_cut_pct = 100.0 * low_load_gas_cut / F1A_2041[3]["fut_gas"]
    assert low_load_gas_cut == 2727 and F1A_2041[11]["fut_cc"] == 0
    assert COMP_CPW[11][10] == COMP_CPW[3][10] == 2530  # Gas Transport CPW unchanged at $2,530M
    assert COMP_CPW[3][10] - COMP_CPW[2][10] == 1650    # Incremental Desert Southwest pipeline CPW vs existing $880M
    low_load_2041_co2_cut_pct = 100.0 * (CO2_METRIC_TONS["2041"][2] - CO2_METRIC_TONS["2041"][10]) / CO2_METRIC_TONS["2041"][2]
    low_load_2041_gas_cut_pct = 100.0 * (GAS_BCF["2041"][2] - GAS_BCF["2041"][10]) / GAS_BCF["2041"][2]
    assert AVG_COST_2041[10] > AVG_COST_2041[2]  # 108.9 > 107.9 $/MWh

    # 6. Absolute CO2 trajectory vs APS 2050 carbon-neutral framing
    pref_co2_26_to_37_pct = 100.0 * (CO2_METRIC_TONS["2037"][2] - CO2_METRIC_TONS["2026"][2]) / CO2_METRIC_TONS["2026"][2]
    pref_co2_26_to_41_pct = 100.0 * (CO2_METRIC_TONS["2041"][2] - CO2_METRIC_TONS["2026"][2]) / CO2_METRIC_TONS["2026"][2]
    high_co2_26_to_41_pct = 100.0 * (CO2_METRIC_TONS["2041"][9] - CO2_METRIC_TONS["2026"][9]) / CO2_METRIC_TONS["2026"][9]

    # 7. #2 No New Gas Pipeline vs #1 Base decomposition
    c2 = COMP_CPW[2]
    assert pvrrs[1] - pvrrs[0] == 26_208
    assert c2[0] - c1[0] == 17_042
    assert c2[4] - c1[4] == 10_676
    assert c2[3] - c1[3] == 3_833
    assert c2[1] - c1[1] == -2_859
    assert c2[10] - c1[10] == -1_650
    assert F1A_2041[1]["peak_2041"] - F1A_2041[2]["peak_2041"] == 1_104
    no_pipe_dco2_mt = sum(CO2_METRIC_TONS[y][0] - CO2_METRIC_TONS[y][1] for y in YEARS) / 1e6

    # 8. #13 Constrained Transmission & Footnote 6-3 nuclear OCC understatement across 7 scenarios
    smr_scenarios = [sid for sid in range(1, 14) if F1A_2041[sid]["fut_smr"] > 0]
    assert smr_scenarios == [2, 4, 5, 6, 7, 10, 13]
    implied_modeled_occ = SCENARIO_15_NUCLEAR["threshold_occ_kw"] / (1.0 - SCENARIO_15_NUCLEAR["occ_reduction_pct"] / 100.0)
    assert abs(implied_modeled_occ - 7995.0) < 1e-6
    occ_gap = TABLE_3_7_CAPEX["Small Modular Reactor (SMR)"] - implied_modeled_occ
    occ_gap_below_pct = 100.0 * occ_gap / TABLE_3_7_CAPEX["Small Modular Reactor (SMR)"]
    occ_gap_above_pct = 100.0 * occ_gap / implied_modeled_occ
    c13_dco2_mt = sum(CO2_METRIC_TONS[y][2] - CO2_METRIC_TONS[y][12] for y in YEARS) / 1e6
    assert pvrrs[12] - pvrrs[2] == 396
    assert TABLE_6_3["constrained"][0] + TABLE_6_3["constrained"][1] == 55536  # printed total is 55537 ($1M rounding)
    assert TABLE_6_3["constrained"][1] - TABLE_6_3["preferred"][1] == -96     # printed diff is -95 ($1M rounding)

    # 9. Gas price & gas capex exposure on Preferred #3
    hi_fuel_delta = pvrrs[4] - pvrrs[2]
    hi_capex_delta = pvrrs[6] - pvrrs[2]
    lo_clean_delta = pvrrs[8] - pvrrs[2]
    assert (hi_fuel_delta, hi_capex_delta, lo_clean_delta) == (2958, 2175, -489)
    hi_fuel_dco2 = sum(CO2_METRIC_TONS[y][4] - CO2_METRIC_TONS[y][2] for y in YEARS) / 1e6
    hi_fuel_dgas = sum(GAS_BCF[y][4] - GAS_BCF[y][2] for y in YEARS)

    print("\n=== 2. KEY PORTFOLIO & STRUCTURAL CHECKS ===")
    print(f"  Year-end 7.18% WACC discounting max |diff| across all 13 scenarios: ${max(abs(x) for x in disc_diffs):.2f}M")
    print(f"  Preferred #3 CO2 trajectory (metric): 2026={CO2_METRIC_TONS['2026'][2]/1e6:.2f} -> 2037={CO2_METRIC_TONS['2037'][2]/1e6:.2f} (+{pref_co2_26_to_37_pct:.1f}%) -> 2041={CO2_METRIC_TONS['2041'][2]/1e6:.2f} Mt (+{pref_co2_26_to_41_pct:.1f}%)")
    print(f"  High Load #10 CO2 trajectory (metric): 2026={CO2_METRIC_TONS['2026'][9]/1e6:.2f} -> 2041={CO2_METRIC_TONS['2041'][9]/1e6:.2f} Mt (+{high_co2_26_to_41_pct:.1f}%)")
    print(f"  #12 WRAP vs #3 Preferred: dPVRR=-${wrap_savings:,d}M (exceeds FC2038's $991M savings by ${wrap_savings-991}M), -{wrap_gas_cut} MW accredited gas CT, dCO2={wrap_dco2:+.3f} Mt")
    print(f"  #11 Low Load vs #3 Preferred: dPVRR=-${pvrrs[2]-pvrrs[10]:,d}M, Future Gas -{low_load_gas_cut:,d} MW (-{low_load_gas_cut_pct:.1f}%; CC 1,127->0 MW), 2041 Gas -{low_load_2041_gas_cut_pct:.1f}%, 2041 CO2 -{low_load_2041_co2_cut_pct:.1f}%, YET Gas Transport CPW unchanged at $2,530M ($377M/yr 2030-41; +$1,650M CPW / +$272M-$288M/yr vs #2 existing $880M CPW)")
    print(f"  #2 No Pipeline vs #1 Base: dPVRR=+${pvrrs[1]-pvrrs[0]:,d}M (Cap +$17,042M, NewTr +$10,676M [6.14x], FixFuel+OM +$3,833M, Fuel -$2,859M, GasTr -$1,650M), Peak -1,104 MW, dCO2=-{no_pipe_dco2_mt:.3f} Mt")
    print(f"  #5 High Fuel vs #3: +${hi_fuel_delta:,d}M PVRR, {hi_fuel_dgas:+.1f} BCF gas, {hi_fuel_dco2:+.3f} Mt CO2; #7 High Gas Capex vs #3: +${hi_capex_delta:,d}M; #9 Low Clean vs #3: -${abs(lo_clean_delta):,d}M")
    print(f"  #13 Constrained Trans vs #3: +$396M (+0.72%), +1,254 MW SMR / -988 MW Gas CT, -{c13_dco2_mt:.3f} Mt CO2 (${396/c13_dco2_mt:.2f}/t raw), +76,998 AF water")
    print(f"  Footnote 6-3 unescalated 2022$ nuclear OCC: selected in 7/13 scenarios {smr_scenarios}; Scen #15 implied OCC=${implied_modeled_occ:,.0f}/kW vs Table 3-7 SMR $8,873/kW (-${occ_gap:,.0f}/kW, -{occ_gap_below_pct:.1f}% below Table 3-7; Table 3-7 is +{occ_gap_above_pct:.1f}% higher)")
    print(f"  Scenario #14 Pipeline Reliability (2035, 10% FOR): 1-day MTTR={SCENARIO_14_PIPELINE['one_day_mttr_ue_gwh']} GWh UE, 4-day MTTR={SCENARIO_14_PIPELINE['four_day_mttr_ue_gwh']} GWh UE (vs 0.0 GWh benchmark)")
    print("\nALL APS STANDALONE ASSERTIONS PASSED.")


def verify_pdf(pdf_path: Path) -> None:
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    assert sha == EXPECTED_PDF_SHA256, f"PDF SHA-256 mismatch: {sha} != {EXPECTED_PDF_SHA256}"

    with tempfile.TemporaryDirectory() as tmpdir:
        txt_path = Path(tmpdir) / "aps_layout.txt"
        subprocess.run(["pdftotext", "-layout", str(pdf_path), str(txt_path)], check=True)
        lines = txt_path.read_text(encoding="utf-8", errors="replace").splitlines()
    full_text = "\n".join(lines)

    # Verify printed units & key prose statements
    assert "Annual Natural Gas Burns (BCF)" in full_text
    assert "Annual CO2 Emissions (Metric Tons)" in full_text
    assert "Annual Water Use (Acre-Feet)" in full_text
    assert "TABLE 6-2: RELIABILILTY AND COST METRICS ACROSS SCENARIOS" in full_text
    assert "had not been escalated" in full_text and "2022 dollars" in full_text
    assert "20.45 Gigawatt-hours" in full_text and "135.24 GWhs" in full_text and "13.98 GWhs" in full_text
    assert "$3,198/kW" in full_text and "$7,153/kW" in full_text

    # Verify #13 mislabeling ("Transmission Benefit") across Table of Attachments, F.1(A)(13), and F.1(B)(1) subtable
    tb_hits = [l for l in lines if "transmission benefit" in l.lower()]
    assert len(tb_hits) == 6, f"Expected 6 'Transmission Benefit' lines, found {len(tb_hits)}"

    # Parse and verify all 5 Attachment F.1(B) 13-column summary tables
    b_starts = {}
    for i, l in enumerate(lines, 1):
        for k in range(1, 6):
            if k not in b_starts and l.startswith(f"ATTACHMENT F.1(B)({k})"):
                b_starts[k] = i
    assert len(b_starts) == 5

    def parse_13col(start_1idx: int, as_int: bool) -> dict:
        out = {}
        for idx in range(start_1idx - 1, min(start_1idx + 55, len(lines))):
            s = lines[idx].strip()
            m = re.match(r"^(20\d\d|\(2026-2041\))\s+(.*)$", s)
            if m:
                toks = re.findall(r"-?\d[\d,]*(?:\.\d+)?", m.group(2))
                if len(toks) == 13:
                    out[m.group(1)] = [int(x.replace(",", "")) if as_int else float(x.replace(",", "")) for x in toks]
        return out

    pdf_rev = parse_13col(b_starts[1], as_int=True)
    pdf_avg = parse_13col(b_starts[2], as_int=False)
    pdf_gas = parse_13col(b_starts[3], as_int=False)
    pdf_co2 = parse_13col(b_starts[4], as_int=True)
    pdf_wat = parse_13col(b_starts[5], as_int=True)

    assert pdf_rev == REV_SUM, "F.1(B)(1) summary mismatch vs PDF"
    assert pdf_avg["2041"] == AVG_COST_2041, "F.1(B)(2) 2041 avg cost mismatch vs PDF"
    assert pdf_gas == GAS_BCF, "F.1(B)(3) gas burns mismatch vs PDF"
    assert pdf_co2 == CO2_METRIC_TONS, "F.1(B)(4) CO2 metric tons mismatch vs PDF"
    assert pdf_wat == WATER_AF, "F.1(B)(5) water acre-feet mismatch vs PDF"

    # Also verify Column #13 header mislabeling in F.1(B)(1)-(5) ("Transmission" + "Benefit (FC" + "2038)")
    for k in range(1, 6):
        hdr_block = " ".join(lines[b_starts[k] : b_starts[k] + 14])
        assert "#13" in hdr_block and "Transmission" in hdr_block and "Benefit (FC" in hdr_block

    # Parse and verify all 13 F.1(B)(1) component CPW sub-tables
    pages = [i for i, l in enumerate(lines, 1) if l.startswith("ATTACHMENT F.1(B)(1):")]
    assert len(pages) == 14
    for idx, p in enumerate(pages[1:], 1):
        found = None
        for j in range(p, min(p + 60, len(lines))):
            if "CPW@" in lines[j]:
                for k in range(j, min(j + 5, len(lines))):
                    cands = re.findall(r"-?\d[\d,]*", lines[k])
                    if len(cands) == 15:
                        found = [int(x.replace(",", "")) for x in cands]
                        break
                break
        assert found == COMP_CPW[idx], f"F.1(B)(1) subtable #{idx} CPW mismatch vs PDF"

    # Verify #11 Low Load annual Gas Transport ($85M in 2026-29, $377M in 2030-41) and #2 No Pipeline existing transport
    p2 = pages[2]
    exp_gt2 = [85, 85, 85, 85, 89, 92, 101, 101, 102, 102, 103, 103, 103, 104, 104, 105]
    p11 = pages[11]
    for i_yr, yr in enumerate(range(2026, 2042)):
        expected_gt11 = 85 if yr <= 2029 else 377
        for label_p, page_start, expected_gt in [("#2", p2, exp_gt2[i_yr]), ("#11", p11, expected_gt11)]:
            matched = False
            for j in range(page_start, min(page_start + 50, len(lines))):
                s = lines[j].strip()
                if s.startswith(f"{yr} "):
                    toks = [int(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*", s)]
                    assert len(toks) == 16 and toks[11] == expected_gt, f"{label_p} GasTr mismatch in {yr}: {toks}"
                    matched = True
                    break
            assert matched, f"Missing year {yr} in {label_p} subtable"
    # Verify incremental 2030-41 pipeline delta (#11 - #2) is +$272M..+$288M/yr and discounts to +$1,650M CPW
    inc_30_41 = [377 - x for x in exp_gt2[4:]]
    assert min(inc_30_41) == 272 and max(inc_30_41) == 288
    inc_cpw = sum(inc_30_41[k] / ((1.0 + WACC) ** (k + 5)) for k in range(12))
    assert abs(inc_cpw - 1650.0) < 3.0, f"Incremental pipeline CPW mismatch: {inc_cpw:.2f}"

    # Parse and verify all 13 F.1(A) L&R and Energy Mix tables
    a_starts = []
    for i, l in enumerate(lines, 1):
        m = re.match(r"^ATTACHMENT F\.1\(A\)\((\d+)\):\s+(.*)$", l.strip())
        if m and "(CONTINUED)" not in l:
            a_starts.append((int(m.group(1)), i))
    assert len(a_starts) == 13
    for sid, ln in a_starts:
        lr = {}
        for j in range(ln, min(ln + 65, len(lines))):
            s = lines[j].strip()
            m = re.match(r"^(\d+)\s+([A-Za-z0-9 /'\-\(\)&+]+?)\s{2,}([\d,\s\-]+)$", s)
            if m:
                nums = [int(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*", m.group(3))]
                if len(nums) == 16:
                    lr[int(m.group(1))] = nums
        c_start = next(j for j in range(ln, ln + 90) if "(CONTINUED)" in lines[j] and "F.1(A)" in lines[j])
        en = {}
        for j in range(c_start, min(c_start + 40, len(lines))):
            s = lines[j].strip()
            if "INTEGRATED" in s:
                continue
            m = re.match(r"^(20\d\d)\s+([0-9,\s\.%]+)$", s)
            if m:
                en[int(m.group(1))] = [int(t.replace(",", "")) for t in m.group(2).split()[:7]]
        exp = F1A_2041[sid]
        got = {
            "peak_2041": lr[2][-1],
            "res_2041": lr[3][-1],
            "fut_smr": lr[32][-1],
            "fut_gas": lr[33][-1],
            "fut_cc": lr[34][-1],
            "fut_ct": lr[35][-1],
            "fut_wind": lr[38][-1],
            "fut_solar": lr[39][-1],
            "fut_pvs": lr[41][-1],
            "fut_storage": lr[42][-1],
            "fut_microgrid": lr[43][-1],
            "coal_32_38_gwh": sum(en[y][1] for y in range(2032, 2039)),
            "gas_41_gwh": en[2041][2],
            "nuc_41_gwh": en[2041][0],
            "re_de_41_gwh": en[2041][3],
            "tot_41_gwh": en[2041][6],
        }
        assert got == exp, f"F.1(A)({sid}) mismatch vs PDF: {got} != {exp}"

    # Verify Table 3-7 overnight costs and Table 6-3 exact rows
    for val in TABLE_3_7_CAPEX.values():
        assert f"${val:,d}" in full_text, f"Missing Table 3-7 value ${val:,d}"
    assert "$53,648" in full_text and "$54,139" in full_text and "+$491" in full_text and "-$95" in full_text and "+$396" in full_text
    assert "7.18%" in full_text and "47.70%" in full_text and "52.30%" in full_text

    print(f"PDF VERIFICATION PASSED (SHA-256 {sha[:12]}..., all F.1(A), F.1(B)(1)-(5), component CPWs, Table 3-7, Table 6-2/6-3, Footnote 6-3, Scen #14/#15 matched verbatim).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit APS 2026 Integrated Resource Plan tables.")
    parser.add_argument("--verify-pdf", type=Path, help="Verify embedded constants directly against 2026_IRP_PUBLIC_FINAL.pdf")
    args = parser.parse_args()
    run_audit()
    if args.verify_pdf is not None:
        verify_pdf(args.verify_pdf)
    return 0


if __name__ == "__main__":
    sys.exit(main())
