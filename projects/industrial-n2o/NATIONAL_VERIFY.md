# The national range stands after correction: its furnace case was not the most favorable one

25 December 2026. Second AI check, without independent review.

Checked: [NATIONAL.md](NATIONAL.md) and [`national.py`](national.py). Nothing has been sent to anyone. **The A and B rows did not change. Row C did:** release in 2025 falls from 255–392 to 213–346 kt, and in 2024 from 347–459 to 307–414.

| Claim | Verdict | Evidence |
|---|---|---|
| Chongqing capacity 1,355 kt, utilisation 94.96% and 100.76% | Confirmed | Huafon annual reports for 2024 (p. 18) and 2025 (p. 12), saved copies |
| Unit of 46.2 kt | Not reread | Confirmed in [TREATMENT_VERIFY.md](TREATMENT_VERIFY.md) |
| B: two units, 70–92 kt | Narrowed | The low takes a district figure, read only in search results, for one unit; [TREATMENT.md](TREATMENT.md) uses the appraised size for both |
| C is "most favorable" | Corrected | It counted one older unit; TREATMENT.md's 87% top counts two. Now 302–353 kt |
| Credited tonnes and method | Confirmed | [`china_adipic.csv`](china_adipic.csv), [`china_adipic.py`](china_adipic.py) |
| Start dates; line capacities 203, 162, 160 kt | Confirmed | Saved project data reports |
| Pace since start date | Narrowed | It applies the later rate to test running (Shenma: 15 months), so B's 2024 low is not a floor |
| A bounds release from above | Narrowed | Only credited tonnes are verified. Chongqing's 46 kt assumes a full year's running |
| Growth of 710 kt; no growth treated | Narrowed | Recomputed. With 2023 at 2.53 Mt it gives 199 kt, below the budget's 206–263; at 242 kg, 172 |
| Budget "sits just above B" | Corrected | The ranges overlap at B's top |
| Recovered gas counted twice or omitted | Confirmed neither | It stays inside "released"; the note now says so at the top |
| Chongqing's share of release | Confirmed | Follows from the script |
| Satellite preprint | Narrowed | Abstract reread through Crossref: 13.6 t an hour, six passes, 14–23%, no operator named. The comparison assumes nothing is destroyed |
| Taiyuan 140 kt; 2019 and 2023 output | Not checked | Search results only |

## Strongest remaining objection

**The range rests on one plant for which no tonnage destroyed is published.** C assumes that furnaces, which nothing shows destroy N₂O, take all gas from all growth since 2019, and that both older units run all year. A and B assume design sizes. Neither end is a measured bound. Unrecorded treatment elsewhere would lower all three readings; idle units would raise them.
