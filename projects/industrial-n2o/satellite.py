"""Plausibility check of the N2O rates in arXiv 2610.07542v1. Inputs are explained in SATELLITE.md.

python3 -I satellite.py               every number in the note except the image check (standard library)
python3 -I satellite.py IMAGE_DIR     adds the image check (needs numpy, scipy, Pillow). IMAGE_DIR holds
                                      the output of: pdfimages -png 2610.07542v1.pdf IMAGE_DIR/x
"""
import csv
import sys
from math import atan2, ceil, cos, degrees, hypot, log, radians
from pathlib import Path

HOURS = 8760
GWPS = (265, 273)                 # AR5, AR6
WORLD = 58.4e9                    # t CO2e in 2025 with land use, UNEP Emissions Gap Report 2026 (search results only)
FORM = (0.220, 0.300)             # t N2O per t adipic acid: lowest credited Chinese plant; IPCC default
NATIONAL = 2_570_000              # t adipic acid made in China in 2025 (search results only)
# capacity t/y; output range t/y; N2O stated as treated or recovered t/y (low, high)
SITES = {
    "Chongqing": dict(cap=1_355_000, out=(1_355_000 * 1.0076,) * 2, treated=(46_200, 2 * 46_200)),
    "Dezhou": dict(cap=526_600, out=(526_600 * 0.8996,) * 2, treated=(20_530, 20_530)),
    "Taiyuan": dict(cap=140_000, out=(70_000, 140_000), treated=(0, 0)),   # output unknown: 50-100% assumed
}

# Wind at the N2O source at the pass: speed m/s, direction it blows from. How each was read is in SATELLITE.md.
# "preprint" is printed in the paper. ERA5: nearest cell and hour. IFS: nearest cell of the 9 km model, mean speed of
# three hours. GFS: nearest 0.25 degree cell, forecast from 00 UTC for the nearest hour. Pairs are 10 m, 100 m.
WINDS = {
    "Chongqing 1 Sep 2026": dict(rate=55.6, preprint=1.77, form="Chongqing",
                                 ERA5=(1.79, 2.34, 81), IFS=(3.2685, 4.3148, 305), GFS=(0.86, 1.04, 153)),
    "Chongqing 28 Apr 2024": dict(rate=59.9, preprint=2.06, form=1_287_000,
                                  ERA5=(2.08, 2.76, 130), IFS=(0.7037, 0.7037, 279), GFS=(1.56, 2.14, 151)),
    "Dezhou 9 Aug 2026": dict(rate=19.6, preprint=4.08, form="Dezhou",
                              ERA5=(4.06, 5.26, 50), IFS=(4.3981, 5.7963, 47), GFS=(5.81, 7.16, 56)),
    "Taiyuan 26 Jul 2026": dict(rate=2.15, preprint=1.38, form="Taiyuan",
                                ERA5=(1.36, 1.66, 103), IFS=(1.9352, 2.3796, 90), GFS=(3.39, 3.96, 60)),
}
# IFS 9 km, 10 m, mean of three hourly speeds at the cell nearest each CO2 plume, read by us from Open-Meteo's store
IFS_AT_CO2 = {"tan20260811t045135c47s4001-A": 2.3241, "tan20260825t045038c00s4001-A": 2.2222,
              "tan20260901t045008c31s4001-A": 3.2685, "tan20260908t044957c49s4001-A": 0.6667,
              "tan20260809t043614c40s4001-A": 4.3981, "tan20260809t043614c40s4001-B": 4.3981,
              "tan20260809t043614c40s4001-C": 4.6019, "tan20260809t043614c40s4001-E": 4.6019}
# direction each CO2 plume points, from its marked origin: to the middle of the mask, and along the mask's long axis
CO2_HEADS = {"tan20260811t045135c47s4001-A": (70, 63), "tan20260825t045038c00s4001-A": (32, 23),
             "tan20260901t045008c31s4001-A": (65, 79), "tan20260908t044957c49s4001-A": (25, 29),
             "tan20260809t043614c40s4001-A": (221, 215), "tan20260809t043614c40s4001-B": (236, 243)}


def eq(tonnes):
    """Mt CO2e at both GWPs and share of world emissions at 273."""
    return "%.0f / %.0f Mt CO2e, %.3f%%" % (*(tonnes * g / 1e6 for g in GWPS), 100 * tonnes * 273 / WORLD)


def bearing(x0, y0, x1, y1):      # picture coordinates, y down; direction of travel from north
    return degrees(atan2(x1 - x0, y0 - y1)) % 360


