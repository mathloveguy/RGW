"""Inverse design of a seeded triamine sheet. Run python3 -B trih.py > audit.csv.

All results are screens or sensitivities. No product credit is certified.
Conventions, source locations and non-transfer conditions are in README.md.
Uses only the Python 3 standard library.
"""
import csv
import math
import sys


# kg/mol. Numerically identical units for mol/kg and mmol/g.
C, W, M = 0.0440095, 0.01801528, 0.16524
TARGET = {218: (2.361344975, 1.616980805, 9.452968174),
          7269: (2.511459652, 0.4799048421, 5.294572536)}
# Huang et al. Table S5. Pairs are min(absorbed C, released C), released H2O.
# Each row retains a single temperature, RH=80% and flow.
FRESH = {20: {50: (6.4, 13.3), 100: (8.3, 17.6), 200: (8.9, 22.7)},
         40: {50: (7.2, 3.7), 100: (7.2, 3.4), 200: (7.3, 3.6)}}
# Table S6 sums by block. Absorbed CO2, released CO2, released H2O, contact min.
EARLY, LATE = (16.8, 14.8, 65.0, 589), (20.6, 19.1, 63.3, 790)

# Design assumptions, not fitted parameters.
S = 0.025            # mol fraction of amine deliberately held in charged seed
X = 1.0              # water molecules per seeded triamine, test point
A = 0.90             # fractional retention of fresh carbon in forming the sheet
B = 0.20             # mol water per kg of unloaded support
F = 0.385            # free-base-equivalent kg per kg of dry sheet
K = 1 + S * 1.5 * C / M   # include dry carbon already bound in the seed
PP = 1 - F * K             # kg bare support per kg dry sheet
REACTIVE = F * (1 - S)
SEED = F * S / M           # mol seed per kg dry sheet
SEEDW = SEED * X
PAPER = 30.0               # grams of support per m2
QMAX = 1.5 / M
OUT = csv.writer(sys.stdout, lineterminator="\n")


def add(section, label, value, unit):
    OUT.writerow([section, label, format(value, ".9g"), unit])


def pressure(temp):
    """Approximate Pa of saturated water from the Buck equation (above ice point)."""
    return 611.21 * math.exp((18.678 - temp / 234.5) * temp / (257.14 + temp))


def interval(c, w, target, shaped=False):
    c0, w0, _ = TARGET[target]
    if not shaped:
        return c0 / c, min(w0 / w, 1)
    c_slope = (1 - S) * A * c
    w_slope = (1 - S) * w + S * X / M - B * K
    assert w_slope > 0
    return c0 / c_slope, min((w0 - B) / w_slope, 1 / K)


