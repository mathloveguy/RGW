"""Did landfill methane rise after carbon credits stopped?

python landfill_credits.py CACHE_DIR

Uses methane that US landfills reported to EPA (subpart HH, 2011-2023) and the years for which each earned credits. An event is a credited year
followed by at least four years without credits. Methane in the four years starting two years after the stop is compared with the last two credited
years, and with landfills credited in every year of the same window. landfill_matches.csv pairs registry projects with EPA facilities, matched by
name and then checked by eye. Uses the files that n2o_credits.py downloads, so run that first. Needs numpy, pandas and pyarrow.
"""
import glob
import os
import re
import sys
import zipfile

import numpy as np
import pandas as pd

cache = sys.argv[1]
sites = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "landfill_matches.csv"))
d = pd.concat([pd.read_parquet(f).assign(year=int(re.search(r"GHGRP_(\d{4})", f).group(1))) for f in glob.glob(f"{cache}/*flowbyprocess*GHGRP*")])
d["FacilityID"] = d.FacilityID.astype(int)
ch4 = d[(d.Process == "HH") & (d.FlowName == "Methane")].pivot_table(index="FacilityID", columns="year", values="FlowAmount", aggfunc="sum")
c = pd.read_csv(zipfile.ZipFile(glob.glob(f"{cache}/*offsets-db.csv.zip")[0]).open("credits.csv"), usecols=["project_id", "transaction_type", "vintage"])
c = c[c.transaction_type == "issuance"].merge(sites, on="project_id")
credited = c.groupby("FacilityID").vintage.apply(set)


def change(f, before, after):
    return np.log(ch4.loc[f, after].mean() / ch4.loc[f, before].mean())


rows = []
for f, years in credited.items():
    for end in range(2011, 2020):
        if end not in years or years & set(range(end + 1, end + 5)):
            continue
        before = [y for y in (end - 1, end) if y >= 2011]
        after = list(range(end + 2, min(end + 6, 2024)))
        after = [y for y in after if y not in years]
        peers = [change(g, before, after) for g, y in credited.items() if g != f and set(range(before[0], after[-1] + 1)) <= y]
        peers = np.array([x for x in peers if np.isfinite(x)])
        own = change(f, before, after)
        if np.isfinite(own):
            s = sites[sites.FacilityID == f].iloc[0]
            rows.append((s.landfill, s.state, end, len(peers), np.exp(own), np.exp(np.median(peers)), (peers < own).mean(), (peers > np.log(1.5)).mean()))
r = pd.DataFrame(rows, columns=["landfill", "state", "last_credit", "peers", "change", "peer_change", "rank", "peers_up_half"]).sort_values("change", ascending=False)
print(r.round(2).to_string(index=False))
gap = np.log(r.change / r.peer_change)
rng = np.random.default_rng(0)
boot = [np.median(rng.choice(gap, len(gap))) for _ in range(5000)]
print(f"\n{len(r)} stops, each against {r.peers.min()}-{r.peers.max()} landfills credited throughout. Median change {r.change.median() - 1:+.0%} against {r.peer_change.median() - 1:+.0%}."
      f" Median gap {np.exp(gap.median()) - 1:+.0%}, 95% range {np.exp(np.percentile(boot, 2.5)) - 1:+.0%} to {np.exp(np.percentile(boot, 97.5)) - 1:+.0%}."
      f" Up by half or more: {(r.change > 1.5).mean():.0%} against {r.peers_up_half.mean():.0%}. Mean rank {r['rank'].mean():.2f} (0.50 means no difference).")
