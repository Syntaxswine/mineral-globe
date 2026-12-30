# Does the chemistry belong to this generation?

[The federal inventory](https://syntaxswine.github.io/mineral-globe/#registers/oam/yukon/13354) now supplies a second production reference for Comstock. The mineral survey names Porcupine Vein as an alias. The original selection below retains its isotope-only rules. [Compare all 172 federal rows](Vugg-OAM-yukon.csv).

[Compare two sites in Juneau](https://syntaxswine.github.io/mineral-globe/#registers/yukon/pairs/74) · [Follow one drill hole](https://syntaxswine.github.io/mineral-globe/#registers/yukon/depths/13) · [Inspect two quarry outlines](https://syntaxswine.github.io/mineral-globe/#registers/yukon/overlap/19) · [Compare Bukuka waters](https://syntaxswine.github.io/mineral-globe/#registers/yukon/pit/1)

## The same measurement on both sides

We tested the [54 assemblage patterns](Vugg-Overprint.md) against the Government of Yukon's [sulphide compilation](https://open.yukon.ca/en/data/yukon-sulphide-pb-and-s-isotope-compilation). It includes 106 rows for Alaska. For each of the [2,851 original records](Vugg-Overprint-records.csv), find the shortest WGS84 ellipsoidal distance to any of 2,628 survey rows. Retain all ties within 1 mm of the minimum. Repeat with the published geometry instead of the latitude and longitude fields. The [nearest rows](Vugg-Yukon-nearest.csv) retain the original code, row and target-list status, including held records. The [54 summaries](Vugg-Yukon-windows.csv) use tabulated coordinates. The centre of a pattern is an analysis location.

Only L13, Juneau, has even one member within 5 km. Of its 75 input records, 23 are within 1 km (15 list pyrrhotite, 8 omit it), 60 within 5 km. One held record is outside both screens. The nearest member in L02, Rainy Creek, is 29.42 km away. The other 52 are over 1,000 km away. This is a regional dataset with a very limited ability to test the global candidates. None of the 54 gains a demonstrated overprint from this comparison.

[Replay the pair tests](Vugg-Yukon-pairs.csv) in [original row order](Vugg-Overprint-pairs.csv). For both sides of a pair, intersect the sets of nearest survey IDs. This is a test of whether one could obtain **separate** measurements by using proximity alone. It cannot test whether the chemistry differs.

| Pair selection | Trial rows | At least one shared nearest ID |
| --- | ---: | ---: |
| Original | 7 | 7 |
| Exactly matched lists after removing the target | 34 | 32 |
| Relaxed | 118 | 115 |

Rules reuse some pairs. All five exceptions occur in L02 or L13. Switching to map geometries changes 62 nearest-ID lists in L41 and L47 and two shared-ID results in L47, both from 1043 to 2383. Row 2383 at Cob has an internal discrepancy of 391.6 km. No location was repaired. The broad result mainly reflects the limits of this one survey.

### Juneau, L13

* In row 74 the two sites share pyrite and quartz. For JU156 (MED 202204) and Bull Consolidated (JU160, MED 196692), the nearest isotope is **the same** galena sample P-3670 at Perseverance, YGS 1122. It is 1,265 and 1,372 m away respectively. Its lead ratios cannot date pyrrhotite at either site. The same pair recurs under two other rules.
* The pattern centre is 8.35 km from the nearest survey coordinate. The closest individual record, Glacier (JU173, MED 197645), is 159.86 m from I-3763. [Table 6 of USGS OFR 87-259](https://pubs.usgs.gov/of/1987/0259/report.pdf#page=30) indexes that sample under **Ascension**, a different working. Ascension's own MED record JU170 is 505 m from I-3763. The Glacier row GM-3765 shows dashes in the index. A nearest-point join would give Glacier a measurement that belongs elsewhere.
* [22 indexed table rows](Vugg-Yukon-alaska.csv) retain individual samples and levels. Eleven numerical triples agree with the survey. Inspect the South Pit ID (7860-1 in indexed text vs 79GD-1), latitude of AJSP-3, and Tradewell / Treadwell spelling on the scan. The PDF image could not be fetched. Indexed dashes are unresolved. The compilation cannot recover the level from a shared surface point.
* Next test for this pair: image a crosscut or a replacement rim on separate, located pyrite–quartz specimens from each working. Verify the identity of pyrrhotite and its contact with pyrite, then analyse each generation separately. A catalogue omission is weak evidence for absence. Start with the [USGS descriptions](Vugg-Overprint-Alaska.csv) and verify the sample ledger before comparing ratios.

## Bellekeno, Keno Hill

[Hantelmann (2013)](https://doi.org/10.7939/R3QV3CC2K), Tables 4-6 and 4-7 (printed pp. 48 and 51, PDF 59 and 62), Appendix IV (PDF 262–275). **No sulphur match survives checking the original table.** [Reopen the 15 depth tests](Vugg-Yukon-depths.csv). Match the Bellekeno block to the 53 YGS rows at [105M 082](https://data.geology.gov.yk.ca/Occurrence/15128). Remove spaces and initial zeros in the metre field. Require the same hole and exact printed depth. For Table 4-6, test the abbreviated BKUD- as a candidate for BKUD09-. This explicit assumption does not establish specimen identity. Seven depths coincide. Only **BKUD09-171 at 43.5 m** initially matches the survey sulphur host and stage.

| Observation at 43.5 m | What the source says |
| --- | --- |
| [Survey row 2188](https://syntaxswine.github.io/mineral-globe/#registers/yukon/isotope/2188) | BKUD09-171, Bellekeno-99, stage 7 sphalerite, IRMS, δ³⁴S 0.8 ± 0.6‰ VCDT |
| [Table 4-6, left column, stage 3, row 12 of the transcription](https://syntaxswine.github.io/mineral-globe/#registers/yukon/audit/2188-S) | BKUD-171, Bellekeno-99, stage 3 sphalerite, 1.0‰ CDT. The stage 7 sphalerite value 0.8 appears under BKUD-139 at 8 m in the right column, row 42. |
| [Appendix IV, PDF 268](https://syntaxswine.github.io/mineral-globe/#registers/yukon/belle/259) | Ten primary stage 7 sphalerite inclusions FI 259–268 span 210–256 °C in homogenization temperature. Seven final salinities span 11.8–19.0 wt% NaCl equivalent. The interval also contains stage 6 siderite. |

A 0.2‰ difference alone would be inconclusive. The problem is the **stage assignment**. Do not use the survey value as the sulphur composition of these inclusions. Even a matching solid analysis would require locating the analysed grain in relation to the inclusion chip.

[Contrast 51.2 m in BKUD09-143](https://syntaxswine.github.io/mineral-globe/#registers/yukon/depths/2). YGS attributes sulphur analyses to galena 8 and pyrite plus sphalerite 4. Table 4-6 has two stage 4 entries at the abbreviated label (0.7 and 1.4‰ CDT). Fluid data belong to siderite 6 and sphalerite 9. Even a matching depth and the word sphalerite would miss the difference.

### What survives the conflict

Figure 4-1 (PDF 25, printed p. 14) separates several periods of sphalerite growth. The text explains how a later mineral can occupy an older void without growing alongside the original host. Figure 5-4 (PDF 73, printed p. 62) independently identifies **BKUD09-171 at 43.5 m as stage 7 sphalerite for the inclusion study**. That supports the timing of the fluid measurements. It cannot identify which grain supplied the sulphur measurement.

The author interprets ranges within a single growth zone as possible evidence of mixing or multiple fluids. To examine that claim, take the three sample, host and stage combinations in the caption. From [Appendix IV](Vugg-Yukon-belle.csv) require both Th and final salinity on the same row. Restrict the range calculation below to P, leaving PS (pseudosecondary) outside. These are checks against the appendix, not a digitization of the plotted marks.

| Sample and stage | Paired P | FI numbers | Th range, °C | Salinity range, wt% NaCl equivalent |
| --- | ---: | --- | ---: | ---: |
| BKUD09-171, 32.8 m, siderite 6 | 6 | 91, 101, 278, 281, 284, 285 | 243.3–281.7 | 13.2–19.7 |
| BKUD09-171, 43.5 m, sphalerite 7 | 7 | 259, 260, 263–267 | 210–244 | 11.8–19.0 |
| BKUD09-160, 56.5 m, siderite 9 | 6 | 84–88, 90 | 222.5–276.3 | 5.3–11.2 |

The spread persists within the seven paired primary readings on chip 1 in stage 7. FI 261 has the highest Th of the ten but no final salinity, so the paired maximum is lower. Compare [FI 260](https://syntaxswine.github.io/mineral-globe/#registers/yukon/belle/260) and [FI 264](https://syntaxswine.github.io/mineral-globe/#registers/yukon/belle/264) on that chip. Locate both cavities on a growth-zone image and check for healed trails, stretching and consistent phase behaviour before attributing the spread to mixing.

### Audit the whole reference

[Survey vs thesis](Vugg-Yukon-comparison.csv) covers every YGS row citing Hantelmann (74 records, some with both series). The two searches are independent. First find printed rows at the normalized label, then find rows with coincident analytical fields anywhere in the table. Require the intersection for a joint match. Keep all ties. Row numbers for sulphur run down the left column then down the right. Lead rows follow the printed order. Both transcriptions were checked against rendered page images. Keep 2 SE and all four printed Pb ratios in the register.

| Series | Survey results | Label located | Fields found somewhere | Both in same row |
| --- | ---: | ---: | ---: | ---: |
| [Sulphur, Table 4-6](Vugg-Yukon-sulphur.csv) | 70 | 66 | 67 | 2 |
| [Galena lead, Table 4-7](Vugg-Yukon-lead.csv) | 18 | 6 | 16 | 1 |

* Sulphur requires the same mineral label, stage and signed number. CDT and VCDT retain their source labels. This is a transcription check with no standards conversion. Only YGS 2028 and 2029 coincide on both tests. Across the table, the three unmatched host, stage and number combinations would reconcile by reversing one sign each (1.5, 1.4 and 9.4). This observation about totals gives no sample reassignment rule. Thirty survey results have multiple field candidates.
* Lead uses the printed 206/204, 207/204 and 208/204 triples. Only YGS 2028 agrees on the triple and label. [Inspect YGS 2074](https://syntaxswine.github.io/mineral-globe/#registers/yukon/audit/2074-Pb). Its survey sample BKUD09-143 at 54 m is row 12 of Table 4-7. Its lead triple occurs at row 3, BKUD09-158 at 37 m. YGS 2224 and 2270 have no equal triple. Missing depth is never treated as a wildcard.
* The pattern warrants a check of the survey import and the underlying analytical worksheet. It does not identify the cause or show which version should replace another. The globe preserves both sources. Request the laboratory ID, subsample or chip ID, unshortened drill-hole label and stage before importing these measurements into any recipe.

[274 dated rows](Vugg-Yukon-belle.csv) include six named mines. The appendix states 288. The visible dates and numbered rows agree at 274. Missing numbers are 9, 17–22, 67, 70, 114, 122, 220, 236 and 239. FI 16, 32 and 33 have blank timing. The extraction decodes a non-Unicode subset by column and page position. Two bold FI 119 values (269.0 and −8.5) were read visually. The CSV retains raw glyphs, page and vertical coordinate. The author prefers clathrate-based salinity when both estimates exist.

Within Bellekeno, select primary (P) inclusions with the printed host sphalerite and a numerical Th. Median Th is 231.5 °C for stage 7 (42) and 171.75 °C for stage 9 (6). Published final salinities have medians of 15.0 (29) and 6.4 (7) respectively. These are separate subsets with individual inclusions clustered within chips. The later sample is small. They cannot establish a cooling trajectory for a single fluid. Secondary inclusions in stage 8 quartz show why timing must be checked separately.

## What constitutes a later event?

[Pryer (2017)](https://doi.org/10.7939/R3Q23RD6K), Keglovic deposit, PDF 154–156, 160, 162 and 205–206. Stage 2b hydrous silicate needles overprint sphalerite-2 (Fig. 5.5J). Some later fractures cut the earlier mineralization, and stage 4 quartz-5, calcite-4 and zeolite occupy still later openings. The [ten observations](Vugg-Yukon-events.csv) distinguish cuts, rims, shared stages, repeated hosts and optical comparisons.

[Tables 5.7 and 5.8](Vugg-Yukon-keg.csv) contain 50 rows representing 99 inclusions. Use page plus row because FIA numbers repeat. Keep wt% NaCl equivalent from ice separate from clathrate estimates, including reported zeroes. An asterisk refers to gas homogenization. In Table 5.8 row 3, 340 is under Td and Th is blank. Do not add the liquid, vapour and solid columns to the salinity or use those numbers to infer a bulk solution. The author warns about CO₂ in the ice calculation. Quartz-4 in the stage 3 table cannot by itself distinguish 3a from 3b.

## Macmillan Pass

[Magnall (2015)](https://doi.org/10.7939/r3-1t8w-dw20), PDF 148–149, 171 and 318–334.

* [Count the original gas bursts](Vugg-Yukon-gases.csv). C.1 has 63 releases with 16 species, 1,008 fields in mol%, and seven weighted summaries. A gas release can sample multiple inclusions. Across all 70 columns, totals range from 99.991 to 100.009. [Recompute each mean](Vugg-Yukon-means.csv) by summing concentration times moles and dividing by total moles. Among 96 calculable fields, maximum absolute departure from the printed mean is 0.01516 percentage points or less using the rounded inputs. For 82-86A-37 Q2, the 9286d weight prints as five hash signs. Leave all 16 results blank and preserve run label 92986g.
* [Eight printed CO₂ means](Vugg-Yukon-carbon.csv) in Table 4.1 include TYK1-11 Q2 (23.46 mol%, n = 7) without its individual columns in C.1. The shorter 86A-22 Q2 label has the same mean as 82-86A-22 Q2. TYK1-9 and TYK1-11 milky Q1 exceed clear Q2 by 12.71 and 21.72 mol percentage points respectively. Two comparisons cannot establish chronology or refute the author's warning about the lack of systematic correlation. Q1 and Q2 describe quartz appearance. The growth stages refer instead to stage 1 ankerite and stage 2 quartz and barytocalcite.
* [C.2](Vugg-Yukon-thermo.csv) has 55 rows, 39 numerical Th values. Printed Th by host gives 8 ankerite, 15 quartz and 16 barytocalcite, compared with 8, 14 and 14 in the discussion. PDF 334 row 28 puts 266 °C under quartz, above the prose range. Two empty mineral cells stay empty. The two ice columns remain separate. Do not silently move a temperature to ankerite.
* [B.1 and B.2](Vugg-Yukon-spots.csv) give 371 printed rows with 370 distinct spot labels. Rows 352 and 353 repeat the same TYK2-8 barite identifier, value and uncertainty. Match each [YGS entry citing Magnall](Vugg-Yukon-matches.csv) on final sample token, exact mineral, and the spot suffix label with its underscore removed. Keep the original survey labels including the three numbered TYK2-8 prefixes. Require both δ³⁴S and its error to differ by at most 0.05‰. This inclusive tolerance tests compatibility at one decimal place. It is separate from the reported analytical uncertainty.
* All 363 have at least one candidate. For each possible link, force that assignment and attempt a complete matching of the remaining rows by augmenting paths without reusing a printed row. Exactly 293 have a single local candidate. Six more have only one feasible assignment under the one-to-one assumption. The other 64 remain ambiguous. This tests row identity, not statistical independence. Spot suffixes must be checked against textures before they can represent a growth sequence. Compare the [later study](https://eprints.whiterose.ac.uk/id/eprint/107700/1/Magnall%20et%20al%2C%202016.pdf).

### Survey scope

The [isotope extract](Vugg-Yukon-isotopes.csv) contains 2,231 Yukon, 171 British Columbia, 120 Northwest Territories and 106 Alaska rows. Retain host, method, reference, sample, generation where supplied (571 S and six Pb), reported errors and the two locations. The government summary reports 1,251 S and 1,622 Pb analyses. The queried layer flags 1,251 S and 1,525 Pb. There are 1,247 δ³⁴S values plus four S-percent-only records (2091, 2209, 2210 and 2240). The difference of 97 for Pb is unresolved. No extra analyses were inferred. The survey reference at a deposit may be far from a sample.

Compare geometry with tabulated latitude and longitude in EPSG:3578. Three rows differ by more than two metres (Boundary 330, Cob 2383 and 2384). Only Yukon-jurisdiction records were joined to [3,223 MINFILE entries](Vugg-Yukon-deposits.csv), using exact numbers. 2,215 matched and 16 did not. A matching number permits a catalogue link. It cannot identify a particular portal or vein.

## Two surveys of one patch of ground

[Stoney Creek](https://syntaxswine.github.io/mineral-globe/#registers/yukon/overlap/19) illustrates a useful distinction. Road reference 105-D-03 at Alaska Highway km 1484.1 lies 29.76 m inside disturbance P6767 (YGD-4339) and 9.99 m inside topographic polygon 274 (YAU-351). All 4.34 ha of the second polygon are inside the first, yet they cover just 20.52% of it. The topographic record has a 2004 update date. The disturbance has 2014 imagery. Those dates alone cannot turn the difference into a ten-year extraction rate.

| Map prefix | Records | What the marker locates |
| --- | ---: | --- |
| YGD | 1,948 | Interior point of a [mapped disturbance](https://www.arcgis.com/home/item.html?id=128a5a44fb704016b48d00d7bc8582c5) including 747 gravel pits or quarries, 517 placer and 684 quartz mining areas |
| YAU | 237 | Interior point of a [legacy National Topographic Data Base polygon](https://www.arcgis.com/home/item.html?id=e2bfbeec4fd6444d9e6afad3069c1ff4) at 1:50,000 |
| YAT | 38 | [Legacy topographic point](https://www.arcgis.com/home/item.html?id=18e180272dae4d91b9f85182f026bf3b) at 1:50,000 |
| YPM | 33 | [MINFILE occurrence](https://www.arcgis.com/home/item.html?id=4df5a1520e8a497b8d64a2c744a06f33) with separate mine, producer or past-producer evidence in the isotope compilation |

[2,256 new records](Vugg-Yukon-workings.csv) bring Canada to 5,450. Neither a polygon nor a point necessarily identifies a distinct operation. “Quartz Mining” is a classification of mining activity. It does not prove recovery of quartz. The 1,476 records lacking commodity evidence stay blank. Listed commodities at deposits do not establish production of each material. Operational labels refer to the source map. The layers cross sheet boundaries. Twenty-three mapped area references lie south of 60° N. A Canada label makes no claim about their territorial jurisdiction.

* [Survey audit](Vugg-Yukon-areas.csv). Check the ID lists before and after download against all paged responses. Check grouped classes against service statistics. Parse polygons in EPSG:3578, compare native areas to the service and test interior markers again after rounding and reversing the transformation. Seven invalid geometries and 53 coarser 1:250,000 symbols or outlines stay off the globe. The marked area can include ancillary land or more than one working.
* [Production decisions](Vugg-Yukon-producers.csv). All 292 deposit rows have the producer flag, which is insufficient alone. The 357 Yukon rows with a production label give 35 unique keys. Hold Comstock 105M 008 because of Porcupine and Connaught No. 3 115N 164 because the current entry is a prospect. At Dale 105B 007 preserve five nearby references and a Dale Mountain outlier more than 57 km away. The marker is the MINFILE reference.
* [Transport points](Vugg-Yukon-roads.csv) include maintenance and stockpile leads. Use them for comparison. [450 point and outline relations](Vugg-Yukon-inside.csv) include 333 road, 108 MINFILE and nine topographic point intersections. [57 outline intersections](Vugg-Yukon-overlap.csv) use full geometry and positive area. [Display drawings](Vugg-Yukon-outlines.json) simplify only for rendering and use grid north. The separate global comparisons add 107 Tang & Werner position links and 323 Maus links, reaching 49 and 46 previously empty outlines respectively. These are overlapping screens.
* Contains information licensed under the [Open Government Licence – Yukon](https://open.yukon.ca/data/open-government-licence-yukon), Government of Yukon, and the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada), Natural Resources Canada via Government of Yukon. Original [road inventory](https://www.arcgis.com/home/item.html?id=0d84f305d1634f9598e377b1065fede1) and [isotope service](https://www.arcgis.com/home/item.html?id=522b18abaacd4df8ae1f214d3ed337ea).

## Bukuka · two bodies of water

[Chechel (2018)](https://doi.org/10.23670/IRJ.2018.77.11.019), [table on PDF 101](https://research-journal.org/media/PDF/irj_issues/11-1-77.pdf#page=101), [which slope on PDF 102](https://research-journal.org/media/PDF/irj_issues/11-1-77.pdf#page=102). The letters В and С are Cyrillic. These are present-day environmental samples relative to the ore-forming event. Nothing here establishes current water levels.

| Source | Eastern slope | Northern slope |
| --- | --- | --- |
| Journal | 1-В, pH 2.06, sulphate 300 mg/L, Fe 75,900 µg/L | 1-С, pH 5.40, sulphate 25 mg/L, Fe 350 µg/L |
| Chechel, thesis, Table 3.2 | К.1, БК-15-8, pH 2.59, sulphate 671.6 mg/L | К.2, БК-02-12, pH 6.04, sulphate 12.0 mg/L |

[333 fields](Vugg-Yukon-lakes.csv) cover nine journal samples and nine thesis samples. The former include other deposits. Keep 19 unmeasured entries separate from six nondetections. Preserve the stated Eh unit of mV even where the small decimal values need verification. Do not infer a sampling date from a code or treat the two publications as independent campaigns.

The [thesis copy](https://dissertatsia.ru/uploads/ready-work-files/674884eb22009_dis00408.pdf#page=70) was available as indexed text only. The download returned HTTP 410. Check Table 3.2 at printed pp. 70–71, discussion pp. 71–72 and the legend of Figure 3.1 at p. 66. The author attributes dilution of the northern lake to limited sulphides, precipitation and throughflow. The text distinguishes two lakes and four adits. [The TPU abstract](https://earchive.tpu.ru/bitstream/11683/64277/1/thesis_tpu-2021-02.pdf) is a bibliographic lead. Compare the actual figure with the Soviet plan before equating any labels. In particular, К.1 is not evidence identifying [Ontoev's pit 18 or Redina's Buk-4](Vugg-Chita.md). The water is unsuitable for reconstructing the original inclusion fluid.

## Reproduce the checks

[Source register](Vugg-Yukon-sources.csv) · [Extraction and tests](source/occurrences/yukon.py) · [Reader](source/occurrences/yukon.js) · [Release hashes](provenance.json)

From `source/occurrences`, save the 72 responses to their recorded relative paths under `buk88`. Verify their bytes and SHA-256 before replay. The three University of Alberta PDFs also have repository bitstream checksums. The Chechel thesis and the Juneau Table 6 indexed texts have no local scan hashes. Their transcriptions are in the script and require independent image checks. Service updates can change object IDs and pagination. Preserve old responses and use a new snapshot for a changed service.

Run `python yukon.py --sources` with Poppler pdftotext on PATH and Python with NumPy, pyogrio, pyproj, Shapely and pypdfium2. This reconstructs the registers and drawings, checks the two printed coordinate conventions, tests the depth and spot matches, and compares generated bytes with the release. With just the published files, use `python yukon.py` to check the reader and counts. For a new snapshot, `--write` regenerates the tables before the normal mine, water, yearbook and public build. See [the methods](Vugg-methods.md). No Vugg scenarios or simulator code are altered.
