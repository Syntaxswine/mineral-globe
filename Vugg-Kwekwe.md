# The nearest label and the strongest production match disagree

[Open Indarama](https://syntaxswine.github.io/mineral-globe/#registers/nile/district/I) · [Compare Primrose](https://syntaxswine.github.io/mineral-globe/#registers/nile/district/P) · [Zimbabwe gold records](https://syntaxswine.github.io/mineral-globe/#zimgold) · [Beyond 1 km](https://syntaxswine.github.io/mineral-globe/#zimgaps) · [Coverage](https://syntaxswine.github.io/mineral-globe/#registers/nile/countries/ZW)

The Kwekwe district offers a way to test a name against more than a map. Four descriptions in [Buchholz et al. (2007), Economic Geology 102, pp. 347–378](https://doi.org/10.2113/gsecongeo.102.3.347) give gold output and grade. A separate [James Cook University catalogue](https://researchdata.jcu.edu.au/published/f6c1ed8870654368ad6769697ea1e53f) gives kilograms of gold, grade and location, without names.

At Indarama the nearest anonymous row is **0.51 m** from the printed GeoNames position. It has **461 kg at 4.7 g/t**. The study reports **5,145 kg at 9.4 g/t**. That pair appears exactly once in the archive, **1,844.46 m** away from the same name. The two points are coarse enough that the sub-metre coincidence may simply reflect a shared grid. Neither point locates the quartz sampled underground.

## Can the numbers name the rows?

| Mine and paper pages | Published gold and grade | Result across 651 records |
| --- | --- | --- |
| [Primrose](https://syntaxswine.github.io/mineral-globe/#registers/nile/district/P) · 349, 351 | 4.3 t at about 10 g/t | Z293 and Z321 round to 4.3 t, at 14.3 and 15.8 g/t. Z367 is just 0.37 m from the label but gives 1,299 kg at 5.9 g/t. |
| [Globe and Phoenix](https://syntaxswine.github.io/mineral-globe/#registers/nile/district/G) · 351, 354 | 123.9 t at 27.6 g/t | Z393 gives 123,931 kg at 27.6 g/t. MRDS 10256164 lies 804.32 m away. The similarly named GeoNames point is 1,983.40 m away. |
| [Jojo](https://syntaxswine.github.io/mineral-globe/#registers/nile/district/J) · 354 | 452 kg at 9.8 g/t | Z362 agrees exactly. The MinEx Anzac record lies 655.50 m away. |
| [Indarama](https://syntaxswine.github.io/mineral-globe/#registers/nile/district/I) · 355 | 5.145 t at 9.4 g/t | Z397 agrees exactly. Futi lies 295.43 m away. The near-coincident row for the Indarama name is Z400. |

[Comparison rules and outcomes](Vugg-Kwekwe-mines.csv) · [23 positions and offsets](Vugg-Kwekwe-anchors.csv) · [Original row values](Vugg-Kwekwe-original.csv)

Convert the row mass to the paper's units, round half up to the paper's last printed place, then compare the grade numerically. The nominal 10 g/t at Primrose is approximate. Its two mass candidates are shown so the reader can judge the difference. Unknown weights and missing grades cannot pass the corresponding test. The year and scope of output in each JCU row are unspecified. Buchholz et al. cite [D. S. Bartholomew, Gold Deposits of Zimbabwe, 1990](https://books.google.com/books?id=FW9PAQAAIAAJ). Shared upstream records are possible. Uniqueness here concerns a pair of numbers in one dataset. The three leads remain anonymous on the globe.

### Which part of a mine does a coordinate describe?

* **Indarama.** The study includes the Futi reefs within the mining system. [USGS Table 2, PDF 176, rows 26–27](https://pubs.usgs.gov/of/2005/1294/e/OF05-1294-E.pdf#page=176) groups Futi and Broomstock with Indarama. Its point is 12,257 m from Z397. MRDS 10231519 is 12,018.99 m away. The separate [USGS facility ZWE036](https://syntaxswine.github.io/mineral-globe/#mine/AFR-ZWE036) is 6,226.08 m away. The diagram retains every position. A mine plan distinguishing the main workings, reefs and surface facilities would test the competing interpretations.
* **Globe and Phoenix.** The same USGS table has a point 874.31 m from Z393. [Table references on PDF 212](https://pubs.usgs.gov/of/2005/1294/e/OF05-1294-E.pdf#page=212) cite De Kun for Globe and Phoenix and a 1978 directory for Indarama. In both cases the [later records](Vugg-Vohy-pairs.csv) repeat the coordinates to the printed precision. Count the editions as one location claim per mine. Keep [MinEx 1734](Vugg-MinEx.md) with its original positive latitude off the globe.
* **Jojo.** [AfricaBib Q00002114](https://www.africabib.org/rec.php?RID=Q00002114) identifies A. B. Mashingaidze, Chamber of Mines Journal 33(8), 1991, pp. 27–33. The title explicitly associates Jojo Section with Anzac Mines. Buchholz et al. cite an unpublished ten-page report. The two versions have not been compared. A plan keyed to the levels is still needed.
* **Primrose.** Follow GeoNames N882797 to Z367 and then compare the MRDS point for Globe and Phoenix. This tests the [earlier proximity warning](Vugg-Nile.md) using a second variable. It does not establish which earlier catalogue first published that coordinate.

The district diagrams use WGS84 inverse distance and forward azimuth from the selected JCU row. East and north offsets are distance times the sine and cosine respectively. The display uses equal scales on both axes. Labels have independent positions. Overlaps remain available in the list. No mean coordinate is used.

## Reconstructing the archive

Tom Blenkinsop (2011), *Gold deposits of the Zimbabwe craton*, James Cook University. The [record and attribution terms](https://researchdata.jcu.edu.au/published/f6c1ed8870654368ad6769697ea1e53f) specify Creative Commons attribution. See also the [distribution study](https://doi.org/10.1144/GSL.SP.1999.155.01.11). The metadata gives 1998 temporal coverage. This cannot identify an operating year for each mine.

1. Download the ZIP in the [source register](Vugg-Kwekwe-sources.csv). It includes the two files named `Zimbabwegolddeposits/Zimbawegolddeposits copy` with CSV and XLSX extensions. Row numbers are one-based in both. Preserve the different spellings. Data occupy rows 3–653. Row 654 is blank. The four maxima and minima in I655:J656 are summaries.
2. The sheet says **Long** over A–C and **Lat** over D–F. The formulas in I and J evaluate each triplet as `100 × (degrees + minutes/60 + seconds/3600)`. Thus row 3 gives 1730 and 3130. Only 17.30° S, 31.30° E fits the [archive extent](https://researchdata.jcu.edu.au/published/f6c1ed8870654368ad6769697ea1e53f). This geographical inference holds across all 651 rows. The rendering uses WGS84 as a working assumption. The datum is not specified. All except row 74 have seconds of 0 or 30 on both axes. Keep row 74's 9 seconds in F.
3. [G211](https://syntaxswine.github.io/mineral-globe/#registers/nile/gold/Z211) has a question mark. H152, H193, H247, H466, H512 and H569 are empty. Preserve all seven. The raw XML serialises 90 grade numbers with different decimal strings from the CSV. Each pair encodes exactly the same binary64 value. Formula caches agree with the CSV at its printed precision.
4. The [boundary check](Vugg-Kwekwe-boundary.csv) places Z547, Z555, Z556 and Z562 in Mozambique using Natural Earth map units. The craton and the country need not share boundaries. The four remain inspectable outside the Zimbabwe layer. The [647 displayed rows](Vugg-Kwekwe-gold.csv) occupy 634 coordinate pairs. A shared grid point can hide several workings.
5. For each mapped row, keep **all** baseline and mapped Zimbabwe name references within 1,000 m, testing the unrounded WGS84 distance. The [742 links](Vugg-Kwekwe-near.csv) include 105 links to 83 baseline records and 637 links to 517 names. There are 81 gold rows near a baseline point and 403 near a name. The union covers 434 rows. The 566 rows outside the baseline include 213 with no neighbour of either kind. This screen uses the 781,907-record core and the separate GeoNames layer. Other optional archives are outside this count.
6. Of [Zimbabwe’s 1,321 names beyond the baseline](Vugg-Nile-countries.csv), 462 have a mapped gold record within 1 km. For sensitivity, require both coordinate offsets to be at most 15 arcseconds as well. That leaves 205 names. The box tests the observed grid spacing and carries no probability or claim-boundary meaning. No commodity was copied from the gold layer to a name.

### A different kind of count in Runde

[The ZELA and IPIS report, PDF 5–7](https://ipisresearch.be/wp-content/uploads/2019/06/20190628-Zimbabwe-data-analysis-IPIS.pdf#page=5) covers seven selected wards in February 2019. Of 317 visited sites, 173 were active, including 132 gold and 37 chrome sites. The remaining four include two milling sites. The extraction-method question has 172 responses. [PDF 12](https://ipisresearch.be/wp-content/uploads/2019/06/20190628-Zimbabwe-data-analysis-IPIS.pdf#page=12) explains why active sites need not be producing. No individual positions were taken from the aggregate counts. [Page fingerprints](Vugg-Kwekwe-pages.csv).

## Which waters belonged to which event?

[The field study](https://doi.org/10.2113/gsecongeo.102.3.347) distinguishes four mines and several stages. The geological evidence belongs to the named study sites regardless of which archive position is most accurate.

* [Eight relative orders and one proposed shared event](Vugg-Kwekwe-events.csv) carry page, mine and evidence type. The Apple reef cuts East, even though the authors question Apple's assignment to stage 2. The late Benson crosscut need not describe the neighbouring Indarama reef. The [quartz and stibnite 2b association](https://syntaxswine.github.io/mineral-globe/#registers/nile/reefs/H9) has no directional edge.
* [Indarama quartz 2b](https://syntaxswine.github.io/mineral-globe/#registers/nile/gas/F5) has a laser Raman mean of **70 mol% methane and 30 mol% nitrogen** in type IV inclusions, p. 362. This is a gas composition. No water or dissolved salt inventory follows from it. The authors infer similar gas in stibnite from phase behaviour. No measured percentages were transferred. A sign issue in the reported quartz melting temperature remains open.
* [Seven selected populations](Vugg-Kwekwe-fluids.csv) include two different salinity bases in stibnite 2b. Keep >23 wt% NaCl equivalent separate from >28 wt% CaCl₂–NaCl equivalent. Neither quantifies calcium directly. Homogenisation temperature and trapping temperature are distinct.

### Bulk quartz chemistry

[Table 5, p. 360](https://doi.org/10.2113/gsecongeo.102.3.347) reports [34 quartz analyses](Vugg-Kwekwe-assays.csv). The methods on pp. 359–360 describe thermal decrepitation of quartz separates coupled to an ARL 3580B ICP instrument. A run can include multiple inclusion generations. The absolute mass of released fluid is unknown. Use the equivalent-ppm signals to compare ratios. Treat them separately from absolute fluid concentrations and from the whole-rock results in Table 1.

[The cell register](Vugg-Kwekwe-cells.csv) preserves the printed sample, data row, column, raw value, detection limit, qualifier and derived element/Na ratio. For example, [P7](https://syntaxswine.github.io/mineral-globe/#registers/nile/assays/Q7) has below-detection K and Ba. Neither ratio is calculated. GP48 appears on [three](https://syntaxswine.github.io/mineral-globe/#registers/nile/assays/Q11) consecutive rows. Keep all three. The last sample is printed I46, distinct in spelling from the IN series. Jojo stage 1 bulk signals coexist with the report that individual inclusions could not be measured in the cloudy quartz.

Two text renderings of the **same** article were compared. The [row rendering](https://www.researchgate.net/publication/235917184_Multistage_Au-As-Sb_Mineralization_and_Crustal-Scale_Fluid_Evolution_in_the_Kwekwe_District_Midlands_Greenstone_Belt_Zimbabwe_A_Combined_Geochemical_Mineralogical_Stable_Isotope_and_Fluid_Inclusion_St) supplies 340 positions, including 18 below detection. One [column rendering](https://studylib.net/doc/29006743/2007-buchholzetal-econgeol102) omits several dashes. Each mine block gives the same sequence of numbers when read by element and stripped of dashes. All 322 numbers and ten detection limits agree. The dashes rely on the row rendering. These were text checks only. Publisher page images and laboratory logs have not been inspected.

[The comparison register](Vugg-Kwekwe-crosscheck.csv) records the two links, line ranges in the text views during review and hashes of the numeric sequences. Line numbers may change with the renderer. Use the table, sample, row and element as the stable address. Make each sequence by joining the printed numerical strings in column order with one ASCII space, no trailing space or newline. Repeated codes stay in print order. Row-level anchors for the production descriptions in the column rendering were 213–214, 298–303, 515–516 and 934–937. For the Raman result see lines 2230–2234.

## Bukuka follow-up

Three Soviet catalogue snapshots were fetched again on 2 January 2027. All matched [the existing fingerprints](Vugg-Namur-sources.csv). The [1949 exploration report](https://reports.geologyscience.ru/reports_full_list.php?npage=23223) is 135167, HTML row 15. The [1955 reserve calculation](https://reports.geologyscience.ru/reports_full_list.php?npage=12186) is 309229, row 2. The [1958 ore study](https://reports.geologyscience.ru/reports_full_list.php?npage=9853) is 300465, row 18. These listings do not reveal the content of any plans. [Ontoev, Fig. 2 column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) identifies sample 3/56 at pit 18. The [2019 paper, p. 94](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5) gives no such key for Buk-4. An original field register tied to a numbered working remains the missing evidence.

## Replay

From `source/occurrences` in the repository environment, run the following checks.

```sh
python kwekwe.py
python kwekwe.py --sources --second
node check_nile.cjs
node check_nile.cjs --browser
```

The [default replay](source/occurrences/kwekwe.py) uses published tables and pyproj. It recomputes the conversions, compares the production figures, reconstructs the article tables, checks the distance ledger and rebuilds the reader data. For the original-file pass, save jcu.html, jcu.zip and ipis.pdf with matching .url sidecars under `atlas36/kwe60` and restore ne-units.zip in the working directory using [the listed hashes](Vugg-Kwekwe-sources.csv). Use openpyxl, lxml, PyMuPDF, NumPy, Shapely and pyogrio. The baseline comes from the published mine parts, checked against the release hash.

The source pass compares CSV and workbook inputs and all 1,306 formulas. The second pass reads the XML directly and checks distances from the cached formula results against 7,200 comparators per displayed row, using a wider regional window and no local degree prefilter. It returns the same 742 links. The article checks replay the two numeric transcriptions in code. Fresh reading of the source is a separate review. [Browser checks](source/occurrences/check_nile.cjs) cover the routes, ratios, holds, filter counts and links on phone and desktop layouts.
