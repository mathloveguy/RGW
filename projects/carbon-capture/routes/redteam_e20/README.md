# Is the $20 verdict wrong? A red team

> **Later findings (1 January 2027):** the lead to look first at coastal ammonia-soda works that buy acid was followed: closed under the study's rules, open only on Porbandar's unpublished acid tonnage and on works not read ([soda works note](../soda_works_e20/README.md)).

**AI model results from desk work, 1 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this.** One AI session attacked the [summary's verdict](../target20/README.md) eight ways; a second model [checked](#independent-check-1-jan-2027-second-ai-session) attacks 2 to 8.

2025 US dollars per net tonne of CO2; alkali counted as the CO2 it could take up. [D] computed, [A] judged, [U] unverified.

## Findings

1. **The $20 verdict held.** No attack produced a documented site at an expected $20.
2. **Rosignano, an Italian soda works ($605), cannot be called the clear cheapest real site** (attack 1).
3. **The 1.06 million t of alkali one works needs for $20 recomputes, but belongs to one set of rules.** Undocumented sharing rules cut it to 216,000 t, or 63,000 t at unusually low site costs. The largest documented acid use is 48,400 t.
4. **The capture-machine floor of about $110 stands.** The red team called it one design's floor; the check does not agree.

## Attack 1: a cheaper real site (not shown; no ranking)

The study had not given the soda brine of Lake Magadi, Kenya, a full expected cost. [Now checked](../magadi_e20/README.md): about $560 (roughly $420-590 across brine cases, uncertain by a factor of two), too close to $605 to rank, and far above $20. The red team's earlier, lower rough figure is withdrawn.

## Attack 2: many works sharing costs (threshold weakened)

Size **each** works needs for an expected $20 in an unlimited pool, at consent odds of 2% full, 10% partial [A] ([`pools.csv`](pools.csv)) [D]:

| Rule, cumulative from the third row | t a year per works | Who would pay or decide; support found |
|---|---:|---|
| As published | 595,000 | a programme organiser; none exists |
| A public body pays outfall monitoring (alone) | 446,000 | taxpayer; none. A transfer, not a saving |
| One rule change covers all works (alone) | 440,000 | lawmaker; none, and these odds were never judged |
| Rule change, public monitoring, no registry fee | 274,000 | both, plus a free register; none |
| Also no permit work per works | 216,000 | against the [reading](../consent_e20/README.md) that each works must change its permit |
| Also low ends of the site costs | 63,000 | favorable ends, not an expected case |

Each needs many works of that size. Some [readings](../alkali_bound/README.md) exceed the last row, but none rests on a documented acid purchase.

## Attack 3: Rosignano's costs paid by others (held)

From $605: refused projects cost nothing, $476; monitoring, staff, method work and registry free, $339; both, $211 ([`rosignano.csv`](rosignano.csv)) [D]. These move costs; they do not remove them.

## Attack 4: the arithmetic (held)

Separate cost code with new draws, sharing the input ranges and fee table, gives $20 at 1.06 million t, $50 at 342,000 t and $100 at 152,000 t ([`threshold_check.csv`](threshold_check.csv)) [D]. About 89% of draws remove nothing.

## Attack 5: liming someone already pays for (held)

Existing liming happens anyway, so it adds no removal. Extra stone at an existing station would count. At $50 a tonne delivered [A], stone alone costs $114 per tonne of CO2 if all dissolves and nothing is lost, and $275 if 55% dissolves and 75% of that takes up CO2 [A]. $20 would need stone at $8.8 or $3.6 delivered, with nothing else to pay ([`liming.csv`](liming.csv)). A Swedish figure suggests applied stone costs far more [U].

## Attack 6: licensed discharges with no acid step (held)

Their uptake already happens. Diluting the water faster could recover calcium carbonate losses: about 12,000-31,000 t a year at a very large soda works [D on A]. Even the 118,000 net t that $20 needs with consent in hand in the [acid case](../alkali_bound/README.md) would take about 894,000 t of alkali this way, more than any sector ceiling found ([`dilution.csv`](dilution.csv)). Not costed.

## Attack 7: the machine floor (held)

The [buy-down note](../buydown_e20/README.md) follows one design for its **learning path**. Its **floor** is not built from that design: it adds energy (the reversible minimum for capture and compression, at 13-40% efficiency), storage, monitoring, and an assumed leftover plant cost of $200-850 per yearly tonne. Middle inputs give $101 and the simulated mean is $112. The ranges are judged and assume bought power and compressed CO2, so it is not a physical limit. With a free plant it is $18-115, mean $48 ([`machine_floor.csv`](machine_floor.csv)). Injection alone does not exclude $20 above about 1 million t a year, so the verdict rests on capture cost.

## Attack 8: excluded by storage class (not settled)

No new check was run. Class B (100-1,000 years) and unproven routes in the summary's table are expected at $85 or more. Iron-salt aerosol has a floor of about $17.5 (class B) but no expected cost and no site. Only measured storage times would settle their class.

## Overall judgment

Judgment, not calculation: the red team puts **about 1%** on a $20 route existing today at a documented site that the study missed or mispriced [A]. It would look for $20 first at large coastal soda-ash works buying acid; none is documented.

Reproduce: `python3 -B redteam_e20.py` (about 10 s; imports the [consent note's](../consent_e20/README.md) scripts). See [`ledger.csv`](ledger.csv), [`sources.csv`](sources.csv).

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** Two runs give identical files. Recomputed by hand: the published pool row (217,000 / (20 x 20,900 - 52,900) = 0.594 million t), refusals free (about $475), net tonnes at 1.06 million t (22,100), liming, one dilution row and the floor's middle sum. The acid quantities behind [48,400 t](../effluent_sites/derived.csv) reproduce it.

**Corrected.**

| Item | First session | Checked | Why |
|---|---|---|---|
| "As published" pool | 599,000 | 595,000, as [published](../consent_e20/thresholds.csv) | it used 60,000 of 200,000 draws and a 2% search tolerance |
| "Public monitoring" rows: that alone; with no fee; class rule; plus permit; low costs | 417,000; 392,000; 244,000; 186,000; 56,000 | 446,000; 419,000; 274,000; 216,000; 63,000 | it also removed the works' own site staff |
| Rosignano, refusals free; both | $454; $200 | $476; $211 | it also forgave consented works that removed nothing |
| Machine floor | one design only | assumption-based, not one design | the note's one-design limit concerns the learning path |
| Attack 8 | $85 lowest | also a $17.5 class B floor | omitted |

**Could not confirm.** The Swedish cost (source not opened). Any public body paying this monitoring, or any rule change for a class of works. Attack 1's check is recorded in the Magadi note. The recomputations share the consent note's inputs and cannot test them.
