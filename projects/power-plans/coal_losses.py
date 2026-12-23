"""Did Southeastern coal cost more than the utility's own hourly marginal cost?

python coal_losses.py CACHE_DIR [coal_losses.csv]

Each hour, a balancing area reports to FERC (Form 714) the cost of its next megawatt-hour, the "system lambda". This compares it with
the fuel cost of the area's coal plants, 2021-2025. Net output and fuel burned come from EIA-923 (monthly), the hourly shape from EPA heat
input, and prices from fuel receipts (six-month average). Where FERC Form 1 gives a lower fuel cost for the plant, that is used.
Only coal counts: gas burned in the same boilers is left out, with its share of the output. Fuel is the only cost counted.
Reads PUDL's public nightly tables (about 250 MB on first use, a few minutes). Needs duckdb, numpy, pandas and pyarrow.
"""
import os
import sys
import urllib.request

import duckdb
import numpy as np
import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

cache = sys.argv[1]
os.makedirs(cache, exist_ok=True)
fs = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))
AREAS = {"SOCO": ("C003610", "US/Central"), "DUK": ("C000290", "US/Eastern"), "CPLE": ("C000135", "US/Eastern"), "TVA": ("C004480", "US/Central"),
         "SC": ("C011420", "US/Eastern"), "SEC": ("C003529", "US/Eastern"), "LGEE": ("C003661", "US/Eastern")}
LABEL = {"SOCO": "Southern Company", "DUK": "Duke Energy Carolinas", "CPLE": "Duke Energy Progress", "TVA": "TVA", "SC": "Santee Cooper",
         "SEC": "Seminole Electric", "LGEE": "LG&E and KU"}
STATES = ["AL", "FL", "GA", "KY", "MS", "NC", "SC", "TN"]
FORM1 = {"belews creek": 8042, "marshall": 2727, "cliffside": 2721, "roxboro": 2712, "bowen": 703, "daniel - steam": 6073, "ghent": 1356,
         "mill creek": 1364, "j h miller - total": 6002}


def table(name, columns=None, filters=None):
    path = f"{cache}/{name}.parquet"
    if not os.path.exists(path):
        pq.write_table(pq.read_table(f"pudl.catalyst.coop/nightly/{name}.parquet", filesystem=fs, columns=columns, filters=filters), path)
    return pd.read_parquet(path)


def system_lambda():
    path = f"{cache}/ferc714_xbrl.duckdb"
    if not os.path.exists(path):
        urllib.request.urlretrieve("https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/ferc714_xbrl.duckdb", path)
    name = "balancing_authority_area_system_lambda_data_and_description_of_economic_dispatch_02_6_instant"
    q = duckdb.connect(path, read_only=True).execute(f'select entity_id, publication_time, date, system_lambda from "{name}" where system_lambda is not null').df()
    late = q.date.str.contains("T24:00")
    q["local"] = pd.to_datetime(q.date.str.replace("T24:00", "T00:00"), format="ISO8601") + pd.to_timedelta(late.astype(int), unit="D") - pd.Timedelta(hours=1)
    q = q.sort_values("publication_time").drop_duplicates(["entity_id", "local"], keep="last")
    out = []
    for area, (entity, zone) in AREAS.items():
        s = q[(q.entity_id == entity) & q.local.between("2021", "2025-12-31 23:00")]
        t = pd.DatetimeIndex(s.local).tz_localize(zone, ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)
        s = pd.DataFrame({"t": t, "lam": s.system_lambda.values}).dropna().set_index("t").lam.sort_index()
        s = s.reindex(pd.date_range(s.index[0], s.index[-1], freq="h")).ffill(limit=2)
        month = s.index.tz_localize("UTC").tz_convert(zone).tz_localize(None).to_period("M")
        out.append(pd.DataFrame({"area": area, "t": s.index, "lam": s.values, "m": month}))
    return pd.concat(out)


def price(receipts, fuel):
    r = receipts[(receipts.fuel_type_code_pudl.astype(str) == fuel) & receipts.fuel_cost_per_mmbtu.notna()]
    heat = r.fuel_received_units * r.fuel_mmbtu_per_unit
    k = pd.DataFrame({"plant": r.plant_id_eia, "m": pd.to_datetime(r.report_date).dt.to_period("M"), "heat": heat, "cost": heat * r.fuel_cost_per_mmbtu})
    k = k.groupby(["plant", "m"]).sum().unstack("plant").reindex(pd.period_range("2020-01", "2025-12", freq="M")).fillna(0).rolling(6, min_periods=1).sum()
    return (k["cost"] / k["heat"]).where(k["heat"] > 0).ffill(limit=12).unstack().rename("price")


