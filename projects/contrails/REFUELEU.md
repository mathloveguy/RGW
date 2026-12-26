# ReFuelEU Article 10 does not require the fuel's H/C ratio, although EU non-CO₂ monitoring rules name it: a narrow case for adding it (or hydrogen content) to point (d)

25 December 2026. AI check without independent review. Nothing has been sent or submitted. Unsent draft: [REFUELEU_COMMENT.md](REFUELEU_COMMENT.md). Numbers: [refueleu.py](refueleu.py). Second AI check the same day: [REFUELEU_VERIFY.md](REFUELEU_VERIFY.md).

**The request holds, in a narrower and better-founded form than [EU_WINDOWS.md](../EU_WINDOWS.md) proposed.** Hydrogen content and the hydrogen-to-carbon (H/C) ratio describe the same thing (H/C 1.92 is 13.88 % hydrogen by mass). The monitoring rules already name it as a per-flight property. **A route for it partly exists:** Commission guidance, read only in search results, lets suppliers report H/C voluntarily, has NEATS use airport values from supplier reports, and sets a default of 13.79 %. The request is that suppliers be required to report the H/C ratio or hydrogen content; if the voluntary field exists, that means making it mandatory. **It would not necessarily lower any flight's reported CO₂e**, and it is not a fix for contrails by itself.

## What the two laws and the guidance say

