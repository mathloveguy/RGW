"""Japan (JEPX) industrial heat-pump & thermal-storage dispatch audit for P5.

Extends the P5 multi-grid framework to six Japanese electricity market areas
spanning solar-curtailment-heavy surplus islands (Kyushu, Shikoku), wind+solar
northern areas (Tohoku, Hokkaido), a nuclear-heavy central area (Kansai), and
Japan's largest LNG/coal import sink (Tokyo), with native JPY accounting
(ex-10% consumption tax; zero cross-currency pooling).

Primary public datasets (cached outside the repo under --jp):
  1. JEPX Day-Ahead Spot Market 30-min summary CSVs (jepx.jp/_download.php,
     cp932): FY2024 (spot_summary_2024.csv, 17,520 slots) and FY2025
     (spot_summary_2025.csv, 17,520 slots), stitching CY2025 (17,520 slots).
     JEPX has a hard floor of 0.01 JPY/kWh (10 JPY/MWh) and no negative prices.
  2. Direct official Japanese TSO 30-min area supply-demand & curtailment CSVs
     (cp932, MW average, JST):
       - Kyushu Electric T&D (kyuden.co.jp, area 09; interval-end -> -30 min!)
       - Kansai T&D (kansai-td.co.jp, area 06; interval-start)
       - Shikoku Electric T&D (yonden.co.jp, area 08; interval-start)
       - Hokkaido Electric Network (hepco.co.jp, area 01 quarterly zips; used
         to cross-check demand against japanesepower.org)
  3. Secondary UTF-8 mirror (japanesepower.org) for areas whose TSO portals
     block automated CLI requests (Tokyo; plus Tohoku and Hokkaido 30-min fuel
     breakdown & curtailment), cross-checked against METI/OCCTO annual totals
     and direct official Kyushu/Hokkaido files.
  4. Open-Meteo ERA5 2024-2026 hourly 2 m air temperatures (UTC -> fixed JST
     UTC+9; Japan has no DST) for Fukuoka, Takamatsu, Osaka, Sendai, Sapporo,
     and Tokyo -> Lorenz-Carnot COP(T_air) at 75 C and 90 C delivery.
  5. Published FY2025 Japanese high-voltage (HV) & extra-high-voltage (EHV)
     industrial tariffs (converted /1.10 to ex-10% consumption tax):
       - Kyushu Electric HV Industrial A (eff. Apr 1, 2025; basic 2,142.78
         JPY/kW-mo incl. tax, PF=100% discount 0.85x; summer 16.50 / other
         15.61 JPY/kWh incl. tax) & Kyuden T&D HV/EHV wheeling (eff. Apr 1, 2024)
       - TEPCO EP HV Basic Plan (eff. Apr 1, 2025; basic 3,030.00 JPY/kW-mo
         incl. tax; energy 16.56 JPY/kWh incl. tax) & TEPCO PG HV wheeling
       - FY2025 Renewable Energy Levy (再エネ賦課金): 3.98 JPY/kWh incl. tax
         (3.6182 JPY/kWh ex-tax)
       - 12-month contract-demand ratchet (実量制 / annual-peak 協議制, r=1.00)
         vs monthly NCP (r=0.00) vs revenue-neutral top200_nl scarcity adder
         and curtailment-aligned levy/wheeling waiver.

Strict audit checks enforced on every solve:
  - Exact JST slot counts (17,520 half-hours / 8,760 hours), zero NaNs/dupes,
    west-to-east solar-noon ordering, and lag-0 curtailment correlation check.
  - Exact heat-service equality (< 1e-6), cyclic TES closure (< 1e-6),
    zero simultaneous charge/discharge (max(min(c, d)) < 1e-6), and
    weak-duality optimality certification (storage.certify, gap < 1e-6).
  - Independent direct tariff re-billing assertion (< JPY 1.0/yr).
  - Explicit HiGHS MILP check on Kyushu FY2025 floor hours and synthetic
    0 JPY/MWh tie test.

Run from the repository root:
    python3 projects/industrial-heat/marginal/jp_dispatch.py --jp /tmp/rgw_heat/jp [--fetch]
"""
import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timedelta
from math import fsum
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import certify, check  # noqa: E402

# Financial & illustrative Japan CAPEX parameters (native JPY, ex-tax; NO FX pooling!)
# Roughly comparable scale to P5 USD 350 / 550 / 1,120 per kW_th HP + USD 50/kWh_th TES.
CRF_7_15 = 0.07 * (1.07 ** 15) / (1.07 ** 15 - 1.0)    # 0.109795
CRF_10_15 = 0.10 * (1.10 ** 15) / (1.10 ** 15 - 1.0)   # 0.131474
HP_CAPS_JPY = (("low", 52_500.0), ("mid", 82_500.0), ("high", 168_000.0))  # JPY/kW_th
TES_JPY_KWH = 7_500.0                                                       # JPY/kWh_th

# CRIEPI direct combustion / sent-out CO2 emission factors (kg-CO2 / MWh_el)
EF_COAL = 864.0
EF_LNG_CCGT = 376.0
EF_LNG_SENS = 420.0   # fleet-mix sensitivity blending LNG steam (476) + CCGT (376)
EF_OIL = 695.0
EF_OTHER_TH = 550.0   # mixed industrial/waste/blast-furnace gas proxy

# MOEJ FY2024 actual (FY2025 reporting) utility-wide adjusted EF (kg-CO2/MWh) for reference
MOEJ_REF_EF = {
    "Kyushu": 449.0, "Shikoku": 448.0, "Kansai": 396.0,
    "Tohoku": 400.0, "Hokkaido": 518.0, "Tokyo": 421.0,
}

# City gas 13A boiler baseline (native JPY, ex-tax; ANRE LHV/HHV = 0.911 -> eta_HHV = 0.8199)
GAS_HHV_MJ_M3 = 45.0
ANRE_LHV_HHV = 0.911
ETA_LHV = 0.90
ETA_HHV = ETA_LHV * ANRE_LHV_HHV                # 0.8199
GAS_KWH_HHV_M3 = GAS_HHV_MJ_M3 / 3.6            # 12.500 kWh_HHV/m3
GAS_JPY_M3_BASE = 115.0                         # large industrial ex-tax benchmark
GAS_MWH_TH_BASE = (GAS_JPY_M3_BASE / GAS_KWH_HHV_M3 * 1000.0) / ETA_HHV  # 11,220.88 JPY/MWh_th
# MOEJ default city gas: 2.23 kg-CO2/m3 at 44.8 MJ/m3 HHV -> 49.7768 kg/GJ_HHV
GAS_EF_MWH_TH_MOEJ = (2.23 / 0.0448) * 3.6 / ETA_HHV                     # 218.56 kg-CO2/MWh_th
# Tokyo Gas FY2023/24 reported basic EF: 2.09 kg-CO2/m3 at 45.0 MJ/m3 HHV
GAS_EF_MWH_TH_TG = (2.09 / 0.0450) * 3.6 / ETA_HHV                       # 203.93 kg-CO2/MWh_th

# Tax & published FY2025 Japanese tariff rates (converted /1.10 -> ex-10% consumption tax)
TAX = 1.10
PF_100_MULT = 0.85   # 85% baseline: 1% discount per 1% PF above 85% -> 100% PF = 0.85x
RE_LEVY_FY25 = 3.98 / TAX * 1000.0              # 3,618.18 JPY/MWh ex-tax (May 2025-Apr 2026)
RE_LEVY_FY24 = 3.49 / TAX * 1000.0              # 3,172.73 JPY/MWh ex-tax (May 2024-Apr 2025)

# Published HV & EHV rates (converted from JPY/kW-mo incl. tax -> JPY/MW-mo ex-tax)
KYUDEN_HV_BASIC_85 = 2142.78 / TAX * 1000.0     # Kyushu Electric HV Industrial A (eff. Apr 2025)
KYUDEN_HV_SUM_E = 16.50 / TAX * 1000.0          # Jul-Sep (15,000 JPY/MWh ex-tax)
KYUDEN_HV_OTH_E = 15.61 / TAX * 1000.0          # Oct-Jun (14,191 JPY/MWh ex-tax)
KYUDEN_HV_MKT_REF = 8.22 / TAX * 1000.0         # Apr 2025 ref market price (7,473 JPY/MWh ex-tax)
KYUDEN_TD_HV_BASIC_85 = 553.28 / TAX * 1000.0   # Kyuden T&D HV wheeling (eff. Apr 2024)
KYUDEN_TD_HV_VOL = 2.61 / TAX * 1000.0          # 2,372.73 JPY/MWh ex-tax
KYUDEN_TD_EHV_BASIC_85 = 482.05 / TAX * 1000.0  # Kyuden T&D EHV wheeling (eff. Apr 2024)
KYUDEN_TD_EHV_VOL = 1.27 / TAX * 1000.0         # 1,154.55 JPY/MWh ex-tax

TEPCO_HV_BASIC_85 = 3030.00 / TAX * 1000.0      # TEPCO EP HV Basic Plan (eff. Apr 2025)
TEPCO_HV_E = 16.56 / TAX * 1000.0               # 15,054.55 JPY/MWh ex-tax
TEPCO_PG_HV_BASIC_85 = 653.87 / TAX * 1000.0    # TEPCO PG HV wheeling (FY2025, pre-Nov 2026)
TEPCO_PG_HV_VOL = 1.84 / TAX * 1000.0           # 1,672.73 JPY/MWh ex-tax

# Static Japanese TOU benchmark (ex-tax JPY/MWh, illustrative legacy 季時別電力 shape)
TOU_NIGHT_E = 11_000.0     # 22:00-08:00 JST
TOU_DAY_OTH_E = 17_500.0   # 08:00-22:00 JST (Oct-Jun)
TOU_DAY_SUM_E = 19_000.0   # 08:00-22:00 JST (Jul-Sep, excl. peak)
TOU_PEAK_SUM_E = 20_500.0  # 13:00-16:00 JST (Jul-Sep)

