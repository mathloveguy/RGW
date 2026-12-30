#!/usr/bin/env python3
"""Korea screen: tonnages typed in from opened sources, sibling costs quoted, CO2 bounds derived.
Writes resources.csv, ledger.csv, sources.csv. Stdlib, no network."""
import csv, pathlib
H = pathlib.Path(__file__).parent

# [S] kwaste 2024 (t/y): national generated, landfilled
SLAG, SLAG_LF = 29_576_773, 112_939
COMB, COMB_LF = 8_909_385, 1_780_024
CEMDUST, CEMDUST_LF = 115_311, 4_469
YEONGAM, YEONGAM_LF = 237_581, 26_220
CONC = 37_522_709
STEELMAKING = 10_691_661      # [U] 2023 split, search excerpt
CWD_KM3 = 58.5                # [S] Ko & Kim 2024, mean 2018-2020
DJ_STEEL = 1_235_120          # [S] steelmaking slag processed on site by Hyundai Steel Dangjin, 2024 (kwaste full report, facility table)
DJ_BF = 3_711_086 + 389_991 + 296_673   # [S] blast-furnace slag, same table
DONGHAE_KRW, DONGHAE_T = 2.9529e12, 1.2e6  # [S] ministry release, Jan 2024
KRW_USD = 1605.4522745 / 1.1299831372      # [S] ECB 2025 annual averages (KRW/EUR over USD/EUR)
def g_m3(umol, eff): return umol * 1e-6 * 1025 * eff * 44.01   # g CO2 per m3 (challenge)

def kt(t, lo, hi=None):
    a = t * lo / 1e6
    return f"{a:.0f}" if hi is None else f"{a:.0f}-{t*hi/1e6:.0f}" if t*hi/1e6 >= 10 else f"{a:.1f}-{t*hi/1e6:.1f}"

slag_max = kt(STEELMAKING, 296, 337)          # [D on U] carbonate at complete reaction
water_max = CWD_KM3 * g_m3(500, .85)          # kt: 19.2 g CO2 per m3, equilibrium uptake
water_cen = CWD_KM3 * g_m3(400, .70)          # kt: 12.6 g, challenge central dose and realized uptake
ccs = {c: DONGHAE_KRW * c / DONGHAE_T / KRW_USD for c in (.05, .075, .125)}   # $/t, capital only
dj_need = (95e3 * .8 / .4 / 1e3, 95e3 / .4 / 1e3)   # kt slag per outfall at 0.4 t CO2/t (milled, lab)
free_cao = 0.01738 * 44.01 / 56.08 * 1000     # kg CO2/t as carbonate from 1.74% free CaO
# Ageing pile, inplace diffusion model: 1.9 t/ha in year 11 of a surface = (sqrt(11)-sqrt(10)) of year 1
fresh1 = 1.9 / (11**.5 - 10**.5)
age3 = fresh1 * .25**.5                       # t CO2/ha in the first 3 months
age_top = age3 / (0.25 * 1.8e4) * 1000        # kg/t in the top 0.25 m at 1.8 t/m3 [A]
age_pile = age3 / (5 * 1.8e4) * 1000          # kg/t averaged over a 5 m pile
ash_lf = kt(COMB_LF, 20, 30)
dust = kt(CEMDUST_LF, 82, 260)
mud = kt(YEONGAM_LF, 12)
conc = f"{CONC*0.10*15*0.5/1e6:.0f}-{CONC*0.10*30*0.8/1e6:.0f}"  # [A] 10% fines; hybrids 15-30 kg/t, 50-80% additional

