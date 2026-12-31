# Falsifiable Lab & Pilot Roadmap: Zero-Carbon Primary Cement Without CCS

These three gates test the decisive physical bottlenecks identified in `cement_chem.py`, `cement_frontier.py`, and `cement_dispatch_lp.py` before committing pilot capital.

## Gate 1 — Direct Mafic/Basalt Electrochemical Dissolution (Moving Beyond Wollastonite)
- **Why this is the #1 gate:** Commercial wollastonite mining is only **`1.2 Mt/yr`** (`0.03%` of global cement!), reserves `~100 Mt`. Anorthite refinery cement is capped by the **`145 Mt/yr` global alumina market** (`3.5%` of global cement!). BF slag is capped at **`~6.5%`** and declining as steel decarbonizes. **Only abundant mafic rocks (basalt, gabbro, anorthosite), ultramafic silicates (olivine/serpentinite), or recycled concrete fines can replace 100% of Portland cement.**
- **Experiment:** Continuous 500-hour ambient pH-swing electrolyzer bench cell (`j ≥ 1,000 A/m²`) fed with crushed unrefined basalt (`~10–14 wt% CaO`) or mafic slag (`~35–40% CaO`).
- **Measure:**
  1. Actual operating `V_cell(t)` and Faradaic efficiency to `Ca²⁺ → Ca(OH)₂` precipitate (vs. parasitic `Fe²⁺/Fe³⁺`, `Mg²⁺`, and `Al³⁺` co-dissolution/bleed).
  2. Membrane fouling rate & acid/reagent makeup cost (`$/t cement`).
  3. Diurnal solar cycling stability (`10% ↔ 100%` load, 200+ cycles) with zero dry-out or carbonate scaling.
- **Pass / pivot threshold:** Requires `V_cell ≤ 2.4 V`, `FE_Ca ≥ 75%`, net consumable makeup `≤ $20/t cement`, and no unrecoverable membrane scaling at `500 h`.

## Gate 2 — ASTM C150/C1157 Structural Performance & Durability (Without Alumina Subsidy)
- **Hypothesis tested:** Zero-clinker `Ca(OH)₂ + reactive SiO₂` (or Mg-carbonate) binders achieve 28-day compressive strength `≥ 42.5 MPa`, equivalent slump/workability, and chloride/freeze-thaw durability matching OPC **without** requiring high-purity specialty wollastonite or thermal clinker firing.
- **Experiment:** Standardized mortar/concrete prism testing (`ASTM C109`, `C1202` RCPT, `C666` freeze-thaw) across 3 batches made from Gate 1 real impure basalt/slag precipitate (`≤ 50%` purified).
- **Kill / pivot threshold:** Fails structural drop-in criteria if 7-day strength `< 20 MPa`, 28-day `< 38 MPa`, or shrinkage/alkali-silica expansion exceeds ASTM C1157 limits. (Pivot Mg-carbonate strictly to precast masonry/blocks.)

## Gate 3 — Near-Term `LC³-50` + Electric Flash Calciner Deployment & Clay Assay
- **Why this runs in parallel *now*:** `LC³-50` (`$72.0/t` at `$50/MWh` vs. `$71.2/t` OPC!) is **already at cost parity with `$0/t CO₂`**, cuts CO₂ **45% vs. pure OPC (`32%` vs. global avg 0.74 clinker factor)**, and covers **100% of global kaolinitic clay supply regions** — cutting **12.3 Gt CO₂ (coal kiln)** to **21.9 Gt CO₂ (with electric clinker kiln)** cumulatively over 2030–2060.
- **Experiment:** Regional low-grade kaolinitic clay assay (`≥ 40 wt%` kaolinite) + 750–850 °C electric flash-calciner trial verifying color control, metakaolin reactivity (`R³` test), and concrete pumpability on local aggregates.
- **Decision rule:** Deploy `LC³-50` immediately where local clay assays pass and kiln retrofit CAPEX stays `< $100/(t/yr)`; note that **it does not hit zero CO₂** (leaves `255–410 kg CO₂/t`), so R&D capital must remain focused on Gate 1 for the final 40–60% elimination.
