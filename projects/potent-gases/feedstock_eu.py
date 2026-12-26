"""Arithmetic behind FEEDSTOCK_EU.md. Run: python3 -I feedstock_eu.py

  python3 -I feedstock_eu.py tracer <data_subset.csv>
      A check of the Dordrecht figures on the study's own public air data
      (Rust and others 2024, https://doi.org/10.5281/zenodo.11208168, file data_subset.csv;
      not stored here: the file asks users to acknowledge its providers). The tracer HFC-161
      was released at a known rate; a gas that rides the same plume is emitted at
      rate x (its excess / the tracer's excess) x (its molar mass / the tracer's).

Quantities marked (chart) were read by pixel count from the EU's March 2025
letter (Figures 1, 3 and 4) and scaled so that the 2023 HCFC-22 bar equals the
figure printed in its Table 1. Treat use as good to about 1 kt. The loss scale
rests on one bar 40 pixels tall and reads about 4% high for tall bars: a second
check against the axis gridlines gives 163 t for 2012, not 168. Years 2017 and
2018 (about 79 and 82 kt of use) were read by the second check and by eye.
"""
import csv, statistics, sys


def tracer(path):
    mass = {"HFC-23": 70.01, "HCFC-22": 86.47, "PFC-318": 200.03, "HFC-161": 48.06}
    lod = 0.015                                   # the file's value for "tracer not detected", ppt
    rows, hdr = [], None
    for r in csv.reader(open(path, encoding="utf8", errors="replace")):
        if r and r[0].startswith("dd/mm/yyyy"):
            hdr = r
        elif hdr and r and r[0].strip():
            try:
                rows.append({hdr[i]: float(r[i]) for i in range(6, len(hdr)) if r[i] != ""})
            except ValueError:
                pass
    print(f"{len(rows)} samples at the Cabauw tower; tracer release rates {sorted(set(r['flow'] for r in rows))} t/yr")
    absent = [r for r in rows if r["HFC-161"] <= lod]
    made = 47 / 0.0019                            # t of HCFC-22 a year implied by the published HFC-23 figures
    for gas in ("HCFC-22", "HFC-23", "PFC-318"):
        bg = statistics.median(r[gas] for r in absent)           # level when the tracer is absent
        for least in (0.1, 0.3, 1.0):                            # ppt of tracer needed to count a sample
            sel = [r for r in rows if r["HFC-161"] > least and r["flow"] > 0]
            est = (sum(max(r[gas] - bg, 0) for r in sel) / sum(r["HFC-161"] / r["flow"] for r in sel)
                   * mass[gas] / mass["HFC-161"])
            print(f"  {gas}: ratio of summed excesses, tracer above {least} ppt, {len(sel)} samples: {est:.1f} t/yr"
                  f" = {100 * est / made:.3f}% of about {made:,.0f} t of HCFC-22")
        sel = [r for r in rows if r["flow"] > 0.1]               # straight-line fit, all samples with a release
        xs = [max(r["HFC-161"] - lod, 0) / r["flow"] for r in sel]
        ys = [r[gas] for r in sel]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        syy = sum((y - my) ** 2 for y in ys)
        print(f"  {gas}: slope of a straight-line fit, {len(sel)} samples: {sxy / sxx * mass[gas] / mass['HFC-161']:.1f} t/yr"
              f" (correlation {sxy / (sxx * syy) ** 0.5:.2f})")
    print("Published, as the campaign group's table gives it: HCFC-22 62 (44-76) t/yr, HFC-23 47 (36-55) t/yr")
    print("World averages for comparison: PFC-318 0.31% of HCFC-22 made for feedstock (Muhle and others 2022);")
    print(f"   HFC-23 14,200 t in 2023, {100 * 14_200 / 1_175_000:.1f}% of the 1,175 kt of HCFC-22 reported for all uses"
          f" (science panel, September 2025); against Dordrecht's 0.19%: {14_200 / 1_175_000 / 0.0019:.1f} times")
    print("A second check tried seven other methods: HCFC-22 50-64, HFC-23 36-39, PFC-318 2.5-2.9 t/yr (FEEDSTOCK_EU_VERIFY.md).")
    print("One event with the tracer off (24 June, 40 ppt of PFC-318) is outside this method; see pfc318.py.")


if len(sys.argv) == 3 and sys.argv[1] == "tracer":
    tracer(sys.argv[2])
    sys.exit(0)

P36, PLOW, R03 = 0.036, 0.015, 0.0003  # panel likely, panel low end, EU firms
P31, P12 = 0.031, 0.012                 # production plus conversion, without 0.5% (0.3-1.2%) for shipping

# EU letter, Table 1: ozone-weighted tonnes, HCFC-22 to TFE, 2023 (ODP 0.055)
makeup, lost = 3022.437 / 0.055, 0.917 / 0.055
print(f"HCFC-22 to TFE 2023: {makeup:,.0f} t used, {lost:.1f} t reported lost = {lost/makeup:.2%};"
      f" at 3.6%: {makeup*P36:,.0f} t")
