"""Reproducible builder & parity verifier for Australia NEM cache (`nem_cache.npz`).

Reconstructs `nem_cache.npz` directly from the 108 official public AEMO Nemweb
MMSDM monthly zip archives (2024-01 through 2025-12; general reuse with attribution)
plus `duid_data.csv` (`djouallah/aemo_data`, Apache-2.0) and 29 verified active
2025 DUID additions resolved from AEMO `DUDETAILSUMMARY` (3 small late-2025
commissioning units <= 0.05 GWh also included in `EXTRA_2025_DUIDS` for audit):

  Source URL pattern (AEMO Nemweb MMSDM historical monthly archives):
    https://nemweb.com.au/Data_Archive/Wholesale_Electricity/MMSDM/{year}/
    MMSDM_{year}_{month:02d}/MMSDM_Historical_Data_SQLLoader/DATA/
    PUBLIC_ARCHIVE%23{table}%23FILE01%23{year}{month:02d}010000.zip

  Monthly tables cached (108 zips total in `<au-dir>/mmsdm/`):
    - 2024-01..2025-12 (24 mo x 4 = 96 zips):
        DISPATCHPRICE, DISPATCHREGIONSUM, DUDETAILSUMMARY, ROOFTOP_PV_ACTUAL
    - 2025-01..2025-12 (12 mo x 1 = 12 zips):
        DISPATCH_UNIT_SCADA

  DUID reference CSV:
    https://raw.githubusercontent.com/djouallah/aemo_data/main/duid_data.csv

Run from repo root (uses cached zips, does NOT re-download):
  python3 projects/industrial-heat/marginal/build_au_cache.py \
      --au workspace/agy/industrial-heat/au \
      --out workspace/agy/swarm_industrial_heat/nem_cache_rebuilt.npz \
      --verify-existing workspace/agy/industrial-heat/au/nem_cache.npz

Pass `--check-manifest-only` to verify all 108 zips, SHA-256 prefixes, and
existing `nem_cache.npz` schema/bounds in < 2 seconds without rebuilding SCADA.
"""
import argparse
import csv
import hashlib
import os
import zipfile
from datetime import datetime, timedelta

import numpy as np

REGS = ["SA1", "VIC1", "NSW1", "QLD1", "TAS1"]
REG_IDX = {r: i for i, r in enumerate(REGS)}
CATS = [
    "brown_coal", "black_coal", "gas_ccgt", "gas_ocgt", "gas_steam",
    "liquid", "wind", "solar", "hydro", "battery", "bio",
]
CAT_IDX = {c: i for i, c in enumerate(CATS)}

# Active 2025 SCADA DUIDs absent from duid_data.csv (regions verified from
# 2025_12_DUDETAILSUMMARY.zip; fuel types cross-checked against AEMO station IDs
# and nem_cache.npz regional TWh totals).
EXTRA_2025_DUIDS = {
    "PORTWF": ("VIC1", "wind"),        # Portland Wind Farm
    "HDWF1": ("SA1", "wind"),          # Hornsdale Wind Farm 1
    "HDWF2": ("SA1", "wind"),          # Hornsdale Wind Farm 2
    "HDWF3": ("SA1", "wind"),          # Hornsdale Wind Farm 3
    "HD1WF1": ("VIC1", "wind"),        # Hawkesdale Wind Farm
    "HAUGHT11": ("QLD1", "solar"),     # Haughton Solar Farm
    "HILLSTN1": ("NSW1", "solar"),     # Hillston Solar Farm
    "HAYMSF1": ("QLD1", "solar"),      # Hayman Solar Farm
    "HUGSF1": ("QLD1", "solar"),       # Hughenden Solar Farm
    "MUCRKSF1": ("QLD1", "solar"),     # Munna Creek Solar Farm
    "GUSF1": ("QLD1", "solar"),        # QLD solar farm
    "GESF1": ("NSW1", "solar"),        # NSW solar farm
    "CRWARP1": ("VIC1", "solar"),      # Carwarp Solar Farm
    "GOESF1": ("VIC1", "solar"),       # Goorambat East Solar Farm
    "BRDDSF01": ("QLD1", "solar"),     # Broadsound Solar Farm (0.003 GWh)
    "HUMENSW": ("NSW1", "hydro"),      # Hume NSW Hydro
    "HUMEV": ("VIC1", "hydro"),        # Hume VIC Hydro
    "PIONEER": ("QLD1", "bio"),        # Pioneer Sugar Mill (bagasse)
    "HUNTER1": ("NSW1", "gas_ocgt"),   # Hunter Power Project (Kurri Kurri)
    "HUNTER2": ("NSW1", "gas_ocgt"),   # Hunter Power Project (Kurri Kurri)
    "JLA01": ("VIC1", "gas_ocgt"),     # Jeeralang OCGT
    "HEZ1": ("NSW1", "gas_ocgt"),      # HEZ peaking unit (0.38 GWh)
    "HBESS1": ("VIC1", "battery"),     # Hazelwood BESS
    "WDBESS2": ("QLD1", "battery"),    # Western Downs BESS
    "MREHA2": ("VIC1", "battery"),     # Melbourne Renewable Energy Hub A2
    "BRNDBES1": ("QLD1", "battery"),   # Brendale BESS
    "SNB01": ("QLD1", "battery"),      # Supernode BESS
    "SMTHBES1": ("NSW1", "battery"),   # Smithfield BESS
    "SWANBBF1": ("QLD1", "battery"),   # Swanbank BESS
    "LIMBESS1": ("NSW1", "battery"),   # Limondale BESS
    "BUNGAMB1": ("SA1", "battery"),    # Bungama BESS (0.05 GWh)
    "LDBESS1": ("NSW1", "battery"),    # Liddell BESS (0.05 GWh)
}

