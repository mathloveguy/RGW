# Do U.S. Tanager Persistence and Super-Emitter Findings Generalize Globally?

**P2 · International Exact-STAC & Climate TRACE Audit (`international.py`).** Extending [`RECORDS.md`](RECORDS.md) and [`ABATEMENT.md`](ABATEMENT.md) beyond the United States, this note tests whether three core U.S. results replicate across Carbon Mapper's global Tanager-1 catalog (`20,166` unique CH₄ plumes across `122` countries, `2024-09-19` to `2026-11-19`), exact rotated STAC swath polygons (`l2b-ch4-mfa-v3..v3g`, `cloud < 25%`, `d0 ≤ 2026-08-31`, `end ≤ 2026-11-11`) across **`21` non-U.S. regional benchmark boxes** on five continents, and **Climate TRACE v6** asset registries (`CC BY 4.0`) with 20-trial shifted-coordinate controls.

*Key headline findings (aggregate statistics only; no new facilities named, no avoided emissions inferred):*
1. **The ~57% Coal + Landfill recurring flux share is NOT a U.S. artifact — and rises to 75–78% outside Turkmenistan:** On the identical `≤2026-11-16` snapshot, `150 m` Coal + Landfill share is **`57.3%`** (`19,951` plumes; `33` added retroactively since `RECORDS.md`'s `19,918`), matching **`57.2%`** through `2026-11-19` (`59.5%` imputed; `61.3%` facility scale). **U.S. only (`58.3%`)** and **Non-U.S. only (`57.0%`; `61.1%` facility, `63.6%` imputed)** are nearly identical. Leave-one-country-out reveals two global counterweights: **dropping Turkmenistan (`99.7%` O&G)** raises global Coal+Landfill to **`75.4%`** (`77.8%` facility; **`92.5%`** on pooled non-U.S. exact-STAC pass-normalized flux), whereas **dropping China (`95.0%` Coal)** lowers it to **`46.4%`** (`52.4%` facility).
2. **Facility-level persistence jumps replicate everywhere outside the U.S.:**
   - **Landfills (`6A`, 8 non-U.S. boxes across India, Brazil, Spain, Mexico, Argentina, South Africa, Australia):** `150 m` next-clear-pass recurrence is **`21.9%`** (`48/219`, `95% CI [16.9, 27.9%]`, `BF ≤ 1.28×` — virtually identical to U.S. **`22.1%`**!), jumping **`+63.8 pp`** to **`85.7%`** (`42/49`, `[73.3, 92.9%]`, `BF ≤ 7.00×`) at `2 km` — and **`83.3%`** (`25/30`, `Dumpsite 85.7%` vs. `Sanitary Landfill 77.8%`) on unique **Climate TRACE-matched** facilities.
   - **Coal (`1B1a`, 6 boxes across Australia, Poland, China, Russia, Kazakhstan):** `150 m` recurrence is **`53.0%`** (`274/517`, `[48.7, 57.3%]`, `BF ≤ 2.13×`), jumping **`+34.0 pp`** to **`87.0%`** (`47/54`, `[75.6, 93.6%]`, `any = 98.1%`, `BF ≤ 7.71×`) at `15 km`. Matching against Climate TRACE v6 (`97.4–100.0%` vs. `10.6–42.7%` 50 km shifted controls) confirms **underground mines drive persistence**: **`58.2%`** (`255/438`, `150 m`) / **`77.8%`** (`130/167`, mine-level) vs. surface mines **`24.0%`** (`18/75`) / **`44.4%`** (`12/27`; `150 m` Fisher $p = 3.64\times 10^{-8}$; mine-level Fisher $p = 7.07\times 10^{-4}$).
3. **Genuine falsification / regional difference on non-U.S. Oil & Gas (`1B2`):** U.S. Permian's `11.6%–12.0%` O&G intermittency does **NOT** generalize unchanged to chronic unmitigated non-U.S. oil and gas fields. Both **Turkmenistan west** (`84/319 =` **`26.3%`**, `[21.8, 31.4%]`, `E[q_next] = 475.3 kg/h`, $p = 7.22\times 10^{-9}$ vs. U.S. `1B2`) and **non-U.S. O&G ex-Turkmenistan** (`Algeria`, `Kazakhstan`, `India Assam & Gujarat`: `59/215 =` **`27.4%`**, `[21.9, 33.8%]`, `E[q_next] = 162.5 kg/h`, $p = 1.10\times 10^{-7}$) recur **`2.2–2.3×` more often** than U.S. `1B2` (resembling U.S. fixed midstream `W-PROC` at `27.3%`). Even so, on pooled non-U.S. exact-STAC pass-normalized continuing flux (`616.43 t/h`), **Coal + Landfills still carry `69.7%` (`70.9%` imputed)** — and **`92.5%` (`92.6%` imputed)** excluding Turkmenistan.

*This is an AI-assisted empirical analysis of public satellite and third-party asset catalogs without independent remote-sensing re-retrieval, ground inspection, or expert review. Results reflect Tanager-1's opportunistic tasking footprint rather than a uniformly sampled global inventory.*

---

## 1. Global Catalog, U.S. vs. Non-U.S., and Leave-One-Country-Out Checks

All `20,166` rows (`4,311` U.S., `15,855` non-U.S.; `0` duplicate `plume_id`s) span `2024-09-19` to `2026-11-19`. Blank/zero `emission_auto` missingness is similar across U.S. and non-U.S. plumes: Coal `16.1%` vs. `20.8%` (median `1,037` vs. `953 kg/h`), Landfills `28.9%` vs. `30.8%` (`656` vs. `805 kg/h`), O&G `16.3%` vs. `18.2%` (`542` vs. `696 kg/h`).

### Table 1. Raw Global `post-d0` Recurring Flux Share (`Coal + Landfill` Sensitivity)

| Subset | `150 m` `post-d0` (`t/h`) | `150 m` Coal / LF / O&G (`%`) | `150 m` **C+L** (zero / imp.) | Facility **C+L** (zero / imp.) |
|---|---:|---|---:|---:|
| Global (`≤2026-11-19`, `20,166` plumes) | 11,069.2 | 32.0% / 25.1% / 41.8% | **57.2%** / 59.5% | **61.3%** / 63.6% |
| Global (`≤2026-11-16` snapshot, `19,951` plumes)\* | 10,964.2 | 32.3% / 25.0% / 41.6% | **57.3%** / 59.6% | **61.5%** / 63.8% |
| **U.S. only** (`4,311` plumes) | 1,149.3 | 29.7% / 28.6% / 39.3% | **58.3%** / 58.3% | **62.9%** / 63.6% |
| **Non-U.S. only** (`15,855` plumes) | 9,919.9 | 32.3% / 24.7% / 42.1% | **57.0%** / 59.6% | **61.1%** / 63.6% |
| Global **ex-Turkmenistan** | 8,395.8 | 42.2% / 33.1% / 23.3% | **75.4%** / 76.3% | **77.8%** / 78.8% |
| Global **ex-China** | 8,711.1 | 15.0% / 31.4% / 52.4% | **46.4%** / 49.6% | **52.4%** / 55.6% |
| Global **ex-TKM & ex-China** | 6,037.6 | 21.6% / 45.3% / 31.4% | **66.9%** / 68.7% | **71.3%** / 73.0% |
| Global **ex-Russia** / **ex-India** / **ex-Brazil** | — | — | 55.9% / 56.6% / 56.2% | 60.1% / 60.8% / 60.1% |

*\*`RECORDS.md` cited `19,918` plumes through `2026-11-16`; Carbon Mapper added `33` plumes retroactively between Dec 17 and Dec 20, leaving the `57.3%` share unchanged to 0.1 pp.*

Regional breakdown confirms stark structural specialization:
- **Coal-dominated:** China (`95.0%` Coal, `2,358.2 t/h`), Australia (`82.2%`, `245.0 t/h`), Russia & Caspian ex-TKM (`59.7%`, `937.9 t/h`), EU-27 (`57.1%` Coal + `42.9%` LF = **`100.0%`**, `303.6 t/h`).
- **Landfill-dominated:** Latin America (`68.2%` LF, `1,495.2 t/h`), South Asia (`66.9%` LF, `611.1 t/h`), South Africa (`50.9%` LF, `48.5 t/h`), Rest of World (`91.0%` LF, `446.7 t/h`).
- **O&G-dominated:** Turkmenistan (`99.7%` O&G, `2,673.5 t/h` — **24.2%** of the entire world's raw `post-d0` flux from one country!), MENA incl. Türkiye (`53.2%` O&G, `45.2%` LF, `800.2 t/h`).
- **Revisit-bias diagnostic (`150 m`, global):** Coal vents are detected on more unique days (`62.2%` recurring, mean `3.63` days, `73.9%` of total flux is `post-d0`, `4,636 kg/h` `post-d0` per recurring cluster) than Landfills (`46.8%` recurring, `2.15` days, `55.4%`, `2,105 kg/h`) or O&G (`31.8%` recurring, `1.92` days, `52.0%`, `3,136 kg/h`). That is why exact STAC pass-normalized scoring (§2) is essential.

---

## 2. Exact STAC Swath-Polygon Scoring (`21` Non-U.S. Regional Boxes)

Every cluster uses **exact rotated STAC swath polygons** (`l2b-ch4-mfa-v3..v3g`, `cloud < 25%`, `d0 ≤ 2026-08-31`, `end ≤ 2026-11-11`), matching [`triage.py`](triage.py) and [`records.py`](records.py). Facility-level coverage counts any pass intersecting at least one component `150 m` point in the cluster.

### Table 2a. Pooled Non-U.S. vs. U.S. Benchmark (`RECORDS.md`) — Exact STAC Next Clear Pass

| Sector & Scale | Non-U.S. `k/n` (`%`, 95% Wilson CI) | Non-U.S. `BF ≤` | All Later (`%`) | Med Gap / `POD50` | `E[q_next]` (`kg/h`, z/i) | U.S. Ref (`RECORDS.md`) |
|---|---:|---:|---:|---:|---:|---:|
| **Coal (`1B1a`) · `150 m`** | **274/517 (53.0%**, 48.7–57.3%) | 2.13× | 47.9% | 103 d / 556 kg/h | 772.7 / 854.4 | 67.2% (`41/61`) |
| ↳ *Coal · Facility `15 km`* | **47/54 (87.0%**, 75.6–93.6%, **`+34.0 pp`**) | **7.71×** | **88.8%** | (`any`: 98.1%) | — | 88.2–100.0% |
| **Landfills (`6A`) · `150 m`** | **48/219 (21.9%**, 16.9–27.9%) | 1.28× | 21.4% | 103 d / 216 kg/h | 138.7 / 188.3 | **22.1%** (`71/321`) |
| ↳ *Landfills · Facility `2 km`* | **42/49 (85.7%**, 73.3–92.9%, **`+63.8 pp`**) | **7.00×** | **82.2%** | (`any`: 89.8%) | — | **78.5%** (`84/107`) |
| **O&G (`1B2`) · `150 m` (all 5)** | **143/534 (26.8%**, 23.2–30.7%) | 1.37× | 28.0% | 168 d / 519 kg/h | 349.4 / 370.9 | **12.0%** (`111/922`) |
| ↳ *O&G · `500 m`* | **138/393 (35.1%**, 30.6–40.0%, `+8.3 pp`) | 1.54× | 36.9% | (`any`: 45.0%) | — | — |
| ↳ *O&G · `2 km` control* | 103/222 (46.4%, 40.0–53.0%, `+19.6 pp`)\* | — | 51.8% | — | — | 18.2% (`Permian`) |
| **O&G · Turkmenistan west** (`150 m`) | **84/319 (26.3%**, 21.8–31.4%) | 1.36× | 26.2% | 182 d / 674 kg/h | **475.3** | `11.6%` (`Permian`) |
| **O&G · Non-U.S. ex-TKM** (`150 m`) | **59/215 (27.4%**, 21.9–33.8%) | 1.38× | — | — | 162.5 | `27.3%` (`W-PROC`) |

*\*At `2 km`, dense non-U.S. O&G fields (Turkmenistan west, Assam) merge adjacent pads (`+19.6 pp`), still far smaller than the `+63.8 pp` landfill jump. Pooled non-U.S. exact-STAC continuing flux (`150 m`, `616.43 t/h` zero-fill / `681.00 t/h` imputed) is **`64.8%` Coal + `4.9%` Landfill = `69.7%`** (`70.9%` imputed) vs. `30.3%` O&G — and **`92.5%` (`92.6%` imputed)** excluding Turkmenistan (`464.81 t/h`).*

### Table 2b. Box-Level Exact-STAC Persistence (`20` Scored Non-U.S. Boxes; `ven_east` Had `0` Clear Scenes `<25%` Cloud)

| Box (Country · Sector) | Clear Scenes | `150 m` `k/n` (`%`, 95% CI) | Med Gap / `POD50` | All Later (`%`) | Facility Radius `k/n` (`%`) |
|---|---:|---:|---:|---:|---:|
| `aus_bowen` (AUS · Coal) | 23 | 10/19 (52.6%, 31.7–72.7%) | 353 d / 342 | 54.3% | **5/5 (100.0%)** |
| `aus_nsw` (AUS · Coal) | 22 | 18/40 (45.0%, 30.7–60.2%) | 83 d / 291 | 32.4% | **7/7 (100.0%)** |
| `pol_silesia` (POL · Coal) | 9 | 18/30 (60.0%, 42.3–75.4%) | 35 d / 894 | 57.6% | **4/4 (100.0%)** |
| `chn_shanxi` (CHN · Coal) | 36 | 152/248 (61.3%, 55.1–67.1%) | 117 d / 814 | 56.2% | **19/22 (86.4%)** |
| `rus_kuzbass` (RUS · Coal) | 34 | 72/167 (43.1%, 35.8–50.7%) | 86 d / 498 | 34.1% | **11/14 (78.6%)** |
| `kaz_karaganda` (KAZ · Coal) | 8 | 4/13 (30.8%, 12.7–57.6%) | 264 d / 571 | 39.5% | 1/2 (50.0%) |
| `ind_delhi` (IND · LF) | 12 | 7/21 (33.3%, 17.2–54.6%) | 99 d / 350 | 31.1% | **6/6 (100.0%)** |
| `ind_mumbai` (IND · LF) | 6 | 9/26 (34.6%, 19.4–53.8%) | 199 d / 159 | 29.6% | **8/10 (80.0%)** |
| `bra_sp` (BRA · LF) | 7 | 1/14 (7.1%, 1.3–31.5%) | 94 d / 125 | 22.2% | **2/2 (100.0%)** |
| `bra_rio` (BRA · LF) | 5 | 2/13 (15.4%, 4.3–42.2%) | 236 d / 479 | 25.0% | **3/4 (75.0%)** |
| `esp_madrid` (ESP · LF) | 13 | 4/28 (14.3%, 5.7–31.5%) | 49 d / 166 | 16.5% | **3/3 (100.0%)** |
| `mex_cdmx` (MEX · LF) | 6 | 7/15 (46.7%, 24.8–69.9%) | 388 d / 216 | 46.7% | **6/6 (100.0%)** |
| `arg_baires` (ARG · LF) | 10 | 7/63 (11.1%, 5.5–21.2%) | 77 d / 283 | 15.4% | **5/5 (100.0%)** |
| `zaf_gauteng` (ZAF · LF) | 13 | 10/32 (31.2%, 18.0–48.6%) | 84 d / 296 | 22.2% | **8/11 (72.7%)** |
| `aus_melb` (AUS · LF) | 7 | 1/7 (14.3%, 2.6–51.3%) | 61 d / 939 | 7.1% | 1/2 (50.0%) |
| `tkm_west` (TKM · O&G) | 20 | 84/319 (26.3%, 21.8–31.4%) | 182 d / 674 | 26.2% | 79/203 (38.9%) |
| `dza_hassi` (DZA · O&G) | 26 | 22/94 (23.4%, 16.0–32.9%) | 119 d / 158 | 27.1% | 21/89 (23.6%) |
| `kaz_mangystau` (KAZ · O&G) | 12 | 8/39 (20.5%, 10.8–35.5%) | 371 d / 561 | 25.6% | 10/35 (28.6%) |
| `ind_assam` (IND · O&G) | 8 | 16/46 (34.8%, 22.7–49.2%) | 178 d / 262 | 31.4% | 16/33 (48.5%) |
| `ind_gujarat` (IND · O&G) | 31 | 13/36 (36.1%, 22.5–52.4%) | 136 d / 310 | 39.0% | 12/33 (36.4%) |

*Key significance tests (Fisher exact, two-sided):* Turkmenistan O&G vs. U.S. `1B2` (`111/922`): **$p = 7.22\times 10^{-9}$**; non-U.S. O&G ex-TKM vs. U.S. `1B2`: **$p = 1.10\times 10^{-7}$**; non-U.S. Coal vs. ex-TKM O&G: **$p = 1.62\times 10^{-10}$**; non-U.S. `150 m` LF vs. ex-TKM O&G: $p = 0.220$ (only separating decisively at the **`2 km` facility scale**: `85.7%` vs. `35.1%` `500 m` O&G!). Gap stratification confirms Coal (`54.9% / 59.0% / 50.6%` at `≤14 / 15–60 / >60 d`) and Turkmenistan O&G (`45.5% / 26.9% / 25.5%`) stay persistently elevated even beyond `60` days, whereas ex-TKM O&G drops from `41.7–47.5%` (`≤60 d`) to `19.9%` (`>60 d`).

---

## 3. Climate TRACE v6 Registry Matching & Shifted-Coordinate Controls (`CC BY 4.0`)

Random shifted-coordinate controls (`20` trials, uniform azimuth: `50 km` shift for `≤15 km` coal matching, `5.5 km` shift for `≤2 km` landfill matching) confirm strong spatial specificity in every country:
- **Coal (`≤15 km` vs. `50 km` control):** AUS `97/97 (100.0%)` vs. `24.6%` ctrl; POL `37/38 (97.4%)` vs. `24.9%`; CHN `345/345 (100.0%)` vs. `36.7%`; RUS `201/201 (100.0%)` vs. `42.7%`; KAZ `16/16 (100.0%)` vs. `10.6%`.
  - **Underground vs. Surface split:** At `150 m`, **Underground** mines recur **`58.2%` (`255/438`, `51.8%` all later)** vs. **Surface** mines **`24.0%` (`18/75`, `19.8%` all later)** (Fisher **$p = 3.64\times 10^{-8}$**). At the **unique Climate TRACE mine level**, Underground mines recur **`77.8%` (`130/167`, `74.1%` all later)** vs. Surface **`44.4%` (`12/27`, `47.8%` all later; Fisher $p = 7.07\times 10^{-4}$)** (overall **`73.3%`, `143/195`, `BF ≤ 3.75×`**; `195` scored CT asset IDs exceed the `54` `15 km` geographic clusters in Table 2b because multiple CT asset IDs sit within `15 km` of vents, so nearest-asset matching splits chaining `15 km` clusters).
- **Solid Waste (`≤2 km` vs. `5.5 km` control):** IND `41/58 (70.7%)` vs. `7.2%` ctrl; BRA `39/66 (59.1%)` vs. `2.8%`; ESP `26/33 (78.8%)` vs. `0.9%`; MEX `36/60 (60.0%)` vs. `4.8%`; ARG `61/65 (93.8%)` vs. `0.2%`; ZAF `14/36 (38.9%)` vs. `3.8%`; AUS `3/12 (25.0%)` vs. `0.0%`.
  - **Dumpsite vs. Sanitary Landfill:** At `150 m`, `Dumpsite` (`19/67 = 28.4%`, `31.5%` all later) exceeds `Sanitary Landfill` (`10/89 = 11.2%`, `16.5%` all later; Fisher $p = 0.0117$), consistent with larger uncollected working faces/dumps. At the **unique Climate TRACE facility level (`≤2 km`)**, **both** converge to high persistence: **`Dumpsite` `18/21 (85.7%)`** and **`Sanitary Landfill` `7/9 (77.8%)`** (Fisher $p = 0.622$, small `n`; combined **`25/30 = 83.3%`, `[66.4, 92.7%]`, `BF ≤ 6.00×`, `87.6%` all later**)! Thus EU/Argentine/Brazilian sanitary landfills (like `89.7%` LFG-equipped U.S. landfills) still recur heavily at whole-facility scale even when `150 m` hotspots appear intermittent.

---

## 4. Non-U.S. O&G vs. U.S. Permian Persistence Parity Test (`international_ogs.py`)

To test whether the **`2.2–2.3×`** higher raw recurrence of non-U.S. O&G (`26.3%` `tkm_west`, `27.4%` ex-TKM vs. `10.9%` U.S. Permian CSV-basis) reflects genuine single-source longevity rather than dense-pad merging, longer inter-pass gaps (`168–182 d`), or higher `POD50` thresholds (`519–674 kg/h`), [`international_ogs.py`](international_ogs.py) evaluates all six O&G boxes on the **identical `cm_tan_global_plumes.csv` `emission_auto` schema** (`end ≤ 2026-11-11`, `d0 ≤ 2026-08-31`, `cloud < 25%`; U.S. Permian `permian_scenes.json` fetched 20 Dec 2026, `755` scored `1B2` sources, `14.8%` blank `q₀` vs. `22.9%` `tkm_west` and `5.1%` ex-TKM):

### Table 3a. Simultaneous Gap, `POD50`, and Flux-Weighted Controls (`150 m` Next Clear Pass)

| Controlled Subset (`150 m`, CSV-basis) | U.S. Permian | Turkmenistan (`tkm_west`) | Non-U.S. ex-TKM (4 boxes) | Fisher `p` vs. Permian (`TKM` / `ex`) |
|---|---:|---:|---:|---:|
| **All scored** (all `q₀`, all gaps) | `82/755` (`10.9%`) | `84/319` (`26.3%`) | `59/215` (`27.4%`) | `9.79×10⁻¹⁰` / `1.08×10⁻⁸` |
| **Flux ratio `Σq_next/Σq₀`** (`q₀ ≥ 1×POD50_next`, all gaps) | **`7.6%`** (`[4.9, 10.6]%`; imp `8.2%`) | **`26.3%`** (`[13.4, 43.8]%`; imp `27.7%`) | **`19.8%`** (`[11.6, 29.6]%`; imp `22.0%`) | `3.5×` / `2.6×` Permian |
| **`POD50 ≤ 400 kg/h`** (high-sensitivity) | `67/594` (`11.3%`) | `8/31` (`25.8%`) | `40/144` (`27.8%`) | `0.0234` / `2.44×10⁻⁶` |
| **`POD50 > 400 kg/h`** | `15/161` (`9.3%`) | `76/288` (`26.4%`) | `19/71` (`26.8%`) | `8.72×10⁻⁶` / `1.03×10⁻³` |
| **`gap > 180 d`** | `19/241` (`7.9%`) | `39/160` (`24.4%`) | `17/91` (`18.7%`) | — |
| **`gap > 60 d` & `q₀ ≥ 1×POD50_next`** | `33/295` (`11.2%`; **`Σq` `7.0%`**) | `38/156` (`24.4%`; **`Σq` `27.3%`**) | `20/92` (`21.7%`; **`Σq` `16.8%`**) | `3.80×10⁻⁴` / `0.0145` |
| **`gap 15–180 d` & `q₀ ≥ 1×POD50_next`** | `28/269` (`10.4%`) | `20/75` (`26.7%`) | `26/72` (`36.1%`) | `1.02×10⁻³` / `9.36×10⁻⁷` |

### Table 3b. Re-Clustered `50–2,000 m` Excess Over Per-Radius `5 km` Shifted Controls (`20` Trials)

| Radius `r` | Permian raw (`c5k` → **exc**) | `tkm_west` raw (`c5k` → **exc**, `Σq_next/Σq₀`) | Non-U.S. ex-TKM raw (`c5k` → **exc**, `Σq_next/Σq₀`) |
|---:|---:|---:|---:|
| **`50 m`** | `5.6%` (`0.0%` → **`5.6%`**) | `13.8%` (`0.0%` → **`13.8%`**, `12.8%`) | `17.7%` (`0.0%` → **`17.7%`**, `14.3%`) |
| **`150 m`** | `10.9%` (`0.0%` → **`10.8%`**) | `26.3%` (`0.3%` → **`26.0%`**, `30.2%`) | `27.4%` (`0.1%` → **`27.4%`**, `24.5%`) |
| **`500 m`** | `12.6%` (`0.6%` → **`12.0%`**) | `38.0%` (`3.8%` → **`34.3%`**, `52.8%`) | `31.1%` (`0.7%` → **`30.4%`**, `28.6%`) |
| **`1,000 m`** | `13.4%` (`2.0%` → `11.3%`) | `49.3%` (`8.6%` → `40.6%`, `71.4%`) | `32.8%` (`3.4%` → `29.3%`, `29.8%`) |
| **`2,000 m`** | `17.2%` (`8.3%` → `9.0%`) | `59.2%` (`18.6%` → `40.7%`, `90.6%`) | `40.1%` (`10.6%` → `29.5%`, `36.1%`) |

**Verdict:** The `2.2–2.3×` non-U.S. O&G gap **is genuine single-source longevity, NOT a gap, `POD50`, or pad-density artifact.** Even at `50 m` (`c5k = 0.0%`), `tkm_west` (`13.8%`) and ex-TKM (`17.7%`) recur **`2.5–3.2×`** as often as Permian (`5.6%`); holding `gap > 60 d` and `q₀ ≥ POD50_next` fixed still leaves **`24.4%` / `21.7%`** vs. **`11.2%`** (`Σq_next/Σq₀` **`27.3%` / `16.8%`** vs. **`7.0%`**). At `2,000 m`, however, Turkmenistan's background density (`2–5 km`: `0.05433 plumes/pass·km²`, **`6.0×`** Permian's `0.00904`, vs. `0.01345` ex-TKM) strongly inflates raw recurrence (`59.2%`, `c5k = 18.6%`) and summed flux (`90.6%`), so facility-scale comparisons should stay at `50–500 m`. *Per-box caveats:* `kaz_mangystau` alone is `8/39` (`20.5%`, `p = 0.0712` vs. Permian, median gap `371 d`, `q₀/POD50 = 0.53`), and `tkm_west` `gap > 60 d & POD50 ≤ 400` (`4/26 = 15.4%`, `p = 0.506`) is underpowered.

```bash
python3 -B projects/methane-repairs/international_ogs.py --data-dir <CACHE_DIR> --us-stac-dir <US_STAC_DIR>
```

---

## 5. Sources, Reproduction & Limitations

- **Carbon Mapper Tanager-1 Public Catalog** (non-commercial terms): [`/api/v1/catalog/plume-csv`](https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000) (SHA-256 prefix `b32c273ae77c266d`, `20,166` plumes) and exact STAC v3 swath polygons via `/api/v1/stac/search` (`l2b-ch4-mfa-v3..v3g`).
- **Climate TRACE v6 Asset API** (`CC BY 4.0`, incorporating select third-party inventories noted in [Climate TRACE Terms of Use](https://climatetrace.org/terms-of-use)): `https://api.climatetrace.org/v6/assets` (`coal-mining` & `solid-waste-disposal`; note `oil-and-gas-production` returns only country-level aggregates and is omitted).

```bash
python3 -B projects/methane-repairs/international.py --data-dir <CACHE_DIR> --fetch
```

*Limitations:* (1) Opportunistic Tanager tasking creates uneven scene counts (e.g., `ven_east` returned `199` raw features / `117` deduped scenes, `115` through `2026-11-11`, with `min cloud_cover_pct = 25`, leaving `0` scenes strictly `< 25%` and `19` raw / `10` deduped `< 50%`); `pol_silesia`'s bounding box includes `1` Czechia plume alongside `199` Poland plumes; (2) Climate TRACE `solid-waste-disposal` omits some sites (`Unmatched = 63/219` scored `150 m` hotspots), and `coal-mining` asset centroids represent portals rather than active longwall shafts (`≤15 km` captures multi-shaft mines); (3) higher non-U.S. O&G recurrence (`26–27%`) reflects both chronic field venting and longer median inter-pass gaps (`168–182 d`) / higher `POD50` (`519–674 kg/h`) selecting larger super-emitters; (4) no avoided emissions, verified repairs, or regulatory compliance are inferred.

[Back to methane repairs](README.md)