AREAS = ("Kyushu", "Shikoku", "Tohoku", "Hokkaido", "Kansai", "Tokyo")
JEPX_COLS = {
    "Hokkaido": 6, "Tohoku": 7, "Tokyo": 8, "Kansai": 11, "Shikoku": 13, "Kyushu": 14,
}
ERA5_LOCS = {
    "Kyushu": ("era5_fukuoka_2024_2026.json", 33.5902, 130.4017),
    "Shikoku": ("era5_takamatsu_2024_2026.json", 34.3401, 134.0434),
    "Kansai": ("era5_osaka_2024_2026.json", 34.6937, 135.5023),
    "Tohoku": ("era5_sendai_2024_2026.json", 38.2682, 140.8694),
    "Hokkaido": ("era5_sapporo_2024_2026.json", 43.0618, 141.3545),
    "Tokyo": ("era5_tokyo_2024_2026.json", 35.6762, 139.6503),
}
PRICE_BINS = (
    ("<=0.01", -1e9, 10.01),
    ("0.01-5", 10.01, 5000.0),
    ("5-10", 5000.0, 10000.0),
    ("10-15", 10000.0, 15000.0),
    ("15-25", 15000.0, 25000.0),
    (">25", 25000.0, 1e9),
)
CAP_SCALES = (10.0, 100.0, 1000.0)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_inputs(jp_dir):
    import requests
    jp_dir = Path(jp_dir)
    raw = jp_dir / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers["User-Agent"] = "RGW-research/1.0"

    for yr in (2024, 2025):
        p = jp_dir / f"spot_summary_{yr}.csv"
        if not p.exists():
            print(f"Downloading JEPX spot_summary_{yr}.csv ...", flush=True)
            r = s.post(
                "https://www.jepx.jp/_download.php",
                headers={"Referer": "https://www.jepx.jp/electricpower/market-data/spot/"},
                data={"dir": "spot_summary", "file": f"spot_summary_{yr}.csv"},
                timeout=60,
            )
            r.raise_for_status()
            p.write_bytes(r.content)

    months = [f"{y}{m:02d}" for y in (2024, 2025, 2026) for m in range(1, 13) if "202404" <= f"{y}{m:02d}" <= "202603"]
    for area, tmpl in [
        ("kyushu", "https://www.kyuden.co.jp/td_area_jukyu/csv/eria_jukyu_{ym}_09.csv"),
        ("kansai", "https://www.kansai-td.co.jp/interchange/denkiyoho/area-performance/eria_jukyu_{ym}_06.csv"),
        ("shikoku", "https://www.yonden.co.jp/nw/supply_demand/csv/eria_jukyu_{ym}_08.csv"),
    ]:
        adir = raw / area
        adir.mkdir(exist_ok=True)
        for ym in months:
            p = adir / f"eria_jukyu_{ym}.csv"
            if not p.exists():
                r = s.get(tmpl.format(ym=ym), timeout=30)
                r.raise_for_status()
                p.write_bytes(r.content)

    hdir = raw / "hokkaido"
    hdir.mkdir(exist_ok=True)
    for q in ["202404-06", "202407-09", "202410-12", "202501-03", "202504-06", "202507-09", "202510-12", "202601-03"]:
        p = hdir / f"{q}_hokkaido_jukyu.zip"
        if not p.exists():
            r = s.get(f"https://denkiyoho.hepco.co.jp/area/data/zip/{q}_hokkaido_jukyu.zip", timeout=30)
            r.raise_for_status()
            p.write_bytes(r.content)

    jp_mirror = raw / "japanesepower"
    jp_mirror.mkdir(exist_ok=True)
    for fn in ["TokyoHalfHourlyData.csv", "TohokuHalfHourlyData.csv", "HokkaidoHalfHourlyData.csv", "KyushuHalfHourlyData.csv"]:
        p = jp_mirror / fn
        if not p.exists():
            print(f"Downloading {fn} ...", flush=True)
            r = s.get(f"https://japanesepower.org/{fn}", timeout=60)
            r.raise_for_status()
            p.write_bytes(r.content)

    for area, (fn, lat, lon) in ERA5_LOCS.items():
        p = jp_dir / fn
        if not p.exists():
            print(f"Downloading {fn} ({area}) ...", flush=True)
            r = s.get(
                "https://archive-api.open-meteo.com/v1/archive",
                params={
                    "latitude": lat, "longitude": lon,
                    "start_date": "2024-03-31", "end_date": "2026-04-02",
                    "hourly": "temperature_2m", "timezone": "UTC",
                },
                timeout=60,
            )
            r.raise_for_status()
            p.write_bytes(r.content)


def _parse_jp_dt(dstr, tstr):
    dstr = dstr.strip()
    if "/" in dstr:
        y, m, d = map(int, dstr.split("/"))
    else:
        y, m, d = int(dstr[:4]), int(dstr[4:6]), int(dstr[6:8])
    hh, mm = map(int, tstr.strip().split(":")[:2])
    return datetime(y, m, d) + timedelta(hours=hh, minutes=mm)


def _fval(d, col):
    v = d.get(col, "").strip()
    if v in ("", "-", "－", "—"):
        return 0.0
    return float(v.replace(",", ""))


def load_jepx_all(jp_dir):
    """Load FY2024 + FY2025 JEPX 30-min spot prices in JPY/MWh keyed by interval-start JST."""
    data = {}
    hashes = {}
    for yr in (2024, 2025):
        p = Path(jp_dir) / f"spot_summary_{yr}.csv"
        hashes[p.name] = (p.stat().st_size, sha256_file(p)[:12])
        with open(p, encoding="cp932", newline="") as f:
            rd = csv.reader(f)
            next(rd)
            n = 0
            for r in rd:
                y, m, d = map(int, r[0].split("/"))
                slot = int(r[1])
                assert 1 <= slot <= 48
                dt = datetime(y, m, d) + timedelta(minutes=(slot - 1) * 30)
                assert dt not in data, f"Duplicate JEPX slot {dt}"
                row = {"SYS": float(r[5]) * 1000.0}
                for a, ci in JEPX_COLS.items():
                    row[a] = float(r[ci]) * 1000.0
                data[dt] = row
                n += 1
            assert n == 17520, f"Expected 17520 slots in {p.name}, got {n}"
    return data, hashes


def load_direct_tso(adir, interval_end=False, flip_interc=False):
    """Load cp932 METI/OCCTO eria_jukyu CSVs -> dict[dt_start_jst] -> standardized MW fields."""
    out = {}
    hdr = None
    files = sorted(Path(adir).glob("eria_jukyu_*.csv"))
    assert len(files) == 24, f"Expected 24 monthly CSVs in {adir}, got {len(files)}"
    dir_h = hashlib.sha256()
    total_bytes = 0
    for p in files:
        b = p.read_bytes()
        total_bytes += len(b)
        dir_h.update(b)
        rd = csv.reader(io.StringIO(b.decode("cp932"), newline=""))
        next(rd)
        hdr = [h.strip() for h in next(rd)]
        c_lng = [c for c in hdr if "LNG" in c or "ＬＮＧ" in c][0]
        c_coal = [c for c in hdr if "石炭" in c][0]
        c_oil = [c for c in hdr if "石油" in c][0]
        c_oth_th = [c for c in hdr if "その他" in c and "火力" in c][0]
        for r in rd:
            if not r or not r[0].strip():
                continue
            dt = _parse_jp_dt(r[0], r[1])
            if interval_end:
                dt -= timedelta(minutes=30)
            d = dict(zip(hdr, r))
            assert dt not in out, f"Duplicate TSO slot {dt} in {p}"
            ic = _fval(d, "連系線")
            out[dt] = dict(
                dem=_fval(d, "エリア需要"),
                nuc=_fval(d, "原子力"),
                lng=_fval(d, c_lng),
                coal=_fval(d, c_coal),
                oil=_fval(d, c_oil),
                oth_th=_fval(d, c_oth_th),
                hyd=_fval(d, "水力"),
                geo=_fval(d, "地熱"),
                bio=_fval(d, "バイオマス"),
                sol=_fval(d, "太陽光発電実績"),
                sol_curt=_fval(d, "太陽光出力制御量"),
                wind=_fval(d, "風力発電実績"),
                wind_curt=_fval(d, "風力出力制御量"),
                psh=_fval(d, "揚水"),
                bat=_fval(d, "蓄電池"),
                interc=-ic if flip_interc else ic,
                oth=_fval(d, "その他"),
            )
    return out, (total_bytes, dir_h.hexdigest()[:12])


