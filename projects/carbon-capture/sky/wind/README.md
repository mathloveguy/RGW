# Can wind alone pay for contact with ordinary outdoor air?

**The largest modeled saving comes from needing fewer sheets.** With 420 ppm dry atmospheric CO₂ and perfect absorbing walls in 4 mm gaps, the 2024 Phoenix wind record gives 11.66 million m² of active surface for a million tonnes per year. Supplying the missing pressure by fan reduces that to 5.32 million m² at the same passage length. At $30/MWh the extra electricity costs $0.066/t. Those two terms break even at **$0.139 per m²** of installed active surface before fan capital. For Alpena the corresponding figure is $0.130 per m². Wind alone looks attractive only if the larger contactor is cheap enough.

These are one-year **hydraulic and transfer screens** for capture from air. The model grants a continuously renewed sink, no regeneration downtime beyond the common availability factor, no CO₂ loss to desorption or cleanup and full exposure to fresh air. It provides no delivered price or evidence of net removal. A real wind field, reactive surface or fan can perform worse.

## Decision basis

Use [Keith et al., Tables 1 and 3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=6) and the [air benchmark](../../AIR.md). Take **1%** of case C on its original dollar basis. This allows $1.13/t at $30/MWh or $1.24/t at $60/MWh, including delivery to 15 MPa. Retain the 7.5% capital recovery factor, 90% availability and at least 74.5% removal in each operating hour. Replace the reference inlet of 400 ppm by 420 ppm on a dry basis. The target permits only 37.67 or 20.67 kWh/t if electricity were the sole expense. Table 1's 132 kWh/t compression load alone would cost $3.96 or $7.92/t for one tonne processed per air tonne. **Even free contact cannot fund that compression.** The calculations below set all downstream costs to zero when finding budgets, so any real downstream cost reduces the room for contact.

Normalize areas to **1 Mt/y of actual gross CO₂ uptake**. For a nameplate 1 Mt/y installation delivering 0.9 Mt/y, multiply areas and annual dollars by 0.9. Face area means the open cross-section perpendicular to the channels. Sheet area counts both exposed walls of every passage, including both sides of a shared sheet. Neither is a land area. Frames, idle beds, return paths, bypass clearances and service space require additional area.

## A wind and fan comparison

[All cases](comparison.csv) · [Passage lengths](lengths.csv) · [Area bounds](limits.csv) · [Wind histogram](wind_bins.csv) · [Break-even prices](boundary.csv)

For each station, choose a single reversible panel axis that maximizes the annual sum of absolute normal wind speeds on a 5° grid. Select one fixed passage length minimizing the needed open face among 13 tested lengths, under wind alone. This in-sample selection favors passive contact. Compare three ways of moving air through those same channels. Wind uses an assumed half of normal dynamic head. Fan supplies the required head from electricity. Assisted uses the wind first and supplies the balance electrically. In the powered runs the velocity is raised to the uptake or Reynolds limit. Fan efficiency is 70%. Fan cost omits the machine itself.

| Station and policy | Length mm | CO₂ recovered per pass | Open face m² | Exposed surface million m² | Mean drop Pa | Fan kWh/t | Full $1.13 budget after fan, $/m² exposed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Phoenix, wind | 200 | 84.0% | 116,643 | 11.66 | 3.33 | 0 | 1.29 |
| Phoenix, fan | 200 | 74.5% | 53,163 | 5.32 | 4.75 | 3.53 | 2.57 |
| Phoenix, assisted | 200 | 74.5% | 53,163 | 5.32 | 4.75 | 2.20 | 2.67 |
| Alpena, wind | 250 | 84.4% | 122,539 | 15.32 | 4.36 | 0 | 0.98 |
| Alpena, fan | 250 | 74.5% | 44,514 | 5.56 | 6.48 | 4.48 | 2.39 |
| Alpena, assisted | 250 | 74.5% | 44,514 | 5.56 | 6.48 | 3.16 | 2.48 |

Pressure is volume-weighted channel plus inlet and outlet drop. Recovery is CO₂-flow weighted. Slower hours improve single-pass recovery while decreasing throughput. The assigned fan work is much lower than the reference 61 kWh/t, conditional on a different contactor, very low resistance, ideal wall kinetics and no extra filter or duct losses. If the passive panel costs p per m² exposed, compare 0.075 p times the difference in exposed area with the additional annual electricity cost. A new fan investment raises this break-even p. Additional costs proportional to face area favor the assisted case. At the same powered flow, the modeled value of harvesting wind instead of using fan power alone is only about **$0.040/t** at either station. This is the available room for all added wind collection and control, including any cost of reversible operation.

Three stress tests retain the passive geometry. Reducing the available pressure fraction from 0.5 to 0.1 raises Phoenix exposure from 11.66 to 33.98 million m². Adding linear resistance of 5 Pa at 1 m/s instead raises it to 20.65 million m². Limiting exposure to 5–35 °C and 20–80% relative humidity requires 22.80 million m² in Phoenix and 33.27 million m² in Alpena. This window is an illustrative material restriction. Without it, 24.1% of Phoenix uptake occurs above 35 °C. Alpena draws 18.7% below freezing and 37.4% at or above 80% RH. These categories can overlap.

