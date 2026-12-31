# Lime-bearing wastes as a ready-made CO2 sink (evidence hunt, 31 Dec 2026)

Tags: [S] read this session, [D] derived, [A] assumed, [U] unverified. Keys refer to [sources.csv](sources.csv); quotes and figures are in [wastelime.csv](wastelime.csv).

**Bottom line.** Carbide lime is the only large candidate still rich in calcium hydroxide. Its unused tonnage is poorly measured, and an additionality claim is weak wherever it could instead replace limestone or already carbonates in the open. The only peer-reviewed air-uptake measurement found is on thin dried powder ([lab study](https://www.mdpi.com/2673-7167/6/4/81)); no measurement in a real pile was found.

## Materials

| Material | Mt/y (dry unless said) | Free Ca(OH)2 or lime | Capacity, kg CO2/t | Not otherwise used | Additional? |
|---|---|---|---|---|---|
| Carbide lime, China | 30-35 (about 50 wet) [S cciac_web] | 70-80% in wet slag at one plant [S zkg] | 416-475 dry [D]. (The preprint's 363 is a claimed uptake, not a capacity) | unsettled: about 60% unused [S hans, uncited there]; the preprint assumes 10% unused (0-80%) and the 2026 inventory 72.5% (50-90%) [S xi_si, bing_si] | Only for dumped slag that would not carbonate and has no cement or desulfurization outlet |
| Carbide lime, world | about 200, cited in passing [S bmc]; basis not shown | - | - | [U] | as above |
| Lime kiln dust, US | 1.8-3.6 [S fhwa] | free lime up to about 40% [S fhwa] | [U] | "most" stockpiled or landfilled [S] | Weak: natural uptake already counted [S bing] |
| Cement kiln dust, US 1990 | 12.9 gross, 4.6 net removed [S epa] | 0-4.4% free lime in samples [S fhwa] | low for aged dust | about 80% of surplus dumped [S fhwa] | Weak: counted as 100% carbonated in the preprint [S xi_rs] |
| Paper lime mud | [U] | mainly CaCO3; lime is reburned [S usgs] | about none [D] | dregs mostly landfilled [U] | No sink |
| Green-liquor dregs, softening sludge | [U] | mostly CaCO3 [U] | small or none | [U] | No |
| Sugar carbonation lime | [U] | CaCO3 by construction [S bing] | about none | - | No |
| Solvay distiller waste | about 1.7 t waste per t soda ash [U] | some excess lime [U] | [U] | [U] | Unknown |
| Concrete fines, returned concrete | [U] | portlandite content not sourced [U] | [U] | - | Largely counted: cement materials took up 0.84 Gt CO2 (0.71-1.00) in 2023 [S niu, abstract] |

## Stocks, composition, use

- **Stockpile:** an article in a 2022 China Calcium Carbide Industry Association newsletter says output is about 50 Mt and the accumulated stock is above 2.5 billion t [S cciac_news, foreword of the article]. The stock figure equals 50 years of current output, so treat it as doubtful.
- **Natural-uptake assumption on use:** see the unsettled utilization figures in the table; sources range from 100% used (industry association, 2016) to about 40%.
- **Moisture:** filter cake 30-40% water, dry-process slag 3-10% [S zkg]; one UAE slurry about 65% [S bmc].
- **Uses:** cement raw meal is the main one, then flue-gas desulfurization [S cciac_web, Chinese, read]. Two cement plants used 100% slag as the calcium source [S zkg, date of article not checked]. No shares by use or region were found.
- **US:** the carbide industry reburns waste hydrated lime to quicklime [S usgs].
- **Carbonation studies:** dry fixed bed at room temperature, 0.9 mol CO2/kg (about 40 kg/t); wetted at liquid:solid 0.2, 4.6 mol/kg (about 200 kg/t) [S bmc]. Feed gas was 12.5% or 100% CO2, not air.
- **Commercial projects:** a Sinopec Ningxia project (start April 2026) is to mineralize 100,000 t CO2/y using 260,000 t slag, and a million-tonne precipitated carbonate process uses blast-furnace gas [S cciac_web]. Both use industrial CO2, so neither removes it from air. No air-carbonation credit project was found.

## The three facts that matter

**1. Cement substitution is worth exactly as much as air carbonation.** Per tonne of Ca(OH)2, limestone supplying the same CaO would release 44/74 = 0.594 t CO2 on calcination. The most the same tonne can bind from air is also 0.594 t [D]. At 70-80% Ca(OH)2, both are 0.42-0.48 t per dry tonne. Carbonating slag that would otherwise enter a kiln therefore gains nothing, and the CaCO3 formed would release the CO2 again in the kiln. Slag also needs less decomposition heat than limestone [U].

**2. Thin or freshly exposed slag carbonates by itself; for deep piles there is no measurement.** A preprint (not peer reviewed) by Xi, Ma, Liu, Davis, Bing and others puts natural uptake by all alkaline industrial wastes at 0.43 Gt CO2 in 2020 [S xi_rs abstract]. It reports 363 kg CO2/t (range 324-402) for calcium carbide slag and an annual average carbonated share of 68.7% (49.9-91.9%) under stockpile disposal [S xi_rs, Table 1]. A 2026 peer-reviewed inventory also already counts carbide slag stockpile carbonation: about 0.2 Gt CO2 over 1930-2024 [S bing]. Neither number is evidence about a deep pile:

- **The 68.7% is a model parameter.** The preprint labels it "experimentally self-measured", on samples from "70 representative ash yards in China", and applies it as a pile-average for one year. Its text, supplement and data file give **no pile height, layer thickness, sample depth, slag age or sample count** for carbide slag [S xi_main, xi_si]. The only particle size given is "predominantly between 10-50 μm". The picture assumed is a pile built up in layers, new slag covering old.
- **The 0.2 Gt uses a borrowed parameter.** The 2026 paper sets one pile-average conversion, 0.66 (0.57-0.74), for lime kiln dust, lime mud, red mud and carbide slag alike. Its only source is Muriithi et al. 2013, a **South African coal fly-ash dam** aged about 20 years, applied here as one year [S bing_si, SI-3 Data 17]. It says that continuous depth profiles "were unavailable".
- **The same method fails where cores exist.** The preprint gives oil-shale ash 69% a year. Estonian drill cores show 51 of about 200 kg/t, roughly a quarter, after up to 50 years ([ash note](../ash/README.md)).
- **Supply limit.** At 420 ppm (0.77 g CO2/m3) and a generous deposition velocity of 0.5-1 cm/s [A], a surface receives at most 120-240 kg CO2/m2/y. At 363 kg/t and 1 t/m3 [A], that is **0.3-0.7 m of slag a year** [D on A]. A 10 m pile cannot reach 68.7% in a year.

**So does tilling add anything?** On slag spread in thin layers, little: powder under 75 μm approached full conversion within weeks to months in ambient air (36 C and 55% humidity for the one sample whose conditions are stated) [S aging2026]. In a deep, quickly built pile the interior is probably largely unreacted, so turning up fresh material could add uptake [D; by analogy with the Estonian and Consett cores]. That has not been measured for carbide slag. Coring one old pile for inorganic carbon by depth would settle it.

**3. Registries require the natural baseline to be subtracted.**

- **Isometric**, Open System Ex-situ Mineralization. Version 1.0 lists "Alkaline paper mill and acetylene production waste" as a feedstock [S iso10]. The version 1.1 list no longer shows that line, though it says it is not exhaustive [S iso11]. Rule in 1.1: a proponent must "quantify counterfactual carbon removals from the atmosphere that would have been durably stored (>1,000 years) as a result of natural/passive weathering under baseline conditions". The default horizon is 100 years.
- **Puro**, Carbonated Materials 2022 v3 (a later edition may exist): the baseline is what the material would have sequestered "over a time period of 50 years", and "Projects, where the baseline sequestration amount is estimated to be 50 % or more of the total amount sequestered are not eligible" (rules 5.4.1, 5.4.9) [S puro].
- **CarbonPlan:** count the difference between observed carbonate and "the carbonate formation that would have occurred absent the intervention" [S carbonplan]. 

None of the rules read states how to treat a lost cement-substitution use. That would be leakage, and fact 1 implies it can cancel the whole credit [D].

## Gaps and failures

Could not open: the Xi'an Jiaotong carbide slag review (404), the MDPI paper the sibling note cites for 32.4 Mt/y (403), a lime carbonation review at Politecnico di Milano (403), a recycled-fines paper on PMC (browser check), the Portuguese kraft-waste review (no response). Not searched in depth: USGS or GCCA kiln-dust totals today, landfill carbonation measurements, portlandite in concrete fines, Solvay waste.

## Independent check (31 Dec 2026, second AI session)

Sources reopened: Xi preprint (PDF, Table 1, supplement, data file), Bing 2026 (paper and supplement), zkg, hans, cciac_web. New source keys are in `sources.csv`.

- **Confirmed (6):** 68.66% (49.94-91.85%) and 363 (324-402) kg/t in the preprint's Table 1; about 0.2 Gt (4.5% of the total, 1930-2024) in Bing; about 50 Mt/y wet, 30-35 dry in China (trade article); filter cake 30-40% water; "仅约 40%" utilization (no citation given there); 44/74 = 0.594.
- **Corrected:** the 68.7% and the 0.2 Gt are now described as model parameters, the second taken from a coal-ash dam, not as field evidence that deep piles carbonate. 363 kg/t moved out of the capacity column. "About 60% unused" -> unsettled. "No peer-reviewed measurement from air" -> one, on thin powder.
- **Could not open:** the Springer paper `bmc` (script check): its 200 Mt/y world figure, 0.9 and 4.6 mol/kg and 65% moisture were not rechecked.
- **Not rechecked:** kiln-dust, registry, Niu and newsletter-stock rows.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../../idle_lime_e20/README.md)).