def load_jp_mirror(path):
    """Load japanesepower.org UTF-8 mirror CSV -> dict[dt_start_jst] -> standardized MW fields."""
    p = Path(path)
    out = {}
    with open(p, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = datetime.strptime(r["Datetime"], "%Y-%m-%d %H:%M:%S")
            if datetime(2024, 4, 1) <= dt < datetime(2026, 4, 1):
                fv = lambda c: float(r[c]) if r[c].strip() not in ("", "NaN", "nan") else 0.0
                out[dt] = dict(
                    dem=fv("Area Demand (MW)"),
                    nuc=fv("Nuclear"),
                    lng=fv("Thermal (LNG)"),
                    coal=fv("Thermal (Coal)"),
                    oil=fv("Thermal (Oil)"),
                    oth_th=fv("Thermal (Other)"),
                    hyd=fv("Hydroelectric"),
                    geo=fv("Geothermal"),
                    bio=fv("Biomass"),
                    sol=fv("Solar PV Output"),
                    sol_curt=fv("Solar PV Curtailment"),
                    wind=fv("Wind Power Output"),
                    wind_curt=fv("Wind Power Curtailment"),
                    psh=fv("Pumped Storage"),
                    bat=fv("Battery Storage"),
                    interc=fv("Interconnected Lines"),
                    oth=fv("Others"),
                )
    return out, (p.stat().st_size, sha256_file(p)[:12])


def load_hokkaido_official_demand(hdir):
    """Load official hepco.co.jp zip jisseki demand (MW) for cross-checking."""
    out = {}
    h = hashlib.sha256()
    tot_b = 0
    for zp in sorted(Path(hdir).glob("*_hokkaido_jukyu.zip")):
        b = zp.read_bytes()
        tot_b += len(b)
        h.update(b)
        with zipfile.ZipFile(io.BytesIO(b)) as zf:
            for nm in sorted(zf.namelist()):
                if "jisseki" in nm and nm.endswith(".csv"):
                    rd = csv.reader(io.StringIO(zf.read(nm).decode("cp932"), newline=""))
                    found = False
                    for row in rd:
                        if row and "日付" in row[0]:
                            found = True
                            break
                    if not found:
                        continue
                    for row in rd:
                        if not row or not row[0].strip():
                            continue
                        dt = _parse_jp_dt(row[0], row[2])
                        out[dt] = float(row[4]) * 2.0 / 1000.0  # kWh / 0.5h -> MW
    return out, (tot_b, h.hexdigest()[:12])


def load_era5_cop_jst(path, start_jst, n_hours=8760, sink_c=95.0):
    """Hourly JST air-source COP = 0.5 * Carnot(sink_c, T_air - 5 K) for (sink_c - 5) delivery."""
    d = json.loads(Path(path).read_text())["hourly"]
    # JST = UTC + 9 -> 00:00 JST = previous day 15:00 UTC
    t0_utc = (start_jst - timedelta(hours=9)).strftime("%Y-%m-%dT%H:%M")
    i0 = d["time"].index(t0_utc)
    tc = np.array(d["temperature_2m"][i0:i0 + n_hours], float)
    assert len(tc) == n_hours and not np.isnan(tc).any(), f"Incomplete ERA5 in {path}"
    cop = 0.5 * (sink_c + 273.15) / ((sink_c + 273.15) - (tc - 5.0 + 273.15))
    return tc, cop


def build_window(tso_dict, jepx_dict, area, start_jst, n_slots=17520):
    """Extract contiguous 30-min and hourly aligned arrays for a 365-day window."""
    keys30 = [start_jst + timedelta(minutes=30 * i) for i in range(n_slots)]
    fields = ("dem", "nuc", "lng", "coal", "oil", "oth_th", "hyd", "geo", "bio",
              "sol", "sol_curt", "wind", "wind_curt", "psh", "bat", "interc", "oth")
    a30 = {k: np.empty(n_slots) for k in fields}
    a30["price"] = np.empty(n_slots)
    for i, dt in enumerate(keys30):
        r = tso_dict[dt]
        for k in fields:
            a30[k][i] = r[k]
        a30["price"][i] = jepx_dict[dt][area]
    # Check domestic balance: sum of all supply+interc+storage+others == demand
    tot_sup = (a30["nuc"] + a30["lng"] + a30["coal"] + a30["oil"] + a30["oth_th"]
               + a30["hyd"] + a30["geo"] + a30["bio"] + a30["sol"] + a30["wind"]
               + a30["psh"] + a30["bat"] + a30["interc"] + a30["oth"])
    max_bal_err = float(np.max(np.abs(tot_sup - a30["dem"])))
    a30["curt"] = np.maximum(a30["sol_curt"], 0.0) + np.maximum(a30["wind_curt"], 0.0)
    a30["nl_vre"] = a30["dem"] - a30["sol"] - a30["wind"]
    a30["nl_flex"] = a30["dem"] - a30["sol"] - a30["wind"] - a30["nuc"] - a30["geo"] - a30["bio"]
    a30["fossil"] = a30["lng"] + a30["coal"] + a30["oil"] + a30["oth_th"]
    a30["co2_kg_h"] = (a30["lng"] * EF_LNG_CCGT + a30["coal"] * EF_COAL
                       + a30["oil"] * EF_OIL + a30["oth_th"] * EF_OTHER_TH)
    a30["co2_sens_kg_h"] = (a30["lng"] * EF_LNG_SENS + a30["coal"] * EF_COAL
                            + a30["oil"] * EF_OIL + a30["oth_th"] * EF_OTHER_TH)
    pos_gen = (a30["nuc"] + a30["lng"] + a30["coal"] + a30["oil"] + a30["oth_th"]
               + a30["hyd"] + a30["geo"] + a30["bio"] + np.maximum(a30["sol"], 0.0)
               + np.maximum(a30["wind"], 0.0) + np.maximum(a30["psh"], 0.0)
               + np.maximum(a30["bat"], 0.0) + np.maximum(a30["oth"], 0.0))
    a30["pos_gen"] = pos_gen
    a30["avgci"] = np.where(pos_gen > 0, a30["co2_kg_h"] / pos_gen, 0.0)
    a30["dts"] = keys30
    a30["month"] = np.array([dt.month - 1 for dt in keys30], dtype=int)  # 0=Jan..11=Dec
    a30["hour"] = np.array([dt.hour for dt in keys30], dtype=int)
    a30["bal_err"] = max_bal_err

    # Aggregate pairs of 30-min intervals -> hourly (8,760 h)
    ah = {}
    for k, v in a30.items():
        if isinstance(v, np.ndarray) and v.dtype.kind == "f":
            ah[k] = v.reshape(-1, 2).mean(axis=1)
    ah["avgci"] = np.where(ah["pos_gen"] > 0, ah["co2_kg_h"] / ah["pos_gen"], 0.0)
    ah["dts"] = keys30[::2]
    ah["month"] = a30["month"][::2]
    ah["hour"] = a30["hour"][::2]
    # Exact hourly floor indicator (fraction of 30-min slots <= 0.01 JPY/kWh)
    ah["floor_exact"] = a30["price"].reshape(-1, 2).max(axis=1) <= 10.01
    ah["bal_err"] = max_bal_err
    return a30, ah


def fit_empirical_mefs(arr, co2_key="co2_kg_h"):
    """OLS-with-intercept first-difference MEFs stratified by JEPX price bin.

    Uses exact identity: nl_flex = fossil + hyd + psh + bat + interc + oth.
    Returns dict of hourly/30-min arrays plus bin summary table.
    """
    p = arr["price"]
    co2 = arr[co2_key]
    fos = arr["fossil"]
    nl = arr["nl_flex"]
    comps = ("coal", "lng", "oil", "oth_th", "hyd", "psh", "bat", "interc", "oth")

    dco2 = np.diff(co2)
    dfos = np.diff(fos)
    dnl = np.diff(nl)
    p_t = p[1:]
    dcomp = {k: np.diff(arr[k]) for k in comps}

    n = len(p)
    mef_fos = np.empty(n)
    mef_nl = np.empty(n)
    bin_rows = []
    # Global fallback slopes
    g_fos = float(np.polyfit(dfos, dco2, 1)[0]) if np.std(dfos) > 1e-6 else EF_LNG_CCGT
    g_nl = float(np.polyfit(dnl, dco2, 1)[0]) if np.std(dnl) > 1e-6 else EF_LNG_CCGT

    def assign(mask_diff, mask_lvl, name):
        cnt = int(mask_diff.sum())
        if cnt >= 25 and np.std(dnl[mask_diff]) > 1.0:
            s_nl = float(np.polyfit(dnl[mask_diff], dco2[mask_diff], 1)[0])
            dc = {k: float(np.polyfit(dnl[mask_diff], dcomp[k][mask_diff], 1)[0]) for k in comps}
        else:
            s_nl = g_nl
            dc = {k: np.nan for k in comps}
        if cnt >= 25 and np.std(dfos[mask_diff]) > 1.0:
            s_fos = float(np.polyfit(dfos[mask_diff], dco2[mask_diff], 1)[0])
        else:
            s_fos = g_fos
        mef_nl[mask_lvl] = max(0.0, s_nl)
        mef_fos[mask_lvl] = max(0.0, s_fos)
        bin_rows.append(dict(
            bin=name, n_lvl=int(mask_lvl.sum()), n_diff=cnt,
            d_fos=s_fos, d_nl=s_nl, dc=dc,
            mean_curt=float(arr["curt"][mask_lvl].mean()),
            curt_share=float((arr["curt"][mask_lvl] > 0).mean()),
        ))

    for name, lo, hi in PRICE_BINS:
        if name == "<=0.01":
            m_d = p_t <= hi
            m_l = p <= hi
        else:
            m_d = (p_t > lo) & (p_t <= hi)
            m_l = (p > lo) & (p <= hi)
        assign(m_d, m_l, name)

    # Curtailment-aware scaling curves (exact interval-by-interval absorption!)
    curt = arr["curt"]
    out = dict(
        avgci=arr["avgci"].copy(),
        foss=mef_fos,
        curt_nl=mef_nl,
        bins=bin_rows,
    )
    # 1) Actual reported curtailment (> 0 MW) weighted by fleet absorption f = min(1, curt / F)
    for F in CAP_SCALES:
        f_abs = np.minimum(1.0, curt / F)
        out[f"curt{int(F)}"] = (1.0 - f_abs) * mef_nl
    # 2) Price-floor gated (p <= 0.01 JPY/kWh) curtailment sensitivity
    is_floor = p <= 10.01
    for F in CAP_SCALES:
        f_abs = np.where(is_floor, np.minimum(1.0, curt / F), 0.0)
        out[f"curtP0_{int(F)}"] = (1.0 - f_abs) * mef_nl
    # 3) Upper-bound sensitivity: 100% zero-CO2 on any interval with curt > 0 (1 MW marginal)
    out["curt_0mw"] = np.where(curt > 0.0, 0.0, mef_nl)
    return out


def direct_tariff_bill_jp(e, price_e, month_idx, dem_rate=0.0, ratchet=1.0, dt=1.0):
    """Independent direct re-billing in JPY/yr directly from electric import array e (MW)."""
    energy = float(dt * fsum(e * price_e))
    demand = 0.0
    if dem_rate > 0.0:
        p_mo = np.array([float(e[month_idx == m].max()) for m in range(12)])
        b_mo = np.maximum(p_mo, ratchet * float(p_mo.max()))
        demand = float(dem_rate * b_mo.sum())
    return energy + demand, energy, demand


def solve_dispatch_jp(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999,
                      month_idx=None, dem_rate=0.0, ratchet=1.0, gas_price=None,
                      gas_eff=ETA_LHV, dt=1.0, forbid_low_dis=True):
    """Weak-duality-certified HiGHS LP for cyclic HP+TES (all-electric or hybrid gas boiler).

    Native JPY units: price_e in JPY/MWh, dem_rate in JPY/MW-mo, gas_price in JPY/MWh_fuel.
    """
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    D = np.ones(T, float)
    has_gas = gas_price is not None

    if tes_cap <= 0.0:
        if has_gas:
            # Choose cheaper fuel per interval
            hp_cost_th = price_e / cop_arr
            gas_cost_th = gas_price / gas_eff
            use_hp = hp_cost_th <= gas_cost_th
            e = np.where(use_hp, np.minimum(cap_e, D / cop_arr), 0.0)
            g = np.maximum(0.0, (D - cop_arr * e) / gas_eff)
        else:
            e = D / cop_arr
            assert np.all(e <= cap_e + 1e-9), f"Infeasible no-store cap {cap_e} < {e.max()}"
            g = np.zeros(T)
        bill_e, en_b, dm_b = direct_tariff_bill_jp(e, price_e, month_idx, dem_rate, ratchet, dt)
        gas_b = float(dt * fsum(g * (gas_price or 0.0)))
        return dict(
            e=e, g=g, c=np.zeros(T), d=np.zeros(T), s=np.zeros(T),
            bill=bill_e + gas_b, energy_bill=en_b, demand_bill=dm_b, gas_bill=gas_b,
            gap=0.0, max_sim=0.0,
        )

    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    rho = retention ** dt
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))

    has_dem = dem_rate > 0.0
    n_base = 5 * T  # e, g, c, d, s
    n_dem = 25 if has_dem else 0  # P_0..11, P_ann, B_0..11
    nvar = n_base + n_dem

    c_obj = np.zeros(nvar)
    c_obj[:T] = dt * np.asarray(price_e, float)
    c_obj[T:2 * T] = dt * (float(gas_price) if has_gas else 0.0)
    tie = 1e-4 * dt  # 1e-4 JPY/MWh tie-break (< 1.0 JPY/yr total)
    c_obj[2 * T:3 * T] = tie
    if has_dem:
        c_obj[n_base + 13:n_base + 25] = dem_rate
    # Scale objective to kJPY (1e-3) for clean HiGHS numerical conditioning
    c_scaled = c_obj * 1e-3

    idx = np.arange(T)
    eq_rows = np.concatenate([
        idx, idx, idx, idx,
        T + idx, T + idx, T + idx, T + idx,
    ])
    eq_cols = np.concatenate([
        idx, T + idx, 2 * T + idx, 3 * T + idx,
        4 * T + idx, 4 * T + ((idx - 1) % T), 2 * T + idx, 3 * T + idx,
    ])
    eq_vals = np.concatenate([
        cop_arr, np.full(T, gas_eff), np.full(T, -1.0), np.ones(T),
        np.ones(T), np.full(T, -rho), np.full(T, -dt * eta_c), np.full(T, dt / eta_d),
    ])
    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(2 * T, nvar)).tocsr()
    b_eq = np.r_[D, np.zeros(T)]

    ub_rows, ub_cols, ub_vals, b_ub_list = [], [], [], []
    rc = 0
    if has_dem:
        ub_rows += [rc + idx, rc + idx]
        ub_cols += [idx, n_base + month_idx]
        ub_vals += [np.ones(T), np.full(T, -1.0)]
        b_ub_list.append(np.zeros(T))
        rc += T
        m12 = np.arange(12)
        ub_rows += [rc + m12, rc + m12]
        ub_cols += [n_base + m12, np.full(12, n_base + 12)]
        ub_vals += [np.ones(12), np.full(12, -1.0)]
        b_ub_list.append(np.zeros(12))
        rc += 12
        ub_rows += [rc + m12, rc + m12]
        ub_cols += [n_base + m12, n_base + 13 + m12]
        ub_vals += [np.ones(12), np.full(12, -1.0)]
        b_ub_list.append(np.zeros(12))
        rc += 12
        if ratchet > 0.0:
            ub_rows += [rc + m12, rc + m12]
            ub_cols += [np.full(12, n_base + 12), n_base + 13 + m12]
            ub_vals += [np.full(12, ratchet), np.full(12, -1.0)]
            b_ub_list.append(np.zeros(12))
            rc += 12

    if rc > 0:
        A_ub = coo_matrix((np.concatenate(ub_vals), (np.concatenate(ub_rows), np.concatenate(ub_cols))),
                          shape=(rc, nvar)).tocsr()
        b_ub = np.concatenate(b_ub_list)
    else:
        A_ub, b_ub = None, None

    dis_ub = np.ones(T, float)
    if forbid_low_dis:
        # Block discharge on exact <= 0 price hours (no-op for JEPX >= 10 JPY/MWh, active in 0-JPY check)
        dis_ub = np.where(np.asarray(price_e) <= 0.0, 0.0, 1.0)
    g_ub = np.full(T, D.max() / gas_eff) if has_gas else np.zeros(T)
    lb = np.zeros(nvar)
    ub = np.r_[np.full(T, cap_e), g_ub, np.full(T, chg_cap), dis_ub, np.full(T, tes_cap)]
    if has_dem:
        ub = np.r_[ub, np.full(25, cap_e)]

    last_err = None
    res = None
    cert = None
    for method, opts in (
        ("highs", {}),
        ("highs-ds", {}),
        ("highs", {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}),
    ):
        r_try = linprog(c_scaled, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                        bounds=np.c_[lb, ub], method=method, options=opts)
        if not r_try.success:
            last_err = r_try.message
            continue
        z = None if A_ub is None else r_try.ineqlin.marginals * 1e3
        c_try = certify(c_obj, A_eq, b_eq, lb, ub, r_try.x, r_try.eqlin.marginals * 1e3, A_ub, b_ub, z)
        res, cert = r_try, c_try
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    assert res is not None, f"LP failed across all HiGHS modes: {last_err}"
    check(cert, abs(cert["primal"]))

    x = res.x
    e, g, c, d, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T], x[4 * T:5 * T]
    max_sim = float(np.max(np.minimum(c, d)))
    assert float(np.max(np.abs(cop_arr * e + gas_eff * g + d - c - D))) < 1e-6, "Heat balance violated"
    assert float(np.max(np.abs(s - rho * np.roll(s, 1) - dt * eta_c * c + dt * d / eta_d))) < 1e-6, "TES closure violated"
    assert max_sim < 1e-6, f"Simultaneous charge/discharge detected: {max_sim}"

    # Direct independent tariff re-billing verification (< JPY 1.0/yr)
    bill_e, en_b, dm_b = direct_tariff_bill_jp(e, price_e, month_idx, dem_rate, ratchet, dt)
    gas_b = float(dt * fsum(g * (gas_price or 0.0)))
    opt_no_tie = cert["primal"] - float(tie * np.sum(c))
    rebill_err = abs((bill_e + gas_b) - opt_no_tie)
    assert rebill_err < 1.0, f"Tariff re-billing mismatch: {rebill_err:.4f} JPY"

    return dict(
        e=e, g=g, c=c, d=d, s=s,
        bill=bill_e + gas_b, energy_bill=en_b, demand_bill=dm_b, gas_bill=gas_b,
        gap=cert["gap"], max_sim=max_sim, rebill_err=rebill_err,
    )


