"""Cash-flow sensitivities, November 2022 USD per captured tonne. See CYCLIC.md.

Run python3 -B lifecycle.py > lifecycle.csv. No fatigue life or inspection
schedule is inferred. The 66-bar inventory and costs are frozen for portability.
"""
import csv
from math import isclose
from statistics import mean
import sys

# humid/results/margin.csv, $300/kW/K, zero gas return, and vessel.csv at 66 bar.
OUTPUT = 1181467*.95*.85
CYCLES = 231913.82764363/10
HORIZON = 30
MEDIA = 387145.16440709*6
MODULES = 24
SHELLS = {"reference": 9393155.89853282, "101D_discount": 2334247.83890181}
BASE = 5.53729385             # includes ten-year solid purchases, excludes open items
TARGET = 5.84
MAINT = (3548680*1.25 + 5323019)/671212000
INITIAL = (.0884 + 11089624/671212000 + MAINT)/OUTPUT
DISCOUNT = .0656
FACTOR = DISCOUNT/(1-(1+DISCOUNT)**(-HORIZON))/OUTPUT
PPI_2021 = mean([123.6, 123.3, 123.7, 123.8, 123.9, 124., 124.083, 124.089,
                 124.058, 124.654, 124.794, 124.686])
INSPECTION = 3143*132.340/PPI_2021     # SCG-209-E, BLS WPU453201


def events(period):
    if period <= 0:
        raise ValueError("A positive calendar interval is required")
    times = []
    while (len(times)+1)*period < HORIZON:
        times.append((len(times)+1)*period)
    return times


def pv(times):
    return sum((1+DISCOUNT)**-t for t in times)


def row(name, fleet, scenario, period, *, replace_shell=False, inspect=False, refill=False):
    """Isolate the events in each row. Refill substitutes for years 10, 20."""
    times = events(period)
    event_factor = pv(times)*FACTOR
    renew = event_factor if replace_shell else 0.
    media = (event_factor - pv(events(10))*FACTOR)*MEDIA if refill else 0.
    inspection = event_factor*MODULES*INSPECTION if inspect else 0.
    maint = MAINT*fleet/OUTPUT
    premium = renew*fleet + media
    before_checks = BASE + INITIAL*fleet + premium
    # Optional generous credit on the unused part of the last replacement only.
    credit = 0.
    if times:
        unused = 1-(HORIZON-times[-1])/period
        credit = (fleet*replace_shell + MEDIA*refill)*unused*pv([HORIZON])*FACTOR
    return dict(
        fleet=name, scenario=scenario, interval_years=period,
        event_years=" ".join(f"{t:.5f}" for t in times), n_events=len(times),
        shell_upfront_usd=fleet, shell_original_t=INITIAL*fleet, maintenance_included_t=maint,
        shell_renewal_t=renew*fleet, media_replacement_delta_t=media, gross_inspection_t=inspection,
        before_incremental_inspection_t=before_checks,
        all_inspections_incremental_t=before_checks+inspection,
        optional_terminal_credit_t=credit,
        signed_fleet_budget_usd_before_incremental_inspection=(TARGET-BASE-media)/(INITIAL+renew),
        max_extra_per_inspection_usd=max(0, TARGET-before_checks)/(MODULES*event_factor)
        if inspect else "",
    )


def cases():
    for name, fleet in SHELLS.items():
        for life in (150000, 210000, 350000, 500000, 700000):
            yield row(name, fleet, f"shell_{life}", life/CYCLES, replace_shell=True)
        yield row(name, fleet, "media_210000", 210000/CYCLES, refill=True)
        yield row(name, fleet, "both_210000", 210000/CYCLES, replace_shell=True, refill=True)
        for years in (2, 5):
            yield row(name, fleet, f"check_{years}y", years, inspect=True)
            yield row(name, fleet, f"check_refill_{years}y", years, inspect=True, refill=True)


def check():
    assert isclose(FACTOR*pv(range(1, 31))*OUTPUT, 1., abs_tol=1e-11)
    assert abs(FACTOR*MEDIA*pv(events(10))-.15203095) < 1e-8
    assert events(10) == [10, 20] and events(30) == []
    cheap = SHELLS["101D_discount"]
    base = row("", cheap, "", 10, refill=True)
    assert abs(base["before_incremental_inspection_t"]-5.82958042) < 1e-8
    five = row("", cheap, "", 5, inspect=True, refill=True)
    assert isclose(five["media_replacement_delta_t"], FACTOR*MEDIA*pv([5, 15, 25]))
    assert five["optional_terminal_credit_t"] == 0.
    assert len(events(210000/CYCLES)) == 3
    for item in cases():
        assert item["optional_terminal_credit_t"] >= 0
        assert item["shell_renewal_t"] + item["media_replacement_delta_t"] >= item["optional_terminal_credit_t"]


if __name__ == "__main__":
    check()
    rows = list(cases())
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    for item in rows:
        writer.writerow({k: round(v, 8) if isinstance(v, float) else v for k, v in item.items()})