def slab_fourier():
    """Time at 50% uptake, dimensionless D*t/L², slab with one reflecting wall."""
    lo, hi = 0.05, 0.5
    for _ in range(55):
        mid = (lo + hi) / 2
        residual = sum(8 * math.exp(-n*n*math.pi**2 * mid / 4)
                       / (math.pi*n)**2 for n in range(1, 32, 2))
        if residual > 0.5:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def dilution_and_phase():
    for t, rows in FRESH.items():
        for flow, (c, w) in rows.items():
            case = f"S5_{t}C_80RH_{flow}sccm"
            add(case, "water_per_credited_carbon", w / c, "mol/mol")
            add(case, "apparent_1.5W_per_C", 1.5*w/c, "mol/mol")
            add(case, "sheet_C_scenario", REACTIVE * A * c, "mol/kg")
            add(case, "sheet_W_release_plus_seed_and_PP_scenario",
                REACTIVE * w + SEEDW + PP * B, "mol/kg")
        for target in TARGET:
            for shaped in (False, True):
                by_flow = [interval(c, w, target, shaped) for c, w in rows.values()]
                lower = max(low for low, _ in by_flow)
                upper = min(high for _, high in by_flow)
                label = "seeded" if shaped else "inert"
                case = f"S5_{t}C_80RH_{label}_{target}"
                add(case, "min_fraction_carbon", lower, "kg/kg")
                add(case, "max_fraction_water", upper, "kg/kg")
                add(case, "overlap_width_signed", upper - lower, "kg/kg")
    add("sites", "TriH_ceiling", QMAX, "mol/kg active")
    add("sites", "fresh_sheet_ceiling", REACTIVE * QMAX, "mol/kg sheet")
    add("sites", "lean_1to1_swing_ceiling", REACTIVE * 0.5 / M, "mol/kg sheet")
    for target, (c, w, t) in TARGET.items():
        add(target, "max_W_per_C", w/c, "mol/mol")
        add(target, "ideal_hydrate_x_ceiling", 1.5*w/c, "mol/mol")
        add(target, "common_x_ceiling_at_blank_B", (w - PP*B)/(c/1.5 + SEED), "mol/mol")
        add(target, "min_usable_C_active", c / REACTIVE, "mol/kg active")
        add(target, "min_fraction_of_1.5_sites", c/(REACTIVE * QMAX), "mol/mol")
        add(target, "max_W_active", (w - PP * B - SEEDW) / REACTIVE, "mol/kg active")
        add(target, "max_x_new_phase_at_seed_X", (w - PP*B - SEEDW)*1.5/c, "mol/mol")
        add(target, "min_slab_D_at_15um", slab_fourier()*(15e-6)**2/(60*t), "m2/s")
        add(target, "initial_supply_at_10pct_depletion_50mg",
            math.log(2)*c*0.05/(t*0.10*0.0165129684), "actual L/min")
    c0, w0, _ = TARGET[218]
    cs = (1-S)*A*7.2
    ws = (1-S)*3.7 + S*X/M - B*K
    balance = (2-B/w0)/(cs/c0 + ws/w0)
    add("sizing", "equal_relative_margin_F", balance, "kg/kg")
    add("sizing", "retention_needed_at_7.2", c0/(REACTIVE*7.2), "fraction")
    add("sizing", "water_omission_allowance", w0 - F*ws - B, "mol/kg sheet")
    add("sizing", "water_omission_50mg", (w0 - F*ws - B)*W*50e3, "ug")
    wet_fraction = 420e-6*(1-0.80*pressure(25)/100000)
    water_ppm = (w0-F*ws-B)/c0*wet_fraction*0.1/(5*math.log(2))*1e6
    add("sizing", "integrated_water_margin_over_5_half_times", water_ppm, "wet ppm")
    add("sizing", "carbon_margin_50mg", (F*cs - c0)*C*50, "mg")
    add("sizing", "max_blank_at_3.7_X1", (w0 - REACTIVE*3.7 - SEEDW)/PP, "mol/kg PP")
    add("sizing", "water_reduction_from_20C_200",
        1-(w0 - PP*B - SEEDW)/(REACTIVE*22.7), "fraction")
    add("sizing", "RH_warming_25_to_40", 80 * pressure(25)/pressure(40), "percent")
    # Necessary residual-seed limit for all three warm proxies.
    # This scenario charges each molecule retained as a full 1.5 product.
    beta = 1.5*C/M
    slack = (w0-B)*A*7.2/c0 - 3.7 + B
    seed_limit = slack / (slack + X/M - B*(1+beta))
    add("sizing", "max_s_for_any_f_warm_218", seed_limit, "fraction")
    add("sizing", "max_s_at_fixed_F_warm_218", 1 - c0/(F*A*7.2), "fraction")
    residual = 0.14
    add("sizing", "min_f_at_s0.14_warm_218", c0/((1-residual)*A*7.2), "kg/kg")
    add("sizing", "max_X_at_s0.14_warm_218",
        M*(slack*(1-residual)/residual+B*(1+beta)), "mol/mol")
    # A second phase that binds one dry CO2 would consume more amine than
    # the 1.5:1 hydrate. No availability of that phase in air is assumed.
    for target, (c, w, _) in TARGET.items():
        amin = REACTIVE/M
        zmin = max(0, 3*(1-amin/c))
        water = w - PP*B - SEEDW
        add(target, "min_C_fraction_in_hydrate_if_dry_1to1", zmin, "fraction")
        add(target, "max_C_fraction_in_hydrate_if_x3", min(1, 1.5*water/(3*c)), "fraction")
        add(target, "max_phase_x_at_zmin", 1.5*water/(zmin*c), "mol/mol")