print(f"All uses 2023, ozone-weighted: {21.151/28360.555:.3%} (the letter's 1.03% is a simple mean)")

# pixel scales
use_kt = makeup / 1000 / 157      # Fig 3A
em_t = lost / 40                  # Fig 3C
f1_kt = 368 * use_kt / 345        # Fig 1A, same 2023 total
f1_t = 113 * em_t / 105           # Fig 1C, same 2023 total
gwp_mt = makeup * 1960 / 1e6 / 320  # Fig 4
for y, u, e in ((2012, 203, 403), (2013, 204, 319), (2019, 208, 8), (2020, 171, 46),
                (2021, 197, 40), (2022, 200, 72)):
    print(f"HCFC-22 to TFE {y} (chart): {u*use_kt:.0f} kt used, {e*em_t:.0f} t lost = {e*em_t/(u*use_kt*1000):.3%}")

print("\nDordrecht, HCFC-22, air estimate for the whole site 62 (44-76) t/yr, 2022")
prod = 62 / 0.0025
print(f"  production implied by 62 t and 0.25%: {prod:,.0f} t; by HFC-23, 47 t and 0.19%: {47/0.0019:,.0f} t")
print(f"  at 0.03%: {prod*R03:.0f} t; 1.5%: {prod*PLOW:.0f} t; 3.6%: {prod*P36:.0f} t")
print(f"  like for like, an integrated site: 3.1%: {prod*P31:.0f} t; low end 1.2%: {prod*P12:.0f} t;"
      f" 3.1% / 0.25% = {P31/0.0025:.0f} times")
print(f"  air / reported: {62/22.11:.1f} (2021), {62/18.66:.1f} (2022); range {44/22.11:.1f}-{76/18.66:.1f}")
print(f"  HFC-23 air / reported: {47/17.4:.1f} (2021), {47/10.4:.1f} (2022)")

print("\nHCFC-142b, central and western Europe, air, all sources: 0.53 (0.36-0.70) kt/yr, 2013")
hi = 275 * f1_kt - 204 * use_kt           # HCFCs other than HCFC-22
hi2 = 223 * gwp_mt / 2.3                  # ceiling from the CO2e chart
tca = 46 * f1_kt * 100.5 / 133.4          # most that methyl chloroform could make
print(f"  EU feedstock use (chart): about {hi:.0f} kt; ceiling from the CO2e chart {hi2:.0f} kt")
print(f"  at 3.6%: {hi*P36:.2f} kt; at 0.03%: {hi*1000*R03:.0f} t; air total / use: "
      f"{0.36/hi:.1%} - {0.53/hi:.1%} - {0.70/hi:.1%}")
print(f"  if only {tca:.0f} kt was made in the EU: {0.025*tca + 0.011*hi:.2f} kt expected at the panel's factors")

print("\nHCFC-22, same study and area: 3.1 (1.7-4.5) kt/yr, all sources")
print(f"  3.6% of use in 2013: {204*use_kt*P36:.1f} kt")

print("\nCarbon tetrachloride, Europe, air: 2.27 +- 0.82 kt (2012), 1.54 +- 0.49 kt (2014)")
for y, px, a, r in ((2012, 81, 2.272, 24), (2014, 79, 1.538, 17)):
    u = px * f1_kt
    print(f"  {y}: use {u:.0f} kt (chart), reported lost {r*f1_t:.0f} t; at 3.6% {u*P36:.1f} kt; air / use {a/u:.1%}")

print("\nMethyl chloroform, southeastern France 2012: air 0.20 +- 0.06 kt")
u = 52 * f1_kt
print(f"  EU feedstock use at most {u:.0f} kt (chart); 0.20 kt is at least {0.20/u:.1%} of it; "
      f"air / register: 2011 {0.18/0.044:.1f}, 2007-09 {(0.28+0.27+0.25)/(0.084+0.061+0.047):.1f}")

print("\nPFC-318, north-western Europe 2013-17, air: 26 +- 13 t/yr")
u = sum((204, 219, 216, 214, 224)) / 5 * use_kt
print(f"  EU HCFC-22 to TFE, mean 2013-17 (chart): {u:.0f} kt; at the world factor 0.3%: {u*3:.0f} t;"
      f" 26 +- 13 t is {13/u/10:.3f}% - {26/u/10:.3f}% - {39/u/10:.3f}% of that use")

print("\nHFC-23, north-western Europe 2023: air 1.3 +- 0.5 or 1.1 +- 0.4, inventories 0.1 Mt CO2e")
print(f"  in tonnes (GWP 12,400): {1.3e6/12400:.0f}, {1.1e6/12400:.0f}, {0.1e6/12400:.0f}")
print(f"\nUS carbon tetrachloride 2008-12: {4.0/0.06:.0f} times the inventory")
