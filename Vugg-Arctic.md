# What survived in Nalunaq quartz?

[Inspect the columns at Nalunaq](https://syntaxswine.github.io/mineral-globe/#mine/GL-4) · [Bukuka](https://syntaxswine.github.io/mineral-globe/#mine/KUK-1) · [Koro-Samyr](https://syntaxswine.github.io/mineral-globe/#mine/MV-44818) · [Source register](Vugg-Arctic-sources.csv)

In four inclusions from Sample 2, the ice temperatures can reproduce the paper's mean salinity. The corresponding workbook formulas look in an empty column. This matters because the authors used salinity to reconstruct elemental concentrations from laser signals. The surviving files do not tell us which individual laser analysis goes with which ice observation.

## Three views of the same vein

[Smith, Banks, Ray & Bowers, accepted manuscript](https://cris.brighton.ac.uk/ws/portalfiles/portal/30786598/1371.full.pdf#page=11) describe eight samples taken at the 300 and 350 m levels. The original pages cited here use PDF numbering. [Published article](https://doi.org/10.1144/SP516-2021-38) · [Supplement collection](https://doi.org/10.6084/m9.figshare.c.5635812)

1. Quartz–plagioclase veinlets cut main-vein quartz. Quartz–calcite–sulphide veins cut both. The authors associate visible gold with the later veins and interpret oxide rims and some secondary trails in terms of further deformation. [Five observations](Vugg-Arctic-stages.csv) keep observed contacts and inferred events separate. The authors found no unequivocal primary inclusions. The sequence does not date every laser signal.
2. The [heating and freezing stage](https://cris.brighton.ac.uk/ws/portalfiles/portal/30786598/1371.full.pdf#page=8) records phase changes. Weight percent NaCl equivalent is a model of salinity. Several dissolved salts can contribute. [Thermal ledger](Vugg-Arctic-thermal.csv) keeps workbook headings, ranges, cached values, inert formula text, blank dependencies and decrepitation notes. Table 1 and the sheet sometimes describe phase assemblages differently.
3. A 193 nm laser and quadrupole ICP-MS measured signals calibrated with solid and aqueous standards. Sodium was the internal standard. The authors used charge balance to reconstruct concentrations. [Paired cells](Vugg-Arctic-pairs.csv) give each sodium-normalized result and its reconstruction side by side. These samples do not validate a Vugg starting composition.

## Follow the four cells

[Table S1](https://doi.org/10.6084/m9.figshare.16686129.v1) cells N7–N10 evaluate the halite equation at blanks L7–L10. The constant term alone gives 26.242 wt%. The four ice readings instead appear in J7–J10. As a diagnostic, apply the ice equation used elsewhere in the same sheet, with d equal to minus the ice temperature in °C.

`wt% NaCl equivalent = 1.76958 d − 0.042384 d² + 0.00052778 d³`

| S1 row | Ice °C | Homogenization °C | As supplied, wt% | Ice test only, wt% |
| --- | ---: | ---: | ---: | ---: |
| 7 | −5.8 | 212 | 26.242 | 8.94 |
| 8 | −6.1 | 196 | 26.242 | 9.34 |
| 9 | −5.1 | 166 | 26.242 | 7.99 |
| 10 | −6.0 | 206 | 26.242 | 9.21 |

Their means and ranges for ice, homogenization and diagnostic salinity reproduce the four-member group in [Table 1, PDF p. 44](https://cris.brighton.ac.uk/ws/portalfiles/portal/30786598/1371.full.pdf#page=44) at the reported precision. The ice test gives 8.9 wt% on average. Nine [Table S2](https://doi.org/10.6084/m9.figshare.16686123.v1) columns from Sample 2 use 26.242 (S–Y, AA, AD). The manuscript even prints 26.24 for a NAL-2B example. Retain all values pending the analytical reduction sheets and a key between thermal observations and laser intervals. A blanket replacement with 8.9 would erase real variation.

* CE19 separately returns zero from blank CB19. The positive ice value in J6 is preserved. M14 and N14 are means, and BA41–BA55 contain a sorted repeat of BA4–BA18, including the duplicate. [Exclusions](Vugg-Arctic-excluded.csv) keep those 17 cells. The remaining 267 rows include five with decrepitation annotations. [Group counts](Vugg-Arctic-counts.csv) reconcile to the paper except Sample 3, with 39 against 41. This does not identify the missing readings.
* Across [all 99 analyses](Vugg-Arctic-analyses.csv), the row headed “Cl molality” reproduces `10 × wt% / 58.5`. For a hypothetical binary NaCl solution this is moles per kilogram of **solution**. Divide again by `1 − wt%/100` to express moles per kilogram of **water**. This is a dimensional comparison. Chloride in the actual mixed brine, and the intended basis for the published charge balance, require further evidence.
* For [Table 2](https://cris.brighton.ac.uk/ws/portalfiles/portal/30786598/1371.full.pdf#page=45) we matched each run stem without regard to case and required sodium within 1 mg/kg of the printed integer. Every column had one candidate. [Four of 18 comparisons](Vugg-Arctic-paper.csv) differ by more than 0.005 in salinity or chloride. For example, the second printed column and S2-L both give 45.00 wt%, but Cl is 5.79 versus 7.6923. Check the typeset edition and the authors’ calculations before choosing.
* [S2](https://doi.org/10.6084/m9.figshare.16686123.v1) has 79 extended analyses. [S3](https://doi.org/10.6084/m9.figshare.16686126.v1) has 20 gold-focused analyses on the tab named Sheet1. The authors describe filtering affected gold signals. Preserve the less-than result in S3 E8 even though E13 gives zero. Of 1,028 pairs, 213 have censored signals and reconstructed zeros. S2 BX11 is numeric with zero in BX24. For 82 more pairs (72 Zn, 9 Cu, 1 Ag), reconstructed concentration differs from simple multiplication of the relative result by reconstructed Na. This is a diagnostic for reduction conventions, no claim that the simple product is correct.
* [Brighton record 274](https://doi.org/10.17033/DATA.00000274) contains 45 CSV files. [Run index](Vugg-Arctic-runs.csv) records name, path, bytes, digest, channels, start and end times, and number of time steps. Exact filenames connect 89 columns to 33 files. No matching NAL-7B.csv was found for the other ten. The remaining 12 files have no direct column join. Keep the original archive at Brighton. A run match alone cannot identify burst limits or distinguish a fluid pulse from solid gold.

## Where mining occurred

[Table 4 in Finland’s 2020 Arctic mining study](https://julkaisut.valtioneuvosto.fi/server/api/core/bitstreams/f8bb56ac-5c3a-4cda-9c6b-36af16ec981e/content#page=45) credits GEUS. The [23 historical entries](Vugg-Arctic-operations.csv) include small trials and grouped periods. The figures refer to ore as listed. Keep overlapping dates and conflicting figures. Eight entries link to mapped study areas including the three [earlier sites](Vugg-Greenland.csv). Fifteen lack a placement here. [Five new site records](Vugg-Arctic-sites.csv) each have a second source.

| Site | Placement and limit |
| --- | --- |
| [Nalunaq](https://syntaxswine.github.io/mineral-globe/#mine/GL-4) | Amaroq MRE5 §4.1 gives an approximate position to minutes. The historical table ends in 2013. Do not infer present status from that interval. |
| [Seqi](https://syntaxswine.github.io/mineral-globe/#mine/GL-5) | The centre of the dashed area on FR813 Fig. 5 uses all 18 lichen stations in Table 1. The figure spans multiple working locations. |
| [Black Angel](https://syntaxswine.github.io/mineral-globe/#mine/GL-6) | The labelled deposit star in Data 7, 104, Fig. 2 uses the six camera stations in Table 1. Neither the marble operations nor satellite deposits inherit this point. |
| [Blyklippen](https://syntaxswine.github.io/mineral-globe/#mine/GL-7) | Bulletin 21, entry 72Ø-188 locates the hillside. SR243 gives 554,000 t against 545,000 t in Table 4. Accounts end in 1962 or 1963. The Nyhavn shipping site lies elsewhere. |
| [Qullissat](https://syntaxswine.github.io/mineral-globe/#mine/GL-8) | District marker only. A 2009 inventory gives the same coordinates for the coal mine and town. SR230 independently reports extraction in 1924–72. |

[Three MRDS records](Vugg-Arctic-related.csv) carry the source label Denmark but plot in Greenland. Their names and references matter. MRDS 10073071 explicitly cites the Black Angel mine at Marmorilik, yet the point lies **85.05 km** from GL-6. MRDS 10133053 lies **2.34 km** from GL-6 and lists the same metals. Both are strong candidates for repeated descriptions of the same operation. Keep those source points separate, with a warning on the outlier. MRDS 10038193 describes a chromium area 16.38 km from GL-2. Corundum alone cannot make it the ruby mine. Distances use the WGS84 ellipsoid between published or derived references.

[Map calibration](Vugg-Arctic-controls.csv) uses the full PDF page rasterized with Poppler to 850 px on the long edge, origin at upper left. Fit easting and northing to x, y and a constant. Use nominal WGS84 / UTM 22N for Seqi. Black Angel Table 1 labels ETRS89 / UTM 22N. Interpret its printed metre grid in nominal UTM 22N for this regional approximation. No precise datum transformation is claimed. The largest position change from omitting a control is 5.7 m. The worst omitted station residual is 70.27 m. The symbols alone span hundreds of metres. The portal WFS export remains outside the published data. These locations come from the individually cited publications.

## Greenland workings still under review

[19 observations from six survey publications](Vugg-Greenland-review.csv) extend the [23-entry history](Vugg-Arctic-operations.csv). These are evidence rows. They add no map points. A candidate number refers to a row of that history, including cases where the comparison argues against a join. Blank numbers mark two additional leads, Niaqornaat and Lillian. Each observation keeps the file hash, page, printed position where available and a reason for holding the record.

### One cut at Amitsoq

[Bondam, pp. 17–18](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=19) reports that one of four graphite zones was quarried. In the [plan after Bernard, 1915](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=20), the open cut, a trench and the buildings are distinguishable. North points toward the top right. The plan has a 50 m bar but no geographic grid. The printed deposit reference and the [2023 inventory, Appendix 1](https://data.geus.dk/pure-pdf/MiMa-R_2023_1_web.pdf#page=121) differ by **0.934 km**. Obtain a survey tie to the cut or buildings before assigning a working.

| Account | Dates and quantities | What remains open |
| --- | --- | --- |
| Bondam, Fig. 6 and text | Quarrying began in 1914. Exploitation ended in 1922. The 571 tons in 1918–21 are concentrate. | Compare the last shipment with the last extraction. |
| [2002 fact sheet](https://data.geus.dk/pure-pdf/2002_Fact_Sheet_02_Early_mining_activities.pdf#page=1) | 1915–24, 6,000 t of ore, both underground and open pit. The table gives 21.5% graphite, the next page 21%. | Retain both grades. Both describe the ore. |
| [Thrane & Kalvig, 2018, p. 11](https://data.geus.dk/greenlanddb/webresources/dodex-report-file/released-report/32599#page=11) | 1914–24, about 6,000 tonnes of ore at 21% graphitic carbon. | Follow the citation to Nielsen 1973. |

### Two coordinates for Akuliaruseq

[Bondam, p. 8](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=10) prints a peninsula reference at 67°37′30″ N, 51°45′00″ W and describes trial quarrying. [Thrane & Kalvig, 2019, p. 6](https://data.geus.dk/pure-pdf/2019_Thrane_Graphite_potential_in_Greenland.pdf#page=6) ties the name to Eqalussuit. The [2023 deposit table](https://data.geus.dk/pure-pdf/MiMa-R_2023_1_web.pdf#page=121) prints 67.6460, −53.5820 and classifies the deposit as unexploited. The references differ by **77.853 km**. The quantities in the early account also fail to isolate the 50 t trial listed for 1912. Keep both positions. A deposit classification can coexist with small historical excavations.

The other two graphite entries illustrate the risks of counting every tonne as production. At [Utoqqaat, p. 20](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=22), about 80 t were sampled from two zones along 164 m. At [Langø, p. 21](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=23), the 1845 pits and a later bulk sample require separate entries. Seek the Lindås pit sketch. On [Nuussuaq, p. 27](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=29) the Qaarsut position belongs to graphite. Transferring it to the nearby coal mine would assign the wrong commodity. The same page identifies Niaqornaat as a separate historical graphite lead.

### Two workings on a possible continuation of a vein

[Erfurt & Lind, p. 8](https://data.geus.dk/pure-pdf/20608_GGU_Open_File_Report_90-7.pdf#page=10) distinguish the copper producer Josva from the Lillian exploratory adit about 1.5 km southwest. Lillian lacks the bornite-rich zone described at Josva. Continuity is an interpretation. Neither the mineral association nor the inferred connection supplies a growth sequence. Josva's reported 1853–55 and 1905–14 mining periods cast doubt on the overlapping dates in Table 4. The [fact sheet, p. 2](https://data.geus.dk/pure-pdf/2002_Fact_Sheet_02_Early_mining_activities.pdf#page=2) gives 2,200 t of ore for 1904–15. Compare this separately from the estimated maximum of 90 tons of copper metal. The same sheet traces equipment from Josva to Amitsoq.

To reproduce, run [check_greenland.py](source/occurrences/check_greenland.py) with PyProj. The distances use a nominal WGS84 ellipsoid with no datum correction. They quantify disagreement between printed references only. For the optional source check save the six linked PDFs under their CSV filenames in one folder and run `python check_greenland.py --sources PATH_TO_FOLDER` with Poppler installed. This checks bytes, SHA-256 and page anchors. Inspect the scans for symbols, dates and punctuation, especially the labels in Fig. 6 which the text layer misses.

## How to request the next records

The [report register](Vugg-Arctic-archive.csv) identifies 13 catalogue rows, including the already known 309229. The [Vernadsky museum](https://geologyscience.ru/bd_rosnedra/) exposes metadata. The linked Rosgeolfond document pages tried during this pass timed out. No report appendix or sample log was recovered.

* **Bukuka.** Start with [Bubyakin 305670, row 21](https://reports.geologyscience.ru/reports_full_list.php?npage=2519) for 1956 and [311964, row 4](https://reports.geologyscience.ru/reports_full_list.php?npage=12711) for 1955. Both indexes mention mine surveying. Request drawings and a specimen list. The [1981 passport](https://reports.geologyscience.ru/kadastr_view_one.php?id=258) warns of ±60 arcminutes. Keep the existing 2019 study box. A plan would still need a specimen key to assign the later samples to pit 18.
* **Koro-Samyr.** [Record 37653, row 7](https://reports.geologyscience.ru/reports_full_list.php?npage=3428) identifies two reserve blocks reconsidered for dredging in 2006. The [26 April 2018 auction](https://nedradv.ru/nedradv/ru/find_aucc?obj=48cdf6de830d494abc38a379c4359f9b) lists Drazhnik as winner for the outside parcel. This does not locate the 2006 blocks. Request the Yakut branch of the Far Eastern geological fund’s 2018 information packet under [item 18](https://earchive.tpu.ru/jspui/bitstream/11683/60582/1/TPU925094.pdf#page=115), including the datum and coordinate appendix. The [spatial sensitivity test](Vugg-Water-screen.md) still applies.

## Reproduction

Save the 34 items from the [register](Vugg-Arctic-sources.csv) under `source/occurrences/portal72`. Use the registered file names and save each URL and retrieval timestamp beside it in `.url` and `.time` sidecars without trailing whitespace. Reuse the parent build’s USGS MRDS archive (mrds.zip), independently fingerprinted in the three-record comparison. Verify byte lengths and hashes before rebuilding. Catalogue pages can move. Each report fingerprint covers the seven whitespace-normalized cell texts joined by tabs, UTF-8. [Workbook checksums](Vugg-Arctic-sheets.csv) also include Figshare MD5 values. The three supplementary tables by Smith, Banks, Ray and Bowers are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Columns were transposed and paired, and the diagnostics were added here.

From `source/occurrences`, run `python arctic.py` in the research environment with Poppler, bsdtar, NumPy, PyProj, lxml and openpyxl. The full overlay rebuild calls [arctic_sites.py](source/occurrences/arctic_sites.py) from `python mines.py`. Follow with `python public_release.py`. Run `python check_arctic.py --sources` for a second read of sheet XML, source regeneration and checks against the embedded page. Without the flag it checks the published files. Run `node check_parts.cjs` to exercise the online and offline views.

[Compiler](source/occurrences/arctic.py) · [Independent cell checks](source/occurrences/check_arctic.py) · [Browser](source/occurrences/arctic.js)
