# Thermodynamic, Zeolite Pre-Concentration (IAST), and Photonic / Cl-Radical Upper Bounds

> **Epistemic label:** Exact analytical thermodynamics, Brent-converged Ideal Adsorbed Solution Theory (IAST) for competitive 4-component $\text{CH}_4/\text{N}_2/\text{CO}_2/\text{H}_2\text{O}$ adsorption on Silicalite-1/MFI, and JPL/IUPAC bimolecular $\text{Cl}^\bullet$ competition (`preconc_photonic.py`, outputs [`results/thermo_fan_bounds.csv`](results/thermo_fan_bounds.csv), [`results/zeolite_iast.csv`](results/zeolite_iast.csv), [`results/photonic_cl_bounds.csv`](results/photonic_cl_bounds.csv)).

## 1. Fundamental Separation & Fan-Power Scaling (`1/y` Law)

Moving ambient air through a contactor scales strictly as $V_{\text{air}} / t_{\text{CH}_4} = 1,000 / (y_{\text{CH}_4} \rho_{\text{CH}_4})$. At 298.15 K and $\eta_{\text{fan}} = 72\%$:

| CH₄ conc. | Air volume (m³/t CH₄) | $W_{\min,\text{sep}}$ (kWh/t) | Fan @ 25 Pa (kWh/t) | Fan @ 100 Pa (kWh/t) | Fan @ 500 Pa (kWh/t) | Fan cost @ 100 Pa ($/tCO₂e₁₀₀, $60/MWh) |
|---:|---:|---:|---:|---:|---:|---:|
| **1.93 ppm** | 790,174,535 | 607.71 | 7,621.3 | 30,485.1 | 152,425.6 | $67.60 |
| **50 ppm** | 30,500,737 | 468.01 | 294.2 | 1,176.7 | 5,883.6 | $2.61 |
| **100 ppm** | 15,250,369 | 438.26 | 147.1 | 588.4 | 2,941.8 | $1.30 |
| **500 ppm** | 3,050,074 | 369.17 | 29.4 | 117.7 | 588.4 | $0.26 |
| **1,500 ppm** | 1,016,691 | 321.99 | 9.8 | 39.2 | 196.1 | $0.09 |
| **5,000 ppm** | 305,007 | 270.24 | 2.9 | 11.8 | 58.8 | $0.03 |

**Insight:** Even at **1.93 ppm atmospheric CH₄**, *moving air* at 25 Pa costs only **$16.90/tCO₂e₁₀₀** — fan power is **NOT** what kills dilute methane removal! **Reactor volume, heat-swing sensible mass, catalyst poisoning, or photon-flux area** is what kills it.

## 2. Why Hydrophobic Zeolite Thermal-Swing Pre-Concentration Hits a Brick Wall

Pure-silica Silicalite-1 (MFI) has a textbook Henry constant of **$K_H(\text{CH}_4) \approx 0.21\,\text{mol kg}^{-1}\,\text{bar}^{-1}$** at 298 K ($\Delta H_{\text{ads}} \approx -18.0\,\text{kJ/mol}$). Solving exact 4-component competitive IAST ($\text{CH}_4/\text{N}_2/\text{CO}_2/\text{H}_2\text{O}$) at **500 ppm $\text{CH}_4$**, $T_{\text{ads}} = 298\,\text{K} \to T_{\text{des}} = 448\,\text{K}$ ($\Delta T = 150\,\text{K}$, $c_{p,s} = 920\,\text{J kg}^{-1}\,\text{K}^{-1}$):

| Sorbent (500 ppm CH₄) | $\text{H}_2\text{O}$ (vol%) | $q_{\text{CH}_4}$ (mmol/kg) | $q_{\text{H}_2\text{O}}$ (mmol/kg) | Ideal enrichment $E_{\text{wet}}$ | Unrecovered heat (GWh/t CH₄) | Heat cost, 0% rec ($/tCO₂e₁₀₀) | Heat cost, 95% rec ($/tCO₂e₁₀₀) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Silicalite-1 (pristine)** | 0.0% | 0.105 | 0.0 | 5.3× | 30.52 | $67,672 | $3,651 |
| **Silicalite-1 (pristine)** | 1.5% | 0.105 | 0.6 | 5.3× | 30.52 | $67,684 | $3,660 |
| **Silicalite-1 (25× defects)** | 1.5% | 0.104 | 14.8 | 3.9× | 30.85 | $68,406 | $3,988 |
| **ZSM-5 (200× hydrophilic)** | 1.5% | 0.100 | 112.8 | 1.3× | 33.20 | $73,633 | $6,363 |

