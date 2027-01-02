# What does a point stand for?

[Two South Georgia extraction areas](https://syntaxswine.github.io/mineral-globe/#covequarries) · [Compare Los Pelambres positions](https://syntaxswine.github.io/mineral-globe/#registers/nile/pelambres/C2) · [Step through quartz growth](https://syntaxswine.github.io/mineral-globe/#registers/nile/fia/F1) · [Find the Japanese survey](https://syntaxswine.github.io/mineral-globe/#registers/nile/archive/H4)

## South Georgia · King Edward Cove

Before work on the wharf, J. Cordon's team examined eight possible sources of aggregate under permit 2018/049. Their [November 2018 site report](https://gov.gs/wp-content/uploads/2022/10/KEP-Wharf-EIA-Appendices.pdf#page=207) documents 16 trial pits across six areas. The [July 2019 assessment](https://gov.gs/wp-content/uploads/2022/10/KEP-Wharf-Redevelopment-EIA-July-2019-reduced.pdf#page=58) subsequently restricted the options to the track between King Edward Point and Grytviken. This changed the standing of a previously rejected site.

| Site | November investigation | July plan | Globe |
| --- | --- | --- | --- |
| Q1 | Previous removal on the western edge of an alluvial fan. Three new tests. | Preferred | Representative photographed location |
| Q2 | Old scree working near bedrock. Excluded after inspection. | Backup for a small shortfall | Approximate plan location |
| Q3 and Q5b | Other options with variable yield | Outside the pair | Investigation only |
| Q6 | Originally second choice. Two pits in moraine behind the church and pitch. | Outside the pair | Investigation only |
| Q4 and Q5 | Sand with poor coarse recovery | Outside the pair | Investigation only |
| Q7 | Walkover | Outside the pair | No excavation established |

The [2020 construction account](https://basclub.org/wp-content/uploads/2020/05/Master-83-May-2020.pdf#page=27) by Joe Corner, printed page 26, reports roughly 3,500 tonnes for wharf and dolphin fill. It gives no quarry number and no allocation by site. It cannot establish Q2 use, exact Q1 output or final tonnage. The two map references come from earlier extraction evidence on PDF pages 210 and 214. [Quarry references](Vugg-Cove-quarries.csv) · [Test depths and yield estimates](Vugg-Cove-trials.csv).

The football pitch at Grytviken and the [Prince Olav Harbour lead](Vugg-Plata.md#the-quarry-and-the-football-pitch) are separate. The earlier three global inventories still have zero GS records. King Edward Cove adds two working areas in a separate survey layer. The remaining priorities without comparable working evidence in that gap review are Bouvet Island, Heard Island and McDonald Islands, the Holy See and Monaco. [Original country counts](Vugg-country-coverage.csv) remain versioned independently.

### Where the markers come from

The [17 habitat photographs and eight viewpoints](Vugg-Cove-printed.csv) in the EIA give degrees and decimal minutes. Signed coordinates use negative south and west. Q1 uses P4, the photographed position with the smallest total geodesic distance to the other four observations in that group. This avoids manufacturing a centroid. It cannot locate an individual trial pit. The location called P11 in this index is printed under Q5b, yet lies 13.1 m from Q3's reference and about 188 m from Q5b's. Preserve its original label. [All converted positions](Vugg-Cove-photos.csv).

Q2 uses the **corrected** Figure 2 on PDF page 209 of the appendices. The first figure on that page depicts preliminary locations. In the 1135 × 643 embedded image, the Q2 label centre is near (454, 154), measured from the upper left. Longitude 36°30′ W and latitude 54°17′ S cross at approximately (601, 376). The spacing is 288 pixels per 30″ east and 165 pixels per 10″ south. The July plan circle gives a centre about 4 m away on the same base. Treat Q2 as area-scale, roughly 100 m, since the label is much wider than the numerical difference. The other six areas have schematic references for comparison only.

[Control readings](Vugg-Cove-checks.csv) use Figure 41's seven unique positions for eight views. Views 5 and 6 coincide in print. All seven grid checks are within 5 m, a check of the conversion only. The schematic uses a local north-up approximation with geodesic distances calculated separately on WGS84.

[Compare both shorelines](Vugg-Cove-coast.csv). All five Q1 habitat observations miss Natural Earth's generalized map units. All five and the Q2 reference fall inside the [British Antarctic Survey coastline](https://doi.org/10.5285/c1d83502-8799-4e3c-bdca-21db6a4405d4), L. Gerrish (2020), version 1.0, UK Polar Data Centre, NERC, UKRI, using South Georgia GIS polygons in EPSG:3031. The Tijuca jetty viewpoint falls outside both. The reader keeps the positions as given. A coarse globe texture may still put a point offshore.

### Two discrepancies worth preserving

- [Screening test, PDF 212](https://gov.gs/wp-content/uploads/2022/10/KEP-Wharf-EIA-Appendices.pdf#page=212). The passing 596 kg and retained 342 kg add to 938 kg. The input was reported as 936 kg. The retained fraction calculated against that input is about 36.54%, consistent with the printed 37% after rounding.
- [Design quantities, Table 7](https://gov.gs/wp-content/uploads/2022/10/KEP-Wharf-Redevelopment-EIA-July-2019-reduced.pdf#page=57). Volume components total 2,703 m³ against a stated 2,603 m³. The tonne column adds correctly to 5,727 t. A 100 m³ change in one line would close the volume difference, but the source does not authorize a repair.

[Recompute the balances](Vugg-Cove-balance.csv). Visual estimates, the screening test, design demand and the construction report refer to different quantities.

## Chile · does the position fit the name?

[Five catalogue records](Vugg-Cove-links.csv) share a name. The two [USGS facility rows](Vugg-Cove-latin.csv) in the [2005 layer](https://pubs.usgs.gov/of/2006/1375/) share the same point and operator. One lists copper and the other molybdenum. Decimal columns and geometry agree. Their DMS fields round to the same coordinates at three decimals. The Chilean installation, production reference and MRDS point cluster elsewhere.

| Reference | Distance from Chilean installation |
| --- | ---: |
| CLM-420400003 | 0 |
| COM00747.00 | 756 m |
| MRDS 10279943 | 1,875 m |
| LAC-481 and LAC-504 | 35,897 m each |

The [Chilean service extract](Vugg-Chile-installations.csv) identifies installation 420400003, parent 127720, OBJECTID 34979. That is a reported open pit at 360000 E, 6490500 N in PSAD56, UTM zone 19 south. Transform EPSG:24879 to PSAD56 geographic coordinates, then use operation EPSG:6972. Its stated accuracy is 17 m. The result reproduces the ArcGIS point within a centimetre. Numerical reproduction does not establish survey accuracy.

The [north-wall sample](https://syntaxswine.github.io/mineral-globe/#registers/nile/dates/Mo8) is 1.26 km from the Chilean point and 34.72 km from the two USGS locations. Even the nearest dated position is more than 34 km from the latter. The reader warns on both USGS cards and preserves their original records. Neither an undocumented coordinate shift nor a merger follows. [All separations](Vugg-Cove-distances.csv) are WGS84 geodesics.

### A time axis for the rocks

[Perelló et al., 2012, tables 5 and 6](https://minedocs.com/21/LosPelambres-Geologic-Setting-2012.pdf#page=19) give [18 zircon U–Pb and 8 molybdenite Re–Os ages](Vugg-Cove-ages.csv) at [22 positions](Vugg-Cove-dates.csv). Superscripts name laboratories. The printed sample suffixes and parenthetical numbers remain part of the identifiers. Several intervals share horizontal coordinates. One marker links to every result there. The rhenium and osmium columns describe dated mineral material.

[MAM-17 (714)](https://syntaxswine.github.io/mineral-globe/#registers/nile/dates/Mo2) occurs twice. Arizona gives 11.27 ± 0.09 Ma. Alberta gives 11.48 ± 0.05 Ma. The reported 2σ intervals end at 11.36 and start at 11.43 Ma, respectively. Their 0.07 Ma separation is a reason to seek the analytical and aliquot records. It cannot show whether the same material went to both labs. The reader preserves both ages.

[Eight local vein relationships](Vugg-Cove-cuts.csv) come directly from table 6. For example, B and D veins both cut the dated north-wall T4 swarm. Their mutual order is unspecified. At Frontera a B vein cuts an older T4 seam in one interval, while another interval places a T4 vein between porphyry B and an A vein. Porphyry B and a B-type vein are different features.

### One quartz grain

[Campos, Rusk and Bustos, 2006](https://researchonline.jcu.edu.au/9078/) used cathodoluminescence to resolve growth zones, overgrowth and later crosscutting inclusions. The [conference paper](https://catalogobiblioteca.sernageomin.cl/Archivos/11769v2pp195_198.pdf#page=3) locates the first five brine groups on growth zones. Vapour groups 6–8 occur in crosscutting or overgrowth settings. The optical impression of simultaneous trapping is therefore unreliable. The text orders 1, 2, 3, then the late pair 4 and 5. It provides no secure bridge to the dated samples above.

The [table transcription](Vugg-Cove-fia.csv) keeps single values as printed. The chart spans the independent temperature and salinity limits. The boxes do not imply that all those combinations were measured. The broader prose ranges disagree with the table at several bounds. [Two marks](Vugg-Cove-marks.csv) in Figure 2 also stand outside the corresponding table ranges. Read the embedded 360 × 225 pixel plot from the top left with x = 28 to 285 for 0–500 °C and y = 193 to 33 for 0–45 wt% NaCl equivalent. A two-pixel reading tolerance is roughly 4 °C and 0.6 wt%. Treat these as visual checks only. No estimates enter the population table or a Vugg recipe.

## Two more archival leads

**Livingston Island** — [Armstrong and Willan, 1996](https://nora.nerc.ac.uk/id/eprint/514795/) and [BAS](https://www.bas.ac.uk/data/our-data/publication/orthomagmatic-quartz-and-post-magmatic-carbonate-veins-in-a-reported-porphyry-copper-deposit-andean-intrusive-suite-livingston-island-south-shetland-islands/) describe [three stages](Vugg-Cove-living.csv) at Barnard Point. The first estimate uses mixed NaCl and CaCl₂ equivalence. The second uses NaCl equivalence. Numerical comparison needs a common convention. The NERC repository supplies an abstract only. These are interpretations at a separate Antarctic locality, with no proposed mine or individual sample pin.

**Saudi Arabia** — [Five references](Vugg-Cove-archive.csv) narrow the next search for [MODS 1243 and HJ-27](Vugg-Shield.md). The [1976 Japanese survey map](https://www.gsj.jp/data/chishitsunews/76_05_02.pdf#page=8) records 1963–65 fieldwork. Compare [USGS 1972](https://pubs.usgs.gov/of/1972/0195/report.pdf#page=50) and [USGS 1975](https://pubs.usgs.gov/of/1975/0654/report.pdf#page=62) with [Professional Paper 560-A, A184](https://pubs.usgs.gov/pp/0560a/report.pdf#page=195). The latter identifies **JGM-A-1**, 216 pages and 151 illustrations, with a 1967 revision by Hirayama. Its spelling Okuni differs from Okumi in the earlier lists. [GSJ's June 1985 notice](https://www.gsj.jp/data/chishitsunews/85_06_01.pdf#page=8) lists **海外1965-1**, parts 1 and 2. These are retrieval leads. The original illustration or station register identifying the pit and the samples remains missing.

## Which mine links work?

Testing [LAC-481](https://syntaxswine.github.io/mineral-globe/#mine/LAC-481) exposed a gap in the reader. At [the previous revision](https://github.com/Syntaxswine/mineral-globe/blob/f57cadaac5d3602ae0f0ece3cb89c899960268fb/source/occurrences/mines.js), the list of permitted ID formats rejected 22,249 of the 781,907 core records across 23 prefixes. These included 17,116 Victorian records, 616 EUR and 382 LAC entries. They remained in the catalogue. To reproduce the count, extract the old `#mine/` expression in `followMine`. Join the mine parts, decompress and parse the JSON, then call [restoreMineTables](source/occurrences/mine_columns.cjs). Test `#mine/` plus field 7 of each restored row using zero-based indexing.

Now the route accepts a short ID and looks up the exact match in the held-position register or the row index. The [archive check](source/occurrences/check_workings.py) checks that the expression in the source matches the shipped page and recovers every core ID unchanged. The browser suite opens [Bater](https://syntaxswine.github.io/mineral-globe/#mine/EUR-5) and the disputed Chilean entry.

## How to check the edition

The [source register](Vugg-Cove-sources.csv) lists 17 inputs. The [60 page hashes](Vugg-Cove-pages.csv) use SHA-256 of UTF-8 PyMuPDF text with whitespace collapsed. The original file hashes protect figures and map readings. The [reader and extractor](source/occurrences/cove.py) includes the manually read figure positions, interpretations and checks. The full pass uses the release's published mine parts, [original-file registry](Vugg-regional-sources.csv) and existing Chilean survey extract. Source PDFs remain with their publishers.

From `source/occurrences` use the repository environment with pyproj. For original-source checks use PyMuPDF 1.27.2.3, pyogrio, Shapely, xlrd, lxml and Poppler. Put the listed inputs and matching .url sidecars in `atlas36/ross62/`, except `lat22.zip`, `chile/cl-13300.json` and `ne-units.zip`, which use the original paths. A changed file requires a separate edition.

```sh
python cove.py
python cove.py --sources --second
node check_nile.cjs
node check_nile.cjs --browser
```

The first command rebuilds the derived tables and the reader from public files. The second reopens the source data, tests both coastlines, checks the original commodity rows and survey feature and uses Poppler to re-read temperature, salinity, dating, isotope and coordinate fields. A separate geocentric translation checks the projected positions. The [browser suite](source/occurrences/check_nile.cjs) covers the new cards, links, warnings, selection and layer counts. Numerical replay does not replace re-reading the captions, textures, maps and laboratory notes.
