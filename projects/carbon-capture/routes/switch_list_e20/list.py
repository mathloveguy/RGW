#!/usr/bin/env python3
"""List of cheap land/water/sea management switches, ranked by implied floor.
AI desk work. Floor = cheapest cost / highest gain, US$ per t CO2, no deductions.
Tags: U = published figure seen in a search extract only; D = derived by us from one;
A = our assumption or recall from memory (no source opened). Writes list.csv."""
import csv, os

A30 = 0.075 / (1 - 1.075 ** -30)   # one-off cost to a yearly cost, 7.5 %, 30 years

def once(x):
    return x * A30

# key, switch, biome, type, cost $/ha/y, cost tag, gain tCO2/ha/y, gain tag, programme, doubt, sources
R = [
 ("wolves","Restore wolves to cut moose browsing","boreal forest","removal",0.5,"A",1.91,"U","Yellowstone/North American wolf recovery (not run for carbon)","Gain is a conference abstract model; sign reverses in grasslands","s03"),
 ("parks_avoid","Fund guards for existing forest reserves","tropical forest","avoidance",1.57,"D",2.5,"A","Many protected-area budgets","Baseline clearing assumed; leakage; not removal","s19"),
 ("peat_trop","Block canals in drained tropical peat","tropical peatland","avoidance",once(250),"D",23.6,"U","Indonesia peat restoration","Emission stop, not removal; canals blocked poorly; fire","s08;s05"),
 ("rinderpest","Keep wild grazers numerous (disease control, anti-poaching) so fire falls","savanna","removal",1.57,"D",1.76,"A","Serengeti (rinderpest eradication)","One ecosystem; the recovery has already happened; per-ha gain recalled","s02;s19"),
 ("beaver","Let beavers rebuild wetlands","temperate stream valleys","removal",once(500),"A",37.0,"U","Beaver releases (UK, US, Switzerland)","One Swiss site, mostly dissolved-carbon budget; valley floors only","s13"),
 ("liana","Cut lianas on crop trees in logged forest","tropical forest","removal",once(1.5),"U",0.107,"D","Trials (Sabah, Putz et al.)","Gain is a scenario average; one-off cost excludes finding and supervising","s23"),
 ("legume","Oversow legumes into pasture","grassland","removal",once(50),"A",3.67,"U","Australian soil carbon method lists it","Top of a cross-practice range; nitrous oxide; soil may not gain at depth","s07;s24"),
 ("encroach_list","Stop clearing woody regrowth on grazing land","semi-arid rangeland","removal",3.0,"A",2.57,"A","Australian human-induced regeneration (closed 2023)","Rain drives thickening; would often regrow unpaid; soil can lose","s11;s18"),
 ("graze_balance","Lower stocking to a balance quota","temperate grassland","removal",5.3,"D",3.67,"U","China grassland subsidy, balance zone","Payment far below herders' asking price, so compliance doubtful","s25;s24"),
 ("elephant","Protect forest elephants","tropical forest","avoidance",1.57,"D",1.0,"A","Central African parks","Model; stock change takes centuries; guarding can cost far more","s14;s19"),
 ("fire_excl","Keep fire out of mesic savanna","savanna","removal",2.0,"A",1.28,"U","Kruger burn experiment (research)","60-year average; fuel builds up; cost assumed","s30"),
 ("early_burn_seq","Early dry-season burning, extra tree and dead biomass","tropical savanna","removal",0.5,"A",0.22,"U","Australian savanna fire method","Back-of-envelope gain; registered projects partly already funded","s01"),
 ("fmnr","Farmers keep and tend tree sprouts (FMNR)","Sahel cropland","removal",once(57),"U",1.83,"D","Great Green Wall countries (140,000 ha)","Farm labour 10-20 days/ha/y left out; much spreads unpaid","s26"),
 ("china_ban","Fence and rest degraded grassland","temperate grassland","removal",16.0,"D",4.77,"U","China Returning Grazing to Grassland","Rate pools cropland abandonment; inorganic carbon loss; grazing moves","s06;s25"),
 ("watertable","Raise water table 10 cm on farmed peat","temperate peat cropland","avoidance",30.0,"A",9.0,"A","Dutch/German water management","Avoidance only; yield loss; methane","s08"),
 ("savanna_kenya","Planned rotation on communal rangeland","tropical rangeland","removal",2.0,"A",0.55,"U","Northern Kenya carbon project (suspended)","Never measured; meta-analysis found no effect","s26;s18"),
 ("tidal","Reopen tidal flow to freshened marsh","salt marsh","avoidance",once(1000),"A",20.0,"A","US tide-gate and culvert replacements","Methane avoidance; few sites; engineering cost varies","s17"),
 ("steppe","Leave marginal cropland to return to steppe","temperate steppe","removal",20.0,"A",3.81,"U","Conservation Reserve type schemes","Already happened in Russia unpaid; recultivation reverses; top-soil only","s27"),
 ("mangrove","Dig channels to restore mangrove hydrology","mangrove","removal",once(1394),"U",24.1,"D","West African community channel works","Generic burial rate, not this method; tenure","s28;s09"),
 ("rewild_pest","Control deer, goats, possums in native forest","temperate forest","removal",6.7,"D",1.2,"D","New Zealand DOC wild animal control","Gain is an advocacy national figure; must be repeated forever","s15;s16"),
 ("vfence","Virtual collars to enforce rotation","rangeland","removal",10.0,"A",1.7,"U","Vence, Nofence users","Collar cost per ha assumed; soil gain unmeasured","s29;s11"),
 ("ethio","Community exclosures","dry tropical hills","removal",10.0,"A",2.2,"D","Tigray exclosures; EthioTrees","Lost grazing shifts elsewhere; stock, not measured flux","s20"),
 ("imperata","Firebreaks and assisted regeneration on Imperata","tropical grassland","removal",once(579),"U",7.3,"U","Philippine assisted natural regeneration","One-site rate; protection after year 3 omitted","s26"),
 ("ifm","Pay to lengthen harvest rotation","temperate forest","removal",24.7,"U",3.7,"A","Family Forest Carbon Program (US)","Owners who would not cut enrol; harvest moves","s21"),
 ("amp","Prescribed or adaptive grazing payment","rangeland","removal",12.3,"U",1.7,"U","US NRCS practice 528","Meta-analyses disagree; may be nil at depth","s11;s22;s26"),
 ("trawl","Close ground to bottom trawling","shelf seabed","avoidance",7.75,"U",0.75,"A","Marine protected areas","How much disturbed carbon reaches air is disputed; effort moves","s31"),
 ("boreal_fire","Suppress boreal and tundra fires on carbon-rich ground","boreal permafrost","avoidance",None,"",None,"","Yukon Flats refuge (published $12.63 per t)","Avoidance; model elasticity; fire returns; per-ha figures not found","s04"),
 ("restock_peat","Block ditches in drained peat","boreal/temperate peat","avoidance",once(1470),"D",9.0,"A","Scotland Peatland Action","Mostly avoidance; methane early","s08;s32"),
 ("phos","Add phosphorus or lime to poor pasture","grassland","removal",30.0,"A",1.8,"A","Fertiliser programmes","Fertiliser emissions; not a switch at a few dollars","-"),
 ("deep_grass","Sow deep-rooted tropical grasses","tropical savanna pasture","removal",once(150),"A",3.7,"A","Brachiaria adoption (Brazil, Colombia)","Adopted unpaid for yield; old high rates unconfirmed","-"),
 ("early_burn_avoid","Early dry-season burning, less methane and nitrous oxide","tropical savanna","avoidance",0.5,"A",0.038,"D","West Arnhem Land Fire Abatement","Avoidance; cost assumed, not found","s01;s33"),
 ("halfmoon","Dig half-moon water pits","Sahel degraded land","removal",once(80),"U",0.32,"U","Niger land rehabilitation","Labour heavy; adopted for crops; carbon figure unverified","s34"),
 ("nfert","Nitrogen-fertilise N-poor boreal forest","boreal forest","removal",20.0,"A",1.5,"A","Swedish and Finnish forestry","Nitrous oxide, runoff; foresters already do it for wood","-"),
 ("notill","Stop ploughing","cropland","removal",5.0,"A",0.37,"A","No-till programmes","Carbon moves upward in the profile; often no net gain","s26"),
 ("seagrass","Reseed eelgrass","coastal seagrass","removal",once(1200),"D",2.9,"D","Virginia Coast Reserve","Burial dating bias; few suitable bays","s09"),
 ("cover","Sow cover crops","cropland","removal",50.0,"A",2.05,"U","Many farm schemes","Stops after about 20 years; seed cost","s26"),
 ("otter","Protect or return sea otters (urchin control)","kelp coast","removal",7.75,"A",0.21,"D","Alaska/BC otter recovery","Mostly a standing kelp stock, little burial shown","s35;s31"),
 ("passive","Leave former pasture to regrow as forest","tropical forest","removal",None,"",None,"","Brazilian regrowth (published floor $16 per t, study note)","Rent, not management, is the cost; often cut again","-"),
 ("cheatgrass","Spray cheatgrass so sagebrush steppe holds","semi-arid steppe","avoidance",once(150),"A",0.093,"D","Great Basin herbicide programmes","Carbon difference tiny; topsoil can even fall","s36"),
 ("saltbush","Plant saltbush on saline land","dryland","removal",once(400),"A",1.8,"A","Western Australia revegetation","Establishment cost; grazed back","-"),
 ("urchin","Kill urchins to regrow kelp","rocky reef","removal",once(6000),"U",1.0,"A","Tasmanian and NZ culling trials","Repeat culling; carbon burial unproven","s37"),
 ("whale","Let great whales recover","open ocean","removal",None,"",None,"","Whaling moratorium","About 0.6 Mt CO2/y worldwide at full recovery; already in force","s12"),
 ("fishban","Leave mesopelagic and large fish unfished","open ocean","avoidance",None,"",None,"","None","No per-area figure; sinking flux unmeasured","s12"),
 ("iron","Add iron to high-nutrient low-chlorophyll sea","Southern Ocean","removal",None,"",None,"","Research experiments only","No per-hectare figure found; export and verification; London Protocol","s12"),
 ("pleist","Dense large grazers to keep permafrost cold","tundra","avoidance",None,"",None,"","Pleistocene Park","Small experiment; no cost or flux per ha used","-"),
 ("birdrat","Remove rats from seabird islands","islands and reefs","removal",None,"",None,"","Island eradications","Very small area; carbon not quantified here","-"),
 ("pigs","Control feral pigs that root up soil","wetlands, forests","avoidance",None,"",None,"","Pest programmes","No figure found","-"),
 ("biocrust","Inoculate soil crusts on drylands","drylands","removal",None,"",None,"","Chinese desert trials","No figure found; likely hundreds of dollars","-"),
 ("rxfire","Thin and prescribed-burn dense dry forest","temperate forest","avoidance",once(1500),"A",1.0,"A","US hazardous fuel programmes","Removes carbon now to save some later; often net nil","-"),
 ("reduced_impact","Reduced-impact logging rules","tropical forest","avoidance",5.0,"A",1.0,"A","FSC and concession rules","Avoidance; enforcement; timber shortfall moves","-"),
 ("native_moor","Stop burning heather moorland","temperate upland","avoidance",5.0,"A",0.5,"A","English deep-peat burning ban","Evidence contested; already regulated","-"),
]

rows = []
for k, sw, biome, typ, c, ct, g, gt, prog, doubt, src in R:
    floor = None if c is None else c / g
    basis = "" if floor is None else ("published_both" if ct in "UD" and gt in "UD" else "part_assumed")
    rows.append(dict(key=k, switch=sw, biome=biome, type=typ,
        cost_usd_per_ha_yr="" if c is None else f"{c:.3g}", cost_tag=ct,
        gain_tco2_per_ha_yr="" if g is None else f"{g:.3g}", gain_tag=gt,
        floor_usd_per_t="" if floor is None else f"{floor:.2g}", basis=basis,
        cost_within_5_usd="" if c is None else ("yes" if c <= 5 else "no"),
        programme=prog, main_doubt=doubt, source_ids=src, _f=floor))
rows.sort(key=lambda r: (r["_f"] is None, r["_f"] or 0, r["key"]))
for i, r in enumerate(rows, 1):
    r["rank"] = i if r["_f"] is not None else ""
    del r["_f"]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "list.csv")
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, ["rank"] + [x for x in rows[0] if x != "rank"], lineterminator="\n")
    w.writeheader(); w.writerows(rows)