def cycling():
    a, d, h, m = [sum(v) for v in zip(EARLY, LATE)]
    assert (round(a, 1), round(d, 1), round(h, 1), m) == (37.4, 33.9, 128.3, 1379)
    for name, value in (("C_abs", a), ("C_out", d), ("H2O_out", h), ("C_gap", a-d)):
        add("S6", name, value, "mol/kg TriH over ten")
    add("S6", "contact_time", m, "min")
    add("S6", "years_80k_support_no_idle", 80000*(m/10+13)/(365*24*60), "years")
    add("S6", "H2O_per_C", h/d, "mol/mol")
    add("S6", "H2O_per_C_mass", h*W/(d*C), "kg/kg")
    add("S6", "late_H2O_per_C", LATE[2]/LATE[1], "mol/mol")
    add("S6", "scaled_released_C", d/10 * REACTIVE, "mol/kg sheet/cycle")
    add("S6", "scaled_released_H2O", h/10 * REACTIVE, "mol/kg sheet/cycle")
    add("S6", "scaled_C_abs", a/10 * REACTIVE, "mol/kg sheet/cycle")
    add("S6", "C_price_at_5_window", d*C*5/1000, "USD/kg TriH")
    # Illustrative sccm conversion only. No feed or purge credited as product.
    stp, dose_g = 22.414, 0.050     # mL/mmol for 0 deg C and 1 atm
    offered = m * 200 * 420e-6 / stp
    total = d * dose_g
    sweep = 10 * 100 * 13 / stp
    add("S6", "gross_recovery_released", total / offered, "fraction")
    add("S6", "mixed_N2_sweep_dry_purity", 100*total/(total+sweep), "percent")
    add("S6", "max_N2_for_99.5_per_cycle", total/10 * 0.005/0.995*stp*1000, "uL STP")
    add("S5", "min_half_40C_200_supply", 0.5*7.4*dose_g*stp/(200*400e-6), "min")
    add("S39", "max_C_75min_50sccm", 75*50*400e-6/stp/dose_g, "mol/kg")
    add("S39", "scaled_H2O_if_14_on_sheet", 14*REACTIVE, "mol/kg sheet")


