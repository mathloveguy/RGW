# The ReFuelEU hydrogen request survives a second check, but only as "make a voluntary field mandatory"

*Superseded in part by the 26 December checks recorded in [REFUELEU.md](REFUELEU.md) and at the end of [REFUELEU_COMMENT.md](REFUELEU_COMMENT.md): the response count and the response text have changed since this check.*

25 December 2026. Second AI check, no independent expert review. Nothing has been sent. Checks [REFUELEU.md](REFUELEU.md) and [REFUELEU_COMMENT.md](REFUELEU_COMMENT.md).

**The first draft omitted that Commission guidance already invites voluntary H/C reporting, has NEATS use airport values from supplier reports, and gives a default.** This rests on search summaries only.

| Claim | Verdict |
|---|---|
| Art. 10(d), (e), last paragraph; 13(1)(h); 17(6) | CONFIRMED in PE-CONS 29/23: "content of aromatics and naphthalenes by percentage volume and of sulphur by percentage mass"; "Agency and the competent authorities shall have access"; "shall assess possible measures to optimise the fuel content of aviation fuels" |
| Art. 9(2)-(3) only about SAF use | OVERSTATED: 9(3) also covers "other reporting obligations" |
| Regulation not changed since | UNVERIFIED: search shows corrigenda, one (2025) to Art. 9(3), and no amendment to Art. 10 |
| Annex IIIa definitions, Method C, Section 5(4) | CONFIRMED in the 2024 text: "hydrogen per carbon ratio, aromatic content, and the net calorific value"; "(a) Aromatic content: 25 % volume" |
| No H/C default anywhere | WRONG as an implication: guidance gives 13.79 % mass (search only). Later amendments to 2024/2493 not checked |
| Operators and NEATS lack Art. 10 airport data | WRONG as a proposal gap: guidance has NEATS use it (search only) |
| EASA quotation | CONFIRMED, exact; sentence continues "nor are there limits on hydrogen content" |
| D1655 / DEF STAN 91-091 do not require hydrogen | UNVERIFIED: texts not read; EASA's sentence supports it |
| PyNeats f7502fe: hydrogen or H/C, 13.79 default, aromatics unused | CONFIRMED in source: "Aromatics content (not used in calculations)" |
| In scope | CONFIRMED: "misalignments reported with ... the EU Emissions Trading System"; "Further aligning rules" |
| Not already requested | CONFIRMED for 13 responses and three attachments; wider record UNVERIFIED |
| Net forcing "moved in either direction" | CONFIRMED but incomplete: rose in seven of eight pairs at 14.5 % |
| D3343 estimate, D7171 NMR, bias 0.16 % | CONFIRMED in SAMPLE IV D7, Table 7, which also cites Concawe advising against D3343 |

## Changes

- Note: new title, guidance section, stronger counter-argument, narrower claims.
- Comment: discloses voluntary reporting and default; removes the data-access request and "largely not reported"; says net warming usually rose; adds a pre-submission check. Body about 2,400 characters.

## Strongest objection from an official

"Suppliers can already report H/C, NEATS takes airport values where at least 10 % is covered, and the default protects the rest. A new duty in a simplification file needs evidence that voluntary reporting fails." **We have no such evidence.** EASA or the Union database could supply the reporting rate.

## How it was checked

- **Read in the original:** the regulation articles (agreed text), Annex IIIa (2024), call for evidence, EASA note sentence, SAMPLE IV method section, PyNeats code, feedback texts and attachments (attachments by keyword only).
- **Read only in search results:** both guidance documents, corrigenda.
- **Not rerun:** the model runs; stored outputs were compared by eye.
- **Unknown:** voluntary reporting rate, running NEATS version, H/C spread by airport.
