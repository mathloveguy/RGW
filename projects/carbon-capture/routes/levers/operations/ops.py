#!/usr/bin/env python3
"""O&M + overhead per tonne CO2 for air capture, from documented outdoor analogs.
Stdlib only. Writes analogs.csv, ledger.csv, sources.csv beside this file and prints
every derived number used in README.md."""
import csv, pathlib
HERE = pathlib.Path(__file__).resolve().parent
U = 0.90                      # [A] output / nameplate, as in Keith 2018; divides capital- and
                              # staff-based costs only (uptake per ha and t handled are actual tonnes)
# [A] rough US inflation factors to 2025 USD (approximation, not read from an index)
CPI = {1977: 5.3, 1993: 2.2, 2012: 1.40, 2018: 1.28, 2019: 1.26, 2020: 1.24, 2023: 1.06,
       2024: 1.03, 2025: 1.00}
AUD = 0.68                    # [S] BCI DFS exchange rate

# ---------------- documented inputs ----------------
pv_fom, pv_sys, pv_prop, pv_adm, pv_capex = 22.0, 14.4, 5.4, 2.4, 1560.0   # ATB 2024, 2023
wind_opex, wind_capex = 44.0, 1370.0                                        # ATB 2024, 2022
pv_mw_ha = (0.45, 0.69)       # MWac/ha, tracking / fixed (Bolinger 2022)
# NETL 2022, 2019$, 100,000 t/y net. Two cases; both staff 8 people per shift.
# Case 0B-EB (purchased power, Exh. 6-9 and 6-10) is the one used to compare with other plants.
netl_ptax, netl_fixed, netl_mat = 2_811_333, 8_531_096, 1_602_460
netl_tpc = netl_ptax / 0.02   # 2 % of TPC
netl_toc = 174_686_000        # Exh. 6-9, total overnight cost incl. owner's costs
# Case 0B (own gas turbine and flue-gas capture, Exh. 5-13 and 5-14), kept for reference
gt_ptax, gt_fixed, gt_mat = 7_429_823, 15_343_999, 4_234_999
gt_tpc, gt_toc = gt_ptax / 0.02, 452_349_000
keith_om, keith_cap = 23.0, 609.0
mardie_pond_aud, mardie_exw_aud, mardie_ga_aud = 4.6e6, 53.1e6, 11.1e6
mardie_ha, mardie_staff, mardie_salt = 10_000, 190, 4.4e6
marsh_usd, marsh_ha, marsh_hlr_m, marsh_cap = 454_795, 276, 30.0, 5_110_199  # period-mean loading; capital excl. land
# Gabbs payroll is for 98 process + 20 G&A people; the table's printed total of 152 does not match its rows
gabbs_staff, gabbs_pay, gabbs_t = 118, 13_889_199, 9.0e6
gabbs_stack = 0.10 + 0.23     # $/t: conveyor stacking + heap leach systems
gabbs_leach_labor = 1_873_025
# Reward feasibility study, per short ton: stacking 0.298 + leach/solution 0.230; leach crew; 2.0 M short tons/y
reward_sys, reward_labor, reward_st, ST = 0.298 + 0.230, 1_024_823, 2.0e6, 0.90718
tail_t = 225_000 * 365                       # Scola & Landriault: two 225,000 t/d copper mines
idaho = {"om": 7.70, "system": 12.56}        # 1977 USD per irrigated acre, mean of 17 projects
idaho_ft = 6.2                               # acre-feet diverted per acre, mean
drip_rm, drip_ops, drip_power, drip_cap = 95, 95 + 35 + 12, 137, 10_000   # AUD/ha, Victoria 2018
psh_fom, psh_cap = 17.8, 2565.0              # PNNL 2020, 1,000 MW / 10 h
netl_wage, netl_burden, netl_ohead, hours = 38.50, 0.30, 0.25, 2080
pass_usd_ha = 18.35 * 2.4711  # Wisconsin field cultivating

