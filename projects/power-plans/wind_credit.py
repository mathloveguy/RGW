"""Does a US wind farm's output fall when its ten-year tax credit ends?

Usage: python wind_credit.py CACHE_DIR [wind_credit.csv]

Downloads six public PUDL tables (EIA-860, EIA-923) to CACHE_DIR if absent and
compares each farm's net generation in the 12 months after its tenth
anniversary with the 12 months before, relative to wind farms nearby in the
same months. Explained in WIND_CREDIT.md. Needs numpy, pandas and pyarrow.
"""
import os
import sys
import urllib.request

import numpy as np
import pandas as pd

np.seterr(all="ignore")
BASE = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/"
TABLES = [
    "core_eia860__scd_generators", "core_eia860__scd_generators_wind",
    "core_eia860__scd_plants", "core_eia__entity_generators",
    "core_eia__entity_plants", "core_eia923__monthly_generation_fuel",
]
cache = sys.argv[1]
os.makedirs(cache, exist_ok=True)
for t in TABLES:
    path = f"{cache}/{t}.parquet"
    if not os.path.exists(path):
        urllib.request.urlretrieve(BASE + t + ".parquet", path)


def read(t, **k):
    return pd.read_parquet(f"{cache}/{t}.parquet", **k)


def month(d):
    """Months since January 2000."""
    return (d.dt.year - 2000) * 12 + d.dt.month - 1


# ---- farms -----------------------------------------------------------------
gen = read("core_eia860__scd_generators", filters=[("energy_source_code_1", "==", "WND")])
gen["year"] = pd.to_datetime(gen.report_date).dt.year
gen = gen.merge(read("core_eia__entity_generators")[
    ["plant_id_eia", "generator_id", "generator_operating_date"]], on=["plant_id_eia", "generator_id"])
gen["cod"] = pd.to_datetime(gen.generator_operating_date)
gen = gen.sort_values(["plant_id_eia", "generator_id", "year"])
op = gen[(gen.operational_status == "existing") & gen.cod.notna() & (gen.year >= 2005)]
P = op.drop_duplicates(["plant_id_eia", "generator_id"], keep="last").groupby("plant_id_eia").agg(
    cap=("capacity_mw", "sum"), first=("cod", "min"), last=("cod", "max"))
P = P.join(read("core_eia__entity_plants").set_index("plant_id_eia")[
    ["plant_name_eia", "state", "latitude", "longitude"]])
pl = read("core_eia860__scd_plants")
pl = pl[pl.plant_id_eia.isin(P.index)].sort_values("report_date")
P["ba"] = pl.dropna(subset=["balancing_authority_code_eia"]).groupby(
    "plant_id_eia").balancing_authority_code_eia.last()
P["ba"] = P.ba.astype(object).where(P.ba.notna(), "none")
P["m0"], P["m1"] = month(P["first"]), month(P["last"])

# Repowering flags: every year with a planned repowering date, a turbine model
# change after 2015 or a capacity change above 3%.
planned = gen.loc[gen.planned_repower_date.notna(), ["plant_id_eia", "planned_repower_date"]].copy()
planned["year"] = pd.to_datetime(planned.planned_repower_date).dt.year
w = read("core_eia860__scd_generators_wind")
w["year"] = pd.to_datetime(w.report_date).dt.year
w = w.sort_values(["plant_id_eia", "generator_id", "year"])
w["prev"] = w.groupby(["plant_id_eia", "generator_id"]).predominant_turbine_model.shift()
model = w[(w.year >= 2016) & w.prev.notna() & w.predominant_turbine_model.notna()
          & (w.predominant_turbine_model != w.prev)]
cy = op[op.year >= 2013].groupby(["plant_id_eia", "year"]).capacity_mw.sum().reset_index()
cy["r"] = cy.capacity_mw / cy.groupby("plant_id_eia").capacity_mw.shift()
resized = cy[(cy.r - 1).abs() > 0.03]
flags = pd.concat([z[["plant_id_eia", "year"]] for z in (planned, model, resized)], ignore_index=True)
P = P[P.latitude.notna() & P.longitude.notna()]

