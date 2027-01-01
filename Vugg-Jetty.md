# Quarry grids and trapped fluids

[Open a quarry](https://syntaxswine.github.io/mineral-globe/#registers/jetty/sites/BHQ-3) · [Compare two groups](https://syntaxswine.github.io/mineral-globe/#registers/jetty/ratios/RC5) · [Read the pit 18 passage](https://syntaxswine.github.io/mineral-globe/#registers/jetty/growth/B18)

The unit on the map is an inventory record. A polygon can contain many workings, or none. One operation may appear several times. The [214 decisions](Vugg-Jetty-sites.csv) add 209 positions outside the US. Five held entries open their sources without a map button.

| Survey | Before → after, source labels | Mapped here | Held here | New positions missing on the coarse country test |
| --- | ---: | ---: | ---: | ---: |
| Jordan | 18 → 142 | 124 | 0 | 0 |
| Fiji | 10 → 76 | 66 | 4 | 2 |
| Bahamas | 2 → 21 | 19 | 1 | 8 |

The [country table](Vugg-country-coverage.csv) and [point review](Vugg-point-review.csv) retain both ways of counting. The Bahamas now have two inventories, but the additional source covers only San Salvador. No disputed point is moved to satisfy the country test.

## Which polygons describe quarries?

Follow the [Jordanian ministry map directory](https://www.memr.gov.jo/En/Pages/Investment_Opportunities_Maps) to the [dashboard](https://memr-jordan.maps.arcgis.com/apps/dashboards/22d32daf9f704dbf9e640a018f8c2386), [web map](https://www.arcgis.com/home/item.html?id=500391efd4754d98b85524266206af47) and [MEMR data service](https://www.arcgis.com/home/item.html?id=17080a2c234543bd95abdc9a430f505c). The [source register](Vugg-Jetty-sources.csv) preserves the dashboard chain and the exact field selections. The layer name refers to August 2022. A later item edit cannot establish when any quarry operated.

* Layer 87 provides 124 quarry polygons. The English display name combines a material gloss with the source object number. Keep the Arabic alongside it. For example, فرشيات stays broad as bedding material. Neither a company nor production is inferred.
* [All 297 areas](Vugg-Jetty-areas.csv) include 154 mining rights from layer 86 and 19 exploration parcels from layer 85 for comparison only. The [57 contacts](Vugg-Jetty-contacts.csv) include 25 zero-area contacts. The 32 positive intersections comprise 28 between mining rights and four between a right and an exploration polygon. None joins two quarry interiors. A legal boundary gives no extraction date.
* Rebuild polygons in EPSG 28192. Select an interior point and require a unique governorate from layer 97. Check the rounded point against the service polygon in WGS84. The named operation Palestine 1923 to WGS 84 (1) reproduces all 297 shapes within 0.006 m by Hausdorff distance in EPSG 32637. This is agreement with the service beyond the operation’s stated area of accuracy. The ballpark alternative shifts the trial points by 73–89 m. Survey accuracy remains unknown.
* Eleven of these positions land in [TW-12206](Vugg-footprint-points.csv). Another comparison places eleven Jordanian and three Fijian positions in [six MV outlines](Vugg-Maus-points.csv). JOQ-76 is in MV-6884, outside that TW set. These are independent footprint tests. Preserve every identity.

## What moved the San Salvador grid?

[Robinson and Davis, 1999, Rock Quarries](https://www.arcgis.com/home/item.html?id=ab108aeb93ca4737b40ad102348f50b9) preserves historical chart references and survey observations. The [questioned wetland label](https://syntaxswine.github.io/mineral-globe/#registers/jetty/sites/BHQ-6) stays off the map. The setting field is not a mined commodity. The survey’s general description cannot tell us which particular excavation flooded. Two labels for Quarry 2 occur 148.8 m apart on different chart references. Keep them separate. [Seven nearby pairs](Vugg-Jetty-near.csv) cover both island layers.

The service gives positions in EPSG 32618 and additional X/Y fields. For each full-precision service point, invert the WGS84 projection and project the same angles onto four ellipsoids in UTM 18N. The [residuals](Vugg-Jetty-grid.csv) drop from about 153 m to below 0.0001 m on Clarke 1866. This tests grid arithmetic with **no datum shift**. It does not recover a survey datum or justify moving a marker.

## Fiji and the date line

The [MRD_WFL1 public layer](https://www.arcgis.com/home/item.html?id=0a61e958aa154f2da15aadad4f03adbf) lists 38 hard rock and 32 river gravel entries. Its 44 operating, 20 ceased, five not operating and one development labels reflect source wording only. The common field date is 2 February 2022. Publisher authority, licensing of individual operations and present status have not been verified. FIDs 39, 42 and 46 lack geometry. FID 68 describes development. Keep all four off the map.

Reproject the 67 available Web Mercator points, compare WGS84 responses and independently parse degree, minute, second and hemisphere fields. Preserve west longitudes at FIDs 54 and 56. The [coordinate checks](Vugg-Jetty-checks.csv) also retain centre elevation and the count of positive cells in a three-by-three neighbourhood on both island layers. Positive surface values neither prove extraction nor resolve a coastline.

Derived checks produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA, all rights reserved. [DEM terms](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf).

## One UTM pair at Qrendi

[Bianco, PDF 7](https://www.um.edu.mt/library/oar/bitstream/123456789/79960/1/minerals-1243997-pdf%20revised%207.13.pdf#page=7) gives 451481E, 3966547N. In zone 33 north, the original WGS84 trial misses the same-numbered QS55 outline by 154.1 m. Two ED50 trials put the point 27.81 and 32.80 m inside. The [Malta-specific operation](https://epsg.io/1144) has stated accuracy of 44 m. Even the second inside margin is smaller. The printed place and polygon label also differ. None settles the datum. QRY-55 stays unchanged.

The [catalogue](https://portal.data.gov.mt/dataset/location-of-quarries-in-the-maltese-islands-hardstone-and-softstone/resource/96292d72-9149-40f0-8350-ed828c16a019) and [service metadata](https://haleconnect.com/services/bsp/org.1261.5ec28fc4-f9b4-4369-b074-149e93aeae62/md/dataset/dataset1) differ on reuse. The service specifies Attribution-NonCommercial-NoDerivatives 4.0. Match the 63 feature IDs on each side of the WFS locally. Publish [three test results](Vugg-Jetty-malta.csv) only. No service geometry, site list or new marker is included.

## From a chemical cell to a thermal observation

[173 LA-ICP-MS analyses](Vugg-Jetty-fluids.csv) · [6,549 ppm fields](Vugg-Jetty-cells.csv) · [378 thermal rows](Vugg-Jetty-thermal.csv) · [Workbook headings](Vugg-Jetty-headings.csv)

The cells comprise 2,499 numeric results, 2,879 limits and 1,171 explicit unavailable entries. Keep the text of every limit. A reported zero and an unavailable number have different meanings. Neither study validates a complete starting fluid for Vugg.

### Mahuaping, China

[Liu et al., Ore Geology Reviews](https://doi.org/10.1016/j.oregeorev.2026.107475) separate stages Ia, Ib and II in the text accompanying Figs. 3–4. The [thermal table](https://ars.els-cdn.com/content/image/1-s2.0-S0169136826003744-mmc1.xlsx) gives 319 rows, including 30 in beryl. The [chemical table](https://ars.els-cdn.com/content/image/1-s2.0-S0169136826003744-mmc2.xlsx) gives 74 analyses in Ia quartz, 33 in Ib fluorite and 34 in II fluorite. No beryl chemistry is assigned. S1 columns D–H give melting temperature, homogenization temperature, equivalent NaCl salinity, pressure and density. S2 columns D–AR give concentrations. M5 means Excel row 5 in S2. T5 means row 5 in S1.

**Require stage, host, full inclusion ID and the printed assemblage to pair rows.** This gives 130 pairs. Ten more IDs point at a different group. M83 has no same-stage, same-host ID. S1’s Ia quartz heading says 27 assemblages but column A has 28 blocks. No group is collapsed. At [M5](https://syntaxswine.github.io/mineral-globe/#registers/jetty/fluids/M5), compare MHP-7-1-A2 in column A with the group at T5. The evidence panel exposes both readings.

#### What would reproduce the published ratios?

[Table S3](https://ars.els-cdn.com/content/image/1-s2.0-S0169136826003744-mmc3.xlsx) lists nine means and spreads for each of 40 assemblages. [All 360 tests](Vugg-Jetty-ratios.csv) preserve cell addresses, participating row IDs and results for three readings of group membership. Average individual ppm ratios, dropping a ratio if any term is unavailable or the denominator is zero. Compare with relative tolerance 10⁻⁶ and absolute tolerance 10⁻¹⁰.

* [C5](https://syntaxswine.github.io/mineral-globe/#registers/jetty/ratios/RC5) gives K/Na of 0.06712959. The merged S2 block M5–M8 yields 0.11110490. M6 and M7 reproduce C5. At C6, the spread points instead to M8–M10, spanning two printed blocks.
* S3 row 34 names MHP-6-3-AD2, absent from S2 column A. The block and strict trials explicitly test MHP-6-2-AD2, the unmatched S2 heading. Both headings occur in S1. Keep the disagreement visible. The thermal trial always uses the printed S3 name.
* Across the 39 directly comparable headings the printed blocks reproduce 139 means. Including the expressly labelled row 34 alternative gives 144. Requiring agreement between S1 and S2 groups gives 169 with that alternative, leaving 68 differences, 68 reported means without usable inputs and 55 unavailable on both sides. Assigning by the S1 group instead gives 164 matches.

**Separate arithmetic experiment.** A spreadsheet treating censored and missing terms as zero can produce a different fingerprint. This diagnostic also sets a ratio with a zero denominator to zero. It never alters the analytical cells, record links, site identities or any recipe.

1. Within each stage enumerate every contiguous run of at least two S2 analysis rows. There are 2,701, 528 and 561 runs respectively.
2. Fit only the population standard deviation of K/Na in S3 column D. Each of the 40 targets selects one run. Together these runs use 132 distinct rows with no overlap. The nine omitted rows remain in the record.
3. Check the other eight spreads. **260 of 263 numeric checks agree.** The 40 fitted values bring the total to 300 of 303. Of 305 published means, 284 agree using all ratios. A further 19 agree only after omitting zero ratios. This second comparison is exploratory.
4. All remaining differences cluster in [row 16](https://syntaxswine.github.io/mineral-globe/#registers/jetty/ratios/RO16). Omitting M42 and M45, where K is censored, reproduces the W ratio spread in P16 while the mean requires the full run. Zeroing the entire Cs and Sr ratios for those two rows reproduces Q16–T16. Applying that last rule elsewhere breaks agreements. These are possible arithmetic explanations. The original workbook with formulas or an analyst’s calculation log would decide between them.

### Mogutu, China

[Li et al., §3.3](https://doi.org/10.1016/j.oregeorev.2026.107178) use microthermometry and charge balance to calibrate concentrations. That calibration shares information with the reported salinity. Do not count them as independent evidence for the same model parameter.

The [supplement](https://ars.els-cdn.com/content/image/1-s2.0-S0169136826000776-mmc1.xlsx) contains 59 quartz thermal rows in S1, including one type S2. Keep inequality signs in the temperature column. The 32 S2 analyses comprise 20 type S1 and 12 type L. The numbered thermal observations and lettered analyses are linked only at the level of assemblage and inclusion type. Detection limits retain their own cells. Compare 24 common elements over 31 groups, excluding Si and Ti with no equivalent individual fields. All [478 reported means](Vugg-Jetty-means.csv) agree. The other 266 cells lack numeric comparisons. Published spreads are retained but untested.

## A landmark at Bukuka

On [printed p. 99 below Fig. 8](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=20), Ozerov names pit 18 east of the summit in describing a ring of porphyry bodies. Continue to p. 100. This relative position can constrain a future plan registration. The text supplies no join from [3/56 to Buk-4](Vugg-Chita.md#bukuka-and-the-missing-sample-key). Keep the stockwork apart from the account of repeated opening at Ozernaya.

The [12 observations](Vugg-Jetty-growth.csv) also distinguish local pyrite reworking at [Kiskamavaara](https://doi.org/10.1007/s00126-026-01480-1) from replacement and fracture fills at [Elaine Dorothy](https://doi.org/10.1007/s00126-026-01485-w). The sulphide analyses in these studies are solid mineral data. No inclusion chemistry is counted from either.

## Replay

From [source/occurrences](source/occurrences), run `python jetty.py` and `node check_jetty.cjs` against the published tables. The browser pass adds `--browser` with Playwright and a Chromium browser. Set CHANNEL to msedge for Edge.

For a source replay use the exact [54 saved inputs](Vugg-Jetty-sources.csv) at the listed local paths. Verify SHA-256 before use. Live services can change. Source files and scans are not redistributed here. The importer uses Python 3.12, openpyxl, PyMuPDF, Shapely, pyproj, Rasterio and NumPy. Run `python jetty.py --sources` to compare rebuilt bytes. [Page fingerprints](Vugg-Jetty-pages.csv) use PyMuPDF 1.27.2.3, 144 dpi, grayscale, no alpha. An alternative renderer can change the pixel digest. Read the cited passages separately.

Use `--sources --write` only for a deliberate rebuild. Then rebuild mines, the public edition and its checks. [Survey code](source/occurrences/jetty.py) · [Workbooks and scans](source/occurrences/jetty_studies.py) · [Reader](source/occurrences/jetty.js) · [Interaction checks](source/occurrences/check_jetty.cjs).
