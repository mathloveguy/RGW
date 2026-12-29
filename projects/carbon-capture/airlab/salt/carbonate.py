"""Na2CO3, activated carbon and optional E in independent zones, per dry kg.

Run python3 -B carbonate.py to emit the scenario CSV. See README for the
origin, basis and limitations of the parameters. This is a small two-variable
linear-fractional optimization, not a simulated adsorption experiment.
"""
import csv
from itertools import combinations
import sys

TARGETS = {218: (2.361344975, 1.616980805),
           7269: (2.511459652, 0.4799048421)}
M_NA, M_B, M_CO2 = 0.10599, 0.084007, 0.0440095  # kg/mol
P_SALT = 28736030/157162000                       # 2025 export values, USD/kg
P_AC = 41427850/40694200
P_E, CAP_E = 12.439312784, 3.9385367553            # favorable E, price and site limit
N, Y = 16000, 0.75
P_ACTUAL = 0.088*P_SALT + 0.912*P_AC
RHO, VOID = 2.1, 0.12                              # g/cm3 and cm3/g support
FILL = 2*M_B/M_NA/RHO                             # cm3 solid product per g salt


def ratio_at_void(void):
    return void/(void+FILL)


def solve(target, r, conversion=1.0, hydration=1.0, water_ac=0.0,
          water_e=0.0, q_e=CAP_E, q_ac=0.0):
    """All constraints are a*s + b*e <= d. Carbon uncharged binder absent."""
    c, w = TARGETS[target]
    q_s = conversion/M_NA
    w_s = (conversion + hydration*(1-conversion))/M_NA
    planes = [
        (-1, 0, 0), (0, -1, 0), (1, 1, 1), (1, r, r),
        (q_ac - q_s, q_ac - q_e, q_ac - c),
        (w_s - water_ac, water_e - water_ac, w - water_ac)
    ]
    vertices = []
    for (a, b, d), (i, j, k) in combinations(planes, 2):
        det = a*j - b*i
        if abs(det) < 1e-12:
            continue
        s, e = (d*j - b*k)/det, (a*k - d*i)/det
        if any(a*s + b*e > d + 1e-10 for a, b, d in planes):
            continue
        ac = 1 - s - e
        q = s*q_s + e*q_e + ac*q_ac
        water = s*w_s + e*water_e + ac*water_ac
        price = s*P_SALT + e*P_E + ac*P_AC
        charge = 1000*price/(N*Y*M_CO2*q)
        vertices.append((charge, s, ac, e, q, water, price))
    if not vertices:
        return None
    ans = min(vertices)
    assert min(ans[1:4]) >= -1e-9 and ans[4]+1e-9 >= c and ans[5] <= w+1e-9
    return ans


def best_loading(target):
    # Relaxing the salt limit can only make the feasible set larger.
    lo, hi = 0, 1
    if solve(target, hi)[0] > 5:
        return None
    for _ in range(48):
        mid = (lo+hi)/2
        if solve(target, mid)[0] > 5:
            lo = mid
        else:
            hi = mid
    return hi


