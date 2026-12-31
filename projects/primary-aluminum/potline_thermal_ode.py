"""Audit-hardened lumped-capacitance thermal superheat ODE for a 400 kA
aluminum smelter pot comparing:
  1. Modern carbon-anode Hall-Heroult (V_nom = 4.00 V, E_rev = 1.186 V, E_tn = 1.912 V, eta_fixed = 0.584 V)
  2. Inert-anode + wetted TiB2 cathode (V_nom = 4.15 V, E_rev = 2.215 V, E_tn = 2.932 V, eta_fixed = 0.505 V)

Fixes applied from independent audit (f0943b3e):
  - C1: Sidewalls carry ONLY 40% of total heat loss (60% passive top crust + bottom cathode!).
        EnPot-class active sidewall dampers modulate alpha(t) in [0.25, 2.50] * UA_side,
        yielding physically realizable UA_total in [0.70, 1.60] * UA_nom (NO negative heat loss!).
  - H4: Splits V(I) = E_rev + eta_fixed + I * R_ohmic (separating Tafel overpotential from ohmic R!).
  - H5: Explicitly labels `hours_to_liquidus_superheat_loss` (omits cryolite side-ledge latent heat
        buffer ~1.5 GJ/m^3, so blackout timing is onset of crust/ledge growth, NOT total pot freeze-out!).
  - M7: Adds first-order actuator lag (tau_act = 10 min) + proportional feedback controller so
        temperature excursions are realistic rather than zero-lag oracle clamping.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from al_chem import rxn_thermo_bath

T_AMB = 25.0
T_NOM = 960.0
T_MIN = 948.0   # liquidus floor (superheat depletion -> ledge growth onset)
T_MAX = 975.0   # ledge melt-back / sidewall corrosion ceiling
I_NOM = 400_000.0  # 400 kA modern potline
C_TH_J_PER_K = 6_000.0 * 1650.0 + 25_000.0 * 1180.0 + 60_000.0 * 1050.0  # 102.4 MJ/K

SIDEWALL_FRAC = 0.40     # ~40% of total pot heat loss exits sidewalls (60% passive top+bottom)
ALPHA_SIDE_MIN = 0.25    # minimum sidewall conductance multiplier (heavy insulation / dampers closed)
ALPHA_SIDE_MAX = 2.50    # maximum forced-air sidewall heat-exchanger multiplier
TAU_ACT_S = 600.0        # 10-min first-order actuator + steel-shell thermal lag


@dataclass(frozen=True)
class CellThermalSpec:
    name: str
    v_nom: float
    e_rev: float
    e_tn: float
    eta_fixed: float      # anode + cathode activation/Tafel overpotential (approx constant vs I)
    ce: float
    r_ohmic_ohm: float    # bath + bubble + external bus ohmic resistance ONLY
    ua_nom_w_k: float
    q_gen_nom_kw: float


def make_spec(name: str, v_nom: float, e_rev: float, e_tn: float, eta_fixed: float, ce: float) -> CellThermalSpec:
    r_ohmic = (v_nom - e_rev - eta_fixed) / I_NOM
    q_gen = I_NOM * (e_rev + eta_fixed - ce * e_tn) + (I_NOM ** 2) * r_ohmic
    ua_nom = q_gen / (T_NOM - T_AMB)
    return CellThermalSpec(name, v_nom, e_rev, e_tn, eta_fixed, ce, r_ohmic, ua_nom, q_gen / 1000.0)


def q_gen_w(spec: CellThermalSpec, i_frac: float) -> float:
    i_a = i_frac * I_NOM
    return i_a * (spec.e_rev + spec.eta_fixed - spec.ce * spec.e_tn) + (i_a ** 2) * spec.r_ohmic_ohm


def power_kw(spec: CellThermalSpec, i_frac: float) -> float:
    i_a = i_frac * I_NOM
    v = spec.e_rev + spec.eta_fixed + i_a * spec.r_ohmic_ohm
    return (i_a * v) / 1000.0


def simulate_step(
    spec: CellThermalSpec,
    i_frac: float,
    hours: float = 48.0,
    dt_s: float = 60.0,
    active_shell: bool = False,
) -> dict:
    """Integrate cell bath temperature under a step change to i_frac."""
    n = int(hours * 3600.0 / dt_s)
    t_b = T_NOM
    t_min_hit = T_NOM
    t_max_hit = T_NOM
    t_breach_h = None
    alpha = 1.0  # sidewall multiplier (nominal 1.0)
    ua_pass = (1.0 - SIDEWALL_FRAC) * spec.ua_nom_w_k
    ua_side_nom = SIDEWALL_FRAC * spec.ua_nom_w_k
    qg = q_gen_w(spec, i_frac)

    for k in range(1, n + 1):
        if active_shell:
            # Proportional feedback on (T - T_nom) with realistic actuator lag
            alpha_cmd = 1.0 + 0.35 * (t_b - T_NOM)
            alpha_cmd = min(max(alpha_cmd, ALPHA_SIDE_MIN), ALPHA_SIDE_MAX)
            alpha += (dt_s / TAU_ACT_S) * (alpha_cmd - alpha)
            ua = ua_pass + alpha * ua_side_nom
        else:
            ua = spec.ua_nom_w_k
        dT = (qg - ua * (t_b - T_AMB)) * dt_s / C_TH_J_PER_K
        t_b += dT
        t_min_hit = min(t_min_hit, t_b)
        t_max_hit = max(t_max_hit, t_b)
        if t_breach_h is None and (t_b < T_MIN or t_b > T_MAX):
            t_breach_h = (k * dt_s) / 3600.0

    p_ratio = power_kw(spec, i_frac) / power_kw(spec, 1.0)
    return {
        "cell": spec.name,
        "shell": "ACTIVE_SIDEWALL_40PCT" if active_shell else "FIXED_SHELL",
        "i_frac": i_frac,
        "power_frac": round(p_ratio, 3),
        "q_gen_kw": round(qg / 1000.0, 1),
        "q_gen_frac": round(qg / (spec.q_gen_nom_kw * 1000.0), 3),
        "t_end_C": round(t_b, 2),
        "t_min_C": round(t_min_hit, 2),
        "t_max_C": round(t_max_hit, 2),
        "safe_48h": t_breach_h is None,
        "hours_to_superheat_loss": round(t_breach_h, 2) if t_breach_h is not None else 48.0,
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    c_th = rxn_thermo_bath({"Al2O3_a": 1.0, "C_gr": 1.5}, {"Al_s": 2.0, "CO2_g": 1.5})
    i_th = rxn_thermo_bath({"Al2O3_a": 1.0}, {"Al_s": 2.0, "O2_g": 1.5})

    carbon = make_spec("HH_MODERN_CARBON", 4.00, c_th["e_rev_960C_V"], c_th["e_tn_960C_V"], 0.584, 0.955)
    inert = make_spec("INERT_TIB2_WETTED", 4.15, i_th["e_rev_960C_V"], i_th["e_tn_960C_V"], 0.505, 0.955)

    rows = []
    for spec in (carbon, inert):
        for active in (False, True):
            for i_f in (0.0, 0.70, 0.75, 0.80, 0.85, 0.90, 1.00, 1.10, 1.15, 1.20, 1.25):
                rows.append(simulate_step(spec, i_f, hours=48.0, active_shell=active))

    with (out_dir / "potline_thermal_ode.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("Cell nominal thermal summary (40% sidewall fraction, Tafel-split R_ohmic):")
    for sp in (carbon, inert):
        tau_h = (C_TH_J_PER_K / sp.ua_nom_w_k) / 3600.0
        print(f"  {sp.name:20s} V={sp.v_nom:.2f} E_rev={sp.e_rev:.3f} E_tn={sp.e_tn:.3f} Q_gen={sp.q_gen_nom_kw:.1f} kW  tau={tau_h:.1f} h")
    print("\nKey superheat-loss breach times (fixed vs realistic 40% active sidewall):")
    for r in rows:
        if r["i_frac"] in (0.0, 0.75, 0.80, 0.85, 0.90, 1.15, 1.20, 1.25):
            print(f"  {r['cell']:18s} {r['shell']:21s} I={r['i_frac']:.2f} P={r['power_frac']:.3f} Q={r['q_gen_frac']:.3f} t={r['hours_to_superheat_loss']:5.2f} h  T_end={r['t_end_C']:6.1f} C  safe48={r['safe_48h']}")


if __name__ == "__main__":
    run_all()
