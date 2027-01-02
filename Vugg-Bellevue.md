# South Africa · Which parts of the record agree?

[Explore Rietvlei Quarry](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/land/11879-1-1) · [Find a parcel](https://syntaxswine.github.io/mineral-globe/#zaportions) · [Browse the BV-1 core](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/core/83-81) · [Compare the salinity inputs](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/thermal/T8)

The quarry and the research drill hole answer separate questions. The quarry shows how much ground a directory listing can locate. The drill hole shows how closely we can trace a summary of an ancient fluid back to a measurement. No fluid reading in this study is assigned to a mine.

## One quarry, two pieces of land

Find **Rietvlei Quarry** in [directory row 549, D1 code 11879](Vugg-Veld-directory.csv). Pretoria, Gauteng. The products are brickmaking clay and shale. The land field reads `WITKOPPIES 393 JR 26 & 27`. On the globe, switch between [26](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/land/11879-1-1) and [27](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/land/11879-1-2). The portions share a boundary. Survey objects 371311 and 382761 respectively intersect 78.56683 and 21.40436 ha of **the same** footprint, TW-50077. The precision here allows recalculation. The boundary of an excavation remains uncertain.

A name search also finds two portions for Verlesha on Rietvlei 518 JR, D1 15440. A third context is [ZAC-632](https://syntaxswine.github.io/mineral-globe/#registers/veld/sites/ZAC-632), a coal survey point on Rietvlei 397 JS in Mpumalanga. The latter is about 137 km from the two quarry portion markers by WGS84 inverse geodesic. Searching for 11879 isolates the quarry. The farm name, operator name and commodity each matter.

### Recovering four previously empty searches

The [earlier, narrower review](Vugg-ReefMap-portions.csv) tested two full keys per parent and portion. For four codes the parent carried a `0000` prefix. Both searches missed. The [Chief Surveyor-General's 21-character ID](https://csg.dlrrd.gov.za/21charac.htm) lets us check the central identifier without assuming the same prefix. In the [returned records](Vugg-Bellevue-returns.csv), both granite portions carry N372, both sand portions N374. Keep the original search history.

| D1 · row | Land hypothesis | Survey object | Source file · result | Overlap in ha |
| --- | --- | ---: | --- | ---: |
| [14098](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/land/14098-1-1) · 1315 | Hartebeestpoort B 410 JQ · 1123 | 110368 | q611 · 11 | 54.84302 |
| 15296 · 1346 | Hartebeestpoort B 410 JQ · 1127 | 110364 | q611 · 10 | 16.40572 |
| 14399 · 1808 | Woodstock 397 JP · 19 | 96227 | q564 · 20 | 34.37446 |
| 12720 · 1888 | Woodstock 397 JP · 39 | 96380 | q564 · 21 | 52.60534 |

All four suffixes are bare numbers. A unique survey match narrows the search, while the interpretation of the number is provisional. The map layers for [recovered searches](https://syntaxswine.github.io/mineral-globe/#zakeys) and [all 44 portions](https://syntaxswine.github.io/mineral-globe/#zaportions) count land references. The latter span **34 D1 listings**. Other inventories may describe the same operation. The [country ledger](Vugg-country-coverage.csv) still counts 9,798 South African core records, 210 without commodity, and 102 of 174 yearbook IDs unplaced. This supplement makes no changes to that inventory.

### How a marker qualifies

1. The [DMPR listing](https://www.dmpr.gov.za/Branches/Mining-Minerals-Petroleum-Policy-Development/Operating-Mines/) links to a [workbook](https://bit.ly/4cgGSYS) labelled D1-2024 inside despite the 2026 link text. See [Veld](Vugg-Veld.md) for the 2,059 listings and [parent-farm checks](Vugg-Veld-land.csv). Current operation is unconfirmed.
2. Start with the 1,829 D1 land references that passed the parent geometry test. Try positive suffix numbers below 100,000 as five-digit portions after the eight-character major code and eight-digit farm number. Preserve all [876 tests from 514 codes](Vugg-Bellevue-tests.csv), including doubtful wording. A key such as 11879-1-2 means D1 11879, first semicolon-delimited part, second numeric trial. No numeric trial means no entry in this supplement.
3. Query [DFFE CSG layer 1](https://dffeportal.environment.gov.za/hosting/rest/services/CSG_Cadaster/CSG_Cadastral_Data/MapServer/1) for 832 distinct IDs, in sorted batches of up to 47. Of 759 objects, 707 have unique IDs. Another 25 IDs return multiple objects and 100 requested IDs return none. Check the actual ID, PRCL_KEY, farm name, number, province, major code and region against the parent. Require workflow C, valid geometry, at least 99.9% inside the parent, national containment, one polygon without holes and area at most 40 km². Retain legal codes verbatim. These tests say nothing about mining rights.
4. Require MINE OPENCAST and a single citing code among the numeric trials. Exclude previous markers and repeated portions. Eligible wording includes 5 explicit PTN, 3 remainder, 12 single-number and 24 paired-number references among those mapped. Remainders require a matching RE/ tag. Keep compound, plot, subdivision and other unclear suffixes in the review table. The hold column gives the first failed criterion.
5. [Tang & Werner v2](https://doi.org/10.5281/zenodo.7894216), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Intersect valid original polygons in EPSG:6933. TW numbers are one-based feature positions. Require at least one individual intersection of 1 ha. [288 qualifying pair rows](Vugg-Bellevue-intersections.csv) cover the whole screen including held trials. Union the overlaps before measuring a portion's total. A disturbance can include roads, spoil or other workings. Several different listings can touch it.
6. [Sketches](Vugg-Bellevue-outlines.json) show the clipped overlaps in local southern UTM with a 4 m simplification tolerance and coordinates rounded to 0.1 m. No simplification enters the area test. The marker is a representative point in the survey portion. Exactly **22 of 44** markers fall in their overlap. Do not use any as a pit, entrance or legal boundary.

## When a published mean survives a disagreement

[Musawenkosi Buthelezi, University of the Witwatersrand, 2018](https://hdl.handle.net/10539/27077) reports inclusions from the Upper Zone, Bushveld Complex. [Section 1.10, PDF 26](https://wiredspace.wits.ac.za/server/api/core/bitstreams/add69347-19e2-4781-9f1e-281ebc721923/content#page=26) locates the BV-1 drill collar at 23°55′34.669″ S, 28°45′20.327″ E. WGS84 is a trial datum. [Two DFFE queries](Vugg-Bellevue-collar.csv) put the point 555.8 m inside Bellevue 808 LR and 168.1 m inside RE/1/808 using EPSG:32735. Agreement supports the farm attribution. It cannot establish the datum, the path of the hole underground or a mine location.

**Depth reference matters.** [Mpho Mangwegape, University of the Free State, §2.1.1, PDF 41](https://scholar.ufs.ac.za/server/api/core/bitstreams/17799118-7141-4729-9fe6-ef393d21a8a2/content#page=41) gives the same coordinates and describes an academic borehole. That study uses 1,575.8 m minus measured depth along the core. For example, 83.81 m along the core would be 1,491.99 m on that relative scale. This is a convention check only. No sample identity inferred. Companion PDF SHA-256 `7310f22cdea14e6aba0c3fc21de97e16aae29fefc1c58054f84987edbafbac66`, 13,655,095 bytes.

### From the table to the calculation

[Chapter 6, PDF 104–105](https://wiredspace.wits.ac.za/server/api/core/bitstreams/add69347-19e2-4781-9f1e-281ebc721923/content#page=104) describes the Linkam 6500 stage and the calculations. Keep the first melting temperature separate from final ice melting. In Appendix 3.2.1 panel d the water homogenization and clathrate columns reverse position relative to panels a–c. [120 temperature rows](Vugg-Bellevue-thermal.csv) include 70 salinities, 50 rows without a printed salinity and one blank fluid-system cell, T60. Equivalent NaCl is a derived quantity. Fluid-system labels are the author's interpretation.

| Rock panel | Printed salinities | Range in wt% NaCl eq. | Arithmetic mean | Author · PDF |
| --- | ---: | ---: | ---: | ---: |
| a · olivine ferrodiorite | 20 | 2.24–21.68 | 9.2335 | 9.23 · 107 |
| b · quartz anorthosite | 22 | 0.70–15.37 | 6.01227 | 6.01 · 109 |
| c · anorthosite | 19 | 3.55–18.30 | 9.12368 | 9.12 · 109 |
| d · leucogabbronorite | 9 | 2.74–18.55 | 6.21889 | 6.2 · 112 |

The four reported means round correctly. Their span is much narrower than the range of individual salinities. The [71 worksheet rows](Vugg-Bellevue-sheet.csv) in Appendix 3.1.1 give an additional test. Stop before Appendix 3.1.2 on PDF 187, where the source switches to Stoffberg. Use equality of **both** water homogenization temperature and printed salinity. Each of the 70 pairs occurs once on each side. The worksheet lacks sample IDs, so these are numerical links only. All its trapping-temperature corrections assume 3,000 bar.

Final melting agrees exactly for 57 pairs. Seven integer readings in panel d are compatible with rounding to the nearest degree. These six need the lab notes or an earlier worksheet. Neither value takes precedence.

| Table · PDF / band | Sheet · PDF / band | Final melt in table → sheet, °C | Th, °C | wt% NaCl eq. |
| --- | --- | ---: | ---: | ---: |
| [T8](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/thermal/T8) · 190 / 9 | W1 · 185 / 4 | −2.9 → −19 | 347.2 | 21.68 |
| T36 · 191 / 13 | W41 · 186 / 16 | −9.8 → −11.8 | 148.2 | 15.76 |
| T37 · 191 / 14 | W42 · 186 / 17 | −9.2 → −11.2 | 139.5 | 15.17 |
| T38 · 191 / 15 | W43 · 186 / 18 | −10.8 → −13.8 | 129.8 | 17.61 |
| T90 · 196 / 10 | W61 · 187 / 2 | −9.9 → −14.6 | 144.1 | 18.30 |
| [T117](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/thermal/T117) · 197 / 11 | W49 · 186 / 24 | −7 → −14.9 | 335.6 | 18.55 |

[W16](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/sheet/W16) contains the worksheet maximum of 22.91 wt% at Th 159.7 °C. It has no pair in the thermal table. Assigning it to a depth or including it in a panel mean would require more evidence.

### Gases and sequence

[Appendix 2.1](Vugg-Bellevue-gas.csv) yields 223 labelled phase rows across 126 printed numbers. [Section 5.1.1, PDF 88](https://wiredspace.wits.ac.za/server/api/core/bitstreams/add69347-19e2-4781-9f1e-281ebc721923/content#page=88) confirms quartz as the Raman host and mentions both 224 and 177 analyses. Repeated numbers, including liquid and vapour observations, prevent a simple row-to-cavity count. The [method on PDF 35](https://wiredspace.wits.ac.za/server/api/core/bitstreams/add69347-19e2-4781-9f1e-281ebc721923/content#page=35) describes qualitative identification with a LabRAM HR. The ratios are as printed. They do not measure dissolved elemental concentrations.

* [G14, no. 7](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/gas/G14) reports a vapour measurement at 352.60 with X(CH₄) 0.82, X(N₂) 0.00 and X(CO₂) 0.18. These are fractions within the gas calculation. The total water content of the trapped fluid cannot be recovered from them.
* 60 triples total one within 0.0001. [G8](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/gas/G8) has three zeros. [G97](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/gas/G97) totals 0.9967. Keep both unchanged. The other 161 rows have hashes and a division error in place of usable ratios.
* Keep the [sampling list, PDF 34](https://wiredspace.wits.ac.za/server/api/core/bitstreams/add69347-19e2-4781-9f1e-281ebc721923/content#page=34) beside 106.20 versus 106.90, 417.70 versus 417.90, and 1045.60 versus 1046.50. The interpretation of `910_(10)` as 910.10 remains tentative. A matching depth never establishes that Raman and heating observations refer to the same inclusion.
* [Nine texture observations](Vugg-Bellevue-growth.csv) include seven local order inferences. In [Fig. 4.1.2b](https://syntaxswine.github.io/mineral-globe/#registers/bellevue/growth/E2), enclosing amphibole can be placed after the included quartz. Its age relative to trapping the fluid in T8 is unknown. At 1413.80 clay replacement postdates the affected plagioclase. The fluid responsible is unresolved.

## Reproduce the checks

Use [the source register](Vugg-Bellevue-sources.csv), [50 page fingerprints](Vugg-Bellevue-pages.csv) and [the extraction script](source/occurrences/bellevue.py). Page numbers count from one including the repository cover. A band counts ruled rows including headers and continuations from the top of each PDF page. Vertical bounds are PDF points from the top. Text fingerprints use UTF-8 with whitespace collapsed. Wrapped peak-area numbers are joined within their cells. Blanks, literal dashes, printed zeros and spreadsheet errors remain distinct.

From `source/occurrences`, run `python bellevue.py` for public cross-checks and `node check_bellevue.cjs` for views and filters. Add `--browser` to the Node command for Playwright. Run `node build.cjs --rebuild` to reproduce the public HTML from packaged assets.

For original replay use Python with PyMuPDF, shapely, pyogrio, pyproj and the [Veld source cache](Vugg-Veld-sources.csv), including the parent polygons, boundary inputs and D1 workbook. Keep the Tang & Werner shapefile components in `tmp`, the Wits PDF and URL in `atlas36/face43/thesis.pdf` and `thesis.pdf.url`, and the other new survey requests in `atlas36/bv44` under their registered names with a sibling `.url` file per response. The Free State cross-reference above is separate from the extraction. Live service data can change. Compare hashes before replaying. Run `python bellevue.py --sources --poppler` with Poppler's pdftotext installed. PyMuPDF recovers the grid from vertical rules. Poppler independently reads words with fixed column cuts using the same row bounds. They agree across 1,243 thermal, 852 worksheet and 2,899 gas cells including blanks. This checks transcription, leaving the scientific disagreements intact.