rate = {  # annual O&M as fraction of installed capital
    "pv_hist_system_only": 0.008,
    "pv_2023_system_only": pv_sys / pv_capex,
    "pv_2023_all_in": pv_fom / pv_capex,
    "wind_all_in": wind_opex / wind_capex,
    "keith_2018_D": keith_om * U / keith_cap,
    "netl_dac_fixed_plus_material": (netl_fixed + netl_mat) / netl_tpc,       # Case 0B-EB
    "netl_dac_gas_turbine_case_0B": (gt_fixed + gt_mat) / gt_tpc,
    # structures that hold or move water; labor, parts and repair only (no property tax, insurance or power)
    "pumped_storage_1GW": psh_fom / psh_cap,
    "twdb_pipelines": 0.010,
    "twdb_dams": 0.015,
    "twdb_pump_stations": 0.025,
    "drip_repair_and_labor": drip_ops / drip_cap,
    "treatment_marsh": marsh_usd / marsh_cap,
}
pv_overhead = (pv_prop + pv_adm) / pv_capex   # property + administration lines
rate["moving_fluid_low"] = rate["twdb_dams"] + pv_overhead            # [A] construction
rate["moving_fluid_high"] = rate["twdb_pump_stations"] + pv_overhead  # [A] construction
pond_ha = mardie_pond_aud * AUD / mardie_ha * CPI[2020]
site_ha = mardie_exw_aud * AUD / mardie_ha * CPI[2020]
marsh_ha_cost = marsh_usd / marsh_ha * CPI[2012]
per_ha = {
    "idaho_canals_om": idaho["om"] * 2.4711 * CPI[1977],
    "idaho_canals_with_power_reservoir": idaho["system"] * 2.4711 * CPI[1977],
    "irrigation_maintenance_only_low": 1.4 * CPI[1993],
    "irrigation_maintenance_only_high": 26 * CPI[1993],
    "salt_ponds_only": pond_ha,
    "treatment_marsh": marsh_ha_cost,
    "salt_whole_works": site_ha,
    "pv_farm_low": pv_fom * pv_mw_ha[0] * 1000 * CPI[2023],
    "pv_farm_high": pv_fom * pv_mw_ha[1] * 1000 * CPI[2023],
}
wage = {"low_wage_country": 25_000,  # [A]
        "us_mine_loaded": gabbs_pay / gabbs_staff * CPI[2024],
        "netl_loaded_with_overhead": netl_wage * (1 + netl_burden) * (1 + netl_ohead) * hours * CPI[2019]}

def by_capital(r, K): return r * K / U
def by_area(c_ha, ha_per_t): return c_ha * ha_per_t   # uptake is already actual t per ha per year
def by_staff(n, w, size): return n * w / (size * U)

print("== O&M rates, % of capital per year [D]")
for k, v in rate.items(): print(f"  {k:32s} {100*v:5.2f}")
for n, tpc, toc, fx, mt, pt in (("Case 0B-EB, purchased power", netl_tpc, netl_toc, netl_fixed, netl_mat, netl_ptax),
                                 ("Case 0B, gas turbine", gt_tpc, gt_toc, gt_fixed, gt_mat, gt_ptax)):
    print(f"  NETL {n}: TPC ${tpc/1e6:.1f}M, TOC ${toc/1e6:.1f}M; property tax+insurance ${pt/1e5:.0f}/t, maintenance material ${mt/1e5:.0f}/t,"
          f" all fixed+material ${(fx+mt)/1e5:.0f}/t = {100*(fx+mt)/tpc:.2f} % of TPC, {100*(fx+mt)/toc:.2f} % of TOC")
print(f"  solar property+admin {100*pv_overhead:.2f}; drip repair only {100*drip_rm/drip_cap:.2f}, power {100*drip_power/drip_cap:.2f}")
print("== O&M $/captured t by capital ($ per t/yr) [D]")
for K in (40, 200, 600):
    print(f"  K={K}: " + ", ".join(f"{k}={by_capital(v,K):.2f}" for k, v in rate.items()))
