#!/usr/bin/env python3
"""Screen arithmetic for catalytic (near-zero-mass) removal routes. Stdlib only, no network.
Writes candidates.csv, ledger.csv, sources.csv and prints every number used in README.md."""
import csv, pathlib
HERE = pathlib.Path(__file__).resolve().parent

MON_HA = 3.0      # $/ha/y, lowest monitoring figure found (large soil-carbon project optimum, sibling mrv note) [N]
FEE = 0.23        # $/t Verra levy used by sibling mrv note; durable registries charge $1-3 at 1 Mt/y [N]
FEE_PURO = 1.02   # Puro at 1 Mt/y, auditor extra (routes/evidence/verification) [N]
MON_MODEL = 5.0   # $/ha/y: mrv cropland model, ($2.71 - fee) x 2 t/ha at 1 Mt/y, rounded [N, D]
FEE_ISO, FEE_SMALL = 3.0, 30.0  # Isometric $/t at >=500 kt/y and below 5 kt/y [N]
SI_FLUX_MOL = 11.7e12   # mol CO2/y silicate weathering at 360 ppm, model (Dupre et al. 2003) [S]
BASALT_MOL, BASALT_KM2 = 4.08e12, 6.8e6  # basalt share, Dessert et al. 2003 [S]
LAND_HA = 1.3e10        # ice-free land [A]

flux_t = SI_FLUX_MOL * 44.01e-6
native = flux_t / LAND_HA                                   # t CO2/ha/y
noise_t = 31.0                                              # t CO2/ha soil cation background, sibling mrv [N]

def per_t(cost_ha, t_ha, fee=FEE):
    return cost_ha / t_ha + fee

print(f"silicate flux {flux_t/1e9:.3f} Gt CO2/y = {native:.3f} t/ha/y [D on S, A]")
print(f"uptake for monitoring alone at $5 all-in: {MON_HA/(5-FEE):.2f} t/ha/y = {MON_HA/(5-FEE)/native:.0f}x native [D]")
for m in (0.1, 0.5, 1, 9):
    print(f"  native weathering raised by {m:.0%}: +{native*m:.4f} t/ha/y, monitoring alone ${per_t(MON_HA, native*m):.0f}/t")
print(f"solid-phase noise / doubled native signal: {noise_t/native:.0f}x [D]")

# unit conversions
passive_low = 0.17 * 365 * 44.01 / 12.011 / 100            # g C/m2/d -> t CO2/ha/y (Cassiar undisturbed)
passive_high = 0.64 * 365 * 44.01 / 12.011 / 100
saline_nee = 25.0 * 44.01 / 12.011 / 100                    # Ma et al. 2014 NEE
iroko_tree = 5.76 * 44.01 / 12.011 / 1000                   # t CO2/tree/y [U]
lime_oh = 0.95 * 44.01 / 12.011 / 100                       # Oh & Raymond [U]
whale = 160e3 * 44.01 / 12.011 / 1e6                        # Mt CO2/y [U]
drain = 1000 * 10e-3 * 1000 * 44.01e-6                      # 1000 m3 x 10 mmol/L alkalinity, t CO2 [A]
ca_iroko = iroko_tree * 100 / 44.01 * 40.08                 # t Ca/ha/y at 100 trees/ha
print(f"tailings passive {passive_low:.1f}-{passive_high:.1f}; saline desert {saline_nee:.2f}; iroko/tree {iroko_tree*1000:.0f} kg; "
      f"liming {lime_oh:.3f}; whales {whale:.2f} Mt; drainage {drain:.2f} t; Ca demand at 100 trees/ha {ca_iroko:.2f} t/ha/y")

