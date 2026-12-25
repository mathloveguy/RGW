# All five pycontrails defects hold up, but two effects on warming had to be corrected

25 December 2026. This is a second AI check of the [first AI audit](FINDINGS.md), made to break it before anyone reports it. No independent expert has reviewed either one. Nothing has been sent to the pycontrails authors.

**All five defects are real. We would report all of them, four with a narrower or corrected claim.** We used a new clone at commit `33e42429` and a new environment, and read the code before the first audit's argument. The commit was still the head of the default branch at the end of this check.

| Rank | ID | Verdict | What changed in the claim |
|---|---|---|---|
| 1 | PYC-01 | Confirmed with a narrower claim | The fix is right in method and clearly better for large engines, but not for the CF34 engines of the E190 family |
| 2 | PYC-02 | Confirmed; the size was wrong | The error is about twice as large as stated on shortwave, and about nine times on net forcing |
| 3 | PYC-04 | Confirmed with a narrower claim | Matters mainly to users who load ensemble members one at a time |
| 4 | PYC-03 | Confirmed; a consequence was missing | It also moves recorded altitudes next to the gap |
| 5 | PYC-05 | Confirmed, minor | Mostly a crash |

PYC-01 ranks first because it is in the default path for any weather source. PYC-02 has the larger error per flight, but we know of no operational system that runs pycontrails on GFS. These are model results. They show no measured effect on climate.

## PYC-01: bypass air added to unmixed engines

**Would I stake my name on it? Yes, on the method and for large engines.**

