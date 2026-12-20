"""Cap the no-notice duration of detected oil and gas methane emissions.

Usage: python3 projects/methane-repairs/duration.py

Standard library only. No data is downloaded: every input below is a count
published in REFLIGHT.md (Permian, San Joaquin Valley and five other basins,
Carbon Mapper Tanager scenes and plumes, 150 m grouping, cloud below 25%), or a
published avoided-emission figure quoted there or in DURATION.md. Section 7 also
uses three recurrence percentages quoted from RECORDS.md at 150 m and 2,000 m
grouping. DURATION.md states the lemma this script applies and its assumptions.

Lemma (DURATION.md, section 1). If a clear pass at gap t after a detection is
scheduled independently of the source's emission, and detects any emission at
or above the scene's 50% detection rate (POD50) with probability at least d,
then P(the source emits at or above POD50 at t) <= R(t) / d, where R(t) is the
probability that the pass shows a plume within the grouping radius. Averaged
over a window of mean length H after a repair, the expected number of days at
or above POD50 is at most R* H / d when R <= R* on the window.

Rates given in REFLIGHT.md only as rounded percentages are expanded to every
count consistent with the rounding, and the largest is used for upper bounds.
"""
import math

ALPHA = 0.05  # two-sided Clopper-Pearson intervals


def log_pmf(k, n, p):
    if p <= 0.0:
        return 0.0 if k == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if k == n else -math.inf
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))


def cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p)."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    terms = [log_pmf(i, n, p) for i in range(k + 1)]
    m = max(terms)
    return min(1.0, math.exp(m) * sum(math.exp(t - m) for t in terms))


def bisect(f, lo=0.0, hi=1.0, it=200):
    """Root of a function that is decreasing in p, f(lo) > 0 > f(hi)."""
    for _ in range(it):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def cp_upper(k, n, alpha=ALPHA):
    if k >= n:
        return 1.0
    return bisect(lambda p: cdf(k, n, p) - alpha / 2)


def cp_lower(k, n, alpha=ALPHA):
    if k <= 0:
        return 0.0
    return 1.0 - cp_upper(n - k, n, alpha)


def counts(pct, n):
    """Every count k with k/n rounding to pct percent (half up)."""
    ks = [k for k in range(n + 1) if math.floor(100 * k / n + 0.5) == pct]
    assert ks, (pct, n)
    return ks


# Published counts (REFLIGHT.md, "A basin without notices" and the triage section).
# Each entry: label, k (largest count consistent with rounding), n, note.
def rates():
    out = []

    def add(label, k, n, how="exact"):
        out.append((label, k, n, how))

    add("Permian, all detection days, next clear pass within 7 d", 29, 84)
    ks = counts(17, 103)
    add("Permian, all detection days, 8-21 d", max(ks), 103, f"17% of 103: k in {ks}")
    ks = counts(19, 157)
    add("Permian, all detection days, 22-60 d", max(ks), 157, f"19% of 157: k in {ks}")
    ks = counts(15, 634)
    add("Permian, all detection days, after 60 d", max(ks), 634,
        f"15% of 634: k in {ks[0]}..{ks[-1]}")
    add("Permian, first detections, within 7 d", 13, 56)
    add("Permian, first detections, after 7 d", 68, 644)
    add("Seven basins, first detections, within 7 d", 16, 77)
    add("Seven basins, first detections, after 7 d", 95, 845)
    add("Seven basins, all detection days, within 7 d", 38, 123)
    add("Seven basins, all detection days, after 7 d", 199, 1185)
    add("Seven basins, first plume >= 1,000 kg/h, next clear pass", 27, 197)
    add("Seven basins, first plume >= 4 x next POD50, next clear pass", 30, 182)
    return out


COAL = (15, 19)  # coal mine vents, next clear pass, same scenes and rules

CLAIMS = [  # (who, cars for a year, sum of detected rates of the repaired events, kg/h)
    # CARB's board presentation of 23 October 2025 (slide 19) footnotes ~18,000 cars as
    # "Estimated using 20-year global warming potential values".
    ("CARB, Oct-Nov 2025, 10 repaired events", 18000, 3266),
    # The Governor's release of 27 October 2026 gives 42,000 vehicles for 20 oil and gas
    # leaks and states no method. If those 20 are among the 24 repaired events to
    # October 2026 (8,407 kg/h), their summed rate is lower and the days needed higher.
    ("42,000 vehicles, Oct 2026, 24 repaired events", 42000, 8407),
]
STATED_BASIS = {"CARB, Oct-Nov 2025, 10 repaired events": "20-year"}
CAR_T_CO2E = (4.29, 4.6)  # EPA equivalencies; the often-quoted older value
GWP = {"100-year": (25, 28, 29.8), "20-year": (72, 82.5, 84)}  # AR4, AR6 fossil, AR5 (no-cc)
CARB_AR4_GWP20 = 72  # the 20-year AR4 value in CARB's SLCP inventory


