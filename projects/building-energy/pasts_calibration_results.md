# P6 · Prospective temperature-offset calibration on the unseen PaSTS v2 test systems

The previous 16-test-system check's false-warning rate was mostly `007`'s negative daytime collector temperature difference despite rising controller yield. Does a rolling, strictly prior-day correction transfer to unseen sites? The adapted PaSTS rule remains distinct from the exchanger rule evaluated on NIST. It has no irradiance or independent water-side heat measurement.

## Frozen experiment

[Protocol](pasts_calibration_protocol.md), SHA-256 `a33b077ded5987d7e0729f911b7b39ac473e37a4dd1f65820e39e43c1fd1e91a`, frozen before retrieving remaining sensor traces or examining their labels. [Implementation](pasts_calibration.py), SHA-256 `71bcb1bd0ef621fc5cd5c99cc3c7e06dc878eb015de824b4ed352d7bd15ba7c5`, locked in the prediction artifact before evaluation. Python standard library only.

`Adaptive` learns a threshold at most 5°C below zero from the last 14 candidate days within 45 days, requiring a negative median and a low MAD, and applies it only with positive current-day GE. Cold start falls back to unchanged `R2`; no observed outcome, future day or controller status enters prediction. Comparisons are `R2`, `NoDT` (drop the dT component) and `Static5` (−5°C cutoff on positive-GE days). Each mitigated rule can only remove warnings. On the already-known 16 test IDs, daily archived features reproduce all R2 flags; Adaptive removes 78/153 apparent false alarms from `007` and 0/1,338 labeled fault days. Static5 removes 137 apparent FAs and 14 labeled fault days; NoDT removes 145 and 133 respectively. These development figures are excluded from the prospective test. Fresh parsing of known `036` reproduces all four frozen component flags and combined R2 on 129/129 days and 109/109 informative signatures.

## Provenance and scope

Ebmeier et al.'s [PaSTS v2 record](https://doi.org/10.5281/zenodo.25322190) (CC BY 4.0; date 2026-12-17) and [API metadata](https://zenodo.org/api/records/25322190) confirm unchanged `PaSTS.zip`, 1,504,241,270 bytes, and `reannotations.csv`, MD5 `a8648ac4031d864a5559e15c6a8b2d17`. Compare the original [2024 dataset paper](https://doi.org/10.1145/3632775.3662159) (Table 1, §§3.2, 3.4 and 4) and [2025 preprint](https://www.ecogsci.cs.uni-tuebingen.de/pub/2025_Ebmeier_etal_25_PREPRINT_faultDetect.pdf) (App. B system split). The archive is a single manufacturer's service dataset from unreported locations in southern Germany. Days with over 144 gaps had been excluded and the remaining minute readings front-filled. The controller flags can persist or be cleared early; two engineers only promoted previously unlabeled clear faults, and not every system was revisited. Thus all false-warning and recall estimates refer to incomplete reference labels. GE comes from the controller's cumulative energy yield calculation, based on flow and temperature sensing, and cannot independently establish sensor offset, repair benefit or heat delivered to the tank. Positive GE and a negative daily median are also possible when positive periods carry disproportionately high energy.

All 26 remaining v2 test IDs were selected by split metadata and fixed size order after excluding the 16 development tests and two previously identified duplicate-summary IDs (`068`, `065`). They include IDs with and without engineer-added labels. No label-specific selection or replacement. No calibration parameter was retuned after seeing their sensor data or outcomes.

The archive has 85 preprocessed IDs, of which `032` and `066` are absent from v2 reannotations; all 83 labeled IDs have matching archive entries. The 26 selected systems were serially extracted by exact HTTP Range responses (350,749,534 B including local ZIP headers, all CRC-32 verified; each raw CSV removed after parsing). Their 21,012 dates all match v2 exactly. The prediction artifact was frozen at SHA-256 `62425c84092bb30fae18c2da69309c0a22bd49c55de0b625f13b435ed9513a46` before label evaluation. No failed system downloads. An initial TLS certificate error transferred no dataset bytes and was resolved by using the system's CA bundle (`SSL_CERT_FILE=/etc/ssl/cert.pem`).

## Results

**The adaptive correction fails the preregistered practical gate.** It removes just 12 of 3,916 apparent false-warning days (0.31%, all on `052`), yet loses 16 labeled fault-day alarms (13 engineer-added, three original) across `040` and `052`. The expected reduction was at least 25% spanning at least two sites. Fault-day recall drops 0.67 percentage points, missed-day recall 0.95 points; although those losses satisfy the recall bounds, the false-alarm benefit is inadequate. Static5 removes more false alarms (249, 6.36%), but loses 63 fault-day alarms (2.63-point loss); NoDT drops 814 FAs (20.8%) and 153 fault-day alarms (6.40-point loss). None passes the combined gate. No justification for adopting the rolling calibration on this evidence.

