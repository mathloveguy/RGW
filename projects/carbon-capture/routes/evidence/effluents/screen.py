#!/usr/bin/env python3
"""Desk screen for large alkaline effluents (test E1). Writes sites.csv and sources.csv."""
import csv, pathlib

HERE = pathlib.Path(__file__).resolve().parent
KEQ_PER_T = 26.8          # study's factor: keq alkalinity per t CO2 (waters note)
KILL, NEED = 24_000, 180_000   # t CO2/y
M_NA2O_HALF, M_CAOH2_HALF, M_NAOH = 30.99, 37.05, 40.0   # g per equivalent

def t_co2(eq):
    return eq / (KEQ_PER_T * 1000)

def eq_year(m3_h, g_l, g_per_eq):
    return m3_h * 8760 * g_l * 1000 / g_per_eq

rows = []
def add(name, place, industry, flow_m3y, conc, eq_lo, eq_hi, now, source, locator, tag):
    rng = lambda a, b, f: f.format(a) if abs(a - b) < 1e-9 else f.format(a) + "-" + f.format(b)
    rows.append([name, place, industry, flow_m3y, conc,
                 rng(eq_lo / 1e6, eq_hi / 1e6, "{:.0f}") if eq_lo is not None else "",
                 rng(t_co2(eq_lo) / 1000, t_co2(eq_hi) / 1000, "{:.1f}") if eq_lo is not None else "",
                 now, source, locator, tag])

# Gardanne: two flow/concentration pairs from the BRGM review, plus its acid option
g130, g250 = eq_year(130, 7.7, M_NA2O_HALF), eq_year(250, 4.0, M_NA2O_HALF)
gmean = (100*4.7 + 22*3.3 + 8*28.7) * 8760 * 1000 / M_NA2O_HALF   # BRGM table 5 mean concentrations
acid_eq = 14600 * 1e6 / (98.08 / 2)        # t/y H2SO4 -> eq/y, taken as 100 % acid
add("Alteo Gardanne alumina (excess water)", "Gardanne, France; pipe to Cassidaigne canyon, Mediterranean",
    "alumina (Bayer)", "1.14-2.19 million", "4-7.7 g Na2O/L; pH 12-12.55", gmean, max(g130, g250),
    "CO2 injection chosen 2017, planned in service 2019 (about 6 kt CO2/y)",
    "brgm_gardanne; dreal_ap; jde_co2", "BRGM evaporation section and OPEX table; DREAL table p.3",
    "S (load D; low end uses mean Na2O, high end maximum; total Na2O includes carbonate and aluminate)")

# Solvay Rosignano: acid actually used in 2017 (permit decree DM 38/2022, PIC p.105), less acid used on brine sludge
M_HCL, M_CACO3_HALF = 36.46, 50.04
hcl_t = 110219.5 * 0.36 + 1279.9 * 0.33          # t/y of 100 % HCl
hcl_eq = hcl_t * 1e6 / M_HCL
sludge_lo, sludge_hi = (kt * 1e9 / M_CACO3_HALF for kt in (20, 30))   # solids destroyed, PIC p.51, taken as CaCO3 [A]
ros_lo, ros_hi = hcl_eq - sludge_hi, hcl_eq - sludge_lo
SODA_T = 684085                                    # t/y 2017, soda equivalent (PIC p.106, unit note p.384)
add("Solvay Rosignano soda ash (all HCl used: ceiling)", "Rosignano, Italy; Fosso Bianco to Mediterranean",
    "soda ash", "7.0-10.5 million (distiller liquor 800-1,200 m3/h)", "110,219.5 t HCl 36 % + 1,279.9 t HCl 33 % in 2017", hcl_eq, hcl_eq,
    "HCl doses the outfall to pH 5.5-9.5 and also dissolves brine-purification sludge", "mite_dm38; mite_ph",
    "DM 38/2022 PDF p.113 (PIC p.105); pH study s.3", "D from S; ceiling, includes acid spent on carbonate solids")
