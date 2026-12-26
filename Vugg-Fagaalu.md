# Faga’alu quarry, Tutuila, American Samoa

**Extraction documented. Approximate location only.** The reports establish a rock aggregate quarry. Its excavation platform appears near **14.2878° S, 170.6921° W** in the historical imagery. This is a map estimate for review. The globe has no new point here yet. A downstream gauge, a water sample or a readout from a screenshot would put the dot somewhere else.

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

These are internal consistency checks. Every roof is on the same side of the excavation, so the estimated platform is an extrapolation. Neither fit measures absolute ground accuracy. The next test is an independently positioned orthophoto or survey that resolves the cut and access road. Keep the status bar and the inferred platform separate.