The frozen label-free repeat screen identified `067` as an overlap of `002` (558/558 informative signatures, with `067`'s entire 709-day observed span within `002`'s 739 dates). All 709 common dates agree on the stored physical feature values. The predeclared primary analysis retains `002`, giving 25 distinct test traces and 20,303 days. All scores below include every labeled day, with zero unassessed combined-rule days.

| Rule | Apparent false warnings (17,912 reference OK days) | Original fault hits (1,025) | Engineer-added fault hits (1,366) | All fault hits (2,391) | Macro FA / added / all-fault recall |
|---|---:|---:|---:|---:|---:|
| R2 | 3,916 (21.86%) | 252 (24.59%) | 1,039 (76.06%) | 1,291 (53.99%) | 11.55% / 41.46% / 28.20% |
| NoDT | 3,102 (17.32%) | 209 (20.39%) | 929 (68.01%) | 1,138 (47.60%) | 8.63% / 32.92% / 25.70% |
| Static5 | 3,667 (20.47%) | 226 (22.05%) | 1,002 (73.35%) | 1,228 (51.36%) | 10.66% / 40.25% / 27.44% |
| Adaptive | 3,904 (21.80%) | 249 (24.29%) | 1,026 (75.11%) | 1,275 (53.32%) | 11.53% / 40.93% / 28.01% |

Macro averages are unweighted over systems with a nonzero denominator (24 reference-OK, 10 engineer-added, 25 all-fault). Controller-only recall is 1,025/2,391 (42.87%) by construction. Combining its flag with R2 raises labeled recall to 2,064/2,391 (86.32%) with 3,916 extra apparent false warnings; Adaptive + controller achieves 2,051/2,391 (85.78%) with 3,904 extra apparent false warnings. The unusually large `040` contributes 903/1,039 (86.9%) of R2 engineer-added hits. Across all 26 downloaded IDs before removing the repeat `067`, R2 FA/original/added/all-fault hits are 3,919/18,503, 268/1,129, 1,039/1,380, 1,307/2,509 respectively; Adaptive removes the same 12 and 16 alarms.

**Run-level detection.** Across 373 contiguous all-fault runs (18 onset-censored), R2 and Adaptive each detect 87; among 132 engineer-added runs (7 onset-censored), R2 detects 57 and Adaptive 56. Restrict to immediately observed non-target → target onsets: R2/Adaptive detect 75/355 all-fault onsets (21.1%) and 52/125 vs 51/125 engineer-added onsets (41.6% vs 40.8%). Among detected runs, median delay is 0 days, max 13 days for all-fault and 11 for engineer-added under both. Static5 detects 77/373 and 52/132, max delay 24 and 23 days. NoDT detects 64/373 and 41/132, max delay 26 and 25 days. These are lags from reference-day labels, not verified physical onset.

**Coverage and cold start.** All combined rules are assessable daily because night and TW sub-rules are assessable on all records; dT alone covers only 14,022/17,912 OK, 759/1,025 original and 1,194/1,366 engineer-added days. Stage readiness in Adaptive is 14,481/20,303 (71.3%); 261 days (1.3%, `040`/`052` only) actually qualify for correction. The first 14 observed dates per site (337 days) and first 45 (1,036 days) show no change relative to R2. The eligible reference history itself includes 927/12,266 (7.6%) labeled fault days despite the positive-GE and other-rule screening, so rolling calibration can absorb faults. On the 261 activated days, Static5 and Adaptive give identical warning counts (12 fewer false warnings and 16 fewer fault warnings than R2). Reporting only these days or history-ready days would obscure the end-to-end result.

**Other failure mode dominates.** On `030`, median TW is exactly 0°C for every one of 3,065 days; this alone guarantees a warning under R2, including 2,985/3,916 (76.2%) of all primary apparent false warnings. `119` likewise has median TW = 0°C on all 29 days. Persistent zero-coded TW suggests unavailable/invalid sensing or a persistent sensor fault, whose meaning this archive cannot establish. On `052`, 723 apparent false alarms are driven solely by negative dT, but 74 labeled fault days also trigger that component before correction. Removing `030` for a post-hoc sensitivity still leaves R2 931/14,927 apparent FAs vs Adaptive 919/14,927, a 1.29% relative improvement. Changing the dT cutoff alone cannot fix the much larger measurement-validity problem.

