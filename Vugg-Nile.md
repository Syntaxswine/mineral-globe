# A world index of mine names and a closer look at Central Africa

[Explore the names](https://syntaxswine.github.io/mineral-globe/#worldmines) · [Country gaps](https://syntaxswine.github.io/mineral-globe/#registers/nile/countries/ZW) · [Uganda](https://syntaxswine.github.io/mineral-globe/#ugminerals) · [Kapoeta](https://syntaxswine.github.io/mineral-globe/#registers/nile/areas/S3) · [Imonga drill cores](https://syntaxswine.github.io/mineral-globe/#registers/nile/fluids/V2-18)

## How to read the map

A named mine, an occurrence symbol and a sampled rock are three different kinds of evidence. Choose a layer in Field evidence. Click a marker to inspect the source, comparison and limitations. All three additions are optional. The baseline remains 781,907 public mine and quarry records. Several sources can point to the same working, and one place name can describe an entire field.

| Layer | Source rows | Shown | Held | Scope |
| --- | ---: | ---: | ---: | --- |
| [Mine and quarry names](https://syntaxswine.github.io/mineral-globe/#worldmines) | 49,285 | 48,998 | 287 | Gazetteer references including historical names |
| [Ugandan mineral symbols](https://syntaxswine.github.io/mineral-globe/#ugminerals) | 442 | 440 | 2 | Approximate centres of occurrence marks |
| [Kapoeta rock stations](https://syntaxswine.github.io/mineral-globe/#kapoeta) | 58 | 56 | 2 | Coordinate rows including field observations without a sample |

### All 250 country and territory extracts

[GeoNames](https://www.geonames.org/export/) publishes daily country archives under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The globe filters, annotates and compares the records. The [download register](Vugg-Nile-archives.csv) identifies each extract by its URL, index listing timestamp, archive length, SHA-256, inner length, CRC32, number of rows and hits. The directory lists 2 January 2027 for these archives. Timestamps describe that listing. Exact replay requires matching bytes because the URLs change contents.

All 13,478,750 records in the 249 country-list entries and supplemental Kosovo extract were checked against [ten feature codes](Vugg-Nile-types.csv). The second pass independently decoded columns 7–8 on every line, bypassing the first pass's byte-pattern filter. The same 49,285 IDs and line hashes resulted. Every selected country field agreed with the filename. The [name register](Vugg-Nile-names.csv) retains the GeoNames ID with an N prefix, archive line number starting at 1, hash of the UTF-8 line without its terminator, spelling, ASCII name, coordinates, modification date and decision. The date concerns the catalogue record. It cannot date extraction.

* [Country coverage](Vugg-Nile-countries.csv) records **150 extracts with a hit, 134 with a new displayable reference and 100 with no hits**. A zero is a gap in this source. Some countries with only held names already have records on the globe.
* The 287 holds include all 57 earlier [gazetteer decisions](Vugg-gazetteer.csv), 108 additional area labels and 122 further country or land discrepancies. [Natural Earth exceptions](Vugg-Nile-borders.csv) include coastal and disputed places. Multiple tests can fail on the same row. No automatic country or coordinate corrections are applied.
* The mapped names include 1,669 [quarry references](https://syntaxswine.github.io/mineral-globe/#worldquarries), 1,269 [abandoned mine labels](https://syntaxswine.github.io/mineral-globe/#worldabandoned) and 878 [specific commodity codes](https://syntaxswine.github.io/mineral-globe/#worldores) for gold, coal, chrome, copper, iron or salt. The remaining 45,182 use a generic mine code. No mineral is inferred from a company name, nearby ore occurrence or the word “quarry”. Mining camps are counted separately in the source register.
* Of 14,976 references outside the US, 14,716 pass these checks. Across all countries 4,279 displayed records share their printed latitude and longitude with another source row. The 48,998 markers occupy 45,918 distinct printed coordinate pairs. Neither number estimates distinct workings.
* The [closest core reference](Vugg-Nile-near.csv) is shown when the distance is at most 1,000 m. Candidate selection uses a sphere and a conservative radius. The decision uses the WGS84 inverse geodesic before rounding. The table gives the number of core hits, one nearest ID, its distance and the count within 0.005 m of that minimum. For equal distances the lowest lexical ID is the display choice. The baseline includes only the main position of each public row, excluding optional layers and extra positions. Ties and proximity leave identity open.

[Explore the 16,674 names outside 1 km](https://syntaxswine.github.io/mineral-globe/#worldgaps). Of these, 7,827 are outside the US. Zimbabwe has 1,321 such leads, Mexico 912, Brazil 879 and Chile 691. A surveyed footprint, permit history or mine plan would help distinguish additional workings from spelling variants and district coordinates.

### Kwekwe · the closer name is a different deposit

Zimbabwe's 1,321 names outside the search radius occupy 1,204 printed coordinate pairs. None has a commodity-specific feature code. One pair of nearby deposits shows why a radius can mislead in either direction.

| Printed location | Latitude | Longitude | WGS84 distance to USGS 10256164 |
| --- | ---: | ---: | ---: |
| [USGS 10256164 · Globe&Phoenix](https://syntaxswine.github.io/mineral-globe/#mine/10256164) | −18.92197 | 29.79306 | 0 m |
| [N882797 · Primrose](https://syntaxswine.github.io/mineral-globe/#registers/nile/names/N882797) | −18.91667 | 29.80000 | 937.36 m |
| [N891037 · Globe and Phoenix](https://syntaxswine.github.io/mineral-globe/#registers/nile/names/N891037) | −18.91667 | 29.78333 | 1,181.00 m |

Recompute each distance with `pyproj.Geod(ellps="WGS84").inv(29.79306, -18.92197, lon, lat)[2]` before rounding. The [neighbour table](Vugg-Nile-near.csv) returns the USGS record for Primrose. Its namesake falls outside the filter. The [Kwekwe study, Economic Geology 102 (2007), 347–378](https://doi.org/10.2113/gsecongeo.102.3.347) distinguishes the two gold deposits in the abstract. That establishes a reason to keep the names separate. It does not place an individual fluid inclusion at either printed point.

The [earlier MinEx review](https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-MinEx.md) also holds ID 1734 at a positive latitude. Keep that decision open. The USGS record cites DMA sheet SE 35-12 at 1:250,000. A mine plan locating each shaft and a sample register with level or vein identifiers would provide a stronger tie. No place was merged, relocated or assigned chemistry in this comparison.

### Bukuka

The Russian extract yields 170 mining labels and 169 pass the map checks. Two exact [Bukuka names](Vugg-Nile-places.csv) have other feature codes. [13099992](https://www.geonames.org/13099992/) is an abandoned settlement and [12792916](https://www.geonames.org/12792916/) is a stream. Neither identifies a working. The [museum paper](https://fmm.ru/images/6/60/Kasatkin_1_2020-2_rus.pdf#page=4) is byte-identical to the prior copy. Specimen 56077 has no pit number on the illustrated card. The [separate historical evidence](Vugg-Bukuka-trace.csv) still supports pit 18 for sample 3/56. A field number or survey tie for Buk-4 remains missing. [Review the distinction](https://syntaxswine.github.io/mineral-globe/#registers/nile/places/13099992).

## Uganda · how a printed symbol becomes a position

The [Geological Survey and Mines Directorate map](https://www.ugeiti.org/wp-content/uploads/2021/10/A0_Mineral-Occurrence-Map-1.pdf), marked January 2020, gives WGS 1984 UTM zone 36N. The PDF retains individual glyphs. Each of the [36 legend entries](Vugg-Nile-legend.csv) yields a sequence of font names, glyph IDs and colours. The first 739 marker layers match exactly one sequence at each step, giving [442 occurrences](Vugg-Nile-marks.csv). Rims and centre marks are part of the same symbol. The next 30 small unpaired circles are excluded. Thirty town labels follow. The spelling “Phospahates” is preserved alongside a normalized display label.

The affine fit uses the intersection of the strokes of [12 grid crosses](Vugg-Nile-grid.csv). It uses labelled eastings of 100, 300, 500 and 700 km and northings of 0, 200 and 400 km. The origins of rotated symbols can lie outside their painted shapes. The plotted position uses the mean of the painted bounding-box centres of the constituent glyphs. Apply the fitted transform, then invert EPSG:32636 with longitude first. Signed northings extend south of the equator. The worst fit residual is 39.68 m, rising to 44.59 m with each control held out in turn. A 17-point mark spans about 5.4 km on this grid. The fit says nothing about the precision of a deposit, let alone the position of a mine entrance.

Two symbols fall across comparison boundaries. U197 falls in Rwanda, U280 in Kenya. The reader retains both off-map. For [Kirwa](https://syntaxswine.github.io/mineral-globe/#registers/nile/names/N231089), the nearest symbol is limestone at 2.25 km. The nearest wolfram symbol, [U098](https://syntaxswine.github.io/mineral-globe/#registers/nile/marks/U098), is 4.59 km away. [The 2021/22 performance report, PDF 27](https://dgsm.go.ug/wp-content/uploads/2024/09/DGSM-Annual-report-21_22.pdf#page=27) identifies the wolfram prospect and maps survey profiles. The profiles do not mark an entrance. The closest copper mark to Kilembe Mines is U137, 8.49 km away. [All 884 comparisons](Vugg-Nile-district.csv) preserve the alternatives.

[Pohl and Günther (1991)](https://doi.org/10.1007/BF00202365) discuss similar inclusion types at Kirwa, Bugarama and Nyakabingo. [Table 3](https://www.geokniga.org/bookfiles/geokniga-pohl1991centralafrica.pdf#page=6) explicitly names Nyakabingo. Its numbers stay there. [Sixteen type summaries](Vugg-Nile-historic.csv) were read visually from Tables 2–4. Keep the separate measurement counts for salinity and homogenisation. Sn2 and Sn3 occur in cassiterite as well as quartz, with no split by host. The final table pools gold lodes across Rwanda and Burundi. Au1b uses clathrate dissociation. The other salinities use ice melting. No type summary represents an individual complete fluid.

## South Sudan · which rock was sampled?

[Bali's 2023 Kapoeta thesis](https://hdl.handle.net/10539/41961) identifies [six artisanal gold areas](Vugg-Nile-areas.csv) on PDF 65. Figure 5.24 on PDF 66 shows a pit at Kaitap and panning at Buno. The name Namurunyang includes two panning sites in the Singatha drainage. No working position is inferred from the [Buno settlement](https://www.geonames.org/12558027/).

[Appendix II](https://wiredspace.wits.ac.za/server/api/core/bitstreams/38a64f7a-6126-4048-a868-bb7695a85b3f/content#page=128) provides 58 coordinate rows on PDF 128–130. [Field records](Vugg-Nile-stations.csv) retain DMS, page, row, description and assay marks. The conversion assumes north and east and WGS84 for display. The table does not specify a datum. Poppler independently recovered the coordinate pairs. Three basalt rows without coordinates at the end remain outside the layer.

* [K23](https://syntaxswine.github.io/mineral-globe/#registers/nile/stations/K23) gives B-14 and both laboratory marks. K45 says the gabbro at that exact coordinate was not sampled. Both are withheld.
* K48 and K49 share coordinates but give separate labels AN-1 and B-15. Both are preserved.
* [K46](https://syntaxswine.github.io/mineral-globe/#registers/nile/stations/K46) is marble A-11, 334.53 m from the existing Nanakanak mine reference. The author also mentions Anakanak. Neither similarity establishes a mine sample. No whole-rock result has been treated as inclusion fluid chemistry.

## Imonga, Maniema · from a 1953 core to individual inclusions

[Cools, Dewaele, Peiffert and Muchez (2025)](https://doi.org/10.1016/j.oregeorev.2025.106461) examined historical S1 and S3 cores from the Kazmitcheff collection at the Royal Museum for Central Africa. [The paper](https://backoffice.biblio.ugent.be/download/01JJVXF301JJP3PN55Q6PTWGQ7/01JRCRATME8BY890D59AN31242) and its three public supplements provide distinct levels of evidence.

| Supplement | Evidence retained | Boundaries |
| --- | --- | --- |
| [Core list, SampeList](https://ars.els-cdn.com/content/image/1-s2.0-S0169136825000216-mmc1.xlsx) | [106 rows](Vugg-Nile-samples.csv), S1 and S3, RMCA IDs, reported depths and KU Leuven codes | Blank row 56 separates cores. No core collar was inferred from a district point. |
| [V2 quartz, LAICPMS_V2](https://ars.els-cdn.com/content/image/1-s2.0-S0169136825000216-mmc3.xlsx) | 39 analyses, 14 signals each. 347 quantified, 197 upper limits, one blank, one malformed limit. | ppm calculated using ²³Na and salinity, with a salt correction. |
| [V3 calcite, LAICPMS_V3](https://ars.els-cdn.com/content/image/1-s2.0-S0169136825000216-mmc2.xlsx) | 29 analyses, 12 signals each. 283 numerical ratios and 65 LOD entries. | Ratios to ²³Na. The carbonate matrix limits interpretation of divalent ions. |

The [analysis register](Vugg-Nile-fluids.csv) retains the printed sample, MIX code, assemblage, inclusion, generation, fluid type and salinity cell. The [894 analyte positions](Vugg-Nile-cells.csv) retain the source column header, address, raw XML value, parsed number, qualifier and unit. The counts exclude the 68 separate salinity entries. All 1,904 populated cells in the three source sheets, including headers, were read directly from OOXML and again with openpyxl. No formulas occur in these sheets. An upper limit is a threshold. LOD carries no numeric threshold in the ratio file. Neither is plotted as a measurement.

### A receipt for the gold signals

[Row 18](https://syntaxswine.github.io/mineral-globe/#registers/nile/fluids/V2-18) connects T18 (20 ppm Au) to IMb22IC021, assemblage 4, inclusion 2 and the core list's row 77, RMCA 93266, S3 at 98.60 m. [Row 28](https://syntaxswine.github.io/mineral-globe/#registers/nile/fluids/V2-28) connects T28 (30 ppm Au) to IMa22IC027, assemblage 6, inclusion 8 and row 28 of the core list, RMCA 93212, S1 at 104 m. These are different samples. The authors explicitly allow possible simultaneous ablation of a solid gold particle on PDF 13. These signals alone cannot establish a dissolved gold concentration.

### Where the records disagree

1. **Two depths for 006.** In [eleven V3 rows](https://syntaxswine.github.io/mineral-globe/#registers/nile/fluids/V3-11), A11:A21 give IMb22IC006 and B11:B21 give IMa22IC006. [Table 1 and Table 2](https://syntaxswine.github.io/mineral-globe/#registers/nile/groups/V3C3) repeat the disagreement on PDF 12–13 and 15. The first code leads to S3 at 47.70 m (RMCA 93251). The second leads to S1 at 62.40 m (93191). Both exist. Keep the eleven depth assignments open pending the analytical log. Six other V3 records carry the suffix _2. The core register lacks that exact code. The parent is shown only as a candidate. MIX aliases such as IM77 remain visible separately.
2. **Calcium.** [Appendix D, PDF 27](https://backoffice.biblio.ugent.be/download/01JJVXF301JJP3PN55Q6PTWGQ7/01JRCRATME8BY890D59AN31242#page=27) gives n = 39. [Column K](https://syntaxswine.github.io/mineral-globe/#registers/nile/summary/Ca) contains 29 quantified cells and ten upper limits. The 29 yield 5,424.14 ppm, consistent with the published mean of 5,424. The printed count includes ten more rows than the numerical mean requires. No missing numbers were imputed. All other counts, minima, maxima and means in the 14-column [summary check](Vugg-Nile-summary.csv) agree within reported rounding. Ti is in the worksheet but absent from that printed summary.
3. **One unresolved threshold.** [Arsenic O21](https://syntaxswine.github.io/mineral-globe/#registers/nile/fluids/V2-21) reads `<1s9`. Its value stays empty. The manganese field M2 is blank.
4. **Population counts.** The [20 columns](Vugg-Nile-groups.csv) of Tables 1 and 2 include the authors' pooled summaries. The [160 property rows](Vugg-Nile-populations.csv) preserve the printed dashes. For V2 salinity and density, the six type I counts sum to 133 versus 127 in the summary. Type II sums to 13. The combined sum is 146 versus 140 printed. The same data can contribute to both properties. Do not add the two discrepancies. Table 1's 483 V2 and 364 V3 inclusions are population totals. Count each group once. PDF 11 describes separate analytical subsets, so a thermal range cannot be assigned to an individual ablation.

### Reading the vein sequence

[Figures 4C and 4D](https://syntaxswine.github.io/mineral-globe/#registers/nile/growth/P3) are evidence for two local relations. In one, andalusite overgrows a V2 vein. In the other, a V2 vein cuts andalusite. Keep both observations. The [nine event records](Vugg-Nile-growth.csv) distinguish direct textures from the authors' interpretation of repeated opening and sealing. The late rhombic ferroan dolomite overprints all four generations. Its occurrence in the same district does not make the earlier vein dolomite coeval. No Vugg code or recipe was changed.

## Replay

[Source files](Vugg-Nile-sources.csv) · [37 PDF page fingerprints](Vugg-Nile-pages.csv) · [Implementation](source/occurrences/nile.py) · [Browser tests](source/occurrences/check_nile.cjs)

From `source/occurrences` use the repository Python environment. The released CSVs include everything needed for the default replay. The archival pass additionally needs PyMuPDF, pyproj, pyogrio, Shapely, NumPy, SciPy, lxml, openpyxl and Poppler. Place the twelve registered files and the 250 ZIPs named by country code in `atlas36/nile59` with a sibling file bearing the extra suffix `.url` containing the source URL. The Natural Earth file is `ne-units.zip` beside the script, recorded in [regional sources](Vugg-regional-sources.csv). The original run checks the published core payload against its manifest before computing distances.

```sh
python nile.py
python nile.py --sources --second
node check_nile.cjs
node check_nile.cjs --browser
```

The default check reconstructs derived tables and the reader data. The source check re-extracts the files and compares output bytes, including source hashes. The additional tab and Poppler checks use independent parsing paths. For a new edition, explicitly pass `--sources --write` and review the changed assertions and source dates. Never overwrite an old edition merely to accommodate a changed live service. Browser tests use Playwright and Chromium or the CHANNEL environment setting. Hashes for all 23 CSVs and the JSON reader are in [provenance.json](provenance.json) under `nile_audits`.