def implied_days(cars, kg_h, car_t, gwp):
    tonnes_ch4 = cars * car_t / gwp
    return tonnes_ch4 / (kg_h * 24 / 1000)


def main():
    print("1. Published next-clear-pass recurrence rates (95% Clopper-Pearson)")
    table = {}
    for label, k, n, how in rates():
        lo, hi = cp_lower(k, n), cp_upper(k, n)
        table[label] = (k / n, hi)
        extra = "" if how == "exact" else f"   [{how}]"
        print(f"   {label:62s} {k:4d}/{n:<5d} {100*k/n:5.1f}%  [{100*lo:4.1f}, {100*hi:4.1f}]{extra}")
    kc, nc = COAL
    print(f"   {'Coal mine vents (positive control), next clear pass':62s} {kc:4d}/{nc:<5d}"
          f" {100*kc/nc:5.1f}%  [{100*cp_lower(kc, nc):4.1f}, {100*cp_upper(kc, nc):4.1f}]")

    beyond = ["Permian, all detection days, 8-21 d", "Permian, all detection days, 22-60 d",
              "Permian, all detection days, after 60 d"]
    r_point = max(table[b][0] for b in beyond)
    r_upper = max(table[b][1] for b in beyond)
    r_first = table["Permian, first detections, after 7 d"]
    print(f"\n   Largest gap-resolved rate beyond a week: {100*r_point:.1f}%"
          f" (95% upper bound {100*r_upper:.1f}%)")

    print("\n2. Days the published figures need at the detected rate (implied duration D)")
    need = {}
    for who, cars, kg_h in CLAIMS:
        for horizon, gwps in GWP.items():
            ds = [implied_days(cars, kg_h, c, g) for c in CAR_T_CO2E for g in gwps]
            need[(who, horizon)] = (min(ds), max(ds))
            print(f"   {who:46s} {horizon}: {min(ds):5.1f}-{max(ds):5.1f} days")

    d_values = [("0.5, the definition of POD50", 0.5),
                (f"{cp_lower(kc, nc):.3f}, coal control 95% lower bound", cp_lower(kc, nc)),
                (f"{kc/nc:.3f}, coal control point estimate", kc / nc),
                ("0.375, POD50 with a quarter of clear scenes clouded over the source", 0.375)]
    print("\n3. Cap on days at or above POD50 over a window of mean length H after repair")
    for H in (45, 90):
        print(f"   H = {H} days")
        for name, d in d_values:
            caps = [r * H / d for r in (r_first[0], r_point, r_upper)]
            print(f"     d = {name:66s}"
                  f" first-detection rate {caps[0]:5.1f}, largest bin {caps[1]:5.1f},"
                  f" its 95% upper {caps[2]:5.1f} days")

    print("\n4. Mean window H the figures need (H >= d D / R), d = 0.5")
    for (who, horizon), (dlo, dhi) in need.items():
        hs = [0.5 * dlo / r for r in (r_upper, r_point, r_first[0])]
        print(f"   {who:46s} {horizon}: H >= {hs[0]:5.1f} (95% upper rate),"
              f" {hs[1]:5.1f} (largest bin), {hs[2]:5.1f} days (first detections)")

    print("\n5. Share of detections still at or above POD50 when a 7-11 day notice arrives")
    r821 = table["Permian, all detection days, 8-21 d"]
    for name, d in d_values[:2]:
        print(f"   d = {name:52s} at most {100*r821[0]/d:4.1f}%"
              f" (95% upper {100*r821[1]/d:4.1f}%); first detections after 7 d at most"
              f" {100*r_first[0]/d:4.1f}%")
    lo50 = cp_lower(1, 7)
    print(f"   EPA's seven notices: 1 of 7 emissions still going at the notice"
          f" (95% interval {100*lo50:.1f}-{100*cp_upper(1, 7):.1f}%)")

    print("\n6. CARB's stated basis (20-year values) against the 45-day caps")
    who = CLAIMS[0][0]
    dlo, dhi = need[(who, STATED_BASIS[who])]
    ar4 = [implied_days(CLAIMS[0][1], CLAIMS[0][2], c, CARB_AR4_GWP20) for c in CAR_T_CO2E]
    r_first_hi = cp_upper(68, 644)
    print(f"   {who}: needs {dlo:.1f}-{dhi:.1f} days ({min(ar4):.1f}-{max(ar4):.1f} with AR4's 72)")
    rows = [("first-detection rate, d = 0.5", r_first[0], 0.5),
            ("first-detection rate 95% upper, d = 0.5", r_first_hi, 0.5),
            ("largest bin, d = 0.5", r_point, 0.5),
            ("largest bin 95% upper, d = 0.5", r_upper, 0.5),
            ("largest bin, d = coal point estimate", r_point, kc / nc),
            ("largest bin 95% upper, d = coal point estimate", r_upper, kc / nc)]
    for name, r, d in rows:
        cap = r * 45 / d
        verdict = ("allows all" if cap >= dhi else "allows none" if cap < dlo
                   else "allows some")
        print(f"   cap with {name:48s} {cap:5.1f} days: {verdict}")
    w_need = [0.5 * x / r_first[0] for x in (dlo, dhi)]
    print(f"   window needed at the first-detection rate, d = 0.5: {w_need[0]:.0f}-{w_need[1]:.0f} days")

    print("\n7. Grouping radius: apples-to-apples 150 m vs 2,000 m (quoted from RECORDS.md, not re-derived)")
    # RECORDS.md, Permian 1B2 spatial control row (all gaps, including <=7 d):
    # grouping within 2,000 m instead of 150 m merges 700 sources into 489 and raises
    # next-clear-pass recurrence from 11.6% (81/700) to 18.2% (89/489), and all-later-
    # clear-pass recurrence from 10.8% to 19.4%. Wider grouping merges neighbouring pads
    # into one source, so its cap is looser. Report exact 95% Clopper-Pearson intervals
    # on both next-clear-pass counts and keep >7 d vs all-gaps separated explicitly.
    n150, k150 = 700, 81  # exact count rounding to 11.6%
    n2k, k2k = 489, 89    # exact count rounding to 18.2%
    assert round(100 * k150 / n150, 1) == 11.6
    assert round(100 * k2k / n2k, 1) == 18.2
    radius_rows = [
        ("next clear pass, 150 m (>7 d only, 68/644)", r_first[0], cp_lower(68, 644), cp_upper(68, 644)),
        ("next clear pass, 150 m (all gaps, 81/700)", k150 / n150, cp_lower(k150, n150), cp_upper(k150, n150)),
        ("next clear pass, 2,000 m (all gaps, 89/489)", k2k / n2k, cp_lower(k2k, n2k), cp_upper(k2k, n2k)),
        ("all later clear passes, 150 m (all gaps, 10.8%)", 0.1085, None, None),
        ("all later clear passes, 2,000 m (all gaps, 19.4%)", 0.1945, None, None),
    ]
    for name, r, rlo, rhi in radius_rows:
        cap = r * 45 / 0.5
        verdict = ("allows all" if cap >= dhi else "allows none" if cap < dlo
                   else "allows some")
        if rlo is not None:
            print(f"   cap with {name:50s} {cap:5.1f} d (95% CP [{100*rlo:4.1f}%, {100*rhi:4.1f}%] -> [{rlo*45/0.5:4.1f}, {rhi*45/0.5:4.1f}] d): {verdict}")
        else:
            print(f"   cap with {name:50s} {cap:5.1f} d (n_passes not quoted in RECORDS.md): {verdict}")
    # Apples-to-apples next-clear-pass all-gaps comparison (150 m 81/700 vs 2,000 m 89/489):
    cap_150_all = radius_rows[1][1] * 45 / 0.5
    cap_2km_next = radius_rows[2][1] * 45 / 0.5
    cap_2km_all = radius_rows[4][1] * 45 / 0.5
    ar5_lo = implied_days(CLAIMS[0][1], CLAIMS[0][2], CAR_T_CO2E[0], 84)
    print(f"   note: at AR5 GWP20=84 and 4.29 tCO2e/car, CARB 10-event need = {ar5_lo:.2f} d "
          f"(just below 150 m >7 d 95% upper cap {r_first_hi*45/0.5:.2f} d)")

    # Decisive comparisons checked by DURATION.md's claims.
    worst_cap = r_upper * 45 / 0.5
    least_100 = min(need[(w, "100-year")][0] for w, _, _ in CLAIMS)
    print(f"\nCheck 1: largest 45-day cap at d = 0.5 and the 95% upper rate = {worst_cap:.1f} days;"
          f" least 100-year need = {least_100:.1f} days ->",
          "PASS" if worst_cap < least_100 else "FAIL")
    bin_cap, first_cap = r_point * 45 / 0.5, r_first[0] * 45 / 0.5
    ok = first_cap < dlo <= dhi <= bin_cap
    print(f"Check 2: CARB's 20-year need {dlo:.1f}-{dhi:.1f} days lies above the first-detection cap"
          f" {first_cap:.1f} and within the largest-bin cap {bin_cap:.1f} ->", "PASS" if ok else "FAIL")
    ok3 = cap_150_all < dlo and dhi <= cap_2km_next and dhi <= cap_2km_all
    print(f"Check 3 (apples-to-apples all-gaps next pass): 150 m cap {cap_150_all:.1f} < {dlo:.1f}"
          f" and 2,000 m next-pass cap {cap_2km_next:.1f} >= {dhi:.1f} (all-later {cap_2km_all:.1f}) ->",
          "PASS" if ok3 else "FAIL")


if __name__ == "__main__":
    main()
