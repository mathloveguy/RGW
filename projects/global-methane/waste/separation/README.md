# Weigh the recovered paste before buying a scraper

[Four drawing sheets](output/pdf/R6.pdf) · [P6 at 45° on a flat track](hardware/P6-45-flat.step) · [Wave track](hardware/P6-45-W16.step) · [Ribbed control](hardware/R6.step) · [Blank trial](bench.csv)

**Try a short plain insert first.** The fixture separates material actually delivered to a removable receiver from material displaced along the surface. The intended application is a **flat transfer surface** upstream of an existing, authorized recovery process. No loose packaging, belt, process gas or waste is needed to compare clean samples.

A thin continuous wiping edge backed by longitudinal ribs (R6) gave generous space for a bead of paste. A much simpler 0.35 mm plain sheet at 45° (P6) tracked the surface more closely in our elastic model. Ask the lab for these two sections, P8 and the best available commercial blade before paying for a custom profile. None has demonstrated a saleable yield, durability or additional methane destruction.

## What changed the decision

The [first sweep](results/plate.csv) tested 804 sections as elastic plates. A [3-D screen](results/sections.csv) compared 562 sections. The final numerical test used five designs, eight diagnostic profiles and 128 off-grid challenges, followed by three designs at steeper angles. The challenges vary transverse waves, dents, stock tolerance, load, contact stiffness, drag, elastic modulus and angle. They are deterministic stress tests. The rows below are over admissible off-grid cases only. Angles include a ±3° perturbation.

| Insert and nominal angle | Valid cases | 90th percentile mean edge gap | Smallest space below jaw | Largest peak strain |
|---|---:|---:|---:|---:|
| P6 at 30° | 125/128 | 0.003 µm | 0.27 mm | 2.70% |
| P6 at 45° | 128/128 | 0.70 µm | 1.83 mm | 2.73% |
| P8 at 45° | 128/128 | 16.27 µm | 3.61 mm | 1.64% |
| R6 at 30° | 128/128 | 5.21 µm | 7.10 mm | 1.37% |
| R6 at 45° | 128/128 | 10.43 µm | 12.08 mm | 1.37% |

See [30° results](results/summary.csv) and [45° results](results/rotated.csv). At 30° P6 reversed its edge in three cases. Another 34 admissible cases put the jaw within 0.70 mm of the clean surface. At 45° the largest P6 mean gap was 23.03 µm. A good percentile can hide poor individual runs. Stop if the crest of the accumulating material approaches the jaw.

A zero gap includes compression of a modeled contact spring. In the [16 mm wave alignment test](results/phase.csv) the R6 mean over the central 72 mm varied from 14.9 to 51.9 µm as stiffness rose from 3 to 300 N/mm². On the same cases P6 at 30° changed from 0.003 to 1.57 µm. The holder can still interfere. The [refinement study](results/refinement.csv) moved R6's wave gap from 14.87 to 12.73 µm. Do not convert micrometres to recovered mass. Static line contact misses smearing, shank contact, dynamic lift, wear, hysteresis and clamp slip.

## Test at one weighing boundary

1. Review the drawings, motion interlocks, guarding, fixtures and material choices with the lab. Use a clean, inert, nonabrasive surrogate. The [Habasit guide, p. 5](https://www.habasit.com/-/media/Project/Habasit/PublicWebSite/Documents/English/Products/Accesories/4580-Habasit-Belt-Scraper-Instalation-Guide-EN.pdf#page=5) provides a comparison line force of 0.1 N/mm. That is 9.6 N across 96 mm. Respect each product's own rating. Reject any unmatched or incompatible blade from this comparison. No powered belt or production use.
2. Measure the loaded dry pose first. The plate moves toward positive y. In plate coordinates the tip moves from 0 to −100 mm. At the end of travel the nominal edge remains 3 mm from the seam at −103. The removable receiver extends from −150 to −103.10. Check the complete moving envelope including fasteners and the rolled edge. Stop for any damage, unexpected force, slip, reversal, loss of alignment or contact with the receiver. Preserve the failed run.
3. Hold reference speed, applied mass, batch, temperature and elapsed time fixed. The 35 × 72 mm patch at 0.70 mm nominal thickness contains 1.764 mL. [Akhtar et al., p. 6](https://oro.open.ac.uk/43190/1/ORO%2043190.pdf#page=6) tested a different 0.7 mm deposit at 1.1 mm/s and probe gaps starting at 20 µm. These define comparison scales only. Choose the speed before the comparison. Record specimen IDs, crest positions and both force traces.
4. Use the four balanced orders on both surfaces. Restore a clean dry boundary before each pass. Secure the stage before removal. Weigh the whole receiver before and after the stroke, with no manual transfer onto it. Weigh material on the blade, track, seam and elsewhere separately. Include all reset and manual time. Apply the same conservative absolute mass uncertainty to all seven net readings, accounting for differences, drift and evaporation. A tare from a prior run is insufficient.
5. Copy [bench.csv](bench.csv), retain raw records under unique local run IDs, then run `python3 balance.py compare filled.csv > comparison.csv`. Enter seconds, newtons, grams and millimetres in the labelled columns. Use condition `ok` only for an uninterrupted run. The checker requires closure within seven bounds totaling at most 2% of input, force within 5%, and paired applied masses within 3%. It reports the conservative fractional change in delivery relative to the incumbent, drag and time. Bounds cover weighing errors only. Reject a candidate with uncertain improvement, contamination, excessive stress or no savings after costs.

## Why solids, not disturbed area

[Tuck et al., Fig. 4](https://pure-oai.bham.ac.uk/ws/files/61058071/Tuck_et_al_Cleaning_of_thick_films_using_liquid_jets_Energy_Procedia_2019.pdf#page=6) examined a much thicker deposit. Reading the plotted points at 0.199 s gives 443.9 mm² disturbed and 8.1 mm² exposed. A 0.2 s pulse would use 5.32 g of water at the stated 26.6 g/s. The 8 mm layer above the disturbed footprint occupies only 3.55 mL. The boxed 10 s point is 463.8 mm² exposed. These figures cannot establish the mass transported to a receiver. [Flexible wiper experiments](https://yakari.polytechnique.fr/Django-pub/documents/seiwert2013rp-1pp.pdf) also motivate testing residual film separately from elastic contact.

[Flexco's potato dough case](https://documentlibrary.flexco.com/W207_enUS_207_AppPro_LDfgp_031424.pdf) reports a 60% scrap reduction against an improvised cleaner. Include a commercial control. A [UK operator case, pp. 3–5](https://www.r-e-a.net/wp-content/uploads/2020/12/Estimated_Costs_of_Managing_Plastics_Arriving_at_Organics_Recycling_Facilities__AD_Case_Study_REA_181220201.pdf#page=4) already returned washings and press liquid to digestion. It estimated 422 t/year removed and paid about £130/t including haulage on 1,689 t/year of residuals. The stated 25% reduction and masses have inconsistent denominators. Reserve all 422 t for that existing process. Neither its £35,000/year wash and press cost nor its reported recovery is free value for a scraper.

At that historical fee, each £10,000/year of **incremental** cost needs 76.9 t/year of additional billable disposal avoided before any other costs. Check accessible surface residue, an accepted destination, rejected contaminants, water content, downtime, wear and labor. A gate saving on dewatering can coexist with zero extra organic recovery. Credit only independently verified changes across the source and destination including prior disposal, energy, leakage and displacement. Assign zero methane benefit today.

[Model and reproduction notes](METHOD.md)