An additional water sensitivity assumes an outlet saturated over liquid water at the measured inlet wet-bulb temperature, omitting freezing hours with wet bulb below 0 °C. For each dry inlet mole, put r(e) = e/(P−e) with vapor pressure e. The positive-part gain is (1−0.000420 X) r(saturation at wet bulb) − r(ambient). For the passive layouts this amounts to 10.12 m³ of evaporated water per tonne captured in Phoenix and 2.77 in Alpena, taking 1,000 kg/m³. Eligible hours account for 99.9% and 76.3% of uptake respectively. This hypothetical wet outlet is separate from the dry transfer model. It supplies no prediction of water loss, water activity, ice or solution temperature.

## Charge for the structure separately

[Allocation calculation](allocation.py) · [Sensitivity table](allocation.csv)

Suppose the structure costs $25 per m² of open face, an illustrative charge independent of exposed material. For each passive length compute the installed price per exposed m² still affordable from the full $1.13/t after this charge. Keep the greatest of these values. For fan-only operation set the length analytically to minimize the sum of structure and power. Use that same fan geometry in the assisted case, without claiming that assisted length is optimal.

| Station | Wall condition | Wind ceiling $/m² | Fan ceiling $/m² | Assisted ceiling $/m² | Assisted length mm |
|---|---|---:|---:|---:|---:|
| Phoenix | Perfect sink | 1.385 | 2.352 | 2.431 | 155.5 |
| Alpena | Perfect sink | 1.170 | 2.265 | 2.329 | 169.3 |
| Phoenix | Bi = 1 | 0.188 | 0.412 | 0.432 | 497.9 |
| Alpena | Bi = 1 | 0.144 | 0.399 | 0.415 | 540.1 |

Bi = 1 gives the wall a finite rate coefficient k = D/gap, about 0.004 m/s near room temperature. This is a contrast in assumed uptake, with no assertion that a sorbent sustains either limit. For Phoenix at this rate and $25/m² structure, the assisted case already uses $0.2016/t of annualized structure and $0.0618/t of electricity. Every further $0.10/m² of exposed surface consumes $0.201/t. Adding $1/m² would defeat the full target before regeneration. The [table](allocation.csv) includes $5 and $100 per m² of face. Negative ceilings are deficits.

For a fixed wall law and hourly recovery floor, the design velocity at fixed gap scales with length L. Until the Reynolds limit binds, the open face needed is C/L, the exposed area is constant and fan electricity per tonne costs E L². With structure price p, minimize 0.075 p C/(10⁶ L) + E L² by choosing L³ = 0.075 p C/(2 × 10⁶ E). We cap L at the first hour to encounter the Reynolds limit. This analytic comparison covers the constant-recovery family, with no optimization over tariffs, storage or material costs.

## Transfer and hydraulic calculation