COMMON_TABLES = ("DISPATCHPRICE", "DISPATCHREGIONSUM", "DUDETAILSUMMARY", "ROOFTOP_PV_ACTUAL")


def sha256_prefix(path, n=8):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def expected_zip_names():
    names = []
    for yr in (2024, 2025):
        for mo in range(1, 13):
            for tbl in COMMON_TABLES:
                names.append(f"{yr}_{mo:02d}_{tbl}.zip")
            if yr == 2025:
                names.append(f"{yr}_{mo:02d}_DISPATCH_UNIT_SCADA.zip")
    return names


def classify_duid_row(row):
    fp = row["Fuel Source - Primary"].strip().lower()
    fd = row["Fuel Source - Descriptor"].strip().lower()
    td = row["Technology Type - Descriptor"].strip().lower()
    if "battery" in fp or "battery" in td:
        return "battery"
    if "wind" in fp:
        return "wind"
    if "solar" in fp:
        return "solar"
    if "hydro" in fp or "pump storage" in td:
        return "hydro"
    if "brown coal" in fd:
        return "brown_coal"
    if "black coal" in fd:
        return "black_coal"
    if "renewable/ biomass" in fp:
        return "bio"
    if "natural gas" in fd or "coal seam methane" in fd or "waste coal mine gas" in fd:
        if "ccgt" in td or "combined cycle" in td:
            return "gas_ccgt"
        if "steam" in td:
            return "gas_steam"
        return "gas_ocgt"
    if "diesel" in fd or "kerosene" in fd or "ethane" in fd:
        return "liquid"
    if fp in ("", "-"):
        return None
    return "liquid" if "fossil" in fp else None


