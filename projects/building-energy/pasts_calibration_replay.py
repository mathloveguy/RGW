"""Post-freeze PaSTS v2 replay. Read public files or the local, frozen daily predictions."""

import argparse
import csv
import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median

import pasts_calibration as study


def require(ok, message):
    if not ok:
        raise ValueError(message)


def trace_file(z, sid):
    return zipfile.Path(z, "PaSTS/preprocessed/system" + sid + ".csv")


def from_zip(path, targets):
    digest = hashlib.md5()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    require(digest.hexdigest() == "bd050ae20e351891f5c62e43ca9da24f", "archive mismatch")
    with zipfile.ZipFile(path) as z:
        ids = sorted(targets | study.KNOWN)
        rows = {}
        for sid in ids:
            data = study.features(trace_file(z, sid), sid)
            rows[sid] = study.predictions(data)
    return {k: rows[k] for k in sorted(targets)}, {k: rows[k] for k in study.KNOWN}


def audit_flags(rows):
    # Independently reconstruct the eligibility history from daily features.
    history = []
    for row in rows:
        t = date.fromisoformat(row["day"]).toordinal()
        history = [(j, v) for j, v in history if 0 < t - j <= 45][-14:]
        change = row["ge_delta"]
        positive = change is not None and change > 0
        dt = row["med_day_dt"]
        valid = row["n_valid_dt"] >= 30 and row["n"] >= 1200
        other = any(row[k] is True for k in ("tw", "night", "flow"))
        offset = 0.0
        if len(history) == 14:
            m = median(v for _, v in history)
            if m < -0.5 and median(abs(v - m) for _, v in history) <= 2:
                offset = max(-5, m - 1)
        cuts = {
            "R2": 0.0,
            "Static5": -5.0 if positive else 0.0,
            "Adaptive": offset if positive else 0.0,
        }
        for k, v in cuts.items():
            require(row[k] == (other or (valid and dt < v)), f"{k} mismatch")
        require(row["NoDT"] == other and row["offset"] == offset, "history mismatch")
        if positive and valid and not other:
            history.append((t, dt))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--zip", type=Path)
    source.add_argument("--pred", type=Path)
    ap.add_argument("--dev", type=Path, nargs=2)
    ap.add_argument("--reann", type=Path, required=True)
    args = ap.parse_args()
    study.check_protocol()
    targets = {s for s, v in study.splits_from(args.reann).items() if v == "test"} - study.EXCLUDED
    require(len(targets) == 26, "cohort changed")
    if args.zip:
        unseen, dev = from_zip(args.zip, targets)
    else:
        if not args.dev:
            ap.error("--pred needs the two --dev inputs")
        out = json.loads(args.pred.read_text())
        require(out["protocol_sha256"] == study.PROTOCOL_SHA, "wrong protocol")
        require(
            out["code_sha256"] == hashlib.sha256(Path(study.__file__).read_bytes()).hexdigest(),
            "predictor changed",
        )
        unseen = {s: d["days"] for s, d in out["systems"].items()}
        dev = study.devrows(args.dev)
    require(set(dev) == study.KNOWN and set(unseen) == targets, "cohort mismatch")
    for rows in unseen.values():
        audit_flags(rows)
    duplicate = study.duplication(unseen, dev)
    require(set(duplicate) == {"067"} and duplicate["067"][0] == "002", "trace match changed")
    labels = defaultdict(dict)
    with args.reann.open(newline="") as f:
        for row in csv.DictReader(f):
            sid, t = row["system"].zfill(3), row["date"]
            require(t not in labels[sid], "repeated daily label")
            labels[sid][t] = int(row["fault_original"]), int(row["fault_reannotated"])
    for sid, rows in unseen.items():
        require({r["day"] for r in rows} == labels[sid].keys(), "date mismatch")
        for row in rows:
            row["fo"], row["fr"] = labels[sid][row["day"]]
    primary = {s: rs for s, rs in unseen.items() if s not in duplicate}
    study.report(primary)
    rows = [r for values in primary.values() for r in values]
    counts = {m: Counter(r["fr"] for r in rows if r[m]) for m in study.MODELS}
    require(
        (len(rows), counts["R2"][0], counts["Adaptive"][0], counts["R2"][1], counts["Adaptive"][1])
        == (20303, 3916, 3904, 1291, 1275),
        "frozen totals changed",
    )
    for m in study.MODELS:
        print(
            m,
            "controller union",
            sum(r["fr"] and (r["fo"] or r[m]) for r in rows),
            "false warnings excluding 030",
            sum(r[m] and not r["fr"] for s, rr in primary.items() if s != "030" for r in rr),
        )
    for s in ("030", "040", "052", "119"):
        rs = primary[s]
        print(
            s,
            len(rs),
            "zero TW",
            sum(r["med_tw"] == 0 for r in rs),
            "false warnings",
            sum(r["R2"] and not r["fr"] for r in rs),
            "dT alone",
            Counter(r["fr"] for r in rs if r["R2"] and not r["NoDT"]),
        )
    for a, b in (("005", "068"), ("054", "065"), ("002", "067")):
        common = labels[a].keys() & labels[b].keys()
        print(
            a,
            b,
            "shared",
            len(common),
            "discordant",
            sum(labels[a][t] != labels[b][t] for t in common),
        )
        if a in primary:
            for row in primary[a]:
                if row["day"] in common:
                    row["fr"] = max(row["fr"], labels[b][row["day"]][1])
    print("Positive-label union", Counter(r["fr"] for r in rows))
    require(
        counts == {m: Counter(r["fr"] for r in rows if r[m]) for m in study.MODELS},
        "union changed hit counts",
    )


if __name__ == "__main__":
    main()