F = ["resource","site","tonnes_per_year","year","share_used","present_fate","study_route","cost_central","cost_favorable","cost_source_note","korea_factor","co2_removable_kt_per_year","additional","source_key","tag"]
rows = [
["All slags (statistical class 광재류)","national",SLAG,2024,"98.7% recycled; 0.11 Mt landfilled","cement, aggregate, fill","(see rows below)","","","","class includes non-iron slags","","","kwaste24","S"],
["All slags","Gwangyang",12173523,2024,"99.6% recycled","off-site recycling and own reuse","slag rows","","","","","","","kwaste24","S"],
["All slags","Pohang",7040650,2024,"99.4% recycled","recycling","slag rows","","","","","","","kwaste24","S"],
["All slags","Dangjin",6452653,2024,"99.9% recycled","recycling","slag into cooling water; unground slag on tidal shore","40 / 16","7.1 / 7.5","challenge",f"Hyundai Steel processed {DJ_BF/1e6:.2f} Mt blast-furnace and {DJ_STEEL/1e6:.2f} Mt steelmaking slag on site; see cooling-water row","","","kwaste24","S"],
["Steelmaking slag (BOF+EAF)","Pohang, Gwangyang, Dangjin, EAF mills",STEELMAKING,2023,"near full","fill 45.1%, road 26.7% (2024 Q4)","till slag in place","291","42","inplace (older minerals model: 10 / 3, not to be quoted as expected cost; 14-20 / 6-12 with dozer pass and fee)","only ageing piles found (minimum 1-3 months); no legacy heap found",slag_max+" (chemical maximum, not expected)","weak: some carbonation in ageing and in fill; neither measured","snippet_slag23;sjournal","U"],
["Steelmaking slag, ground","coastal mill outfall",STEELMAKING,2023,"near full","as above","slag into cooling water (mill)","40 (challenge); 7-31 (waters scenario), 9-40 at 80% realized uptake","7.1 (8.2-10.5 with a published registry fee)","waters;challenge","must be diverted from aggregate market; haul from mill to power plant about $8/t per 10 km; pH and waste law; dissolution takes days","gross, at equilibrium: 95 per 6 GW outfall at +500 umol/kg (Dangjin power plant, challenge); 76 at +400","partial; baseline not measured","challenge","D on A"],
["EAF reducing (ladle-type) slag","EAF mills incl. Incheon, Dangjin",'',"","not separated","often stockpiled mixed with oxidising slag","self-dusting ladle slag into cooling water","40","7.1 (8.2-10.5 with a published registry fee)","challenge",f"free CaO 0.53-1.80% over 4 weeks (3 samples), worth only about {free_cao:.0f} kg CO2/t as carbonate; dusting not reported; tonnage not found","","unknown","koreascience_fcao","S"],
["Coal and other combustion residues","Boryeong, Taean, Dangjin, Yeongheung, Hadong, Goseong and others",COMB,2024,"80.0% recycled; 1.78 Mt landfilled","cement/concrete; ash ponds","haul or spread ash (one cost line only)","55-82 haul; 233-350 farm spread (partial costs)","","minerals","low-Ca bituminous ash; CFB ash is the high-lime exception (tonnage not found)",ash_lf+" (landfilled share only)","unknown in Korea: one South African ash dam took up 68 kg/t in 20 years","kwaste24","S"],
["Cement-industry dust (class 분진류, C23)","Danyang, Jecheon, Yeongwol, east coast",CEMDUST,2024,"96.1% recycled; 4.5 kt landfilled","returned to process","haul kiln dust","469 tilled (inplace); 6-20 haul line only (minerals)","82 tilled","inplace;minerals","in-process return and designated-waste dust may not be counted",dust+" (landfilled share only)","weak","kwaste24","S"],
["Waste concrete (fines fraction unknown)","national, near cities",CONC,2024,"about 100% recycled","recycled aggregate, fill","concrete fines spread for a year","9-128 on assumed uptake (hybrids); 115+ on field data; 861 tilled (inplace)","145 tilled","hybrids;inplace","37.5 Mt is all waste concrete; fines assumed 10%",conc,"could be near zero: crushed concrete carbonates anyway","kwaste24;hybrids","A"],
["Red mud (bauxite residue)","KC, Yeongam",200000,"about 2017","mostly not (dated)","pond/landfill; some recycling","ambient red mud","137-400 (load and haul only)","","minerals","12 kg/t is from a flue-gas study and the ambient rate is probably negligible; only Korean alumina-hydrate plant; Yeongam process sludge 238 kt, 26 kt landfilled (2024, identity assumed)",kt(200000,12),"if any; ambient uptake probably negligible","rcr_redmud;kwaste24","S"],
["Seawater cooling discharge","22 fossil + 5 nuclear plants","58.5 km3/y","2018-2020","n/a","discharged to sea","contact water for slag or limestone fines","10-67 (limestone beside a river)","","waters","pH 5.8-8.6 binds wastewater discharge facilities (large thermal plants are listed); application to cooling water unresolved",f"<= {water_max:.0f} gross (every outfall, +500 umol/kg, equilibrium); {water_cen:.0f} at +400 and 0.70 realized","depends on the alkalinity","kofrontiers;lawT13","D on S"],
["Lime kiln dust","Korean lime works",'',"","not found","not found","lime kiln dust, 20 km truck","24 (haul only, waters); 257 tilled (inplace)","47 tilled","waters;inplace","tonnage not found","","unknown","","U"],
["Carbide lime","Korea",'',"","not found","no production data found","till carbide-lime yards","80","16","inplace (challenge: 43 / 5.7, superseded)","no Korean source found","","unknown","","U"],
["Ferronickel slag","SNNC, Gwangyang",'',"","not found","aggregate research","none priced","","","","Mg silicate, slow; tonnage not found","","unknown","","U"],
["Serpentinite fines/waste","Andong and other quarries",'',"","sold to steelworks (2011 reports)","flux","till ultramafic fines","346 (brucite tailings); 1,981 (chrysotile)","54; 391","inplace (minerals: 19 / 5, not to be quoted as expected cost)","asbestos reported in samples (2011); tonnage not found","","unknown","snippet_serp","U"],
["Saline/offshore geologic storage","Donghae gas field","1.2 Mt/y design","planned from 2030 (2024 plan)","not built","had not passed preliminary feasibility by Oct 2026; surface facilities to be removed (press)","any route needing CO2 injection",f"capital alone about {ccs[.075]:.0f} ({ccs[.05]:.0f}-{ccs[.125]:.0f} at 5-12.5%/y)","","derived; monitoring 1-4 extra (evidence/verification)","KRW 2.95 trillion over 1.2 Mt/y; excludes operation, energy, monitoring, closure","","n/a","motir;hankyung;ecb","D on S"],
]
with open(H/"resources.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(F); w.writerows(rows)

L=["route","variant","evidence_class","basis_year","gross_cost_usd_per_t","net_factor","net_cost_usd_per_net_t","lowest_credible_usd_per_net_t","durability_class","scale_mt_per_yr_at_that_cost","items_included","items_missing","binding_constraint","source_keys","tag"]
led=[]
def add(v,c,low,scale,miss,bind,keys,tag="D on A"):
    led.append(["korea",v,"sibling model applied to Korean statistics","mixed","","",c,low,"A",scale,"as in the cited sibling note",miss,bind,keys,tag])
add("Dangjin/coast: ground steelmaking slag into cooling water","40 (7-31 scenario; 9-40 at 80% uptake)","7.1","0.076-0.095 per outfall (gross)","slag purchase; haul from mill; permit; metals; published registry fee in the 7.1 case (8.2-10.5 with it)","slag already sold; flow cap; dissolution; waste and water law","challenge;waters;kwaste24")
add("West coast: unground slag on tidal shore","16","7.5","unknown","permit; metals; grinding","reaction extent unmeasured (30% assumed; 100% in the low case); marine disposal ban","challenge")
add("Till steelmaking slag during or after ageing","291","42","unknown","water; leachate; permitting; mobilisation","near-full reuse; baseline","inplace;minerals;snippet_slag23")
add("Demolition-concrete fines, spread one year","9-128 on assumed uptake; 115+ on field data","115","0.03-0.09 (assumed fines and uptake)","MRV; land","additional uptake undocumented","hybrids;kwaste24")
add("Landfilled coal ash","55-350 (one cost line only)","","0.036-0.053","everything but haul or spreading","low CaO","minerals;kwaste24")
add("Red mud, Yeongam","137-400 (load and haul only)","","0.0024 at most","everything but load and haul","12 kg CO2/t","minerals;rcr_redmud")
with open(H/"ledger.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(L); w.writerows(led)

S=[("kwaste24","https://kwaste.or.kr/data/01.php","2024 전국 폐기물 발생 및 처리현황 zip: sheets 02_02 (시도, 시군구, 업종별), 02_03 (건설); full report 01_02, on-site recycling facility table (Dangjin slag by type)","opened"),
("sjournal","https://www.s-journal.co.kr/news/articleView.html?idxno=46924","slag 24 Mt/y; KOSA 2024 Q4 use shares (fetch summary)","opened"),
("ddaily","https://www.ddaily.co.kr/page/view/2026123015122258965","recycling rate 94.1/96.3/97.6% 2023-2025 (fetch summary)","opened"),
("snippet_slag23","web search excerpt","2023 BF 14,603,835 t and steelmaking 10,691,661 t","could_not_open"),
("koreascience_fcao","https://koreascience.kr/article/JAKO201513265527323.pdf","RCR magazine 2015: MOE notice 2014-193 ageing rule; EAF slag free CaO","opened"),
("rcr_redmud","https://koreascience.or.kr/article/JAKO201708733754077.pdf","KC red mud about 200 kt/y","opened"),
("kofrontiers","https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2024.1338832/pdf","section 3.1: 375 TWh, 58.5 km3","opened"),
("lawT13","https://www.law.go.kr/LSW/flDownload.do?flSeq=156733297","effluent standards table: pH 5.8-8.6; no cooling-water text found","opened"),
("motir","https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/ac121f4fdd43c93838c17f15fd247f0f","press release: Donghae CCS 1.2 Mt/y, preliminary feasibility","opened"),
("petromindo","https://www.petromindo.com/news/article/regional-ccs-korea-s-donghae-1-moves-into-design-phase","KNOC 170 Mt estimate; design phase (fetch summary; not rechecked)","opened"),
("skenews","https://www.skenews.kr/news/articleView.html?idxno=53589","Dec 2026 ETS offset methodologies (fetch summary)","opened"),
("sidae","https://www.sidae.com/article/2026092213413082859","chlorine bypass investment; no tonnage (fetch summary)","opened"),
("ageing_rule","https://www.law.go.kr/LSW/admRulLsInfoR.do?admRulSeq=2100000265846","Ministry notices 2025-165 and 2025-175, in force 1 Oct 2025; Annex 2 (flDownload.do?flSeq=161830363): 1 month / 3 months, height up to 15 m, watering or air exposure","opened"),
("water_act","https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=283441&efYd=20260219&chrClsCd=010202","Water Environment Conservation Act Art. 2 (wastewater, discharge facility), Art. 32-33","opened"),
("water_annex4","https://www.law.go.kr/LSW/flDownload.do?flSeq=156733193","list of wastewater discharge facilities: no. 70 thermal power","opened"),
("marine_waste","https://www.nepla.ai/law/%ED%95%B4%EC%96%91%ED%8F%90%EA%B8%B0%EB%AC%BC-%EB%B0%8F-%ED%95%B4%EC%96%91%EC%98%A4%EC%97%BC%ED%87%B4%EC%A0%81%EB%AC%BC-%EA%B4%80%EB%A6%AC%EB%B2%95","Marine waste act Art. 7(1)-(2), third-party copy of the statute (fetch summary); official text not reached","opened"),
("moras24","https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/pdf","BOF and EAF slag in seawater: fast first-day rise, plateau about a week later","opened"),
("hankyung","https://www.hankyung.com/article/202610092479i","12 Oct 2026: Donghae project has not passed the feasibility review; facilities to be removed (fetch summary)","opened"),
("kukinews","https://www.kukinews.com/article/view/kuk202606080150","9 Jun 2026: NGO report says Donghae stopped or review withdrawn (fetch summary)","opened"),
("ecb","https://data-api.ecb.europa.eu/service/data/EXR/A.KRW+USD.EUR.SP00.A","2025 annual averages: 1605.45 KRW/EUR, 1.12998 USD/EUR","opened"),
("mattech26","https://www.mattech-journal.org/articles/mattech/full_html/2026/04/mt20250072/mt20250072.html","natural uptake of steelmaking slag; HTTP 403","could_not_open"),
("snippet_serp","web search excerpt","Andong serpentine asbestos reports, about 2011","could_not_open"),
("snippet_ew","web search excerpt","Jeju basalt field trial; China paddy wollastonite 1.2 t CO2/ha","could_not_open"),
("snippet_biochar","web search excerpt","MAFRA pilot payment KRW 364,000/ha for >=200 kg biochar/ha","could_not_open"),
("snippet_cfbc","https://koreascience.kr/article/JAKO201634347631471.pdf","opened: CFB fly ash landfilled; the free CaO range 1.96-10.78% was only in a search excerpt","opened")]
with open(H/"sources.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["key","url","what_was_read","date_opened","status"])
    for k,u,d,s in S: w.writerow([k,u,d,"2026-12-31",s])
print("slag max kt",slag_max,"red mud all",kt(200000,12),"water max",round(water_max),"ash",ash_lf,"dust",dust,"mud",mud,"conc",conc)
print("water central kt",round(water_cen),"CCS capital $/t",{k:round(v) for k,v in ccs.items()},"KRW/USD",round(KRW_USD))
print("Dangjin slag needed kt per outfall",[round(x) for x in dj_need],"share of steelmaking slag",[round(x*1e3/DJ_STEEL,2) for x in dj_need],"BF Mt",round(DJ_BF/1e6,2))
print("free CaO kg/t",round(free_cao,1),"| ageing model: fresh first year t/ha",round(fresh1,1),"3 months",round(age3,1),"kg/t top 0.25 m",round(age_top,1),"kg/t whole 5 m pile",round(age_pile,2))
