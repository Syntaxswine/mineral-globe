# What can a list tell us about an overprint?

[Compare six pairs](https://syntaxswine.github.io/mineral-globe/#registers/orebody/pairs/299409) · [Inspect a contact](https://syntaxswine.github.io/mineral-globe/#registers/orebody/events/cut) · [Enter the Coscuez district](https://syntaxswine.github.io/mineral-globe/#registers/orebody/portals/CEB-10) · [Trace a fluid reading](https://syntaxswine.github.io/mineral-globe/#registers/orebody/inclusions/IF2-3)

At Cunas, a veinlet of albite ends against calcite. A photograph and its caption preserve which mineral came later. A locality list would preserve both names and lose the contact. Can we recover useful field questions from that much thinner evidence?

## Six comparisons in 54 areas

Start with the [Mineral Layers source rows](Vugg-Overprint-records.csv). Keep all 2,576 eligible MED appearances across 54 windows, representing 1,730 distinct locality IDs. Preserve unlisted as a reporting condition. For each appearance read the complete name set from the [pinned MED export](Vugg-Overprint-inputs.csv) at the exact tab-delimited row. The [matches](Vugg-Orebody-hits.csv) include the original number of names, the subset needed here and a hash of the sorted set. The focus mineral stays in this count. These are lists of reported minerals across the locality, potentially from different rocks, depths and decades.

For each of [six reference observations](Vugg-Orebody-events.csv), count lists containing both names. Next use the 446 same-parent comparisons among the [566 close comparisons](Vugg-Lavra-pairs.csv). Require the first name on both sides, then look for the second on just one side. This reverses the usual question about a focus mineral. It asks whether we can hold a possible substrate constant while the putative replacement changes. A shared parent is a locality-label check. It cannot hold composition, protolith or weathering constant.

| Reference observation | Areas with both names on a list | Pairs sharing first name | One-sided reports |
| --- | ---: | ---: | ---: |
| Cunas, calcite cutting and replacing albite | 21 | 92 | 6 |
| Cunas, dolomite corroding albite | 8 | 92 | 2 |
| Río Frío, covellite replacing bornite | 7 | 0 | 0 |
| Follow-up at Río Frío, hematite around magnetite | 24 | 73 | 6 |
| Cunas, parisite-(Ce) intergrown with quartz | 3 | 0 | 0 |
| Bukuka, monazite and quartz in two generations | 11 | 20 | 0 |

The last two examples carry no inferred direction. The MED query for Bukuka's comparison uses the narrower monazite-(Ce) label. Figure 6 identifies generic monazite. The end member is a search choice. For L06 it also coincides with the focus, recorded in `uses_focus`. An empty comparison set says nothing about geological prevalence. See all [324 tests](Vugg-Orebody-tests.csv) and [54 summaries](Vugg-Orebody-windows.csv).

### Where to look next

The first eight [one-sided comparisons](Vugg-Orebody-leads.csv) represent just three [distinct pairs](Vugg-Orebody-pairs.csv). In a subsequent check, an iron oxide texture from a different micrograph in the same Río Frío paper yielded another six appearances at three more pairs. The second name always appears on the longer list. The list lengths below include the second name itself, so a difference of one can arise mechanically. This small selected set cannot estimate the rate of real overprinting or show that cataloguing explains the result.

| Localities, both names first | MED rows | Reported names | Separation | One-sided report |
| --- | --- | --- | ---: | --- |
| Li 04 and 06, Norway | 90052 / 90054 | 16 / 9 | 132.8 m | Calcite |
| Mølland 12 and 13, Norway | 90631 / 90632 | 6 / 5 | 139.5 m | Calcite |
| Biléric and Le Fons, Groix, France | 53243 / 53249 | 16 / 3 | 167.5 m | Dolomite |
| Bratthagen 1 and 2, Norway | 94742 / 94743 | 61 / 26 | 144.5 m | Hematite |
| Swamp No. 1 and No. 2, Maine | 217920 / 217919 | 17 / 15 | 54.7 m | Hematite |
| Yedlin and Standpipe Hill, Maine | 217931 / 217917 | 19 / 18 | 168.1 m | Hematite |

At Mølland, dropping calcite leaves five names on each side. The other differences still matter. Mølland 12 reports aeschynite-(Y) and 13 reports beryl. [Bjørlykke 1935, Table 18 p. 302](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=92) moves from Mølland 11 to Ljosland 1. Entries 63 and 64 on [p. 232](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=22) belong to Ljosland. There is no blank cell to treat as a negative observation for Mølland 12 or 13. First find the later workings on a plan. Compare in-place albite in equivalent zones for truncated twins, rims and cross-cutting calcite. At Yedlin, first reconcile a locality with a group of workings. Neither pair can inherit the chemistry or chronology of a Colombian mine.

## Direct fluid evidence and its limits

**Río Frío, Payandé, Colombia.** [Alvarán Echeverri, Naranjo Sierra and Zapata Cardona, 2011](https://revistas.unal.edu.co/index.php/rbct/article/view/29247), [Table 2, p. 15](https://revistas.unal.edu.co/index.php/rbct/article/download/29247/29500#page=9). The publisher PDF and the saved mirror agree byte for byte. The [24 readings](Vugg-Orebody-inclusions.csv) follow the rules across the merged sample column, checked visually and by PDF geometry. IF 1 and IF 2 each have six rows, IF 3 has ten and IF 4 has two. The suffix in IF2-3 is our row within sample, not a published inclusion identifier. The associated ore minerals apply to the sample. The measurements come from a Linkam THMS 600 stage (PDF p. 3).

* Sixteen primary quartz rows, one secondary quartz row, five secondary calcite rows and two primary garnet rows. IF2-3 gives 198.3 °C with a primary quartz label, outside the 270–320 °C interval in §6.2. IF1-2 retains the unusual 1.001 g/cm³.
* IF4-1 and IF4-2 print final ice melting at −25.9 and −25.3 °C. Section 6.1 instead gives −17.3 to −16.9 °C. The numeric homogenization value is 589 °C in the table and 580 °C in §6.1. Keep the other reading as greater than 600 °C. No estimate replaces that bound.
* For ice depression x in °C between 0 and 21.2, compare the reported salinity with 1.78x − 0.0442x² + 0.000557x³, following the [earlier arithmetic check](Vugg-Lavra.md) and its source (uf3.pdf, PDF p. 70). All 22 in-range readings differ by at most 0.00770 percentage points. Exclude the two garnet cells. A close calculation does not demonstrate a binary solution, identify individual dissolved ions or give a trapping pressure.

**Cunas, Maripí, Colombia.** [Romero Ordóñez et al., 2021](https://doi.org/10.15446/esrj.v25n2.90210), pp. 142–144, 150–151 and 154. [Table 4](Vugg-Orebody-cunas.csv) holds nine columns with 15–57 observations apiece. The primary emerald salinity column has 57 observations, a mean of 40.5 wt% NaCl equivalent, standard deviation 1.8 and range 38.6–43.4. The abstract gives about 39 and density 1.03 g/cm³. The conclusion gives 40.5 and 1.06859 g/cm³. Keep those descriptions separate. The Chaix-Meca MTM 85 stage and Raman methods are on PDF p. 4. Raman detects CO₂, N₂ and CH₄ in quartz but only CO₂ in emerald, where the beryl spectrum limits the other determinations. Halite is the dominant reported daughter salt. No pairing of column means produces an individual fluid. No sample here is assigned to Coscuez.

**Bukuka, Russia.** [Yurgenson 2021, pp. 93–94 and Fig. 6](https://doi.org/10.24930/1681-9004-2021-21-1-90-102) describes a 2014 visit, 143 samples and two composites. [Table 1](Vugg-Orebody-bukuka.csv) reports solids in ppm. Tungsten is 9,040 against 2,480 while bismuth is 454 against 619. Only nickel fails a direct rounding check at the precision printed (35 / 34 = 1.0294, printed as 1.1). The printed inputs may themselves be rounded. The article prints the chemical method as “ISP MS”. The paper's early БК-22 and later БК-16 associations have distinct specimen labels. Its map follows Ontoev 1974. None supplies the missing key from [pit 18 sample 3/56 to Buk-4](Vugg-Bukuka-trace.csv). Seek a field ledger, specimen accession or a vein plan keyed to the 2019 study. No solid assay enters a fluid recipe.

## Colombia from title to entrance

The [country ledger](Vugg-country-coverage.csv) rises from 739 to 6,065 public records for Colombia. The additions comprise 5,317 title interiors and nine inspected entrances. They can overlap one another and earlier inventories. Keep the two layers separate when counting operations. A title location alone is insufficient to mark a pit, assert present activity or identify the operator of a nearby working.

1. Compare [two hosted title snapshots](https://gisanm.anm.gov.co/server/rest/services/Hosted/T%C3%ADtulo_Vigente/FeatureServer/0) with [ANM WebGIS layer 4](https://geo.anm.gov.co/webgis/rest/services/ANM/ServiciosANM/MapServer/4). The older hosted item, modified in July 2024, gives 10,758 reference rows. Retain every match for the same process. The June 2025 hosted edition has 6,797 polygon records and the December 2026 WebGIS retrieval has 6,242. Check each paged response against the ID inventory. [History](Vugg-Orebody-history.csv) preserves 5,958 in both, 839 hosted only and 284 WebGIS only. Absence in a comparison does not date a closure. Use WebGIS where present. The 2024 reference list alone cannot add a marker.
2. Require active exploitation stage in the chosen edition, a usable [material description](Vugg-Orebody-gloss.csv), valid MAGNA-SIRGAS rings (EPSG 4686) and area agreement on GRS80 within the larger of 0.02 ha and 2%. For the [published title points](Vugg-Orebody-titles.csv), 4,549 supplied centroids pass containment. Another 713 need an interior alternative. Keep the original centroid and displacement. For 55 more the supplied comparison lacks a centroid. Test the rounded point again.
3. Cross-check the point against a unique [municipality](Vugg-Orebody-places.csv), department, the reported names and the atlas country screen. Normalize case, accents and punctuation in matching. Require one corresponding official point for each of 28 selected name aliases. DANE boundaries via geoBoundaries describe 2020 and may disagree with later records. The mapped set spans 760 municipality codes and includes 538 titles visible only in the 2025 comparison. Keep 1,764 cases off the globe including 1,497 at other or unspecified stages and 221 with status issues. Retain the separate spatial reason even where a title-stage issue controls the decision.

### Which outlines still need a name?

Colombia has 213 [screened footprints](Vugg-footprint-coverage.csv). The new title points add 38 [point–footprint pairs](Vugg-footprint-points.csv) and reduce the count without an interior marker from 186 to 174. In the separate [Maus comparison](Vugg-Maus-coverage.csv), 105 new pairs reduce the number without a marker from 200 to 172. The subset lacking an interior position or overlap with the other tested polygons falls from 158 to 137. These are spatial leads only. A title marker inside a disturbed area does not name the excavation, and a polygon without a marker can lie entirely within a known concession. For the next pass, intersect the actual title boundaries and seek an inspection report for each proposed match.

### Why the entrance can disagree with the title

[ANM PARN 1206 of 12 December 2024](https://anm.gov.co/sites/default/files/atencion_minero/AVISO%20WEB%20No%20027-2025%20PAR%20NOBSA.pdf#page=87), within the EDL-112 administrative record, describes 13 [entrances](Vugg-Orebody-portals.csv) inspected 22–25 October 2024. Compare the table on PDF pp. 87–93 against repeated coordinates on pp. 97–98. Preserve original strings. Rejoin split decimal digits, treat longitude as west and convert national grid easting and northing from EPSG 9377 to 4686. Twelve coordinate pairs agree within 1 mm, consistent with two representations of the same position. That gives no field accuracy estimate.

| Held portal | Why it stays off the globe |
| --- | --- |
| 1 · Sufrimiento | The narrative repeats El Encuentro coordinates. The tabulated point lies only 0.55 m from a boundary. |
| 7 · Aventureros | Both representations place it in GIF-121. The text refers to GIF-112. |
| 9 · La Reforma | The coordinate forms differ by 2.15 m. |
| 11 · Nueva Esperanza | Both forms fall in 122-95M, with the grid position 3.54 m inside, while the narrative places the entrance in EDL-112. |

The [inset](Vugg-Orebody-shapes.csv) clips the WebGIS outlines to a 1,220 by 1,500 m frame with origin E 4,871,800 N 2,179,800. Compare the reported distance down a working with first intersection on a horizontal line from the grid point at the reported initial azimuth clockwise from grid north, limited to 1,300 m. Report versus projection gives 14 versus 0.79 m at Sufrimiento, about 50 versus 78.20 m at La Reforma and 10 versus 16.56 m at Saboré. The projection is a sensitivity test. A tunnel traverse with slope, turns, distance convention and a contemporaneous boundary could resolve the differences. The globe draws no underground routes.

Puerto Rico was described as flooded during that visit. In a separate matter [ANM VSC 051, 13 March 2026, §2.2b](https://saportalanm.blob.core.windows.net/public-files/doc_documentos_anm/VSC-51_2026.pdf#page=15) requires action on rising water in the Coscuez mine. Neither statement measures today's water level.

### Which operation and which output?

* [USGS facility COL0034](Vugg-Yearbook.csv), raw row 4019, names Coscuez Mine, Fura de Colombia, emerald and Boyacá. [The inspection record, PDF p. 81](https://anm.gov.co/sites/default/files/atencion_minero/AVISO%20WEB%20No%20027-2025%20PAR%20NOBSA.pdf#page=81), records a party referring to Fura Gems and 122-95M together. [VSC 051 p. 1](https://saportalanm.blob.core.windows.net/public-files/doc_documentos_anm/VSC-51_2026.pdf) names Coscuez S.A. and San Pablo de Borbur. Emerald compensation filings also pair this code with Coscuez. Link to the title at operation scale only. Separate the legal names and the neighboring EDL-112 concession. The Yearbook status predates the March order.
* [Puerto Arturo](https://www.anm.gov.co/sites/default/files/DocumentosAnm/AUT-350-363_2024.pdf) is explicitly 121-95M in Muzo. A title listing Muzo and Quípama does not settle the extent of the Yearbook Muzo facility COL0035. [Fifteen of Colombia's 17 IDs](Vugg-Yearbook-gaps.csv) still require placement.
* [RUCOM](https://www.datos.gov.co/d/42ha-fhvj) returns 12,914 [rows](Vugg-Orebody-rucom.csv) under 2,807 exact process codes. The query omits personal names. The 582 rows agreeing on process, the marker's municipal code and a normalized material label represent 235 titles. “Carbón” versus a specific coal grade, another municipality under the same title, or different terms for construction materials can defeat the strict test. Preserve these as separate review reasons. Authorization is independent of production.
* [The national returns](https://www.datos.gov.co/d/r85m-vv6c) are preliminary. Of 79,929 rows, [76,587 carry pooled IDs](Vugg-Orebody-funnel.csv) including case variants. Retain the [3,342 project-specific records and 1,335 pooled emerald records](Vugg-Orebody-fees.csv) in the reader. Keep exact project spelling, town, material, period, payment and volume strings. Code matching does not imply commodity or vintage agreement. Pooled volumes never flow into titles.
* Bogotá appears in 207 of 280 emerald filings before October 2016 and none of the 1,067 later filings. ANM's metadata links that change to the reporting of origin. Earlier rows include some other towns too. [Quarter counts](Vugg-Orebody-quarters.csv) describe reporting, including potentially incomplete recent quarters. Four rough emerald compensation rows for 122-95M in 2024 Q3 through 2025 Q2 (prod1.csv rows 24650–24653) all show `- 0` for volume. A 121-95M royalty entry (row 22244) gives 209,503.18 carats of **cut** emeralds for 2023 Q3. Neither identifies the volume of rough stones taken out of an individual opening.

## Verification

[65 source files and exact request URLs](Vugg-Orebody-sources.csv) · [89 page hashes](Vugg-Orebody-pages.csv) · [Extraction, comparisons and verification](source/occurrences/orebody.py) · [Reader tests](source/occurrences/check_orebody.cjs)

Use the repository's Python environment from `source/occurrences`. Run `python orebody.py` to recompute the comparisons, verify saved tables and check the compact reader. Run `node check_orebody.cjs` to exercise the reader. With Playwright and Chromium installed, add `--browser` for the offline phone and desktop round trip through the globe and Mineral Layers. For original replay, restore the matching source bytes at the relative paths in the file register, verify their SHA-256 values, and supply the pinned `MED_export.csv`. Run `python orebody.py --sources`. The source path uses Poppler, pdfplumber, pyproj, pyogrio and Shapely. Only use `--write` to regenerate a reviewed edition. CSV row numbers count the header as 1, JSON features start at 1 within each returned page, and PDF page numbers count from 1. PDF page hashes use Poppler layout output. Row hashes use compact UTF-8 JSON in source order unless the column is explicitly a text hash. The entrance hash covers the assembled observation text. No archive bytes or personal operator names are needed for the reader.

Dynamic endpoint contents can change even at a fixed URL. Compare file digests before replay. The two hosted item dates describe metadata and the WebGIS date describes retrieval. Raw files stay outside the repository. Figures, observations, calculations and unresolved joins are kept separate.

Colombian mining information from Agencia Nacional de Minería. [DIVIPOLA](https://www.datos.gov.co/d/gdxc-w37w), RUCOM and national returns are adapted by filtering, matching, translating and grouping under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Those adaptations retain that license. Municipal geometry checks use [DANE via geoBoundaries](https://www.geoboundaries.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All original sources, including the [archived geometry URL](Vugg-Orebody-sources.csv), remain identifiable. No agency endorsement is implied.