reunion_lo, reunion_hi = 1.0e6 * 44.01e-6 / 100, 4.0e6 * 44.01e-6 / 100
print(f"Reunion rivers {reunion_lo:.2f}-{reunion_hi:.2f} t/ha/y [S]; +50% at top = {0.5*reunion_hi:.2f}")
volc_stack = MON_HA / (0.5 * reunion_hi) + FEE
print(f"stacked paper case, volcanic +50%, free catalyst: ${volc_stack:.1f}/t [not a result]")
java, reu_mean, islands = (x * 1e6 * 44.01e-6 / 100 for x in (6.41, 2.26, 2.47))   # Dessert et al. 2003 Table 1 and text [S]
print(f"river means t/ha/y: Reunion {reu_mean:.2f}, Java {java:.2f}, small volcanic islands {islands:.2f}; "
      f"+50% paper cost: {per_t(MON_HA, .5*reu_mean):.1f}, {per_t(MON_HA, .5*java):.1f}, {per_t(MON_HA, .5*islands):.1f} [D]")
basalt_mt = BASALT_MOL * 44.01e-12
print(f"all basalt weathering {basalt_mt:.0f} Mt/y = {basalt_mt*1e6/(BASALT_KM2*100):.2f} t/ha/y; +50% everywhere = {basalt_mt/2:.0f} Mt/y; "
      f"100 Mt/y needs all native silicate weathering raised {1e8/flux_t:.0%} [D]")
print("fee and monitoring sensitivity (uptake needed for $5; paper cases volcanic, saline):")
for mon in (MON_HA, MON_MODEL):
    for lab, fee in (("levy 0.23", FEE), ("Puro 1.02", FEE_PURO), ("Isometric 3", FEE_ISO)):
        print(f"  ${mon:.0f}/ha, {lab}: {mon/(5-fee):.2f} t/ha/y = {mon/(5-fee)/native:.0f}x native; "
              f"{per_t(mon, .5*reunion_hi, fee):.1f}, {per_t(mon, saline_nee, fee):.1f}")

# ---- measured or modeled cases added by the independent check ----
soil_t = 1.33 * 0.305 * 1e4                                 # t soil/ha, Timmermann 2025 [S]
mp1 = 0.0042 * soil_t * 44.01 / 100.09                      # t CO2/ha/y from 0.42% CaCO3 equivalent
ci = [soil_t * 44.01 / 100.09 * (0.42 + k * 1.96 * (0.17**2 + 0.10**2) ** 0.5) / 100 for k in (-1, 1)]
print(f"MP1 field difference {mp1:.1f} t CO2/ha/y (95% {ci[0]:.1f}-{ci[1]:.1f}, points independent) = {mp1/native:.0f}x native average [D on S]")
print(f"silicate Ca+Mg stock 67 t CO2/ha (microbial note) lasts {67/(MON_HA/(5-FEE)):.0f} y at the 0.63 t/ha/y monitoring threshold [D on N]")
kim_kg = (1.17 - 0.57) / 100 * 1000 * 0.44                  # kg CO2 per t residue, inoculated minus control [D on S]
kim_total = kim_kg * 0.685                                  # kg CO2 in one 685 kg container
print(f"kimberlite: {kim_kg:.1f} kg CO2/t extra in 15 months; {kim_total:.1f} kg per container from 3,000 L medium = "
      f"{3000/kim_total/1000:.1f} million L per t CO2; {kim_total*10/1.2/1.25:.0f} t/ha/y if 1.2 m2 [A]")
fe = 4 * 0.84 * 44.01 / 55.85                               # t CO2/t Fe: 4 HCO3 per Fe as FeS2; 0.84 uptake per alkalinity [A]
print(f"iron for sulfide burial: {1/fe:.2f} t Fe or {1/fe/0.62:.2f} t of 62% ore per t CO2; $5 allows ${5*fe*0.62:.1f}/t ore delivered and spread [D on A]")