def main():
    rows = list(csv.DictReader(open(Path(__file__).with_name("satellite_passes.csv"), encoding="utf-8")))
    rates = {}
    for r in rows:
        if r["rate_t_per_h"] and r["instrument"] == "Tanager-1":
            rates[r["site"]] = [float(r[k]) for k in ("rate_t_per_h", "low_t_per_h", "high_t_per_h")]
    print("Tanager-1 rates:", rates)

    print("\n1. The paper's total")
    mid, low, high = (sum(v[i] for v in rates.values()) for i in range(3))
    q = [sum((v[0] - v[i]) ** 2 for v in rates.values()) ** 0.5 for i in (1, 2)]
    print("Sum %.2f t/h, held all year %.3f Mt N2O: %s" % (mid, mid * HOURS / 1e6, eq(mid * HOURS)))
    print("All three low ends or all three high ends: %.2f-%.2f Mt" % (low * HOURS / 1e6, high * HOURS / 1e6))
    print("Independent errors: %.2f-%.2f Mt" % ((mid - q[0]) * HOURS / 1e6, (mid + q[1]) * HOURS / 1e6))
    print("Coal plants %.1f; million cars %.1f" % (mid * HOURS * 273 / 3.79e6, mid * HOURS * 273 / 4.29 / 1e6))
    print("Chongqing share of the sum %.0f%%" % (100 * rates["Chongqing"][0] / mid))
    print("All China 2025 output would form %.2f-%.2f Mt N2O" % tuple(NATIONAL * f / 1e6 for f in FORM))

    print("The three sites at full capacity would form at most %.2f Mt" % (sum(d["cap"] for d in SITES.values()) * FORM[1] / 1e6))
    print("\n2. Rates against formation without treatment, spread over the year (t/h)")
    for s, d in SITES.items():
        full = [d["cap"] * f / HOURS for f in FORM]
        real = [d["out"][0] * FORM[0] / HOURS, d["out"][1] * FORM[1] / HOURS]
        v = rates[s]
        print("%s: capacity %.1f-%.1f; output %.1f-%.1f; measured %.2f (%.2f-%.2f) = %.0f%%-%.0f%% of full output" % (
            s, *full, *real, *v, 100 * v[0] / full[1], 100 * v[0] / full[0]))

    print("\n3. Annual scenarios, kt N2O, low-high")
    total = {k: [0, 0, 0] for k in "ABCD"}
    for s, d in SITES.items():
        v = rates[s]
        formed = [d["out"][0] * FORM[0], d["out"][1] * FORM[1]]
        sc = {"A": [x * HOURS for x in (v[1], v[0], v[2])],
              "B": [v[0] * HOURS * u for u in (0.64, 0.82, 1.0)],
              "C": [formed[0], sum(formed) / 2, formed[1]]}
        few, many = d["treated"]
        sc["D"] = [sc["C"][0] - many, sc["C"][1] - (few + many) / 2, sc["C"][2] - few]
        for k, x in sc.items():
            total[k] = [a + b for a, b in zip(total[k], x)]
            print("%-9s %s %s  low: %s; high: %s" % (s, k, "/".join("%.0f" % (y / 1e3) for y in x), eq(x[0]), eq(x[2])))
    for k, x in total.items():
        print("%-9s %s %s  low: %s; mid: %s; high: %s" % (
            "SUM", k, "/".join("%.0f" % (y / 1e3) for y in x), eq(x[0]), eq(x[1]), eq(x[2])))
    print("A rate held all year (low, central, high); B central rate x 64/82/100% of hours;")
    print("C formation at reported output, nothing treated; D the same minus stated treatment")

    print("\n4. What a pass would have to see, t/h, at the output above")
    for s, d in SITES.items():
        f = [d["out"][0] * FORM[0] / HOURS, d["out"][1] * FORM[1] / HOURS]
        print("%s: 90%% treated %.2f-%.2f; 99%% %.2f-%.2f; 5 kg/t limit %.2f-%.2f" % (
            s, *(x * r for r in (0.1, 0.01) for x in f), *(o * 0.005 / HOURS for o in d["out"])))
    print("One Chongqing unit bypassed: %.1f t/h" % (46_200 / HOURS))
    for sd in (0.008, 0.014):     # scene noise read off Figures 1 and S3, mol per m2
        for wind in (1.4, 3.0):
            n, length = 25, 5 * 30 * 2 ** 0.5     # smallest 5 x 5 pixel plume at 5 standard deviations
            print("Rough floor, noise %.3f, wind %.1f m/s: %.1f t/h" % (
                sd, wind, wind * 3600 / length * n * 900 * 5 * sd * 44.013e-6))
    for n in (5, 10, 30):
        print("%d clear passes, all low: high emissions could still fill %.0f%% of the time (95%% confidence)" % (
            n, 100 * (1 - 0.05 ** (1 / n))))
    print("Passes needed to bring that to 5%%: %d; to 10%%: %d" % (ceil(log(0.05) / log(0.95)), ceil(log(0.05) / log(0.90))))
    print("Uniform prior, 10 passes: %.0f%% (Jeffreys prior gives about 17%%)" % (100 * (1 - 0.05 ** (1 / 11))))
    print("Passes for 5%% if each misses venting 30%% of the time: %d" % ceil(log(0.05) / log(1 - 0.05 * 0.7)))

    print("\n5. Wind arrow against plume direction (degrees, read off the figures by eye)")
    # A second check, mass-weighted from the pictures, got 40-50 (Tanager) and about 90 (EMIT) at Chongqing.
    for name, arrow, plume in (
            ("Taiyuan, Tanager-1", (762, 87, 670, 66), (400, 411, 100, 430)),
            ("Dezhou, Tanager-1", (1571, 43, 1497, 107), (1220, 418, 1000, 640)),
            ("Chongqing, Tanager-1", (775, 69, 682, 82), (440, 425, 200, 690)),
            ("Chongqing, EMIT", (813, 371, 783, 347), (510, 635, 330, 900))):
        a, p = bearing(*arrow), bearing(*plume)
        print("%s: wind towards %.0f, plume towards %.0f, difference %.0f" % (name, a, p, abs((a - p + 180) % 360 - 180)))

    print("\n6. Pingdingshan sources read off Figure S3 (41 pixels per km, centre 339.5, 387.5)")
    plant = (33.733013, 113.382140)
    for name, x, y in (("north", 256, 279), ("south", 418, 503)):
        lat = 33.706 + (387.5 - y) / 41 / 110.9
        lon = 113.404 + (x - 339.5) / 41 / (111.32 * cos(radians(33.706)))
        print("%s: %.3f N, %.3f E, %.1f km from the credited plant" % (name, lat, lon, hypot(
            (lat - plant[0]) * 110.9, (lon - plant[1]) * 111.32 * cos(radians(33.706)))))
    catalogue()
    if len(sys.argv) > 1:
        images(sys.argv[1])


