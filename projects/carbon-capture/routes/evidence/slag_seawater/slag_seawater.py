#!/usr/bin/env python3
"""Published slag / lime seawater numbers, converted to eq of alkalinity per kg.

Writes measurements.csv, sources.csv and ledger.csv next to this file and prints
every derived number used in README.md. Standard library only, no network.
Tags: S read in an opened source, D derived here, A assumed, U unverified, N sibling note.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Study yardstick (tests S1, challenge attempt 4): 0.4 t CO2/t at 0.85 mol/eq.
STUDY_EQ = 0.4e6 / 44.01 / 0.85 / 1000          # eq per kg slag, = "100 % reaction"


def cao_mgo_eq(cao_pct, mgo_pct):
    return 2 * (cao_pct * 10 / 56.08 + mgo_pct * 10 / 40.30)


def ca_mg_eq(ca_mg_g, mg_mg_g):
    return 2 * (ca_mg_g / 40.08 + mg_mg_g / 24.31)


def seawater_ta(ph, dic=2.1e-3):
    """Total alkalinity (mol/kg) at fixed DIC; about S 33, 20 C (constants assumed)."""
    h = 10 ** -ph
    k1, k2, kb, kw, bt = 10 ** -5.89, 10 ** -9.03, 10 ** -9.28, 10 ** -13.3, 4.0e-4
    den = h * h + k1 * h + k1 * k2
    return dic * (k1 * h + 2 * k1 * k2) / den + bt * kb / (kb + h) + kw / h - h


# ---- Takeuchi 2015 flow reactor: 2 cm converter slag -----------------------------
Q_M3_S, SLAG_KG, PH_OUT = 0.83e-5, 1.0, 8.57
rates = {}
for ph_in in (8.2, 8.25, 8.3):
    dta = seawater_ta(PH_OUT) - seawater_ta(ph_in)
    rates[ph_in] = Q_M3_S * 1025 * dta * 3600 / SLAG_KG          # eq per kg per hour
r6 = {k: 6 * v for k, v in rates.items()}
f_cao_eq = 2 * 36.5 / 56.08                                      # 3.65 % free CaO

# ---- size scaling from 0.125 mm grains (1 week to plateau) to 20 mm ---------------
T_FINE_D, D_FINE, D_GRAV, T_D = 7.0, 0.125, 20.0, 30.0
ratio = D_GRAV / D_FINE
x_surface = 1 - (1 - min(1, T_D / (T_FINE_D * ratio))) ** 3      # surface-controlled core
tau = T_D / (T_FINE_D * ratio ** 2)                              # product-layer diffusion


def diffusion_x(t_over_total):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        x = (lo + hi) / 2
        if 1 - 3 * (1 - x) ** (2 / 3) + 2 * (1 - x) < t_over_total:
            lo = x
        else:
            hi = x
    return lo


x_diff = diffusion_x(tau)

# ---- measurements -----------------------------------------------------------------
COLS = ["material", "slag_type", "grain_size", "solid_to_water", "water", "duration",
        "released", "eq_alk_per_kg", "share_of_study_yield", "share_of_Ca_Mg_content",
        "pH", "secondary_precipitation", "source", "locator", "tag"]
rows = []


def add(material, typ, size, sw, water, dur, released, eq, content, ph, prec, src, loc, tag):
    rows.append([material, typ, size, sw, water, dur, released,
                 "" if eq is None else f"{eq:.3g}",
                 "" if eq is None or typ.startswith("lime") else f"{eq / STUDY_EQ:.0%}",
                 "" if eq is None or not content else f"{eq / content:.0%}",
                 ph, prec, src, loc, tag])


bof_content = ca_mg_eq(387, 62)      # Mg: midpoint of the 43-81 mg/g range given [A]
eaf_content = ca_mg_eq(338, 62)
add("steel slag", "BOF", "50-200 um ring milled", "3.9-38 mg/kg", "natural seawater, 21 C",
    "plateau about 7 d; held 28 d", "12.72 mmol/g", 12.72, bof_content, "not reported",
    "none seen in 28 d", "moras2024", "sec. 4.1", "S/D")
add("steel slag", "EAF", "50-200 um ring milled", "4.5-45 mg/kg", "natural seawater, 21 C",
    "plateau about 7 d; held 28 d", "11.18 mmol/g", 11.18, eaf_content, "not reported",
    "none seen in 28 d", "moras2024", "sec. 4.1", "S/D")
add("iron slag", "BF", "50-200 um ring milled", "607 mg/kg", "natural seawater, 21 C", "28 d",
    "about +230 umol/kg", 230 / 606.61, ca_mg_eq(227, 62), "", "TA dip d7-14; authors doubt CaCO3",
    "moras2024", "sec. 3.3, Fig. 2", "S/D")
add("steel slag", "BOF", "150-250 um", "38 mg/L (2 g per 53 L)", "natural seawater with plankton, 13.5 C",
    "6 d", "TA 2259 to 2522 umol/kg", (2522 - 2259) / 38, None, "mean pH_T higher than control", "not reported",
    "guo2024", "sec. 3.2", "D on S")
add("steel slag", "BOF", "150-250 um", "38 mg/L", "natural seawater with plankton, 13.5 C", "22 d",
    "+361 umol/kg", 361 / 38, None, "8.31 on d23", "not reported", "guo2024", "abstract, sec. 3.2", "D on S")
add("steel slag", "BOF", "<44 um", "2 mg/L", "natural surface seawater, 19 deck incubations", "48 h",
    "8 mmol/g (+16 umol/kg)", 8.0, None, "", "not reported", "guo2025", "results, Fig. 2a", "S")
content_t = cao_mgo_eq(44.4, 5.88)
add("steel slag", "converter", "13-26 mm (mean 21.7)", "1 kg per 5 L, seawater renewed every 10 min",
    "natural seawater, stirred", "per 6 h at the first-hour rate", "pH 8.57 in outflow",
    r6[8.25], content_t, "8.57 (from about 8.25)", "not reported", "takeuchi2015",
    "Table 3 run 1, Figs. 5-6", "D on S,A")
add("iron and steel slag", "mostly BF, weathered coastal", "<4 mm crushed", "90 g, 10 L/kg",
    "natural seawater", "24 h", "Ca not usable (seawater background not stated as removed)",
    None, None, "about 9", "not reported", "macdonald2024", "Figs. 6-7", "S")
for dose, got, final, note in ((250, 200, 200, "none in 47 d"), (500, 410, -540, "runaway CaCO3")):
    add(f"CaO, +{dose} umol/kg target", "lime", "<63 um", "", "filtered natural seawater", "47 d",
        f"peak +{got}, end {final:+d} umol/kg", None, None, "", note, "moras2022", "sec. 3.2", "S")
for dose, got, end, note in ((250, 220, "+210", "none"), (500, 440, "about -420", "runaway CaCO3")):
    add(f"Ca(OH)2, +{dose} umol/kg target", "lime", "<63 um", "", "filtered natural seawater",
        "about 6 weeks", f"peak +{got}, end {end} umol/kg", None, None, "", note, "moras2022", "sec. 3.3", "S")
add("Ca(OH)2 +500 diluted 1:1 after 10 min to 1 week", "lime", "<63 um", "", "seawater", "29 d",
    "stable at +230 (+205 if diluted after 1 week) umol/kg", None, None, "", "stopped by dilution", "moras2022", "sec. 3.5.1", "S")
add("Ca(OH)2 +2000 diluted 1:7 after 10 min or 1 h / 1 d or 1 week", "lime", "<63 um", "", "seawater", "48 d",
    "+240 / -160 to -190 umol/kg", None, None, "", "stopped only if diluted within 1 h", "moras2022", "sec. 3.5.2", "S")
# ---- added by the independent check: Matsuda 2019, 44-day lump-slag test
RHO = 3300                                                       # kg/m3, assumed
BUF = (seawater_ta(8.57) - seawater_ta(8.25)) / (10 ** -5.43 - 10 ** -5.75)   # eq per mol free OH
fresh = {}
for name, k0, d, frac in (("slag 1, 12-30 mm", 7.06e-9, .0167, (.03, .10, .19)),
                          ("slag 2, 9.5-12 mm", 6.39e-9, .0113, (.11, .24, .38))):
    r0 = k0 * 10 ** 1.4 * 6 / (RHO * d) * BUF * 86400            # eq/kg/day in the stirred batch test
    fresh[name] = (r0, frac)
    add("steel slag", "converter", name.split(", ")[1], "0.5 m deep bed under flowing seawater (0.02 m/s)",
        "natural seawater", "44 d; then 6 h batch", f"rate after 44 d = {frac[0]}-{frac[2]} of fresh ({r0:.2f} eq/kg/day fresh)",
        None, None, "downstream pH equal to inlet after 20 h", "Mg(OH)2 with CaCO3 crust, 0.15-0.45 m deep",
        "matsuda2019", "Figs. 4, 5, 7, 8, 14", "S; rate D on S,A")


def write(name, head, data):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(data)


write("measurements.csv", COLS, rows)

M = "https://"
src = [
    ("moras2024", "www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/pdf", "full text", "opened"),
    ("guo2024", "bg.copernicus.org/articles/21/2335/2024/bg-21-2335-2024.pdf", "text extraction: methods, results", "opened"),
    ("guo2025", "www.nature.com/articles/s43247-025-02248-7", "text extraction: abstract, results, methods lines", "opened"),
    ("takeuchi2015", "www.jstage.jst.go.jp/article/isijinternational/55/10/55_ISIJINT-2015-137/_pdf", "full text", "opened"),
    ("matsuda2019", "www.jstage.jst.go.jp/article/tetsutohagane/105/4/105_TETSU-2018-092/_pdf", "full text (Japanese), figures viewed; added by the check", "opened"),
    ("li2024", "www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1380651/pdf", "eq. 4, Bond index 29.75 kWh/t (basalt), costs by size; added by the check", "opened"),
    ("tongli", "cementl.com/solution/ground-granulated-blast-furnace-steel-slag-grinding-mill", "vendor kWh/t for granulated blast-furnace slag (fetch summary); added by the check", "opened"),
    ("lp4_8", "wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/LCLPDocuments/LP.4(8).pdf", "2013 amendment, Article 6bis and Annex 4; added by the check", "opened"),
    ("opiniojuris", "opiniojuris.org/2026/11/19/what-the-london-convention-and-protocols-new-assessment-frameworks-mean-for-marine-geoengineering-governance/", "amendment not in force (fetch summary); added by the check", "opened"),
    ("rawlins2008", "onemine.org/documents/grindability-study-of-steelmaking-slag-for-size-by-size-recovery-of-free-metal", "Bond index of steel slags; 403", "could_not_open"),
    ("jsm2020", "core.ac.uk/download/322384479.pdf", "packed-bed slag in seawater; 403", "could_not_open"),
    ("tamaki2013", "www.jstage.jst.go.jp/article/tetsutohagane/99/11/99_676/_article", "batch test on lump slag; server error 500", "could_not_open"),
    ("kato2016", "link.springer.com/article/10.1007/s40831-016-0107-z", "abstract only (paywalled)", "opened"),
    ("macdonald2024", "link.springer.com/content/pdf/10.1007/s11356-024-33897-4.pdf", "text extraction, Fig. 7", "opened"),
    ("yang2021", "www.jstage.jst.go.jp/article/matertrans/62/8/62_MT-M2020346/_pdf", "abstract and pH text; synthetic slags", "opened"),
    ("moras2022", "bg.copernicus.org/articles/19/3537/2022/bg-19-3537-2022.pdf", "text extraction: abstract, methods, results", "opened"),
    ("hartmann2023", "bg.copernicus.org/articles/20/781/2023/bg-20-781-2023.pdf", "abstract and selected lines", "opened"),
    ("he2023", "bg.copernicus.org/articles/20/27/2023/bg-20-27-2023.pdf", "abstract", "opened"),
    ("nippon109_03", "www.nipponsteel.com/en/tech/report/nssmc/pdf/109-03.pdf", "steelmaker report, port and marine use", "opened"),
    ("jsa2025", "hbw1004a2drq.smartrelease.jp/cms/wp-content/themes/original/pdf/booklet-slag-en_2025.pdf", "Japanese slag statistics; 401", "could_not_open"),
    ("posco", "newsroom.posco.com/en/posco-uses-steel-slag-to-create-a-sea-forest-and-save-the-marine-ecosystem-2/", "page opened, no tonnage in its text; count 7,654 from search excerpt", "opened"),
    ("lp2006", "www.epa.gov/sites/default/files/2015-10/documents/lpamended2006.pdf", "Article 1.4", "opened"),
    ("lc2023", "wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/2023%20STATEMENT%20ON%20MARINE%20GEOENGINEERING.pdf", "full statement", "opened"),
    ("imo2026", "www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx", "press release, 9 Oct 2026 (fetch summary)", "opened"),
    ("epa_locness", "epa.gov/ocean-dumping/loc-ness-project-overview-and-permitting-status", "permit page (fetch summary)", "opened"),
    ("gasworld_stives", "www.gasworld.com/story/uk-ocean-carbon-capture-trial-scrapped-over-viability-concerns/2154523.article", "UK trial status; 403", "could_not_open"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"],
      [[k, M + u, w, "2026-12-31", s] for k, u, w, s in src])

write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
                     "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
                     "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
                     "source_keys", "tag"],
      [["slag on tidal shore", "input only: share of 10.7 eq/kg: first year central 5 %, favorable 20 %; ten years central 15 %, favorable 50 %; land analog 3.6 %", "assumed", "", "", "",
        "", "", "A", "", "", "costs not recomputed", "unmeasured reaction extent of gravel slag", "takeuchi2015;matsuda2019", "A"],
       ["slag in cooling water", "input only: slag milled to about 40 um, share of 10.7 eq/kg within days: central 65 %, favorable 100 %; outfall unmeasured",
        "lab, assumed for an outfall", "", "", "", "", "", "A", "", "", "costs not recomputed", "residence time and settling unmeasured",
        "moras2024;guo2024;guo2025;li2024", "A on S"]])

print(f"study yardstick 0.4 t/t = {STUDY_EQ:.2f} eq/kg; 1.75 eq/kg = {1.75 / STUDY_EQ:.0%}; "
      f"30 % = {0.3 * STUDY_EQ:.2f}; 3.6 % = {0.036 * STUDY_EQ:.2f}; 7.0 = {7 / STUDY_EQ:.0%}")
print(f"Moras Ca+Mg content: BOF {ca_mg_eq(387, 43):.1f}-{ca_mg_eq(387, 81):.1f}, "
      f"EAF {ca_mg_eq(338, 43):.1f}-{ca_mg_eq(338, 81):.1f} eq/kg; released 12.0 = "
      f"{12.72 / ca_mg_eq(387, 81):.0%}-{12.72 / ca_mg_eq(387, 43):.0%} (BOF)")
for k in rates:
    print(f"gravel flow reactor, inlet pH {k}: dTA {1e6 * (seawater_ta(PH_OUT) - seawater_ta(k)):.0f} umol/kg, "
          f"{rates[k] * 1000:.1f} meq/kg/h, {r6[k]:.3f} eq/kg in 6 h, {rates[k] * 24:.2f} eq/kg/day")
print(f"free-lime ceiling at 3.65 % CaO: {f_cao_eq:.2f} eq/kg")
print(f"size ratio {ratio:.0f}; 30 d reaction: surface control {x_surface:.0%} = {x_surface * STUDY_EQ:.2f} eq/kg; "
      f"diffusion control {x_diff:.1%} = {x_diff * STUDY_EQ:.2f} eq/kg")

# ================= independent check: extra derivations =================
print("\n-- independent check --")
for cap, name in ((243, "BOF, mean minus 1 SD"), (243, "EAF, mean minus 1 SD")):
    rel = 12.72 if name.startswith("BOF") else 11.18
    print(f"Moras {name}: Ca alone {ca_mg_eq(cap, 0):.1f}, with Mg 43 mg/g {ca_mg_eq(cap, 43):.1f} eq/kg; released {rel} = {rel / ca_mg_eq(cap, 43):.0%}")
for name, (r0, fr) in fresh.items():
    print(f"Matsuda {name}: fresh {r0:.2f} eq/kg/day; after 44 d {r0 * fr[0]:.3f}-{r0 * fr[2]:.3f}; "
          f"30 d if one fresh day then aged rate: {r0 * (1 + 29 * fr[0]):.1f}-{r0 * (1 + 29 * fr[2]):.1f} eq/kg")
print(f"free-lime ceiling, slags 1 and 2 (4.2, 4.6 %): {2 * 42 / 56.08:.1f}, {2 * 46 / 56.08:.1f} eq/kg")
print(f"Matsuda bed, slag 1, release over the first day (about 600 min at keff0, read off Fig. 7): {2.0 / 7.06 * fresh['slag 1, 12-30 mm'][0] * 600 / 1440:.2f} eq/kg")
det = (seawater_ta(8.06) - seawater_ta(8.05)) * .02 * .12 * .2 * 1025 * 86400 * 44 / (.15 * .10 * .5 * 1800)
print(f"Matsuda channel: a steady 0.01 pH rise for 44 d would hide {det:.1f} eq/kg (bulk density 1.8 t/m3 assumed)")
for d in (5, 20, 40):
    r = d / D_FINE
    out = []
    for t in (30, 365, 3650):
        out.append(f"{t} d {diffusion_x(min(1, t / (7 * r * r))):.0%}-{1 - (1 - min(1, t / (7 * r))) ** 3:.0%}")
    print(f"scaling, {d} mm, diffusion to surface control: " + "; ".join(out))


def shore_cost(x):              # challenge.py shore(): $1.31/t slag, 0.4 t/t, 10 % overhead, net 0.95; $3.72 = monitoring at 1 Mt/y
    return 1.31 / .4 / x * 1.1 / .95 + 3.72


print("shore $/net t, haul and monitoring only: " + ", ".join(f"{x:.1%} {shore_cost(x):.0f}" for x in (.036, .05, .15, .2, .3, .5, 1)))
for p80 in (200, 100, 40, 20):
    w = 10 * 29.75 * (p80 ** -.5 - 20000 ** -.5)
    print(f"grinding 20 mm to P80 {p80} um: {w:.0f} kWh/t, ${w * .08:.2f}/t slag, per gross t CO2 ${w * .08 / .4:.1f} at 100 %, "
          f"${w * .08 / .26:.1f} at 65 %; emissions at 0.4 kg/kWh {w * .4 / 260:.0%} of gross at 65 %")
for um in (100, 40, 20):        # Ferguson-Church settling, slag 3,400 kg/m3
    dm, g = um * 1e-6, 9.81 * (3400 / 1025 - 1)
    ws = g * dm * dm / (18 * 1.05e-6 + math.sqrt(.75 * g * dm ** 3))
    print(f"settling {um} um: {ws * 1000:.1f} mm/s, 10 m in {10 / ws / 3600:.1f} h; Rouse number at 1 cm/s shear velocity {ws / .004:.1f}")
print(f"seawater per t slag fully reacted: {STUDY_EQ / 5e-4:.0f} t at +500, {STUDY_EQ / 2.5e-4:.0f} t at +250 umol/kg; per t CO2 {STUDY_EQ / 5e-4 / .4:.0f}, {STUDY_EQ / 2.5e-4 / .4:.0f}")
print("shore, 0.1 m layer, metres of seawater exchanged per tide to stay at +250: " + ", ".join(f"{x:.0%}/y {180 * STUDY_EQ * x / (250e-6 * 1025) / 705:.1f}" for x in (.05, .2, 1)))