### Crucial Negative Result
At 500 ppm on Silicalite-1, equilibrium loading is only **1.68 mg $\text{CH}_4$ per kg zeolite**. Even at 75% working capacity, cycling **1 tonne of $\text{CH}_4$ requires heating ~790,000 tonnes of ceramic zeolite by 150 K** — consuming **~30.5 GWh_th / t CH₄** (~**2,200× methane's own lower heating value** of 13.9 MWh/t!). Even **with 95% regenerative wheel heat recovery**, thermal swing alone costs **$3,651–$6,363/tCO₂e₁₀₀** (before vessel CAPEX, fan ΔP, or catalyst!).

**Design requirement revealed:** For thermal-swing pre-concentration to ever beat direct catalytic oxidation below $30/tCO₂e₁₀₀ at 500 ppm (with 95% heat recovery), a sorbent needs **$K_H(\text{CH}_4) \ge 50\text{–}100\,\text{mol kg}^{-1}\,\text{bar}^{-1}$** (**250–500× stronger** than Silicalite-1, corresponding to $\Delta H_{\text{ads}} \approx -33\text{ to }-38\,\text{kJ/mol}$, i.e., selective weak chemisorption/open-metal-site binding) **while rejecting $\text{H}_2\text{O}$ and $\text{CO}_2$** — OR **direct in-situ oxidation inside the bed** without thermally cycling bulk air/sorbent! Note also how **200× hydrophilic defects collapse wet enrichment from 5.3× to 1.3×** due to $112.8\,\text{mmol/kg}$ water co-adsorption.

## 3. Photonic Solar-UV & Chlorine-Radical Upper Bounds (2 ppm to 500 ppm)

Using AM1.5 global solar UV ($<400\,\text{nm}$, $46\,\text{W/m}^2$, annual daytime CF = 0.24, $\bar{\lambda} = 360\,\text{nm}$) and JPL/IUPAC 298 K bimolecular rate constants ($k(\text{Cl}+\text{CH}_4) = 1.0 \times 10^{-13}\,\text{cm}^3\,\text{s}^{-1}$ vs. background CO, $\text{H}_2$, $\text{O}_3$, ethane, and 1 ppb biogenic isoprene):

| Conc. (ppm) | Pathway | $\text{Cl}^\bullet$ sel. (clean) | $\text{Cl}^\bullet$ sel. (1 ppb isoprene) | Solar UV area (km² per Mt CH₄/yr) | Artificial UV LED (MWh/t CH₄) | LED cost ($/tCO₂e₁₀₀, $0 EF) |
|---:|---|---:|---:|---:|---:|---:|
| **1.93** | Direct PC (AQY 1%, 4 hν) | — | — | **23,798** | 5,114 | $11,341 |
| **1.93** | $\text{Cl}_2$ photolysis (AQY 50%, 0.5 hν) | **23.9%** | **16.0%** | **249** | 53.5 | $118.6 |
| **100** | Direct PC (AQY 1%, 4 hν) | — | — | **23,798** | 5,114 | $11,341 |
| **100** | $\text{Cl}_2$ photolysis (AQY 50%, 0.5 hν) | **94.2%** | **90.8%** | **63** | 13.6 | $30.1 |

### Physical Takeaways
1. **Direct photocatalysis** (4 UV photons per $\text{CH}_4$, AQY = 1%) hits a brutal photon-flux wall: **~23,798 km² per Mt CH₄/yr** (~78% of Belgium for just 1 Mt/yr!) and **5.1 GWh/t CH₄** if LED-lit.
2. **$\text{Cl}^\bullet$-radical photolysis** ($\text{Cl}_2 + h\nu \to 2\,\text{Cl}^\bullet$, 0.5 photons/CH₄, AQY 50%) slashes area ~100× to **249 km²/Mt** at 1.93 ppm (and **63.2 km²/Mt** at 100 ppm — only **$30.1/tCO₂e₁₀₀** for LED photons alone before chemical/HCl-scrubbing/containment costs!).
3. **Why $\text{Cl}^\bullet$ requires enclosed reactors or clean-air siting:** At 1.93 ppm atmospheric $\text{CH}_4$, **76% of $\text{Cl}^\bullet$ atoms are scavenged by background $\text{O}_3$/VOCs** (84% with just 1 ppb isoprene!). Side-product HCl, chloromethanes, and Cl₂ safety/emissions mandate strict mass-balance containment and MRV — our LED cost bound excludes chemical reagents, vessel CAPEX, and HCl/Cl₂ abatement.