def rising(y):  # closest non-decreasing curve (pool adjacent violators)
    v = []
    for a in y:
        v.append([a, 1])
        while len(v) > 1 and v[-2][0] > v[-1][0]:
            a2, n2 = v.pop()
            a1, n1 = v.pop()
            v.append([(a1 * n1 + a2 * n2) / (n1 + n2), n1 + n2])
    return np.concatenate([[a] * n for a, n in v])


gen = table("core_eia860m__changelog_generators", ["report_date", "plant_id_eia", "plant_name_eia", "state", "balancing_authority_code_eia", "capacity_mw", "energy_source_code_1"])
gen = gen[gen.state.isin(STATES)].sort_values("report_date")
site = gen.groupby("plant_id_eia").agg(name=("plant_name_eia", "last"), area=("balancing_authority_code_eia", "last"))
coal = set(gen[gen.energy_source_code_1.isin(["BIT", "SUB", "LIG", "RC", "WC"]) & (gen.capacity_mw >= 50)].plant_id_eia)
site = site[site.index.isin(coal) & site.area.isin(AREAS)]
ids = [int(i) for i in site.index]

lam = system_lambda()
years = [("report_date", ">=", pd.Timestamp("2020-01-01")), ("report_date", "<", pd.Timestamp("2026-01-01")), ("plant_id_eia", "in", ids)]
receipts = table("out_eia923__fuel_receipts_costs", None, years)
burn = table("out_eia923__monthly_generation_fuel_combined", None, years)
epa = table("core_epacems__hourly_emissions", ["plant_id_eia", "emissions_unit_id_epa", "operating_datetime_utc", "co2_mass_tons", "heat_content_mmbtu"],
            [("year", ">=", 2021), ("year", "<=", 2025), ("state", "in", STATES), ("plant_id_eia", "in", ids), ("heat_content_mmbtu", ">", 0)])
epa.columns = ["plant", "unit", "t", "co2", "heat"]
epa = epa.assign(area=epa.plant.map(site.area), co2=epa.co2.fillna(0) * 907.18474).merge(lam, on=["area", "t"])

# Coal units: at least one month at 80 kg of CO2 per MMBtu or more (gas gives 53, coal 93-97)
u = epa.groupby(["plant", "unit", "m"])[["co2", "heat"]].sum()
u = (u.co2 / u.heat).where(u.heat > 5e4).groupby(["plant", "unit"]).max()
epa = epa.set_index(["plant", "unit"])
epa = epa[epa.index.isin(u[u >= 80].index)].reset_index()
epa["weighted"] = epa.heat * epa.lam
pm = epa.groupby(["area", "plant", "m"])[["heat", "weighted"]].sum()
pm["lam"] = pm.weighted / pm.heat
pm = pm.reset_index()

burn = burn[burn.prime_mover_code == "ST"].assign(m=pd.to_datetime(burn.report_date).dt.to_period("M"), plant=burn.plant_id_eia)
net = burn.groupby(["plant", "m"]).net_generation_mwh.sum().rename("net")
fuel = burn.assign(f=burn.fuel_type_code_pudl.astype(str)).pivot_table(index=["plant", "m"], columns="f", values="fuel_consumed_mmbtu", aggfunc="sum").fillna(0)
fuel = pd.DataFrame({"coal": fuel.coal, "all": fuel.sum(axis=1), "gas": fuel.gas})
pm = pm.join(net, on=["plant", "m"]).join(fuel, on=["plant", "m"]).join(price(receipts, "coal"), on=["plant", "m"]).join(price(receipts, "gas").rename("gas_price"), on=["plant", "m"])
pm = pm[(pm.net > 0) & (pm.coal > 0) & pm.price.notna()].copy()
pm["year"] = pm.m.dt.year
pm["name"] = pm.plant.map(site.name)