def catalogue():
    """Numbers from the public Carbon Mapper catalogue, pulled 25 December 2026, 10:48-10:51 UTC."""
    rows = list(csv.DictReader(open(Path(__file__).with_name("catalogue_plumes.csv"), encoding="utf-8")))
    plumes = {r["name"]: r for r in rows if r["record"] == "plume"}
    turn = lambda a, b: abs((a - b + 180) % 360 - 180)
    print("\n8. Public scenes covering each N2O source")
    for site in dict.fromkeys(r["site"] for r in rows):
        for name, code in (("Tanager-1", "tan-1"), ("EMIT", "iss")):
            s = [r for r in rows if r["record"] == "scene" and r["site"] == site and r["platform"] == code]
            print("%s, %s: %d scenes, %d with a published plume of any gas; date (cloud %%): %s" % (
                site, name, len(s), sum(int(r["published_plumes_in_scene"]) > 0 for r in s),
                ", ".join("%s (%s)" % (r["time_utc"][:10], r["cloud_cover_pct"]) for r in s)))

    print("\n9. Catalogue wind against the IFS 9 km wind at 10 m")
    for n, w in IFS_AT_CO2.items():
        c = float(plumes[n]["wind_m_per_s"])
        print("%s sector %-4s catalogue %.4f, IFS %.4f, ratio %.4f" % (n, plumes[n]["sector"] or "none", c, w, c / w))
    for n, heads in CO2_HEADS.items():
        to = (float(plumes[n]["wind_from_degrees"]) + 180) % 360
        print("%s wind towards %.0f, CO2 plume towards %d-%d, difference %.0f-%.0f" % (
            n, to, min(heads), max(heads), *sorted(turn(to, h) for h in heads)))

    print("\n10. N2O rate if only the wind changes (t/h)")
    for name, d in WINDS.items():
        out = SITES[d["form"]]["out"] if isinstance(d["form"], str) else (d["form"],) * 2
        line = ["preprint %.2f m/s %.1f" % (d["preprint"], d["rate"])]
        for k in ("ERA5", "IFS", "GFS"):
            for h, u in zip((10, 100), d[k]):
                line.append("%s %d m %.2f m/s %.1f" % (k, h, u, d["rate"] * u / d["preprint"]))
        print("%s, can form %.1f-%.1f: %s" % (name, out[0] * FORM[0] / HOURS, out[1] * FORM[1] / HOURS, "; ".join(line)))
    for limit in (SITES["Chongqing"]["out"][0] * f / HOURS for f in FORM):
        print("Chongqing 1 Sep: wind at which the rate equals %.1f t/h is %.2f m/s" % (limit, 1.77 * limit / 55.6))

    print("\n11. CO2 at Chongqing, 1 September")
    r = plumes["tan20260901t045008c31s4001-A"]
    q, u = float(r["emission_kg_per_h"]) / 1000, float(r["wind_m_per_s"])
    for name, w in (("catalogue", u), ("IFS 100 m", 4.3148), ("IFS 10 m", 3.2685), ("ERA5 100 m", 2.34), ("preprint", 1.77)):
        print("%s %.2f m/s: %.0f t/h" % (name, w, q * w / u))
    # steam 3.48 GJ/t, feed water 0.92 GJ/t, boiler 90%, coal 0.0946 t CO2/GJ
    per = (3.48 - 0.92) / 0.90 * 0.0946
    print("Boilers of 6 x 220 + 440 t/h steam at full load: %.0f t/h (%.3f t per t steam)" % ((6 * 220 + 440) * per, per))
    print("Plant's own 2022 total spread over the year: %.0f t/h" % (2_426_326 / HOURS))


