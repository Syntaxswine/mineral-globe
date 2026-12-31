# The last mineral on the list

[Compare Plaka](https://syntaxswine.github.io/mineral-globe/#registers/manto/plaka/10476-269588) · [Check a late fluid](https://syntaxswine.github.io/mineral-globe/#registers/manto/fluids/241a_16) · [Follow a working](https://syntaxswine.github.io/mineral-globe/#registers/manto/workings/PEL-2194) · [See the map at Morococha](https://syntaxswine.github.io/mineral-globe/#mine/PEU-16)

The two Plaka sulfate localities in Greece each have 50 names in the full catalogue. They share 49. Ferricopiapite appears only on the first list, metahohmannite only on the second. [Both records](Vugg-Manto-plaka.csv) give the **same 12 names** in the strict mapped list used for comparison. Count the delimited keys in `strict_mapped_list` in [the original rows](Vugg-Overprint-records.csv), where `mapped_count` is a separate field. The [earlier Lavrion study](Vugg-Attica.md) tests the impact of collapsing those two lists and follows a documented sphalerite overgrowth at Vein 80. A real reporting difference can vanish before any boundary is drawn.

The catalogue points are 246.4 m apart on WGS84, beyond the original 174.5 m search. The comparison is a follow-up. Each gallery is closer to the point for Adami No. 2 **and other workings**. Each shares only 18 names with that 115-name list. A line between them might trace the difference between sampling sulfate crusts and compiling a whole operation.

## Which observations establish order?

In [Voudouris et al. 2021](https://doi.org/10.3390/min11010076), Figure 6b and its caption identify chalcanthite after pyrite and chalcopyrite at **Hilarion**, Kamariza. This gives a secondary mineral a place in time. The MED list for Hilarion (1936, export row 63934) contains all three. The catalogue has no join to the pictured specimen. Figures 6f and 6g show wulfenite and mimetite at **Adami** without giving their relative order. The [October 2020 field report](https://authseg.wordpress.com/wp-content/uploads/2020/11/lavrion_field-trip_report.pdf#page=5) distinguishes the Filoni 80 vein and a carbonate replacement stop. None of these sources puts either Plaka sulfate entry on a particular wall.

The practical test would be to recover both original labels and analytical identifications. Compare material from matched walls with the same substrate and exposure, recording collection dates and humidity. Look for salts growing on a specific corroded sulfide surface. Until then the one-name difference could concern identification, reporting or different growth conditions. The two names alone imply no conversion of one species into the other.

## Holding the 54 areas fixed

[Window results](Vugg-Manto-windows.csv) · [All name checks](Vugg-Manto-hits.csv) · [Every contrast](Vugg-Manto-pairs.csv) · [Growth evidence](Vugg-Manto-events.csv)

Start with the existing [Mineral Layers records](Vugg-Overprint-records.csv). Re-read the full tab-delimited MED export using the [original input fingerprint](Vugg-Overprint-inputs.csv). Verify all 2,576 eligible appearances, their source rows and complete sorted name hashes against [the previous pass](Vugg-Orebody-hits.csv). Count the 1,730 distinct MED identifiers once each across overlapping windows. Exact name inclusion requires no growth order.

| Names required together | Distinct IDs | Areas containing a match |
| --- | ---: | ---: |
| Quartz and pyrite | 294 | 38 |
| Those two plus tennantite | 16 | 3 |
| Quartz, pyrite, sphalerite and galena | 69 | 22 |
| Those four plus rhodochrosite | 3 | 4 |
| Those five plus tennantite | 0 | 0 |
| Pyrite and chalcopyrite | 190 | 32 |
| Those two plus chalcanthite | 13 | 2 |

The first five combinations borrow names from a Peruvian vein. The last two test the Hilarion example. All 13 chalcanthite combinations are the same 13 localities under two focal minerals, ankerite in L22 and epsomite in L49. The three five-name localities are a spodumene prospect in Austria, Ingram in Colorado and the grouped Adami listing in Greece. Shared names are poor evidence of a shared geological history.

Keep the 446 [prior within-area pair comparisons](Vugg-Lavra-pairs.csv). Require quartz and pyrite on both lists before testing for tennantite, for sphalerite with galena or for those two with rhodochrosite. Separately require pyrite and chalcopyrite before testing chalcanthite. Record a contrast if only one list reports every added name. The first and last tests yield zero. The middle tests yield 12 and 5. None uses the focal name. **Ten distinct pairs** account for all 17 appearances. Six have identical coordinates. Only four remain spatially separate and their full list lengths are 14/9, 115/50 twice and 8/6. Requiring equal lengths and separate coordinates leaves zero. This checks reporting bias, without measuring the probability of an event.

For Mølland in L01, L06 and L34, [NGU 40776](https://geo.ngu.no/api/faktaark/mineralressurser2/visImiNasOreOmr.php?objid=40776) describes a disused flooded feldspar pit. It is the nearest registered point to both listings, at [27.516 and 112.197 m](Vugg-NGU-nearest.csv). [BV994](https://dirmin.no/files/bibliotek/BV994.pdf#page=10) describes nickel workings near the dam, with sketches on PDF 22–23. [BV1276](https://dirmin.no/files/bibliotek/BV1276.pdf#page=4) concerns dimension stone. The [trail](Vugg-Manto-quarries.csv) leads to an air photo and a 1:5,000 map. No numbered quarry plan ties 12 or 13 to the flooded pit.

## When the vein records a later fluid

[Catchpole et al. (2011)](https://doi.org/10.1016/j.chemgeo.2010.12.016) studied KMO-7-241 at 200 m below surface in the Jackeline vein, Morococha. In the [author manuscript](https://www.research-collection.ethz.ch/server/api/core/bitstreams/c79b153b-b03d-4833-8f72-6bedbe2fc835/content#page=8), PDF 4, 8 and 10 connect quartz rim dissolution and regrowth to a later crosscutting event. Tennantite in fractured pyrite continues into healed inclusion trails in quartz. The authors associate L1 and vapour V with copper deposition and place L2 after Zn–Pb, during and after rhodochrosite growth. An older host can trap a younger fluid. None of these stages is a proposed simulator correction.

[Assemblages](Vugg-Manto-fluids.csv) · [Cell ledger](Vugg-Manto-cells.csv) · [Calculated contrasts](Vugg-Manto-contrasts.csv)

PDF 4–5 describe Linkam microthermometry and a 193 nm excimer laser with quadrupole ICP-MS at ETH Zurich. Internal calibration uses inclusion salinity when available and the assemblage average otherwise, with a cation correction. The reported concentrations are conditional measurements. The original unit is µg/g. A salinity in wt% NaCl equivalent cannot by itself identify the dissolved ions.

* Table 1 (PDF 6) has 27 assemblages, 167 ice, 22 clathrate and 194 homogenization readings. Keep qz, sl and carb as quartz, sphalerite and Mn-carbonate. Preserve the alternate salinity at 1.6 mol% CO₂. Bold boiling pressures are absolute, other reported pressures are minima. PDF 11 says 39–47 bar for boiling L2. The printed central estimates are 39, 43 and 53 bar, the last with a 26 bar standard deviation.
* Table 2 (PDF 7) has 18 assemblages across two aligned blocks, 156 numerical means, two Ag limits, two unanalysed cells, 36 blanks and two counts without means. Na counts sum to 103. PDF 5 reports 105 ablated inclusions with 3–10 per assemblage, while Na for 241a_3-A has n = 11. The paper does not give an individual key to reconcile these denominators.
* Table 3 (PDF 9) has 140 printed X/Na results, 38 blanks and two counts without values. For 75 results the three counts differ, for 42 at least one count is missing and for 23 they agree. Equal counts alone cannot identify shared inclusions. Compare the published ratio with the separate quotient of rounded means in `from_means`. Retain the printed Cu/Na 0.00 alongside 20 µg/g Cu at 241a_2-B.

A direct comparison in quartz sets aside the change in host. In L1 the median of eight numerical Cu means is **235 µg/g**. In L2 three of five assayed quartz assemblages give **50 µg/g**. Omitting each contributing assemblage in turn gives ranges of 200–270 and 35–145. Median reported Cu/Na moves from 0.02 to 0.01. Late As, Ag and Sb medians rise on both scales. The calculation weights each reported assemblage equally and excludes limits, blanks and unanalysed fields. Removing one mean tests leverage only. Sparse reporting, shared sample history and measurement uncertainty remain.

The prose on PDF 13 describes Cu falling below 50 µg/g below 260 °C. Sphalerite-hosted 241a_16 and 241a_7 instead have reported means of 200 ± 160 (n = 4) and 190 (n = 1) at mean Th of 246 and 241 °C. These are comparisons across assemblage summaries. Individual Cu and temperature observations cannot be paired. The one vapour group has Cu/Na 1.78 but Cu 900 and Na 500 µg/g. Liquid 241a_9-B has Cu/Na 0.18 with Cu 2,700 and Na 15,100 µg/g. Changing scale reverses their ranking.

### Rechecking image cells

The embedded images are objects 15, 18 and 35. Each row of the cell ledger has the one-based table row and a zero-based, upper-exclusive pixel rectangle in the native RGB stream. SHA-256 covers row-major RGB bytes including the n subcolumn when present. The token uses `~` for ± one standard deviation, `:` for n, parentheses for the alternate model and a lone hyphen for an empty field. Limits, zeros and last decimal places survive.

Manual readings are checked against ink in the value and count columns. Recurring glyph masks must agree with their transcriptions. The code tries exact segmentation when adjacent glyphs touch. Two fields remain manual at this step, 241a_13-A pressure and 241_1_5-B ice. Both were inspected on the original image. This internal consistency test caught a misread Na count (8) and vapour percentage (25). It cannot independently authenticate the measurements or every isolated glyph.

## Peru through two inventories

[MINEM 2024](https://www.gob.pe/institucion/minem/normas-legales/5966041-351-2024-minem-dm) · [MINEM 2025](https://www.gob.pe/institucion/minem/normas-legales/6496380-056-2025-minem-dm) · [OSINERGMIN layers](https://gisem.osinergmin.gob.pe/serverch/rest/services/Mineria/MINERIA_MEM/MapServer) · [INEI districts via SERFOR](https://geo.serfor.gob.pe/geoservicios/rest/services/Visor/Limites_Politicos_Administrativos/MapServer)

The 3,798 additions raise Peru to 5,674 public records. Workings, areas and production points can describe the same mine. Status belongs to the source edition. These records cannot establish current access, safety or activity. The 3,559 new rows without a commodity stay blank. The rest have broad material classes.

1. The [two PDF readings](Vugg-Manto-returns.csv) preserve 6,001 and 6,026 entries. Recover the fourteen fields from ruled cells, keeping partial bottom rules on 2024 PDF 174–176. Require consecutive row numbers, unique IDs per edition and the contiguous easting, northing, zone and WGS84 block in independent Poppler text. Use EPSG 32717–32719 according to the printed zone. Of 6,043 IDs, 5,984 recur, 42 appear only in 2025 and 17 only in 2024. Compare normalized descriptors excluding rights and serial numbers. Of 23 changes, 13 concern district, two basin, seven working description and one both class and description.
2. The [working decisions](Vugg-Manto-workings.csv) keep 3,163 specified 2025 workings with an unambiguous district, matching department, province and district, plus the country check. Nine district changes and one basin change pass. Three otherwise eligible changes of type stay off the globe. For instance, [Aparre 2194](https://syntaxswine.github.io/mineral-globe/#registers/manto/workings/PEL-2194) changes from entrance to connected stope at the same grid coordinates. Retain coincident IDs. No portal inherits a nearby unit’s commodity.
3. Review all 7,743 [older features](Vugg-Manto-earlier.csv) in layer 25. Require a named, admitted, typed working without the unconfirmed flag, plus administrative and country checks. Hold 833 within 25 m of any later ID (including waste) and another 110 sharing name and type within 250 m. These geodesic thresholds identify possible repeats, without proving identity or excluding more distant repeats. Of 305 passing, one is listed as remediated and four under study.
4. Check [unit records](Vugg-Manto-units.csv) against object ID lists. Layer 5 contributes 120 of 122 original production points. Layer 7 adds 91 of 92 pit interior points. Layers 9 and 10 add 85 of 116 metallic and 34 of 44 nonmetallic units. All 252 polygon records have matching vertex sets in service JSON and GeoJSON to eight decimals. Accept 204 valid shapes directly and 44 reconstructions only where both GEOS repair methods agree topologically and introduce no vertex at that precision. Three disagreements and one extra-vertex case remain held. Use an interior representative point, recheck containment after rounding, then check geography and stage. An interior marker can disagree with the administrative name of a large area. That is a reason to hold it here.
5. The [USGS comparison](Vugg-Manto-links.csv) examines 43 previously unplaced IDs. Screen normalized name substrings and review qualifiers manually. Require a matching normalized operator and department, containment of the original production point in its uniquely named unit outline, and agreement between its administrative names and those at the point. Fifteen operations covering 30 commodity entries pass. Antamina PEU-64 links independently of the held MRDS coordinates. Morococha PEU-16 lies inside Toromocho PEM-69, while the name matches PEM-17. Keep that mismatch visible. The Jackeline sample has no invented point. Peru has [28 unplaced IDs](Vugg-Yearbook-gaps.csv), including 21 explicitly typed mines.

## Replay

Use [the source ledger](Vugg-Manto-sources.csv) and [page hashes](Vugg-Manto-pages.csv) with [manto.py](source/occurrences/manto.py). Raw files stay outside Git. A live service can change. Verify the named SHA-256 before treating a new download as the same edition. The full PDF hashes authenticate images that are absent from the page text.

From `source/occurrences`, use the project's geospatial Python environment, Poppler and Node. Run `python manto.py` and `node check_manto.cjs` against the published tables. With the original inputs in the paths listed and the pinned MED export, add `--sources` to the Python command. Use `--sources --write` only to regenerate. Rebuild the mine and public editions before `python check_workings.py` and `node check_manto.cjs --browser`. The latter needs Playwright with Chromium or the project's Edge channel. It checks offline navigation, held positions, chemistry, an area round trip and a USGS unit.
