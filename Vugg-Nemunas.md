# Lithuania · which part of the quarry did the survey map?

[Open Menčiai](https://syntaxswine.github.io/mineral-globe/#registers/nemunas/areas/L624849). The limestone quarry label falls inside a 19.24 ha polygon. [Naujasis kalcitas](https://naujasiskalcitas.lt/service/karjeras/) identifies its working there. The [Akmenė district history](https://akez.lt/menciu-klinciu-karjeras/) puts extraction as early as 1932. It lists 200 ha worked, 179 ha reclaimed, partial flooding and 137 ha on lease in 2000. These figures have different dates and meanings. Subtracting them cannot give a current lake area.

The [ten historical entries](Vugg-Nemunas-history.csv) include 1 million tonnes extracted in 1973 and 93 thousand tonnes in 1999. These are two observations at the precision reported. The [Yearbook](Vugg-Nemunas-yearbook.csv) link identifies the historical quarry. It cannot recover the pit boundary in any particular production year.

## A national search

The [coverage ledger](Vugg-country-coverage.csv) goes from three Lithuanian records to 1,979, including the three existing EUR references. The public globe at [ce341f0](https://github.com/Syntaxswine/mineral-globe/commit/ce341f0) contained **549,071 records**, 367,918 outside the US. A polygon can be one piece of a working. Several sources can describe the same site.

| Survey result | Areas | With contained names | Mapped |
|---|---:|---:|---:|
| Quarry | 1,227 | 81 | 1,227 |
| Peatland with a worked point in the earlier survey | 187 | 37 | 187 |
| Peatland with an abandoned point | 562 | 60 | 562 |
| Peatland with no pit code | 17 | 0 | 0 |
| Peatland with no return | 21 | 1 | 0 |

**Source and changes.** [GRPK open data](https://www.geoportal.lt/geoportal/atviri-duomenys) © Lietuvos Respublikos aplinkos ministerija, distributed by VšĮ Statybos sektoriaus vystymo agentūra, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected classes, reconstructed municipal areas, joined labels, translated materials, computed areas and point references, and drew simplified outlines. The [class legend](https://www.geoportal.lt/arcgis/rest/services/NZT/GRPK/MapServer/24) distinguishes ek0 (quarry) and ed0 (peatland). A separate [INSPIRE download](https://www.geoportal.lt/metadata-catalog/catalog/search/resource/details.page?uuid=%7B1A970078-9EB2-4580-A037-8C232A27FC9D%7D) uses 10 km IDs and restricts reuse. It contributes no locations.

1. Read PLOTAI_1 in the [SHP distribution](https://www.geoportal.lt/download/opendata/GRPK/GRPK_Open_SHP.zip). The DBF header dates this copy to 3 July 2026. The download is a rolling URL. Check the [archive receipts](Vugg-Nemunas-sources.csv) before substituting a newer edition. Each L number refers to a one-based row in this copy. TOP_ID is the identifier to look up in a future edition.
2. Read the native Lithuanian grid (LKS-94, EPSG:3346). Check the index offset and record length against SHX. Build areas from closed rings including holes. All 2,014 geometries are valid individual polygons. The largest difference from the DBF area is under 0.71 m². [The area register](Vugg-Nemunas-areas.csv) retains both. Its x and y are millimetre-rounded interior points. Transform to WGS84 and back after rounding to seven decimals and require strict containment.
3. Polygonize the as1, as2 and as3 linework in RIBOS. Require a single uas3 label from VIETOV_T for every retained district. Of 61 faces, one is unlabelled. The 60 labelled faces contain every reference. Mapped areas extend across 55 municipalities. Nine points fall across a boundary on the generalized globe layer, six in Latvia and three in Belarus. Their [world assignments](Vugg-point-review.csv) and distances inside their Lithuanian municipalities are both preserved.
4. Read 247 unk0 map labels containing karjer or durp from VIETOV_T. The [label audit](Vugg-Nemunas-labels.csv) links 92 quarry and 120 peatland labels by strict containment and matching class. Some repeat in the same polygon. The 35 outside stay separate. Gold dots in the [drawings](Vugg-Nemunas-outlines.csv) are map text positions. The white dot is the test location. All coordinates in that drawing file are tenths of a view unit on a 360 × 205 frame, north up, with even–odd fills. Use native shapes for distances.
5. Only four quarry labels explicitly specify material. Menčiai and Karpėnai name limestone, Klovainiai dolomite rock and Mikališkiai gravel. The remaining 1,223 lack a material in this extraction. A generated district and record number are search aids.


## Which peatlands were worked?

The [Gamtos paveldo fondas survey](https://www.geoportal.lt/mapproxy/LGF_pelkes_ir_durpynai/MapServer/0) dates to 2017–18. The [specification, p. 4](https://www.geoportal.lt/download/Specifikacijos/Lietuvos_pelkiu_ir_durpynu_DB_atnaujinimas_2017-2018_GPF.pdf#page=4) separates observed pit status (KARJERAS) from possible extraction (KASYBOS_PL). The latter uses permit and mapping information. Nationally the service returns 1,022 kn and 11,102 ku features. A further 1,714 carry a plus without a pit code. These are survey fragments. Several may belong to one operation.

| At the GRPK interior point | Potential + | Potential − | Decision |
|---|---:|---:|---|
| kn · in use at survey | 176 | 11 | Map with historical status |
| ku · abandoned at survey | 110 | 452 | Map with historical status |
| No pit code | 8 | 9 | Hold |
| No feature returned | | | Hold all 21 |

A permit-only rule would miss eleven worked points and suggest extraction at eight unconfirmed ones. The **749 positive points reference 688 different earlier features**. Colouring an entire GRPK polygon with that status would overstate what we tested. The drawing shows the modern outline and the single tested point. No present-day operating status follows.

To reproduce the spatial join, take the 787 ed0 rows in file order. Number them from zero in a grid 28 columns wide. Each of 29 row and 28 column queries returns intersecting IDs and attributes. Match each ID across those requests. An ID confined to one row or one column has unambiguous locations. Multiple rows and columns can create false intersections. Repeat those cases, multiple hits and controls as 186 individual point requests. The area table's test field gives each exact request stem. Append .json to find the URL and response hash in the source register. Check all kn and ku attributes against the separate ID enumeration in batches of up to 750. A negative point cannot rule out workings elsewhere in the polygon.

## Names that travel

[Šepeta](https://syntaxswine.github.io/mineral-globe/#registers/nemunas/yearbook/LTU0009) names two polygons with different histories and two more labels outside. A shared name is inadequate for selecting either working. Of ten [Yearbook comparisons](Vugg-Nemunas-yearbook.csv), only Pabalvės, [Sulinkių](https://sulinkiai.lt/apie-mus/) and Menčiai qualify as historical site references. Seven remain unplaced. The [operator directory](https://www.durpeta.lt/apie-mus/administracija-ir-padaliniai/) puts Kalniškiai in Kretinga and Tyrelis in Šiauliai. The Yearbook gives Akmenė and Kretinga respectively. Both Lebelių labels fall in Akmenė while its listing says Molėtai. Keep the original rows until an operation-specific map or lease settles each discrepancy.

[Issued RPP certificates](https://www.responsiblyproducedpeat.org/en/issued-rpp-certificates) supply another search route. The [country audit](Vugg-Nemunas-peat.csv) groups 164 area entries across seven countries, preserving their IDs and source-cell hashes. Volume entry 24/T/001 stays out. Read 18/043 and 20/055 as 116.35 and 177.43 ha and 21/067 as 2,290.42 ha. Entries total 36,445.31 ha, 0.19 above the footer. The seven after-use flags cover listings totalling 593.03 ha. The footer gives 322.03 ha. The difference equals the area listed for 16/010 (271 ha). That coincidence does not establish the cause or how much land actually entered after-use. No certificate gets a pin from a company's address.

## Two Baltic fluid records

[Kaminskaitė-Baranauskienė et al. (2025)](https://doi.org/10.1016/j.geoen.2025.213704) studied Lithuanian Silurian carbonates. The authors interpret the calcite inclusions as primary. Their [methods, §2.5](https://epublications.vu.lt/object/elaba%3A225943018/225943018.pdf#page=6) describe Leica DM4P and LINKAM THMS600 microthermometry and conversion of ice melting to NaCl equivalents. The [three populations](Vugg-Nemunas-inclusions.csv) preserve the ranges in §5.1. Sample counts, inclusion frequencies and temperature peaks answer different questions.

| Calcite fabric | Samples | wt% NaCl equivalent | Histogram count | Peak °C |
|---|---:|---|---:|---|
| Between or within grains | 2 | 0.35–23.18 | 38 | 70–75 |
| [Vug spar](https://syntaxswine.github.io/mineral-globe/#registers/nemunas/inclusions/B) | 6 | 0.71–23.18 | 139 | 90–100 and 120–140 |
| Vein | 6 | 0.35–21.47 | 111 | 120–130 |

The text gives 5–20% vapour/liquid overall and less than 5% for the first group. [Figure 4](https://epublications.vu.lt/object/elaba%3A225943018/225943018.pdf#page=3) shows bins beyond the stated 70–140 °C range. The [35 measured bars](Vugg-Nemunas-bars.csv) sum to 288. Eighteen fall in bins on the low side and 32 on the high side. Endpoints touching the limits prevent a precise count of individual exceptions. The register includes the embedded JPEG hash, pixel scale, baseline, top and unrounded height. Scan each bar at its midpoint and five pixels either side. These are reconstructed frequencies. The raw temperature and salinity pairs remain unknown.

The [13 growth observations](Vugg-Nemunas-growth.csv) distinguish textures and inferred sequences. In §6.4 and Fig. 9b, scalenohedral spar precedes rhombohedral spar. Two temperature peaks alone cannot assign a fluid to either generation. G6 records association and G13 an isotope trend. Neither establishes order.

Keep [six formation waters](Vugg-Nemunas-water.csv) separate. [Table 5 on p. 9](https://epublications.vu.lt/object/elaba%3A225943018/225943018.pdf#page=9) provides 67 filled cells. Preserve blanks and the printed J column. §6.5 gives g/L for solids, chloride, sulfate, calcium and magnesium. Leave other concentration units open. Sulfate spans 0.121–1.292 in the table versus 0.19–2.68 in the text. These waters cannot complete a calcite inclusion analysis.

[Jarmołowicz-Szulc and Leśniak](https://doi.org/10.7306/2025.40), p. 390, Table 1, report [nine Polish offshore Cambrian samples](Vugg-Nemunas-baltic.csv). Retain parallel aqueous and CO₂ entries, 29 and 139.8 for F10, and AQFI under Te for F11 and F12. F12 gives 166.8 °C versus 166.3 in the abstract. F9 includes 74.5 °C. The conditional conversion uses [IODP Expedition 376, equation 2](https://publications.iodp.org/proceedings/376/102/376_102.html), with d the positive ice depression in °C and wt% NaCl equivalent = 1.78d − 0.0442d² + 0.000557d³. It assumes a binary solution. It cannot identify dissolved species or pair a gas phase with a given aqueous reading. Neither study supplies coordinates for individual analyses here. No simulator inputs change.

## Bukuka · three records, one missing link

The [museum comparison](Vugg-Nemunas-museum.csv) follows three independent trails.

* [Fersman accession 56077](https://fmm.ru/images/6/60/Kasatkin_1_2020-2_rus.pdf#page=3) records receipt from K. A. Nenadkevich in 1953. Collection date and working are unknown. Figures 3–5 and pp. 56–57 show bismuthinite partly replaced by intergrown cannonite and leguernite. Their relative order is open. Preserve calculated water of 3.10 wt% for cannonite and the low 90.39 wt% total for leguernite. These are solid analyses.
* [Ontoev, p. 137, Fig. 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) places bismuthinite 3/56 at pit 18. Page 135 also describes occurrences elsewhere at Bukuka.
* [Redina et al., pp. 94–96](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5) place Buk-4 in quartz association IV with bismuthinite, pyrite and wolframite. The authors relate primary and pseudosecondary inclusions to bismuth mineralization. The primary 340–350 °C row belongs to quartz.

[Compare the three in the globe](https://syntaxswine.github.io/mineral-globe/#registers/nemunas/museum/M8). A field register, sampling map or catalogue tying Buk-4 to the numbered working would settle the location. Mineral overlap alone leaves it unresolved.

## Verification

[Extraction](source/occurrences/nemunas.py) and [checks](source/occurrences/check_nemunas.py) accompany the tables. The [288 source receipts](Vugg-Nemunas-sources.csv) specify original URLs, byte lengths, SHA-256 and local paths. For the GRPK ZIP, zmeta.bin is the final 65,558 bytes. Use the directory to locate the nine named members, extract them and verify both CRC32 and SHA-256. PDF page numbers start at one in the file. Printed page numbers are in the locators. With the matching source cache in place, run `python check_workings.py --sources` under `source/occurrences`. The public build uses the released tables. Rolling services can change. Preserve old hashes and compare revisions separately.