# ---- monthly generation ----------------------------------------------------
m = read("core_eia923__monthly_generation_fuel", filters=[("energy_source_code", "==", "WND")])
m["t"] = month(pd.to_datetime(m.report_date))
G = m.groupby(["plant_id_eia", "t"]).net_generation_mwh.sum(min_count=1).unstack()
END = int(m.t.max())
G = G.reindex(index=P.index, columns=range(12, END + 1)).astype(float)
X, C0 = G.values, 12
# Farms that report every month appear in the current-year file.
P["monthly"] = G[[END - 7, END - 6, END - 5, END - 4]].notna().sum(axis=1) >= 3

FLAG = pd.crosstab(flags.plant_id_eia, flags.year).reindex(
    index=P.index, columns=range(1995, 2041), fill_value=0).values > 0
P["flagged"] = FLAG.any(axis=1)

cap, m0, m1 = P.cap.values, P.m0.values, P.m1.values
usable = np.where(((P.m1 - P.m0) <= 3) & (P.cap >= 20))[0]  # one build phase, 20 MW or more
la, lo = np.radians(P.latitude.astype(float).values), np.radians(P.longitude.astype(float).values)
KM = np.array([12742 * np.arcsin(np.sqrt(
    np.sin((la - la[i]) / 2) ** 2 + np.cos(la) * np.cos(la[i]) * np.sin((lo - lo[i]) / 2) ** 2))
    for i in range(len(P))])


def total(a, b):
    """Generation from month a to month b for every farm; missing if any month is."""
    if a < C0 or b > END:
        return np.full(len(P), np.nan)
    return X[:, a - C0:b + 1 - C0].sum(axis=1)