def solve_milp_floor_check(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999):
    """HiGHS MILP exclusivity verification on floor/zero-price hours."""
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    D = np.ones(T, float)
    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))
    idx = np.arange(T)

    # Binary exclusivity on all hours with price <= 10.01 JPY/MWh
    slots = np.flatnonzero(price_e <= 10.01)
    k = len(slots)
    nvar = 4 * T + k
    c_obj = np.zeros(nvar)
    c_obj[:T] = price_e
    c_obj[T:2 * T] = 1e-5
    kj = np.arange(k)
    rows = np.concatenate([
        idx, idx, idx,
        T + idx, T + idx, T + idx, T + idx,
        2 * T + kj, 2 * T + kj,
        2 * T + k + kj, 2 * T + k + kj,
    ])
    cols = np.concatenate([
        idx, T + idx, 2 * T + idx,
        3 * T + idx, 3 * T + ((idx - 1) % T), T + idx, 2 * T + idx,
        T + slots, 4 * T + kj,
        2 * T + slots, 4 * T + kj,
    ])
    vals = np.concatenate([
        cop_arr, np.full(T, -1.0), np.ones(T),
        np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
        np.ones(k), np.full(k, -chg_cap),
        np.ones(k), np.ones(k),
    ])
    A = coo_matrix((vals, (rows, cols)), shape=(2 * T + 2 * k, nvar)).tocsc()
    lb_c = np.concatenate([D, np.zeros(T), np.full(2 * k, -np.inf)])
    ub_c = np.concatenate([D, np.zeros(T), np.zeros(k), np.ones(k)])
    ub_v = np.r_[np.full(T, cap_e), np.full(T, chg_cap), np.ones(T), np.full(T, tes_cap), np.ones(k)]
    integ = np.zeros(nvar)
    integ[4 * T:] = 1
    res = milp(c=c_obj, integrality=integ, bounds=Bounds(np.zeros(nvar), ub_v),
               constraints=LinearConstraint(A, lb_c, ub_c), options={"mip_rel_gap": 1e-6})
    assert res.success, f"MILP failed: {res.message}"
    x = res.x
    e, c, d = x[:T], x[T:2 * T], x[2 * T:3 * T]
    max_sim = float(np.max(np.minimum(c, d)))
    assert max_sim < 1e-6
    return dict(bill=float(fsum(e * price_e)), max_sim=max_sim, n_bins=k,
                floor_dis=float(d[slots].sum()) if k else 0.0)


def make_static_tou(dts, summer_peak=TOU_PEAK_SUM_E):
    """Build legacy Japanese static TOU energy price array (ex-tax JPY/MWh, excl. RE levy)."""
    p = np.empty(len(dts))
    for i, dt in enumerate(dts):
        if dt.hour >= 22 or dt.hour < 8:
            p[i] = TOU_NIGHT_E
        elif dt.month in (7, 8, 9):
            p[i] = summer_peak if 13 <= dt.hour < 16 else TOU_DAY_SUM_E
        else:
            p[i] = TOU_DAY_OTH_E
    return p


def make_std_retail(area, arr, re_levy):
    """Monthly-averaged standard retail energy rate (flat intraday, zero hourly price signal)."""
    p = np.empty(len(arr["price"]))
    mo = arr["month"]
    for m in range(12):
        mask = mo == m
        if area == "Tokyo":
            p[mask] = TEPCO_HV_E + re_levy
        else:
            mkt_adj = float(arr["price"][mask].mean()) - KYUDEN_HV_MKT_REF
            base = KYUDEN_HV_SUM_E if (m + 1) in (7, 8, 9) else KYUDEN_HV_OTH_E
            p[mask] = base + mkt_adj + re_levy
    return p


def make_top200_adder(nl_vre, e_ref, target_rev_jpy, dt=1.0, k_hours=200):
    """Revenue-neutral scarcity adder (JPY/MWh) over top k_hours of VRE residual load."""
    n_slots = int(round(k_hours / dt))
    top_idx = np.argsort(nl_vre)[-n_slots:]
    denom = float(dt * fsum(e_ref[top_idx]))
    assert denom > 0.0
    adder = np.zeros(len(nl_vre))
    adder[top_idx] = target_rev_jpy / denom
    return adder, float(target_rev_jpy / denom)


def score_co2(sol1, sol0, mefs, gas_ef_mwh_th=0.0, dt=1.0):
    """Return dict metric -> (pct_change, delta_t_co2, abs1_t, abs0_t)."""
    out = {}
    for k, rate in mefs.items():
        if k == "bins":
            continue
        r0 = float(dt * fsum(sol0["e"] * rate + sol0["g"] * ETA_LHV * gas_ef_mwh_th))
        r1 = float(dt * fsum(sol1["e"] * rate + sol1["g"] * ETA_LHV * gas_ef_mwh_th))
        out[k] = ((r1 - r0) / r0 * 100.0 if r0 > 0 else 0.0, (r1 - r0) / 1000.0, r1 / 1000.0, r0 / 1000.0)
    return out


