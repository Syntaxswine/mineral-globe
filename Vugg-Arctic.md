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

## Where is Buk-4?

[Explore the section and filter by working](https://syntaxswine.github.io/mineral-globe/#field-notes/bukuka) · [32 references](Vugg-Arctic-working_mentions.csv) · [Eight sectors](Vugg-Arctic-sectors.csv) · [Event register](Vugg-Arctic-events.csv)

[Fersman’s archive](https://isaran.ru/delo/162859/) adds a lead for Bukuka and Belukha. [Check the catalogue scope](Vugg-Grove.md#a-separate-soviet-archive-lead) before using it.

**The pit link remains open.** A catalogue of working numbers alone can produce a false match. Ozerov’s 1946 paper describes three uses of 18. All page numbers in the next table are printed pages. Subtract 79 to find the corresponding PDF page.

| Object | What survives | What it can establish |
| --- | --- | --- |
| [Pit 18, p. 92](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=13) | A cross section with a surface cut and boreholes 6, 7 and 8 | [Page 95](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=16) places pits 18 and 19 in the second eastern sector. The estimate of 50 m by roughly 100 m describes the stockwork, a network of veins. It supplies no pit outline. |
| [Adit 18, p. 92](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=13) | Beneath the cut, steep quartz veins at 15–20 m depth | Collapse prevented direct examination at the face. Follow the author's citation to Levitsky, p. 151, for the change in dip. |
| [Vein 18, p. 94](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=15) | Listed in the northern sector | Its number gives no reason to move a northern sample to the eastern stockwork. |
| [3/56, Fig. 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) | Ontoev assigns the solid bismuthinite specimen to the stockwork of pit 18 | This locates a historical specimen. Its spectrum cannot supply quartz inclusion chemistry. |
| [Buk-4, description](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5) | Redina et al. describe quartz with bismuthinite, pyrite and wolframite. [Rows 13–15](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=7) concern inclusions in quartz. | The description gives no pit or vein number. The central and northern sectors, vein 7 and the pegmatite sector also list all four minerals. Sector lists do not prove contemporaneous growth in one vein. |

The 32 references are selected mentions transcribed from scan images, pp. 88–94. Repeated references remain separate. Compare drift 73 on pp. 89 and 90. Preserve the Cyrillic trench suffixes, including gaps. Ozerov lacked the logs for the 162 series and examined the dumps. The viewer sketches the reported geometry without inferring lengths, a survey bearing or a portal. See the [existing specimen and passage fingerprints](Vugg-Bukuka-trace.csv) and [inclusion register](Vugg-Kukulbey.csv).

**Growth order depends on the generation.** Ozerov places bismuth before most tungsten deposition in the eastern stockwork. The sentence crossing pp. 95–96 allows overlap. [Ontoev’s first generation](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=2) occurs among mica and molybdenite. [His second](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=3) accompanies or follows tabular wolframite. Species, generation and spatial scope differ between the accounts. These nine Bukuka observations preserve those differences. None assigns a fluid to pit 18.

**Next primary record.** Compare Ozerov’s [footnote, p. 88](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=9) and the [later bibliography](https://journal-vniispk.ru/0016-7770/article/download/285856/263435#page=22). The lead is О. Д. Левицкий, *Вольфрамовые месторождения Восточного Забайкалья*, 1939, p. 151. The cited page remains unread. A plan from report 305670 would help locate the workings. A dated collection log, marked specimen bag or annotated traverse tying Buk-4 to the cut would answer the separate sample question.

## Which fluids did fluorite trap?

[Compare three occurrences](https://syntaxswine.github.io/mineral-globe/#field-notes/fluorite) · [Reported spans](Vugg-Arctic-inclusions.csv) · [Host chemistry](Vugg-Arctic-fluorite.csv)

In a separate Transbaikalian study, [Redina et al., Minerals 11, 1183 (2021)](https://doi.org/10.3390/min11111183) report 78 inclusions under seven headings. We transposed the [publisher XML](https://mdpi-res.com/d_attachment/minerals/minerals-11-01183/article_deploy/minerals-11-01183.xml) and annotated it against [PDF v2, Fig. 3 and Table 2](https://mdpi-res.com/d_attachment/minerals/minerals-11-01183/article_deploy/minerals-11-01183-v2.pdf#page=7). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Preserve six reporting spans. Each of the four rightmost result cells covers two Ulan-Ude headings.

| Occurrence | Primary wt% NaCl equivalent | Later wt% NaCl equivalent | Limit |
| --- | --- | --- | --- |
| Arshan | 49.7–68.2 (12) | 11.7–14 (14) | Groups 2 and 3 pooled. The secondary paragraph mentions cracks across quartz despite the fluorite setting. Hold the host assignment open. |
| Yuzhnoe | 43.3–55.8 (10) | Unreported (15) | Group 2. The lower homogenization temperatures alone cannot quantify dilution. |
| Ulan-Ude | 52–62.5 (9) | 14.5–16 (7 + 11) | Pseudosecondary and secondary share the results. The eutectic inference applies only to the former. |

The authors use heating and freezing on a Linkam THMSG-600, ice or solid melting to estimate salinity and a 532 nm Raman system to identify gases and daughter phases. The optical chloride identifications lack a chloride Raman spectrum. The prose and table ranges differ at some endpoints. Keep both. No complete dissolved-element analysis follows from daughter minerals, melting or gas identifications. The [414 host fields](Vugg-Arctic-fluorite.csv) preserve 23 parameters × six groups × average, minimum and maximum in Table 1. The authors define “med” as average. A dash means below detection. The last four growth entries preserve the proposed fluorite generations from §5.1. Occurrence symbols in Fig. 1 imply no extraction or precise sampling coordinates.

## South Lakes Glacier and Ivigtut

[Inspect the deformation sequence](https://syntaxswine.github.io/mineral-globe/#field-notes/glacier). [Eigler et al., §4.2](https://publikationen.bibliothek.kit.edu/1000189750/174447402#page=6) place stage II after D1. The [Fig. 5 caption](https://publikationen.bibliothek.kit.edu/1000189750/174447402#page=7) places it during D1. The later discussion on pp. 15–16 favours retrograde fluids. The [pyrite rim in 561732A and junction fillings in 561730B](https://publikationen.bibliothek.kit.edu/1000189750/174447402#page=9) constrain local textures. They cannot settle the stage boundary. Keep these ten observations at the prospect, separate from GL-6.

At Ivigtut, [Pauly & Bailey, p. 47](https://tidsskrift.dk/meddrgroenland_geosci/article/download/140693/185078#page=48) report 7.17–7.45 wt% F and 3.82–4.66 wt% Cl in water released from siderite inclusions. The viewer flags this as a secondary report pending the underlying analytical records. No values have been attached to the later inclusion groups.

## Where mining occurred

[Table 4 in Finland’s 2020 Arctic mining study](https://julkaisut.valtioneuvosto.fi/server/api/core/bitstreams/f8bb56ac-5c3a-4cda-9c6b-36af16ec981e/content#page=45) credits GEUS. The [23 historical entries](Vugg-Arctic-operations.csv) include small trials and grouped periods. The figures refer to ore as listed. Keep overlapping dates and conflicting figures. Ten entries link to mapped study areas including the three [earlier sites](Vugg-Greenland.csv). Thirteen lack a placement here. The [eight further sites](Vugg-Arctic-sites.csv) include Lillian outside that table.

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

[Bondam, pp. 17–18](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=19) reports that one of four graphite zones was quarried. In the [plan after Bernard, 1915](https://data.geus.dk/pure-pdf/21935_GGU_Open-File_Report_92-6.pdf#page=20), the open cut, a trench and the buildings are distinguishable. North points toward the top right. The plan has a 50 m bar but no geographic grid. The printed deposit reference and the [2023 inventory, Appendix 1](https://data.geus.dk/pure-pdf/MiMa-R_2023_1_web.pdf#page=121) differ by **0.934 km**. A survey tie to the cut or buildings is still needed to identify the individual 1915 excavation.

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

### Compare the plans against the earlier review

[Inspect the six symbols](https://syntaxswine.github.io/mineral-globe/#field-notes/greenland) · [Pixel readings and ticks](Vugg-Arctic-openings.csv) · [Measured offsets](Vugg-Arctic-offsets.csv)

The [consultation draft, Fig. 2](https://naalakkersuisut.gl/-/media/horinger/2025/05/2305_amitsoq/udkast-til-projekt-kommissorium-dk.pdf#page=3) identifies the old mine in the lower graphite layer. The [old marks in Fig. 4](https://naalakkersuisut.gl/-/media/horinger/2025/05/2305_amitsoq/udkast-til-projekt-kommissorium-dk.pdf#page=5) support a working area on the island. GL-9 uses the middle symbol B rounded to four decimals. Keep this provisional position independent of the 1915 cut. The inventory references are 607.2 and 781.5 m away. The [two old symbols on Fig. 5](https://naalakkersuisut.gl/-/media/horinger/2025/05/2305_amitsoq/udkast-til-projekt-kommissorium-dk.pdf#page=6) both cluster near A, at 5.0 and 11.2 m. Cartographic symbol size and the assumed datum preclude matching entrances. F is proposed. No future access or plant feature counts as historical extraction.

Render PDF pages 5 and 6 with Poppler `pdftoppm -scale-to 2060 -x 155 -y 150 -W 1140 -H 899`. Pixel coordinates start at the upper left of the crop. For each axis, interpolate between its own two ticks with `value = v0 + (pixel − p0) × (v1 − v0) / (p1 − p0)`. Assume WGS84 / UTM zone 23N from the grid and island. The zone and datum remain assumptions. Convert to geographic coordinates, round to six decimals for comparisons and compute WGS84 geodesics. Printed decimals document the calculation, with no claim of sub-metre accuracy.

[GEUS 2013/11 Table 2](https://data.geus.dk/pure-pdf/29530_GEUS-R_2013_11_opt.pdf#page=52) gives one position twice at [Josva](https://syntaxswine.github.io/mineral-globe/#mine/GL-10) and one at [Lillian](https://syntaxswine.github.io/mineral-globe/#mine/GL-11). The nominal separation is 862.5 m. The 1990 description measures from the main vein. The [2013 account on p. 49](https://data.geus.dk/pure-pdf/29530_GEUS-R_2013_11_opt.pdf#page=49) reports extraction at Lillian, conflicting with the earlier account. Retain a working with an adit and disputed production. The 2,252 tons of ore, just over 60 tons of copper, over 50 kg of silver and 0.5 kg of gold belong to Josva.

**Find the original field sheet.** [GEUS p. 23](https://data.geus.dk/pure-pdf/29530_GEUS-R_2013_11_opt.pdf#page=23) reproduces Ghisler’s 1965 hand-coloured Alángorssuaq field map at reduced size. The margin reads 60 V 1, 21. The prose calls this Fig. 4 and the caption calls it Fig. 11. Search both Lilian and Lillian. The authors refer to an electronic appendix of 1∶20,000 scans indexed by workbook Table A.1. The published PDF has zero embedded attachments (`pdfdetach -list`), and the page image is only 617 × 916 pixels (`pdfimages -f 23 -l 23 -list`). Seek the full sheet and its grid before interpreting the endpoints. A field map can document an adit independently of ore shipments.

**Recount.** Eleven source rows carry the Greenland label. The global country polygons miss the island position GL-9 and include three MRDS records labelled Denmark. That yields thirteen by containment. Keep [the exceptions](Vugg-point-review.csv) and the [two counts](Vugg-country-coverage.csv) side by side.

## How to request the next records

The [report register](Vugg-Arctic-archive.csv) identifies 13 catalogue rows, including the already known 309229. The [Vernadsky museum](https://geologyscience.ru/bd_rosnedra/) exposes metadata. The linked Rosgeolfond document pages tried during this pass timed out. No report appendix or sample log was recovered.

* **Bukuka.** Start with [Bubyakin 305670, row 21](https://reports.geologyscience.ru/reports_full_list.php?npage=2519) for 1956 and [311964, row 4](https://reports.geologyscience.ru/reports_full_list.php?npage=12711) for 1955. Both indexes mention mine surveying. Request drawings and a specimen list. The [1981 passport](https://reports.geologyscience.ru/kadastr_view_one.php?id=258) warns of ±60 arcminutes. Keep the existing 2019 study box. A plan would still need a specimen key to assign the later samples to pit 18.
* **Koro-Samyr.** [Record 37653, row 7](https://reports.geologyscience.ru/reports_full_list.php?npage=3428) identifies two reserve blocks reconsidered for dredging in 2006. The [26 April 2018 auction](https://nedradv.ru/nedradv/ru/find_aucc?obj=48cdf6de830d494abc38a379c4359f9b) lists Drazhnik as winner for the outside parcel. This does not locate the 2006 blocks. Request the Yakut branch of the Far Eastern geological fund’s 2018 information packet under [item 18](https://earchive.tpu.ru/jspui/bitstream/11683/60582/1/TPU925094.pdf#page=115), including the datum and coordinate appendix. The [spatial sensitivity test](Vugg-Water-screen.md) still applies.

## Reproduction

Save the 44 items from the [register](Vugg-Arctic-sources.csv) under `source/occurrences/portal72`. Use the registered file names and save each URL and retrieval timestamp beside it in `.url` and `.time` sidecars without trailing whitespace. For the historical generation references reuse the parent build’s Ontoev reference in `inventory_inputs.py` via `kukulbey.py`. Reuse the parent build’s USGS MRDS archive (mrds.zip), independently fingerprinted in the three-record comparison. Verify byte lengths and hashes before rebuilding. Catalogue pages can move. Each report fingerprint covers the seven whitespace-normalized cell texts joined by tabs, UTF-8. [Workbook checksums](Vugg-Arctic-sheets.csv) also include Figshare MD5 values. The three supplementary tables by Smith, Banks, Ray and Bowers are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Columns were transposed and paired, and the diagnostics were added here.

From `source/occurrences`, run `python arctic.py` in the research environment with Poppler, bsdtar, NumPy, PyProj, lxml and openpyxl. The full overlay rebuild calls [arctic_sites.py](source/occurrences/arctic_sites.py) from `python mines.py`. Follow with `python public_release.py`. Run `python check_arctic.py --sources` for a second read of sheet XML, a comparison of all 414 fluorite fields with PDF text, plan colour checks with Pillow, source regeneration and checks against the embedded page. Without the flag it checks the published files. Run `node check_parts.cjs` to exercise the online and offline views.

[Compiler](source/occurrences/arctic.py) · [Independent cell checks](source/occurrences/check_arctic.py) · [Browser](source/occurrences/arctic.js)