def images(folder):
    """Invert each published colour map to a column and redo the integrated mass enhancement."""
    import numpy as np
    from PIL import Image
    from scipy.ndimage import binary_dilation, label, median_filter
    from scipy.spatial.distance import pdist
    pic = lambda i: np.asarray(Image.open("%s/x-%03d.png" % (folder, i)).convert("RGB")).astype(int)
    print("\n7. Rates recomputed from the published pictures")
    for name, i, bar, km, wind in (("Taiyuan, Tanager-1", 0, 3, 2.99, 1.38), ("Dezhou, Tanager-1", 1, 3, 4, 4.08),
                                   ("Chongqing, Tanager-1", 2, 3, 8, 1.77), ("Chongqing, EMIT", 8, 9, 12, 2.06)):
        a, step, res = pic(i), 60 if "EMIT" in name else 30, []
        n = round(km * 1000 / step)
        ix = ((np.arange(n) + .5) * len(a) / n).astype(int)
        lut = pic(bar)
        lut = lut[len(lut) // 2]
        lut = lut[np.linspace(0, len(lut) - 1, 256).astype(int)]
        v = ((a[np.ix_(ix, ix)][:, :, None, :] - lut) ** 2).sum(-1).argmin(-1) / 255 * 0.4
        y, x = np.mgrid[:n, :n]
        near = (abs(x - n / 2) < 1000 / step) & (abs(y - n / 2) < 1000 / step)
        noise = np.percentile(v, 84.1)
        for k in (0.6, 0.8, 1, 1.3):          # noise is uncertain, so vary the threshold
            m = binary_dilation(median_filter(((v > 4 * noise * k) & near).astype(int), 5) > 0)
            lab, _ = label(m, np.ones((3, 3)))
            m = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])
            length = pdist(np.argwhere(m) * step).max() + step
            res.append(wind * 3600 / length * v[m].sum() * step ** 2 * 44.013e-6)
        print("%s: %.1f-%.1f t/h (noise %.3f mol/m2, %d cells at the top of the colour scale)" % (
            name, min(res), max(res), noise, (v > .395).sum()))

    print("\n12. Flow through strips across the plume, at the preprint's wind (t/h, background removed)")
    for name, i, bar, km, step, wind, to, wide, first, last in (
            ("Taiyuan, Tanager-1", 0, 3, 2.99, 30, 1.38, 279, 250, 250, 1500), ("Dezhou, Tanager-1", 1, 3, 4, 30, 4.08, 223, 250, 250, 2000),
            ("Chongqing, Tanager-1", 2, 3, 8, 30, 1.77, 216, 500, 500, 3500), ("Chongqing, EMIT", 8, 9, 12, 60, 2.06, 214, 1000, 1000, 6000)):
        a = pic(i)[::-1]                      # the embedded pictures are stored upside down
        n = round(km * 1000 / step)
        ix = ((np.arange(n) + .5) * len(a) / n).astype(int)
        lut = pic(bar)
        lut = lut[len(lut) // 2]
        lut = lut[np.linspace(0, len(lut) - 1, 256).astype(int)]
        v = ((a[np.ix_(ix, ix)][:, :, None, :] - lut) ** 2).sum(-1).argmin(-1) / 255 * 0.4
        x = (np.arange(n) + .5) * step - km * 500
        north, east = np.meshgrid(-x, x, indexing="ij")
        s, c = np.sin(np.radians(to)), np.cos(np.radians(to))
        along, across = east * s + north * c, east * c - north * s
        v = v - v[along < -190 * km].mean()
        flow = [v[(along >= b) & (along < b + wide) & (abs(across) < 220 * km)].sum()
                * step ** 2 * 44.013e-6 / wide * wind * 3600 for b in range(first, last, wide)]
        print("%s: mean %.1f, strips %s" % (name, sum(flow) / len(flow), " ".join("%.0f" % f for f in flow)))


if __name__ == "__main__":
    main()
