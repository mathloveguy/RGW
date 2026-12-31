"""Coverage audit: writes coverage.csv, gaps.csv, ledger.csv, sources.csv. Run: python3 coverage.py"""
import csv,sys,os
out=os.path.dirname(os.path.abspath(__file__))  # writes beside the script
# derived numbers quoted in README
residue=34.86/(0.47*44/12)                      # $/t CO2, INL logistics, 2007$, 47% C [A], no losses
algae=(860/1.8)                                 # $/t CO2, 1.8 t CO2 per t ash-free dry mass [A]
NH3P=450/0.9072                                 # $/t, USGS 2026: $450 per short ton, 2025 US Gulf average
nh3=1000/44*16/106*17/1000*NH3P                 # $/t CO2, Redfield C:N, every atom works
def phos(price_p2o5,cp): return 1000/44/cp*31*(142/62)/1000*price_p2o5   # $/t CO2, every atom works
TSP=616/1.28/0.46                               # $/t P2O5: Morocco export May 2026 $616, +28% on the year; 46% P2O5 [A]
ROCK=100/0.30                                   # $/t P2O5: USGS 2025 mine price $100/t; 30% P2O5 [A]
p106,p300,r106,r300=phos(TSP,106),phos(TSP,300),phos(ROCK,106),phos(ROCK,300)
ship=30/0.30*phos(1,300)                        # $30/t rock to site [A], ratio 300
fee=0.90*1.13                                   # Puro fee at about 1 Mt/y, mrv note; $1.13/EUR [A]
rock50=(r300+ship)/0.5+fee                      # 50% efficiency: top of the model range in the iron note
rockneed=(r300+ship)/(5-fee)                    # efficiency needed for $5
upw=1e6/(20e-3*106/16*44)                       # m3 deep water per gross t CO2, 20 mmol nitrate per m3 [A]
# microbial weathering of native soil silicates (Timmermann 2025)
soil=0.305*1.33*1e4                             # t soil per ha
mf=2.02*44/12                                   # t CO2/ha/y, field, the authors' own upper limit
ml,mh=soil*0.20/1000,soil*0.36/1000             # t CO2/ha, 63-day mesocosm preprint, spread over 30.5 cm
mm=(ml+mh)/2
inoc=9.10/0.4047                                # $/ha, Nebraska biological seed-treatment blend ($9.00-9.20/acre)
cheap=2/0.4047                                  # $/ha, cheapest plain inoculant [U]
OH=1.15                                         # overhead [A]
def mic(ha,t,mrv): return (ha/t+mrv)*OH         # MRV per t from ../mrv: 1 Mt/y: 3.62 with Puro fee, 5.38 with Isometric fee
m_field=mic(inoc,mf,5.38); m_paper=mic(cheap,mf,3.62); m_c=mic(inoc,mm,5.38); m_f=mic(cheap,mh,3.62)
need=cheap/(5/OH-3.62)                          # t/ha/y needed for $5 with the cheapest inoculant and Puro fee
cao=mf/44*56                                    # t CaO/ha/y needed if all Ca
felds=(soil*0.177,soil*0.275)                   # t feldspar per ha in the sampled layer
yrs=(felds[0]*0.05/cao,felds[1]*0.05/cao)       # years until all feldspar is gone at 5% CaO [A]
ifm=(0.14*44/12*5,0.39*44/12*5)                 # $/ha/y that $5/t can pay (Griscom boreal-temperate, tropical)
stop=[x/(0.9*0.913)+0.13 for x in (2.43,4.27,7.90)]  # published stop-logging prices plus bio-note leakage, buffer, lowest transaction cost
eqc=2*1e6/44/1000                               # thousand eq alkalinity per t CO2 as carbonate
esm=581*eqc/26.8*0.03                           # $/t: ideal acid-base splitting (waters note 581 kWh per 26.8 keq) at $30/MWh
wood=150/0.9                                    # $150/m3 [A], 0.9 t CO2/m3 [A]
print(f"residue {residue:.1f} algae {algae:.0f} NH3 {nh3:.0f} wood {wood:.0f}")
print(f"soluble P 106/300: {p106:.1f}/{p300:.1f}; rock {r106:.1f}/{r300:.1f}; ship {ship:.2f} fee {fee:.2f}; rock at 50% {rock50:.1f}; efficiency needed {rockneed:.2f}")
print(f"upwelling m3/t {upw:.0f}, $5 buys ${5/upw:.6f}/m3")
print(f"microbial t/ha field {mf:.2f} mesocosm {ml:.2f}-{mh:.2f}; inoculant $/ha {inoc:.1f} cheap {cheap:.1f}; field+blend+fee {m_field:.1f}; paper {m_paper:.1f}; central {m_c:.1f}; mesocosm best {m_f:.1f}; uptake needed {need:.1f} t/ha/y")
print(f"CaO t/ha/y {cao:.1f}, feldspar {felds[0]:.0f}-{felds[1]:.0f} t/ha, exhausted in {yrs[0]:.1f}-{yrs[1]:.1f} y; IFM $/ha/y {ifm[0]:.1f}-{ifm[1]:.1f}; stop logging {stop[0]:.1f} {stop[1]:.1f} {stop[2]:.1f}; seawater mineralization {esm:.0f}")
def w(name,head,rows):
    with open(os.path.join(out,name),'w',newline='') as f:
        c=csv.writer(f); c.writerow(head)
        for r in rows:
            assert len(r)==len(head),(name,r)
            c.writerow(r)
