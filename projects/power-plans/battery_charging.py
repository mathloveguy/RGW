"""What do US grid batteries charge on, and what do they displace? Hourly data, October 2025 to September 2026.

Usage (DIR is any cache folder; the first run downloads about 0.5 GB):
    python battery_charging.py DIR battery_charging.csv

Inputs, all public, from https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/ :
    core_eia930__hourly_net_generation_by_energy_source.parquet   hourly output by source and balancing authority (BA)
    core_eia930__hourly_operations.parquet                        hourly demand and interchange
    core_eia860m__changelog_generators.parquet                    battery MW, and which BA each plant sits in
    core_eia923__monthly_energy_storage.parquet                   charging and discharge in plant records, for efficiency
    core_epacems__hourly_emissions.parquet                        measured stack CO2; only 2025-26 is read
Needs pandas, numpy, pyarrow, duckdb and requests. battery = discharge minus charging, MWh, throughout.
"""
import io
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

S3 = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/"
GEN, OPS, G860, E923 = ("core_eia930__hourly_net_generation_by_energy_source", "core_eia930__hourly_operations",
                        "core_eia860m__changelog_generators", "core_eia923__monthly_energy_storage")
START, END = "2025-01-01", "2026-10-01"          # CEMS ends in September 2026
W0, W1 = "2025-10-01 08:00", "2026-10-01 07:00"  # the reported 12 months, Pacific time
WEST = ("AVA AVRN AZPS BANC BPAT CHPD CISO DEAA DOPD EPE GCPD GRID GRIF GWA HGMA IID IPCO LDWP NEVP NWMT PACE PACW PGE "
        "PNM PSCO PSEI SCL SRP SWPW TEPC TIDC TPWR WACM WALC WAUW WWA").split()
# region whose load change drives the regression; (its BAs, BAs whose stacks may respond, hours from UTC)
REGION = {
    "California": (["CISO"], WEST, -8),
    "Texas": (["ERCO"], ["ERCO"], -6),
    "Desert Southwest": ("AZPS SRP TEPC PNM EPE WALC NEVP IID".split(), WEST, -7),
    "Midcontinent": (["MISO"], None, -6),
}
BA = {"CISO": "California", "ERCO": "Texas", "AZPS": "Desert Southwest", "SRP": "Desert Southwest",
      "PNM": "Desert Southwest", "TEPC": "Desert Southwest", "IID": "Desert Southwest", "MISO": "Midcontinent"}
# hours of surplus wind or solar found for 2025 in ../industrial-heat/marginal (README.md, ERCOT.md), used as a stand-in:
# Texas: price at or below $0 at all four hubs, then at the West hub. California: System curtailment, full hours then any.
SURPLUS = {"ERCO": (140, 681), "CISO": (1030, 2394)}
SEASON = {12: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3}


class Remote(io.RawIOBase):
    """Read byte ranges of a public file, so that only the needed columns are fetched."""

    def __init__(self, url):
        self.url, self.s, self.p = url, requests.Session(), 0
        self.n = int(self.s.head(url).headers["Content-Length"])

    seekable = readable = lambda self: True

    def tell(self):
        return self.p

    def seek(self, o, w=0):
        self.p = o if w == 0 else self.p + o if w == 1 else self.n + o
        return self.p

    def read(self, k=-1):
        k = self.n - self.p if k < 0 else k
        if not k:
            return b""
        r = self.s.get(self.url, headers={"Range": f"bytes={self.p}-{self.p + k - 1}"})
        r.raise_for_status()
        self.p += len(r.content)
        return r.content


def cems(cache):
    """Hourly stack CO2 (tonnes) by BA. Stamped at the end of the hour, as EIA-930 is; CEMS uses the start."""
    out = cache / "cems_co2_by_ba.parquet"
    if not out.exists():
        ba = duckdb.sql(f"""select plant_id_eia, arg_max(balancing_authority_code_eia, report_date) ba
            from '{cache / G860}.parquet' where balancing_authority_code_eia is not null group by 1""").df()
        ba = ba.set_index("plant_id_eia").ba
        url = S3 + "core_epacems__hourly_emissions.parquet"
        md = pq.ParquetFile(Remote(url)).metadata
        jy = [md.row_group(0).column(j).path_in_schema for j in range(md.num_columns)].index("year")
        groups = [i for i in range(md.num_row_groups) if md.row_group(i).column(jy).statistics.max >= 2025]

        def work(chunk):
            f, parts = pq.ParquetFile(Remote(url), metadata=md), []
            for i in chunk:
                d = f.read_row_group(i, columns=["plant_id_eia", "operating_datetime_utc", "co2_mass_tons"]).to_pandas()
                d["ba"] = d.plant_id_eia.map(ba)
                parts.append(d.groupby(["ba", "operating_datetime_utc"]).co2_mass_tons.sum().reset_index())
            return pd.concat(parts)
        with ThreadPoolExecutor(16) as ex:
            d = pd.concat(ex.map(work, [groups[k::16] for k in range(16)]))
        d.groupby(["ba", "operating_datetime_utc"]).co2_mass_tons.sum().reset_index().to_parquet(out)
    d = pd.read_parquet(out).pivot(index="operating_datetime_utc", columns="ba", values="co2_mass_tons") * 0.90718474
    d.index = d.index + pd.Timedelta(hours=1)
    return d.loc[START:END]


