# From a tank to a mine, from a vein to a fluid

[Explore Site 54](https://syntaxswine.github.io/mineral-globe/#registers/kachin/groups/MMR0378) · [Mawchi water](https://syntaxswine.github.io/mineral-globe/#registers/kachin/isotopes/O8) · [Survey register](https://syntaxswine.github.io/mineral-globe/#registers/kachin/sites) · [Source files and retrieval hashes](Vugg-Kachin-sources.csv)

This release adds **956 facility references in 11 countries**. The count describes records. A facility can span several pits and a working can appear in multiple inventories. No count here estimates all workings, current production or illegal activity.

## Myanmar · reading the footnotes

The [USGS 2024 Yearbook data](https://doi.org/10.5066/P1KEQASH) supply 302 Myanmar mine and quarry IDs under the source label Burma. There are now 253 links including four earlier ones. The [49 unplaced IDs](Vugg-Yearbook.csv) include 32 rare earth groups and 17 other listings. Search for code MM and a blank site. The separate country inventory has 343 records from five sources.

The [printed chapter](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-burma.pdf#page=8) lists 272 rare earth facilities in Kachin and six in Shan. Their names follow the same order as MMR0101 through MMR0378 in the downloadable table. Site numbers in those names, Yearbook IDs and the numbers **inside** the Location Footnote have distinct meanings. The footnotes cite [Padilla & Lederer, 2025](https://doi.org/10.5066/P1BSFNQ2). That survey locates leachate collection and precipitation tanks on satellite imagery. It has no field that serves as a permanent tank identifier.

1. Read [the original delivery](https://www.sciencebase.gov/catalog/file/get/68939e37d4be0248ffcc819f) in archive order. Verify the nested shapefile ZIP and metadata XML against the USGS MD5s. Read each big-endian record number in REELeachTanks_20250912.shp. Check its Point geometry against GDAL and the DBF. Preserve both coordinate representations. Avoid resorting the rows.
2. Test two interpretations of every reference list. With one-based SHP numbers all 278 match the published state and earliest year. The median through-2024 span is about 105 m and the maximum 914.42 m. With zero-based FIDs only 277 match state and 251 match the earliest year. The full-list median span under that alternative is 7.8 km and the maximum exceeds 446 km. The reference numbering is inferred for this delivery. It is unsafe to reuse after a re-export.
3. All 3,614 references are distinct. Restrict to dates through 2024 and the 3,498 observations reproduce **every** printed pit count. The 116 remaining observations are dated 2025 in ten groups. MMR0378 reports two pits. Only two of 28 references are through 2024. This check supports the numbering and a date cutoff. A tank still does not demonstrate one physical pit, and imagery dates alone cannot establish the beginning of extraction.
4. The Yearbook describes two clustering scales. Test individual distance thresholds using WGS84 geodesic distances and connected components on the through-2024 points in each cited list. At 25 m, MMR0149 yields three against four and MMR0156 yields one against two. At 250 m, MMR0114 has two components. These diagnostics do not reproduce an unpublished two-stage algorithm. Keep the supplied membership and cluster counts.
5. The location rule chooses a high-confidence observation through 2024 with minimum total geodesic distance to all observations in that interval, breaking ties by SHP number. This yields **241 Kachin and five Shan references**. Confidence applies to image classification. All 278 facilities retain the Yearbook's assumed activity. Uncited observations, including all 3,089 Chinese survey points, stay outside the map count. Plot symbols show cited positions in an approximate local projection. Calculations use the original coordinates.

[Group checks](Vugg-Kachin-groups.csv) include competing FID results and PDF pages. [All 9,744 observation rows](Vugg-Kachin-tanks.csv) retain imagery source, acquisition date, confidence, ID evidence and boundary checks. The global Natural Earth screen places 540 of the 6,655 Myanmar observations in China. That includes 340 citations in 28 groups and 20 selected references. Keep the global [point exceptions](Vugg-point-review.csv). Both more detailed checks agree with the source state for every mapped group. Four points at [Site 194](https://syntaxswine.github.io/mineral-globe/#registers/kachin/groups/MMR0341) fall outside the MIMU townships and inside geoBoundaries Kachin. That group also lacks a high-confidence reference. No coordinate was moved.

Township and district names are derived by point containment against Myanmar Information Management Unit (MIMU), [Myanmar administrative boundaries via OCHA HDX](https://data.humdata.org/dataset/cod-ab-mmr), CC BY-IGO. The second state check uses Myanmar Analytics Project and [geoBoundaries ADM1](https://www.geoboundaries.org/api/current/gbOpen/MMR/ADM1/), 2019, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The latter file is incomplete nationally. Only the two relevant states are needed. These derived comparisons express no endorsement or determination of boundaries.

## Ten-country facility survey

[USGS SWAsia](https://doi.org/10.5066/P9OCRYYO) was published in 2022. Its facility metadata give 15 September 2021 as the reference date. Read the layer actually named SWA_Mineral_Facilties in both the geodatabase and the SWA_Mineral_Facilities layer package. All 2,139 rows agree on OBJECTID, attributes and position. Use DsgAttr02 for commodity and DsgAttr03 for form. DsgAttr01 is a broad class. The [screen](Vugg-Kachin-screen.csv) keeps 736 mine and quarry rows plus 16 explicitly mixed with processing. A mixed marker may represent the plant.

**Unresolved catalog checksum.** All three inputs used here pass the published MD5s, including the layer-level metadata ZIP. The separate collection-level [SWAsia_GIS_metadata.xml](https://www.sciencebase.gov/catalog/file/get/63891269d34ed907bf78e9cc?name=SWAsia_GIS_metadata.xml) is excluded. On 27 December 2026 UTC its direct links and the [complete archive](https://www.sciencebase.gov/catalog/file/get/63891269d34ed907bf78e9cc?download=true) delivered identical 247,429-byte files. The [catalog](https://www.sciencebase.gov/catalog/item/63891269d34ed907bf78e9cc?format=json&fields=files) gives MD5 `295f0d559929835ee40050812f95e23f`. The received XML has MD5 `efd1db3814d89d531ff29acd85a305d3` and SHA-256 `02bc1ae2883ddd2d1eeb5cfa9ce03c8907e1c462023c76ced5163300ca4c2f49`. The reason remains unknown.

[752 features](Vugg-Kachin-features.csv) reduce to [719 IDs](Vugg-Kachin-sites.csv). Preserve every feature and location citation. Mapped references include 444 approximate and 266 called exact in the metadata. The latter label conveys no surveyed accuracy. Retain 595 assumed active, 93 care and maintenance and 22 development records as historical statuses.

| Country | Added | Held | New Yearbook links |
| --- | ---: | ---: | ---: |
| India | 249 | 2 | 6 |
| North Korea | 120 | 4 | 3 |
| Iran | 92 | 0 | 12 |
| Afghanistan | 75 | 0 | 2 |
| Indonesia | 68 | 2 | 5 |
| Pakistan | 38 | 0 | 1 |
| Thailand | 33 | 0 | 0 |
| Laos | 23 | 1 | 1 |
| Cambodia | 8 | 0 | 0 |
| Nepal | 4 | 0 | 0 |

PRK010, PRK060 and LAO023 have competing locations under one ID. PRK060 even carries two names. IND351 and IND735 disagree between attributes and feature geometry by more than 0.000001°. IDN115, IDN125, PRK059 and PRK118 fail the country screen. No first-row or nearest-point substitution.

[36 identity comparisons](Vugg-Kachin-links.csv) retain both editions. Thirty SWAsia links use country, name, operator, division and a shared commodity. The [Indo-Pacific inventory](https://doi.org/10.5066/P13YRCDU) supplies three more. For Kalaw see p. 8, Heinda p. 12 with the inactive footnote on p. 13, and Mawchi p. 13 of the Myanmar chapter. Keep Dawfu, Tagaung Taung and the Loikaw tin-tungsten listing open. A linked commodity does not transfer every product, operator or status across dates.

## What did the water record?

[Myint et al. (2018)](https://doi.org/10.1016/j.oregeorev.2018.03.014) studied Mawchi. Use [the accepted manuscript](https://eprints.gla.ac.uk/166064/1/166064.pdf) and PDF indices, which differ from printed page numbers. IPP-MMR011 is a mine reference, with no position inferred for a vein or sample.

- [Table 1](Vugg-Kachin-assays.csv), PDF 64, contains 51 assays across 34 vein labels. Read the two halves separately, retaining merged labels and level numbers. Sn plus WO₃ equals the published total in every row. No shared sample key supports joining these levels to inclusion chemistry.
- [Table 2](Vugg-Kachin-sulfur.csv), PDF 65, has 45 mineral δ³⁴S values. Methods on PDF 20–21 distinguish conventional and laser combustion. Table 2 and the discussion on PDF 32 put two lighter measurements under chalcopyrite I and six heavier ones under II. **Section 6.3.1 and Fig. 10 reverse the labels** (PDF 29, 61). Figure 10 also labels six galena results against seven rows. Keep the printed cells, repeated IDs and disputes. No dissolved sulfur concentrations follow.
- [Table 3](Vugg-Kachin-isotopes.csv), PDF 66–67, supplies 35 rows. Only five cassiterite, five wolframite and two quartz δD values come from inclusion water. The authors heated mineral separates under vacuum above 700 °C, reduced water to hydrogen and measured it on a VG 602D (PDF 21–22). They estimate about ±5‰ for these extractions. Each result can integrate multiple inclusions. Three tourmaline measurements use a different protocol on mineral hydrogen. Twenty δD cells are blank. Temperature footnote 1 is average homogenization and 2 is an assumption from paragenesis. Every water δ¹⁸O value is calculated.
- Cassiterite reaches −98‰ in the table and discussion (PDF 35) versus −86‰ in the results (PDF 30). Keep the two 07-4 quartz rows apart. The prose gives two higher-precision hydrogen values with no explicit row mapping. A mostly primary population is still a bulk extraction. The authors discuss mixing of magmatic and meteoric waters. Those interpretations cannot specify a complete starting fluid.
- [Seven microthermometry groups](Vugg-Kachin-thermal.csv) retain printed ranges and censored limits. The two Mawchi fluorite populations overlap in homogenization temperature despite differing in salinity. Do not match them to fluorite generations on colour. The [2025 Mosakhee study](https://maas.edu.mm/Research/Admin/pdf/26.%20U%20Aung%20Zaw%20Myint%20%28279-286%29.pdf#page=4) measured 41 quartz inclusions at a different prospect. Its results give 231–300 °C, the abstract 215–300 °C. The upper salinity bound is strictly below 10 wt% NaCl equivalent.
- [28 local relations](Vugg-Kachin-growth.csv) include 24 sequences and four open orders. Pyrite II can replace wolframite locally and overlap another generation. Figures 5–6 and §5 supply the text and caption evidence. The chalcopyrite type attached to Fig. 6e also differs between text and caption. No global chronology is inferred.

## Replay

[Source receipts](Vugg-Kachin-sources.csv) give archived URLs, dates, byte counts and SHA-256. Keep original bytes under source/occurrences/kachin53 with .url and .time sidecars, and the existing Yearbook and Natural Earth inputs. For the printed chapter save the per-page normalized PDFium text as my24-text.json, using pages in [the study reader](source/occurrences/kachin_studies.py). Run the normal mine and association builds. [The checker](source/occurrences/check_kachin.py) runs under `python check_workings.py --sources` and compares the public data, raw points, both USGS deliveries and independent Poppler table reads. The map logic is in [kachin.py](source/occurrences/kachin.py) and [sw_asia.py](source/occurrences/sw_asia.py). Raw imagery is not redistributed.
