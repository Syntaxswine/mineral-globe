# Two positions for Hishikari

[Start at Hishikari](https://syntaxswine.github.io/mineral-globe/#registers/naito/facilities/JPN0066). On the 2010 Yatsushiro sheet, a gold symbol sits beside 菱刈鉱山. On a 2003 mineral resources map a ring marks gold and silver at 菱刈. Their centres are 1,587 m apart. Each can describe the operation. Neither identifies the entrance to a sampled vein.

Follow [the 2010 symbol](https://syntaxswine.github.io/mineral-globe/#registers/naito/editions/E10450) to its original tile. The image on the west continues the symbol. Compare [the 2003 ring](https://syntaxswine.github.io/mineral-globe/#registers/naito/editions/E11818) across its own tile seam. The Yearbook reference uses the finer, fully named 2010 symbol. Sumitomo Metal Mining identifies the [operation](https://www.smm.co.jp/en/corp_info/location/domestic/hishikari/) and [municipality](https://www.smm.co.jp/corp_info/location/domestic/hishikari/). The two commodity entries share a facility. Only the coarser symbol names silver.

## What the globe counts

The [catalogue](Vugg-Naito-catalogue.csv) is an edited derivative of Kazuki Naito, Geological Survey of Japan, AIST, [Interim Report 73](https://www.gsj.jp/data/interim-report/GSJ_DOC_INR_073_2017.pdf), using the [second edition download](https://www.gsj.jp/data/interim-report/GSJ_DOC_INR_073_2017_DATA.zip) and [errata](https://www.gsj.jp/data/interim-report/GSJ_DOC_INR_073_2017_errata.pdf). The [GSJ publication index](https://www.gsj.jp/publications/pub/prompt-rep/intrepo.html) lists both editions. See [GSJ terms](https://www.gsj.jp/license/license.html). Names, material glosses, joins, geographic tests and interpretations here are the globe’s responsibility. Original sheet images remain at GSJ.

| Decision in order | Symbols |
| --- | ---: |
| No extraction indicated by GSJ, code −1 | 800 |
| Mining history unclear, code 0 | 1,290 |
| Oil or gas groups 301 and 303 after the first two tests | 419 |
| Island attribution held separately | 13 |
| No single municipal polygon | 48 |
| Mapped at source coordinate | 10,411 |
| All rows | 12,981 |

Of those mapped, 9,577 have mining evidence on the cited sheet (2) and 834 inherit it from another scale (1). That second group needs the corroborating sheet before claiming an independent match. There are 6,710 metal, 2,624 nonmetal and 1,077 coal or lignite records. Only 2,324 supply a mine name. For 8,087 the globe displays a sheet title and ID. Read 甑土 in the original until the intended material is settled. No symbol establishes current production. Repeated markers, multiple materials and overlapping inventories prevent a unique mine count.

**Position.** Pages 2–3 of Report 73 describe the symbol centre, world geodetic coordinates and about 2 mm printed diameter. At scales of 1:50,000, 1:75,000, 1:200,000 and 1:500,000 that spans roughly 100, 150, 400 and 1,000 m. These are illustration widths. The stored decimal places do not establish accuracy.

The administrative test uses [MLIT National Land Numerical Information N03](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html), 1 January 2025, JGD2011. We compare the source longitude and latitude directly at this scale, with no datum adjustment, clipping or shore snapping. FID is the shapefile feature number. Province and municipality describe the polygon today, not a historical boundary. The island hold covers IDs 13051 and 13053–13064 without assigning sovereignty. All 137 GSJ misses on the coarser world map remain in the [point review](Vugg-point-review.csv). Modern boundaries are a check, never a reconstruction of a shaft.

## Two editions, opposite outcomes

[Edition differences](Vugg-Naito-editions.csv) compare the union of numeric keys from the [2015 GeoJSON](https://www.gsj.jp/data/interim-report/GSJ_DOC_INR_069_2015_GJSON.zip) and the revised CSV. The 9,505 earlier features also match the earlier DBF attributes and SHP points in file order. A same-key join tests the publications. It does not resolve physical identity. Of 9,460 shared keys, 4,727 retain exactly the same coordinates, 4,655 move up to 1 km and 78 differ by more than 1 km on the WGS84 ellipsoid. Another 45 occur only in the older file and 3,521 only in the newer one.

* [Toyohashi 2622](https://syntaxswine.github.io/mineral-globe/#registers/naito/editions/E2622) differs by 351,226.47 m. At 29.4% across and 7.1% down the [original tile](https://tiles.gsj.jp/tiles/geomap/G200_NI53_02toyohashi2ed/13/7232/3246.png), the earlier coordinate falls by the Cu triangle. The later coordinate is outside the 1972 sheet and fails the municipal test. The 2015 point lies about 299 m from a different Cu key, 2631. No reassignment, merge or second pin.
* [Kumamoto 2014](https://syntaxswine.github.io/mineral-globe/#registers/naito/editions/E2014) differs by 212,906.01 m. Here the newer position is supported by the [printed Cu symbol](https://tiles.gsj.jp/tiles/geomap/G200_NI52_11kumamoto/13/7071/3307.png). All 30 earlier positions in this sheet comparison fall outside the bounding rectangle and the revised points fall inside.

The [17 selected sheet bounds](Vugg-Naito-sheets.csv) cover 2,175 second-edition rows. They target the largest changes and facility candidates. Only 2622 falls outside among those current rows. No national error rate follows. The audit records four tile inspections. For a repeat, open the linked GSJ TileJSON, take its highest XYZ zoom and use the PNG alternative. Percentages use Web Mercator from the upper left. Keep sheet date and database edition separate.

## The Yearbook test

[All 45 Japanese facilities](Vugg-Naito-facilities.csv) retain USGS entry IDs. Ten limestone operations join Hishikari, including the [subsequent Todaka review](Vugg-Gravel.md). For those ten compare the mine, company and address in the [Limestone Association of Japan directory](https://www.limestone.gr.jp/introduction/member/) with the Japanese sheet name, material and municipality. Row numbers count HTML tr elements from 1 including section headers. Each directory hash covers all direct td texts with whitespace collapsed and cells separated by a spaced vertical bar. The file publishes only the company and mine from those cells.

At Torigatayama the address is in Suzaki. [Kochi Prefecture, section 5](https://www.pref.kochi.lg.jp/doc/2019032600179/) identifies the quarry in Niyodogawa. Compare the [operator’s transport route](https://www.nittetsukou.co.jp/company/pdf/torigata.pdf). At Shin-Tsukumi the same mine name appears under different operators in rows 87 and 88. Old labels cannot settle that crosswalk. The 35 remaining IDs stay open, even where a directory lead exists.

## When the nearest name is wrong

The [2007 USGS Asia inventory](https://pubs.usgs.gov/of/2010/1254/) contributes 29 Japanese mine records. The [follow-up](Vugg-Gravel-positions.csv) displays 24 on the map and holds five. Ten name and material comparisons follow, plus a deliberately mismatched name in the last line. Both distance columns measure to the GSJ marker, first from the ASIA_DATA decimal fields and then separately from the degree and minute strings. All numbers are in metres. This is an audit queue. No earlier USGS coordinate was moved.

| Position | Symbol | USGS name | Decimal to GSJ | DMS to GSJ |
| --- | --- | --- | ---: | ---: |
| ASI-932 | GSJ-10450 | Mine at Hishikari | 3555.5 | 2972.2 |
| ASI-968 | GSJ-8231 | Mine at Garo | 197773.4 | 197472.0 |
| ASI-972 | GSJ-1554 | Mine at Shigeyasu | 2115.6 | 1645.1 |
| ASI-977 | GSJ-8112 | Mine at Shiriya | 1674.4 | 1674.4 |
| ASI-978 | GSJ-11946 | Mine at Torigatayama | 250.9 | 1027.8 |
| ASI-981 | GSJ-1497 | Mine at Ube Isa | 26377.6 | 27114.0 |
| ASI-982 | GSJ-1680 | Sumitomo cement mine at Shuho | 21851.8 | 22261.0 |
| ASI-983 | GSJ-11238 | Mine at Hachinohe Sekkai | 8873.7 | 8873.7 |
| ASI-979 | GSJ-596 | Mine at Todaka-Tsukumi | 168524.1 | 168603.6 |
| ASI-973 | GSJ-11532 | Mine at Taiheiyo Buko | 2104.5 | 2104.5 |
| ASI-972 | GSJ-1497 | Mine at Shigeyasu | 485.1 | 965.5 |

The [footprint comparison](Vugg-footprint-points.csv) adds 17 interior points across 14 polygons. Thirteen polygons previously had no reference inside. TW-41026 contains both Isa symbols (GSJ-12256 and GSJ-1497), 290 m apart. The USGS point named Shigeyasu is closer to the detailed Isa symbol than to the Shigeyasu symbol. Name and distance disagree. Keep the mine names distinct.

TW-41114 already contained ASI-978, and now also contains GSJ-11946. Nittetsu, limestone, Torigatayama and the mapped footprint support the operation-level link. The USGS table pools capacity across positions 976–978. Do not credit that entire capacity to this quarry.

At Garo and Todaka-Tsukumi the very large disagreement survives both USGS coordinate fields. [The follow-up investigation](Vugg-Gravel.md) checks the historical mine maps and separates the Todaka working faces. Both USGS positions are withheld. For a repeat, download [asia22.zip](https://pubs.usgs.gov/of/2010/1254/ASIA_DD/asia_shape.zip) to the build directory and run `python check_naito.py`. It verifies the archive against [the source register](Vugg-regional-sources.csv), checks the selected polygon memberships and prints the table. Use the numerical ASI suffix as POSITION and subtract one for the shapefile FID.

## Khajuu Ulaan and the missing cross-section

[Follow body 3](https://syntaxswine.github.io/mineral-globe/#registers/naito/khajuu/K783) in Mongolia. The [Geological Central Archive list](https://ngs.gov.mn/wp-content/uploads/2026/05/2025-OND-SHINEER-BURTGEGDSEN-HAIGUULIIN-TAILANGIIN-JAGSAALT.pdf#page=3), fund 10887, entry 17, leads back to 1984–88 work. The [evidence register](Vugg-Naito-khajuu.csv) follows seven planning records, three environmental assessment pages and fifteen passages from two project documents. Treat the National Institute of Regional Development entries as planning references only. Their geometries are sheet centres.

| Planning number | Printed scope in translation | Outstanding question |
| --- | --- | --- |
| 757 | Body 1 below the 1,050 m level under MV-006454 | How does the section join the other body 1 reference? |
| 783 | Bodies 2, 3 and 5 under MV-003389 | Where does 3 cross a title boundary, if at all? |
| 784 | 7a under MV-012203 | What fraction of earlier body 7 belongs to 7a? |
| 785 | 3 under MV-016879 | Does the numbering match 783? |
| 787 | Delgerekh with the name in a licence field | Separate holder, no join |
| 851 | Body 4 under MV-016879 | Why does the record give Dadal? |
| 853 | Another body 1 under a different holder | No identity established |

The [2022 report, Table 1](https://eic.mn/envmng/upload/2022/tamngdocument/19/20221130_7397.pdf#page=3) gives sixteen corners. The [2024 plan, PDF 5](https://eic.mn/envmng/upload/2024/tamngdocument/17/20240530_7431.pdf#page=5) repeats eight of them. Compare each to the nearest vertex of its named polygon in the [March 2025 cadastre](Vugg-Anas-licences.csv). All four vertices are used once per polygon and document. The [24 comparisons](Vugg-Naito-vertices.csv) use decimal degrees from the printed DMS and WGS84 geodesic distances. For the fourth latitude of 16879A the earlier table drops a minute separator. The repeat supports reading 19 minutes.

At face value MV-016879 agrees within 0.14 m. The other three polygons lie 63.61–64.03 m northeast of their printed equivalents. A shared transformation is worth testing against the original survey datum and control points. There is no basis here to translate the earlier polygons, infer a gap in mining, or plot ore at a register centroid. The cover and PDF 3 of the plan also disagree on district. The assessments change scope from three codes to four and back to a different three.

Keep 16,350 t of ore moved and 400 t of fluorspar reported for 2022 at project level. The 2019 remainder in six body/class amounts adds to 166,719 t. PDF 4 of the 2024 plan prints 169.7 kt but its three classes add to 170.0 kt. PDF 5 lists only two titles and gives 30.5 kt. PDF 11 mentions a 1,150 m level under body 4. The decisive next evidence for body 3 is a dated section with drill collars and an ore-body key. No sampled inclusion has been assigned to these titles.

## Which water did the experiment measure?

[Fluid evidence](Vugg-Naito-fluids.csv) keeps 27 observations, limits, interpretations and calculations apart from [ten methane spectra entries](Vugg-Naito-raman.csv) and [eight growth and fracture comparisons](Vugg-Naito-growth.csv). These registers do not change any simulator input.

* **Saganoseki.** [Nishimura et al. (2008)](https://doi.org/10.2465/jmps.070612a), pp. 95–97. Recompute each Table 1 shift as the methane peak minus 2916.22 cm⁻¹. Evaluate equation 1 in bar and divide by ten for MPa. The two columns with −0.82 give different published pressures, 4.05 and 4.03 MPa. Both fit when the displayed shift is varied by half its last decimal place. The largest absolute residual is about 0.01913 MPa. This is a rounding check only. The paper gives ±0.04 cm⁻¹ for the standard. Room-temperature bubble pressure, inferred trapping pressure and model composition are distinct. The authors use 51 bar and modal 15 wt% NaCl at 22 °C for the model. The isolated and aligned salinity ranges are group results. Neither binds a particular spectrum to a salinity.
* **Hijiori.** [Ohtani, Sasada and Matsunaga](https://www1.gifu-u.ac.jp/~tmohtani/chinetsuHIJI.pdf#page=4), pp. 220–225. In the 1,641 m calcite–anhydrite vein only anhydrite could be measured. Its 0.9–2.4 wt% NaCl equivalent must not be copied to calcite. Adularia at 2,183 m has a range of 0.0–2.9. Keep the five-sample crushing result of at least 0.14 mol% CO₂ pooled. The text excludes one named sample but the overall sample list has seven. Fracture ages are proposed associations.
* **Hishikari.** [Faure and Matsuhisa](https://pangea.stanford.edu/ERE/pdf/IGAstandard/NZGW/2000/Faure.pdf#page=2), pp. 26–28. Ryosen 5 samples and the Keisen illustration have different locators. The authors describe early precious-metal bands near vein walls and drusy quartz toward the centre. Powder preparation removes larger inclusions. The later extract near −75‰ V-SMOW cannot be used as a direct measurement of water at deposition. The authors discuss precursor silica and mixed sources of hydrogen.

## Replay

[Sources, dates and SHA-256 hashes](Vugg-Naito-sources.csv) identify the original downloads and related registers. The paths are relative to [the build directory](source/occurrences). The source cache is separate from the published derivative. Restore the named originals, saving the source URL and UTC retrieval timestamp in adjacent .url and .time files. For the Japanese CSV the row hash covers the CP932 data line without its line ending. For sheet comparisons, feature numbers are one-based in the first-edition GeoJSON.

[Map and edition code](source/occurrences/naito.py), [Khajuu Ulaan](source/occurrences/khajuu.py) and [fluid calculations](source/occurrences/saganoseki.py) rebuild the ten tables. Run `python check_workings.py` against the public release. Add `--sources` with the full source cache to replay the original-file checks including [the new audit](source/occurrences/check_naito.py). A replay verifies transcription consistency and arithmetic. Consult the cited page to evaluate the interpretation.