def eia(cache):
    q = lambda f, c: duckdb.sql(f"""select datetime_utc t, balancing_authority_code_eia ba, {c}
        from '{cache / f}.parquet' where datetime_utc >= '{START}' and datetime_utc < '{END}'""").df()
    g = q(GEN, "generation_energy_source s, net_generation_reported_mwh r, net_generation_adjusted_mwh a")
    o = q(OPS, "demand_reported_mwh r, demand_adjusted_mwh a")
    raw, adj = (g.pivot(index="t", columns=["ba", "s"], values=v) for v in "ra")
    dem = o.pivot(index="t", columns="ba", values="a")
    dem["CISO"] = o[o.ba == "CISO"].set_index("t").r
    # California's demand and output are stamped one hour late until 1 December 2025 (compare its solar with Arizona's)
    cut = pd.Timestamp("2025-12-02 08:00")
    late = lambda x: pd.concat([x[x.index <= cut].shift(-1, freq="h"), x[x.index > cut]]).reindex(x.index)
    dem["CISO"] = late(dem["CISO"])
    for df in (raw, adj):
        for c in [c for c in df.columns if c[0] == "CISO"]:
            df[c] = late(df[c])
    return raw, adj, dem


def batteries(raw):
    """Net battery output. California's sits in "other"; Texas (to 15 December 2025) and APS put charging in "unknown storage"."""
    b = {x: raw[x]["battery_storage"] for x in ("PNM", "TEPC", "IID", "MISO")}
    b["CISO"] = raw["CISO"]["other"]
    u = raw["ERCO"]["unknown_energy_storage"]
    b["ERCO"] = (raw["ERCO"]["battery_storage"] + u.fillna(0)).where(u.notna() | (u.index >= "2025-12-15 07:00"))
    b["AZPS"] = raw["AZPS"]["battery_storage"] + raw["AZPS"]["unknown_energy_storage"]
    b["SRP"] = raw["SRP"]["battery_storage"] + raw["SRP"]["solar_w_integrated_battery_storage"].fillna(0)
    return pd.DataFrame(b)


def residual(adj, dem, bat, bas):
    """Demand left for fossil plants, hydro and imports after wind, solar, nuclear and batteries."""
    tot = 0
    for b in bas:
        if b not in dem:
            continue
        x = dem[b]
        for s in adj[b].columns if b in adj.columns.get_level_values(0) else []:
            if s == "nuclear" or s.startswith("wind") or (s.startswith("solar") and not (b == "SRP" and "_w_" in s)):
                v = adj[b][s]
                x = x - v.where(v.abs() < 60000).fillna(0)
        if b == "CISO":                 # California's demand figure already contains charging
            x = x - bat[b].clip(lower=0)
        elif b in bat:
            x = x - bat[b].fillna(0)
        tot = tot + (x.fillna(0) if len(bas) > 1 else x)
    return tot


