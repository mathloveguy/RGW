"""Calendar ambiguity and database timestamps for the 34-case MARS panel."""
from calendar import monthrange
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import sys
from zipfile import ZipFile

from followup import END, month, read_archive

BASE = Path(__file__).resolve().parent
ZIP_SHA = "79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a"


def possible_days(ym, known):
    start = date.fromisoformat(ym+"-01")
    stop = start.replace(day=monthrange(start.year, start.month)[1])
    if known:
        left = date.fromisoformat(known["from_day"])
        right = date.fromisoformat(known["through_day"])
        if not start <= left <= right <= stop:
            raise ValueError("Reported action day outside the index month")
        start, stop = left, right
    return [start+timedelta(days=i) for i in range((stop-start).days+1)]


def day_result(ps, action, horizon, extra=None):
    last = action + timedelta(days=horizon)
    # Strictly later dates only. A shared date does not resolve intraday order.
    return int(any(action < r.time.date() <= last and
                   (extra is None or r.insert_date.date() <= last+timedelta(days=extra))
                   for r in ps))


def audit(sid, ym, ps, known):
    days = possible_days(ym, known)
    row = dict(source_id=sid, from_day=days[0], through_day=days[-1])
    for h in (183, 365):
        for grace, field in [(None, "observed"), (0, "recorded"), (60, "plus60")]:
            hits = [day_result(ps, day, h, grace) for day in days]
            row[f"d{h}_{field}_min"] = min(hits)
            row[f"d{h}_{field}_max"] = max(hits)
    after = [r for r in ps if 0 < month(r.time.date().isoformat()[:7])-month(ym) <= 12]
    cutoff = possible_days(ym, None)[-1]
    last = date(cutoff.year+1, cutoff.month, monthrange(cutoff.year+1, cutoff.month)[1])
    first = min((r.time.date() for r in after), default=None)
    inserted = min((r.insert_date.date() for r in after), default=None)
    row.update(same_day_possible=int(any(r.time.date() in days for r in ps)),
               first_observed_m1_12=first, first_inserted_m1_12=inserted, end_m12=last,
               first_insert_relative_end_days=(inserted-last).days if after else None)
    return row


def panel(path):
    if sha256(path.read_bytes()).hexdigest() != ZIP_SHA:
        raise ValueError("Rolling ZIP changed. Review IDs, dates and time coverage.")
    with (BASE/"cases.csv").open(newline="") as f:
        cases = {r["source_id"]: r["case_month"] for r in csv.DictReader(f)}
    with (BASE/"actions.csv").open(newline="") as f:
        lookup = list(csv.DictReader(f))
        known = {r["source_id"]: r for r in lookup}
    with ZipFile(path) as f:
        _, plumes = read_archive(f, cases)
    sites = {sid: ym for sid, ym in cases.items() if month(ym)+12 <= END}
    assert len(sites) == 34 and len(known) == len(lookup) and known.keys() <= sites.keys()
    results = [audit(sid, ym, plumes[sid], known.get(sid)) for sid, ym in sites.items()]
    writer = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)

    def log(*parts):
        print(*parts, file=sys.stderr)

    for title, subset in (("Months alone", [audit(s, m, plumes[s], None) for s, m in sites.items()]),
                          ("With action evidence", results)):
        for h in (183, 365):
            for k in ("observed", "recorded", "plus60"):
                vals = [sum(r[f"d{h}_{k}_{side}"] for r in subset) for side in ("min", "max")]
                log(title, h, k, vals)
    for h in (6, 12):
        # Keep the identical set of observed months while moving the recording cutoff.
        cohort = {s: [p for p in plumes[s] if 0 < month(str(p.time.date())[:7])-month(ym) <= h]
                  for s, ym in sites.items()}
        for extra in (0, 1, 2, None):
            kept = {s: [p for p in ps if extra is None or
                        month(str(p.insert_date.date())[:7]) <= month(sites[s])+h+extra]
                    for s, ps in cohort.items()}
            log("months", h, "recording grace months", extra,
                "IDs", sum(bool(ps) for ps in kept.values()),
                "rows", sum(map(len, kept.values())))
    # The USA sheet gives an as-of date. Check what the archive actually lists.
    usa = sorted(p.time.date() for p in plumes["USA_S_202"])
    log("USA_S_202 archive dates", *usa)


if __name__ == "__main__":
    panel(Path(sys.argv[1]))