print("== largest capital for O&M <= $1/t, and rate needed")
for k, v in rate.items(): print(f"  {k:32s} K<={U/v:.0f}")
for K in (40, 200, 600): print(f"  K={K}: rate <= {100*U/K:.2f} %/y")
print("== per hectare, 2025$/ha/y [D]")
for k, v in per_ha.items(): print(f"  {k:34s} {v:8.0f}")
print("== $/captured t by land intensity (t CO2 per ha per year) [D/A]")
for dens in (10, 30, 100, 1000):
    print(f"  {dens} t/ha: " + ", ".join(f"{k}={by_area(v,1/dens):.2f}" for k, v in per_ha.items()))
print("== field operation: $/captured t for N passes a year")
for dens in (100, 1000):
    print(f"  {dens} t/ha: " + ", ".join(f"N={n}: {by_area(pass_usd_ha*n,1/dens):.2f}" for n in (1, 12, 52, 365)))
print(f"  one pass ${pass_usd_ha:.0f}/ha")
print("== wages 2025$", {k: round(v) for k, v in wage.items()})
post = 8760 / (hours * U)
print(f"== FTE to fill one 24/7 post [D]: {post:.1f}")
for size in (100_000, 1_000_000):
    for n in (1, 2, 5, 10, 40):
        print(f"  {size/1e3:.0f} kt, {n} FTE: " + ", ".join(f"{k}=${by_staff(n,w,size):.2f}" for k, w in wage.items()))
    for k, w in wage.items():
        print(f"  FTE affordable at $1/t, {size/1e3:.0f} kt, {k}: {size*U/w:.1f}")
print("== staff per area")
print(f"  salt works {mardie_ha/mardie_staff:.0f} ha/worker; {mardie_salt/mardie_staff/1e3:.0f} kt salt/worker")
for dens in (100, 1000):
    ha = 1e6 / dens
    n = ha / (mardie_ha / mardie_staff)
    print(f"  1 Mt captured at {dens} t/ha = {ha:.0f} ha: salt-works staffing {n:.0f} FTE, ${n*wage['us_mine_loaded']/1e6:.2f}/t; "
          f"ha/worker needed for $1/t: {wage['us_mine_loaded']/dens:.0f}")
print("== per tonne of material handled, 2025$ [D]")
stack = (gabbs_stack + gabbs_leach_labor / gabbs_t) * CPI[2024]
salt = mardie_exw_aud * AUD / mardie_salt * CPI[2020]
pond_t = mardie_pond_aud * AUD / mardie_salt * CPI[2020]
print(f"  heap stack+leach {stack:.2f}; salt ponds {pond_t:.2f}; salt works ex-works {salt:.2f}")
reward = (reward_sys + reward_labor / reward_st) / ST * CPI[2024]
print(f"  Reward stack+leach {reward:.2f} (1.8 Mt/y); tailings opex, nominal: gravity slurry {5e6/tail_t:.2f}, high-compression thickened {18.5e6/tail_t:.2f}, new conventional {25.2e6/tail_t:.2f}")
for m in (1, 10): print(f"  {m} t material per t CO2: {m*pond_t:.2f} (ponds), {m*stack:.2f}-{m*reward:.2f} (heaps), {m*salt:.2f} (salt works), {m*5e6/tail_t:.2f}-{m*25.2e6/tail_t:.2f} (tailings) $/t")
print(f"  Reward loaded pay {6_719_835/54*CPI[2024]:.0f} (54 people)")
ga = mardie_ga_aud * AUD * CPI[2020]
print(f"== site G&A (salt works) ${ga/1e6:.1f}M/y -> ${ga/1e5/U:.0f}/t at 100 kt, ${ga/1e6/U:.1f}/t at 1 Mt")
print(f"== marsh flow {marsh_hlr_m*marsh_ha*1e4/1e6:.0f} Mm3/y, ${marsh_usd*CPI[2012]/(marsh_hlr_m*marsh_ha*1e4):.4f}/m3; Idaho canals ${idaho["om"]*CPI[1977]/(idaho_ft*1233.48):.4f}/m3 diverted")