add("Solvay Rosignano soda ash (HCl left after sludge)", "Rosignano, Italy; Fosso Bianco to Mediterranean",
    "soda ash", "7.0-10.5 million", "as above less 20-30 kt/y solids destroyed, taken as CaCO3", ros_lo, ros_hi,
    "HCl neutralizes excess lime and other alkaline drains before the sea", "mite_dm38; mite_ph",
    "PIC pp.51, 105", "D on S and A (sludge figure is 2010 capacity; other small acid uses not removed)")

# Soda ash distiller waste: volume from reports, free lime assumed
for label, mt in (("Solvay soda ash plant, 0.6 Mt/y (class)", 0.6), ("Solvay soda ash complex, 3 Mt/y (class)", 3.0)):
    m3 = mt * 1e6 * 10
    add(label, "coastal and inland plants", "soda ash", f"{m3/1e6:.0f} million", "0.5-3 g/L free Ca(OH)2 [A]",
        m3 * 500 / M_CAOH2_HALF, m3 * 3000 / M_CAOH2_HALF,
        "discharged to water; Rosignano trims with HCl, others not checked",
        "esapa_readkong; search_volume", "BREF s.2.1.2.7 (small excess of lime); volume 10 m3/t", "A")

# Other classes: assumed flow and concentration of a large plant (eq/L)
classes = [  # name, industry, m3/y, eq/L low, high, conc text, today
    ("Carbide-lime clear water (class)", "acetylene/PVC", 2e6, 0.02, 0.046, "up to saturated Ca(OH)2", "mostly recycled [A]"),
    ("Kraft pulp mill soda losses (class)", "pulp and paper", 40e6, 0.002, 0.006, "diluted, mostly as salts", "acid or CO2 neutralisation where pH high [A]"),
    ("Textile mercerizing drains (class)", "textile", 0.3e6, 0.025, 0.25, "1-10 g/L NaOH", "caustic recovery, acid or CO2 [A]"),
    ("Bottle washing spent bath (class)", "beverage", 0.02e6, 0.25, 0.5, "10-20 g/L NaOH", "acid or CO2 [A]"),
    ("Concrete wash and tunnel drainage (class)", "construction", 1e6, 0.01, 0.05, "pH 11-12.5", "CO2 or acid [A]"),
    ("Steel slag yard leachate (class)", "steel", 2e6, 0.005, 0.03, "pH 10-12.5", "reused for quench or acid-dosed [A]"),
    ("Coal ash pond water (class)", "power", 10e6, 0.001, 0.01, "dilute", "settling, sometimes acid or CO2 [A]"),
]
classes += [
    ("Ethylene spent caustic, large complex (class)", "petrochemical", 18.2 * 8760, 0.25, 1.0, "1-4 wt% NaOH, snippet [U]", "wet air oxidation, then acid [U]"),
    ("Bauxite residue liquor, 4 Mt/y residue (class)", "alumina", 4e6, 0.327, 0.327, "12.2 kg CO2/t residue, waters note; per tonne, not m3", "seawater at QAL and Yarwun; acid not shown"),
]
for name, ind, m3, lo, hi, txt, now in classes:
    add(name, "not a named site", ind, f"{m3/1e6:g} million [A]", f"{lo}-{hi} eq/L ({txt}) [A]",
        m3 * 1000 * lo, m3 * 1000 * hi, now, "", "", "A")

add("Municipal and industrial DMR reporters (not screened)", "United States", "all", "", "", None, None,
    "unknown", "echo_api", "query limits and ignored parameter filter", "U")

with open(HERE / "sites.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("name place industry flow_m3_per_year concentration_or_pH base_load_million_eq_per_year "
               "co2_kt_per_year_at_26.8_keq_per_t fate_of_base_today source_keys locator evidence_tag".split())
    w.writerows(rows)