RS="Royal Society 2018 Table 2"; S="SoCDR 3rd ed. 2026 ch.10"; G="Griscom 2017 SI Table S4"; P="Puro"; I="Isometric"; F="Frontier"; X="XPRIZE 2025"
H=['taxonomy_source','method','sub_method','covered_by_note','status','note_lowest_central_usd_per_net_t','note_lowest_favorable_usd_per_net_t','taxonomy_cost_range','durability_class','air_origin','comment']
w('coverage.csv',H,[
[f"{RS}; {S}; {P}; {I}; {F}; {X}","DACCS","cyclic solid sorbent (temperature, vacuum, moisture swing)","cycle; enrich; levers","covered","191 (whole humidity-swing plant); 82-135 (cycle note)","35 (whole plant); 10.3-14.9 (gear not costed)","RS 200-600 (100 longer term); SoCDR 400-2500 gross","A","yes","the earlier 7.0 assumed a sink holding 100 kg/t; tailings hold 8-19"],
[f"{S}; {F}","DACCS","liquid solvent / lime and Ca looping","claims; levers/sorbent; minerals","covered","94-232 (published, gross)","43 (MgO looping)","SoCDR 400-2500","A","yes",""],
[f"{S}; {F}; {P}","DACCS","electrochemical, electro-swing, membrane","levers/sorbent; levers/regeneration; claims","partly","23-310 (regeneration line only, gross)","20 (regeneration line only)","SoCDR 400-2500 (all DACCS)","A","yes","no full plant ledger, but regeneration alone is at least 4 times $5"],
["prompt list","DACCS","cryogenic (CO2 frosting)","hybrids #18","covered","","","","A","yes","refrigeration about 4386 kWh/t"],
[f"{RS}","DACCS / storage","in-situ mineralisation in basalt or peridotite","ancillary; hybrids","covered","6.87 (storage only)","0.75 (storage target)","RS 20 (in situ)","A","storage only","capture excluded"],
[f"{S}; {F}","Direct ocean capture","electrochemical (bipolar membrane)","waters; claims; levers","partly","","100 (claim); 17 (ideal acid-base energy only)","SoCDR 500-2000 (co-located 500-700), excl. MRV and storage","A","yes (via sea)","ideal acid-base splitting alone is $17 at $30/MWh"],
[f"{RS}; {S}; {F}; {I}","Ocean alkalinity enhancement","minerals, lime, electrochemical, coastal olivine","waters; challenge; hybrids","covered","99-219 (ocean liming, model); 272 (contract)","6-25 (effluent), 7-31 (slag); <=5 only at a hypothetical effluent site","RS 70-200; SoCDR 100-150, over 600 first plants","A","yes",""],
[f"{F}; {S}","Alkalinity, rivers and wastewater","limestone or alkali dosing","waters","covered","123-208 (model); 458 (contract)","10 (free fines)","","A","yes",""],
[f"{RS}; {S}; {P}; {I}; {F}; {X}","Enhanced weathering","cropland silicate","minerals; claims","covered","55-190","29-70 (excl. MRV)","RS 50-500; SoCDR 50 to >300","A","yes",""],
[f"{RS}; {S}; {P}; {I}; {F}","Mineralization","tailings, slag, lime wastes, leachate","minerals; challenge; evidence; enrich/sink","covered","10-102; about 170 (thin lifts)","2.7 (lime pools, paper only; 3.8-6.0 with a published fee)","RS 50-300 ex situ; SoCDR tens to >500","A","yes","no named site passes; tilled lime yards now 5.7, leachate 7.3, thin lifts 5.9-8.7"],
[f"{RS}; {S}; {P}; {F}","Mineral products","carbonated materials, low-carbon concrete","minerals; levers; hybrids","partly","115-500 (concrete fines)","9","RS 50-300; SoCDR about 100 to >500","A","only if CO2 is from air","curing with air CO2 carries the capture cost"],
[f"{RS}; {S}; {F}","BECCS","ethanol, biogas","biogenic","covered","48-65","17.5","RS 100-300; SoCDR 15-400","A","yes (biogenic)","repo convention: separate from engineered air capture"],
[f"{S}; {F}","BECCS","power, heat, pulp mill, waste-to-energy","biogenic; claims","partly","above 124 (Stockholm Exergi, capital charge only)","above 17.5 [D logic]","SoCDR modelled 2030: 140-260, 150-290, 300-470","A","yes (biogenic)","flue-gas separation adds to the near-pure-stream floor"],
[f"{RS}; {S}; {P}; {X}","Biochar","","bio","covered","143","50","RS 0-200; SoCDR 70-360","B","yes","RS low end depends on co-benefit"],
[f"{S}; {F}","Bio-oil storage","","bio","covered","473","","SoCDR insufficient data","A","yes","price, not cost"],
[f"{S}; {P}; {F}; {I}; {X}","Biomass burial / injection","vaults, pits, compressed blocks, slurry injection","bio; claims; ancillary; slurry_e20 (slurry only)","partly","10-50 (wood burial); slurry 291-708","7 (2008 desk range 7-27)","SoCDR 10-200 (injection <100)","B; slurry unproven","yes","published low values use free or cheap feedstock; slurry injection first priced 1 Jan 2027: expected 739-1200 with class A required"],
[f"{P}; {F}; {S}","Biomass sinking","anoxic basin or deep sea storage of residues","none","not covered","","","SoCDR insufficient/none","B","yes","see gaps.csv"],
[f"{S}; {RS}","Macroalgae","cultivate and sink","bio","covered","1257-17048 (kelp model)","480-540 (best sites, most optimistic)","SoCDR >1000 likely","B","yes",""],
[f"{P}","Microalgae","grow, dry, bury or sink","none","not covered","","","","B","yes","see gaps.csv"],
[f"{RS}; {S}","Wood in construction","durable wood products","none (bio touches wood vault)","not covered","","","RS 0; SoCDR abstains","C","yes","see gaps.csv"],
[f"{RS}; {S}; {I}","Afforestation / reforestation","natural and assisted regrowth, plantations","bio; claims","covered","10.7-11.8 (project)","<=5 before omitted costs; 6.25 after","RS 3-30; SoCDR 5-53 (0-240)","C","yes",""],
[f"{RS}; {G}","Forest management","natural forest management, improved plantations","none","not covered","","","RS 3-30 (with afforestation)","C","yes","see gaps.csv"],
[f"{G}; {RS}","Agroforestry","trees in croplands","none","not covered","","","Griscom: none at <=10","C","yes","see gaps.csv"],
[f"{RS}; {S}","Soil carbon","cropland and grassland","bio; claims; mrv","partly","<=10 (model tier)","","RS -10 to 3; SoCDR -45 to 105","C","yes","see gaps.csv"],
[f"{RS}; {S}","Peatland and coastal wetland restoration","peat, mangrove, saltmarsh, seagrass","bio","partly","none at <=10","","RS 10-100; SoCDR 11-300","C","yes","mostly avoided emission"],
[f"{RS}; {S}; {I}","Ocean fertilisation","iron","iron","covered","314","2.35 (stacked, not a result); 78 on repeated measurements","RS 10-500; SoCDR <10 to >10000","B-C","yes",""],
[f"{RS}; {S}","Ocean fertilisation","nitrogen, phosphorus, silica","none when checked (iron/macronutrient in progress)","not covered","","","within RS 10-500","B-C","yes","see gaps.csv"],
["prompt list","Artificial upwelling / downwelling","","none when checked (iron/macronutrient in progress)","not covered","","","100-150 for both together (search summary, U)","C","yes","see gaps.csv"],
["Timmermann 2025; Verra M0265 (in development)","Microbially accelerated weathering","seed inoculant acting on native soil silicates","none","not covered",f"{m_c:.0f} (first pass)",f"{m_f:.0f}; {m_paper:.1f} on the authors' upper limit","none opened","A if cations come from silicates","yes","added in check; the one open durable candidate, see gaps.csv"],
["Isometric protocol list 2026; "+S,"Electrolytic seawater mineralization","carbonate precipitation with hydrogen","waters (acid-base energy only)","partly","",f"{esm:.0f} (ideal energy only)","","A","yes (via sea)","added in check; twice the alkalinity of dissolved storage"],
["hybrids note","Natural alkaline brine to the sea","soda-lake or playa brine","hybrids","covered","34 (documented brine)","8 (no site); 4.4 idealized corner","","A","yes (via sea)","added in check"],
[P,"DAC with ocean storage","CO2 stored as dissolved bicarbonate","waters","partly","","","","A","yes","added in check; needs the same bought or made alkalinity as waters"],
[S,"Alkaline minerals in low-oxygen sea sediment","calcite or dunite on the Baltic seabed","waters (minerals only)","partly","","","","A","yes (via sea)","added in check; quarry-gate stone alone $19-61/t CO2 in waters; U on yield"],
["knowledge only","Clay-enhanced biological pump","clay on natural blooms","none","not covered","","","none found","C to B","yes","added in check, U; laboratory only, no cost or net-removal figure found"],
["knowledge only","CO2 made into solid carbon, polymers or other lasting products","","hybrids #20","partly","","","","B-C","only if CO2 is from air","added in check, U; at least 2487 kWh/t for solid carbon"],
["knowledge only","Deep-rooted crops, phytolith carbon, oxalate-carbonate trees","","bio (soil carbon)","partly","","","","C","yes","added in check, U; small per hectare, so sampling cost dominates"],
["knowledge only","Marine animals and seabed protection","whales, fish, trawling limits","none","not covered","","","","C","yes","added in check, U; mostly avoided release, no removal cost found"],
[f"{RS}","Methane and other non-CO2 removal","","none","out of scope","","","","","","not CO2"],
])
w('gaps.csv',['method','lowest_published_cost','what_it_includes','breaking_line','verdict','source_key','tag'],[
["Biomass sinking / anoxic marine storage","none found in an opened source (Raven et al. 2026 gives none seen; a company remark of $20 is unclear)","-",f"residue harvest-to-reactor logistics $34.86 per dry t (2007$, excl. grower payment) = ${residue:.0f}/t CO2 at zero loss","fail for bought residue; a free delivered waste is an avoided-cost case","inl_logistics; raven2026","S+D"],
["Microalgae cultivation and burial","$181 optimistic, $661 realistic (PV-mBB, model)","cost per net tonne: growth (95% of it), burial (5%); the version with CO2 straight from air is not net negative in the realistic case",f"cultivation $860/t ash-free biomass = about ${algae:.0f}/t CO2 (realistic)","fail","brunel_algae","S+D"],
["Wood in construction","0 (Royal Society table)","incremental cost only; the building pays for the wood",f"timber purchase about ${wood:.0f}/t CO2","fail on gross cost; class C","rs2018","S for 0; A for price"],
["Natural forest management / improved plantations","<=10 (Griscom: 441 Mt/y; 0 for plantations). Stop-logging prices: Cambodia 2.43-4.27, Amazon 7.90, Borneo 22-28","the 441 is a default 30% share of the maximum, informed by studies of reduced-impact logging (avoided damage), not a supply curve; no MRV, leakage or buffer",f"$5/t pays only ${ifm[0]:.1f}-{ifm[1]:.1f}/ha/y at Griscom's growth rates; Amazon $7.90 becomes ${stop[2]:.1f} with leakage and buffer, Cambodia ${stop[0]:.1f}-{stop[1]:.1f}","fails as removal on documented values; a small sub-$5 slice exists but is avoided logging emission; class C","griscom_si; bousfield2022; bio note","S; D"],
["Agroforestry","none at <=10 (Griscom)","-","the published low-cost supply is zero","fail","griscom_si","S"],
["Soil carbon without yield profit","-10 (profit) to 3 (Royal Society table; text says -12)","net of farm revenue and cost savings, excluding MRV as far as shown","sampling MRV about $11-30/t (bio note); a practice that already saves money is not additional","fail; class C, sink fills in 10-20 years","rs2018; bio note","S; D (sibling)"],
["Ocean N or P fertilisation","about $20 (Jones, search summary)","not checked",f"N: ammonia ${nh3:.0f}/t CO2 even at 100% efficiency. Soluble P with nitrogen fixers: ${p300:.1f} (C:P 300) to {p106:.0f} (106) at 100%. Raw phosphate rock ${r300:.1f}-{r106:.1f}, but it barely dissolves [A]; at 50% efficiency about ${rock50:.1f} with freight and fee","N fail; soluble P fail; raw rock needs {:.0%} efficiency and fast dissolution, not shown; class B-C".format(rockneed),"usgs_n; usgs_p; intratec_tsp; jones2014","D on S and A; U"],
["Artificial upwelling","none opened","-",f"net removal not established: drawdown largely offset by CO2 brought up. Even with no offset, {upw:,.0f} m3 of deep water per t, so $5 buys ${5/upw:.5f}/m3","fail as documented","oschlies_au_2022","S; D"],
["Electrochemical direct ocean capture (partly covered)","<$100 technology alone","no seawater handling, MRV or storage","system cost $500-700 co-located","fail","socdr3","S"],
["BECCS on flue gas (partly covered)","$13-15 low end of broad ranges","varies","ethanol floor without any separation is already $17.5; Stockholm Exergi capital charge alone about $124","fail","socdr3; biogenic note","S; D (sibling)"],
["Microbially accelerated weathering of native soil silicates (added in check)","none opened","-",f"seed treatment ${inoc:.0f}/ha over {mm:.1f} t/ha (mesocosm) plus MRV = ${m_c:.0f}/t (best ${m_f:.0f}); the field paper's upper limit of {mf:.1f} t/ha/y gives ${m_paper:.1f}-{m_field:.1f}",f"OPEN: under $5 needs about {need:.1f} t/ha/y, seen only as an upper limit in one season by the company selling it; at 7.4 t/ha/y all feldspar in the layer would be gone in "+f"{yrs[0]:.0f}-{yrs[1]:.0f} years","timmermann2025; mcm_preprint; nebraska; mrv note","S; D; A"],
["Electrolytic seawater mineralization (added in check)","none opened","-",f"ideal acid-base splitting for carbonate about ${esm:.0f}/t at $30/MWh; hydrogen sales excluded","fail","waters note","D"],
])
L=['route','variant','evidence_class','basis_year','gross_cost_usd_per_t','net_factor','net_cost_usd_per_net_t','lowest_credible_usd_per_net_t','durability_class','scale_mt_per_yr_at_that_cost','items_included','items_missing','binding_constraint','source_keys','tag']
w('ledger.csv',L,[
['coverage','biomass sinking: residue logistics line only','AI arithmetic on a design cost','2007$',f'{residue:.0f}','','','','B','','harvest to reactor throat','grower payment, sinking, MRV','residue logistics','inl_logistics','D'],
['coverage','microalgae burial, realistic','model','as published','661','','661','181','B','','growth, processing, burial','','cultivation','brunel_algae','S'],
['coverage','timber in buildings: wood purchase only','AI arithmetic on assumed price','2025',f'{wood:.0f}','','','','C','','wood','everything else','wood price','rs2018','A'],
['coverage','ocean N fertilisation: ammonia line only','AI arithmetic on published price','2025',f'{nh3:.0f}','','','','B-C','','ammonia at 100% efficiency','delivery, export losses, MRV','nitrogen','usgs_n','D'],
['coverage','ocean P fertilisation, soluble phosphate, C:P 300-106: phosphate line only','AI arithmetic on published price','2025',f'{p300:.1f}-{p106:.0f}','','','','B-C','','phosphate at 100% efficiency','delivery, iron, export and air-sea losses, MRV','phosphate price','intratec_tsp','D'],
['coverage','ocean P fertilisation, raw rock, C:P 300, 50% efficiency','AI scenario','2025',f'{rock50:.1f}','','','','B-C','','rock, freight, registry fee','iron, dissolution, monitoring beyond fee','rock does not dissolve fast','usgs_p; mrv note','D on A'],
['coverage','microbial weathering, mesocosm uptake','AI arithmetic on a laboratory preprint','2025',f'{m_c:.0f}','','',f'{m_f:.0f}','A','','seed treatment, MRV with published fee, 15% overhead','life-cycle emissions, source of cations','uptake per hectare','mcm_preprint; nebraska; mrv note','D on A'],
['coverage','microbial weathering, field upper limit','AI arithmetic on one company-funded field season','2025',f'{m_paper:.1f}-{m_field:.1f}','','','','A','','seed treatment, MRV, 15% overhead','life-cycle emissions, source of cations, persistence','uptake is an upper limit','timmermann2025; nebraska; mrv note','D on A'],
])
w('sources.csv',['key','url','what_was_read','date_opened','status'],[
["socdr3","https://www.stateofcdr.org/asset/SoCDR-Ed3_Chapter-10_Final.pdf","Fig. 10.1 and method cost paragraphs","2026-12-31","opened"],
["rs2018","https://raeng.org.uk/media/j1sg4p5w/greenhouse-gas-removal.pdf","Table 2 (p.67); section 2.7","2026-12-31","opened"],
["puro","https://puro.earth/carbon-removal-methods","method list (fetch summary)","2026-12-31","opened"],
["isometric","https://isometric.com/protocols","protocol families (fetch summary)","2026-12-31","opened"],
["frontier","https://frontierclimate.com/portfolio","portfolio by pathway (fetch summary)","2026-12-31","opened"],
["xprize","https://www.xprize.org/prizes/carbonremoval","winners and finalists (fetch summary)","2026-12-31","opened"],
["griscom_si","https://bpb-us-e1.wpmucdn.com/blogs.cornell.edu/dist/2/7553/files/2017/11/Griscom2017_Natural-climate-solutions_and_supplement-1be1idj.pdf","Table S4 (p.23-25)","2026-12-31","opened"],
["inl_logistics","https://inl.gov/content/uploads/2023/07/Tech-Memo-Model-Analysis.pdf","total logistics cost per dry metric ton","2026-12-31","opened"],
["brunel_algae","https://bura.brunel.ac.uk/bitstream/2438/33733/2/FullText.pdf","Figure 4 discussion","2026-12-31","opened"],
["raven2026","https://bg.copernicus.org/articles/23/3755/2026/bg-23-3755-2026.pdf","searched text for cost terms; none found","2026-12-31","opened"],
["oschlies_au_2022","https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.841894/full","conclusions (fetch summary, first 100,000 characters)","2026-12-31","opened"],
["graphyte","https://graphyte.com/news-highlights/graphyte-announces-worlds-first-permanent-affordable-and-scalable-carbon-removal-solution/","claim of under $100/t","2026-12-31","opened"],
["jones2014","https://ui.adsabs.harvard.edu/abs/2014IJCCS...6..391S","search summary only; abstract page returned 405 after redirect","2026-12-31","could_not_open"],
["ipcc_ar6_ch12","https://www.ipcc.ch/report/ar6/wg3/chapter/chapter-12/","403","2026-12-31","could_not_open"],
["nasem2022","https://www.nationalacademies.org/read/26278/chapter/2","bot-protection page only","2026-12-31","could_not_open"],
["nasem2019","https://nap.nationalacademies.org/catalog/25259","not requested after the same host blocked the 2022 report","2026-12-31","could_not_open"],
["ipcc_ar6_ch12_pdf","https://www.ipcc.ch/report/ar6/wg3/downloads/report/IPCC_AR6_WGIII_Chapter_12.pdf","403 (checker, one try)","2026-12-31","could_not_open"],
["nasem2022_nap","https://nap.nationalacademies.org/catalog/26278/a-research-strategy-for-ocean-based-carbon-dioxide-removal-and-sequestration","403 (checker)","2026-12-31","could_not_open"],
["nasem2019_page","https://www.nationalacademies.org/projects/DELS-BASC-16-03/publication/25259","bot-protection page only (checker)","2026-12-31","could_not_open"],
["isometric_list","https://www.icao.int/sites/default/files/environmental-protection/CORSIA/TAB/2026/Isometric_MCA-form_April2026.pdf","list of 17 published protocols (16 removal, 1 landfill methane)","2026-12-31","opened"],
["nrdc_of","https://edf.org/content/ocean-fertilization","ocean fertilization fact sheet citing NASEM 2022: nutrients, under $50 per ton, 10-100 years","2026-12-31","opened"],
["bousfield2022","https://ueaeprints.uea.ac.uk/84808/1/1_s2.0_S0301479722006673_main.pdf","abstract, introduction and discussion: carbon price that matches logging income","2026-12-31","opened"],
["usgs_n","https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-nitrogen.pdf","ammonia price, 2025e $450 per short ton","2026-12-31","opened"],
["usgs_p","https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-phosphate.pdf","phosphate rock, 2025e $100 per metric ton f.o.b. mine","2026-12-31","opened"],
["intratec_tsp","https://www.intratec.us/solutions/primary-commodity-prices/commodity/triple-superphosphate-prices","Morocco export $616 in May 2026, +28% on the year (fetch summary; page calls data illustrative)","2026-12-31","opened"],
["timmermann2025","https://doi.org/10.1111/gcb.70216","full text via PubMed Central PMC12046632: field and mesocosm results, conflicts of interest","2026-12-31","opened"],
["mcm_preprint","https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4145/","abstract and referee remarks (fetch summary)","2026-12-31","opened"],
["nebraska","https://cropwatch.unl.edu/cutting-seed-treatment-costs-midwest-soybean/","biological seed treatment $9.00-9.20/acre (fetch summary)","2026-12-31","opened"],
["snexplores","https://www.snexplores.org/article/stashing-more-co2-in-the-ocean-could-slow-climate-change","403","2026-12-31","could_not_open"],
])
