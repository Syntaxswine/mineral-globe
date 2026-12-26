# Faga’alu quarry, Tutuila, American Samoa

**One approximate working.** [Open the terrain profiles](https://syntaxswine.github.io/mineral-globe/#shore/tutuila) or [show ASQ-1 on Earth](https://syntaxswine.github.io/mineral-globe/#mine/ASQ-1). The 2012 orthophoto places the excavation platform near **14.2879° S, 170.6921° W**. The earlier station fit gives 14.2878° S, 170.6921° W. Both use the same landmarks. No gauge or stream station is plotted as a mine.

## Separate the evidence

| Source to save | What to inspect | What it supports |
|---|---|---|
| [Horsley Witten Group and Center for Watershed Protection, plan.pdf](https://repository.library.noaa.gov/view/noaa/989/noaa_989_DS1.pdf#page=61) | Appendix B, memo of 30 August 2012, Figure 2 on printed page 3, PDF page 61 | The diagram separates the excavation platform from the upper and lower operating areas, entrance and ponds. Its 29 September 2009 base image predates the assessment. The authors caution that it illustrates general positions. The paragraph on the rock cut describes groundwater seeping from the upper end. |
| [Whitall and Holst 2015, report.pdf](https://library.oarcloud.noaa.gov/noaa_documents.lib/NOS/NCCOS/TM_NOS_NCCOS/nos_nccos_201.pdf#page=12) | NOAA NOS NCCOS 201, Figure 2 and Table 1, printed page 4, PDF page 12 | The aerial photo labels the quarry. WS03 lies upstream and WS01 downstream. Coordinates belong to the sampling stations. The dots allow a coordinate fit. |
| [Biggs et al. 2024, storms.pdf](https://repository.library.noaa.gov/view/noaa/56142/noaa_56142_DS1.pdf#page=2) | Figure 1 and §§2.1–2.2 on PDF pages 2–3 | The authors report establishment in the 1960s and describe a blast face and processing areas. QRY measures the stream downstream. The surrounding basalt geology alone cannot identify a particular product or mineral. |

Keep the surface runoff, groundwater seepage and modern sediment transport separate from mineralizing fluids. These sources establish neither an ancient fluid composition nor current production.

## Reproduce the location check

Save the linked PDFs under the three names above. Run `python source/occurrences/check_fagaalu.py PATH_TO_PDFS` using Python 3, numpy, pypdf, pypdfium2, Pillow and pyproj. The [script](source/occurrences/check_fagaalu.py) checks the three SHA-256 fingerprints and recalculates the comparisons. All pixel observations below use the top left as origin. PDF pages count from one.

1. Render report page 12 at 1.45 pixels per PDF point. Read the 17 separable yellow station marks and their labels. NB99 appears in the table without a separately identifiable symbol in this image. Fit the labelled centres to Table 1 in WGS84 UTM zone 2S, assuming a WGS84 geographic basis. The affine fit has 3.3 m RMS residual, maximum 5.6 m. The table prints four decimal places.
2. Compare the small pale roof, large white roof, eastern roof at the frame edge and small roof by the road. They are candidate matches east of the excavation. The script records the four centre pairs. To inspect them, render plan page 61 at scale 3.3 with pypdfium2 crop (381, 332, 72, 331) and report page 12 at scale 12 with crop (111, 674, 442, 83). Crops give margins in PDF points, left, bottom, right, top. Fit a rotation, translation and uniform scale between images. The four roof residuals range from 0.9 to 2.3 m.
3. On the full plan page at scale 1.1, transfer the arrow near (277, 411) and the platform label near (315, 292). For the status bar, read 14°17′17.01″ S, 170°41′30.23″ W. If those numbers refer to the arrow, they disagree with its registered position by about **67 m**. The screenshot does not establish what object the numbers locate.
4. Drop one roof at a time. The discrepancy ranges from 60 to 70 m and the platform estimate shifts by up to 8 m. Keeping only WS01–WS04 as map controls shifts both estimates by less than 1 m relative to the full fit.

These are internal consistency checks. Every roof is on the same side of the excavation, so the estimated platform is an extrapolation. Neither fit measures absolute ground accuracy. The second test below uses an independent orthophoto. Keep the status bar and the inferred platform separate.

## Test against a second aerial survey

The [NOAA 2012 orthophotography record](https://www.fisheries.noaa.gov/inport/item/49496) describes 30 cm imagery. In [2LNK532419.tif](https://coastalimagery.blob.core.windows.net/digitalcoast/American_Samoa_2012_1417/TUT_ANU/2LNK532419.tif), read the 1,000 × 700 window starting at column 1966, row 1633, zero-based. The bare cut is above the processing yard. A winding road connects the levels. The four matching roofs lie to the east. Use the [roof coordinates](Vugg-Shore-alignment.csv) and the plan pixels above. The reader should check the matches before accepting the fit. The automatic test checks file identity, pixel values and arithmetic.

The GeoTIFF names NAD83 HARN, uses a NAD83 geographic definition, and supplies a UTM 2S grid in metres. The plate is in American Samoa. Treat the local grid as coincident with WGS84 UTM 2S for an approximate comparison. This assumption leaves datum and epoch differences unresolved. All precision beyond four decimal degrees in the register serves replay only.

| Comparison | Station map | Orthophoto |
|---|---:|---:|
| Arrow to status readout | 66.7 m | 69.1 m |
| Estimated platform latitude | −14.287772 | −14.287857 |
| Estimated platform longitude | −170.692077 | −170.692052 |
| Largest platform shift after omitting one roof | 7.9 m | 1.3 m |

The estimated platform positions lie 9.7 m apart. The globe uses the orthophoto estimate. The different image dates, the choice of a label centre on a conceptual plan, and the common roof matches limit accuracy. A current boundary or working face would need a fresh survey.

## Six ground profiles

The [2012 survey](https://www.fisheries.noaa.gov/inport/item/52876) describes ASVD02 elevations on Tutuila, with the collection in NAD83 PACP00. The [2022 survey](https://www.fisheries.noaa.gov/inport/item/72145) gives NAD83 PA11 ellipsoid heights. Both distributed rasters identify their projected grid as EPSG:6636. The 2012 collection description and file CRS differ. Preserve both.

Read the [1,086 sampled cells](Vugg-Shore-profiles.csv) at eastings 533190.5, 533210.5 and 533230.5 m, with one cell centre every metre from northing 8420520.5 to 8420340.5 m. Subtract the southern cell in each year and line separately. The plot compares relative terrain. The register preserves raw heights to the nearest millimetre for calculation checks. That rounding implies no survey accuracy. An apparent difference between lines cannot by itself establish material removed, dates of operation or the cause of a change.

For a fresh replay, download the nine files prefixed `fagaalu/` from the [input register](Vugg-regional-sources.csv) into a directory of that name under `source/occurrences`. Check their SHA-256 values. Add rasterio to the Python requirements above. In that working directory run `python -c "import quarry_checks as q; q.ground()"` and compare the files using the [source checks](source/occurrences/check_quarry_field.py). The [importer](source/occurrences/quarry_checks.py) records raw units, georeferencing assumptions and pixel centres.

## Wassu in The Gambia

**Laterite extraction documented, placement withheld.** The [Permanent Delegation’s 2015 submission, reference 6063](https://whc.unesco.org/en/tentativelists/6063/) describes a pillar-shaped cut on a ridge east of the circles and partly worked blocks. It cautions that some shallow features could result from erosion. The [Gambian tourism project document, PDF p. 37](https://tdrgp.gm/public/uploadedfiles/1726917094_c8c755495d13fdc4d5e1.pdf#page=37) also puts the quarry east. The submission prints N13 41 24 W14 52 39, conventionally 13.6900°, −14.8775°. Neither source supplies a verified working boundary here.

Two visitor references give positions for the **circles**. Test the printed point against each one on the WGS84 ellipsoid. [360 Gambia](https://www.360gambia.com/virtual-tours/wassu-stone-circles-gambia/) gives 13.69166°, −14.87301°, placing that point 519 m away at bearing 249.3°. The [Megalithic Portal](https://www.megalithic.co.uk/article.php?sid=14671) gives 13.691716°, −14.873086°, yielding 514 m at 248.3°. Both point west-southwest. These references may share a source and neither surveys the quarry. The documents could be read online but the direct bulk downloads returned HTTP 403. The check repeats the bearing calculations from these transcribed inputs. Seek a national heritage boundary map or field survey. No reflected point, centroid or count of separate cuts was invented.