def sheet_geometry():
    # S7 cell volume in A^3. Eight TriH units per cell in both structures.
    avog = 6.02214076e23
    molvol = 1781.3/8 * avog * 1e-24    # cm³/mol
    grow = 2587.03/1781.3
    dry = PAPER/PP
    active = F*dry
    v = active/(M*1000)*molvol          # cm³/m² = micrometres
    water_stress = active*22.7*W         # separate liquid at 1 g/cm³
    add("shape", "100K_density", 1000*M/molvol, "g/cm3")
    add("shape", "lattice_growth", grow, "ratio")
    add("shape", "dry_total", dry, "g/m2")
    add("shape", "bare_support", PAPER, "g/m2")
    add("shape", "fresh_TriH", dry*REACTIVE, "g/m2")
    add("shape", "seed_TriH_equiv", dry*F*S, "g/m2")
    add("shape", "seed_bound_C", SEED*1.5*C*dry, "g/m2")
    add("shape", "seed_water_X1", SEEDW*W*dry, "g/m2")
    add("shape", "equiv_pristine_thickness", v, "um")
    add("shape", "equiv_product_thickness", v*grow, "um")
    add("shape", "water_stress_extra", water_stress, "um")
    add("shape", "remaining_void_150um_PP0.90", 1 - (PAPER/0.90 + v*grow + water_stress)/150,
        "volume fraction")
    add("shape", "min_area_15um_uniform", (v*grow + water_stress)/15, "m2/m2")
    add("shape", "max_CO2_from_seed_50mg", SEED*1.5*C*50, "mg")
    add("shape", "PP_water_50mg", PP*B*W*50, "mg")
    add("shape", "seed_water_50mg", SEEDW*W*50, "mg")
    add("shape", "square_50mg", math.sqrt(0.05/dry)*1000, "mm side")
    # An experiment on an initially clear random point of the coating.
    # This is a two-dimensional kinetic discriminator, not a fitted law.
    area = 2.40  # wetted m2 per projected m2
    add("shape", "thickness_stress_at_area_2.4", (v*grow+water_stress)/area, "um")
    for diameter in (5, 25):
        r = diameter/2
        seeds = S*v*grow*1e12/(4*math.pi*r**3/3)  # per m2, cm³ -> um³
        n = seeds/(area*1e12)                    # per um² of wetted area
        advance = math.sqrt(r*r + math.log(2)/(n*math.pi)) - r
        later = math.sqrt(r*r + math.log(5)/(n*math.pi)) - r
        label = f"seed_{diameter}um"
        add(label, "seeds_per_projected_m2", seeds, "count/m2")
        add(label, "equivalent_pitch", 1/math.sqrt(n), "um")
        add(label, "advance_half", advance, "um")
        add(label, "time80_per_time50", later/advance, "ratio")
        for target, (_, _, half) in TARGET.items():
            add(label, f"speed_for_{target}", advance/half, "um/min")


def volatility(p_allowed):
    """Conditional pure-liquid equivalence. No vapor pressure is measured here."""
    gas_constant = 8.314462618
    target = 273.15 + 85.69885705
    hot = 373.15
    p_boil = 0.4*101325/760
    # Huang et al., Fig. 7. Gas-equivalent late loss estimate for a 1 atm carrier.
    # Moles of amine, N2, CO2 and water. Standard mL use 0 deg C, 1 atm.
    n = 0.55e-6/M
    carrier = 25*250/22414
    other = 0.09e-6/C + 0.03e-6/W
    p_hot = 101325*n/(n+carrier+other)
    add("vapor", "boiling_p", p_boil, "Pa")
    add("vapor", "100C_gas_equivalent_full_attribution", p_hot, "Pa")
    for t in (136, 139):
        tag = f"boiling_{t}C"
        d1 = 1/target - 1/(t+273.15)
        d2 = 1/hot - 1/(t+273.15)
        h_need = gas_constant*math.log(p_boil/p_allowed)/d1
        h_max = gas_constant*math.log(p_boil/p_hot)/d2
        p_min = p_boil*math.exp(-h_max*d1/gas_constant)
        p_critical = p_boil*math.exp(-h_need*d2/gas_constant)
        f_critical = (carrier+other)*p_critical/(101325-p_critical)/n
        add(tag, "min_h_no_suppression", h_need/1000, "kJ/mol")
        add(tag, "max_h_if_100C_all_vapor", h_max/1000, "kJ/mol")
        add(tag, "min_p_85.7_if_100C_all_vapor", p_min, "Pa")
        add(tag, "min_net_suppression_if_100C_all_vapor", 1-p_allowed/p_min, "fraction")
        add(tag, "critical_vapor_fraction_of_late_loss", f_critical, "fraction")


