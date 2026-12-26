# Which ten well records should a technician review?

Use [Well records](../pilot/Methane-Bid.html) on an offline computer. Start with the [example](../pilot/well-example.csv). Enter initial readings only, one common local clock and standard volume basis, no calibration, header totals or adjustment repeats. Use simple alphanumeric IDs with optional hyphens or underscores, timestamps like 2026-05-01T12:30, whole gas flow in scfm and methane in percent.

Multiply flow by methane fraction at each reading. Take the first observation per month. Require five consecutive months, including month 4 for context. Rank positive drops from the median in months 1–3 to month 5. Review the instrument log, existing work orders and site-wide changes first. A flag cannot diagnose a fault, authorize field work or estimate avoided emissions.

## Historical checks at Emerald Park, Wisconsin

Each month select ten records, then look up the same wells in the next month. The score sums positive gaps below the same three-month reference. Missing next readings earn zero. Divide by the sum of all eligible gaps in that month, then average monthly fractions. Give both methods the same wells and review budget. The baseline picks the ten largest historical medians.

| Next reading months | Initial readings in source panel | Comparisons | Largest flows | Latest drops | Drop rule wins |
|---|---:|---:|---:|---:|---:|
| Jun 2023 – Jun 2024, development | 1,813 | 13 | 36.72% | 44.08% | 11 |
| Jun 2021 – Dec 2022, separate earlier period | 2,956 | 19 | 51.94% | 54.55% | 11 |

[All monthly comparisons](comparison.csv) · [Alternative rules](summary.csv) · [Monthly detail](replay.csv). The median rather than first reading within a month gives 44.58% versus 36.79% during development. Requiring two consecutive drops by taking their smaller value gives 38.71%. The chosen rule was fixed before testing earlier files. The 32 periods overlap within one landfill. Unobserved months between panels are excluded. No independent site test or financial interpretation. The common reference in the score and the rule favors persistent shortfalls. Equipment retirement, interference and meter changes can all create them.

**Compare to separate maintenance logs.** Across the 2022 and 2023 annual logs, 85 of 103 entries matched one eligible meter by label and month. Of 240 possible reviews, the ten largest drops per month anticipated 15 logged repairs the next month, compared with 11 for largest historical flows, 11 for largest declines from month 4 to 5 and 9.51 expected under random selection. In 2023 alone it was 5 versus 3, 5 and 5.55. Do not assume a work order is preventable or that other records are false alarms. Some labels omit revision suffixes. The [test](maintenance.py) removes prefixes and leading zeros, keeps suffixes and drops ambiguous or missing matches. [Results](maintenance.csv) include months with no logged work.

**Next test.** At a different site, freeze the list before the next reading. Record the usual planner's ten choices without revealing this ranking. Compare confirmed, previously unscheduled recoverable faults per paid hour, including repeat visits. Stop if the list only finds known work. Verify additional paid energy and lower total emissions separately with the [paired protocol](../validation/).

## Reproduce

Python 3.10+, Poppler pdftotext and Node 18+. The [extractor](extract.py) checks four report digests. The first gas tables are on PDF pages 102–137, 93–120, 83–112 and 15–29 respectively. Exclude ADJ follow-ups, calibration records, EPLBLWIN, EPLBLOUT and EPLLCO54, three rows missing flow or methane in 2021, and repeated appendices. The 2022 and 2023 maintenance records are on pages 90–91 and 80–81. Keep raw files and well identifiers local.

```sh
work=$(mktemp -d)
curl -fsSL 'https://cms3.revize.com/revize/muskegowi/Migration/Documents/Departments/Public%20Works/Refuse%20and%20Recycling/Emerald%20Park%20Landfill/End%20of%20Year%20Reports/EPL_Annual%20Report%202021.pdf' -o "$work/21.pdf"
curl -fsSL 'https://cms3.revize.com/revize/muskegowi/Migration/Documents/Departments/Public%20Works/Refuse%20and%20Recycling/Emerald%20Park%20Landfill/End%20of%20Year%20Reports/EPL_Annual%20Report%202022.pdf' -o "$work/22.pdf"
curl -fsSL 'https://cms3.revize.com/revize/muskegowi/Departments/Landfill/Reports/2023/EPL_Annual%20Report%202023.pdf' -o "$work/23.pdf"
curl -fsSL 'https://cms3.revize.com/revize/muskegowisconsin/Departments/Landfill/Reports/2024/EPL_SA%20Monitoring%20Rpt.%20Jan-Jun%202024.pdf' -o "$work/24.pdf"
python3 -B extract.py "$work/21.pdf" "$work/22.pdf" "$work/past.csv"
python3 -B extract.py "$work/23.pdf" "$work/24.pdf" "$work/recent.csv"
python3 -B replay.py "$work/recent.csv" > replay.csv
python3 -B summary.py > summary.csv
python3 -B compare.py "$work/past.csv" "$work/recent.csv" > comparison.csv
python3 -B maintenance.py "$work/past.csv" "$work/recent.csv" "$work/22.pdf" "$work/23.pdf" > maintenance.csv
python3 -B rank.py ../pilot/well-example.csv 2026-05 "$work/ranked.csv" --visits 3
```

[compare.py](compare.py) requires the browser and Python implementations to agree on all ten records at all 32 cutoffs. In the sensitivity analysis a fixed review budget can include nonpositive drops. The deployed tool returns positive drops only. All primary sets had ten positive drops.
