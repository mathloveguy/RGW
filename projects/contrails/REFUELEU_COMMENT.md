# Unsent draft: feedback on initiative 19073 (targeted revision of ReFuelEU Aviation), closes 25 January 2027. Not submitted; the owner decides.

**Before submitting:** the two sentences about Commission guidance (voluntary H/C reporting; NEATS use of airport values in 2025 and 2026) come from search results only, because the hosts were not reachable; a second attempt on 26 December through EASA, Council and EUROCONTROL documents did not find them either. The 13.79% default was read in EUROCONTROL's public PyNeats documentation, not in the guidance. Check all three in the [Article 10 supplier guidance](https://transport.ec.europa.eu/document/download/24d405c0-0db0-47ac-9f64-18cfa210df8a_en?filename=Guidance_document_Reporting_of_aviation_fuel_suppliers_under_Article_10_RFEUA.pdf) and the [non-CO2 data collection guidance](https://climate.ec.europa.eu/document/download/6aec6267-74ff-435a-87c7-92062db7ccb8_en?filename=policy_ets_aviation_gd_mrv_non_co2_mrv_data_collection_guidance_en.pdf), and use the latest versions.

---

I write as an individual. One request on fuel data, which concerns the alignment with the EU ETS mentioned in the call for evidence.

**Please make hydrogen content part of the fuel properties that suppliers must report under Article 10(d) of Regulation (EU) 2023/2405.**

Why:

- Implementing Regulation (EU) 2024/2493 (Annex IIIa, Section 1) defines the "flight fuel properties" for non-CO2 monitoring as the hydrogen-to-carbon (H/C) ratio, aromatic content and net calorific value of the fuel on board.
- Article 10 makes suppliers report aromatics, naphthalenes, sulphur and energy content, but not hydrogen content or H/C.
- As I understand the Commission's Article 10 guidance, suppliers may report H/C voluntarily. As I understand its non-CO2 monitoring guidance, for 2025 and 2026 NEATS uses airport values from supplier reports when enough are available. EUROCONTROL's public PyNeats documentation gives a default of 13.79% hydrogen when neither hydrogen content nor H/C is provided.
- EASA's background note of January 2026 says hydrogen content is not currently measured or reported in commercial aviation fuel specifications.
- EUROCONTROL's public PyNeats code (commit f7502fe) uses hydrogen content, or H/C, in its soot estimate. It stores aromatics but does not use them.

So the route partly exists, but the value that the public code uses is optional at source.

Suggested addition to point (d): "and the hydrogen content by percentage mass, stating whether it was measured or estimated and by which method".

To limit the burden, an estimate by an accepted method (for example ASTM D3343) could be allowed, with measurement (for example ASTM D7171) preferred where a laboratory offers it. EASA's SAMPLE IV report lists a bias of 0.16% by mass for D3343 and notes that a Concawe review advises against it for accurate work, while ICAO accepts it for engine emissions reporting. So the method should be recorded. Batch and airport values are enough; fuel mixes in airport tanks, so per-flight tracing should not be required.

Please also cover hydrogen content in the averages EASA publishes under Article 13(1)(h) and in work on fuel content optimisation under Article 17(6).

Limits. Reporting this would not by itself reduce emissions. It need not lower a flight's reported CO2-equivalent: in a small test with artificial weather, more hydrogen lowered modelled soot, but the net contrail warming usually rose and sometimes fell. I do not know how much hydrogen content varies between EU airports, or how many suppliers already report it voluntarily. If most of the volume is already covered, this request adds little; EASA could say what share of 2025 supplier reports included it.

This analysis was prepared with AI assistance and has not been independently reviewed.
