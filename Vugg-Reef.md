# Udu, Letšeng and the gases inside olivine

[Udu pit plan](https://syntaxswine.github.io/mineral-globe/#reef/udu) · [Diamond observations](https://syntaxswine.github.io/mineral-globe/#reef/diamond) · [Gases](https://syntaxswine.github.io/mineral-globe/#reef/gases/8) · [Calculations](https://syntaxswine.github.io/mineral-globe/#reef/audit) · [Yearbook matches](https://syntaxswine.github.io/mineral-globe/#reef/links)

## Fiji · where was the pit?

The [1968–69 open pit](https://syntaxswine.github.io/mineral-globe/#mine/FJP-1) at Udu has a new approximate reference point at 16.167113° S, 179.961729° E. Follow the [plan in Figure 4](https://announcements.asx.com.au/asxpdf/20130902/pdf/42j38trzhbcqp9.pdf#page=5) back to the 2 September 2013 Conto Resources report. The pin represents the excavation. It leaves the larger district, catalogued specimens and mineralized lenses at their own positions.

1. Render page 5 at 2,240 pixels on the long side. [The locator script](source/occurrences/reef_sites.py) gives the crop command and manual symbol readings. Coordinates start at the top left of the crop. Inspect [all 31 drill collars](Vugg-Reef-collars.csv), including seven where I did not use an isolated symbol. The line field counts lines on the respective PDF page in Poppler layout text.
2. Fit one translation, rotation and scale by least squares from 17 Table 1–2 symbols. The y axis of the raster points down. The target is WGS84 UTM zone 60 south (EPSG 32760, see p. 13). The 151 px bar gives about 100 m at 0.66259 m/px. The fitted residuals reach 1.215 m. Omitting each control in turn moves the centre by at most 0.234 m. Both measure stability within the plan. Real ground error can be larger.
3. Tables 3–4 print a six-digit value under northing and a seven-digit value under easting. Swapping those axes gives a plausible grid. Keep both original columns and use seven read symbols solely as checks. The largest offset is 15.707 m at UDH056.
4. Transform [31 vertices plus closure](Vugg-Reef-vertices.csv). The [plan area and centre](Vugg-Reef-pit.csv) come from the traced line, about 27,509 m² in UTM. Six decimals allow reproduction of this calculation. They imply no survey precision.
5. Cross-check the trace against [Tang and Werner, 2023, v2](https://doi.org/10.5281/zenodo.7894216), CC BY 4.0. In their equal-area grid (EPSG 6933), the trace covers 27,463 m². It intersects 26,778 m² of the 101,922 m² polygon TW-49653. **97.5% of the trace fits inside the satellite polygon, but only 26.3% of the satellite polygon falls inside the trace.** The pit centre is inside. We cannot assign the rest of this area to the excavation. The [full geometry check](source/occurrences/check_reef.py) uses original feature 49653, zero-based FID 49652. The country screen now has three of eleven Fiji polygons containing inventory positions.
6. The [type catalogue](Vugg-Cabinet-specimens.csv) records two holdings of nukundamite at rows 6120–21. The locality at the dump is rounded to whole minutes, 16°10′ S, 179°58′ E. That point falls outside TW-49653 and about 440 m beyond the traced pit. Rounding alone could span this difference. A dump can also be physically separate. The catalogue point played no part in fitting the drawing.

**Commodity evidence.** [The March prospectus, p. 137](https://announcements.asx.com.au/asxpdf/20130315/pdf/42dpwcvpzjd73g.pdf#page=137) and the September paragraph above Figure 4 describe the same campaign. Banno reported 32,435 tonnes of ore at 5.9% Cu and 6.7% Zn. The 5,524 tonnes of concentrate assayed 18.3% Cu, 1.65 g/t Au and 192 g/t Ag. Zinc in concentrate is unreported. The [production table](Vugg-Reef-production.csv) lists both accounts. Nominal Cu is tonnes times grade divided by 100. Avoid adding inputs to outputs or inferring gold and silver grades in the ore.

**Growth.** [Rice et al., 1979, p. 194](https://www.rruff.net/doclib/MinMag/Volume_43/43-326-193.pdf#page=2), under the heading about the Undu mine, describe sphalerite with nukundamite in black ore and a separate cavity fill in brecciated pyrite ore. The authors describe alteration of chalcopyrite to nukundamite in yellow ore and occasional alteration of nukundamite to chalcopyrite. Retaining each texture prevents a spurious cycle in a single specimen. The paragraph was readable as indexed text only. Check the original page and images before extending these interpretations. [DOI](https://doi.org/10.1180/minmag.1979.043.326.01) · [Eight observations across the studies, including undirected associations and author interpretations](Vugg-Reef-growth.csv).

## Four facility links and four open comparisons

The [crosswalk](Vugg-Reef-links.csv) retains both operation names, places, operators, statuses and source links. Compare [USGS Africa](https://doi.org/10.5066/P97EQWXP), [Indo-Pacific](https://doi.org/10.5066/P13YRCDU) and the [2024 Yearbook](https://doi.org/10.5066/P1KEQASH). These links reuse existing positions. The yearbook alone supplies no coordinates.

| 2024 ID | Existing point | Basis |
| --- | --- | --- |
| FJI0007 | IPP-FJI006 | Saru Quarry, Lautoka, Flame Tree. Yearbook specifies crushed stone. |
| LSO0007 | AFR-LSO006 | Letšeng, Mokhotlong, diamonds. Legal form abbreviated. |
| LSO0008 | AFR-LSO007 | Liqhobong, Butha-Buthe, diamonds. Operator abbreviations and changed status retained. |
| LSO0010 | AFR-LSO005 | Kao, Butha-Buthe, Storm Mountain Diamonds. [Knorringite type locality](https://www.handbookofmineralogy.org/pdfs/knorringite.pdf) provides a separate geological lead at the pipe. |

Fiji now has two of five yearbook IDs placed, Lesotho four of sixteen. Waimanu needs a province check. The Lautoka iron-ore listing needs a property reference. Vatukoula needs the operator history. At Lekokaoneng a facility and quarry might occupy different ground. No village or processing coordinate substitutes for a missing working. [All country gaps](Vugg-Yearbook-gaps.csv) carry the yearbook file hash.

## Lesotho · what can be tied to one diamond?

The [mine report, §4.1, PDF p. 55](https://minedocs.com/26/Letseng-TR-12312023.pdf#page=55) gives 29°0′10″ S, 28°51′48″ E. [WGS84 distances](Vugg-Reef-distances.csv) to the African survey point, the type locality and MRDS 10080050 are 235 m, 308 m and 3.66 km. We keep those positions distinct. A mine reference cannot pick a pipe.

[Smith et al., 2021, pp. 302–303 and Figs. 1–2](https://tesidottorato.depositolegale.it/bitstream/20.500.14242/177822/4/tesi_Leonardo_Pasqualetto.pdf#page=142), reproduced in Pasqualetto’s thesis, tie two museum pieces to diamond 889. The article gives Padova MM 20501. The [Handbook](https://www.handbookofmineralogy.org/pdfs/Crowningshieldite.pdf) prints MMP 20501. Carlsbad 41800 agrees. Check both accessions against CTMS rows 1898–99.

* Raman detected methane around enclosed metallic inclusions in 889. No gas abundance is inferred.
* The larger fractured inclusion provides the solid crowningshieldite identification. The methane observation cannot be transferred to it.
* Diamond 893 has an exterior fracture and no detectable methane jacket. The precise nickel sulphide species remains uncertain.

**A lead for the olivine sample.** [Stamm et al., 2018, abstract](https://doi.org/10.1007/s00410-018-1502-1) place a relatively fresh intrusive kimberlite body beside the Letšeng pipes. Their [Fig. 2 caption](https://www.researchgate.net/figure/Intrusive-kimberlite-blow-sample-KB14-01-a-Macroscopic-texture-with-subangular-to_fig2_327188378) gives the same KB14-01 identifier that appears in the gas study. Panel c describes olivine cores with later rims. Panel b describes slight rim alteration of olivine and a reaction corona at orthopyroxene. These observations do not order the fluids in the crushed aliquot. The indexed caption and publisher abstract were readable online, with no local plate copy. The shared identifier and locality support a connection. Seek a split log, field number or chain of custody before transferring the older position or texture to the 2025 analysis. The coordinates in S1 remain unchanged.

[Individual observations](Vugg-Reef-diamond.csv) · [Article DOI](https://doi.org/10.2138/am-2020-7567)

## Olivine · follow one reading to its workbook

The [2025 article by Giuliani and colleagues](https://doi.org/10.1038/s41467-025-58625-5), [Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11972409.1/41467_2025_58625_MOESM4_ESM.xlsx) and [Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11972409.1/41467_2025_58625_MOESM5_ESM.xlsx) are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The atlas reshapes the tables, links rows and adds geographic and arithmetic checks. [Article XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11972409/fullTextXML) identifies the supplementary files.

The [methods, p. 9](https://www.research-collection.ethz.ch/server/api/core/bitstreams/eef0eb5b-f468-4954-8314-412d8a01bec8/content#page=9) describe vacuum crushing of olivine. Woods Hole used a magnetic crusher, MAP 215-50 for He and Ne and a quadrupole mass spectrometer for Ar. SUERC measured He after hydraulic crushing. The grains release pooled gases. A per-gram reading refers to the olivine aliquot. Neither a single fluid inclusion concentration nor the starting chemistry of a mineral broth can be recovered from it alone. The crosscutting trails in Fig. 1 establish a relative sequence at the study scale.

* [Samples](Vugg-Reef-samples.csv) follow Sheet1 rows 5–25 of S1. Nineteen have numeric coordinates and 18 matched the world outlines. S1 puts Monastery under Lesotho while its coordinates and the article support South Africa. Boa and Leslie share coordinates. Keep both labels. Two Sarfartoq rows lack coordinates.
* [Step ledger](Vugg-Reef-steps.csv) follows 35 lab runs in S2. The first populated sample row after a break starts a run. Preserve repeated step labels. Rows 7–143 include 56 Woods Hole and eight SUERC crush steps plus 26 totals. SUERC C83 differs from the sample ID in A83. A blank groundmass flag stays unknown.
* [1,104 numeric cells](Vugg-Reef-cells.csv) preserve addresses, headers, units, 1σ labels, cached numbers and 288 formulas as inert text. This count includes weights, uncertainties and derived results. Use the S1 age as an age reported for the rock, without assigning it to an individual inclusion.
* [Letšeng KB14-01](https://syntaxswine.github.io/mineral-globe/#reef/gases/8) has S1 D8:E8 at 28.2881° E, 28.8421° S, **58.851 km** from the mine reference. The ²⁰Ne/²²Ne ratio at Q27 is 10.2250 ± 0.0637 (R27, 1σ). Page 11 warns about extrapolation from one measurement. The sample remains unassigned to the mine and separate from the diamonds.
* [Siberia, UV-1](https://syntaxswine.github.io/mineral-globe/#reef/gases/19) is Udachnaya in S1. The article discusses Udachnaya-East. Compare S2 blocks starting at 97, 102, 106 and 110, including the D, F and L suffixes. L97 and M97 report ³He/⁴He of 5.1553 ± 0.1859 R/Ra, Q97 and R97 give ²⁰Ne/²²Ne of 10.4594 ± 0.0708. These are measurements on a crushed fraction. They do not identify a bench.

### Three reproducible checks

1. [Run totals](Vugg-Reef-totals.csv). Replaying the printed formulas reproduces all 288 cached results. Independently summing the steps in each run for columns I, J, P and W agrees in 103 of 104 cases. For [BV1](https://syntaxswine.github.io/mineral-globe/#reef/gases/14), P65 sums P57 through P64, including the earlier P58–60 and their subtotal P61. The published 5.5570 × 10⁻¹⁰ cc STP/g of ²⁰Ne includes twice the previous subtotal. P63 + P64 gives 3.5788 × 10⁻¹⁰. The latter is a diagnostic, pending confirmation of the intended grouping.
2. [Mass normalization](Vugg-Reef-normalization.csv). Compare amount divided by mass times the reported per-gram value, with the product in the denominator. O/(G × P) for Ne and V/(G × W) for Ar give one in all 56 steps. H/(G × I) for He gives one in just one step. The methods mention splitting gas when needed. The workbook cannot tell us whether a split factor explains each offset. Retain both fields and seek the lab reduction sheet.
3. The neon threshold in Q2 is 6 × 10⁻¹² cc and the footer A146 says 10⁻¹⁰ cc. Q and S isotope ratios appear for precisely the 43 steps above the lower threshold in O. Only four exceed the higher threshold. Page 11 uses the lower value in discussing Letšeng.

## Bukuka remains open

The [Russian library catalogue](https://cat.gpntb.ru/?id=EC%2FShowFull&irbDb=KATBW&mfn=1485700) indexes volume 2 by О. Д. Левицкий, *Вольфрамовые месторождения Восточного Забайкалья* (1939, 271 pp.). The indexed listing does not expose the drawing or text at p. 151. See the [working-number comparison](Vugg-Arctic.md#where-is-buk-4) and [museum evidence](Vugg-Nemunas.md). Even a better survey plan needs a second link, a field or lab register connecting Buk-4 to a working. The 1964 pit 18 specimen is 3/56. The shared bismuthinite association is insufficient to place the sample reported in 2019.

## Reproduction

The [source register](Vugg-Reef-sources.csv) gives links, retrieval stamps, file sizes and SHA-256 for twelve inputs. One indexed-text reading has no stored binary. From `source/occurrences`, use the names in the register under `portal75/`, with the corresponding URL and archived retrieval time in `.url` and `.time` sidecars appended to the full filenames. The study uses the existing atlas source cache, country boundaries, CTMS and USGS tables, Poppler, openpyxl, pyproj, NumPy and Shapely.

Run the mine build, refresh `yearbook_gaps.py --write` and `cabinet.py`, then run [reef.py](source/occurrences/reef.py) before the public build. [check_reef.py](source/occurrences/check_reef.py) compares the embedded tables to [JSON](Vugg-Reef.json), CSV, published hashes and formula arithmetic. Its `--sources` mode reopens the workbooks and original survey geometry. Manual readings of maps and prose still require a human check.

## Community quarry outlines

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Download register with SHA-256](Vugg-OSM-extracts.csv) · [Derived data](Vugg-OSM-quarries.geojson) · [Holds](Vugg-OSM-review.csv)

These 26 additional Geofabrik downloads yielded 1,895 dated objects and a net increase of 1,769 visible outlines. The national extract boundary can overlap another file. Only one current version per object is shown. A quarry tag can cover several workings or the same ground as an inventory record. These polygons add no mine IDs. The Marshall Islands file yielded zero qualifying polygons. That result describes this selection only.

The [newer count](Vugg-Pripyat.md#european-community-outlines) adds 11 extracts. At `eb998cc`, across 64 files, the atlas showed 9,504 outlines in 58 map units, including [19 in Fiji](https://syntaxswine.github.io/mineral-globe/#quarries/FJ), [379 in Lesotho](https://syntaxswine.github.io/mineral-globe/#quarries/LS) and [34 in Luxembourg](https://syntaxswine.github.io/mineral-globe/#quarries/LU). Of the 201 held objects, 151 fall in an unlisted unit, four in a different unit, 44 have no interior match and two have invalid geometry. The links below point to the Geofabrik checksums compared with each added download.

| Extract | Raw objects | Publisher MD5 |
| --- | ---: | --- |
| [BS](https://download.geofabrik.de/central-america/bahamas/bahamas-260101.osm.pbf.md5) | 14 | `f42f9326e5801592e3b231c79a9c207b` |
| [BZ](https://download.geofabrik.de/central-america/belize/belize-260101.osm.pbf.md5) | 223 | `25b5e64f4e7efe0f7b98d54ab6a746a8` |
| [CG](https://download.geofabrik.de/africa/congo-brazzaville/congo-brazzaville-260101.osm.pbf.md5) | 64 | `3d992def8c9d91255d54f390f3ca282a` |
| [CV](https://download.geofabrik.de/africa/cape-verde/cape-verde-260101.osm.pbf.md5) | 64 | `97054b533efaf05b4ea78fc4904ecf37` |
| [CY](https://download.geofabrik.de/europe/cyprus/cyprus-260101.osm.pbf.md5) | 94 | `a94b443d65d906dfda90cdec761b9069` |
| [DJ](https://download.geofabrik.de/africa/djibouti/djibouti-260101.osm.pbf.md5) | 13 | `d3d47bb62226cfc76e3de6c6d842fdaa` |
| [ER](https://download.geofabrik.de/africa/eritrea/eritrea-260101.osm.pbf.md5) | 15 | `2bdd0e86f2d350198e06c4ddb67088b6` |
| [FJ](https://download.geofabrik.de/australia-oceania/fiji/fiji-260101.osm.pbf.md5) | 19 | `3f008a97983b0be18416a89e01e92ece` |
| [FM](https://download.geofabrik.de/australia-oceania/micronesia/micronesia-260101.osm.pbf.md5) | 1 | `b45eca6274feca59d5bc6be75beeceba` |
| [GA](https://download.geofabrik.de/africa/gabon/gabon-260101.osm.pbf.md5) | 80 | `9ff958b3f4c4a895c10523d018803779` |
| [KI](https://download.geofabrik.de/australia-oceania/kiribati/kiribati-260101.osm.pbf.md5) | 1 | `863fb8c25f265ff0924edab06a52199b` |
| [LB](https://download.geofabrik.de/asia/lebanon/lebanon-260101.osm.pbf.md5) | 264 | `df6d6b4fd9089121caf06e2447ef5f50` |
| [LS](https://download.geofabrik.de/africa/lesotho/lesotho-260101.osm.pbf.md5) | 386 | `11b8f5f455748e04a341c49752f29784` |
| [LU](https://download.geofabrik.de/europe/luxembourg/luxembourg-260101.osm.pbf.md5) | 40 | `7ebe55f9364e0b87d349c80c9838159b` |
| [MH](https://download.geofabrik.de/australia-oceania/marshall-islands/marshall-islands-260101.osm.pbf.md5) | 0 | `c6014dd43e3c950a7a1dc0e450bb1c60` |
| [MT](https://download.geofabrik.de/europe/malta/malta-260101.osm.pbf.md5) | 70 | `eddc878f92bcdd2e8688da7ca1b8d1a8` |
| [MU](https://download.geofabrik.de/africa/mauritius/mauritius-260101.osm.pbf.md5) | 13 | `1ced34b7400dd89ff753640a6abc4fc7` |
| [NR](https://download.geofabrik.de/australia-oceania/nauru/nauru-260101.osm.pbf.md5) | 6 | `08a1b5a18e4f970296b9beb1617cddaa` |
| [PF](https://download.geofabrik.de/australia-oceania/polynesie-francaise/polynesie-francaise-260101.osm.pbf.md5) | 5 | `a6b8a146c0088163b13ba9912bbf96af` |
| [SB](https://download.geofabrik.de/australia-oceania/solomon-islands/solomon-islands-260101.osm.pbf.md5) | 3 | `d0fa9215dad94959f7b4cd8396df75ad` |
| [SC](https://download.geofabrik.de/africa/seychelles/seychelles-260101.osm.pbf.md5) | 2 | `ee7ab168451322b681a4b07ff01b9981` |
| [SL](https://download.geofabrik.de/africa/sierra-leone/sierra-leone-260101.osm.pbf.md5) | 400 | `d510a2e47aa44bddafb4c480df875c95` |
| [SZ](https://download.geofabrik.de/africa/swaziland/swaziland-260101.osm.pbf.md5) | 13 | `a97c67110601d15c1ef2075766058950` |
| [TG](https://download.geofabrik.de/africa/togo/togo-260101.osm.pbf.md5) | 66 | `f520876a0215b2f231d81c599262750d` |
| [TL](https://download.geofabrik.de/asia/east-timor/east-timor-260101.osm.pbf.md5) | 21 | `a59ee083d0a3e9d764861162ae94f3d0` |
| [VU](https://download.geofabrik.de/australia-oceania/vanuatu/vanuatu-260101.osm.pbf.md5) | 18 | `e2b943df32e0a34d6994d5cc51debef8` |
