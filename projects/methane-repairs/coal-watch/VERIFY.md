# The baseline reproduces exactly; the fixed test was too lenient and less powerful than stated

25 December 2026. Second AI check, without independent review. Nothing has been sent to anyone.

**The counts hold. The primary test treated two arms that share a window of looks as independent. We [amended it](PREREGISTRATION.md#amendments-before-the-event) before any look in an unfinished window was public.** A 17% stop would now be noticed 1 time in 3, not half the time.

| Claim or item | Result |
|---|---|
| Fresh pull (12:12 UTC) and `build` | `coal_sources.csv` identical |
| Frozen baseline hash, re-frozen from that pull | Same |
| 3,075 plumes, 2,559 rated, 542 sources, 311 on three dates | Same in a separate script |
| 217, of which 181 Shanxi | Same. Great-circle distance gives 543 sources and 216 |
| 3.0 Mt | 2.97 from each pass's largest plume; 2.94 from all plumes |
| 430 kg/h | Correct: the standard defines 273.15 K, 101.325 kPa |
| Power 49% and 93% | Reproduced (45%, 92%) under independent arms; 32% and 77% with the shared window and amended test |
| False positives "4% to 5%" | Wrong: 6% to 9% with the shared window |
| Placebo falls, 9 points China, 30 abroad | Reproduced; the China fall has p = 0.19 |
| Inventory 23.8 Mt | Table 1-12 of the first session's copy; unfccc.int blocked our download |
| Ministry 50 Mt CO₂e | Confirmed; no warming factor stated |
| Tenghui flows | Confirmed |

**Also changed.** The "doubtful" rule, deciding run, fallback and definitions are now explicit, with a new sensitivity guard. The interval keeps both arms of a cell together. The headline says "repeatedly", not "often": 99 of the 217 reach 430 kg/h on fewer than half their clear looks. Comparisons and data terms are qualified.

**Looked elsewhere?** Fewer looks cannot by themselves create a fall, since the outcome is a share of looks. A change in sensitivity can; the screen, control and guard only partly cover it.

**Data terms.** The catalogue says `proprietary` and links to terms we could not open. Credit "Data provided by Carbon Mapper, Inc.", keep use non-commercial and pass the terms on. **Whether redistributing derived source lists is allowed without agreement is unconfirmed.**

**Still ambiguous or unhandled**

- Venting moved beyond 300 m, or Chinese plumes no longer published, would look like a fall.
- 350 of 1,117 Tanager scenes in the listing record cloud as exactly 25%, the threshold. A change in that convention would change which looks count.
- `cm:pod` is not documented by Carbon Mapper.
- The new simulation's high-share, stop and weather settings are assumed, not fitted.
- Selecting on three dates from a longer history differs between the main and placebo lists; its effect on turnover is unknown.

**Strongest counter-argument to the amendment.** The amender had seen the dry run, where p moved from 0.37 to 0.30. The change rests on the simulation, and the old p is still printed.

## How it was checked

- **Read in full:** the first note, test and code.
- **Read in part:** the standard, ministry answers and Tenghui study.
- **Read only in search results:** wording of the terms.
- **Calculated:** [`coal_watch.py`](coal_watch.py) for pull, build, test and power; clustering and counts again in a separate script. Great-circle and power scripts were scratch work and are not saved.
- **Unknown:** what nearly all sources are.