# Use the company's own fuel cost per MWh (Form 1) where it is lower
f1 = table("out_ferc1__yearly_steam_plants_sched402", ["report_year", "utility_name_ferc1", "plant_name_ferc1", "plant_type", "opex_fuel", "net_generation_mwh"])
f1 = f1[(f1.report_year >= 2021) & f1.utility_name_ferc1.astype(str).str.contains("Duke Energy Caro|Duke Energy Prog|Georgia Power|Alabama Power|Mississippi Power|Kentucky Util|Louisville Gas", case=False)]
own = f1[f1.plant_name_ferc1.isin(FORM1)].assign(plant=lambda d: d.plant_name_ferc1.map(FORM1), year=lambda d: d.report_year)
own = (own.opex_fuel / own.net_generation_mwh).groupby([own.plant, own.year]).first().rename("form1")
k = pm.assign(c=pm.coal * pm.price + (pm.gas * pm.gas_price).fillna(0)).groupby(["plant", "year"])[["c", "net"]].sum()
k = pd.DataFrame({"eia": k.c / k.net}).join(own)
k["scale"] = (k.form1 / k.eia).clip(upper=1).fillna(1)
pm = pm.join(k.scale, on=["plant", "year"])

pm["mwh"] = pm.net * pm.coal / pm["all"]
pm["cost"] = pm.coal * pm.price * pm.scale
pm["margin"] = pm.mwh * pm.lam - pm.cost
pm["loss"] = pm.margin.clip(upper=0)

# What the area's gas plants would have charged for the same energy: lambda against gas output within the month, read further up the curve
gas = table("core_eia930__hourly_net_generation_by_energy_source", ["datetime_utc", "balancing_authority_code_eia", "generation_energy_source", "net_generation_adjusted_mwh"],
            [("datetime_utc", ">=", pd.Timestamp("2021-01-01")), ("datetime_utc", "<", pd.Timestamp("2026-01-02")), ("balancing_authority_code_eia", "in", ["SOCO", "DUK", "CPLE", "TVA"]), ("generation_energy_source", "=", "gas")])