## Repeat/label audit

The independent identity-stripped minute-byte digest audit confirms that `005`/`068` (527,040 rows) and `054`/`065` (583,200 rows) are exact copies except ID. The prior summary-duplicate exclusions are justified by data. Re-extracting `002`/`067` confirms exact daily byte hashes on all 709 overlapping dates (1,020,960 minute records), including both physical-only columns and complete records with ID removed. `054`/`065` differ on one engineer-added label despite identical sensor/controller records. `002`/`067` have four engineer label disagreements on the common physical traces, all (0,0) on retained `002` and (0,1) on excluded `067`; all five disputed days are missed by every rule. Taking a positive-label union across the duplicates changes the normal/fault denominators to 17,907/2,396 (engineer-added 1,371) and no hit counts, leaving the main conclusion unchanged. The original flags agree on overlapping duplicate observations. Unreported site identity and disjoint time spans remain uncheckable, and these are repeated traces rather than 25 proven independent households.

The ancillary exact duplicate audits used 19,868,204 + 22,594,714 bytes of public archive ranges; aggregate sensor-file transfer with the primary run was 393,212,452 bytes. Raw CSVs were removed after each extraction. SHA-256 identity-stripped witnesses for `005`/`068`: `6dfd174a406fb67d54c25f0889ed4001de1754ed34dd23fd009f92a470f39b9b`; `054`/`065`: `8d53b000df82d993a9a3ddb12f0f2e951aa394f11c0fe68cbe09d4d6886cdc36`.

## Reproduce

For a clean checkout, use the two public files from [Zenodo v2](https://zenodo.org/records/25322190). The [offline replay](pasts_calibration_replay.py) reads the ZIP directly, rebuilds development signatures and target predictions, and recomputes the four rules from the daily features before counting outcomes. It verifies the archive checksum. The frozen daily artifact passed the independent flag check for all 26 targets. The local ZIP reader was tested on a known day. The complete archive was accessed by member ranges in the original experiment.

```sh
python3 -B projects/building-energy/pasts_calibration_replay.py --zip PaSTS.zip --reann reannotations.csv
```

From the repository root, with Python 3.10+ (stdlib only). `workspace/agy/swarm_building_energy` contains the earlier central-directory metadata, label CSV and development summary JSONs. The new workspace artifact contains label-free daily features and predictions, plus the complete offline evaluation and secondary descriptive report. It contains no raw sensor records. Offline evaluation of the saved artifact reproduced byte-for-byte in 0.99 s.

```sh
prior=workspace/agy/swarm_building_energy
run=workspace/codex/dec22_solar
python3 -B projects/building-energy/pasts_calibration.py evaluate \
  --pred "$run/predictions.json" --reann "$prior/pasts_sample/reannotations.csv" \
  --dev "$prior/pasts_orig5_data.json" "$prior/pasts_oos12_data.json"
python3 -B projects/building-energy/pasts_calibration_replay.py --pred "$run/predictions.json" \
  --reann "$prior/pasts_sample/reannotations.csv" --dev "$prior/pasts_orig5_data.json" "$prior/pasts_oos12_data.json"
```

Regenerate predictions from public Zenodo (range transfer as above) before opening target labels for the distinct prospective phase. System CA path shown for this host; use a trusted OS CA bundle if the default fails.

```sh
SSL_CERT_FILE=/etc/ssl/cert.pem python3 -B projects/building-energy/pasts_calibration.py predict \
  --archive "$prior/pasts_v2_cd.json" --reann "$prior/pasts_sample/reannotations.csv" \
  --out /tmp/pasts_predictions_new.json
SSL_CERT_FILE=/etc/ssl/cert.pem python3 -B projects/building-energy/pasts_calibration_duplicates.py \
  --archive "$prior/pasts_v2_cd.json" --known005 "$prior/pasts_sample/system005.csv"
SSL_CERT_FILE=/etc/ssl/cert.pem python3 -B projects/building-energy/pasts_calibration_duplicates.py \
  --archive "$prior/pasts_v2_cd.json" --overlap-only
```

**Next test.** Before further temperature threshold tuning, verify TW zero-code semantics against instrument/configuration records or an independently documented installation, and distinguish data-quality warnings from physical system faults. Require verified healthy calibration periods or external temperature/flow checks for offset correction. The available v2 test systems have been inspected, so another PaSTS subdivision would no longer validate changes prospectively. Keep measured heat/energy and independent incident records as requirements for validating the unchanged NIST exchanger approach. This result is an AI data check and gives no verified service adoption, repair benefit or emissions impact.
