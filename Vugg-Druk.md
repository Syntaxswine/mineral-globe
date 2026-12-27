# Bhutan · which point, which lease, which year?

This review uses survey centres. [The portal follow-up](Vugg-Paro.md#bhutan--separate-addresses-within-a-mining-area) adds seven operation references, bringing combined Yearbook coverage to 10 of 17. The three original decisions remain visible here.

[Open the survey](https://syntaxswine.github.io/mineral-globe/#registers/druk) · [2014 leases](https://syntaxswine.github.io/mineral-globe/#registers/druk/leases) · [USGS decisions](https://syntaxswine.github.io/mineral-globe/#registers/druk/facilities) · [Production comparison](https://syntaxswine.github.io/mineral-globe/#registers/druk/output)

A mine can have different names, limits, operators and reported products over time. No lease term, output or reserve here establishes current production. This release adds 95 surveyed-area centres. The 97 Bhutan-labelled rows also include two older facility records. There is no completeness estimate or unique-operation count.

## Where the points came from

The Bhutan Mining Division published [mines](https://nsdi.systems.gov.bt/server/rest/services/Hosted/Location_of_Mines_in_the_Country__view/FeatureServer/0) and [quarries](https://nsdi.systems.gov.bt/server/rest/services/Hosted/Quarry_Location_view/FeatureServer/0). Metadata gives 19 and 20 June 2025 respectively. A point represents the centroid of a polygon defined by surveyed boundary pillars. Those polygons, the excavation limits and the precise shafts or entrances are unavailable here.

* [Centres](Vugg-Druk-centres.csv) retains all 29 and 67 records, layer FID, separate id_no, original text, metadata and a query per feature. Fields include both web Mercator and published longitude and latitude. The object ID lists, raw features and GeoJSON agree. Inverse projection and service WGS84 coordinates agree with the published fields to within 0.0000001°. This checks transcription. Ground accuracy is unknown.
* [Titi](https://syntaxswine.github.io/mineral-globe/#registers/druk/sites/BTM-5) is BTM-5 with id_no 10 and BTQ-6 with id_no 6. The verified name and both coordinates coincide. One marker keeps both references. The mapped kind follows the label. Commodity parsing takes only explicit material names. Four are blank. Stone stays stone.
* [Neighbour review](Vugg-Druk-pairs.csv) gives 25 pairs under 1 km plus the two [Taksha](https://syntaxswine.github.io/mineral-globe/#registers/druk/sites/BTQ-63) centres 1,137.1 m apart (WGS84 geodesic). Taksha, Taksha Tsilli and Nyrechhu appear in the audit. Matching a pair of names to a pair of centres by elimination would ignore the third lease. Look for the pillar lists or lease polygons.
* [Map checks](Vugg-Druk-map.csv) compare 20 [national NSDI dzongkhag polygons](https://nsdi.systems.gov.bt/server/rest/services/Hosted/Dzongkhag_Boundary/FeatureServer/0) and [geoBoundaries gbOpen](https://www.geoboundaries.org/) ADM0 and ADM1. Each centre is strictly inside one district in both district sets. Sixty labels agree, 19 are spelling variants and 16 differ. The globe uses the NSDI name and shows the alternative. Distances are to the closest edge of the national district geometry in WGS84 / UTM 45N or 46N. These can be internal boundaries.
* Natural Earth assigns BTM-17 and BTQ-3, 16 and 19 to India. Both more detailed screens put them in Bhutan. Keep all four in the [global exception list](Vugg-point-review.csv), unshifted. Source labels and point codes answer different queries.

## A lease leads to a place

[Royal Audit Authority, 2014, PDF 195–200](https://www.bhutanaudit.gov.bt/wp-content/uploads/2020/08/Performance_Audit_Report_on_Mining_and_Quarry_2014.pdf#page=195) supplies [119 schedule entries](Vugg-Druk-leases.csv). Appendix B has 81, including four explicitly unstarted operations. Appendix C has 38 closed or suspended listings. B gives acres and C gives hectares. Lower Saureni rows C199-07 and C199-15 agree on name, locality, district, area and term. Both printed rows survive. Seven date strings fail calendar or format checks, including the apparent year 1014. No dates inferred.

[Annexes VI and VII](Vugg-Druk-annex.csv), PDF 229–232, add 44 feasibility-study reserve entries and 48 quarry deposit estimates. The file keeps the mineral cell as extracted even when a single heading spans rows. Compare by case-insensitive name and, for repeated quarry names, start string. Inspect the adjacent fields because names repeat. The [eight printed totals](Vugg-Druk-totals.csv) include the number of numeric observations and a Decimal sum of visible figures. Four differ slightly, by at most 0.02 acre or 0.01 million tonnes. Missing cells and rounding can matter.

The [55 candidate links](Vugg-Druk-links.csv) cover 51 historical entries. Nineteen have identical labels with compatible districts. The rest include variants, several possible points and disconfirming evidence. Kilikhar and Kalikhar fall in different districts. Hourikhola Stone Quarry cannot stand in for a limestone mine solely on spelling. None of the 119 historical rows adds a marker.

All [17 USGS yearbook facilities](Vugg-Druk-facilities.csv) have a recorded decision and a [source row](Vugg-Yearbook.csv). Only three have sufficient independent name, operator, location and material evidence for an operation reference. The [six SMCL profiles](Vugg-Druk-profiles.csv) carry the operator's reported start, reserve, area and capacity. A profile year can describe takeover at a much older site.

| USGS ID | Survey reference | Supporting operator evidence |
|---|---|---|
| BTN0012 | BTM-28 | [Khothakpa](https://www.smcl.bt/operation/khothakpa-gypsum-mine), gypsum, Shumar |
| BTN0020 | BTQ-30 | [Dzongthung](https://www.smcl.bt/operation/dzongthung-stone-quarry), Bartsham in Trashigang. USGS spells it Dzongthong and specifies quartzite. DGM says stone. The alternative district polygon disagrees. |
| BTN0021 | BTM-2 | [Chunaikhola](https://www.smcl.bt/operation/chunaikhola-dolomite-mine), dolomite, Nyoenpaling. Historical and later lease areas differ. |

## Reconstructing one discrepancy

The [2024 performance audit](https://www.bhutanaudit.gov.bt/wp-content/uploads/2024/07/PA-on-Operations-of-SMCL-English.pdf#page=21) gives four [reserve balances](Vugg-Druk-balances.csv) in Table 3. Each production total exactly equals the sum of its [orange labels in Figure 3](Vugg-Druk-chart.csv). There are 19 actuals and 18 targets. The gypsum targets sum to 1,947,174 t, 0.73 t above Table 3. The other target sums agree.

Compare the dolomite labels with the company reports, all in metric tonnes.

| Year | Figure 3 | SMCL | Audit minus SMCL |
|---|---:|---:|---:|
| [2020, PDF 15](https://www.smcl.bt/downloads/report/7e40bd086a219455cbf21db4c32ce6c6.pdf#page=15) | 307,315 | 307,315.15 | −0.15 |
| [2021, PDF 18](https://www.smcl.bt/downloads/report/aca4d5812f40e1e89b4e610a11ff99ad.pdf#page=18) | 2,085,686 | 1,778,371.33 | +307,314.67 |
| [2022, PDF 16](https://www.smcl.bt/downloads/report/7382f3839df2d504a4758c720a5becd8.pdf#page=16) | 2,673,935 | 2,673,935 | 0 |
| 2020–22 | 5,066,936 | 4,759,621.48 | +307,314.52 |

**Possible cumulative figure.** The first two company values sum to 2,085,686.48 t. Rounded to whole tonnes, this equals the audit's 2021 value. The audit also includes 2020 separately. Table 3 prints 2021–22 as its period, while the text describes a November 2020 start. Restrict the company sum to 2021–22 and the difference grows to 614,629.67 t. These are competing comparisons. Appendices B and C are separate documents according to [PDF 67](https://www.bhutanaudit.gov.bt/wp-content/uploads/2024/07/PA-on-Operations-of-SMCL-English.pdf#page=67). The underlying worksheet is still needed to distinguish double counting, revision or a change in scope. Neither series has been corrected.

[39 report readings](Vugg-Druk-output.csv) span ten [annual reports](https://www.smcl.bt/annual-report). These are a separate comparison, excluded from the globe’s per-mine production histories. Avoid combining components with totals or adding crushed output to feed. The audit's quartzite figures can be compared with boulders for three years, subject to a product mismatch. Leave the rest open. Coal in 2020 differs by −255.80 t and gypsum in 2019 by +64 t. The 2025 coal passage on PDF 14 refers to sales when it mentions 153,044. The 2024 dolomite value retains its reported unit of millions of tonnes.

## Separate archival and fluid investigations

[The mine files](https://syntaxswine.github.io/mineral-globe/#registers/druk/archive) extend the [Bukuka plan trail](Vugg-Chita.md). The [Р-153 history](https://zabarchives.ru/funds/Fund?fund=00000000-0200-0000-0000-020000049519) dates the cessation decision to 23 February 1960 and liquidation to June. [Bybin](https://ez.chita.ru/encycl/concepts/?id=4263) puts mothballing of the enterprise in 1962. Preserve the three event descriptions. Capacity and historical tungsten output also have different units and scopes.

[Inventory 2, 1942–60](https://www.zabarchives.ru/funds/Inventory?fund=00000000-0200-0000-0000-020000049519) is the next lead for production plans and geological party reports. The retired service returns zero units for both Р-153 inventories and the Р-1908 technical inventory checked. [Fourteen checks](Vugg-Druk-archive.csv) record the Russian search anchors and limitations. Seek the paper finding aid, level plans, collector's notebook or specimen catalogue connecting pit 18 to a Buk- sample. No link has been demonstrated.

[Growth and fluids](https://syntaxswine.github.io/mineral-globe/#registers/druk/fluids) distinguishes the following evidence.

* [Six observations](Vugg-Druk-growth.csv) follow [Redina, Mokrushnikov and Redin, 2019](https://repository.geologyscience.ru/server/api/core/bitstreams/48402830-4d79-4ae4-8ed7-53e4aa77fa00/content#page=8), pp. 94, 95, 97 and 99. The regional greisen-before-veins interpretation does not order individual sulphides. At Bukuka the discussion describes cooling and an inferred change from Fe and Na to Na and K. The broad Na-to-K conclusion cannot supply a measured ratio. Reuse the [existing sample groups](Vugg-Kukulbey-prose.csv) without counting a second copy of the paper.
* [Fourteen rows](Vugg-Druk-fluids.csv) reproduce the inclusion side of [Kharya et al., 2025, p. 226, Table 1](https://www.wihg.res.in/uploads/documents/doc-3354_HG_46_2_2025_221-233.pdf#page=6), across Tangse and Hunza in the Trans-Himalaya. Eleven summarize earlier populations and three are presumed primary systems. The latter have no inclusion reference. The shared first temperature column changes from ice melting to CO₂ homogenization for aqueous-carbonic systems. Preserve the published ± terms, dashes and N/A. Maximum entrapment P, T and depth are model results. Only three rows supply salinities. These regional comparisons add no individual chemical assays or verified simulator inputs.
* [Galale, Tibet](https://doi.org/10.17632/kg858tztj3.1) remains a metadata lead. Table 4 is described as inclusion microthermometry. The files were inaccessible in this pass.

## Replay

[48 source fingerprints](Vugg-Druk-sources.csv) include the raw endpoints and documents. The USGS source is registered separately in [regional sources](Vugg-regional-sources.csv). Preserve downloaded bytes under `source/occurrences/druk41` and store the exact URL without a newline beside each file with suffix `.url`. Services can change in place. The underlying PDFs and spatial data remain with their publishers.

[Import](source/occurrences/druk.py) checks ID lists, projections and geometry. [Study builder](source/occurrences/druk_studies.py) uses pdfplumber grids, PDFium text, lxml and the named source pages. Table grid rows are one-based except the explicit zero-based grid index in the fluid file. Row digests join whitespace-normalized extracted cells with a vertical bar. Page text digests use collapsed whitespace and UTF-8. The scanned 2018 and 2022 report pages have no text digest. Recheck those numbers and Figure 3 visually against the linked originals. A hash can establish which document was used but cannot prove a visual reading.

With the full source cache, run `mines.py`, `associations.py`, `public_release.py`, `check_workings.py --sources`, `check_network.py` and `node public-check.cjs` in the occurrences directory. The [cross-check](source/occurrences/check_druk.py) compares the embedded records with all 16 public CSVs, replays source extraction, independently inverts Mercator, checks conflicting map assignments and tests the production arithmetic.