def repowered(a, b):
    """Repowering flagged from the year before month a to the year after month b."""
    return FLAG[:, 2000 + a // 12 - 1 - 1995:2000 + b // 12 + 2 - 1995].any(axis=1)


def compare(age=10, pre=(-12, -1), post=(0, 11), radius=200):
    """Log change around an anniversary, minus the median change at nearby farms.

    Neighbours were running 18 months before the window, have no repowering flag
    in it and do not themselves pass age ten inside it.
    """
    out = []
    for i in usable:
        T = m1[i] + 12 * age
        a0, a1, b0, b1 = T + pre[0], T + pre[1], T + post[0], T + post[1]
        A, B = total(a0, a1), total(b0, b1)
        bad = repowered(a0, b1)
        if not (A[i] > 0 and B[i] > 0) or bad[i]:
            continue
        ok = (KM[i] <= radius) & (A > 0) & (B > 0) & (cap >= 20) & ~bad & (m1 + 18 <= a0)
        ok &= ~((m0 + 120 <= b1) & (m1 + 120 >= a0 + 1))
        ok[i] = False
        if ok.sum() < 2:
            continue
        lr = np.log(B / A)
        out.append((P.index[i], T, lr[i], np.median(lr[ok]), lr[i] - np.median(lr[ok]), A[i], B[i], ok.sum()))
    d = pd.DataFrame(out, columns="plant_id_eia T own neighbours diff before_mwh after_mwh n_neighbours".split())
    d = d.merge(P[["plant_name_eia", "state", "ba", "cap", "last", "monthly"]], left_on="plant_id_eia", right_index=True)
    d["built"] = d["last"].dt.year
    return d


def show(d, label, n=1000):
    """Mean with log changes clipped at +/-0.4, and the median, in per cent.

    95% ranges resample groups of farms sharing a state and a quarter.
    """
    if len(d) < 6:
        print(f"{label:42s} n={len(d)}")
        return
    v, g = d["diff"].values, pd.factorize(d.state.astype(str) + (d["T"] // 3).astype(str))[0]
    groups = [np.where(g == j)[0] for j in range(g.max() + 1)]
    rng = np.random.default_rng(0)
    pct = lambda x: 100 * (np.exp(x) - 1)
    f = lambda x: (pct(np.clip(x, -.4, .4).mean()), pct(np.median(x)))
    b = np.array([f(v[np.concatenate([groups[j] for j in rng.integers(0, len(groups), len(groups))])]) for _ in range(n)])
    lo_, hi_ = np.percentile(b, [2.5, 97.5], axis=0)
    e = f(v)
    print(f"{label:42s} n={len(d):3d} {d.cap.sum():7.0f} MW  mean {e[0]:6.1f} [{lo_[0]:6.1f},{hi_[0]:6.1f}]"
          f"  median {e[1]:6.1f} [{lo_[1]:6.1f},{hi_[1]:6.1f}]  down>5%: {np.mean(v < -.05):.0%}")


def seasons(sel, label):
    """Change by calendar month against long-in-credit or long-expired farms within 250 km."""
    rows = []
    for q in sel.itertuples():
        i, T = P.index.get_loc(q.plant_id_eia), q.T
        ok = (KM[i] <= 250) & (cap >= 20) & ~repowered(T - 12, T + 11) & (m1 + 18 <= T - 12)
        ok &= (m0 + 120 > T + 11) | (m1 + 120 < T - 12)
        ok[i] = False
        if ok.sum() < 2:
            continue
        v = np.full((12, 2), np.nan)
        for h in range(12):
            a, b = T - 12 + h - C0, T + h - C0
            c = X[ok]
            g = (c[:, a] > 0) & (c[:, b] > 0)
            if g.sum() > 1:
                v[(T + h) % 12] = X[i, b], X[i, a] * c[g][:, b].sum() / c[g][:, a].sum()
        rows.append(v)
    A, rng = np.array(rows), np.random.default_rng(3)
    est = lambda Z, k: 100 * (np.nansum(Z[:, k, 0]) / np.nansum(Z[:, k, 1]) - 1)
    print(label, f"n={len(A)}", " ".join(f"{k + 1}:{est(A, [k]):.0f}" for k in range(12)))
    for name, k in (("March-April", [2, 3]), ("July-August", [6, 7]), ("October-November", [9, 10])):
        b = [est(A[rng.integers(0, len(A), len(A))], k) for _ in range(1000)]
        print(f"   {name:17s} {est(A, k):6.1f} [{np.percentile(b, 2.5):.1f},{np.percentile(b, 97.5):.1f}]")


def local_offset(sel, d):
    """Share of the lost output regained by in-credit farms within 50 km, relative to those 100-300 km away."""
    r = []
    for q in sel.itertuples():
        i, T = P.index.get_loc(q.plant_id_eia), q.T
        A, B = total(T - 12, T - 1), total(T, T + 11)
        ok = (m0 + 120 > T + 11) & (m1 + 18 <= T - 12) & (cap >= 20) & (A > 0) & (B > 0) & ~repowered(T - 12, T + 11)
        near, far, lr = ok & (KM[i] <= 50), ok & (KM[i] >= 100) & (KM[i] <= 300), np.log(B / A)
        if near.sum() < 1 or far.sum() < 2:
            continue
        e = d[(d["T"] - T).abs() <= 3]
        e = e[[KM[i][P.index.get_loc(k)] <= 50 for k in e.plant_id_eia]]
        lost = (e.before_mwh * (1 - np.exp(e["diff"]))).sum()
        r.append((np.average(lr[near], weights=A[near]) - np.median(lr[far]), lost / A[near].sum()))
    r, rng = np.array(r), np.random.default_rng(1)
    f = lambda z: (z[:, 0] * z[:, 1]).sum() / (z[:, 1] ** 2).sum()
    b = [f(r[rng.integers(0, len(r), len(r))]) for _ in range(2000)]
    print(f"\nLocal offset n={len(r)}: a full offset would raise nearby in-credit farms {100 * r[:, 1].mean():.0f}% on average;"
          f" share regained {f(r):.2f} [{np.percentile(b, 2.5):.2f},{np.percentile(b, 97.5):.2f}]")


def shortfall(bas, y0, y1, age=10, year=2025):
    """Generation in a calendar year against the 12 months before the anniversary, scaled by neighbours."""
    b0, b1, out = (year - 2000) * 12, (year - 2000) * 12 + 11, []
    for i in usable:
        T = m1[i] + 12 * age
        if P.ba.iloc[i] not in bas or not y0 <= P["last"].iloc[i].year <= y1 or T > b0:
            continue
        A, B, bad = total(T - 12, T - 1), total(b0, b1), repowered(T - 12, b1)
        if not (A[i] > 0 and np.isfinite(B[i])) or bad[i]:
            continue
        ok = (KM[i] <= 250) & (A > 0) & (B > 0) & (cap >= 20) & ~bad & (m1 + 18 <= T - 12)
        ok &= (m0 + 120 > b1) | (m1 + 120 < T - 12)
        ok[i] = False
        if ok.sum() >= 2:
            out.append((cap[i], A[i] * np.exp(np.median(np.log(B[ok] / A[ok]))) / 1e6, B[i] / 1e6))
    Z, rng = np.array(out), np.random.default_rng(1)
    if len(Z) < 6:
        return
    s = np.array([(lambda q: (q[:, 2].sum() - q[:, 1].sum(), 100 * (q[:, 2].sum() / q[:, 1].sum() - 1)))(
        Z[rng.integers(0, len(Z), len(Z))]) for _ in range(1000)])
    lo_, hi_ = np.percentile(s, [2.5, 97.5], axis=0)
    d = Z[:, 2].sum() - Z[:, 1].sum()
    print(f"  {'/'.join(bas):10s} built {y0}-{y1} age {age}: n={len(Z)} {Z[:, 0].sum():.0f} MW, {year} output "
          f"{Z[:, 2].sum():.2f} TWh against {Z[:, 1].sum():.2f} expected: {d:.2f} [{lo_[0]:.2f},{hi_[0]:.2f}] TWh, "
          f"{100 * d / Z[:, 1].sum():.0f}% [{lo_[1]:.0f},{hi_[1]:.0f}]")


if __name__ == "__main__":
    BIG2 = ["SWPP", "ERCO"]
    print("Data through month", 2000 + END // 12, END % 12 + 1, "- change in the 12 months after each anniversary, %")
    for age in range(4, 13):
        show(compare(age), f"age {age}, all regions")
    d = compare(10)
    print()
    for ba in ("SWPP", "ERCO", "MISO"):
        for y0, y1 in ((2003, 2008), (2009, 2011), (2012, 2016)):
            show(d[(d.ba == ba) & d.built.between(y0, y1)], f"age 10, {ba}, built {y0}-{y1}")
    for y0, y1 in ((2003, 2008), (2009, 2011), (2012, 2016)):
        show(d[~d.ba.isin(["SWPP", "ERCO", "MISO"]) & d.built.between(y0, y1)], f"age 10, elsewhere, built {y0}-{y1}")
    late = d[d.ba.isin(BIG2) & (d.built >= 2012)].sort_values("diff")
    print("\nChecks on SPP and ERCOT farms built 2012 or later")
    show(late, "base")
    show(late[late.monthly], "monthly reporters only")
    show(late.iloc[5:], "without the five largest drops")
    for r in (100, 300):
        q = compare(10, radius=r)
        show(q[q.ba.isin(BIG2) & (q.built >= 2012)], f"neighbours within {r} km")
    for post, name in (((12, 23), "second year"), ((24, 35), "third year")):
        q = compare(10, post=post)
        show(q[q.ba.isin(BIG2) & (q.built >= 2012)], name)
    for age in (5, 6, 7, 8, 9):
        q = compare(age)
        show(q[q.ba.isin(BIG2) & (q.built >= 2012)], f"placebo: age {age}")
    print("\nBy calendar month, first year after against last year before, %")
    seasons(late[late.ba == "SWPP"], "SPP")
    seasons(late[late.ba == "ERCO"], "ERCOT")
    local_offset(late, d)
    print("\n2025 output against the last credit year")
    for ba in (["SWPP"], ["ERCO"], ["MISO"]):
        shortfall(ba, 2012, 2014)
    print(" placebo: same sum with the base year at age 6 or 7, farms still in credit through 2025")
    for ba in (["SWPP"], ["ERCO"]):
        shortfall(ba, 2016, 2018, age=6)
        shortfall(ba, 2016, 2017, age=7)
    up = P[~P.flagged & P["last"].dt.year.between(2016, 2021)].copy()
    up["twh"] = pd.Series(total(300, 311), index=P.index) / 1e6
    print("\nFarms built 2016-2021 with no repowering flag:")
    print(up.groupby(up.ba.where(up.ba.isin(["SWPP", "ERCO", "MISO"]), "elsewhere")).agg(
        farms=("cap", "size"), mw=("cap", "sum"), twh_2025=("twh", "sum")).round(1).to_string())
    if len(sys.argv) > 2:
        t = d[["plant_id_eia", "plant_name_eia", "state", "ba", "cap", "last", "before_mwh", "after_mwh",
               "own", "neighbours", "diff", "n_neighbours", "monthly"]].copy()
        for c in ("own", "neighbours", "diff"):
            t[c] = (100 * (np.exp(t[c]) - 1)).round(1)
        t = t.rename(columns={"last": "in_service", "cap": "mw", "own": "change_pct", "neighbours": "neighbours_pct",
                              "diff": "relative_pct"})
        t["in_service"] = t.in_service.dt.strftime("%Y-%m")
        t.round(1).sort_values("relative_pct").to_csv(sys.argv[2], index=False)
