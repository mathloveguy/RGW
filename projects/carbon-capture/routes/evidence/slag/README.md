# Slag carbonation: what has actually been measured (evidence hunt, 31 Dec 2026)

Tags: [S] read in an opened source, [D] derived here, [U] snippet or secondary citation only.
Values, conditions and sources: `slag_data.csv`, `sources.csv`. Much was read from PDF text
extraction or fetch summaries; check the table or page before quoting a number in print.

## Bottom line

No source opened here gives a CO2 uptake-against-time curve for BOF, EAF or ladle slag in
plain air or in 1-10 % CO2 at ambient temperature and pressure. That is the number the slag
routes need most, and they should keep treating it as **assumed**.

## The three numbers that matter most

1. **Uptake by slag left outdoors, about 9-107 kg CO2/t, against a capacity of about 300.**
   - Legacy slag after about 30 years: "9-29 g CO2/kg slag" [S]
     ([Khudhur 2023](https://eprints.gla.ac.uk/305731/1/305731.pdf); mostly slow melilite).
   - Outdoor storage simulation: "18-107 kg-CO2/t-slag depending on the particle sizes" [S,
     abstract; duration and sizes not given]
     ([Purdue 2025](https://docs.lib.purdue.edu/icdcs/2025/ddm/2)).
   - Capped BF heap at Consett: "3.6% of the TC capture potential" used (0-12.1 %); capacity
     296-337 kg CO2/t; borehole CO2 about 85 ppm against 403 ambient [S]
     ([Pullin 2019](https://eprints.whiterose.ac.uk/id/eprint/148854/16/acs.est.9b01265.pdf)).
     The authors judge it "probable" that CO2 supply limits that heap; low water, the topsoil cap and
     slow melilite are also named. One visit, three boreholes.
   - Additionality: subtract what the slag would take up anyway. A buried heap gives a low
     baseline; a thin, wetted, ageing stockpile may not.
2. **CO2 in-gassing on open leachate: about 2 (quiet wetland) to 65 (cascading stream) g
   CO2/m2/day, upper bound** [D = 0.44 x CaCO3 rate]. Measured CaCO3 rates: Howden Burn
   147 (8-259), Dene Burn 31 (7-116), wetland 5 (1-10) g/m2/day [S, Table 1,
   [Mayes 2018](https://eprints.whiterose.ac.uk/132184/1/Mayesetal%202018%20EST%20-%20Atmospheric%20CO2%20sequestration%20in%20iron%20and%20steel%20slag%20%281%29.pdf)].
   These are Ca load losses, not gas flux measurements; only 54-99 % of the carbon was
   atmospheric. The same paper's annual totals (Table 2) imply lower per-area rates for
   Howden than the Table 1 median [D], so treat the upper end with care.
3. **Leachate calcium: about 11-1,080 mg/L in the field; a high pH does not show that it is saturated.**
   - Ca(OH)2 equilibrium about 20 mmol/L (800 mg/L); Consett streams only 1-5 mmol/L [S,
     Mayes 2018], falling from 104 to 79 mg/L along Howden Burn [S, Hobson thesis].
   - Lake Calumet slag fill, all four sites: **0.27-27 mmol/kg**. Site 4 (pH 12.5) 27; site 7 (pH 12.2) 18;
     site 3 pond (pH 11.2) 0.82; site 2 spring (**pH 12.2**) only **0.27**, a sodium-sulfate water high in
     organics and carbonate [S, Table 2,
     [Roadcap 2005](https://www.csu.edu/cerc/documents/GeochemistryofExtremelyAlkalinepH12GroundWaterinSlagFilledAquifers2005.pdf)].
   - Sealed batch at only 10 g/L: 2.5 mmol/L at 24 h, 3.4 at 50 days [S,
     [Hobson thesis](https://etheses.whiterose.ac.uk/id/eprint/20280/1/Hobson_AJ_SEE_PhD_2017.pdf)
     section 5.3.3]. This is too dilute to say what a packed column reaches.

## Other items asked for

- **Faster conditions (not ambient, not usable for plain air):** BOF about 80 kg/t at 10 % CO2
  but 100 C, 10 bar, 24 h; thin film 129-195 kg/t at 40 % CO2, 50 C, 7-10 bar [S,
  [Baciocchi 2016](https://www.frontiersin.org/journals/energy-research/articles/10.3389/fenrg.2015.00056/pdf)].
  EAF 58 kg/t with pure CO2 at 5 bar, room temperature, 3 h [S,
  [Omale 2019](https://doi.org/10.1016/j.heliyon.2019.e02602)]. A 15 % CO2, 20 C, 72 h EAF
  run gave only 14.7 kg/t [U, review table]. A 7 um, 100 % humidity, 7.2 % CO2 model predicts
  "a few days" for BOF/EAF ([Myers 2022](https://www.jstage.jst.go.jp/article/isijinternational/62/12/62_ISIJINT-2022-091/_html/-char/en)); it is a model.
- **Lime:** Ca(OH)2 6.5-17 wt% in BOF at the converter outlet, 27-28 wt% in stored samples
  (different samples, not a time series; assumed mineralogy) [S, Baciocchi 2016 Table 2].
  Water-reactive free lime below about 2 % after 6 months' ageing [S,
  [abstract 1982](https://www.jstage.jst.go.jp/article/tetsutohagane1955/68/6/68_6_641/_article)].
  No consumption rate and no free-lime values for EAF or ladle slag were found.
- **V and Cr:** air contact raised V in 6-month block leaching (859 against 493 ug/L sealed)
  while lowering Ca (23.5 against 85.2 mg/L) and pH (8.0 against 11.9); Cr 6.5-9.6 ug/L [S,
  Hobson Table 4.5]. A reedbed removed 98 % of Ca and 90 % of Cr but not V [S,
  [Gomes 2019](https://doi.org/10.1016/j.jenvman.2019.04.127)]. V is the constraint on any
  sprayed or leached design.
- **Decline with age:** one Consett burn's calcite saturation fell significantly over 37 years;
  the larger one showed no decline [S, Mayes 2018]. No pore-volume curve was found.
- **Permeability:** nothing usable. A snippet says crusting lowers saturated hydraulic
  conductivity of BOF slag [U]; no gas permeability values. Pullin suggests shallow,
  uncapped piles for water and gas movement [S], as a proposal, not a measurement.
- **Ageing with water sprays:** sources say steel slag is weathered "months to years" [S,
  Mayes 2018]. No spray duration or water use was found.
- **Tonnage:** 420-610 Mt/y globally [S, Pullin]; USGS 2025 iron 330-390 and steel 190-290
  Mt [U, 403]. EU 2024: BF slag 19.6 Mt (reported as fully used), steel slag 16.5 Mt with
  13.5 Mt (82 %) used [S, secondary,
  [EUROSLAG relay](https://www.asa-inc.org.au/blog/2025/12/euroslag-figures-for-2024-on-the-production-and-use-of-ferrous-slag)].
  UK legacy stock above 190 Mt [U, Riley 2020 could not open]. No other country inventory and
  no landfill-against-stockpile split was found.

## Could not open

Stolaroff 2005 (spray leaching), USGS MCS 2026, Riley 2020, two 2026 ambient-carbonation
papers (MATTECH, Politecnico di Torino), a BOF crust permeability paper. Polettini,
Librandi, Ukwattage and Mayes 2008 originals were not reached.

## Measurement that would settle the routes

Fresh BOF, EAF and ladle slag at 2-3 size fractions, moist, thin layer and about 0.5-1 m
column, in 420 ppm and 5 % CO2 at 10-25 C, with TIC sampled from days to months, plus
pressure drop, drainage Ca, pH and V.

## Independent check (31 Dec 2026, second AI session)

Sources reopened: Khudhur, Pullin, Mayes, Roadcap, Hobson, Baciocchi (PDF text), Purdue (abstract page).

- **Confirmed (6):** Ravenscraig 8.7-29.2 kg CO2/t after about 30 years (four samples of centimetre-size lumps, thermogravimetry, CO2-free basis; paper quotes "9-29"); Consett 3.6 % of potential used (0-12.1 %) and 296-337 kg/t capacity (Table 3); pore gas about 85 against 403 ppm; CaCO3 rates 147, 31 and 5 g/m2/day (Mayes Table 1); 18-107 kg/t (Purdue: conference abstract, "semi-natural", sizes and duration not given); 6-month block leaching V 859/493 ug/L and Ca 23.5/85.2 mg/L.
- **Corrected:** Lake Calumet calcium 18-27 mmol/kg at pH 12.2-12.5 -> 0.27-27 across the four sites (0.27 and 18 both at pH 12.2). Field range 40-1,100 -> 11-1,080 mg/L. "Gas supply limited that heap" -> the authors' "probable" explanation.
- **Not rechecked:** Omale, Gomes, Myers, the 1982 abstract, tonnage rows. The Consett heap is capped and mostly crystalline blast-furnace slag; do not carry 3.6 % over to uncapped steel slag.
