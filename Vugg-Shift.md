# When a mine listing moves

[World changes](https://syntaxswine.github.io/mineral-globe/#registers/nile/bearings/All) · [Show mine listings](https://syntaxswine.github.io/mineral-globe/#icmines) · [Processing only](https://syntaxswine.github.io/mineral-globe/#icplants) · [Review the 70 held positions](https://syntaxswine.github.io/mineral-globe/#registers/nile/held/ICMM05062)

A tin mine in Nova Scotia moved 222 km in a global inventory. Four months later, its position changed again. Which edition would you use to find the mine?

## What the public files contain

The [ICMM release page](https://www.icmm.com/en-gb/research/data/2025/global-mining-dataset) provides three public workbooks. The [November report, Table A1](https://www.icmm.com/website/data/2026/research_global-mining-dataset-2.pdf#page=14) distinguishes each public subset from the complete inventory.

| ICMM edition | Worksheet | Public records | Complete inventory | Latitude, longitude | Commodity columns |
| --- | --- | ---: | ---: | --- | --- |
| [September 2025](https://www.icmm.com/website/data/2025/global-mining-dataset.xlsx?cb=155138) | External | 8,508 | 15,188 | E, F | I–K |
| [July 2026](https://www.icmm.com/website/data/2026/global-mining-dataset-1-5.xlsx?cb=155142) | Global Mining Dataset v1.5 | 7,104 | 12,000 | F, G | K–M |
| [November 2026](https://www.icmm.com/website/data/2026/global-mining-dataset-2.xlsx?cb=155137) | Dataset Version 2 | 7,270 | 11,672 | E, F | J–L |

[All 22,882 public rows](Vugg-Shift-entries.csv) retain the sheet row and source strings, including the July-only Contains column. The [ID index](Vugg-Shift-index.csv) links 9,135 exact IDs. Version tags 1, 15 and 2 denote the three workbooks in date order. Murchison, ICMM07721, has a Unicode minus in September and a damaged encoding in July. Its distance calculation alone interprets both as −23.8901°. The register retains both strings. It has no November point.

In [the July to November comparison](Vugg-Shift-pairs.csv), 6,675 IDs recur, 429 disappear and 595 appear. Two returning IDs, Radomiro Tomic and Renström, also occurred in September 2025. These are changes in published coverage. They cannot date the start or end of extraction. A recurring ID can describe a revised group of facilities. The November methodology, PDF 16, describes clustering, including a 2.5 km radius and coordinate averaging, and changes to the basis of confidence ratings.

### Why positions need a second look

[Recompute each change](Vugg-Shift-changes.csv) from the two named rows on WGS84. Bearings are initial azimuths clockwise from true north. Commodity and facility comparisons use distinct, lowercased, whitespace-normalized semicolon tokens. Rank and duplicates do not affect this comparison. We keep the original fields for inspection. A changed term can reflect vocabulary alone.

* **448** common July and November IDs move over 1 km when distances are rounded to the nearest metre. **81** move over 10 km. With no rounding the counts are 453 and 87. Nine distances are within half a metre of 1 km. Both decisions are preserved for that threshold.
* **391 of 448** initial bearings lie within 0.01° of a multiple of 45°. **386** of these distances also fall within 1 cm of a multiple of 10 m. The tolerance describes the numbers in the files. Ground positions have much greater uncertainty. The pattern was noticed during exploration. Its cause is unknown.
* Of the 448, **42** go from neither mining polygon layer to both, and **eight** make the opposite change. Imagery dates, incomplete outlines, facility scale and shifts between a pit and its associated infrastructure could each matter. Polygon agreement cannot validate an identity.

[The spatial table](Vugg-Shift-land.csv) tests all editions. Each point must be strictly inside the published polygon to count. Natural Earth 1:10m map units use ISO_A2_EH, including unmatched labels, as an initial screen. Maus v2 uses valid polygons in EPSG:4326. Tang & Werner v2 uses valid polygons of at least 100 m² in EPSG:6933. See [the footprint methods and attribution](Vugg-Maus.md). A blank is a missed intersection. Several land features can belong to the same operation.

Only November entries are candidates for pins. We hold 47 with no map-unit interior, 15 where the returned labels exclude the source country code, and the eight moves out of both mining outlines. This conservative screen can withhold plausible locations. [Los Pelambres](https://syntaxswine.github.io/mineral-globe/#registers/nile/facilities/ICMM01683) is an example. Both mining layers cover the point. It is 1.23 km from the [Chilean installation](Vugg-Cove.md) and the simplified boundary returns Argentina. The original coordinates stay available. No substitution follows.

### Where to look next

[Country totals](Vugg-Shift-countries.csv) cover the globe’s 250 reference labels including XK. ICMM supplies 129 labels, with mapped records for 127. All Timor-Leste and Trinidad and Tobago entries remain held. Source labels are preserved alongside the explicit lookup in the extractor. Of 7,200 mapped records, 6,703 include a mine designation and 497 describe only processing. 6,021 records lie outside the US by source label. The public November inventory focuses on formal, large-scale operations and excludes quarries by scope. A name containing “quarry” cannot establish what was included.

[Look beyond 1 km](https://syntaxswine.github.io/mineral-globe/#icoutside). The [proximity test](Vugg-Shift-near.csv) compares every November record with 781,907 core primary positions. It excludes alternate positions and other optional layers. A unit-sphere candidate search uses a conservative radius, followed by WGS84 inverse distances within 10 km. We retain the closest ID within that radius and both counts. This yields **1,273 mapped mine listings** beyond 1 km, including 372 in China, 90 in Indonesia and 70 in Russia. They are leads. Counting them as distinct new mines would require evidence of identity and site extent. The [public archive check](source/occurrences/check_workings.py) independently selects candidate neighbours using three-dimensional WGS84 geocentric chords. It verifies both counts, the nearest ID and the distance, then checks every footprint link against the two shipped catalogues.

A separate [Vatican Museums note, PDF 1](https://m.museivaticani.va/content/dam/museivaticani/pdf/eventi_novita/iniziative/eventi/2013/MV_1_Via_triumphalis_inquadr_topografico.pdf#page=1) describes clay extraction in the wider ancient Vatican district. Present borders do not bound that district. The necropolis is no locator for a quarry. The territorial gap remains open.

## East Kemptville · which coordinate fits?

[Compare all three editions](https://syntaxswine.github.io/mineral-globe/#registers/nile/facilities/ICMM05062) · [Inspect the 22 collars](https://syntaxswine.github.io/mineral-globe/#registers/nile/collars/EKAV-15-016)

| ICMM05062 | Source row | Rating | Nearest 2015 collar | Mining outlines |
| --- | ---: | --- | ---: | --- |
| September | 1118 | Very Low | 221.13 km | Neither |
| July | 654 | Very Low | 0.74 km | MV-24808 and TW-7296 |
| November | 593 | High | 10.80 km | Neither |

The September point is also just 5.93 m from MRDS 10107448. Agreement there could reflect shared source data. The July point lies 959 m from Nova Scotia’s NSM-A04-009. The latest point is 10,700 m due north of July. No survey control here supports that change. July fits the available evidence best. The reader does not silently replace November.

[Micon’s 2018 assessment, Table 10.3, PDF 85](https://avalonadvancedmaterials.com/wp-content/uploads/2024/07/1811-East-Kemptville-PEA-NI-43-101_FINAL.pdf#page=85) prints seven digits in its E column and six in N. The [survey description](https://avalonadvancedmaterials.com/wp-content/uploads/2024/07/1811-East-Kemptville-PEA-NI-43-101_FINAL.pdf#page=80) and [Figure 10.2 axes](https://avalonadvancedmaterials.com/wp-content/uploads/2024/07/1811-East-Kemptville-PEA-NI-43-101_FINAL.pdf#page=86) support reading the second number as easting and the first as northing. Compare the [printed fields](Vugg-Shift-drills.csv) with [trial conversions](Vugg-Shift-collars.csv), NAD83 UTM 20N to geographic WGS84. Rounding a display to eight places does not imply that precision. The listed hole lengths sum to 4,513.5 m and reproduce every cumulative value. The final positive dip is retained. These positions locate drilling. Individual mine openings require separate evidence. [Other records](Vugg-Shift-references.csv) · [All comparison distances](Vugg-Shift-controls.csv).

## Duobaoshan and Tongshan · how far can the chemistry travel?

[ICMM06893](https://syntaxswine.github.io/mineral-globe/#registers/nile/facilities/ICMM06893) moved 127.40 km. Its earlier location is 9.50 m from MRDS 10304189. Its revised position is inside MV-44604 and TW-40659, 536 m from CNP-CHN0499 and 651 m from COM00357.00. The version 2 latitude, 50.13139° N, still lies south of the 50°12′ lower label on [Hao et al., 2014, Fig. 1](https://cjees.ro/actions/actionDownload.php?fileId=740#page=2). The sketch cannot place a particular grain at the revised point.

[Zijin’s paired project report](https://www.zjky.cn/global/program-detail-21194.htm) gives 2025 production of 11.20 万吨 copper (112,000 tonnes), 2,628 tonnes molybdenum, 2.88 tonnes gold and 38.87 tonnes silver. These totals cannot be assigned to an individual pit. ICMM lists copper.

[Heilongjiang’s January 2026 transfer notice](https://zrzyt.hlj.gov.cn/zrzyt/c112211/202601/c00_31906786.shtml) concerns a peripheral exploration right. The [16 CGCS2000 vertices](Vugg-Shift-vertices.csv) give **32.107546 km²** on the GRS80 ellipsoid. A separate equal-area calculation gives 32.107545 km². Both calculations assume a closed ring in printed order and omit the 0,0 terminator. The notice says **13.830000 km²**. [Compare the calculations](Vugg-Shift-area.csv). Exclusions, changed rights or transcription are leads. We have no basis to fill that ring as a mine. [The expiry list, row 7](https://zrzyt.hlj.gov.cn/zrzyt/c112211/202509/c00_31871218.shtml) and [April–May registrations, rows 3 and 9](https://zrzyt.hlj.gov.cn/zrzyt/c112276/202606/c00_31948413.shtml) preserve the T, DT and XT forms of the [registration number](Vugg-Shift-rights.csv).

### Four stages in quartz

[Read the sequence](https://syntaxswine.github.io/mineral-globe/#registers/nile/duo/D1). The authors describe K-feldspar and quartz, then molybdenite filling earlier veins, later chalcopyrite-bearing veinlets and finally barren quartz and calcite. Copper occurs at several times. Figure 2F alone only places calcite–quartz later than each of two earlier veins. The text distinguishes two copper events relative to foliation. [Stage evidence](Vugg-Shift-stages.csv) keeps formation-temperature and pressure estimates apart from measured homogenization.

* [Eight intervals and populations](Vugg-Shift-fluids.csv) are transcribed from [§4.2, PDF 6](https://cjees.ro/actions/actionDownload.php?fileId=740#page=6). The study reports about 555 quartz-hosted inclusions using a THMS-600 stage. The referenced Table 2 is missing from the copy reviewed. Some secondary inclusions were measured. The paper does not provide the pairings required to assign specific salinities to each temperature peak. L–V salinity uses ice melting. The CO₂–H₂O estimates follow a separate convention. The stage I text gives 1.7–11.7 wt% equivalent, while the abstract gives 6–10.
* [Raman labels](Vugg-Shift-raman.csv) follow [Figure 5](https://cjees.ro/actions/actionDownload.php?fileId=740#page=7) in reading order using its A–D caption. Renishaw RM-1000, 514 nm. Panels A and B label H₂O at 3400 cm⁻¹. C adds CO₂ at 1386 and 1282. D labels CO₂. The prose additionally discusses carbonate. This does not give a per-inclusion abundance. DBS039 appears in both A and D and in the isotope table. These share a sample code only.
* [Ten Table 1 samples](Vugg-Shift-isotopes.csv) preserve measured inclusion-water δD, measured quartz δ¹⁸O and derived water δ¹⁸O on the VSMOW scale, in per mil. The cited instrument is MAT-253 in Beijing. [Replay](Vugg-Shift-oxygen.csv) uses A = 3.306 × 10⁶ / T² − 2.71 with T in kelvin. Both δq − A and (1000 + δq) exp(−A/1000) − 1000 reproduce every reported water value at one decimal place. Rounding prevents identifying the exact convention used. The prose spans −3.02 to 8.35‰ and the table spans 2.0 to 8.1‰. We keep the table. Its 250 and 500 °C calibration values cannot stand in for individual homogenization temperatures.

## Eastern Sayan · two adits, two gold generations

[Read Barun-Kholba](https://syntaxswine.github.io/mineral-globe/#registers/nile/barun/B1). The November Buryatzoloto group adds the name Barun Kholba to ICMM13353. Its published position is unchanged. [Rosnedra, 10 February 2021](https://rosnedra.gov.ru/press/news/zun_khada_vlozhit_120_mln_v_osvoenie_barun_kholby/) places Barun about 5 km west of Zun, reports discovery in 1961, mining from April 2001 and suspension in 2003. Project capacity and projected investment do not prove output or reopening.

[Мусияченко, Айриянц and Белянин, 2024, pp. 172–173](https://dobr.igm.nsc.ru/images/yootheme/dobr/dobr2024.pdf#page=173) sampled **inside adit 6** and **the dumps of adit 8** in the Central zone. Optical and scanning microscopy and chemical analysis underpin the [four-stage model](Vugg-Shift-barun.csv). Figure 1 and the adjacent account distinguish fine early gold in quartz from late gold associated with a more complex sulphide assemblage. The Fe ranges describe successive sphalerite generations. The temperatures are inferences from mineral associations. The sample descriptions supply neither portal coordinates nor a breakdown by adit.

[Three other locations](Vugg-Sayan-positions.csv) for Zun give [three separations](Vugg-Shift-sayan.csv) from the grouped point, 38.54, 7.77 and 9.88 km. None is established by the distance and direction in the agency account. [Damdinov et al., 2022, Table 6](https://mdpi-res.com/d_attachment/minerals/minerals-12-00395/article_deploy/minerals-12-00395.pdf#page=21) identifies grey quartz from the 1,490 m level. All [15 readings](Vugg-Sayan-fluids.csv) were rechecked against that page, including the missing eutectic in row 9. They stay with Zun. No physical sample, portal, observation or recipe is reassigned.

## Audit and reuse

[File register](Vugg-Shift-sources.csv) · [33 page fingerprints](Vugg-Shift-pages.csv) · [Python extraction](source/occurrences/shift.py) · [Interactive reader](source/occurrences/shift.js) · [Browser tests](source/occurrences/check_nile.cjs)

From `source/occurrences` in a public checkout, use Python 3.12 with pyproj (tested with 3.8.0). `python shift.py` checks the public inputs, derived fields, joins, tables and reader against the published bytes. It uses the released geometry and proximity results. The original checks and the independent replay can be run with `python shift.py --sources --second`. Put the listed originals in `atlas36/clay63/` with matching .url sidecars, except `ne-units.zip`, `portal70/world.gpkg` with its sidecar and the listed `tmp/footprints.*` files, which use their existing paths. The original pass additionally uses PyMuPDF 1.27.2.3, lxml, openpyxl, pyogrio, NumPy, SciPy, Shapely and Poppler. Page digests cover whitespace-normalized PyMuPDF text encoded in UTF-8. Whole-file digests also protect figures. The script reads worksheet XML independently of openpyxl, verifies each row, and uses Poppler to recheck numeric fields and Vincenty iteration to check the large July–November moves. Revisit the diagrams and interpretations separately. Run `node check_nile.cjs` for register tests and add `--browser` with Playwright for desktop and mobile checks.

Source data from **ICMM Global Mining Dataset Version 2 (November 2026), © ICMM 2026, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**, and the September 2025 (V1) and July 2026 (V1.5) releases. Changes include column alignment, comparisons, distance calculations, area labels, flags and display filters. ICMM has not endorsed this analysis. See the original credits and contributing sources in each workbook. The earlier ICMM records are historical comparisons.

The adapted land layer, including Vugg-Shift-land.csv and the embedded land comparisons, uses [Maus et al. 2022 v2](https://doi.org/10.1594/PANGAEA.942325) and is available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). It incorporates [Tang & Werner 2023 v2](https://doi.org/10.5281/zenodo.7894216) under CC BY 4.0 and [Natural Earth map units](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-details/). Changes include geometry filtering, point intersections and comparisons over time. The source publications and existing datasets retain their own credits and terms.