# ---- fuller estimates: (cost $/ha/y, additional t/ha/y, fee $/t) ----
TAIL_HA = 1661  # Mount Keith facility area, unverified (sibling mrv) [U]
cases = {
 "CA enzyme or microbes on alkaline tailings": {
   "class": "A",
   "worst": None,
   "central": (500 + 25000 / TAIL_HA, 0.5 * 4.0, FEE_SMALL),     # +2 t/ha, $500/ha/y dosing+spraying [A]
   "best": (50.0, passive_high, FEE_ISO),                        # doubling 8.6 t/ha, $50/ha/y all-in [A]
   "scale": "0.003 (one large facility, central)", "best_scale": "0.5 (about 35 such sites, needed for the $3 fee tier) [D on A]",
   "binding": "no field increment shown; water limits dry tailings; CO2-hydration step is only part of the resistance",
   "measure": "paired dosed and undosed tailings plots, 12 months, total inorganic carbon by depth plus 14C"},
 "Catalyst for native silicate weathering on fast-weathering volcanic soil": {
   "class": "A",
   "worst": None,
   "central": (10.0 + 10.0, 0.2 * 1.0, FEE_ISO),                 # $10 inoculant, $10 monitoring, +20% of 1 t/ha [A]
   "best": (5.0 + MON_HA, 0.5 * reunion_hi, FEE_ISO),            # +50% of top Reunion river value [A on S]
   "scale": "about 2 (10 Mha at 0.2 t/ha/y) [A]",
   "binding": "no field effect shown; signal under soil background; fast-weathering land is a small fraction",
   "measure": "drainage-water cation and alkalinity flux, treated against paired untreated catchments, 2+ years"},
 "Oxalogenic tree choice (iroko) on acid non-carbonate soil": {
   "class": "B",
   "worst": (30.0, iroko_tree * 1, FEE_ISO),                     # 1 tree/ha, $30/ha/y deep-soil sampling [A]
   "central": (30.0, 0.2, FEE_ISO),                              # Ca-supply-limited 5x native [A]
   "best": (MON_HA, 0.2, FEE),
   "scale": "0.2 (1 Mha at 0.2 t/ha/y) [A]",
   "binding": "calcium supply: soil carbonate needs non-carbonate Ca; rate rests on one unopened per-tree figure",
   "measure": "Ca budget and dated carbonate stock under planted stands against paired controls"},
 "Drainage-water change on irrigated saline or arid land": {
   "class": "B",
   "worst": None,
   "central": (30.0 + 10.0, 0.2, FEE_ISO),                       # $30 extra water, $10 monitoring, 0.2 t net [A]
   "best": (5.0 + MON_HA, drain, FEE),                           # $5 spare gravity water, full 0.44 t additional [A]
   "scale": "2-20 (10-100 Mha at 0.2 t/ha/y; reach not shown) [A]",
   "binding": "only alkalinity (not dissolved CO2) stays; source of cations, degassing on reuse, salt, water",
   "measure": "alkalinity flux, cation source (Sr isotopes) and 14C in drainage and receiving aquifer, paired fields"},
}
results = {}
for name, c in cases.items():
    out = {}
    for k in ("worst", "central", "best"):
        out[k] = None if c[k] is None else per_t(c[k][0], c[k][1], c[k][2])
    results[name] = out
    print(name, {k: (None if v is None else round(v, 1)) for k, v in out.items()})
stack = per_t(MON_HA, saline_nee)
print(f"stacked paper case, saline land: 0.92 t/ha, free water, $3 monitoring: ${stack:.1f}/t [not a result]")