def fit(y, x, rest, lag, off, blocks=8, boot=0, seed=0):
    """Tonnes of stack CO2 per extra MWh of residual load, by season and time of day, from changes over `lag` hours."""
    d = pd.DataFrame({"y": y, "x": x, "z": rest}).asfreq("h")
    d = (d - d.shift(lag)).dropna()
    d = d[(d.x.abs() < d.x.std() * 6) & (d.y.abs() < d.y.std() * 6) & (d.z.abs() <= max(d.z.std() * 6, 1))]
    loc = d.index + pd.Timedelta(hours=off - 1)
    cell = np.array([SEASON[m] for m in loc.month]) * blocks + loc.hour // (24 // blocks)
    week = ((loc - loc[0]).days // 7).to_numpy()
    n = 4 * blocks
    P = np.stack([d.x * d.x, d.x * d.z, d.z * d.z, d.x * d.y, d.z * d.y, d.x, d.z, d.y, np.ones(len(d))], 1)
    S = np.zeros((week.max() + 1, n, 9))
    np.add.at(S, (week, cell), P)

    def solve(s):
        c = s[:, 8]
        xx, xz, zz = s[:, 0] - s[:, 5] ** 2 / c, s[:, 1] - s[:, 5] * s[:, 6] / c, s[:, 2] - s[:, 6] ** 2 / c
        xy, zy = s[:, 3] - s[:, 5] * s[:, 7] / c, s[:, 4] - s[:, 6] * s[:, 7] / c
        return np.where(zz > 0, (xy * zz - zy * xz) / np.where(zz > 0, xx * zz - xz ** 2, 1), xy / xx)
    rng = np.random.default_rng(seed)
    draws = [solve(S[rng.integers(0, len(S), len(S))].sum(0)) for _ in range(boot)]
    return solve(S.sum(0)), np.array(draws)


def at(mef, idx, off, blocks=8):
    loc = idx + pd.Timedelta(hours=off - 1)
    k = np.array([SEASON[m] for m in loc.month]) * blocks + loc.hour // (24 // blocks)
    return mef[..., k]


def direct(y, load, bat, rest, off, lag):
    """Check: let the stacks respond to charging and discharging separately from other load changes."""
    d = pd.DataFrame({"y": y, "n": load, "c": -bat.clip(upper=0), "s": bat.clip(lower=0), "z": rest}).asfreq("h")
    d = (d - d.shift(lag)).dropna()
    d = d[(d.abs() <= 6 * d.std().clip(lower=1)).all(axis=1)]
    loc = d.index + pd.Timedelta(hours=off - 1)
    cell = pd.Series(np.array([SEASON[m] for m in loc.month]) * 8 + loc.hour // 3, index=d.index)
    one = pd.get_dummies(cell).astype(float)
    A = pd.concat([d[["c", "s"]], one, one.mul(d.n, axis=0)] + ([one.mul(d.z, axis=0)] if d.z.any() else []), axis=1)
    return np.linalg.lstsq(A.to_numpy(), d.y.to_numpy(), rcond=None)[0][:2]


def plant_efficiency(cache):
    """Discharge over charging in EIA-923 plant records, October 2025 to the latest month."""
    d = duckdb.sql(f"""with m as (select plant_id_eia, arg_max(balancing_authority_code_eia, report_date) ba
        from '{cache / G860}.parquet' where balancing_authority_code_eia is not null group by 1)
        select ba, sum(gross_generation_mwh) o, sum(gross_generation_mwh - net_generation_mwh) i
        from '{cache / E923}.parquet' join m using (plant_id_eia)
        where prime_mover_code = 'BA' and report_date >= '2025-10-01' group by 1""").df().set_index("ba")
    return d.o / d.i


def main():
    cache = Path(sys.argv[1])
    for f in (GEN, OPS, G860, E923):
        if not (cache / f"{f}.parquet").exists():
            urllib.request.urlretrieve(f"{S3}{f}.parquet", cache / f"{f}.parquet")
    co2, (raw, adj, dem) = cems(cache), eia(cache)
    bat, eff = batteries(raw), plant_efficiency(cache)
    east = [b for b in co2 if b not in WEST + ["ERCO", "HECO"]]
    mw = duckdb.sql(f"""select balancing_authority_code_eia ba, sum(capacity_mw) mw from '{cache / G860}.parquet'
        where report_date <= '2026-10-01' and valid_until_date > '2026-10-01' and prime_mover_code = 'BA'
        and operational_status = 'existing' group by 1""").df().set_index("ba").mw
    print(f"battery MW: all {mw.sum():,.0f}; the BAs used {mw[list(BA)].sum() / mw.sum():.0%}")
    M, X = {}, {}
    for r, (own, stacks, off) in REGION.items():
        stacks = stacks or east
        y = co2[[b for b in stacks if b in co2]].sum(axis=1)
        x = residual(adj, dem, bat, own)
        rest = [b for b in stacks if b not in own]
        z = residual(adj, dem, bat, rest) if rest else 0 * x
        fleet = bat[[b for b in own if b in bat]].fillna(0).sum(axis=1)
        for name, lag in (("hour", 1), ("day", 24)):
            M[r, name] = fit(y, x, z, lag, off, boot=300)
            print(r, name, "t CO2/MWh by 3-hour block (rows: winter, spring, summer, autumn)")
            print(M[r, name][0].reshape(4, 8).round(2))
            if r != "Midcontinent":
                print("  check, t CO2 per MWh charged and discharged:", direct(y, x + fleet, fleet, z, off, lag).round(3))
            if r == "Texas":
                for fuel in ("gas", "coal"):
                    m, p = fit(adj["ERCO"][fuel], x, z, lag, off)[0], bat.ERCO.loc[W0:W1].dropna()
                    print(f"  MWh of {fuel} per MWh charged, discharged:", *(round((at(m, p.index, off) * v).sum() / v.sum(), 2)
                                                                          for v in (-p.clip(upper=0), p.clip(lower=0))))
        X[r] = x
    rows = []
    for b, r in BA.items():
        off, own = REGION[r][2], REGION[r][0]
        p = bat[b].loc[W0:W1].dropna()
        ch, ds = -p.clip(upper=0), p.clip(lower=0)
        loc = p.index + pd.Timedelta(hours=off - 1)
        hr, night = loc.hour, (loc.hour >= 21) | (loc.hour < 6)
        sun = adj[b]["solar_wo_integrated_battery_storage"].reindex(p.index)
        sunny = (sun > 0.5 * sun.groupby(loc.date).transform("max")).to_numpy()
        e = eff[b]
        row = {"ba": b, "region": r, "battery_mw_sep2026": mw[b], "hours_with_data": len(p), "charge_gwh": ch.sum() / 1e3,
               "discharge_gwh": ds.sum() / 1e3, "efficiency_hourly_data": ds.sum() / ch.sum(), "efficiency_plant_records": e,
               "charge_share_solar_hours": ch[sunny].sum() / ch.sum(), "charge_share_9pm_6am": ch[night].sum() / ch.sum(),
               "discharge_share_4pm_10pm": ds[(hr >= 16) & (hr < 22)].sum() / ds.sum()}
        for name in ("day", "hour"):
            m, boot = M[r, name]
            c, s = (at(m, p.index, off) @ v.to_numpy() / v.sum() * 1e3 for v in (ch, ds))
            C, D = (at(boot, p.index, off) @ v.to_numpy() / v.sum() * 1e3 for v in (ch, ds))
            lo, hi = np.percentile(D - C / e, [2.5, 97.5])
            row |= {f"kg_per_mwh_charged_{name}": c, f"kg_per_mwh_discharged_{name}": s, f"net_cut_{name}": s - c / e,
                    f"net_cut_{name}_low": lo, f"net_cut_{name}_high": hi, f"breakeven_surplus_share_{name}": 1 - s * e / c,
                    f"net_cut_{name}_hourly_efficiency": s - c * ch.sum() / ds.sum(),
                    f"kg_per_mwh_charged_9pm_6am_{name}": at(m, p.index[night], off) @ ch[night].to_numpy() / ch[night].sum() * 1e3,
                    f"kg_per_mwh_charged_solar_hours_{name}": at(m, p.index[sunny], off) @ ch[sunny].to_numpy() / ch[sunny].sum() * 1e3}
            if b in SURPLUS:
                used = dem[b] if b == "CISO" else adj[b].clip(lower=0).sum(axis=1)
                mix = (co2[b] / used).reindex(p.index).fillna(0) * 1e3      # average mix: own stacks over demand or output
                row["net_cut_average_mix"] = (mix * ds).sum() / ds.sum() - (mix * ch).sum() / ch.sum() / e
                row["charge_share_if_heaviest_hours_were_surplus"] = ch.nlargest(SURPLUS[b][1]).sum() / ch.sum()
                rank = (X[r].reindex(p.index) + p).rank()       # load left before batteries act
                for h, tag in zip(SURPLUS[b], ("few", "many")):
                    free = (rank <= h).to_numpy()
                    row[f"charge_share_{tag}_surplus_hours"] = ch[free].sum() / ch.sum()
                    row[f"net_cut_{name}_{tag}_surplus_hours"] = s - at(m, p.index[~free], off) @ ch[~free].to_numpy() / ch.sum() / e * 1e3
        rows.append(row)
    t = pd.DataFrame(rows)
    pd.set_option("display.width", 250, "display.max_rows", 100)
    print(t.set_index("ba").T.to_string())
    num = t.columns[2:]
    t[num] = t[num].astype(float).map(lambda v: float(f"{v:.4g}") if v == v else v)
    t.to_csv(sys.argv[2], index=False)


if __name__ == "__main__":
    main()