def write(name, head, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

write("analogs.csv", "operation,metric,value,unit,year,source_key,tag".split(","), [
 ["Utility PV","fixed O&M, all-in",22,"USD/kWac-y",2023,"atb_pv","S"],
 ["Utility PV","system / property / admin split","14.4/5.4/2.4","USD/kWac-y",2023,"atb_pv","S"],
 ["Utility PV","overnight capital with grid",1560,"USD/kWac",2023,"atb_pv","S"],
 ["Utility PV","system O&M to capex, 2011-2022 history",0.8,"% of capex/y",2022,"atb_pv","S"],
 ["Utility PV","LCOE O&M assumption OECD, 2010 to 2024","27.1 to 20.7","2024 USD/kW-y",2024,"irena","S"],
 ["Utility PV","power density tracking/fixed","0.45/0.69","MWac/ha",2019,"bolinger_land","S"],
 ["Utility PV","all-in O&M per hectare",f"{per_ha['pv_farm_low']:.0f}-{per_ha['pv_farm_high']:.0f}","2025 USD/ha-y",2025,"atb_pv;bolinger_land","D"],
 ["Utility PV","technicians at one 250 MW site",4,"FTE",2025,"spw_snippet","U"],
 ["Onshore wind","OPEX, all-in",44,"USD/kW-y",2022,"atb_wind","S"],
 ["Onshore wind","capex",1370,"USD/kW",2022,"atb_wind","S"],
 ["Onshore wind","LCOE O&M assumption, US",45,"2024 USD/kW-y",2024,"irena","S"],
 ["Solar salt works (design)","pond operating cost",1.05,"AUD/t salt",2020,"bci_dfs","S"],
 ["Solar salt works (design)","ex-works cash cost",12.05,"AUD/t salt",2020,"bci_dfs","S"],
 ["Solar salt works (design)","operations workforce",190,"persons",2020,"bci_dfs","S"],
 ["Solar salt works (design)","G&A incl insurance, security, env. monitoring",11.1,"AUD M/y",2020,"bci_dfs","S"],
 ["Solar salt works (design)","mudflat / pond area",100,"km2",2020,"bci_dfs","S"],
 ["Solar salt works (design)","pond cost per hectare",f"{pond_ha:.0f}","2025 USD/ha-y",2025,"bci_dfs","D"],
 ["Heap leach + mill (PEA design)","process + G&A, life-of-mine average incl. milling",12.51,"USD/t ore",2024,"gabbs","S"],
 ["Heap leach (PEA design)","conveyor stacking + heap systems, excl labor (life-of-mine average)",0.33,"USD/t ore",2024,"gabbs","S"],
 ["Heap leach (PEA design)","process and G&A staff at 9 Mt/y (rows; table prints 152)",118,"persons",2024,"gabbs","S"],
 ["Heap leach (FS design)","stacking + leach systems, excl labor",0.528,"USD/short ton",2024,"reward","S"],
 ["Heap leach (FS design)","stacking + leaching incl leach crew",f"{reward:.2f}","2025 USD/t ore",2025,"reward","D"],
 ["Tailings, 225,000 t/d Chile (study, +/-35%)","operating cost: gravity slurry / thickened / new conventional","5 / 18.5 / 25.2","USD M/y","undated","scola","S"],
 ["Irrigation canals, Idaho (measured, 17 projects)","O&M mean (range 1.82-12.76)",7.70,"USD/acre-y",1977,"idaho","S"],
 ["Irrigation canals, Idaho (measured, 17 projects)","O&M incl. power and reservoirs, mean (range 1.85-61.38)",12.56,"USD/acre-y",1977,"idaho","S"],
 ["Drip irrigation, Victoria (planning budget)","repair 95 + labor 35 + motorbike 12; power 137 extra; capital 10,000; 15-y life",142,"AUD/ha-y",2018,"vic_irrig","S"],
 ["Pipelines, tanks, wells (Texas planning default)","O&M excl. pumping power",1.0,"% of construction cost/y",2018,"twdb_ucm","S"],
 ["Dams and reservoirs (Texas planning default)","O&M",1.5,"% of construction cost/y",2018,"twdb_ucm","S"],
 ["Pump stations (Texas planning default)","O&M excl. pumping power",2.5,"% of construction cost/y",2018,"twdb_ucm","S"],
 ["CO2 pipeline (NETL model default)","O&M option as share of capital",2.5,"% of capital/y",2022,"netl_co2t","S"],
 ["Pumped storage, 1,000 MW (estimate)","labor + parts + refurbishment",17.8,"USD/kW-y",2020,"pnnl_psh","S"],
 ["Pumped storage, 1,000 MW (estimate)","project cost",2565,"USD/kW",2020,"pnnl_psh","S"],
 ["Large hydropower (norm)","O&M incl. mechanical refurbishment","2-2.5","% of capital/y",2012,"irena_hydro","S"],
 ["Treatment marsh, Florida (measured)","O&M / capital excluding land",f"{100*marsh_usd/marsh_cap:.1f}","%/y",2012,"sfwmd","D"],
 ["Heap leach (FS design)","process staff, about 2 Mt/y","50-54","persons",2024,"reward","S"],
 ["Treatment marsh, Florida (measured)","O&M, 276 ha, 9 years",454795,"USD/y",2012,"sfwmd","S"],
 ["Treatment marsh, Florida (measured)","O&M per hectare",1648,"USD/ha-y",2012,"sfwmd","S"],
 ["Irrigation, Asia and Mexico (measured spending)","maintenance only","1.4-26","USD/ha-y",1993,"iptrid","S"],
 ["Irrigation, India","maintenance needed vs development cost","20 vs 2300","USD/ha",1995,"iptrid","S"],
 ["Field operation","field cultivating, one pass",18.35,"USD/acre",2025,"wisc","S"],
 ["Wastewater wetlands (FWS)","operating cost","0.026-0.08","USD/m3",0,"bc_snippet","U"],
 ["Cooling tower","annual maintenance","3-5","% of installed cost",0,"ct_snippet","U"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B-EB, purchased power; Exh. 6-10)","fixed O&M",8531096,"USD/y",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B-EB, purchased power; Exh. 6-10)","maintenance material",1602460,"USD/y",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B-EB, purchased power; Exh. 6-10)","property tax + insurance",2,"% of TPC/y",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B-EB, purchased power; Exh. 6-10)","staff per shift",8,"persons",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B, gas turbine; Exh. 5-14)","fixed O&M",15343999,"USD/y",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B, gas turbine; Exh. 5-14)","maintenance material",4234999,"USD/y",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B, gas turbine; Exh. 5-14)","property tax + insurance",2,"% of TPC/y",2019,"netl_dac","S"],
 ["Sorbent DAC 0.1 Mt/y (model; Case 0B, gas turbine; Exh. 5-14)","staff per shift",8,"persons",2019,"netl_dac","S"],
 ["Solvent DAC 1 Mt/y (developer model)","non-energy O&M, variant D",23,"USD/t",2016,"keith","S"],
])