def supply_and_cost():
    # Precursor yield cases from EP0021067B1, Ref. Ex. 1 and EP0037123A1, Ex. 7.
    nitrile = 15/12.8
    mes = nitrile/0.15314 * 0.12019 / 0.685
    add("make", "hydrogenation_isolated_yield", 1/(M*nitrile/0.15314), "fraction")
    add("make", "trinitrile_per_TriH", nitrile, "kg/kg")
    add("make", "net_H2_measured_per_TriH", 0.59*2.016/12.8, "kg/kg")
    add("make", "mesitylene_per_TriH", mes, "kg/kg")
    add("make", "mesitylene_per_sheet", F*mes, "kg/kg")
    add("make", "catalyst_charge_per_TriH", 15/12.8, "kg/kg")
    add("make", "solvent_charge_per_TriH", 90/12.8, "L/kg")
    add("price", "PP_sheet_FOB_low", PP*1.60, "USD/kg sheet")
    add("price", "PP_sheet_FOB_high", PP*2.50, "USD/kg sheet")
    add("price", "max_loss_for_90pct_10k", 1e6*(1-0.9**(1/10000)), "ppm/cycle")
    add("price", "max_TriH_loss_50mg", 50*F*1e6*(1-0.9**(1/10000)), "ng/cycle")
    amine_loss = F*(1-0.9**(1/10000))/(M*TARGET[218][0])
    add("price", "amine_loss_per_C_at_218_swing", amine_loss*1e6, "umol/mol")
    add("price", "uncaptured_amine_mean_p_if_1500Pa_CO2", amine_loss*1500, "Pa")
    add("price", "amine_recovery_needed_at_0.001_mol_mol", 1-amine_loss/0.001, "fraction")
    volatility(amine_loss*1500)
    swings = [("stoich_1.5", QMAX * REACTIVE), ("screen_equilibrium_as_swing", TARGET[218][0]),
              ("S6_scaled", REACTIVE*(EARLY[1]+LATE[1])/10),
              ("lean_1to1", REACTIVE*0.5/M)]
    for case, q in swings:
        out = q*C * 0.9 * 10000/1000  # t certified CO2 per kg sheet, conditional
        add(case, "assumed_swing", q, "mol/kg sheet")
        add(case, "price_1t_budget_10k", out, "USD/kg sheet")
        add(case, "price_5t_budget_10k", out*5, "USD/kg sheet")
        add(case, "PP_low_per_t_10k", PP*1.60/out, "USD/t")
        add(case, "PP_high_per_t_10k", PP*2.50/out, "USD/t")
        add(case, "max_TriH_FOB_low_at_1", (out-PP*1.60)/F, "USD/kg TriH")
        add(case, "max_TriH_FOB_low_at_5", (5*out-PP*1.60)/F, "USD/kg TriH")
        add(case, "min_cycles_PP_only_at_1", math.ceil(PP*1.60/(out/10000)), "cycles")
        # Four equal fills per support. Allocation is straight-line, with
        # USD 0.25 per kg of refilled sheet for fabrication and service.
        for n in (10000, 20000):
            allowable = (out*n/10000 - PP*1.60/4 - 0.25)/F
            add(case, f"max_TriH_1_USDt_reuse4_fee025_{n}", allowable, "USD/kg TriH")
            add(case, f"max_mes_1_USDt_reuse4_fee025_{n}", allowable/mes, "USD/kg mesitylene")
    # mmen-Mg2(hob) scenario, one CO2 per retained diamine, Table S15.
    core = (16*12.011 + 8*1.008 + 2*14.007 + 6*15.999 + 2*24.305)/1000
    ligand = 0.08815
    for case, p, b in [("powder", 0.36, 0), ("bead", 0.68, 0.245)]:
        cap = 2*p / (core/(1-b) + 2*p*ligand)
        add(case, "post_80RH_diamine_ceiling", cap, "mol/kg")
        add(case, "retained_occupancy_for_218",
            core/(1-b) / (2*(1/TARGET[218][0] - ligand)), "fraction")


if __name__ == "__main__":
    OUT.writerow(["case", "metric", "value", "unit"])
    dilution_and_phase()
    cycling()
    sheet_geometry()
    supply_and_cost()