D = "2026-12-31"
sources = [
 ("brgm_gardanne","https://www.actu-environnement.com/media/pdf/news-24297-rapport-brgm.pdf","BRGM/RP-64161-FR: flows, Na2O table 5 (p.42), evaporation option, acid/CO2 OPEX table (p.149)","opened"),
 ("dreal_ap","https://www.georisques.gouv.fr/webappReport/ws/installations/document/8a8d18be64fae0bd0164faebafd3000c","DREAL report: pH table, 270 m3/h, CO2 pilot and choice","opened"),
 ("jde_co2","https://www.lejournaldesentreprises.com/article/alteo-construit-une-nouvelle-station-de-traitement-de-ses-eaux-residuelles-par-injection-de-c02-118789","about 6,000 t CO2/y, start expected 2019","opened"),
 ("thomas_abstract","https://groups.google.com/g/CarbonDioxideRemoval/c/aVs5Ig1jMe0","repost of abstract: 11-32 Mt CO2/y","opened"),
 ("thomas_paper","https://pubs.acs.org/doi/10.1021/acs.estlett.6c00081","full paper (HTTP 403)","could_not_open"),
 ("hereon","https://idw-online.de/en/news868462","press release: cement and steel wastewater now acid-neutralised; no site","opened"),
 ("esapa_readkong","https://www.readkong.com/page/ippc-bat-reference-document-large-volume-solid-inorganic-6828226","third-party copy of ESAPA soda ash BREF to s.2.1.2.7; wastewater table missing","opened"),
 ("search_volume","https://www.researchgate.net/publication/245167925_Cleaner_production_in_the_Solvay_Process_general_strategies_and_recent_developments","search snippet only: about 10 m3 distiller waste per t soda ash","could_not_open"),
 ("ifc_lvic","https://www.ifc.org/content/dam/ifc/doc/2000/2007-large-vol-inorganic-compounds-coaltar-ehs-guidelines-en.pdf","soda ash suspended solids 90-700, mean 240 kg/t","opened"),
 ("jrc_bref","https://bureau-industrial-transformation.jrc.ec.europa.eu/sites/default/files/2019-11/lvic-s_bref_0907.pdf","service temporarily unavailable","could_not_open"),
 ("bialowicz","https://yadda.icm.edu.pl/baztech/element/bwmeta1.element.baztech-71b0da14-11ff-45a2-890a-b5435f765511/c/Polish_Journal_of_Chemical_Technology_2_2014_Bialowicz.pdf","distiller liquid analysis (HTTP 403)","could_not_open"),
 ("gardanne_paper","https://www.sciencedirect.com/science/article/pii/S2666765721000582","effluent chemistry (HTTP 403)","could_not_open"),
 ("eprtr","https://www.legislation.gov.uk/eur/2006/166/annex/II/2019-07-26?view=plain","E-PRTR pollutant list: no alkalinity, hydroxide, pH or sulphate","opened"),
 ("mite_dm38","https://va.mite.gov.it/File/Documento/574322","Italian permit decree DM 38 of 20 Jan 2022 with technical opinion (PIC): 2017 HCl use, production, distiller flow, sludge acid plant, 250,000 t/y solids limit","opened"),
 ("mite_ph","https://va.mite.gov.it/File/Documento/679794","operator's 2022 study of outfall pH: 33 % HCl dosing, excess lime, limits 5.5-9.5","opened"),
 ("aac_seawater","https://aluminium.org.au/wp-content/uploads/2020/11/201130-Sea-Water-Neutralisation.pdf","seawater neutralisation at QAL and Yarwun; insoluble precipitates; discharge pH about 7.8","opened"),
 ("openalex_thomas","https://api.openalex.org/works/doi:10.1021/acs.estlett.6c00081","index record with the paper's abstract: 11-32 Mt CO2/y, bottom-up, present volumes","opened"),
 ("thomas_repository","https://nbn-resolving.org/urn:nbn:de:hbz:1044-opus-95506","university repository deposit of the paper; server did not answer","could_not_open"),
 ("echo_help","https://echo.epa.gov/help/loading-tool/water-pollution-search/search-results-help-dmr","alkalinity loads are excluded from the Water Pollution Search; Custom Search needed","opened"),
 ("solvay_pres","https://www.solvay.com/sites/solvay_solvay/files/2024-05/Rosignano%20presentation%202024.pdf","operator presentation (HTTP 403)","could_not_open"),
 ("aiche_caustic","https://aiche.org/conferences/aiche-spring-meeting-and-global-congress-on-process-safety/2019/proceeding/paper/157d-cleanest-way-treat-spent-caustic","18.2 m3/h spent caustic, search snippet only (HTTP 403)","could_not_open"),
 ("echo_api","https://echodata.epa.gov/echo/dmr_rest_services.get_custom_data_annual","annual DMR query: record fields seen; parameter filter ignored; then throttled; checker repeated one query, 1,026,836 rows, refused","opened"),
]
with open(HERE / "sources.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["key","url","what_was_read","date_opened","status"])
    w.writerows([(k,u,x,D,s) for k,u,x,s in sources])

for r in rows:
    print(f"{r[0]:55s} Meq {r[5]:>10s}  kt {r[6]:>10s}")
print(f"Gardanne 130 m3/h: {g130/1e6:.0f} Meq, {t_co2(g130)/1000:.1f} kt; 250: {t_co2(g250)/1000:.1f} kt")
print(f"Gardanne acid option {acid_eq/1e6:.0f} Meq = {t_co2(acid_eq)/1000:.1f} kt; CO2 option 7000 t -> {7000e6/44.01/g130:.2f} mol CO2/eq")
print("Flow (million m3/y) needed, by concentration in eq/L:")
for c in (0.2, 0.05, 0.01):
    print(f"  {c}: 24 kt -> {KILL*KEQ_PER_T*1000/c/1e9:.1f}; 180 kt -> {NEED*KEQ_PER_T*1000/c/1e9:.0f}")
for t in (KILL, NEED):
    print(f"Soda ash 10 million m3/y: {t/1000:.0f} kt needs {t*KEQ_PER_T*1000/10e9*M_CAOH2_HALF:.1f} g/L Ca(OH)2")
    print(f"NaOH needed for {t/1000:.0f} kt: {t*KEQ_PER_T*1000*M_NAOH/1e9:.0f} kt/y; H2SO4 spared: {t*KEQ_PER_T*1000*49.04/1e9:.0f} kt/y")

print("\nRosignano, 2017")
print(f"  HCl (100 %) {hcl_t/1000:.1f} kt = {hcl_eq/1e6:.0f} Meq = ceiling {t_co2(hcl_eq)/1000:.1f} kt CO2/y")
print(f"  sludge {sludge_lo/1e6:.0f}-{sludge_hi/1e6:.0f} Meq; left {ros_lo/1e6:.0f}-{ros_hi/1e6:.0f} Meq = {t_co2(ros_lo)/1000:.1f}-{t_co2(ros_hi)/1000:.1f} kt CO2/y")
print(f"  if CaCO3 forms (0.5 mol CO2/eq): {ros_lo*0.5*44.01/1e9:.1f}-{ros_hi*0.5*44.01/1e9:.1f} kt CO2/y")
f_lo, f_hi = 800*8760, 1200*8760
print(f"  distiller flow {f_lo/SODA_T:.1f}-{f_hi/SODA_T:.1f} m3/t soda; implied Ca(OH)2 {ros_lo/f_hi*M_CAOH2_HALF/1000:.1f}-{ros_hi/f_lo*M_CAOH2_HALF/1000:.1f} g/L")
per_t = [t_co2(e)/SODA_T for e in (ros_lo, ros_hi, hcl_eq)]
print("  kg CO2 per t soda " + ", ".join(f"{x*1000:.0f}" for x in per_t))
for t in (KILL, NEED):
    print(f"  soda output for {t/1000:.0f} kt CO2/y at that intensity: " + ", ".join(f"{t/x/1e6:.2f}" for x in per_t) + " Mt/y")
FEE = 5   # $/t, registry-fee step in the waters note at 48 kt/y; higher at smaller size
for lab, kt in (("low", t_co2(ros_lo)/1000), ("high", t_co2(ros_hi)/1000), ("ceiling", t_co2(hcl_eq)/1000)):
    print(f"  cost at {lab} {kt:.1f} kt: {307/kt:.1f}-{1187/kt:.1f} $/t, with fee at least {307/kt+FEE:.0f}-{1187/kt+FEE:.0f}")
print(f"Kraft row on the carbonate factor (0.35/0.85): {t_co2(80e6)*0.35/0.85/1000:.1f}-{t_co2(240e6)*0.35/0.85/1000:.1f} kt")
print(f"Gardanne at mean Na2O: {gmean/1e6:.0f} Meq, {t_co2(gmean)/1000:.1f} kt")
