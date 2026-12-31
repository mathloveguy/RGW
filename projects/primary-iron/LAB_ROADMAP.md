# Falsifiable Bench-Scale Experimental Roadmap

**Purpose:** Three lowest-cost physical experiments that can confirm or falsify the decisive engineering assumptions separating zero-carbon BF-grade ironmaking from unsubsidized Blast Furnaces (`$467.5/t` new-build Pilbara, `$416.0/t` brownfield reline at `$220/t` HCC; `$518.2/t` Pohang and `$532.3/t` Rotterdam seaborne greenfield, `$0/t CO₂`). None of these experiments has been performed by RGW.

## Gate 1 — Low-Temperature Acidic & Alkaline EW Diurnal Solar-Cycling Test

- **Question:** Can direct aqueous electrowinning sustain high current density and Faradaic efficiency on unbeneficiated BF-grade ores under **daily zero-current solar nights** without runaway gangue dissolution, membrane fouling, or night-time corrosion?
- **Feed:** Paired tests using real unbeneficiated **Pilbara Blend fines** (`61.5% Fe`, `4.8% SiO₂`, `2.4% Al₂O₃`, `4.2% LOI`) and **Odisha high-alumina fines** (`59.5% Fe`, `4.2% SiO₂`, `4.0% Al₂O₃`).
- **Setup & duration:** 100 cm² flow cell (parallel alkaline 50 wt% NaOH at 110 °C vs acidic FeCl₂/FeSO₄ pH 2.0 at 60 °C with ferric-ion scrubber). **500 hours** cycling `10 h ON` (solar bell curve peaking at target `j`) / `14 h OFF` (comparing drained cathodes vs 4% cathodic protection trickle current in acid).
- **Measurements:** Iron plate mass vs Faraday charge (`η_F`), steady cell voltage (`V_cell`), dissolved `SiO₂`/`Al₂O₃` concentrations in electrolyte (daily ICP-OES), NaOH/acid makeup per kg Fe plated, open-circuit mass loss during OFF intervals, and membrane pressure drop / ΔpH drift.
- **Quantitative Pass / Fail Gates (from `PHYSICS_LIMITS.md` & `frontier_contours.csv`):**
  - *Acidic EW pass:* sustained `j ≥ 2,000 A/m²` at `V_cell ≤ 2.20 V`, `η_F ≥ 88%`, acid makeup `≤ 20 kg/t Fe`, night corrosion loss `≤ 0.2%` per cycle (drained or `≤ 4%` trickle), zero progressive membrane ΔpH rise over 500 h.
  - *Alkaline EW pass:* steady dissolved `SiO₂` impact keeps `η_F ≥ 86%` AND net unrecoverable NaOH bleed `≤ 10 kg/t Fe` (without relying on >75% Bayer lime causticization efficiency), OR upstream beneficiation preserves `≥ 88%` Fe recovery.
  - *Kill / pivot criterion:* If acidic `V_cell > 2.40 V` at `2,000 A/m²` OR cell-house quotes exceed `$1,500/m²`, low-temperature EW cannot clear unsubsidized BF-BOF on Pilbara fines even with `25-day` solid iron storage.

## Gate 2 — MOE Thermal-Turndown, Electronic-Shuttle & Cr-Partitioning Test

- **Question:** What are the true **minimum non-freezing power fraction (`P_min`)**, **Faradaic efficiency (`η_F`)**, and **chromium transfer to liquid steel** of a `Cr-Fe` inert-anode MOE cell fed with real high-gangue BF fines?
- **Feed:** `PILBARA_62` and `ODISHA_60` fines dissolved in `CaO-SiO₂-Al₂O₃-MgO` slag (`10–15 wt% FeO`) at `1,550–1,620 °C`.
- **Setup & duration:** Instrumented pilot crucible/pot with sidewall heat-flux probes, freeze-lining thickness sensors, and controlled `48-hour` step-down schedule: `100% → 85% → 75% → 65%` power, plus a `3-hour` controlled `0%` blackout recovery test (with pre-planned safety tap).
- **Measurements:** Real-time `T_bath(t)`, ledge thickness `δ(t)`, cell voltage and ohmic/bubble resistance breakdown, O₂ off-gas mass balance (`η_F` vs electronic/Fe²⁺–Fe³⁺ shuttle loss), anode dimensional recession (`mm/month` equivalent), and spark-OES `wt% Cr` in every tapped metal button + slag Cr₂O₃.
- **Quantitative Pass / Fail Gates:**
  - *Steel-spec pass:* Tapped metal `Cr ≤ 0.05 wt%` (flat-steel grade) — requiring anode recession `≤ 0.71 mm/month` at `1.0 A/cm²` (60% metal partition) or lower Cr-to-metal partition verified analytically.
  - *Energy pass:* `V_cell / η_F ≤ 2.67 V` on hematite `Fe₂O₃` feed (required to hit `≤ 4.0 MWh_AC/t Fe` at `96%` rectifier efficiency).
  - *Flexibility pass:* Verified stable steady-state operation (no ledge bridging past electrode clearance) at `P_min ≤ 0.60` (and safe restart after `≥ 6 h` outage). If `P_min ≥ 0.75`, MOE must be priced with **firm clean baseload power** (`$75–$100/MWh`), not islanded solar+wind.

## Gate 3 — Fluidized-Bed H₂-DRI Cyclic Sticking & Biocarbon ESF Test

- **Question:** Can a fluidized-bed H₂-DRI reactor flex `35% ↔ 100%` on cheap **goethitic 61.5% Fe Pilbara fines** and high-alumina **Odisha fines** without defluidization/sticking, and deliver steady metallization into a biocarbon-carburized ESF?
- **Feed:** Raw unpelletized `PILBARA_62` (`4.2% LOI`) and `ODISHA_60` (`4.0% Al₂O₃`, `5.8% LOI`) fines (`<1 mm`).
- **Setup & duration:** Bench/pilot multi-stage fluidized bed (`750–850 °C`, `3.1×` H₂ recycle ratio per Baur–Glässner equilibrium) paired with batch slag-smelting crucible test. **100 hours** with **8 diurnal ramp cycles** (`100% → 35% → 100%` gas flow/temperature hold).
- **Measurements:** Bed ΔP fluctuations (early sticking/agglomeration signature), fines carryover/attrition loss, achieved metallization fraction (`MR`), total H₂ purge/moisture losses, ESF slag viscosity (especially for `ODISHA_60` `Al₂O₃ > 22%` fluidity boundary), `FeO` loss to slag, and `CO`/`CO₂` mass balance with biocarbon vs anthracite.
- **Quantitative Pass / Fail Gates:**
  - *Fluidization pass:* Zero irreversible defluidization across 8 ramp cycles to `35%` flow with `MR ≥ 92%` and Fe carryover loss `≤ 4%`.
  - *ESF pass:* Total melter SEC `≤ 620 kWh/tHM` (hot DRI) with slag `FeO ≤ 3 wt%` and sustained tapping fluidity on `ODISHA_60` using dolomite/MgO flux at `≤ 380 kg slag/tHM`.
  - *Emissions pass:* Full life-cycle audit of biocarbon sourcing (ensuring sustainable biomass, non-fossil supply) and quantification of residual `CaCO₃` calcination process CO₂ (`~0.06–0.12 t CO₂/t steel` unless electric calciner + CCS or non-carbonate flux).
