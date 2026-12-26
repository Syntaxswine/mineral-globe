# Brunei · one approximate coal working, three unplaced leads

[Source files and fingerprints](Vugg-Brunei-inputs.csv) · [Solid coal measurements](Vugg-Brunei.csv) · [Verification script](source/occurrences/check_brunei.py) · [Map coverage](Vugg-country-coverage.csv)

26 December 2026 · [Brooketon on the globe](https://syntaxswine.github.io/mineral-globe/#mine/BNC-Brooketon) · [Two reserves](https://syntaxswine.github.io/mineral-globe/#registers/brunei) · [Coal analyses](https://syntaxswine.github.io/mineral-globe/#registers/brunei/coal) · [Trade table](https://syntaxswine.github.io/mineral-globe/#registers/brunei/trade) · [Additional sources](Vugg-Brunei-sources.csv)

One reference now represents the historic **Brooketon Colliery area**. The evidence places a working by the Muara roundabout. Identifying its protected land as GR 6057 remains an inference. The date of any individual opening, the entrance coordinates and the limits of extraction remain unknown. The Malaysian studies below concern separate geological systems.

## Muara and Brooketon

1. The [2014 JOGMEC coal survey, printed pp. 144–146](https://journal.jogmec.go.jp/content/300274013.pdf#page=166) describes commercial extraction from 1883 at Muara and the change of name to Brooketon. It places the working 1.6 km inland from Muara Bay. It lists five seam thicknesses of 4.8, 7.2, 0.9, 1.2 and 0.5 m and a dip of 63°. Its photographs on p. 146 show how hard it is to identify the former workings through vegetation. Figure 3.6-4 region A is a coalfield. A later visitor guide also identifies [the colliery by town and name](https://www.bruneitourism.com/wp-content/uploads/2025/03/Discover-Muara.pdf#page=1).
2. The [Malay gazette, order S 60, schedule p. 2106](https://www.jmm.gov.bn/wp-content/uploads/2026/07/Perintah-Barang-Barang-Purbakala-dan-Harta-Terpendam-Bil-S-60.pdf#page=3) lists **Tapak Lombong Arang Batu**, a coal mine site of 62.205 acres, 2.4 km west of Muara Port. The [Museums Department, 2006 list, item 12](https://www.jmm.gov.bn/monumen-monumen-dan-tapak-tapak-arkeologi/) agrees and lists 1888 under year built. The [English schedule, p. 2110](https://www.agc.gov.bn/AGC%20Images/LAWS/Gazette_PDF/2006/EN/s060.pdf#page=2) calls the same size and offset a “Charcoal Mine Site”. The English text was accessible through the indexed copy. Direct retrieval returned HTTP 404, so it has no local fingerprint. The Malay entry resolves the material. It does not name Brooketon. Keep that identity link provisional. The two distance descriptions use different origins. Neither fixes a longitude.
3. I inspected the Australian Survey Corps [Pelong Rock South West, 1945, T831 sheet 3146-III SW](https://www.awm.gov.au/collection/C2727915) at 1:25,000, accession RC11577.1680. On the [archival sheet](https://s3-ap-southeast-2.amazonaws.com/awm-media/collection/RC11577.1680/bundled/RC11577.1680.pdf), examine Brooketon, the piers and terrain to the west around eastings 4459–4463 km and northings 1454–1456 km on the printed Netherlands East Indies grid. No unambiguous mine symbol or labelled portal was identified there. The map legend distinguishes cliffs and buildings. Assigning one of those symbols to the colliery would need independent evidence.
4. The [Tourism Development Department map](https://www.bruneitourism.com/wp-content/uploads/2025/03/Discover-Muara.pdf#page=1) resolves the landmark. In the upper-right map, follow the Muara–Tutong Highway southeast to the circle. The coal wagon labelled Brooketon Colliery is immediately northeast. It is a diagram. Do not scale an offset from the icon. The introduction identifies the commodity.
5. [Norizan Murshid, Media Permata, 20 July 2009, local reprint](https://arromziwartatempatan.blogspot.com/2009/07/terowong-bekas-lombong-arang-batu-di.html) describes a tunnel by the roundabout. [Anthony Er, field visit 12 June 2011](https://tonyee.wordpress.com/2011/08/25/revisiting-bruneis-historical-brooketon-colliery-at-muara/) gives the north side, both road names, masonry and an obstructed opening of uncertain function. [Rozan Yunos, 2016](https://bruneiresources.blogspot.com/2016/02/the-muara-coalmine-in-1883.html) identifies Serai Pimping and transcribes an 1883 visitor who entered two workings. The latter is a secondary transcription. The road identification is modern.

### Testing the gazette reserve

The [17 March 2018 Legislative Council proceedings, pp. 689–690](https://www.majlis-mesyuarat.gov.bn/wp-content/uploads/2025/09/Penyata-Rasmi-MMN-Ke-14-Tahun-2018-Jilid-2.pdf#page=209) connect the Muara coal site, Museums Department and 2006 designation. The reply states 62 acres and 25.7 ha. Those convert to 25.09 ha and 63.51 acres respectively. Use the more precise 62.205 acres in S 60 for comparison. It equals 251,734.704 m² to the nearest 0.001 m².

[Survey Department GeoPortal](https://geoportal.survey.gov.bn/map) · [Area check](Vugg-Brunei-area.csv) · [Replay](source/occurrences/brooketon.py). Search **Gazette** by number. See [source queries](Vugg-Brunei-sources.csv) for the exact editions. Government maps and linework are not republished.

* Search all G11_RSO layer 133 gazette features intersecting 115.015–115.090° E and 4.980–5.060° N. The window covers Muara and its approaches. Only two of the 176 features name Jabatan Muzium-Muzium. Feature count is local to the window.
* In EPSG:5247, compare the two polygons with Pusing Keliling Muara, G2_GDBD_BR10 layer 7, object 13297. This closed road intersects Jalan Muara and Lebuh Raya Muara Tutong. Its polygon centre differs by 1.2 m from that of [OpenStreetMap way 157482417 v13](https://www.openstreetmap.org/way/157482417/history/13) (© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL). That checks the landmark alone.
* GR 6057 is 13.71 m from the road line. Its centre is northeast of the junction. The shape covers 249,948.746 m², 0.7095% less than the scheduled acreage. The alternative, GR 2066, covers 61,146.451 m² and is 1,225.19 m away. The road distances measure closest approach to the circular road line. Neither is a tunnel distance.
* Object 1983 in G1_GDBD layer 5 has the same ring as GR 6057. Its PLAN_NUM is blank. Treat these as two views of the same geometry. No number-to-name key has been found. The reserve purpose instrument, boundary history and an original tramway or shafts plan would test the identification. The port reference point is unknown and no road or straight-line distance to a modern terminal has been substituted.
* The globe shows **115.057° E, 5.036° N**, the candidate area's projected centroid transformed to WGS84 and rounded to 0.001°. It lies in the area. The farthest vertex is 549.5 m from the marker. That describes its scale, not a confidence radius. A different reserve identification would require revisiting the position. The candidate adds no second mine.

### Three incompatible readings of output

* [Kaur (1995), pp. 79–80](https://oook.info/Sarawak/BabblingBrookes.pdf#page=16) gives 582,412 tons for Brooketon in 1888–1924 after excluding coal used at the mines. Sadong accounts for a separate 876,345 tons. Adding these reproduces the two-mine total of 1,458,757 tons. Do not assign it to Brunei.
* [JOGMEC Table 1.4-2, p. 7](https://journal.jogmec.go.jp/content/300274013.pdf#page=29) describes 650,000 as production in 1888–1924, with coal used at the mine excluded from exports. [The discussion on p. 144](https://journal.jogmec.go.jp/content/300274013.pdf#page=166) describes approximately 650,000 exported for the period it associates with 1889–1924.
* The accounting basis, units and periods need reconciliation using mine and shipping returns. No tonnage was added to the annual production series. The 1924 date closes the historic reporting period here. The survey's summary also mentions later wartime surface mining. It does not fix the extent of the excavation.

### What the annual figures can settle

[Ooi Keat Gin (1995), University of Hull, Table 10 p. 136](https://hull-repository.worktribe.com/preview/4209882/content-hull_3479a.pdf#page=151) cites Wilford (1961), Memoir 10 p. 161, tracing earlier material to Roe (1949), tables 4 and 13, and Posewitz (1892), p. 486. [59 annual entries](Vugg-Brunei-trade.csv) are from the repository's indexed PDF text. The scan could not be downloaded or visually checked. Row numbers restart in the right half. The next check is the printed table and Wilford's original.

| Series | Sum of available numbers | Total in indexed table | Difference |
|---|---:|---:|---:|
| Sales, long tons | 597,176 | 597,575 | −399 |
| Exports, long tons | 315,396 | 315,396 | 0 |
| Export value, Straits dollars | 2,688,120 | 2,683,100 | +5,020 |

The text describes sales as generally excluding colliery consumption. It also describes about 650,000 tons including local consumption in the preceding discussion. The 1888–1924 sales cells sum to 581,913 long tons, 499 below Kaur's number if units are the same. That proximity warrants checking the originals. Do not infer consumption by subtraction. The table notes small contributions from Buang Tawar, Buli Hill and Kianggeh Valley. In particular, six exports marked (a) include Brooketon **and** Buang Tawar. The 1883 merged export block is ambiguous. Dashes, N.A. and incomplete figures remain distinct. Neither the two mismatches nor the origin of later exports has been resolved. No annual value has been credited to the map marker.

## Buang Tawar

[JOGMEC, p. 146, subsection (c)](https://journal.jogmec.go.jp/content/300274013.pdf#page=168) documents small-scale mining for steam launches at Buang Tawar on Berambang Island. The three reported coal beds measure 1.5, 0.6 and 0.48 m. Keep this working separate from the Kianggeh Valley outcrops in (b). Both belong to broad region B on the preceding page. An island centre or a roadside exposure cannot locate the working. Search for an original plan of Buang Tawar and a named landing or shaft tied to a survey grid.

## Chemistry check

[Figure 3.6-5, p. 148](https://journal.jogmec.go.jp/content/300274013.pdf#page=170) attributes ten analyses to an ESCAP report. The [transcription](Vugg-Brunei.csv) preserves six solid-coal fields for each printed row including every n.a. No fluid inclusion or simulator input follows from these measurements. Do not transfer Kianggeh rows to Buang Tawar using the shared B code.

* The headers give the as-received basis. Add moisture, ash, volatile matter and fixed carbon in percent. Total sulfur is separate and heating value is in kcal/kg. Five rows close exactly at the printed precision. Two contain only sulfur. Kianggeh rows 4 and 5 give 101.8% and 102.4%. Tutong row 8 gives 65.0%. The page image confirms 3.7 in the volatile column. Leave that value intact.
* Row 6 assigns Ingei River to B. The legend on [p. 145](https://journal.jogmec.go.jp/content/300274013.pdf#page=167) assigns the Ingei–Topi valleys to D. Keep the discrepancy visible until the underlying ESCAP table can be examined.
* The Brooketon passage on p. 146 gives 11.48% moisture, 1.58% ash, 40.24% volatile matter and 46.7% fixed carbon. The rounded values agree with row 1. The text also reports 0.36% sulfur and says its analytical basis is unknown. Row 1 has no sulfur value. There is no shared sample identifier to justify filling it.

### First five source files

Save the five files from the [input register](Vugg-Brunei-inputs.csv) using the listed names in `source/occurrences/gaps-bn/`. To check those five alone, run `python -c "import check_brunei as c; c.verify()"` from `source/occurrences` with pypdfium2 available. The script compares fingerprints before checking the Malay listings, selected passages, the two-mine total, all ten assay lines and the four-part sums. The HTML may change. Reinspect any changed edition before updating a fingerprint. The 1945 map, figure legend and interpretation of the two language versions still require visual or linguistic review. The source files stay outside Git.

## Malaysian quartz and its fluid inclusions

These separate studies provide geological context in Southeast Asia. Nothing links their samples to the Brunei mines. The atlas adds no new Vugg input and makes no per-inclusion salinity–gas join.

### Peninsular gold deposits

[Makoundi, Zaw & Endut (2020), Minerals 10, 111](https://doi.org/10.3390/min10020111) · [Article](https://mdpi-res.com/d_attachment/minerals/minerals-10-00111/article_deploy/minerals-10-00111-v2.pdf) · [Supplement S1](https://mdpi-res.com/d_attachment/minerals/minerals-10-00111/article_deploy/minerals-10-00111-s001.zip) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The registers restructure the source data, add cell references, compare published and workbook values, and recalculate salinity.

[Open Raman comparison](https://syntaxswine.github.io/mineral-globe/#registers/malaysia) · [225 composition comparisons](Vugg-Malaysia-Raman.csv) · [250 band entries](Vugg-Malaysia-spectra.csv) · [58 thermal rows](Vugg-Malaysia-thermal.csv) · [Growth register](Vugg-Malaysia-growth.csv).

The article describes field work at three open pits. The existing Penjom entry COM00973.00 identifies a processing facility. It does not fix a sample location. Neither that record nor the MYS0030 and MYS0031 yearbook descriptions have been used as coordinates for the fluid work.

* **Method.** Section 3 describes unopened inclusions measured at Geoscience Australia by laser Raman spectrometry with a Dilor SuperLabram at 514.5 nm. The workbook is dated 16 November 2010. Table 3, PDF p. 13, identifies Type I inclusions in mineralised quartz veins. The 25 sample codes match GASRATIO A9:A35, skipping empty rows 15 and 26. Six belong to Tersang, ten to Selinsing and nine to Penjom.
* **What was measured.** D:M hold ten channels. Preserve 54 numbers and 196 empty cells. Row 8 gives shifts in cm⁻¹. No intensity unit or calibration is inferred. N:V give nine gases in mol%. The article and sheet agree at printed precision in 224 cells. SEL-3 O18 has a floating-point residue. At PEN-1, O27 is nd (not detected per A5), while the paper prints zero CO₂. E27 contains 635 and F27 is empty. A band entry alone does not establish a detection. PEN-1 reports 100 mol% N₂ for the gas phase. It is not a quantitative water analysis.
* **Thermal rows.** Tables 1–2, PDF pp. 10–11, lack sample codes. Here nd means no data. All ten initial Tersang homogenisation values repeat in order in the next ten rows. Retain both sets. Table 1 reaches 9.21 wt% NaCl equivalent where §5 reports a maximum of 8.95. The minimum tabulated Tersang Th is 232.2 °C, compared with 210 °C in §5.
* **Penjom.** Section 5 assigns freezing tests only to Type III, but Table 2 puts nine reported salinities under Type I. The one Type III freezing depression (row 1) lacks a reported salinity. Do not move the labels. The table spans 4.30–8.68 wt% and the discussion gives 4.34–9.34. No stage selection resolves this discrepancy.
* **Calculation.** Take x as the absolute value of the negative freezing depression in °C. Apply 1.78x − 0.0442x² + 0.000557x³, from the Table 1 footnote. Compare with 22 printed salinities. Table 1 row 27 (1.224533 versus 1.23) and Table 2 row 19 (4.338998 versus 4.30) differ by more than 0.005 wt%. Temperature rounding or extra precision could matter. The additional calculation for Penjom Type III is a mathematical check only. Section 4 describes that type as CO₂-bearing, so the simple salt model may not apply. No value was filled in.
* **Growth.** Figs. 4–5, §4 and the [texture cards](https://syntaxswine.github.io/mineral-globe/#registers/malaysia/growth) separate cutting quartz veinlets, fracturing and the later crack population. Type numbers are local. Selinsing Type III is secondary in the text while Penjom Type III is primary. No Raman code is a figure or temperature identifier.

### Bau, Sarawak

[Percival, Radtke & Bagby (1990), Mining Geology 40, 1–16](https://doi.org/10.11456/shigenchishitsu1951.40.1) · [Both columns of p. 13](https://www.jstage.jst.go.jp/article/shigenchishitsu1951/40/219/40_219_1/_pdf#page=13) · [Open Bau fluids](https://syntaxswine.github.io/mineral-globe/#registers/malaysia/bau).

Eight partial orders retain the scope of the district observations. Stibnite overgrows both arsenopyrite and native arsenic. That establishes two relationships, with no order between their substrates. The group introduced with and after quartz on p. 9 does not support a strict later-than relation for every listed mineral.

Page 13 distinguishes earlier quartz in calcic skarn and Type 2 veins, later crosscutting quartz, and quartz in carbonate replacement. The first has preliminary halite-bearing Thᵥ and Thₛ ranges of 280–315 °C and 185–190 °C. The later quartz has submicron cavities. The measurable replacement inclusions give 210–240 °C homogenisation and ice melting from −1.0 to −2.6 °C. These are population ranges. Importing the nearby US analogue values as Malaysian salinities would misattribute them. The authors discuss a possible magmatic contribution without establishing its size.

### Replay the complete investigation

Use both Brunei input registers. Save the 20 referenced files by name in the ignored source folder above. Map and article bytes stay local. The country trade transcription is a separate manual input, checked arithmetically. Revisit the scan before correcting it. Live map services and HTML may change. Preserve the earlier edition when comparing a fresh download.

1. From `source/occurrences`, use Python with pyproj, Shapely, pypdfium2 and xlrd. Run `python -c "import brooketon as b; print(b.placement())"` to compare with [the marker calculation](Vugg-Brunei-area.csv).
2. Run `python malaya.py` to read the article XML, PDF tables and original XLS, rebuild the four Malaysian registers and create the browser data. Peak entries are kept exactly as read. The workbook member hash is in [the study JSON](Vugg-Malaysia-study.json).
3. Run `python check_brunei.py`, the normal mine and public builds, then `python check_workings.py --sources` and `node public-check.cjs`. Replaying calculations and checking text anchors does not replace an independent reading of maps, figures or reserve records.
