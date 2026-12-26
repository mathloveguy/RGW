# Unsent draft: feedback on initiative 19073 (targeted revision of ReFuelEU Aviation), closes 25 January 2027. Not submitted; the owner decides.

**Rewritten on 26 December 2026 after a specialist-style AI read** (not an expert review). What changed: the request now names the hydrogen-to-carbon ratio, which is the quantity the ETS rules use, and accepts hydrogen content as an alternative; it says why hydrogen matters, in the words of a note published by EASA; the sentence about a test with artificial weather is gone, because it proved nothing about real flights and cut against the request; the sentence about how the monitoring tool used airport values in 2025 and 2026 is gone, because we could not read that guidance; the citation now names the regulation the annex belongs to; and the text no longer says measurement is preferred, because the method table can be argued either way. The session lead checked the quotations below in saved copies of the implementing regulation and of the note and the SAMPLE IV report published by EASA. **A second AI check the same day** found no wrong quotation, article or number, and three faults, now corrected: both documents were written for EASA by outside contractors and say they are not statements of EASA, so the text no longer calls them EASA's words; the suggested wording was placed where it would not read as part of the list in point (d); and the text left out a public sign that the voluntary route is not delivering the ratio (the 2025 airport fuel file, as described in a PyNeats audit document, which the session lead read in a saved copy of the public development branch, commit `681829f`).

**Before submitting:** one sentence still rests on search results only: that suppliers may already report the ratio voluntarily. The text says so. If you can open the [Article 10 supplier guidance](https://transport.ec.europa.eu/document/download/24d405c0-0db0-47ac-9f64-18cfa210df8a_en?filename=Guidance_document_Reporting_of_aviation_fuel_suppliers_under_Article_10_RFEUA.pdf), replace that paragraph with what it says and its version and page. The 13.79% default was read in EUROCONTROL's public PyNeats documentation. Amendments to Annex IIIa after 2024 were not checked. The body is 3,859 characters (3,881 with Windows line ends), with no Markdown marks left in it; the portal's limit is 4,000.

---

I write as an individual. One request on fuel data, which concerns the alignment with the EU ETS mentioned in the call for evidence.

Please require aviation fuel suppliers to report, under Article 10, point (d), of Regulation (EU) 2023/2405, the hydrogen-to-carbon (H/C) ratio of the fuel, or its hydrogen content, from which the ratio can be derived.

Why:

- The EU ETS non-CO2 monitoring rules define "flight fuel properties" as the H/C ratio, aromatic content and net calorific value of the fuel on board (Implementing Regulation (EU) 2018/2066, Annex IIIa, Section 1, inserted by Implementing Regulation (EU) 2024/2493).
- Article 10 requires suppliers to report aromatics, naphthalenes, sulphur and energy content, but neither H/C nor hydrogen content.
- Section 5 of that Annex, as adopted in 2024, sets fallback values for aromatics, sulphur and naphthalene when no fuel properties are provided, but none for H/C. EUROCONTROL's public PyNeats documentation gives 13.79% hydrogen when no value is available.
- Hydrogen content matters for soot. A background note published by EASA in January 2026, written by an outside contractor, calls it "a directional predictor" of soot (nvPM) emissions, while noting that other fuel properties also count and that total particle emissions, not soot alone, matter for contrails.
- The same note says hydrogen content "is not currently measured or reported in commercial aviation fuel specifications". It explains that aromatics, naphthalenes and sulphur are measured individually instead; those values do not give the H/C ratio.

PyNeats' documentation refers to a ReFuelEU Union Database field, "Molar ratio of hydrogen to carbon". I understand that reporting in it is voluntary; I have not been able to open the Commission guidance to confirm it. If so, the change asked for here is to make that field mandatory.

Suggested addition to point (d), after "sulphur by percentage mass": "and the hydrogen-to-carbon ratio, or the hydrogen content by percentage mass,"; and at the end of the point: "and, for the hydrogen-to-carbon ratio or hydrogen content, whether it was measured or calculated and the method used".

To limit the burden, allow either a calculation (for example ASTM D3343) or a measurement (for example ASTM D7171), and record which was used. The SAMPLE IV report prepared for EASA lists a bias of 0.16% for D3343 and notes that a Concawe review does not recommend it for accurate work, although ICAO recommends it for use. Batch and airport values would be enough if the monitoring tool can use an airport value where an operator has none of its own; fuel mixes in airport tanks, so per-flight tracing should not be required. The change would add one fuel property, with a note of how it was obtained, to reports that suppliers already make under point (d).

Please also consider hydrogen content for the averages EASA publishes under Article 13(1)(h) and in the work on fuel content under Article 17(6).

Limits. Reporting this would not by itself reduce emissions, and it need not lower any flight's reported CO2-equivalent. I do not know how much hydrogen content varies between EU airports, or how many suppliers report it today. One public sign that reporting may be thin: a units audit in the development branch of PyNeats (dated 22 October 2026) says that in the 2025 airport fuel file used by the monitoring tool NEATS, covering 145 airports, 121 airports have a value for energy content per kilogram (Article 10(e) requires suppliers to report energy content) but the H/C column is empty. It does not say why; the voluntary field may have been too new for 2025, or not passed on. If most of the volume is already covered, this request adds little; EASA could check this in the 2025 supplier reports.

This analysis was prepared with AI assistance and has not been independently reviewed.

---

*Not part of the response (do not paste what follows).*

**Cold read, 26 December 2026.** An AI in the role of a Commission policy officer judged the request clear and in scope, and found four things to fix in the response, now changed above: the instrument's name, a quotation cut before the source's own reason (which is the ready objection), an insertion that did not fit the rest of point (d), and no answer to how a batch value reaches the monitoring tool. The lead checked the wording of point (d) and the quotation in saved copies of the regulation and the source. A second AI check then found one added sentence unsupported (that the change adds "one value to an existing batch entry"; point (d) also covers airport and Union level), the word "average" where the note says only "value", and a stale character count; all are corrected. The lead then read in the saved audit that 121 of the 145 airports in the same file have an energy value per kilogram while the H/C column is empty, and added it to the response as suggestive evidence. The corrections made after the second check were not checked again, and the Commission's guidance and portal were not opened.
