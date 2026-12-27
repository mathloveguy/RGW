"""Compare replacement bids. Dollar inputs must share a constant price year."""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / "offer.json").read_text())
HHV = 1012 / (0.0423 * 0.45359237) / 1000  # MMBtu per metric tonne methane


def assess(p):
    if set(p) != set(BASE) or not all(type(v) in (float, int) and math.isfinite(v) and v >= 0
                                      for v in p.values()):
        raise ValueError("Use offer.json keys and nonnegative finite numbers")
    if not (0 < p["days"] <= 366 and 0 < p["hours_covered"] <= 24 and
            0 <= p["oxidized_before"] < 1 and 0 <= p["oxidized_after"] <= 1 and
            0 <= p["discount_rate"] <= 1 and 0 < p["years"] <= 100 and
            all(v <= 1 for k,v in p.items() if k.endswith("_fraction")) and
            min(p[k] for k in ("face_ft2","panels","panel_ft2","short_tons","pitch_m",
                                "passive_life_cycles","active_life_cycles")) > 0 and
            p["face_ft2"] <= p["panels"] * p["panel_ft2"]):
        raise ValueError("Check area, time, life, discount, tonnage and fractions")
    days = p["days"]
    rate = p["discount_rate"]
    crf = rate/(1-(1+rate)**(-p["years"])) if rate else 1/p["years"]
    material = p["panels"] * p["sheet_usd"]
    length = p["panels"] * p["panel_ft2"] * 0.3048**2 / p["pitch_m"]
    crew = days * p["crew_usd_hour"]/60
    placement = crew*p["incumbent_minutes"]
    ordinary = placement + material*p["incumbent_sets_per_year"]
    shared = (placement + crew*p["passive_extra_minutes"] + crf*p["passive_extra_capital"]
              + p["passive_extra_fixed_year"])
    passive = shared + days*(material+length*p["passive_usd_m"])/p["passive_life_cycles"]
    best = min(ordinary, passive, p["strong_competitor_usd_year"])
    step = shared + crew*p["gas_extra_minutes"] + p["gas_extra_fixed_year"]
    sheet_cost = material+length*(p["passive_usd_m"]+p["gas_extra_usd_m"])
    active = step + crf*p["gas_extra_capital"] + days*sheet_cost/p["active_life_cycles"]
    # Input is flux reaching air, after existing collection and oxidation.
    atm = (p["ordinary_tarp_flux_g_m2_day"] * p["face_ft2"] * 0.3048**2 * days
           * p["hours_covered"] / 24 / 1e6)
    through = atm/(1-p["oxidized_before"])
    capture = (through * p["area_fraction"] * p["available_fraction"]
               * p["contact_fraction"] * (1-p["edge_loss_fraction"]))
    project = ((through-capture)*(1-p["oxidized_after"]) + capture*p["slip_fraction"]
               + p["extra_losses_t_year"])
    avoided = atm - project
    paid = min(p["paid_capacity_mmbtu_year"], capture*HHV*p["paid_fraction"])
    income = paid*p["retained_net_usd_mmbtu"]
    margin = best - active + income
    annual_room = best + income - step - crf*p["gas_extra_capital"]
    # All investment ceilings are signed and conditional on every other input.
    return dict(ordinary=ordinary, passive=passive, active=active, best=best,
                t_atmosphere=atm, t_capture=capture, t_net=avoided, paid_mmbtu=paid,
                extra_energy_income=income, vs_ordinary_no_gas=ordinary-active,
                vs_best_no_gas=best-active, annual_net=margin,
                usd_per_waste_t=margin/(p["short_tons"]*0.90718474),
                usd_per_CH4_t=(active-best-income)/avoided if avoided>0 else None,
                min_price=max(0,active-best)/paid if paid else None,
                max_gas_capital=p["gas_extra_capital"]+margin/crf,
                min_cycles=days*sheet_cost/annual_room if annual_room>0 else None)


def cases(p):
    yield "input", p
    for flux in (85,116,207):
        for price in (3,8,12,16):
            yield f"flux_{flux}_price_{price}", dict(p,ordinary_tarp_flux_g_m2_day=flux,
                                                     retained_net_usd_mmbtu=price)
    high = dict(p,ordinary_tarp_flux_g_m2_day=207,retained_net_usd_mmbtu=12)
    yield "high_20pct_less_uptime", dict(high,available_fraction=.8*p["available_fraction"])
    yield "high_half_tarp_life", dict(high,active_life_cycles=p["active_life_cycles"]/2)
    yield "high_extra_5_min", dict(high,gas_extra_minutes=p["gas_extra_minutes"]+5)
    yield "high_200_paid_mmbtu", dict(high,paid_capacity_mmbtu_year=200)
    yield "high_two_year_plain", dict(high,incumbent_sets_per_year=0.5)
    yield "high_identical_skin", dict(high,passive_usd_m=p["passive_usd_m"]+p["gas_extra_usd_m"],
                                      gas_extra_usd_m=0)
    yield "high_cheap_competitor", dict(high,strong_competitor_usd_year=50000)
    yield "high_reversal", dict(high,area_fraction=.2,contact_fraction=.3,
                                oxidized_before=.25,oxidized_after=0)
    yield "flux_zero", dict(p,ordinary_tarp_flux_g_m2_day=0)


if __name__ == "__main__":
    source = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else BASE
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["case", *assess(source)])
    for name,p in cases(source):
        writer.writerow([name,*("" if val is None else f"{val:.4f}" for val in assess(p).values())])