# ---- candidate screen ----
# surface, intervention, input/ha, input $/ha/y [A], rate t/ha/y, evidence, pool, class, verdict, breaking line, source, tag
C = [
 ("cropland/forest soil","bacterial seed coating (B. subtilis MP1) to speed native silicate weathering","<1 kg",10,round(mp1,1),"one season, 8 treated and 6 control fields, seller-funded; authors call it an upper limit","soil carbonate","A only if cations are from silicate","unproven (see microbial note)","cation source not shown; sampling-depth artefact; no replication","timmermann2025; microbial","S"),
 ("volcanic-ash or basaltic soil, humid tropics","inoculant or enzyme on fast-weathering soil","<1 kg",5,round(reunion_hi,2),"natural rate, top Reunion river (Java mean 2.82); no treatment measured","bicarbonate","A","fail (closest 2)","no measured effect; small area; monitoring","reunion1996; dessert2003","A"),
 ("tropical forest soil","nitrogen-fixing trees","species choice",0,None,"olivine-rich rock bags under fixers weathered about 2x faster over 8 months; no CO2 flux","bicarbonate","A","fail: no removal rate","acid not shown to be carbonic; not catchment scale","search","U"),
 ("cropland/forest soil","carbonic anhydrase sprayed on soil","<1 kg",20,None,"lab only: disabling one bacterial enzyme gene cut basalt cation release 41% in liquid culture, 7 days","bicarbonate","A","fail","catalyst cannot exceed equilibrium or supply cations; no field data","bell2024","S"),
 ("forest soil","ectomycorrhizal seedling inoculation at planting","<1 kg",5,None,"tree-scale weathering studies, no removal rate","bicarbonate","A","fail","signal below monitoring","search","U"),
 ("acid tropical soil","oxalogenic species choice (iroko)","species choice",0,round(iroko_tree*100,2),"per-tree figure from a 2005 thesis, unopened; 100 trees/ha","soil and trunk CaCO3","B","fail (extra row)","Ca supply; monitoring","cailleau2011","U"),
 ("drylands","cyanobacterial crust or ureolytic MICP inoculation","1-5 kg",50,None,"lab and pot; no field inorganic rate found","CaCO3 / organic","C unless non-carbonate Ca","fail","CaCO3 from existing bicarbonate releases CO2; no Ca source","search","U"),
 ("irrigated saline/arid land","leaching and drainage change","water",10,round(saline_nee,2),"eddy covariance NEE, 10 y, unirrigated saline desert (natural baseline, disputed); export not measured","groundwater DIC","B","fail (closest 3)","water, cation source, attribution","ma2014","S"),
 ("cropland","change liming practice to favor carbonic-acid dissolution","no new pass",0,round(lime_oh,3),"river Ca budget","bicarbonate","A","fail","rate 0.03 t/ha; lime emissions","ohraymond2006","U"),
 ("alkaline mine tailings","carbonic anhydrase or cyanobacteria","<5 kg enzyme or inoculum",500,passive_high,"passive rate held all year; enzyme up to 240% in lab slurry at 10% CO2; air-exposed cyanobacteria plot inconclusive","Mg carbonate","A","fail (closest 1)","no field increment; dosing; MRV at kt scale","mrv; power2016; mccutcheon2017; mccutcheon2018","N"),
 ("cropland","deep-rooted or suberin-rich varieties","seed choice",10,1.0,"model and breeding targets","soil organic C","C","fail class","class C; conversion to A costs more than $5 (bio note)","bio","U"),
 ("cropland","high-phytolith varieties","seed choice",0,0.1,"global extrapolation, disputed","phytolith C","C unless shown","fail class","durability disputed; tiny rate","phytolith","U"),
 ("pasture","grazing management","practice",10,1.0,"soil-carbon trials","soil organic C","C","fail class","class C, reversal","bio","A"),
 ("wetland/peat","drainage control, rewetting, Sphagnum inoculation","practice",10,1.0,"mostly avoided emission","peat","C","fail class","avoided emission or class C; CH4","none","A"),
 ("savanna/forest","fire-regime change for pyrogenic carbon","practice",2,None,"global PyC budgets","char","B (part)","fail","burning emits; additionality","none","A"),
 ("open ocean","iron addition","<1 kg",None,None,"field experiments; see iron note","deep-ocean DIC","B","fail","central about $310 (iron note)","iron","N"),
 ("open ocean","silicon, phosphorus, molybdenum addition or N-fixer stimulation","trace to kg",None,None,"no figure opened","deep-ocean DIC","B/C","fail","same export, air-sea and MRV problem as iron; P is not near-zero mass","nasem2022","U"),
 ("open ocean","whale and fish stock restoration","none",None,None,"model estimate, about 0.6 Mt CO2/y for whales","deep-ocean carbon","B/C","fail","scale; unmeasurable; forgone catch","pershing2010","U"),
 ("coastal/fresh sediments","cable bacteria or bioturbator seeding to raise alkalinity efflux","inoculum",100,None,"lugworms raised alkalinity release about 5x, but in pure olivine sand; 28 days, no olivine-free control","bicarbonate","A","fail: no removal rate without added rock","needs added mineral; natural alkalinity may fall","lugworm2026","S"),
 ("fish-farm and low-oxygen sediments","reactive iron to bury sulfide as pyrite","about 0.4 t Fe per t CO2",None,6.0,"model only, 2-10 t/ha/y; no field trial","bicarbonate","A/B","fail: not catalytic","iron mass; developer estimate $110-300 per t (unit inferred)","fakhraee2024; gsa2025","S"),
 ("alkaline and saline lakes","carbonic anhydrase or nutrients","<1 kg",None,None,"no lake-scale treatment found","lake DIC or carbonate","B","fail: no removal rate","equilibrium and cation inflow set storage, not exchange speed","search","U"),
 ("open ocean","shift from calcifying to silicifying plankton","silicate",None,None,"no removal estimate found","surface alkalinity","B","fail: no removal rate","needs bulk silicate; air-sea uptake; monitoring","search","U"),
 ("alkaline mine tailings","photosynthetic biofilm mixed into kimberlite residue","60 kg residue with biofilm per 625 kg",None,None,"15-month outdoor container pair: carbonate +1.17 against +0.57 wt% in control; one container each","Ca-Mg carbonate","A","fail: not near-zero input","3,000 L of culture medium per 685 kg residue; unreplicated; CO2 source not traced","jones2024","S"),
 ("lakes/rivers","carbonic anhydrase to speed gas exchange","<1 kg",None,None,"none","none","-","fail","most rivers and lakes outgas; faster exchange releases CO2","none","A"),
 ("sea ice; built surfaces","trace catalysts","<1 kg",None,None,"none found","concrete carbonate","A","fail","concrete carbonates anyway (additionality); sea ice no pool","none","A"),
]
with open(HERE/"candidates.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow("surface_or_flow,intervention,input_per_ha,input_cost_usd_per_ha,published_rate_tco2_per_ha_yr,evidence_type,carbon_pool,durability_class,uptake_needed_for_2p5,screen_verdict,breaking_line,source_key,tag".split(","))
    for r in C:
        surf,i,inp,cost,rate,ev,pool,cl,verd,brk,src,tag = r
        need = "" if cost is None else round(cost/2.5,2)
        w.writerow([surf,i,inp,"" if cost is None else cost,"" if rate is None else round(rate,3),ev,pool,cl,need,verd,brk,src,tag])

with open(HERE/"ledger.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","))
    for name,c in cases.items():
        for k,label in (("worst","documented-worst"),("central","central"),("best","best-defensible")):
            v = results[name][k]
            w.writerow([name,label,"AI calculation; inputs assumed",2025,"" if v is None else round(v,1),"1.0 assumed (rates entered as additional net)",
                        "" if v is None else round(v,1), "" if results[name]["best"] is None else round(results[name]["best"],1), c["class"], c.get("best_scale", c["scale"]) if k == "best" else c["scale"],
                        "dosing or water or sampling $/ha; monitoring; registry fee" if v is not None else "no removal demonstrated: cost undefined",
                        "capital recovery, land, life-cycle emissions, liability, buffer, audit staff", c["binding"], "mrv; dupre2003; power2016; ma2014; reunion1996; cailleau2011", "A"])

S = [
 ("dupre2003","https://comptes-rendus.academie-sciences.fr/geoscience/articles/en/10.1016/j.crte.2003.09.015/","Fig. 2 caption via fetch tool: 11.7e12 mol/yr at 360 ppmv (model)","opened"),
 ("ma2014","https://bg.copernicus.org/articles/11/6251/2014/","abstract page via fetch tool: NEE -25.00 +/- 12.70 g C m-2 yr-1; DIC from respiration","opened"),
 ("li2015","https://news.agu.org/press-release/carbon-sink-detected-underneath-worlds-deserts","press release on Li et al. 2015; paper itself not opened","opened"),
 ("cailleau2011","https://bg.copernicus.org/articles/8/1755/2011/bg-8-1755-2011.pdf","text searched: non-carbonate Ca condition; no per-hectare rate. 5.76 kg C/tree seen only in search excerpt","opened"),
 ("mccutcheon2018","https://eprints.whiterose.ac.uk/145175/1/McCutcheon_2018_ES%26T_Biogenic_Magnesite_Just_Accepted.pdf","abstract and text lines: up to 238 t/ha/y extrapolated from a fed bioreactor; 240-fold at 10% CO2; in situ water limit","opened"),
 ("power2016","https://doi.org/10.1021/acs.est.5b04779","PubMed abstract (PMID 26829491): bovine CA, 10% CO2, brucite slurry, up to 240%, still CO2-limited","opened"),
 ("reunion1996","https://goldschmidt.info/1996/372.html","abstract via fetch tool: consumption of atmospheric CO2 varies between 1000 and 4000 10^3 mol/km2/yr","opened"),
 ("power2015","https://meetingorganizer.copernicus.org/EGU2015/EGU2015-4140.pdf","carbonic anhydrase on brucite; search excerpt only (redirect on fetch)","could_not_open"),
 ("ohraymond2006","https://lter.kbs.msu.edu/citations/2321","search excerpt only: 0.95 g C m-2 yr-1","could_not_open"),
 ("hamilton2007","https://deepblue.lib.umich.edu/bitstream/2027.42/95356/1/gbc1382.pdf","403; not retried","could_not_open"),
 ("pershing2010","https://www.nationalgeographic.com/environment/article/how-much-is-a-whale-worth","search excerpt only","could_not_open"),
 ("phytolith","https://link.springer.com/10.1007/s11104-024-06700-z","search excerpt only","could_not_open"),
 ("nasem2022","https://www.nap.edu/read/26278","search excerpt only","could_not_open"),
 ("dessert2003","https://home.uevora.pt/~cribeiro/CO2Seq/Dessert%20et%20al%202003%20Basalt%20weathering%20and%20C%20Sequestration.pdf","course-page copy; Table 1 (Reunion 2.26, Java 6.41 x10^6 mol/km2/yr), 4.08e12 mol/yr over 6.8e6 km2","opened"),
 ("timmermann2025","https://doi.org/10.1111/gcb.70216","PubMed Central full text: 0.57 +/- 0.17% against 0.15 +/- 0.10% CaCO3 equivalent; 'upper limit'; competing interests","opened"),
 ("schlesinger2017","https://doi.org/10.1111/gcb.13336","PubMed abstract (PMID 27135436): eddy-covariance desert uptake 'must now be questioned'","opened"),
 ("mccutcheon2017","https://eprints.whiterose.ac.uk/137279/1/minerals-07-00191-v2.pdf","abstract, methods, Table 1: Woodsreef plots, acid-leached, open to air, one plot inoculated","opened"),
 ("jones2024","https://www.frontiersin.org/articles/10.3389/fclim.2024.1345085/pdf","abstract, methods 2.7-2.9, Fig. 4 caption and text: kimberlite containers, 15 months","opened"),
 ("bell2024","https://doi.org/10.1101/2024.11.21.624755","preprint abstract via bioRxiv API: enzyme-gene knockouts on basalt","opened"),
 ("fakhraee2024","https://doi.org/10.1038/s43016-024-01077-9","PubMed abstract (PMID 39528741): model, up to 100 Mt/y","opened"),
 ("gsa2025","https://www.globalseafood.org/advocate/can-burying-sulfide-with-reactive-iron-capture-millions-of-tons-of-carbon/","trade article on fakhraee2024: 2-10 t/ha/y; $110-250 and $120-300, unit not stated","opened"),
 ("lugworm2026","https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5968/","preprint abstract via fetch tool","opened"),
 ("microbial","../microbial/README.md","sibling note, whole; no independent check in it yet","opened"),
 ("mrv","../mrv/README.md","sibling note with its check","opened"),
 ("iron","../iron/README.md","sibling note, first part","opened"),
 ("bio","../bio/README.md","sibling note, first part","opened"),
]
with open(HERE/"sources.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["key","url","what_was_read","date_opened","status"])
    for k,u,r,s in S: w.writerow([k,u,r,"2026-12-31",s])