[Code](contact.py) · [MIT plane Poiseuille derivation](https://ocw.mit.edu/courses/2-25-advanced-fluid-mechanics-fall-2013/1a114d602956fa0dd328155f9b45f93d_MIT2_25F13_Couet_and_Pois.pdf#page=1)

For smooth wide plates of gap h = 4 mm at mean speed U, use pressure drop

    ΔP = 12 μ L U/h² + 1.5 ρ U²/2.

Take μ = 18 µPa s and an illustrative lumped dynamic coefficient 1.5. Compute density from moist ideal gas. The available pressure is 0.5 times ρ Wnormal²/2. Use the positive quadratic root, throttling at the largest speed consistent with the required removal and 2ρUh/μ ≤ 1,500. Electricity in kWh is the positive pressure shortfall times volume divided by 0.70 × 3.6 million. The model omits entrance development, blockage, turbulence, wakes, condensation, array competition for fresh air, stack buoyancy, speed-dependent fan efficiency and control delays. It grants either sign of normal wind, requiring a layout that can take flow in either direction. The wind record measures neither panel pressure nor throughflow.

### How long must a passage be?

Use fully developed parabolic velocity U w(z) with w = 1.5(1−z²), where z runs from 0 at the center to 1 at the wall. Retain transverse diffusion and neglect axial diffusion. For normalized concentration c and dimensionless distance θ = D x/(U h²),

    w c_θ = 4 c_zz,    c(z,0) = 1,    c_z(0) = 0.

At z = 1 impose either c = 0 or c_z = −Bi c/2. The latter represents a wall uptake rate k c with Bi = kh/D. In the perfect-wall passive cases less than 0.03% of uptake comes from hours with UL/D below 100. The quoted accuracy of the series below addresses only this differential equation.

Separate variables using −4 φ″ = λ w φ. Orthogonality with weight w gives the fraction exiting, averaged with the flow, as

    S(θ) = Σ A_j exp(−λ_j θ),
    A_j = (∫ w φ_j dz)² / ∫ w φ_j² dz,    Σ A_j = 1.

The coefficients are nonnegative since the inlet is uniform and the same weight is used to average the outlet. For the first mode set φ(0) = 1 and expand in powers z^(2j). Then a₀ = 1, a₋₁ = 0 and

    a_{j+1} = (3 λ/8) (a_{j−1}−a_j) / [(2j+2)(2j+1)].

The program uses 30 terms beyond the constant and bisects the wall condition. It integrates the resulting polynomial products by the exact moments ∫w z^(2j) dz = 3/[(2j+1)(2j+3)]. The second symmetric eigenvalue is at least 9π²/1.5 for the absorbing boundary by the min-max principle, replacing w by 1.5. For a finite nonnegative wall coefficient drop the boundary penalty to get the Neumann lower bound 4π²/1.5. Call the relevant lower bound B. Thus

    A₁ exp(−λ₁θ) ≤ S(θ) ≤ A₁ exp(−λ₁θ) + (1−A₁) exp(−Bθ).

At 74.5% recovery, the perfect-wall first mode gives λ₁ = 7.54070087, A₁ = 0.91035217 and a threshold θ between 0.16875991 and 0.16876204. For Bi = 1 the corresponding values are 1.60376613, 0.99653364 and approximately 0.84988660. Use the upper threshold for sizing the illustrative rows and the upper survival estimate for recovered mass. These are floating-point estimates with an analytical tail allowance.

### Conditional minimum areas

Even allowing a different length every hour, all wind normal to the face, its entire dynamic head available and no inlet or outlet losses, the modeled wind-driven area has a limit. Write θ₀ for the lower threshold above. Pressure alone gives U ≤ W √[ρD/(24μθ)]. Uptake per open face is proportional to U X, with X = 1−S. Use X ≤ Y = 1−A₁ exp(−λ₁ θ). For θ ≥ θ₀, Y/√θ decreases because A₁ exp(−λ₁ θ)(1+2λ₁ θ) is below one at θ₀ and decreasing thereafter. Also Y/θ decreases. With c₀ the inlet kg CO₂ per m³, the flux limits in kg/m²/s are

    per open face ≤ c₀ 0.745 W √[ρD/(24μθ₀)]
    per exposed wall ≤ c₀ 0.745 D/(2h θ₀).

The second expression follows from two exposed surfaces and 2L/h m² of wall per open m². It holds with fan power too. Applying the [two weather records](limits.csv) gives at least **45,005 m² open face and 5.32 million m² exposed** in Phoenix, and **39,636 m² and 5.56 million m²** in Alpena. The two bounds are separate. For the wall bound we grant throughput even during calms. These are model-specific limits for the stated hour treatment. They do not cover turbulent or cross-flow collectors, different gaps, low-recovery devices, wind concentrators or other velocity profiles.

## Inputs and reproduction

Use NOAA [LCDv2 documentation, p. 4](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/doc/lcdv2_DOCUMENTATION.pdf#page=4) and the 2024 station files for [Phoenix](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2024/LCD_USW00023183_2024.csv) and [Alpena](https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2024/LCD_USW00094849_2024.csv). The [extract](hours.csv) keeps an hour when there is a unique valid FM-15 tuple of dry, dew and wet temperatures, station pressure, RH, speed and wind direction. Exclude absent, conflicting and nonnumeric observations, except VRB, encoded −1. Grant VRB zero directional throughflow in the fixed panel and full speed in the optimistic face bound. Phoenix retains 8,694 hours including 1,185 calm and 674 variable. Alpena retains 8,713 including 1,463 calm and 333 variable. Missing hours contribute zero production. Weight each valid hour by 0.90 × 8760/8784. These are hourly observations treated as representative, with no intrahour wind reconstruction or onsite validation.

Calculate vapor pressure from dew point using the pure-water relation in [WMO No. 8, Annex 4.B](https://www.weather.gov/media/epz/mesonet/CWOP-WMO8.pdf#page=119), without the pressure enhancement factor. The dry molar density is (P−e)/(RT). Use the [Massman correlation as given by Bergel et al., Eq. 2](https://www.jsg.utexas.edu/banner/files/Bergel_etal_2017.pdf#page=7) for D = 1.38 × 10⁻⁵ (101325/P)(T/273.15)^1.81 m²/s with T in kelvin and P in pascals. Dry CO₂ is a common prescribed feed in all hours. No ambient CO₂ measurements are inferred from these files.

Run `python3 -B contact.py` then `python3 -B allocation.py` with the Python standard library. To rebuild [hours.csv](hours.csv), run `python3 -B observations.py` first. It checks both source hashes before writing. A changed archive calls for review of the source release. All costs are conditional model results with no quote, operating demonstration or measured climate effect.

The next decisive data are simultaneous panel pressure, flow, dry inlet and outlet CO₂, wall loading and humidity across a full uptake and release cycle. In Phoenix the $25/m² structure example particularly needs a measured ability to sustain a surface coefficient near D/h for a complete loading step and a recovered product at the same installation. Until delivery and regeneration are priced, the sheet ceilings only identify what could be spent under free downstream service.