rows = []
for K in (40, 200, 600):
    for label, key in (("narrow_PV_system", "pv_hist_system_only"), ("PV_all_in", "pv_2023_all_in"),
                       ("moving_fluid_low", "moving_fluid_low"), ("moving_fluid_high", "moving_fluid_high"),
                       ("chemical_plant_NETL", "netl_dac_fixed_plus_material")):
        v = by_capital(rate[key], K)
        rows.append(["operations-lever", f"K{K}_{label}", "AI calculation", 2025, "", "", "",
                     f"{v:.2f}", "", "", f"O&M+overhead only; rate {100*rate[key]:.2f}%/y" + (" (NETL Case 0B-EB, purchased power, on TPC)" if key.startswith("netl") else "") + "; U=0.9; per captured t",
                     "capture, energy, storage, MRV; net factor", "percent-of-capital transfer is assumed",
                     "twdb_ucm;atb_pv" if key.startswith("moving") else "netl_dac" if key.startswith("netl") else "atb_pv", "D"])
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), rows)

D = "2026-12-31"
write("sources.csv", "key,url,what_was_read,date_opened,status".split(","), [
 ["atb_pv","https://atb.nlr.gov/electricity/2024/utility-scale_pv","O&M and CAPEX text",D,"opened"],
 ["atb_wind","https://atb.nlr.gov/electricity/2024/land-based_wind","OPEX and CAPEX table",D,"opened"],
 ["irena","https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf","wind O&M section; Tables A3, A4",D,"opened"],
 ["bolinger_land","https://www.energy.gov/sites/default/files/2022-01/lbnl_ieee-land-requirements-for-utility-scale-pv.pdf","benchmarks in conclusions",D,"opened"],
 ["bci_dfs","https://clients3.weblink.com.au/pdf/BCI/02250069.pdf","DFS summary s.11, Table 8, personnel",D,"opened"],
 ["gabbs","https://minedocs.com/28/Gabbs-PEA-05172024.pdf","s.21.2, Tables 21-10, 21-11 (company technical report, third-party host)",D,"opened"],
 ["reward","https://sedar-filings-primary.thecse.com/00047750/2409301510336373.pdf","staffing table",D,"opened"],
 ["sfwmd","https://www.sfwmd.gov/sites/default/files/documents/Dunne%20et%20al%20P%20removal%20performance%20and%20cost%20EcolEng%2079%202015%20%282%29.pdf","abstract, s.2, O&M table",D,"opened"],
 ["iptrid","https://www.fao.org/docrep/pdf/005/x2089e/x2089e00.pdf","spending table and text",D,"opened"],
 ["wisc","https://farms.extension.wisc.edu/files/2025/04/2025-Wisconsin-Spring-PLanting-Custom-Rates.pdf","tillage table",D,"opened"],
 ["netl_dac","https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf","Exhibits 5-13, 5-14 (Case 0B), 6-9, 6-10 (Case 0B-EB)",D,"opened"],
 ["keith","https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf","Table 2, non-fuel operating costs",D,"opened"],
 ["idaho","https://objects.lib.uidaho.edu/iwdl/iwdl-allen_1979.pdf","p.100 text (page image checked), p.94 diversions",D,"opened"],
 ["vic_irrig","https://www.gbcma.vic.gov.au/downloads/Farm_Water_Program/2019%20-%20Comparison%20of%20irrigation%20system%20costs.pdf","Tables 3-4 and 3-6",D,"opened"],
 ["twdb_ucm","https://www.twdb.texas.gov/publications/reports/contracted_reports/doc/1800012227_UCM2018_User_Guide.pdf","default assumptions table; s.8.3.2",D,"opened"],
 ["pnnl_psh","https://www.pnnl.gov/sites/default/files/media/file/PSH_Methodology_0.pdf","cost table (1,000 MW, 10 h); Table 10",D,"opened"],
 ["netl_co2t","https://netl.doe.gov/projects/files/FECMNETLCO2TransportCostModel2022DescriptionandUsersManual_031422.pdf","engineering-module defaults, p.35",D,"opened"],
 ["irena_hydro","https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2012/RE_Technologies_Cost_Analysis-HYDROPOWER.pdf","s.4.3",D,"opened"],
 ["scola","https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf","Tables 1, 4, 11",D,"opened"],
 ["emp_opex","https://emp.lbl.gov/news/new-study-finds-increase-expected-useful-life","nothing (403)",D,"could_not_open"],
 ["nrel_pv2023","https://docs.nrel.gov/docs/fy23osti/87303.pdf","nothing (no connection)",D,"could_not_open"],
 ["spw_snippet","https://www.solarpowerworldonline.com/2025/04/o-m-technicians-are-vital-to-massive-solar-array-upkeep/","not opened; search summary only",D,"could_not_open"],
 ["bc_snippet","https://brownandcaldwell.com/papers-and-reports/cost-of-constructed-wetlands-systems","not opened; search summary only",D,"could_not_open"],
 ["ct_snippet","https://swivl.tech/cost-guide-customer/cooling-towers-repair-installation","not opened; search summary only",D,"could_not_open"],
 ["spx_fill","https://spxcooling.com/wp-content/uploads/WP-CTU-18.pdf","nothing (403)",D,"could_not_open"],
 ["tid","https://www.tid.org/wp-content/uploads/2024/05/Turlock-Irrigation-District-2023-Financials.pdf","nothing (403)",D,"could_not_open"],
 ["lbnl_slides","https://escholarship.org/content/qt4q73115g/qt4q73115g.pdf","nothing (403)",D,"could_not_open"],
])