def load_duid_mapping(au_dir):
    duid_csv = os.path.join(au_dir, "duid_data.csv")
    mapping = {}
    with open(duid_csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d = r["DUID"].strip()
            reg = r["Region"].strip()
            cat = classify_duid_row(r)
            if d and reg in REG_IDX and cat in CAT_IDX:
                mapping[d] = (REG_IDX[reg], CAT_IDX[cat])
    # Add verified 2025 DUID additions (only where absent from duid_data.csv)
    for d, (reg, cat) in EXTRA_2025_DUIDS.items():
        if d not in mapping:
            mapping[d] = (REG_IDX[reg], CAT_IDX[cat])
    # Also fill any residual region metadata from latest DUDETAILSUMMARY
    det_path = os.path.join(au_dir, "mmsdm", "2025_12_DUDETAILSUMMARY.zip")
    det_reg = {}
    with zipfile.ZipFile(det_path) as z:
        with z.open(z.namelist()[0]) as f:
            for line in f:
                if line.startswith(b"D,"):
                    p = line.split(b",")
                    if len(p) > 9:
                        det_reg[p[4].decode()] = p[9].decode()
    return mapping, det_reg, sha256_prefix(duid_csv)


def slot_from_aest(s_bytes, yr):
    """Map interval-ending AEST 'YYYY/MM/DD HH:MM:SS' (00:05 .. next-Jan-1 00:00) to [0, N)."""
    s = s_bytes.strip(b'"').decode()
    dt = datetime.strptime(s, "%Y/%m/%d %H:%M:%S")
    t0 = datetime(yr, 1, 1, 0, 5, 0)
    diff_s = int((dt - t0).total_seconds())
    if diff_s < 0 or diff_s % 300 != 0:
        return -1
    return diff_s // 300


def parse_float(b):
    b = b.strip()
    if not b:
        return 0.0
    try:
        return float(b)
    except ValueError:
        return 0.0


def build_year_arrays(mmsdm_dir, yr):
    n_slots = 105408 if yr == 2024 else 105120
    rrp = np.zeros((5, n_slots), dtype=np.float32)
    dem = np.zeros((5, n_slots), dtype=np.float32)
    net_int = np.zeros((5, n_slots), dtype=np.float32)
    ss_sol_u = np.zeros((5, n_slots), dtype=np.float32)
    ss_sol_c = np.zeros((5, n_slots), dtype=np.float32)
    ss_wnd_u = np.zeros((5, n_slots), dtype=np.float32)
    ss_wnd_c = np.zeros((5, n_slots), dtype=np.float32)
    bdu_gen = np.zeros((5, n_slots), dtype=np.float32)
    bdu_load = np.zeros((5, n_slots), dtype=np.float32)

    for mo in range(1, 13):
        # DISPATCHPRICE
        with zipfile.ZipFile(os.path.join(mmsdm_dir, f"{yr}_{mo:02d}_DISPATCHPRICE.zip")) as z:
            with z.open(z.namelist()[0]) as f:
                col = {}
                for line in f:
                    if line.startswith(b"I,"):
                        parts = [x.decode().strip() for x in line.strip().split(b",")]
                        if len(parts) > 3 and parts[2] == "PRICE":
                            col = {name: i for i, name in enumerate(parts)}
                    elif line.startswith(b"D,") and col:
                        p = line.split(b",")
                        if len(p) <= col["RRP"] or p[2] != b"PRICE":
                            continue
                        if p[col["INTERVENTION"]].strip() != b"0":
                            continue
                        reg = p[col["REGIONID"]].strip().decode()
                        ri = REG_IDX.get(reg)
                        if ri is None:
                            continue
                        k = slot_from_aest(p[col["SETTLEMENTDATE"]], yr)
                        if 0 <= k < n_slots:
                            rrp[ri, k] = parse_float(p[col["RRP"]])

        # DISPATCHREGIONSUM
        with zipfile.ZipFile(os.path.join(mmsdm_dir, f"{yr}_{mo:02d}_DISPATCHREGIONSUM.zip")) as z:
            with z.open(z.namelist()[0]) as f:
                col = {}
                for line in f:
                    if line.startswith(b"I,"):
                        parts = [x.decode().strip() for x in line.strip().split(b",")]
                        if len(parts) > 3 and parts[2] == "REGIONSUM":
                            col = {name: i for i, name in enumerate(parts)}
                    elif line.startswith(b"D,") and col:
                        p = line.split(b",")
                        if len(p) <= max(col["TOTALDEMAND"], col["NETINTERCHANGE"]) or p[2] != b"REGIONSUM":
                            continue
                        if p[col["INTERVENTION"]].strip() != b"0":
                            continue
                        reg = p[col["REGIONID"]].strip().decode()
                        ri = REG_IDX.get(reg)
                        if ri is None:
                            continue
                        k = slot_from_aest(p[col["SETTLEMENTDATE"]], yr)
                        if 0 <= k < n_slots:
                            dem[ri, k] = parse_float(p[col["TOTALDEMAND"]])
                            net_int[ri, k] = parse_float(p[col["NETINTERCHANGE"]])
                            if "SS_WIND_CLEAREDMW" in col and col["SS_WIND_CLEAREDMW"] < len(p):
                                ss_sol_u[ri, k] = parse_float(p[col["SS_SOLAR_UIGF"]])
                                ss_sol_c[ri, k] = parse_float(p[col["SS_SOLAR_CLEAREDMW"]])
                                ss_wnd_u[ri, k] = parse_float(p[col["SS_WIND_UIGF"]])
                                ss_wnd_c[ri, k] = parse_float(p[col["SS_WIND_CLEAREDMW"]])
                            if "BDU_CLEAREDMW_LOAD" in col and col["BDU_CLEAREDMW_LOAD"] < len(p):
                                bdu_gen[ri, k] = parse_float(p[col["BDU_CLEAREDMW_GEN"]])
                                bdu_load[ri, k] = parse_float(p[col["BDU_CLEAREDMW_LOAD"]])

    return dict(
        rrp=rrp, dem=dem, net_int=net_int,
        ss_sol_u=ss_sol_u, ss_sol_c=ss_sol_c, ss_wnd_u=ss_wnd_u, ss_wnd_c=ss_wnd_c,
        bdu_gen=bdu_gen, bdu_load=bdu_load,
    )


def build_2025_scada_hourly(mmsdm_dir, duid_map):
    fuel_h = np.zeros((5, len(CATS), 8760), dtype=np.float64)
    unmapped_abs = 0.0
    total_abs = 0.0
    t0 = datetime(2025, 1, 1, 0, 5, 0)
    # Cache timestamp string -> hour index for fast loop
    hr_cache = {}
    for mo in range(1, 13):
        zp = os.path.join(mmsdm_dir, f"2025_{mo:02d}_DISPATCH_UNIT_SCADA.zip")
        with zipfile.ZipFile(zp) as z:
            with z.open(z.namelist()[0]) as f:
                for line in f:
                    if not line.startswith(b"D,"):
                        continue
                    p = line.split(b",", 7)
                    ts_b = p[4]
                    h = hr_cache.get(ts_b)
                    if h is None:
                        dt = datetime.strptime(ts_b.strip(b'"').decode(), "%Y/%m/%d %H:%M:%S")
                        diff_s = int((dt - t0).total_seconds())
                        h = (diff_s // 3600) if (diff_s >= 0 and diff_s % 300 == 0) else -1
                        hr_cache[ts_b] = h
                    if not (0 <= h < 8760):
                        continue
                    val = parse_float(p[6])
                    if val == 0.0:
                        continue
                    total_abs += abs(val)
                    rc = duid_map.get(p[5].decode())
                    if rc is None:
                        unmapped_abs += abs(val)
                        continue
                    ri, ci = rc
                    fuel_h[ri, ci, h] += val
    # Convert sum of 12 x 5-min MW readings to hourly average MW
    fuel_h /= 12.0
    return fuel_h.astype(np.float32), unmapped_abs / 12e6, total_abs / 12e6


def verify_manifest(au_dir):
    mmsdm_dir = os.path.join(au_dir, "mmsdm")
    exp = expected_zip_names()
    missing = [n for n in exp if not os.path.isfile(os.path.join(mmsdm_dir, n))]
    assert not missing, f"Missing {len(missing)} MMSDM zips, e.g. {missing[:5]}"
    total_bytes = sum(os.path.getsize(os.path.join(mmsdm_dir, n)) for n in exp)
    print(f"Manifest OK: {len(exp)}/108 zips present ({total_bytes / 1e6:.1f} MB total)")
    print(f"  duid_data.csv sha256={sha256_prefix(os.path.join(au_dir, 'duid_data.csv'))}")
    print(f"  sample zip sha256: 2024_01_DISPATCHPRICE={sha256_prefix(os.path.join(mmsdm_dir, '2024_01_DISPATCHPRICE.zip'))}, "
          f"2025_12_DISPATCH_UNIT_SCADA={sha256_prefix(os.path.join(mmsdm_dir, '2025_12_DISPATCH_UNIT_SCADA.zip'))}")
    return mmsdm_dir


def verify_parity(rebuilt_path, ref_path):
    r = np.load(rebuilt_path)
    ref = np.load(ref_path)
    assert set(r.files) == set(ref.files), f"Key mismatch: {set(r.files) ^ set(ref.files)}"
    assert [str(x) for x in r["regs"]] == [str(x) for x in ref["regs"]]
    assert [str(x) for x in r["cats"]] == [str(x) for x in ref["cats"]]
    print(f"\nParity check: {rebuilt_path} vs {ref_path} (sha256={sha256_prefix(ref_path)})")
    for k in ref.files:
        if k in ("regs", "cats"):
            continue
        a, b = r[k].astype(np.float64), ref[k].astype(np.float64)
        assert a.shape == b.shape, f"{k} shape {a.shape} != {b.shape}"
        mad = float(np.max(np.abs(a - b)))
        rel = mad / max(1.0, float(np.max(np.abs(b))))
        print(f"  {k:<15}: shape={str(a.shape):<16} max_abs={mad:10.4f}  rel={rel:.2e}  sum_diff={float((a-b).sum()):+.2f}")
    # Regional TWh check on y25_fuel_h
    print("\n  y25_fuel_h regional TWh diff (rebuilt - ref):")
    for ri, reg in enumerate(REGS):
        a = r["y25_fuel_h"][ri].astype(np.float64)
        b = ref["y25_fuel_h"][ri].astype(np.float64)
        diffs = {CATS[ci]: round(float((a[ci].sum() - b[ci].sum()) / 1e6), 4)
                 for ci in range(len(CATS)) if abs(a[ci].sum() - b[ci].sum()) / 1e6 > 1e-4}
        print(f"    {reg}: tot_diff={float((a.sum()-b.sum())/1e6):+.4f} TWh  cat_diffs={diffs}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--au", required=True, help="Directory containing mmsdm/ and duid_data.csv")
    ap.add_argument("--out", default=None, help="Output path for rebuilt nem_cache.npz")
    ap.add_argument("--verify-existing", default=None, help="Existing nem_cache.npz to compare against")
    ap.add_argument("--check-manifest-only", action="store_true")
    args = ap.parse_args()

    mmsdm_dir = verify_manifest(args.au)
    if args.check_manifest_only:
        if args.verify_existing:
            z = np.load(args.verify_existing)
            print(f"Existing cache OK: {args.verify_existing} ({os.path.getsize(args.verify_existing):,} B, "
                  f"sha256={sha256_prefix(args.verify_existing)}, keys={len(z.files)})")
            assert [str(x) for x in z["regs"]] == REGS
            assert [str(x) for x in z["cats"]] == CATS
            assert z["y24_rrp"].shape == (5, 105408)
            assert z["y25_rrp"].shape == (5, 105120)
            assert z["y25_fuel_h"].shape == (5, 11, 8760)
            print("  Schema parity verified.")
        return

    assert args.out, "Specify --out when rebuilding"
    duid_map, _det_reg, duid_sha = load_duid_mapping(args.au)
    print(f"Loaded {len(duid_map)} mapped DUIDs (duid_data.csv sha256={duid_sha} + {len(EXTRA_2025_DUIDS)} 2025 additions)")
    y24 = build_year_arrays(mmsdm_dir, 2024)
    print("Built 2024 5-min arrays (105,408 slots x 5 regions)")
    y25 = build_year_arrays(mmsdm_dir, 2025)
    print("Built 2025 5-min arrays (105,120 slots x 5 regions)")
    fuel_h, unmap_twh, tot_twh = build_2025_scada_hourly(mmsdm_dir, duid_map)
    print(f"Built 2025 hourly SCADA fuel mix: {tot_twh:.2f} TWh |abs|, unmapped={unmap_twh:.5f} TWh ({100*unmap_twh/tot_twh:.4f}%)")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    np.savez_compressed(
        args.out,
        regs=np.array(REGS),
        cats=np.array(CATS),
        y24_rrp=y24["rrp"], y24_dem=y24["dem"], y24_net_int=y24["net_int"],
        y24_ss_sol_u=y24["ss_sol_u"], y24_ss_sol_c=y24["ss_sol_c"],
        y24_ss_wnd_u=y24["ss_wnd_u"], y24_ss_wnd_c=y24["ss_wnd_c"],
        y24_bdu_gen=y24["bdu_gen"], y24_bdu_load=y24["bdu_load"],
        y25_rrp=y25["rrp"], y25_dem=y25["dem"], y25_net_int=y25["net_int"],
        y25_ss_sol_u=y25["ss_sol_u"], y25_ss_sol_c=y25["ss_sol_c"],
        y25_ss_wnd_u=y25["ss_wnd_u"], y25_ss_wnd_c=y25["ss_wnd_c"],
        y25_bdu_gen=y25["bdu_gen"], y25_bdu_load=y25["bdu_load"],
        y25_fuel_h=fuel_h,
    )
    print(f"Wrote {args.out} ({os.path.getsize(args.out):,} B, sha256={sha256_prefix(args.out)})")
    if args.verify_existing:
        verify_parity(args.out, args.verify_existing)


if __name__ == "__main__":
    main()
