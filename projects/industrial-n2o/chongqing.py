"""Chongqing's carbon market and the N2O of its adipic acid plant; satellite sources near the credited Shenma plant.

python3 -I chongqing.py [figureS3.png from https://arxiv.org/html/2610.07542]
The optional figure needs Pillow. Sources for every input are in CHONGQING.md.
"""
import sys
from math import cos, hypot, radians

GWP = 273                              # used by the satellite paper
PRICE = 35.86                          # CNY, 2025 average secondary market price (ICAP)
LIMIT = 100_000                        # t CO2e, most that a surplus or shortfall can count (2024 and 2025 plans)
MARKET = 161e6                         # t CO2e, all 2025 allowances
CAPACITY = (1_355_000, 1_500_000)      # t adipic acid a year, two company figures
PER_TONNE = (0.220, 0.291)             # t N2O formed per t, the three credited Chinese plants (china_adipic.py)
UNIT_OUTPUT, UNIT_N2O = 180_000, 46_200  # company: output served and N2O destroyed a year by one unit

rate = lambda capacity, ef: capacity * ef / 8760
print("Company's own N2O per tonne of product: %.0f kg" % (1000 * UNIT_N2O / UNIT_OUTPUT))
low, high = rate(CAPACITY[0], PER_TONNE[0]), rate(CAPACITY[1], PER_TONNE[1])
print("Whole plant, full output, no treatment: %.0f-%.0f t N2O an hour" % (low, high))
two = 2 * UNIT_OUTPUT
print("Same, with two units destroying all N2O from %d t: %.0f-%.0f t an hour (%.0f-%.0f%% of output treated)" % (
    two, rate(CAPACITY[0] - two, PER_TONNE[0]), rate(CAPACITY[1] - two, PER_TONNE[1]),
    100 * two / CAPACITY[1], 100 * two / CAPACITY[0]))
for name, q in {"Tanager-1, 1 Sep 2026": (55.6, 35.9, 75.0), "EMIT, 28 Apr 2024": (59.9, 54.7, 66.3)}.items():
    print(name, "%.1f (%.1f-%.1f) t an hour; if constant all year %.0f (%.0f-%.0f) Mt CO2e" % (
        *q, *(x * 8760 * GWP / 1e6 for x in q)))
print("Untreated plant, Mt CO2e a year: %.0f-%.0f; all 2025 allowances: %.0f" % (
    low * 8760 * GWP / 1e6, high * 8760 * GWP / 1e6, MARKET / 1e6))
cut = UNIT_N2O * GWP
print("One unit destroys %.1f Mt CO2e a year, %.0f%% of all allowances" % (cut / 1e6, 100 * cut / MARKET))
print("Allowance gain from that cut: 0 (allowance = verified emissions)")
print("Most a company could gain or owe under the limit: CNY %.1f million a year (%d t of N2O)" % (LIMIT * PRICE / 1e6, LIMIT / GWP))

# Shenma, Pingdingshan: N2O formed on lines 3-4 over the 159-day first period
print("Shenma lines 3-4 formed %.1f t N2O an hour on average" % ((6966 + 6241) / 159 / 24))
if len(sys.argv) > 1:
    from PIL import Image
    im = Image.open(sys.argv[1]).convert("RGB")
    px = im.load()
    bar = [x for x in range(14, 200) if min(px[x, 651]) > 250]
    scale = bar[-1] - bar[0] + 1       # pixels per km, from the scale bar
    lat0, lon0, cx, cy = 33.706, 113.404, 337.5, 338.0
    km_lon = 111.32 * cos(radians(lat0))
    plant = ((113.382140 - lon0) * km_lon, (33.733013 - lat0) * 110.9)   # verifier's coordinates
    for name, (x0, x1, y0, y1) in {"north": (165, 215, 118, 172), "south": (452, 502, 514, 568)}.items():
        pts = [(x, y) for x in range(x0, x1) for y in range(y0, y1) if sum(px[x, y]) > 600]
        east = (sum(p[0] for p in pts) / len(pts) - cx) / scale
        north = (cy - sum(p[1] for p in pts) / len(pts)) / scale
        print("%s source: %.1f km from the credited plant's coordinates" % (name, hypot(east - plant[0], north - plant[1])))
