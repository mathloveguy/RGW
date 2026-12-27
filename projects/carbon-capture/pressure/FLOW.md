# What if the gas cannot pass through the bed?

[Valve cost basis](SWITCHING.md) · [Packed flow calculation](model/flow_check.py) · [Results](results/flow.csv) · [Relaxed valve costs](results/relaxed.csv)

**The nominal axial packed bed exceeds the assumed fan allowance by about $2/t.** Radial flow reduces the pressure drop, but requires gas spaces that would also undergo pressure swings.

## Test the cold valves

Use [Emerson, Table 3](https://www.emerson.com/is/content/emerson/en/final-control/flow-controls/documents/d103478x012.pdf#page=4) for full-open flow coefficients. For actual q in m³/s, density ρ in kg/m³, nominal area A and local loss coefficient K, the low-drop approximation in Pa is

    Δp = ρ q² [6.89476/(0.0000630902 Cv)² + K/(2 A²)].

The first term converts the water-based US coefficient. Test K = 0 to 2 for local fittings. At K = 0.5 the two low-pressure branches require 290 Pa in and 200 Pa out. Equivalent work is 398 Pa on 72.08 m³/s of raw flow. Only demand above the existing 1 kPa is charged, using 70% fan efficiency. Hot product and pressure-transfer line losses are omitted from the price.

### Remove the velocity limit

As a check, drop the hot paths, actuator power, bed resistance and integer valve counts. Allow fractional parallel valves at arbitrary bore velocity. Write q = B √(Δp/ρ) and choose the lowest unit price divided by B from the catalog. All modules need their own shutoffs, used 39.65% of the time. For cold path j let mⱼ be this cheapest ratio times qⱼ √ρⱼ divided by the duty fraction and wⱼ = qⱼ / 72.08. At equivalent pressure D = Σ wⱼ Δpⱼ, minimizing Σ mⱼ/√Δpⱼ gives

    S = Σ (mⱼ² wⱼ)^(1/3)
    Δpⱼ = D (mⱼ/wⱼ)^(2/3) / S
    capital = S^(3/2) / √D.

Add 0.00005557 × max(0,D−1000) USD/t for power and cooling after annualizing capital. The best D is 1,000 Pa or the larger stationary point. At 66 bar and K = 0, the dated catalog gives **$694,032 installed** for just inlet and residue ($0.0869/t). The undated catalog gives $285,743 ($0.0358/t). Bare bodies alone need $246,995 or $73,686, respectively. With a 30 m/s cap, even the undated bodies alone need at least $390,506 by minimum price per bore area. This is a conditional bound within these catalogs. A rotating distributor or a design where cold lines never isolate high pressure needs its own analysis.

## Axial versus radial gas flow

Use [Hughes et al., Eq. 35 and Table 1](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf#page=14) for the Ergun equation with external void fraction 0.68 and pellet diameter 525 µm. At 34 °C use 17.5 µPa s viscosity. [NIST at 300 K](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=907539#page=1) gives 15.0 for CO₂, 17.9 for nitrogen and 20.7 for oxygen. Vary volume and mass flow linearly between feed and residue along packed volume. Stress with constant residue at 15.0 or constant inlet at 20.7.

For each 50.41 m³ module choose bed length 8.328 m, diameter 2.776 m. With nine active, the axial Ergun integral Z evaluated at P₀ = 1 bar is 64.78 kPa. Local velocity varies inversely with pressure and density directly, so both Ergun terms scale as P₀/P. Holding the outlet at 1 bar requires inlet P/P₀ = √(1 + 2 Z/P₀) = **1.515**. The original 1 bar adsorption calculation would change. Isothermal work on the inlet flow plus the valve approximation gives an incremental $2.122/t at the peak, $1.999/t averaged over nine or ten operating modules with evenly spaced starts. Even the low constant-flow stress gives $1.520/t at the peak. A compressor sized for this duty needs its own analysis.

For outward radial flow at fixed length, add a cylindrical inlet and outer collection annulus with areas equal to their respective module flows divided by 30 m/s. Integrate through concentric shells of area 2πrL. Z falls to 882 Pa. The combined peak equivalent is 1,214 Pa, costing $0.0119/t above the prior allowance or $0.0069/t on average. Add **6.924%** to shell volume and **0.456 mol/kg** to hot inventory if both spaces cycle. The estimate omits friction in these passages, screens, end spaces, maldistribution, heat-transfer hardware, and all cost of retaining 12 ordered material sections. Preserving the contact and thermal performance is unverified.