gas = gas.pivot_table(index="datetime_utc", columns="balancing_authority_code_eia", values="net_generation_adjusted_mwh", observed=True)
gas.index = gas.index - pd.Timedelta(hours=1)  # hour-ending to hour-beginning
POOL = {"SOCO": ["SOCO"], "TVA": ["TVA"], "DUK": ["DUK", "CPLE"], "CPLE": ["DUK", "CPLE"]}  # Duke dispatches its two Carolinas areas together
hourly = epa.groupby(["area", "plant", "m", "t"]).heat.sum().reset_index().merge(pm[["plant", "m", "mwh", "heat", "margin"]].rename(columns={"heat": "month_heat"}), on=["plant", "m"])
hourly["mw"] = hourly.heat / hourly.month_heat * hourly.mwh
pm["uplift"] = 0.0
pm["beyond"] = 0.0
for area, pool in POOL.items():
    drop = hourly[hourly.area.isin(pool) & (hourly.margin < 0)].groupby("t").mw.sum()
    for month, z in lam[lam.area == area].groupby("m"):
        z = z.set_index("t").lam.to_frame().join(gas[pool].sum(axis=1, min_count=len(pool)).rename("g")).dropna().sort_values("g")
        mine = hourly[(hourly.area == area) & (hourly.m == month) & (hourly.margin < 0)]
        if len(z) < 500 or mine.empty:
            continue
        bins = z.groupby(np.arange(len(z)) * 25 // len(z))
        x, y = bins.g.mean().values, rising(bins.lam.median().values)
        q = drop.reindex(z.index).fillna(0)
        steps = np.linspace(0, 1, 9)
        up = sum(np.interp(z.g + s * q, x, y) for s in steps) / len(steps) - np.interp(z.g, x, y)
        beyond = ((z.g + q - z.g.quantile(0.995)).clip(lower=0) / q.where(q > 0)).fillna(0)
        up = up + beyond * (z.lam.quantile(0.99) - np.interp(z.g + q, x, y)).clip(0)  # past the month's highest gas output: a price only 1% of hours exceeded
        for plant, h in mine.groupby("plant"):
            h = h.set_index("t").mw
            i = pm.index[(pm.plant == plant) & (pm.m == month)]
            pm.loc[i, "uplift"] = (h * up.reindex(h.index).fillna(up.mean())).sum()
            pm.loc[i, "beyond"] = (h * beyond.reindex(h.index).fillna(0)).sum()
pm["loss_after_uplift"] = (pm.loss + pm.uplift).clip(upper=0)

calm = pm.m.dt.month.isin([3, 4, 5, 9, 10, 11])
pm["spring_autumn_loss"] = pm.loss.where(calm, 0)
pm["losing_mwh"] = pm.mwh.where(pm.margin < 0, 0)
pm["losing_months"] = (pm.margin < 0).astype(int)
pm["value"] = pm.mwh * pm.lam
pm["co2"] = pm.coal * 0.0933 * (pm.margin < 0)  # tonnes, coal burned in losing months
SUMS = ["net", "mwh", "coal", "all", "cost", "value", "margin", "loss", "loss_after_uplift", "spring_autumn_loss", "losing_mwh", "beyond", "losing_months", "co2"]


def summary(keys):
    s = pm.groupby(keys)[SUMS].sum()
    return pd.DataFrame({"coal_twh": s.mwh / 1e6, "coal_share_of_fuel": s.coal / s["all"], "fuel_cost_per_mwh": s.cost / s.mwh, "lambda_per_mwh": s.value / s.mwh, "margin_musd": s.margin / 1e6,
                         "losing_months": s.losing_months, "losing_twh": s.losing_mwh / 1e6, "loss_musd": -s.loss / 1e6, "loss_spring_autumn_musd": -s.spring_autumn_loss / 1e6,
                         "loss_after_price_effect_musd": (-s.loss_after_uplift / 1e6).where([k[0] in POOL for k in s.index]), "beyond_seen_gas_share": s.beyond / s.losing_mwh, "co2_mt_losing": s.co2 / 1e6})


pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
plants = summary(["area", "name", "year"])
if len(sys.argv) > 2:
    plants.round(3).reset_index().to_csv(sys.argv[2], index=False)
print("By area\n", summary(["area", "year"]).round(2).to_string())
print("\nBy plant\n", plants[["coal_twh", "coal_share_of_fuel", "fuel_cost_per_mwh", "lambda_per_mwh", "losing_months", "loss_musd"]].unstack().round(1).to_string())
print("\nEIA-923 and Form 1 fuel cost, $/MWh\n", k.dropna().assign(name=lambda d: [site.name.get(p) for p, _ in d.index]).round(1).to_string())
cc = f1[f1.plant_type.astype(str).str.contains("combined") & (f1.net_generation_mwh > 1e6)]
cc = cc[(cc.opex_fuel / cc.net_generation_mwh).between(5, 150)].groupby(["utility_name_ferc1", "report_year"])[["opex_fuel", "net_generation_mwh"]].sum()
print("\nThe same companies' combined-cycle gas plants, fuel $/MWh (Form 1)\n", (cc.opex_fuel / cc.net_generation_mwh).unstack().round(1).to_string())

b = epa[(epa.plant == 703) & epa.m.dt.year.isin([2023, 2024]) & epa.m.dt.month.isin([3, 4, 5, 9, 10, 11])]
top = b.groupby("unit").heat.quantile(0.98)
on = b[b.heat > 0.25 * b.unit.map(top)].groupby("t").unit.nunique().reindex(b.t.unique()).fillna(0)
print(f"\nBowen, spring and autumn 2023-24: units on together, share of hours {on.value_counts(normalize=True).round(2).to_dict()}")

c = receipts[(receipts.fuel_type_code_pudl.astype(str) == "coal") & (receipts.contract_type_code.astype(str) == "C") & receipts.contract_expiration_date.notna()].copy()
c["heat"] = c.fuel_received_units * c.fuel_mmbtu_per_unit
c["date"] = pd.to_datetime(c.report_date)
c["began"] = c.groupby(["plant_id_eia", "supplier_name", "contract_expiration_date"], observed=True).date.transform("min").dt.year
c = c[c.plant_id_eia.isin([703, 8042, 2727, 2712]) & (c.date.dt.year >= 2022) & c.fuel_cost_per_mmbtu.notna()]
c = c.assign(cost=c.heat * c.fuel_cost_per_mmbtu, name=c.plant_id_eia.map(site.name), year=c.date.dt.year).groupby(["name", "year", "began"])[["heat", "cost"]].sum()
c["share"] = c.heat / c.groupby(level=[0, 1]).heat.transform("sum")
c["price"] = c.cost / c.heat
print("\nContract coal by the year its contract (supplier and end date) first delivered: share and $/MMBtu\n", c[["share", "price"]].unstack().round(2).to_string())