- **The method.** An [EASA project report](https://www.easa.europa.eu/en/downloads/140470/en) (March 2025) describes SCOPE11. Section 4.3 says of the bypass term: "This parameter is set to 0 for unmixed exhaust samples." Section 5.1 repeats it for the exhaust volume. This is a description by other experts; we could not open the original paper.
- **The flag.** The [databank workbook](https://www.easa.europa.eu/en/downloads/131424/en) defines "TF = turbofan, MTF = mixed turbofan". The flags in the package match the current databank for all 884 engines. The flags also separate known cases correctly: V2500 and Trent 700 are `MTF`, CFM56-7 is `TF`.
- **An independent test.** The first reproduction goes through the cruise conversion. We compared at ground level instead, at climb-out and take-off, with smoke number 3 or more. For unmixed engines the released formula gives a median of 9.8 times the measured mass, and 1.1 times without the bypass term. For mixed engines it gives 1.0 times with the term.

**What we narrowed.** For CF34 engines, two errors roughly cancel in the released code. On the CF34-10E2A1, the closest measured relative of the E190 engine, cruise number is 1.36 measured, 1.13 released and 0.55 fixed (10¹⁵ per kg of fuel). So the fix may make the E190, E195, A178, CRJ1 and Q25 less accurate. The family table is in [FINDINGS.md](FINDINGS.md). For the LF507, ALF502, PW2000 and older engines there is no measured relative to test against.

**Effect on warming.** We ran CoCiP on real GFS weather for three days, with corrected radiation and 500 synthetic flights per aircraft type and day at 30–60°N.

| Type | Total energy forcing, released ÷ fixed |
|---|---|
| B772 | 1.47 |
| A333 | 1.47 |
| B764 | 1.47 |
| B734 | 1.65 |

**The released code overstates warming for these types by about half.** The result is one weather model, one humidity adjustment (0.95) and synthetic tracks. The sign of single flights rarely changed (about 3%).

**How much they fly.** The [GAIA inventory](https://doi.org/10.5194/acp-24-725-2024) for 2019–2021 puts 9.4% of flights and 11.2% of flight distance in the group with databank data but no soot measurements. That group includes mixed engines, so it is an upper bound for this defect. The share today is unknown. If those flights form contrails like the rest, the error is at most about 5% of total contrail forcing in the model (our rough estimate: 11% times one half). GAIA itself used an older method and is not affected.

**Residual doubt.** An upstream test comment says that 428 mg/kg for the PW4168A is "consistent" with [Lobo et al. (2015)](https://doi.org/10.1080/02786826.2015.1047012). The fix gives 73. We could not read that paper. The issue text asks the authors about it.

**List of the 41 default types.** Engines in brackets:

- **Boeing and McDonnell Douglas:** B733, B735 (CFM56-3-B1); B734 (CFM56-3C-1); B742, B74S (RB211-524D4); B762 (CF6-80A2); B764, B767 (CF6-80C2B8F); B772, B773 (Trent 892); BLCF (PW4062); DC10 (CF6-50C2); DC85, DC86, DC87 (CFM56-2-C5)
- **Airbus:** A30B (CF6-50C2R); A310 (CF6-80C2A2); A3ST (CF6-80C2A8); A333 (CF6-80E1A2); A345 (Trent 553); A346 (Trent 556)
- **Regional:** A178, E190 (CF34-10E6); E195 (CF34-10E7); CRJ1, Q25 (CF34-3A1); B461, B462, B463 (ALF 502R-5); RJ1H, RJ70, RJ85 (LF507)
- **Military and other:** C17 (PW2040); C5 (CF6-6D); C5M (CF6-80C2A2); E3CF, E6, K35R, KE3 (CFM56-2); IL62 (listed with CF6-50C2); L101 (RB211-22B)

A user who gives a different engine identifier is affected only if that engine is unmixed and has smoke numbers but no soot data. The newest databank (version 32B) adds soot data for the PW4062 under a new identifier, so the BLCF could leave the list after an update.

## PYC-02: GFS radiation averages

**Would I stake my name on it? Yes.** NOAA's index files label both fields as averages at every step we read, including far ahead: hour 123 is "120-123 hour ave fcst". The [half-degree files](https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20260620/00/atmos/gfs.t00z.pgrb2.0p50.f009.idx) do the same. We downloaded the fields with `GFSForecast` itself, and the GRIB label `stepType = avg` survives in its output. Nothing in the documentation warns the user.

**The first audit's forcing figures were wrong, and too small.** Its script `pyc02_compare.py` (since removed from `support/`) passed the cosine of the sun angle in place of the solar constant. This makes the model treat the sun as overhead everywhere. We reproduced its numbers with that mistake (−3.13 against its −3.14 W/m²) and then calculated them with CoCiP's own routine. For three days in June, September and December 2026:

- Shortwave cooling is 22–25% too strong and net forcing 18–22% too low, in the global mean over hours 1–18.
- The sign of the net forcing is wrong over about 12% of the area.
- In full CoCiP runs with 600 synthetic flights per day, total warming was 82%, 34% and 19% too low (December, June, September). The sign was wrong for 20%, 22% and 9% of the 101–152 flights that formed contrails.

These totals depend on a small number of strongly warming flights, so the range is wide. The [longwave error](FINDINGS.md) mostly averages out.

**The patch works.** Our own conversion, written without it, gave the same total forcing. If the first requested hour is in the middle of a 6-hour block, its value is still a longer average; requesting one hour more avoids this.

**Who uses it.** We found no operational system that runs pycontrails on GFS. The Contrails.org API documentation says it uses ECMWF's HRES forecast and ERA5 (read only in search results). Google's contrail forecast also uses ECMWF data (read only in search results). Users without an ECMWF licence are the likely group; how many there are is unknown.

## PYC-04: shared cache files

**Would I stake my name on it? Yes, on the file names and the wrong file being returned.** The plain `ERA5` class includes the product type in its file name, so leaving it out here is an oversight. The options are documented and public. Loading members one at a time into the default folder is a realistic use; loading them all at once is safe. We did not test it with live ECMWF downloads.

## PYC-03: large gaps in flight tracks

**Would I stake my name on it? Yes.** The commit that caused it is titled "Mostly cosmetic changes to Flight". Python's `max` ignored the trailing missing value; `np.max` does not.

**A stronger consequence.** The skipped step also changes recorded points near the gap: by up to 1,060 ft for a 2,000 ft level change, 1,905 ft for 4,000 ft, and 11,900 ft if a climb from 10,000 to 35,000 ft falls inside the gap.

**A weaker one.** Inside the gap, the true altitude is unknown. If the climb could happen at any time, the released mid-level value is no further from the truth on average than the patched one. The reproduction shows that the intended branch is skipped, not that the patched altitude is right. The effect needs 10-second sampling or finer, so coarser tracks are not affected. The share of real tracks affected is unknown.

## PYC-05: humidity scaling on grids

**Would I stake my name on it? Yes, but it is minor.** We confirmed that `ISSR` on a grid crashes with this scaling when there are 1 or 24 time steps, and runs with a wrong result when the number of levels equals the number of times. `Cocip` on flights is not affected.

## Upstream duplicates

- **Commits:** none after the checked commit. The changelog mentions none of the five.
- **Open work:** we fetched the code of 317 pull requests and all branches. None adds the engine type column, the missing-value fix, a GFS conversion, a new cache name or a humidity scaling fix.
- **Issue tracker:** GitHub's issue pages were refused in this session. Web searches found no matching issue, but they return few issue pages. **Someone should search the tracker by hand before posting.**

## How it was checked

- **Run:** each reproduction fails without its patch and passes with it. The unit tests give 1,365 passed and 220 skipped without patches, with each patch alone, and with all five. The style checker passes. No existing test covers the changed behaviour, so passing tests are weak evidence.
- **Quality of the reproductions:** PYC-01, 03, 04 and 05 test the defect itself. PYC-02 builds artificial data on the assumption that the fields are averages; NOAA's files confirm that assumption.
- **Read in full:** the code paths. **Read in part:** the EASA report (summary and sections 4.2 to 5.2), the databank's column descriptions and GAIA's table 1 and engine table.
- **Read only in search results:** the weather sources of Contrails.org and Google.
- **Calculated:** the second check's scripts are in [`support/verify/`](support/verify/). They read downloaded GFS files from relative folders (`gfsd/`, `gfscache/`), which `pyc02_download.py` fills. One unposted issue text per defect is in [`../drafts/`](../drafts/).
- **Unknown:** the SCOPE11 paper's own wording, the Lobo et al. values, current traffic shares, and whether any published result is affected.
