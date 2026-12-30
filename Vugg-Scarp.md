# A boundary, a fluid and a disputed mineral

[Try a location test](https://syntaxswine.github.io/mineral-globe/#registers/scarp/stability/38) · [Tranesand](https://syntaxswine.github.io/mineral-globe/#registers/scarp/sites/154) · [Batum quartz](https://syntaxswine.github.io/mineral-globe/#registers/scarp/crystals/10) · [Danish North Sea](https://syntaxswine.github.io/mineral-globe/#registers/scarp/wells/4) · [Source URLs, lengths and SHA-256](Vugg-Scarp-sources.csv)

## How fragile is a spatial comparison?

Start with the [previous fits](Vugg-Emirates.md). There are 54 chosen windows, 23 with at least one eligible pair and 31 without one. For each of the [159 matched comparisons](Vugg-Scarp-stability.csv) take the smallest and largest margins over the existing [3,779 fits](Vugg-Emirates-trials.csv). The margin in metres is distance of the unlisted site to the fitted segment minus distance of the listed one. The two sites were withheld when the segment was fitted. The other points remain fixed within each fit.

Distance to a fixed segment changes by at most the displacement of the point. If each of the two withheld points can shift by r metres independently, subtract 2r from the lower margin and add 2r to the upper one. Require the entire interval to stay strictly positive or strictly negative. The equal-radius threshold is half the smaller absolute endpoint if the sign was stable and zero otherwise. A tie is inconclusive. This tests distance order only. The 25, 100, 250, 500 and 1,000 m settings illustrate possible displacement, without assigning error estimates to particular records. Segment endpoints, reassignment of a site to another window, the true extent of a working, and errors shared by the training points are separate uncertainties.

| Match | Radius per withheld point | Listed closer | Unlisted closer | Uncertain |
|---|---:|---:|---:|---:|
| Original list | 25 m | 1 | 3 | 3 |
| Original list | 100 m | 1 | 2 | 4 |
| Original list | 500 m | 1 | 1 | 5 |
| Original list | 1 km | 0 | 1 | 6 |
| Strict core | 100 m | 13 | 11 | 10 |
| Relaxed core | 100 m | 42 | 23 | 53 |

[Window table](Vugg-Scarp-bands.csv) gives the same three counts in order for each rule and radius. The rules reuse pairs. The chosen windows also reuse localities. A mineral missing from a list has no confirmed absence. No ranking here demonstrates a reaction front.

* [Rainy Creek, pair 38](https://syntaxswine.github.io/mineral-globe/#registers/scarp/stability/38) has a minimum positive margin of 1,771.305 m. The [USGS vs MED separations](Vugg-Overprint-Alaska.csv) of 13.5 and 16.4 m consume at most 29.9 m in the local-plane comparison if used as displacement lengths. Even then, 1,741.405 m remains. Those catalogue separations are proxies, with no claim about absolute accuracy. The question that can change the reading is [which polished section carries tentative pentlandite](https://syntaxswine.github.io/mineral-globe/#registers/emirates/scenarios/1). Check the numbered sections and re-identify surviving sulphide relics on both sides.
* [Iveland, pair 68](https://syntaxswine.github.io/mineral-globe/#registers/scarp/stability/68) favors the unlisted location by a minimum of just 50.172 m. The guarantee runs out at 25.086 m per point. Check the actual sampling places and species assignment before treating the reversed ranking as geological evidence. Computed decimals allow replay from the rounded fits. They convey no field precision.

## A Danish area attached to Portugal

This data was downloaded from the [EMODnet Portal](https://emodnet.ec.europa.eu/en/). The data originator is AZTI. [Human Activities, Aggregate Extraction, 31 August 2026](https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/fde45abd-7bf3-4f05-869c-d1ce77f4ac63) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes here include filtering, whitespace and identifier normalization, geographic checks, a separately recorded attribution, and simplified plans. Snapshot checked 30 December 2026. The references describe areas of marine removal. They cannot count distinct excavations, identify a dredger's track or establish current activity.

The source joins pt_Data to pt_Locations on ID_1. Both the geodatabase and web service put six Tranesand entries at 357, Offshore Albufeira. The amount rows retain the Danish name and area number 542-EA. The master record 154 has both. Its point is inside both 542-EA outlines and inside the five-corner boundary in all three Danish schedules. The [amount register](Vugg-Scarp-measurements.csv) keeps 357 in original and 154 in ref. A-PT1, A-PT154 and A-PT155 stay at 357. The six rows are counted once. No point was moved, averaged or added for the correction.

| Data ID | Year | EMODnet m³ | Danish quarterly sum m³ | Reading |
|---|---:|---:|---:|---|
| A-DK1829 | 2013 | 9,828 | 9,828 | Same volume |
| A-DK1830 | 2014 | 8,460 | 8,460 | Same volume |
| A-DK1831 | 2015 | 3,384 | 3,384 | Same volume |
| A-DK1627 | 2018 | 580 | 580 | Sand in Europe, all fill sand in Denmark |
| A-DK1994 | 2020 | 2,000 | — | Outside these returns |
| A-DK2022 | 2021 | 5,465 | — | Outside these returns |

Together these are 29,717 m³. Of that, 22,252 m³ has a matching quarterly sum. The ministry is an upstream provider, so agreement checks the transcription and attribution. It supplies no independent measurement of volume.

The [2009 schedule, pp. 71–72](https://www.retsinformation.dk/eli/lta/2009/1314/dan/pdf#page=72), [2012, pp. 97–98](https://www.retsinformation.dk/eli/lta/2012/932/dan/pdf#page=97) and [2013, pp. 78–79](https://www.retsinformation.dk/eli/lta/2013/1398/dan/pdf#page=79) give the same WGS84 corners in degrees and decimal minutes. Convert minutes to degrees by dividing by 60. In UTM 32N the point is 252.2 m inside the nearest edge. Each of A_pg_231 and A_pg_793 gives 98.13% intersection over union and 9.68 m discrete Hausdorff distance to the historical polygon. The [2015 schedule, p. 35](https://www.retsinformation.dk/eli/lta/2015/287/dan/pdf#page=35) states limits, separate from removals.

The [boundary screen](Vugg-Scarp-decrees.csv) reads candidate headings and single east/north coordinate pairs from the four documents. Of 255 entries, 207 permit comparison with at least one valid Danish shape sharing a code. Of these, 84 reach 99% overlap. The other 123 include Tranesand. The cutoff is a diagnostic. Partial text, multiple columns, excluded subareas and changed boundaries can defeat automated parsing. Other than the Tranesand check these are candidates for visual review. The parser does not decide legal extent, which revision applied in a particular year, or modern entitlement.

## Recount the returns

[Ministry of Environment, common areas 2010–2019](https://mst.dk/media/cc2bwkkv/indvindingsmaengder-for-faellesomraader-2010-2019.pdf) · [800 annual rows](Vugg-Scarp-quarters.csv) · [open the viewer](https://syntaxswine.github.io/mineral-globe/#registers/scarp/quarters/542-EA)

There are 80 data rows on each of five pages and two years per page. Each quarter has two m³ fields, extracted and **of which** fill sand. Sum the four extracted amounts only. Row numbers start at 1 after the headers. Rows 34 and 35 retain 526-IA and its Delområde 1 separately. Four labels represent combined areas. The first code indexes the group in the interface and the full label identifies the extent. Compare only an explicit code or the corresponding joint note, not an uncoded year, similar name or a tonnes field. The comparison sums volume rows under the stated code and year. It cannot establish that their scopes are disjoint.

Of 800 comparisons, 326 have equal volume and 32 differ. One (Tørresø 2013) has two European references. Another 441 have no exact code and year, including 86 with positive Danish volume. Those gaps include uncoded European reports. Nine differences deserve a second look.

* 526-IA in 2012, 2013 and 2017 exceeds the first Danish row by exactly the second row's volume. That is consistent with a scope difference.
* In 2016 the two 526-IA differences cancel at 3,830 m³. The 520-AA and 548-AA residuals also cancel at 530 m³.
* [544-EA and 544-JA in 2019](https://syntaxswine.github.io/mineral-globe/#registers/scarp/quarters/544-EA) differ in opposite directions by 19,441 m³. Check A-DK1921 and A-DK1949 against the original returns. Cancellation does not establish a transfer, so neither value was changed.

The ministry PDF was readable as online text but the binary could not be saved. **quarters.txt is a transcription hash only.** Recreate its 400 headerless UTF-8 lines in page then row order as page,row,first-code and 16 comma-separated integer values, alternating extraction and fill in year and quarter order, with an LF after every line. The script reconstructs those bytes from the public register when the local transcription is absent. This tests the surviving record and calculations. Check original cells against the page links for independent verification.

## Mapping decisions

* [469 points](Vugg-Scarp-sites.csv) and 3,651 reports yielded 389 mapped references. Denmark contributes 163, Netherlands 84, France 34, Germany 29, Belgium 18, Poland and Portugal 14 each, Italy 10, Spain 8, Finland 5, Sweden 4, Estonia 3, Ireland 2 and Lithuania 1. Product information is absent for 165 mapped references. Country counts follow the provider. All 389 lack a single listed land-interior assignment. The spatial cross-check deliberately leaves them at sea.
* Of 389 mapped positions, the provider describes 99 as original, 99 estimated and 191 as centroids including estimates. No precision upgrade was made. The screen holds 39 points lacking positive removal, 25 coastal or inland hits requiring review, 7 regional reporting units, 4 without linked amounts, 2 coordinate conflicts, 2 name conflicts and one with only a tonne over a multi-year period. Original Italian coordinate fields differ from geometry by about 41 km and 23 km for 6 and 103. The German and Azorean name problems at 373 and 406 stay open. Two joint Q5B′/Q8A′ reports cannot establish a separate amount for 224. Positive reports and materials exclude unresolved joint rows and conflicting names.
* The 3,416 positive rows, 41 explicit zeros and 194 blank extraction rows retain separate permitted, requested and extracted fields in m³ and tonnes. Estimates, confidentiality, periods and qualifiers remain in notes. The web service rounds the permitted m³ fields of A-ES2 and A-ES9 to 595073 and 44424. The file gives 595073.21 and 44424.1. No aggregate production series was spliced into the globe's annual totals.
* [1,369 shapes](Vugg-Scarp-areas.csv) include exploration, inactive and undated areas. Compare the FileGDB, shapefile and WFS geometries by ID within 10⁻⁸ degrees, after normalizing line endings and a duplicated ID token. The versions share a provider. Six invalid polygons require MakeValid for analysis. Area uses the WGS84 ellipsoid. Small north-up plans use a local cosine correction and simplified rings. Use the source data for coordinates. [912 coverage tests with hits](Vugg-Scarp-overlap.csv) cover 347 points, with 233 point–shape pairs having at least one reported positive year between both stated endpoints inclusive. Year labels can represent longer reporting periods. A missing endpoint stays open. Neither a boundary hit nor coinciding years assigns activity to a license.

## The same Azorean area under two names?

[Point 406](https://syntaxswine.github.io/mineral-globe/#registers/scarp/sites/406) says Ferraria–Feteiras while its amount rows use Ginetes–Feteiras. The [São Miguel schedule, annex I, map 2](https://jo.azores.gov.pt/api/public/anexo/1405687098?filename=1.pdf#page=2) uses Ginetes. Convert the four published degree-minute pairs to WGS84 with west negative and project to EPSG:32626. The [nearest vertices](Vugg-Scarp-azores.csv) of A_pg_881 are 0.552–0.851 m away. All four are distinct, and the original outline contains 406. Joining the four points directly would omit the curved boundaries. The 70,000 m³ annual limit on that page is a ceiling.

The [regional 2001 report, Table 6](https://ot.azores.gov.pt/store/inc/docs_pota/123/REAA_2001.pdf#page=76) uses Feteiras and Ferraria and gives 50,002 m³ extracted under a 2000–01 heading. That volume recurs in the European 2001 entry. [Table 10 for 2002–03](https://ot.azores.gov.pt/store/inc/docs_pota/124/REAA_2003.pdf#page=76) gives 49,420 m³, while Europe gives 37,208 and 41,519 individually. The area link is strong. The time coverage and meaning of individual reports remain open. Keep the original point in review pending the survey-year crosswalk. These three documents were read online only. The corner comparisons replay from the four transcribed pairs and the archived European geometry. No PDF hashes are claimed.

For 373 the enclosing A_pg_602 supports the Markgrafenheide name on A-DE10 over the point label Kühlungsborn. The shape lacks start and end years. Check the original HELCOM area for 2011–15.

## Land quarries in Denmark

[USGS 2024, PDF p. 5](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-denmark.pdf#page=5) gives [eight entries](Vugg-Scarp-facilities.csv) for six IDs. The [national planning file](https://datavejviser.dk/katalog/danmarks-miljoportal/e86d8217-ed37-4b6d-9b74-36466cc6553a) has 837 digging areas and 484 areas of interest. [Nine North Jutland leads](Vugg-Scarp-zones.csv) preserve the object and version references, EPSG:25832 area and geographic extent. No planning centroid or island label became a new mine.

Read the [four decisions](Vugg-Scarp-decisions.csv) with the [regional index](https://rn.dk/da/Miljoe-Mobilitet-Uddannelse/Raastoffer/Tilladelse-til-raastofindvinding/Afgoerelser-om-tilladelser-efter-raastofloven).

* Mors, DNK0003, has two Imerys candidates. Skarrehage 2018-014697 p. 3 gives a limit of 30,000 m³/year. Its September 2019 amendment p. 1 and p. 7 map supersede the footprint, with 2.9 ha for extraction and 2 ha for restoration. Harhøj 2017-033764 p. 3 and p. 37 map give another location and 60,000 m³/year. Neither ceiling is measured output. An area of interest called Harhøj Vest cannot substitute for the permit map.
* At Mjels the 9 December 2022 decision pp. 1 and 3 supports a Dankalk operation spanning two permissions. One was transferred. The USGS lime and crushed chalk entries do not identify two separate pits. Check the actual parcel geometries and transfer record before marking working positions. At Aggersund the planning label alone is insufficient. Two operators share Fur in the yearbook. Nordsalling remains unplaced.

## Two ways that quartz can record more than one event

**Batum salt dome.** [J. Fabricius (1984), pp. 203–216](https://doi.org/10.3406/bulmi.1984.7752) reports primary fluid inclusions in quartz separated from salt core in well 1A. [Tables I and II](Vugg-Scarp-crystals.csv) separate Zechstein 2 and 1. The section is inverted (Fig. 2). Stratigraphic level is relative to the marker, not a drilled depth or a sequence of growth.

* [Read the individual rows](Vugg-Scarp-inclusions.csv). Table I p. 211 has 15 thermal values and Table II p. 212 has 13, excluding means. The text p. 210 says 29. Keep the discrepancy. The 231 fluid–gas inclusions of Fig. 7 are a separate summary with mean Th 98.1 ± 1.1 °C at 99% confidence and standard deviation 6.4 °C.
* Group chemistry comes from hydrate melting and the Ca–Mg chloride phase diagrams, pp. 207–209. The table headings give salinity in wt% and Ca:Mg. Record them directly without converting into a molar recipe or interpreting the ratio as a direct elemental assay. Respect the greater-than signs. Of 14 blocks, 13 give both chemistry fields. Block 8.3 has a question mark and no ratio. The text discusses possible underestimation where a halite cube is absent. It gives no key for reassigning that caveat to individual thermal rows.
* The author equates the halite dissolution temperature with trapping temperature Tt in this setting. Derive bubble disappearance temperature by subtracting ΔT. Replay the calculated pressure in MPa from the printed dP/dT times ΔT. Table means and arithmetic on the printed values can differ. In 3.11 the two Tt values are 157 and 164 °C, averaging 160.5 against 162 printed. In 7.14 II the five rows give 154.4 against 155. No alteration to the published cells.
* Compare 7.14 I and II at the same −30 m level. The first reports >45 wt% and 2:1, the second 40 wt% and 1:1. The suffixes alone cannot establish which fluid came first. Fabricius p. 206 associates fine anhydrite tablets with early joint growth and a second texture with later metamorphism. A sample-level texture key is still needed. A daughter salt crystal appearing during cooling inside an inclusion is a different event from an external overgrowth.

**Danish Central Graben.** [Therkelsen, Andsbjerg & Andersen, GEUS 2002/14, pp. 21–26](https://data.geus.dk/pure-pdf/18419_GEUS_R_2002_14_opt.pdf#page=21) gives [well summaries](Vugg-Scarp-wells.csv) attributed to unpublished Fabricius analyses. Shared chemistry keys identify a single statement spanning populations or wells. No individual measurements were reconstructed. The p. 21 and p. 22 quartz statements count once.

In Gert-1 an average of 101 °C at quartz cement onset reappears in one of two calcite-vein populations. The other population averages about 55 °C. Comparing those summaries cannot date a pulse. The [growth observations](Vugg-Scarp-growth.csv) distinguish main quartz preceding feldspar dissolution from minor quartz growing into the resulting pores. In the Ravn-2 discussion euhedral quartz and calcite in baryte veins suggest both preceded the baryte. Their mutual order remains open. The broader cement description allows simultaneous growth.

Compare the [baryte case](https://syntaxswine.github.io/mineral-globe/#registers/scarp/wells/6) with [the pinned Vugg starting point](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L4910). A 120 °C start falls near one of the reported 70, 123 and 153 °C readings. The authors infer salinity above 25 wt% NaCl equivalent, possibly reaching 45, and warn about leakage or stretching. A starting input of 4.5‰ in a different setting cannot be verified by this resemblance. No recipe change follows.

## Archive check and replay

[Bukuka](Vugg-Scarp-archive.csv) · two fresh NedraDV snapshots repeat the two reserve passages in the [earlier check](Vugg-Belgium.md). Compare full paragraph text after collapsing whitespace, using inventory 7858 and protocol 1344 as anchors. These repeated passages do not connect the 1956 survey or pit 18 to Buk-4. Continue with the numbered working plan and specimen register.

Run from [source/occurrences](source/occurrences). `python scarp.py` rebuilds the compact reader from the checked tables, recalculates the sensitivity test and verifies selected identities and arithmetic. `node check_scarp.cjs` renders all routes, independently tests the margins and re-adds quarterly and linked annual amounts. The public release includes gzip-packed data for offline reading. The source register and CSVs are separately downloadable.

For full replay populate the ignored scarp103 directory with the [registered files](Vugg-Scarp-sources.csv) and verify SHA-256 before using `python scarp.py --sources`. Use the project's Python environment including pyogrio, Shapely 2.1, pyproj and lxml, the base world polygons used by yearbook.py, and Poppler pdftotext. The two publisher image URLs returned PNG data under .jpg names. Some endpoints and metadata can change. Only the surviving transcription can be replayed for the quarterly PDF. The earlier NedraDV comparison uses the previous raw files if available. Human readings of figures, tables and passages are explicit in [scarp.py](source/occurrences/scarp.py). A successful rebuild tests reproducibility, not an independent reading of those sources.