[Regulation (EU) 2023/2405](https://data.consilium.europa.eu/doc/document/PE-29-2023-INIT/en/pdf) (agreed text, PE-CONS 29/23):

- **Article 10(d):** suppliers report "the content of aromatics and naphthalenes by percentage volume and of sulphur by percentage mass" per batch and per Union airport, with "test method applied". Point (e) adds energy content per airport. No hydrogen.
- **Article 10, last paragraph:** the data go to the Union database, to which the Agency and competent authorities have access. Aircraft operators are not named. Article 9(2)–(3) gives operators supplier information for reporting SAF use, and on request for other reporting obligations (a corrigendum of 16 October 2025 to Article 9(3) was seen only in search results); "greenhouse gas scheme" is defined as one that grants benefits for SAF, so it does not clearly cover non-CO₂ monitoring.
- **Article 13(1)(h):** EASA publishes average aromatics, naphthalene and sulphur.
- **Article 17(6):** the Commission "shall assess possible measures to optimise the fuel content of aviation fuels", as part of the first report (due 1 January 2027) or earlier on its own.

Implementing Regulation (EU) 2018/2066, Annex IIIa, inserted by [Implementing Regulation (EU) 2024/2493](https://eur-lex.europa.eu/eli/reg_impl/2024/2493/oj):

- **Section 1:** "flight fuel properties" means, per flight, the **H/C ratio**, aromatic content and net calorific value of the fuel on board.
- **Section 4:** Method C operators monitor them.
- **Section 5(4):** defaults are given for aromatics (25 %), sulphur (0.3 %) and naphthalene (3 %). No default for H/C, hydrogen content or calorific value is in that text.

Commission guidance (**read only in search results; hosts not reachable; check before use**):

- [Article 10 supplier guidance](https://transport.ec.europa.eu/document/download/24d405c0-0db0-47ac-9f64-18cfa210df8a_en?filename=Guidance_document_Reporting_of_aviation_fuel_suppliers_under_Article_10_RFEUA.pdf), version 1.0, November 2025 (a version 1.1 is also listed): energy content and the H/C ratio may be reported voluntarily by the supplier, because of their relevance to EU ETS non-CO₂ reporting.
- [Non-CO₂ data collection guidance](https://climate.ec.europa.eu/document/download/6aec6267-74ff-435a-87c7-92062db7ccb8_en?filename=policy_ets_aviation_gd_mrv_non_co2_mrv_data_collection_guidance_en.pdf), version 2.1, February 2026: default hydrogen content 13.79 % by mass. For 2025 and 2026, where at least 10 % of an airport's fuel has reported data, NEATS takes minimum H/C (and maximum aromatics) per Union airport from Article 10(d) reports; below 10 %, the defaults apply. This bullet rests on search results only. If it is right, the route is stated for two years that will have ended before an amended Article 10 could apply, and taking each airport's minimum means that mandatory reporting could raise reported CO₂e as well as lower it.

**So the public PyNeats code has a default, and both of its branches can read an airport fuel file. Whether the guidance provides the same airport route rests on search results. No duty to supply H/C was found in Article 10.** How many suppliers report it voluntarily is unknown.

## Premise tests

| Question | Answer |
|---|---|
| Already on fuel certificates? | Not as part of the specification, according to a note published by EASA (written by an outside contractor, and not a statement of the agency). The [January 2026 note](https://www.easa.europa.eu/en/downloads/143049/en): hydrogen content "is not currently measured or reported in commercial aviation fuel specifications" |
| In the EASA annual report? | [2026 report](https://www.easa.europa.eu/en/downloads/144166/en): aromatics 15.51 %, naphthalenes 0.72 %, sulphur 0.04 % for 2025. A search of its text found no average for hydrogen content |
| Derivable from Article 10 data? | Not by the usual estimate. ASTM D3343 also uses density and distillation (from memory), which Article 10 does not collect. The [SAMPLE IV D7](https://www.easa.europa.eu/en/downloads/141735/en) report prepared for EASA gives it reproducibility 0.10 % and bias 0.16 % by mass; NMR (D7171) has few laboratories |
| Already proposed? | Not as an amendment, as far as found: not in the [call for evidence](https://ec.europa.eu/info/law/better-regulation/have-your-say/initiatives/19073_en), the texts of its 14 responses or their four attachments (to 26 December); one web search found no such recommendation. The Article 10 guidance is reported (search results only) to invite voluntary H/C. Aligning non-CO₂ monitoring with ReFuelEU was asked in 2024 by Airlines for Europe ([letter](https://ec.europa.eu/info/law/better-regulation/api/download/090166e51011410c)), which also said per-flight fuel testing is not possible. Not checked: the unpublished Article 17 report |

The call, which closes 25 January 2027, is about simplification. It does mention "misalignments reported with … the EU Emissions Trading System" and lists "further aligning rules" with other EU law as a measure. That is the opening for this request.

## What the engine does with it

EUROCONTROL's public [PyNeats](https://github.com/eurocontrol-asu/PyNeats) code; which version the running NEATS uses is unknown.

- Default 13.79 % (`core/neats_default_parameters.py:309-310`, `main` `f7502fe`). `core/neats_fuel.py:81-89` takes hydrogen content, else H/C, else the default.
- Aromatics, sulphur and naphthalene are stored and not used (`docs/explanation/mrv-specification.md:244`).
- **`main`:** for engines with measured soot, pycontrails 0.60.2 applies the correction only above 13.8 % (`models/emissions/nvpm.py`, `_template_saf_reduction`, clipped at zero). Dirtier fuel than the default changes nothing there.
- **`dev`** (`681829f`, `use_meem`): the correction works in both directions and is weaker.
- `main`'s `docs/reference/input-format.md:43` calls `hydrogen_content` a "mass fraction (0–1)", but the code reads percent. `dev` has corrected the text.

Change against 13.79 %, one made-up flight per aircraft in made-up weather:

| Aircraft (engine) | Soot number, 14.1 % (`main` / `dev`) | Soot number, 14.5 % (`main` / `dev`) |
|---|---|---|
| A320 (1IA001) | −35 % / −15 % | −62 % / −32 % |
| B738 (01P11CM116) | −19 % / −11 % | −41 % / −23 % |
| A20N (01P22PW163) | −14 % / −8 % | −30 % / −18 % |
| A333 (4PW067) | −35 % / −15 % | −63 % / −30 % |

On `main` the A320 and A333 soot comes from a model for engines without measured soot; on `dev` this A320 engine gets a constant default.

Contrail energy forcing at 14.5 %, summed over three humidities for each aircraft; each range is across the four aircraft, not across single cases (two AI recomputations of single cases on 26 December agree that single warming cases ran from about 33 % smaller to 2 % larger, and single cooling cases from about 38 % to 8 % smaller; not checked by the lead):

| Start time | `main` | `dev` |
|---|---|---|
| Warming (15:00 start): size of forcing | 1–24 % smaller | 1–3 % smaller |
| Cooling (03:00 start): size of forcing | 13–34 % smaller | 9–14 % smaller |

**Less soot shrank cooling contrails more than warming ones here, so the net sum rose in seven of the eight branch–aircraft pairs.** Do not quote a CO₂e benefit from this. The finding is only that the field changes the soot input a lot and the forcing by a case-dependent amount. The soot corrections themselves are model correlations, and our earlier [audit](pyneats/FINDINGS.md) found a separate soot defect on `dev`.

## Strongest counter-arguments

1. **Already handled by guidance.** Suppliers can report H/C voluntarily and NEATS has a default. If most airports already pass the 10 % threshold, a mandate adds little. Unknown.
2. **Burden, in a simplification file.** A new field and possibly a new test. Allowing a stated estimate limits this.
3. **Mixing.** Airport tanks blend batches, so no value traces to a flight. Airport averages can only separate airports and periods.
4. **Accuracy.** A 0.16 % bias is half the 13.79→14.1 step above.
5. **Soot is not the whole story.** Volatile particles and sulphur matter, especially for lean-burn engines ([EASA note](https://www.easa.europa.eu/en/downloads/143049/en)).
6. **Scale unknown.** How much airport values differ from 13.79 % in practice is exactly what is not measured. The note published by EASA gives 13.5–15 % for fossil jet fuel, average near 13.8 %.

## How it was checked

- **Read in the original:** the quoted articles and recital 30; Annex IIIa Sections 1, 4 and 5(4) (as published in 2024; later amendments not checked); the call for evidence; the EASA note; the hydrogen-method section of SAMPLE IV D7; the fuel-property passage of the 2026 annual report; the fuel passage of the A4E letter; the code lines above. The 14 responses were keyword-searched (the list was read again on 26 December), with the four attachments; the newest attachment by the lead, the older ones in the earlier passes. The default was also read in PyNeats's documentation (`docs/explanation/mrv-specification.md`, line 241, commit `f7502fe`): "If neither hydrogen content nor hydrogen-to-carbon ratio is provided, the hydrogen content defaults to the conservative 13.79 %." A second attempt on 26 December to read the two guidance sentences found only that EASA's 2026 annual report (printed pp. 3–4) names the supplier guidance and a fuel-property template without mentioning H/C.
- **Read only in search results:** both Commission guidance documents and the corrigendum. No search found a hydrogen requirement in DEF STAN 91-091 or ASTM D1655; their texts were not read, so that rests on the note published by EASA.
- **Calculated:** both tables, from the runs recorded in `refueleu.py`; the script reproduces the `main` measured-engine values from the formula. The weather is artificial and the net result depends on it.
- **Unknown:** what NEATS runs today, what the Union database holds in practice, real H/C spread by airport, and any change to reported CO₂e across a fleet.
- **A specialist-style AI read on 26 December** judged the request sound, in scope and grantable, and the draft not fit to send as it stood. The draft was rewritten: it now asks for the H/C ratio or hydrogen content, quotes the note published by EASA on why hydrogen matters, and no longer leans on the artificial-weather test or on the guidance we could not open. The session lead checked the quotations (Annex IIIa definition 38 and Section 5(4), point (51) of the amending act, EASA's note, SAMPLE IV Table 7) in saved copies. The read also noted an Airlines for Europe paper of July 2024 that asked about aligning the two laws; we have not read it for this point.
- **A second AI check of the rewrite on 26 December** found no wrong quotation, article or number. It added one piece of evidence, which the session lead read in a saved copy of the public [PyNeats](https://github.com/eurocontrol-asu/PyNeats) development branch (commit `681829f`, `docs/internal/pyneats_units_audit.md`, follow-up dated 22 October 2026): "The file used by NEATS (`Airport_Fuel_2025.csv`, 145 airports) was read: … `h_c_ratio` is empty". The file itself was not seen and the audit does not say why the column is empty, so this does not show that no supplier reported the ratio. The same audit names a ReFuelEU Union Database field, "Molar ratio of hydrogen to carbon". The check also found that the note and the SAMPLE IV report were written for EASA by outside contractors and carry a disclaimer that they are not statements of the agency; this note and the comment now say so. With these changes the comment's body was 3,248 characters; after the later cold-read corrections it is 3,859. The same audit sentence says that 121 of the 145 airports have `q_fuel` (energy per kilogram, 42.8–43.4 MJ/kg) while `h_c_ratio` is empty; the comment now uses this as suggestive evidence that a duty gets data where an invitation does not.