def recipe(out):
    """Independent checks and design quantities for a 40/60 two-zone coupon."""
    out.writerow(["quantity", "value", "unit"])

    def add(k, v, unit):
        out.writerow([k, format(v, ".10g"), unit])

    add("soda_ash_export", P_SALT, "USD/kg")
    add("carbon_export", P_AC, "USD/kg")
    add("Na_high_input", P_ACTUAL, "USD/kg")
    add("Na_high_C_ceiling", 0.088/M_NA, "mol/kg")
    for q in (0.07, 0.10):
        add(f"Na_high_at_q{q:.2f}", P_ACTUAL*1000/(N*Y*M_CO2*q), "USD/t")
    for t, (c, w) in TARGETS.items():
        add(f"dry_salt_min_{t}", c*M_NA, "kg/kg")
        add(f"dry_salt_max_fully_carbonated_{t}", w*M_NA, "kg/kg")
        add(f"min_other_carbon_{t}", c-w, "mol/kg")
        # Direct intersection with the carbon constraint when salt/AC =
        # reported loading and E and bare AC take no water.
        e_at_limit = (c-0.088/M_NA)/(CAP_E-0.088/M_NA)
        cost = (e_at_limit*P_E+(1-e_at_limit)*P_ACTUAL)*1000/(N*Y*M_CO2*c)
        assert abs(cost-solve(t, 0.088)[0]) < 1e-7
        # In the unlimited full-conversion case, both inequalities bind.
        e_at_limit, s_at_limit = (c-w)/CAP_E, w*M_NA
        p = e_at_limit*P_E + s_at_limit*P_SALT + (1-e_at_limit-s_at_limit)*P_AC
        assert abs(p*1000/(N*Y*M_CO2*c)-solve(t, 1)[0]) < 1e-7
    c, w = TARGETS[218]
    e, s, a = 0.40, 0.09, 0.51
    salt = s/M_NA
    add("product_pore_volume", FILL*s/a, "mL/g AC")
    add("pore_volume_half_free", 2*FILL*s/a, "mL/g AC")
    add("coupon_dry_price", P_E*e+P_SALT*s+P_AC*a, "USD/kg")
    per_t = (P_E*e+P_SALT*s+P_AC*a)*1000/(N*Y*M_CO2*c)
    add("coupon_at_target", per_t, "USD/t")
    add("other_budget", 5-per_t, "USD/t")
    add("max_purchased_power_58.50", 1000*(5-per_t)/58.50, "kWh/t")
    add("coupon_C_max", e*CAP_E+salt, "mol/kg")
    add("E_required_full_salt", (c-salt)/e, "mol/kg E")
    add("X_for_C", (c-e*CAP_E)/salt, "fraction")
    add("allowable_water_on_AC_if_E0.5", (w-salt-e*0.5)/a, "mol/kg AC")
    add("min_X_if_h10_AC1_E0.5", 1-((w-a-e*0.5)/salt-1)/9, "fraction")
    add("C_required_on_salt_patch", (c-e*CAP_E)/(1-e), "mol/kg patch")
    add("max_W_if_E0_on_salt_patch", w/(1-e), "mol/kg patch")
    add("min_new_CO2_on_30mg", (c-e*CAP_E)*50*M_CO2, "mg")
    add("max_W_on_30mg_if_E0", w*50*0.01801528, "mg")
    add("carbonate_origin_CO2_on_30mg", salt*50*M_CO2, "mg")


def main(out):
    out.writerow(["case", "target", "max_salt_share_in_carbon_zone", "X", "h",
                  "AC_water", "E_water", "E_capacity", "AC_capacity",
                  "USD_per_t_fill_only", "salt_fraction", "AC_fraction",
                  "E_fraction", "C_mol_kg", "W_mol_kg", "USD_kg_raw_or_E"])

    def row(label, target, r, x=1, h=1, wa=0, we=0, qe=CAP_E, qa=0):
        args = (r, x, h, wa, we, qe, qa)
        answer = solve(target, *args)
        out.writerow([label, target] + [format(v if abs(v) > 1e-12 else 0, ".10g")
                                        for v in args + (answer or ())]
                     + (["infeasible"] + [""]*6 if answer is None else []))

    for target in TARGETS:
        row("without_E_inert_carbon", target, 1, qe=0)
        row("E_only", target, 0)
        row("published_loading", target, 0.088)
        row("published_loading_half_conversion", target, 0.088, x=0.5)
        row("published_loading_AC_assist", target, 0.088, qa=0.1)
        row("half_pores_reserved", target, ratio_at_void(VOID/2))
        row("all_large_pores", target, ratio_at_void(VOID))
        row("no_loading_limit", target, 1)
        row("no_limit_AC_water", target, 1, wa=10)
        row("trial_15pct", target, 0.15)
        row("trial_15pct_AC_water", target, 0.15, wa=10)
        row("trial_15pct_small_water", target, 0.15, wa=1, we=0.5)
        row("trial_15pct_half_conversion", target, 0.15, x=0.5)
        row("trial_15pct_high_hydrate", target, 0.15, x=0.5, h=10)
        row("dry_unreacted_salt_as_ballast", target, 1, x=0.11, h=0)
        row("trial_15pct_E_at_target", target, 0.15, qe=TARGETS[target][0])
        r = best_loading(target)
        if r is not None:
            row("threshold_USD5", target, r)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if sys.argv[1:] == ["recipe"]:
        recipe(writer)
    elif len(sys.argv) == 1:
        main(writer)
    else:
        raise SystemExit("usage: python3 -B carbonate.py [recipe]")