def payback_range(save_jpy, delta_kw_th, tes_kwh_th):
    if save_jpy <= 1.0:
        return (float("inf"), float("inf"))
    lo = (delta_kw_th * HP_CAPS_JPY[0][1] + tes_kwh_th * TES_JPY_KWH) / save_jpy
    hi = (delta_kw_th * HP_CAPS_JPY[2][1] + tes_kwh_th * TES_JPY_KWH) / save_jpy
    return lo, hi


def abate_mid(save_jpy, delta_kw_th, tes_kwh_th, delta_t_co2):
    if delta_t_co2 >= -1e-6:
        return float("inf")
    capex = delta_kw_th * HP_CAPS_JPY[1][1] + tes_kwh_th * TES_JPY_KWH
    return (capex * CRF_7_15 - save_jpy) / (-delta_t_co2)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--jp", default="/tmp/rgw_heat/jp", help="Cache directory for JEPX, TSO, and ERA5 inputs")
    ap.add_argument("--fetch", action="store_true", help="Download public JEPX, TSO, and ERA5 inputs")
    args = ap.parse_args()
    jp_dir = Path(args.jp)
    if args.fetch:
        fetch_inputs(jp_dir)

    print("=== 1. DATA PROVENANCE, SHA-256 & CROSS-CHECKS ===", flush=True)
    jepx, j_hashes = load_jepx_all(jp_dir)
    for fn, (sz, h) in j_hashes.items():
        print(f"  JEPX {fn}: {sz:,} B sha256={h}")

    raw = jp_dir / "raw"
    tso_data = {}
    tso_src = {}
    tso_data["Kyushu"], ky_h = load_direct_tso(raw / "kyushu", interval_end=True, flip_interc=True)
    tso_src["Kyushu"] = f"kyuden.co.jp direct cp932 (interval-end -30m, interc flipped +import), {ky_h[0]:,} B sha256={ky_h[1]}"
    tso_data["Kansai"], ka_h = load_direct_tso(raw / "kansai", interval_end=False)
    tso_src["Kansai"] = f"kansai-td.co.jp direct cp932, {ka_h[0]:,} B sha256={ka_h[1]}"
    tso_data["Shikoku"], sh_h = load_direct_tso(raw / "shikoku", interval_end=False)
    tso_src["Shikoku"] = f"yonden.co.jp direct cp932, {sh_h[0]:,} B sha256={sh_h[1]}"
    for a in ("Tohoku", "Hokkaido", "Tokyo"):
        tso_data[a], ah = load_jp_mirror(raw / "japanesepower" / f"{a}HalfHourlyData.csv")
        tso_src[a] = f"japanesepower.org UTF-8 mirror, {ah[0]:,} B sha256={ah[1]}"
    for a in AREAS:
        print(f"  TSO {a:8s}: {tso_src[a]}")

    # Independent cross-checks
    ky_jp, ky_jp_h = load_jp_mirror(raw / "japanesepower" / "KyushuHalfHourlyData.csv")
    common = sorted(set(tso_data["Kyushu"]) & set(ky_jp))
    d_dem = max(abs(tso_data["Kyushu"][k]["dem"] - ky_jp[k]["dem"]) for k in common)
    sc_diffs = [(k, tso_data["Kyushu"][k]["sol_curt"] - ky_jp[k]["sol_curt"]) for k in common
                if abs(tso_data["Kyushu"][k]["sol_curt"] - ky_jp[k]["sol_curt"]) > 1.0]
    gt_m = [x for x in sc_diffs if x[1] > 0]
    lt_m = [x for x in sc_diffs if x[1] < 0]
    max_gt = max(gt_m, key=lambda x: x[1]) if gt_m else (None, 0.0)
    max_lt = min(lt_m, key=lambda x: x[1]) if lt_m else (None, 0.0)
    print(f"  Cross-check Kyushu direct vs jp_org ({len(common)} slots, sha256={ky_jp_h[1]}): "
          f"max_abs_dem={d_dem:.1f} MW, >1 MW diffs={len(sc_diffs)} "
          f"(raw>mirror: {len(gt_m)}, max +{max_gt[1]:.0f} MW @ {max_gt[0]}; "
          f"mirror>raw: {len(lt_m)}, max {max_lt[1]:.0f} MW @ {max_lt[0]})")

    hk_off, hk_oh = load_hokkaido_official_demand(raw / "hokkaido")
    ks_fy25 = [datetime(2025, 4, 1) + timedelta(minutes=30 * i) for i in range(17520)]
    hk_corr = float(np.corrcoef([hk_off[k] for k in ks_fy25], [tso_data["Hokkaido"][k]["dem"] for k in ks_fy25])[0, 1])
    hk_diffs = [abs(hk_off[k] - tso_data["Hokkaido"][k]["dem"]) for k in ks_fy25]
    print(f"  Cross-check Hokkaido hepco.co.jp zips (sha256={hk_oh[1]}) vs jp_org FY25: "
          f"r={hk_corr:.6f}, med_abs={np.median(hk_diffs):.1f} MW, p95={np.percentile(hk_diffs, 95):.1f} MW")

    for a in AREAS:
        fn = ERA5_LOCS[a][0]
        p = jp_dir / fn
        print(f"  ERA5 {a:8s} ({fn}): {p.stat().st_size:,} B sha256={sha256_file(p)[:12]}")

    print(f"\n  Gas boiler baseline: {GAS_JPY_M3_BASE:.0f} JPY/m3 ex-tax (45 MJ HHV, ANRE LHV/HHV={ANRE_LHV_HHV}) "
          f"-> eta_HHV={ETA_HHV:.4f} (eta_LHV=0.90) -> {GAS_MWH_TH_BASE:,.1f} JPY/MWh_th "
          f"({GAS_MWH_TH_BASE * 8760:,.0f} JPY/yr for 8,760 MWh_th)")
    print(f"  Gas EF (MOEJ 2.23 kg/m3 @44.8 MJ): {GAS_EF_MWH_TH_MOEJ:.2f} kg/MWh_th ({GAS_EF_MWH_TH_MOEJ * 8.76:,.1f} t/yr) "
          f"| Tokyo Gas 2.09 @45.0 MJ: {GAS_EF_MWH_TH_TG:.2f} kg/MWh_th")
    print(f"  FY25 RE levy: 3.98 incl = {RE_LEVY_FY25:.2f} JPY/MWh ex-tax | "
          f"Kyuden HV basic (PF=100%): {KYUDEN_HV_BASIC_85 * PF_100_MULT:,.0f} JPY/MW-mo | "
          f"TEPCO HV basic (PF=100%): {TEPCO_HV_BASIC_85 * PF_100_MULT:,.0f} JPY/MW-mo")

    # Build FY2025, CY2025, FY2024 windows
    WINDOWS = {
        "FY2025": (datetime(2025, 4, 1), RE_LEVY_FY25),
        "CY2025": (datetime(2025, 1, 1), RE_LEVY_FY25),  # Apr-Dec FY25 + Jan-Mar FY24 blended note in report
        "FY2024": (datetime(2024, 4, 1), RE_LEVY_FY24),
    }

    print("\n=== 2. FY2025 MARKET SUMMARY, CURTAILMENT, LAG-0 CHECK & EMPIRICAL MEFs ===", flush=True)
    fy25_30, fy25_h, mefs_h, mefs_30, cop90_h, cop75_h, tc_h = {}, {}, {}, {}, {}, {}, {}
    for a in AREAS:
        a30, ah = build_window(tso_data[a], jepx, a, datetime(2025, 4, 1))
        fy25_30[a], fy25_h[a] = a30, ah
        mefs_h[a] = fit_empirical_mefs(ah)
        mefs_30[a] = fit_empirical_mefs(a30)
        tc, c90 = load_era5_cop_jst(jp_dir / ERA5_LOCS[a][0], datetime(2025, 4, 1), 8760, sink_c=95.0)
        _, c75 = load_era5_cop_jst(jp_dir / ERA5_LOCS[a][0], datetime(2025, 4, 1), 8760, sink_c=80.0)
        tc_h[a], cop90_h[a], cop75_h[a] = tc, c90, c75

        fl30 = (a30["price"] <= 10.01).astype(float)
        hod = np.array([dt.hour + dt.minute / 60.0 for dt in a30["dts"]])
        sol_cent = float(np.sum(np.maximum(a30["sol"], 0.0) * hod) / np.sum(np.maximum(a30["sol"], 0.0)))
        lag_c = {lg: round(float(np.corrcoef(np.roll(a30["curt"], lg), fl30)[0, 1]), 4)
                 for lg in (-1, 0, 1)} if a30["curt"].sum() > 0 else {}
        sc_twh = a30["sol_curt"].sum() * 0.5 / 1e6
        wc_twh = a30["wind_curt"].sum() * 0.5 / 1e6
        tot_curt = sc_twh + wc_twh
        c_pos = a30["curt"][a30["curt"] > 0]
        fl_c = a30["curt"][a30["price"] <= 10.01]
        avgci_w = float(a30["co2_kg_h"].sum() / a30["pos_gen"].sum())
        avgci_dem = float(a30["co2_kg_h"].sum() / a30["dem"].sum())
        print(f"  {a:8s}: P_mean={a30['price'].mean()/1000:5.2f} JPY/kWh | <=0.01: {int(fl30.sum()):4d}/17520 "
              f"({100*fl30.mean():4.2f}%) | bal_err={a30['bal_err']:.1f} MW | sol_cent={sol_cent:.2f} JST | lag={lag_c}")
        print(f"            dem={a30['dem'].sum()*0.5/1e6:6.2f} nuc={a30['nuc'].sum()*0.5/1e6:5.2f} "
              f"lng={a30['lng'].sum()*0.5/1e6:6.2f} coal={a30['coal'].sum()*0.5/1e6:5.2f} "
              f"sol={a30['sol'].sum()*0.5/1e6:5.2f} wind={a30['wind'].sum()*0.5/1e6:4.2f} TWh | "
              f"curt={tot_curt:.3f} (sol={sc_twh:.3f}, wind={wc_twh:.3f}) TWh")
        if len(c_pos):
            print(f"            curt>0 slots={len(c_pos):4d} med={np.median(c_pos):6.0f} MW mean={np.mean(c_pos):6.0f} MW | "
                  f"at <=0.01: frac>0={(fl_c>0).mean():.3f} med={np.median(fl_c):6.0f} MW")
        print(f"            AvgCI_gen={avgci_w:5.1f} (AvgCI_dem={avgci_dem:5.1f}, MOEJ_FY24={MOEJ_REF_EF[a]:5.1f}) | "
              f"T={tc.mean():4.1f} C ({tc.min():5.1f}..{tc.max():4.1f}) COP90={c90.mean():.3f} (min {c90.min():.3f}) "
              f"COP75={c75.mean():.3f}")
        for br in mefs_h[a]["bins"]:
            dc = br["dc"]
            print(f"            bin {br['bin']:6s} (n={br['n_lvl']:4d}): dF={br['d_fos']:6.1f} dNL={br['d_nl']:6.1f} "
                  f"| coal={dc['coal']:+.2f} lng={dc['lng']:+.2f} hyd={dc['hyd']:+.2f} psh={dc['psh']:+.2f} int={dc['interc']:+.2f} | cSh={br['curt_share']:.2f}")

    # PSH-recharge-adjusted sensitivity & Kyushu dE x MEF bin decomposition
    print("\n--- 2b. Kyushu FY25 dE x MEF decomposition & PSH-recharge-credit sensitivity ---")
    ah_ky = fy25_h["Kyushu"]
    s0_ky = solve_dispatch_jp(ah_ky["price"], 2.5, 0.8, tes_cap=0.0, month_idx=ah_ky["month"])
    s1_ky = solve_dispatch_jp(ah_ky["price"], 2.5, 0.8, tes_cap=8.0, month_idx=ah_ky["month"])
    de_ky = s1_ky["e"] - s0_ky["e"]
    m_ky = mefs_h["Kyushu"]
    # Build PSH-recharge-credit MEF: assume marginal PSH discharge is recharged at eta_psh=0.70 by coal-shoulder (392.6) vs solar (0)
    psh_slope_arr = np.zeros(8760)
    for br in m_ky["bins"]:
        mk = (ah_ky["price"] <= 10.01) if br["bin"] == "<=0.01" else (
            (ah_ky["price"] > float(dict((n, lo) for n, lo, hi in PRICE_BINS)[br["bin"]])) &
            (ah_ky["price"] <= float(dict((n, hi) for n, lo, hi in PRICE_BINS)[br["bin"]]))
        )
        psh_slope_arr[mk] = 0.0 if np.isnan(br["dc"]["psh"]) else max(0.0, br["dc"]["psh"])
    # PSH-coal-recharge sensitivities (eta_psh=0.70, using 5-10 JPY/kWh bin dNL)
    ef_5_10 = [br["d_nl"] for br in m_ky["bins"] if br["bin"] == "5-10"][0]
    mef_psh_sym = m_ky["curt10"] + psh_slope_arr * (ef_5_10 / 0.70)
    mef_psh_nocurt = m_ky["curt10"].copy()
    mef_psh_nocurt[ah_ky["price"] > 10.01] += psh_slope_arr[ah_ky["price"] > 10.01] * (ef_5_10 / 0.70)
    mef_psh_pk = m_ky["curt10"].copy()
    is_peak_psh = ah_ky["price"] > 10000.0
    mef_psh_pk[is_peak_psh] += psh_slope_arr[is_peak_psh] * (ef_5_10 / 0.70)
    pct_fn = lambda arr: 100.0 * (fsum(s1_ky["e"] * arr) - fsum(s0_ky["e"] * arr)) / fsum(s0_ky["e"] * arr)
    for nm, lo, hi in PRICE_BINS:
        mk = (ah_ky["price"] <= hi) if nm == "<=0.01" else ((ah_ky["price"] > lo) & (ah_ky["price"] <= hi))
        print(f"  {nm:6s}: dE={de_ky[mk].sum():+7.1f} MWh | c={s1_ky['c'][mk].sum():6.1f} d={s1_ky['d'][mk].sum():6.1f} | "
              f"dPSH*dE={(de_ky[mk]*psh_slope_arr[mk]).sum():+6.1f} | "
              f"dCO2_NL={(de_ky[mk]*m_ky['curt_nl'][mk]).sum()/1000:+6.1f} t | dCO2_C10={(de_ky[mk]*m_ky['curt10'][mk]).sum()/1000:+6.1f} t")
    print(f"  Kyushu PSH-coal-recharge sensitivities (eta_psh=0.70, {ef_5_10:.1f}/0.70={ef_5_10/0.70:.1f} kg/MWh): "
          f"sym_all={pct_fn(mef_psh_sym):+.2f}% | sym_excl_floor={pct_fn(mef_psh_nocurt):+.2f}% | "
          f"peak_only_asym={pct_fn(mef_psh_pk):+.2f}% (vs unadjusted C10 = {score_co2(s1_ky, s0_ky, m_ky)['curt10'][0]:+.2f}%)")
    # Also check Kyushu curtailment-day-only vs non-curtailment-day contribution!
    curt_days = {ah_ky["dts"][i].date() for i in range(8760) if ah_ky["curt"][i] > 0}
    is_cday = np.array([dt.date() in curt_days for dt in ah_ky["dts"]])
    dc10 = de_ky * m_ky["curt10"] / 1000.0
    print(f"  Kyushu split: curtailment days (n={len(curt_days)} d) dCO2_C10={dc10[is_cday].sum():+.1f} t | "
          f"non-curtailment days (n={365-len(curt_days)} d) dCO2_C10={dc10[~is_cday].sum():+.1f} t")

    # Break-even COP table summary
    print("\n=== 3. THERMODYNAMIC BREAK-EVEN COP_be (vs MOEJ 218.56 kg-CO2/MWh_th) ===")
    for a in AREAS:
        avgci_w = float(fy25_h[a]["co2_kg_h"].sum() / fy25_h[a]["pos_gen"].sum())
        d_fos_w = float(mefs_h[a]["foss"].mean())
        d_nl_w = float(mefs_h[a]["curt_nl"].mean())
        d_c1k_w = float(mefs_h[a]["curt1000"].mean())
        print(f"  {a:8s}: COP90={cop90_h[a].mean():.3f} | AvgCI={avgci_w:5.1f} (COP_be={avgci_w/GAS_EF_MWH_TH_MOEJ:.2f}) | "
              f"Foss={d_fos_w:5.1f} (COP_be={d_fos_w/GAS_EF_MWH_TH_MOEJ:.2f}) | "
              f"dNL={d_nl_w:5.1f} (COP_be={d_nl_w/GAS_EF_MWH_TH_MOEJ:.2f}) | "
              f"Curt1000={d_c1k_w:5.1f} (COP_be={d_c1k_w/GAS_EF_MWH_TH_MOEJ:.2f})")

    # 4. Wholesale JEPX energy-only + fleet scaling (10/100/1000 MW) + oversizing + 12 MWh + 30-min
    print("\n=== 4. FY2025 WHOLESALE JEPX ENERGY-ONLY (0.8 MW / 8 MWh, 95% RTE, Const COP=2.5) ===", flush=True)
    for a in AREAS:
        ah = fy25_h[a]
        s0 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=0.0, month_idx=ah["month"])
        s1 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=8.0, month_idx=ah["month"])
        sc = score_co2(s1, s0, mefs_h[a])
        de_pct = (s1["e"].sum() - s0["e"].sum()) / s0["e"].sum() * 100.0
        sv = s0["bill"] - s1["bill"]
        print(f"  {a:8s}: bill={s1['bill']:10,.0f} saved={sv:10,.0f} ({100*sv/s0['bill']:4.1f}%) dE={de_pct:+5.2f}% | "
              f"AvgCI={sc['avgci'][0]:+5.2f}% Foss={sc['foss'][0]:+5.2f}% NL={sc['curt_nl'][0]:+6.2f}% | "
              f"C10={sc['curt10'][0]:+6.2f}% C100={sc['curt100'][0]:+6.2f}% C1000={sc['curt1000'][0]:+6.2f}% "
              f"CP0_10={sc['curtP0_10'][0]:+6.2f}% C0MW={sc['curt_0mw'][0]:+6.2f}% gap={s1['gap']:.1e} sim={s1['max_sim']:.1e}")

    print("\n--- 4b. Oversizing (1.6 MW/8 MWh), Plant E (0.8 & 1.6 MW/12 MWh 96.04%), 30-min, CY2025, FY2024 ---")
    for a in ("Kyushu", "Shikoku", "Tohoku", "Tokyo"):
        ah = fy25_h[a]
        s0 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=0.0, month_idx=ah["month"])
        for lbl, cap, tes, rte in [("1.6/8/95%", 1.6, 8.0, 0.95), ("0.8/12/96%", 0.8, 12.0, 0.9604), ("1.6/12/96%", 1.6, 12.0, 0.9604)]:
            s1 = solve_dispatch_jp(ah["price"], 2.5, cap, tes_cap=tes, eta_rt=rte, month_idx=ah["month"])
            sc = score_co2(s1, s0, mefs_h[a])
            sv = s0["bill"] - s1["bill"]
            print(f"  {a:8s} {lbl:10s}: saved={sv:10,.0f} | C10={sc['curt10'][0]:+6.2f}% C100={sc['curt100'][0]:+6.2f}% "
                  f"C1000={sc['curt1000'][0]:+6.2f}% C0MW={sc['curt_0mw'][0]:+6.2f}%")

    # 30-min resolution check (Kyushu, Tokyo)
    for a in ("Kyushu", "Tokyo"):
        a30 = fy25_30[a]
        s0 = solve_dispatch_jp(a30["price"], 2.5, 0.8, tes_cap=0.0, month_idx=a30["month"], dt=0.5)
        s1 = solve_dispatch_jp(a30["price"], 2.5, 0.8, tes_cap=8.0, month_idx=a30["month"], dt=0.5)
        sc = score_co2(s1, s0, mefs_30[a], dt=0.5)
        print(f"  30-min {a:8s}: saved={s0['bill']-s1['bill']:10,.0f} | AvgCI={sc['avgci'][0]:+5.2f}% "
              f"Foss={sc['foss'][0]:+5.2f}% C10={sc['curt10'][0]:+6.2f}% C1000={sc['curt1000'][0]:+6.2f}% rebill_err={s1['rebill_err']:.3f}")

    # CY2025 & FY2024 replication
    for wname, t0 in (("CY2025", datetime(2025, 1, 1)), ("FY2024", datetime(2024, 4, 1))):
        for a in ("Kyushu", "Shikoku", "Tohoku", "Hokkaido", "Kansai", "Tokyo"):
            a30, ah = build_window(tso_data[a], jepx, a, t0)
            mh = fit_empirical_mefs(ah)
            s0 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=0.0, month_idx=ah["month"])
            s1 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=8.0, month_idx=ah["month"])
            sc = score_co2(s1, s0, mh)
            fl_pct = 100.0 * (a30["price"] <= 10.01).mean()
            print(f"  {wname} {a:8s}: P={a30['price'].mean()/1000:5.2f} <=0.01={fl_pct:4.2f}% "
                  f"curt={a30['curt'].sum()*0.5/1e6:.3f} TWh | saved={s0['bill']-s1['bill']:10,.0f} | "
                  f"C10={sc['curt10'][0]:+6.2f}% C100={sc['curt100'][0]:+6.2f}% C1000={sc['curt1000'][0]:+6.2f}% Foss={sc['foss'][0]:+5.2f}%")

    # MEF +/- 1h clock-shift & LNG 420 sensitivity on Kyushu & Tohoku
    print("\n--- 4c. MEF +-1 h clock-shift & CRIEPI LNG=420 sensitivity (FY2025 jepx_only) ---")
    for a in ("Kyushu", "Tohoku", "Tokyo"):
        ah = fy25_h[a]
        s0 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=0.0, month_idx=ah["month"])
        s1 = solve_dispatch_jp(ah["price"], 2.5, 0.8, tes_cap=8.0, month_idx=ah["month"])
        for sh in (-1, 0, 1):
            rm = {k: np.roll(v, sh) for k, v in mefs_h[a].items() if k != "bins"}
            sc = score_co2(s1, s0, rm)
            print(f"  {a:8s} shift={sh:+d}h: C10={sc['curt10'][0]:+6.2f}% C100={sc['curt100'][0]:+6.2f}% "
                  f"C1000={sc['curt1000'][0]:+6.2f}% Foss={sc['foss'][0]:+5.2f}%")
        m_sens = fit_empirical_mefs(ah, co2_key="co2_sens_kg_h")
        sc_s = score_co2(s1, s0, m_sens)
        print(f"  {a:8s} LNG=420 : C10={sc_s['curt10'][0]:+6.2f}% C100={sc_s['curt100'][0]:+6.2f}% "
              f"C1000={sc_s['curt1000'][0]:+6.2f}% Foss={sc_s['foss'][0]:+5.2f}%")

    # HiGHS MILP floor-hour & exact 0 JPY/MWh tie check on Kyushu
    print("\n--- 4d. HiGHS MILP exclusivity & exact 0 JPY/MWh tie check (Kyushu FY2025) ---")
    ah_ky = fy25_h["Kyushu"]
    lp_ky = solve_dispatch_jp(ah_ky["price"], 2.5, 0.8, tes_cap=8.0, month_idx=ah_ky["month"])
    milp_ky = solve_milp_floor_check(ah_ky["price"], 2.5, 0.8, tes_cap=8.0)
    print(f"  Kyushu JEPX >=0.01: LP={lp_ky['bill']:,.2f} JPY vs MILP={milp_ky['bill']:,.2f} JPY "
          f"(diff={lp_ky['bill']-milp_ky['bill']:+.2f}, bins={milp_ky['n_bins']}, lp_sim={lp_ky['max_sim']:.1e}, milp_sim={milp_ky['max_sim']:.1e})")
    p_zero = np.where(ah_ky["price"] <= 10.01, 0.0, ah_ky["price"])
    lp_z = solve_dispatch_jp(p_zero, 2.5, 0.8, tes_cap=8.0, month_idx=ah_ky["month"], forbid_low_dis=True)
    milp_z = solve_milp_floor_check(p_zero, 2.5, 0.8, tes_cap=8.0)
    print(f"  Kyushu 0-JPY test : LP={lp_z['bill']:,.2f} JPY vs MILP={milp_z['bill']:,.2f} JPY "
          f"(diff={lp_z['bill']-milp_z['bill']:+.2f}, lp_sim={lp_z['max_sim']:.1e}, milp_sim={milp_z['max_sim']:.1e})")

    # 5. Tariff design matrix: Kyushu (export/solar surplus) & Tokyo (import sink) + Tohoku
    print("\n=== 5. FY2025 JAPANESE HV/EHV TARIFF MATRIX & 12-MO RATCHET AUDIT (JPY, ex-tax, PF=100%) ===", flush=True)

    def build_tariffs(area, ah, cop_arr):
        p = ah["price"]
        mo = ah["month"]
        nl = ah["nl_vre"]
        is_tok = (area == "Tokyo")
        ret_basic = (TEPCO_HV_BASIC_85 if is_tok else KYUDEN_HV_BASIC_85) * PF_100_MULT
        td_basic = (TEPCO_PG_HV_BASIC_85 if is_tok else KYUDEN_TD_HV_BASIC_85) * PF_100_MULT
        td_vol = TEPCO_PG_HV_VOL if is_tok else KYUDEN_TD_HV_VOL
        e0_ref = 1.0 / cop_arr
        p_floor = p <= 10.01

        # Revenue-neutral top200_nl scarcity adders matching no-store reference bills
        ret_dem_rev = 12.0 * ret_basic * float(e0_ref.max())
        td_dem_rev = 12.0 * td_basic * float(e0_ref.max())
        add_ret_200, rate_ret_200 = make_top200_adder(nl, e0_ref, ret_dem_rev)
        add_td_200, rate_td_200 = make_top200_adder(nl, e0_ref, td_dem_rev)

        # Curtailment-aligned: waive RE levy & TSO vol on JEPX <= 0.01, recover + TSO basic via top200_nl
        p_waive = np.where(p_floor, p, p + RE_LEVY_FY25 + td_vol)
        waived_rev = float(fsum(e0_ref[p_floor] * (RE_LEVY_FY25 + td_vol)))
        add_curt_200, rate_curt_200 = make_top200_adder(nl, e0_ref, td_dem_rev + waived_rev)

        tlist = [
            ("jepx_only", p, 0.0, 0.0),
            ("jepx_levy_vol", p + RE_LEVY_FY25 + td_vol, 0.0, 0.0),
            ("std_retail_r100", make_std_retail(area, ah, RE_LEVY_FY25), ret_basic, 1.0),
            ("static_tou_r100", make_static_tou(ah["dts"]) + RE_LEVY_FY25, ret_basic, 1.0),
            ("jepx_ret_r100", p + RE_LEVY_FY25, ret_basic, 1.0),
            ("jepx_ret_r0", p + RE_LEVY_FY25, ret_basic, 0.0),
            ("jepx_ret_top200", p + RE_LEVY_FY25 + add_ret_200, 0.0, 0.0),
            ("jepx_whl_r100", p + RE_LEVY_FY25 + td_vol, td_basic, 1.0),
            ("jepx_whl_r0", p + RE_LEVY_FY25 + td_vol, td_basic, 0.0),
            ("jepx_whl_top200", p + RE_LEVY_FY25 + td_vol + add_td_200, 0.0, 0.0),
            ("curt_aligned_200", p_waive + add_curt_200, 0.0, 0.0),
        ]
        if area == "Kyushu":
            ehv_b = KYUDEN_TD_EHV_BASIC_85 * PF_100_MULT
            tlist.append(("ehv_whl_r100", p + RE_LEVY_FY25 + KYUDEN_TD_EHV_VOL, ehv_b, 1.0))
        return tlist, dict(ret_basic=ret_basic, td_basic=td_basic, rate_ret_200=rate_ret_200,
                           rate_td_200=rate_td_200, rate_curt_200=rate_curt_200, waived_rev=waived_rev)

    for a in ("Kyushu", "Tokyo", "Tohoku"):
        ah = fy25_h[a]
        for cop_lbl, cop_val in (("Const2.5", 2.5), ("ERA5_90C", cop90_h[a]), ("ERA5_75C", cop75_h[a])):
            if a == "Tohoku" and cop_lbl != "Const2.5":
                continue
            cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
            base_kw_e = float(1.0 / cop_arr.min()) * 1000.0
            dkw_th = max(0.0, (0.8 * cop_arr.mean() - 1.0)) * 1000.0  # approx; exact sizing uses min COP
            # Exact P5 convention (ercot_dispatch.py): incremental HP above no-store minimum thermal rating
            base_kw_th = (1.0 / float(cop_arr.min())) * float(cop_arr.mean()) * 1000.0  # wait: match P5!
            # Exact P5 formula: cap_th_no_store = 1,000 kW_th at min COP -> rated HP = cap_e * mean/min?
            # Actually P5 charges delta_kw_e * mean_COP (or (0.8 - 1/min_COP) * 2.5 * 1000 kW_th):
            # In caiso_economics.py / ercot_dispatch.py:
            #   const 2.5: (0.8 - 0.400) * 2.5 = 1.000 MW_th = 1,000 kW_th -> 0.35M / 0.55M / 1.12M + 0.40M TES
            #   ERA5 West TX (min COP 1.657, base 0.604 MW_e): (0.8 - 0.604) * 2.5 = 0.49 MW_th (or scaled at rating)
            # Match exact P5 formula: dkw_th = (cap_e - 1.0 / min(cop)) * 2.5 * 1000 kW_th!
            dkw_th = max(0.0, (0.8 - 1.0 / float(cop_arr.min())) * 2.5 * 1000.0)
            tlist, meta = build_tariffs(a, ah, cop_arr)
            proxy_note = " (Kyuden HV proxy)" if a == "Tohoku" else ""
            print(f"\n  [{a}{proxy_note} | {cop_lbl}] mean_COP={cop_arr.mean():.3f} min_COP={cop_arr.min():.3f} "
                  f"base_MW_e={1/cop_arr.min():.3f} incr_kW_th={dkw_th:.0f} | "
                  f"top200_ret={meta['rate_ret_200']:,.0f} top200_whl={meta['rate_td_200']:,.0f} JPY/MWh")
            for tname, pr, dm, rt in tlist:
                s0 = solve_dispatch_jp(pr, cop_arr, 0.8, tes_cap=0.0, month_idx=ah["month"], dem_rate=dm, ratchet=rt)
                s1 = solve_dispatch_jp(pr, cop_arr, 0.8, tes_cap=8.0, month_idx=ah["month"], dem_rate=dm, ratchet=rt)
                sc = score_co2(s1, s0, mefs_h[a])
                sv = s0["bill"] - s1["bill"]
                pk = float(s1["e"].max())
                pb_lo, pb_hi = payback_range(sv, dkw_th, 8000.0)
                ab_m = abate_mid(sv, dkw_th, 8000.0, sc["curt1000"][1])
                print(f"    {tname:17s}: bill0={s0['bill']:11,.0f} bill1={s1['bill']:11,.0f} saved={sv:10,.0f} ({100*sv/s0['bill']:4.1f}%) "
                      f"pk={pk:.2f} | AvgCI={sc['avgci'][0]:+5.2f}% Foss={sc['foss'][0]:+5.2f}% C10={sc['curt10'][0]:+6.2f}% C100={sc['curt100'][0]:+6.2f}% "
                      f"C1000={sc['curt1000'][0]:+6.2f}% | PB={pb_lo:4.1f}-{pb_hi:4.1f}y err={s1['rebill_err']:.3f}")

    # PF=85% sensitivity on Kyushu jepx_ret_r100 vs r0
    print("\n--- 5b. PF=85% (no discount) & 1.6 MW oversizing check on Kyushu FY2025 (Const 2.5) ---")
    ah_ky = fy25_h["Kyushu"]
    for lbl, cap, dm, rt in [
        ("0.8MW PF=85% r100", 0.8, KYUDEN_HV_BASIC_85, 1.0),
        ("0.8MW PF=85% r0",   0.8, KYUDEN_HV_BASIC_85, 0.0),
        ("1.6MW jepx_ret_r100", 1.6, KYUDEN_HV_BASIC_85 * PF_100_MULT, 1.0),
        ("1.6MW jepx_whl_r100", 1.6, KYUDEN_TD_HV_BASIC_85 * PF_100_MULT, 1.0),
    ]:
        pr = ah_ky["price"] + RE_LEVY_FY25 + (KYUDEN_TD_HV_VOL if "whl" in lbl else 0.0)
        s0 = solve_dispatch_jp(pr, 2.5, 0.8, tes_cap=0.0, month_idx=ah_ky["month"], dem_rate=dm, ratchet=rt)
        s1 = solve_dispatch_jp(pr, 2.5, cap, tes_cap=8.0, month_idx=ah_ky["month"], dem_rate=dm, ratchet=rt)
        sc = score_co2(s1, s0, mefs_h["Kyushu"])
        sv = s0["bill"] - s1["bill"]
        print(f"  {lbl:22s}: saved={sv:10,.0f} ({100*sv/s0['bill']:4.1f}%) pk={s1['e'].max():.2f} | "
              f"C10={sc['curt10'][0]:+6.2f}% C1000={sc['curt1000'][0]:+6.2f}%")

    # 1.6 MW under top200_nl on Kyushu
    e0_ky = np.full(8760, 0.4)
    add_r, _ = make_top200_adder(ah_ky["nl_vre"], e0_ky, 12.0 * KYUDEN_HV_BASIC_85 * PF_100_MULT * 0.4)
    s0t = solve_dispatch_jp(ah_ky["price"] + RE_LEVY_FY25 + add_r, 2.5, 0.8, tes_cap=0.0, month_idx=ah_ky["month"])
    s1t = solve_dispatch_jp(ah_ky["price"] + RE_LEVY_FY25 + add_r, 2.5, 1.6, tes_cap=8.0, month_idx=ah_ky["month"])
    sct = score_co2(s1t, s0t, mefs_h["Kyushu"])
    print(f"  {'1.6MW jepx_ret_top200':22s}: saved={s0t['bill']-s1t['bill']:10,.0f} ({100*(s0t['bill']-s1t['bill'])/s0t['bill']:4.1f}%) "
          f"pk={s1t['e'].max():.2f} | C10={sct['curt10'][0]:+6.2f}% C1000={sct['curt1000'][0]:+6.2f}%")

    # 6. Hybrid city gas boiler displacement (90 C ERA5 & 75 C sensitivity)
    print("\n=== 6. FY2025 HYBRID HP+TES vs 100% CITY GAS BOILER (0.8 MW / 8 MWh, 95% RTE) ===", flush=True)
    for g_m3 in (100.0, GAS_JPY_M3_BASE, 140.0):
        g_mwh_f = g_m3 / GAS_KWH_HHV_M3 * 1000.0 / ANRE_LHV_HHV  # JPY/MWh_LHV_fuel -> at eta_LHV=0.90 = same JPY/MWh_th!
        # Double-check: g_mwh_f / ETA_LHV == (g_m3 / GAS_KWH_HHV_M3 * 1000) / ETA_HHV
        assert abs(g_mwh_f / ETA_LHV - (g_m3 / GAS_KWH_HHV_M3 * 1000.0) / ETA_HHV) < 1e-6
        if g_m3 != GAS_JPY_M3_BASE:
            print(f"\n  --- Gas sensitivity: {g_m3:.0f} JPY/m3 ex-tax ({g_mwh_f/ETA_LHV:,.0f} JPY/MWh_th, "
                  f"{g_mwh_f/ETA_LHV*8760:,.0f} JPY/yr) ---")
        else:
            print(f"\n  --- Base gas: {g_m3:.0f} JPY/m3 ex-tax ({g_mwh_f/ETA_LHV:,.0f} JPY/MWh_th, "
                  f"{g_mwh_f/ETA_LHV*8760:,.0f} JPY/yr, {GAS_EF_MWH_TH_MOEJ*8.76:,.1f} t-CO2/yr) ---")
        areas_run = AREAS if g_m3 == GAS_JPY_M3_BASE else ("Kyushu", "Tokyo")
        for a in areas_run:
            ah = fy25_h[a]
            cop_arr = cop90_h[a]
            # Full-retrofit HP (0.8 MW_e @ mean COP ~ 1.76 MW_th? Match AU_NEM/ES: 0.8 MW_e * mean_COP kW_th + 8 MWh TES)
            full_kw_th = 0.8 * float(cop_arr.mean()) * 1000.0
            is_tok = (a == "Tokyo")
            ret_basic = (TEPCO_HV_BASIC_85 if is_tok else KYUDEN_HV_BASIC_85) * PF_100_MULT
            td_basic = (TEPCO_PG_HV_BASIC_85 if is_tok else KYUDEN_TD_HV_BASIC_85) * PF_100_MULT
            td_vol = TEPCO_PG_HV_VOL if is_tok else KYUDEN_TD_HV_VOL
            e0_ref = 1.0 / cop_arr
            add_r, _ = make_top200_adder(ah["nl_vre"], e0_ref, 12.0 * ret_basic * float(e0_ref.max()))
            add_w, _ = make_top200_adder(ah["nl_vre"], e0_ref, 12.0 * td_basic * float(e0_ref.max()))

            # 100% gas boiler reference
            s_gas = solve_dispatch_jp(ah["price"] + RE_LEVY_FY25, cop_arr, 0.0, tes_cap=0.0,
                                      month_idx=ah["month"], gas_price=g_mwh_f)
            cases = [
                ("jepx_ret_r100", ah["price"] + RE_LEVY_FY25, ret_basic, 1.0),
                ("jepx_ret_top200", ah["price"] + RE_LEVY_FY25 + add_r, 0.0, 0.0),
                ("jepx_whl_top200", ah["price"] + RE_LEVY_FY25 + td_vol + add_w, 0.0, 0.0),
            ]
            if g_m3 == GAS_JPY_M3_BASE and a in ("Kyushu", "Tokyo"):
                cases.append(("std_retail_r100", make_std_retail(a, ah, RE_LEVY_FY25), ret_basic, 1.0))
                cases.append(("jepx_whl_r100", ah["price"] + RE_LEVY_FY25 + td_vol, td_basic, 1.0))
            for tname, pr, dm, rt in cases:
                s1 = solve_dispatch_jp(pr, cop_arr, 0.8, tes_cap=8.0, month_idx=ah["month"],
                                       dem_rate=dm, ratchet=rt, gas_price=g_mwh_f)
                sc = score_co2(s1, s_gas, mefs_h[a], gas_ef_mwh_th=GAS_EF_MWH_TH_MOEJ)
                gas_sh = 100.0 * (s1["g"].sum() * ETA_LHV) / 8760.0
                sv = s_gas["bill"] - s1["bill"]
                pb_lo, pb_hi = payback_range(sv, full_kw_th, 8000.0)
                print(f"    {a:8s} {tname:16s}: saved={sv:11,.0f} ({100*sv/s_gas['bill']:+5.1f}%) gas={gas_sh:5.1f}% | "
                      f"AvgCI={sc['avgci'][0]:+6.1f}% ({sc['avgci'][1]:+6.1f}t) Foss={sc['foss'][0]:+6.1f}% ({sc['foss'][1]:+6.1f}t) "
                      f"NL={sc['curt_nl'][0]:+6.1f}% C10={sc['curt10'][0]:+6.1f}% C1000={sc['curt1000'][0]:+6.1f}% | PB={pb_lo:4.1f}-{pb_hi:4.1f}y")

    # 75 C hybrid sensitivity on Kyushu & Tokyo (base gas 115 JPY/m3)
    print("\n  --- 75 C ERA5 hybrid sensitivity (base gas 115 JPY/m3, jepx_whl_top200) ---")
    g_mwh_f = GAS_JPY_M3_BASE / GAS_KWH_HHV_M3 * 1000.0 / ANRE_LHV_HHV
    for a in ("Kyushu", "Tokyo", "Hokkaido"):
        ah = fy25_h[a]
        cop_arr = cop75_h[a]
        full_kw_th = 0.8 * float(cop_arr.mean()) * 1000.0
        td_basic = (TEPCO_PG_HV_BASIC_85 if a == "Tokyo" else KYUDEN_TD_HV_BASIC_85) * PF_100_MULT
        td_vol = TEPCO_PG_HV_VOL if a == "Tokyo" else KYUDEN_TD_HV_VOL
        e0_ref = 1.0 / cop_arr
        add_w, _ = make_top200_adder(ah["nl_vre"], e0_ref, 12.0 * td_basic * float(e0_ref.max()))
        s_gas = solve_dispatch_jp(ah["price"] + RE_LEVY_FY25, cop_arr, 0.0, tes_cap=0.0,
                                  month_idx=ah["month"], gas_price=g_mwh_f)
        s1 = solve_dispatch_jp(ah["price"] + RE_LEVY_FY25 + td_vol + add_w, cop_arr, 0.8, tes_cap=8.0,
                               month_idx=ah["month"], gas_price=g_mwh_f)
        sc = score_co2(s1, s_gas, mefs_h[a], gas_ef_mwh_th=GAS_EF_MWH_TH_MOEJ)
        gas_sh = 100.0 * (s1["g"].sum() * ETA_LHV) / 8760.0
        sv = s_gas["bill"] - s1["bill"]
        pb_lo, pb_hi = payback_range(sv, full_kw_th, 8000.0)
        print(f"    {a:8s} 75C (COP={cop_arr.mean():.3f}): saved={sv:11,.0f} gas={gas_sh:5.1f}% | "
              f"AvgCI={sc['avgci'][0]:+6.1f}% Foss={sc['foss'][0]:+6.1f}% C10={sc['curt10'][0]:+6.1f}% "
              f"C1000={sc['curt1000'][0]:+6.1f}% | PB={pb_lo:4.1f}-{pb_hi:4.1f}y")

    print("\nALL SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
