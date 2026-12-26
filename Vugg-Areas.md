# How close can a quarry map get us?

[Open the survey cards](https://syntaxswine.github.io/mineral-globe/#areas) · [Decisions](Vugg-Area-surveys.csv) · [Calculations](source/occurrences/area_surveys.py) · [Download register and SHA-256 hashes](Vugg-regional-sources.csv)

The first ten references in the ledger are mapped. The last six stay off the globe. A working, a survey area and a district answer different questions. Do not total them as distinct mines. None of these decisions uses an OpenStreetMap feature as inventory evidence. Reproduce the map picks with Poppler pdftoppm, the PDF page numbers below and the indicated longest edge in pixels. Pixel coordinates run right and down from the upper left. Locations use longitude then latitude in WGS84. The two coast misses remain in the [point review](Vugg-point-review.csv) without snapping.

## Tautama · Pitcairn

[Molle and Hermann, Fig. 2.2, p. 76](https://pure.mpg.de/rest/items/item_3258815_1/component/file_3273699/content#page=10) after Weisler (1995) and pp. 77–79 separate the adze quarry from the nearby shelter. The prose reverses the apparent coast directions of Tautama and Down Rope relative to the map. Follow the figure leader, not a similarly named offshore feature. Volcanic glass and scoria sources remain leads. A recovered artefact cannot establish a second extraction site.

* On the 1220 px figure take (404,451). Fit a rotation, uniform scale and translation between seven paired coastal landmarks in LANDMARKS and the 1340 px [UN annex, Map 3312 Rev. 1, June 2017](https://digitallibrary.un.org/record/4102971/files/A_AC.109_2026_12-EN.pdf#page=13).
* Place 130°08′ to 130°06′ W at x = 302 to 762, 25°04′ S at y = 601. Convert offsets geodesically with equal pixel scales. The 1 km bar at 124 px instead shifts the quarry by about 140 m. Omitting a control in turn tests sensitivity to the coastline fit only. Neither test covers systematic map distortion.
* Round to −130.105, −25.078. The simplified land mask misses this reference. A georeferenced excavation plan is needed to identify an actual boundary.

## Cascade · Norfolk Island

[Mindat 335757](https://www.mindat.org/loc-335757.html) supplies the site reference. The archived NF.zip checks proximity to Cascade, not the pit location. Indexed passages only for [Boral 2019](https://www.nirc.gov.au/files/assets/public/v/1/economic-development/documents/boral_cascade_reports_for_nirc_june2019__1_.pdf) pp. 11–12 and 49 and [the 2022 proposal](https://www.nirc.gov.au/files/assets/public/v/1/corporate-and-finance/documents/docume_1.pdf) pp. 22–24. Direct council downloads returned 403, so the ledger hash for ARE-2 applies **only** to the GeoNames control. Recheck the former quarry limits near the pier against the Youngs Road lot and the stabilisation works. Proposed tonnage does not measure extraction.

## Mohéli · Comoros

[Boingoma port quarry impact study](https://documents1.worldbank.org/curated/en/099041623172560747/pdf/P17311407af7bf08b0a7e705f569c0e2970.pdf#page=61), March 2023, table 13 and Fig. 2. The ledger preserves the order, volume ranges and source pages for six candidates. Site-specific descriptions, including PDF 169–170 and 192–197, distinguish past extraction from potential. Fig. 20 (PDF 143) helps identify the river reach. Do not invent a single gravel pit along it.

At 1000 px use the 184 px scale for 5 km, assume north up and solve for translation in EPSG:32738 with the median of six projected town offsets. [GeoNames](https://www.geonames.org/) controls are Domoni, Hoani, Mbatsé, Fomboni, Djoyézi and Miringoni. Retain the airport as a separate check. Largest calibration residual 1,109 m, largest omission shift 81 m, airport separation 894 m. These diagnostics reflect label placement as well as registration. Zone 38S can be checked in Fig. 17. Obtain a sharper original grid or quarry permit plan before assigning corners. Komoju Côtier falls outside the simplified coast.

## Kuwait

[Al-Hasawi (1999), vol. 2, p. 400](https://storre.stir.ac.uk/bitstream/1893/3459/9/Al-Hawawi%20%281999%29%20-%20Investigation%20of%20municipal%20solid%20waste%20management%20in%20GCC%20states%20Vol%202.pdf#page=94), table 10.2 citing the Ministry of Commerce and Industry (1991), counts 45 aggregate and 47 natural sand quarries in 1990. The nominal sizes are 1 × 1 and 0.5 × 0.5 km respectively. The [KISRX 23724 map, Fig. 10.1](https://storre.stir.ac.uk/bitstream/1893/3459/9/Al-Hawawi%20%281999%29%20-%20Investigation%20of%20municipal%20solid%20waste%20management%20in%20GCC%20states%20Vol%202.pdf#page=96) groups material by hatch including calcareous sand. Neither the date of each polygon nor a crosswalk to the table is established. Five representative areas omit smaller satellite shapes.

At 1530 px interpolate the 47° and 48° E ticks (x 209/595 to 218/610, y 326 to 1072). Interpolate the 30° and 29° N ticks (y 367/820 to 360/814, x 35 to 860). Output two decimal places. The Maqwa-area pick lies 10.7 km from GeoNames 285776, a locality reference only. Do not infer a quarry name or precise footprint from this pick.

## Community polygons and gaps

[Open the separate layer](https://syntaxswine.github.io/mineral-globe/#quarries) · [Original download links](Vugg-OSM-extracts.csv) · [Review](Vugg-OSM-review.csv) · [Derived ODbL data](Vugg-OSM-quarries.geojson) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)

* 34 extracts dated 1 January 2026 and three dated 24 December (Samoa, Norfolk Island and Cocos Islands). The Samoa pair measures edits. Other overlaps are same-date copies of the same way or relation. Verify geometries and selected tags before displaying once. Never merge on distance or spelling. Source counts include cross-file duplicates.
* GDAL reads multipolygons with landuse=quarry. Ring and organisation warnings occurred during reading. The audit applies to returned objects only. R17431978 failed validity and retains its reason and WKB digest. A missing polygon cannot establish absence. Test interior display points, not whole excavations, against Natural Earth. The existing agency coastline check still applies in the Faroes.
* Check actual [Gulf](https://download.geofabrik.de/asia/gcc-states/gcc-states.geojson) and [Israel and Palestine](https://download.geofabrik.de/asia/israel-and-palestine/israel-and-palestine.geojson) download polygons as well as the [index](https://download.geofabrik.de/index-v1-nogeom.json). The Gulf index omits SA from its ISO list, but 831 points fall inside both the download polygon and the Saudi map unit. The shared files have 13 and two holds respectively. The displayed map code describes a geographical test only.
* Palestine has 88 community outlines. [Palestine Polytechnic University](https://psmc.ppu.edu/en/resources/gis-survey) mixes quarries with cutting, crushing and other facilities. [GeoMOLG service 130, layer 3](https://geomolg.ps/Geocortex/Essentials/REST/sites/A3/map/mapservices/130/layers/3) and [planning layer 36](https://geomolg.ps/Geocortex/Essentials/REST/sites/A3/map/mapservices/346/layers/36) provide distinct leads. The backing query requested authentication (499). No rows imported from either. Obtain a public export, descriptions of the activity classes and dated survey sheets.

Controls use [GeoNames](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Local snapshots and file digests are listed in the register. Download URLs may roll forward.

# Two Nikolaevskoe gold deposits

[Explore the fluid evidence](https://syntaxswine.github.io/mineral-globe/#areas/fluids) · [Machine-readable observations](Vugg-Urals.json) · [Vector extraction](source/occurrences/urals.py) · [Checks](source/occurrences/check_areas.py)

## Transbaikalia · Soviet archive

[S. A. Chubarov, Tomsk Polytechnic Institute, vol. 217 (1971), pp. 228–231](https://earchive.tpu.ru/jspui/bitstream/11683/11603/2/bulletin_tpu-1971-v217-36_full.pdf) places Николаевская-2 on the eastern flank of the Любавинское field. Fig. 1 gives relative gold grades and thickness contours projected onto a horizontal plane. The vein varies from 0.05 to 4 m. Three ore shoots plunge gently west across local thickening. The author relates enrichment to fracturing of quartz during mineralization, especially at changes in strike or thickness. Preserve the interpretation separately from the observed shape. No working coordinates, quantitative assay grid or modern mine identity inferred.

This is also distinct from [Bukuka](https://syntaxswine.github.io/mineral-globe/#bukuka). No new primary field log ties the nine district samples to a named excavation. The catalogue entry for the thesis remains a lead. Stockwork IV, pit 18 and the later sample suite still need a shared sample number, location sketch or explicit statement.

## South Urals · Znamenskii, Ankusheva and Snachev (2020)

[DOI 10.15372/RGG2019173](https://doi.org/10.15372/RGG2019173) · [English, pp. 828–837](https://www.sibran.ru/upload/iblock/32f/the_formation_conditions_and_sources_of_ore_forming_fluids_of_the_nikolaevskoe_gold_deposit_south_ur.pdf) · [Russian edition](https://www.sibran.ru/upload/iblock/dee/dee24c87bdd2fe04c66136464a4d0b8f.pdf) · [preprint](https://www.sibran.ru/upload/iblock/48b/48bd3884e49a2b84a0d714696b744870.pdf)

* **Generation.** P. 830 and Fig. 3 place epidote–actinolite alteration before the albite–chlorite facies accompanying gold mineralization. P. 831 describes thin calcite veinlets cutting quartz grains within ore veinlets. Widespread post-ore carbonate-bearing veinlets (p. 830) preclude a global rule assigning every carbonate to this ore event.
* **Inclusion gas.** Compare Table 1 on p. 832 with Russian p. 1023 and preprint PDF 14. Confocal Raman, Horiba LabRam HR800 Evolution. Cyrillic Н maps to Latin N for sample IDs. Read pairs down each gas column. Keep the printed ± terms. N-5 totals 100.0 mol% and N-7 totals 98.4, consistent across versions of this one study. Rounding to tenths cannot explain the entire residual. No renormalization, significance test or unsupported gas assignment. Request the individual spectra and calibration calculation.
* **Solid comparison.** Table 2 gives 27 elements down ten solid quartz columns. Preserve the printed censor limits, decimal punctuation and zero. These 270 ppm cells are separate from gas or dissolved concentrations.
* **Microthermometry.** Pp. 830–832, Linkam TMS-600, stated ±0.1 °C within −20 to 80 °C and ±1 °C outside. Homogenization is bubble disappearance. Equivalent salinity is calculated from final melting. Quartz primary and pseudosecondary inclusions are pooled. Eutectics support the authors’ interpretations of salt families only.
* **Figure 5c.** Use zero-based PDFium page object indices on English PDF 4 and Russian PDF 5. Exclude both legend symbols, count 73 grey quartz paths and collapse each calcite pair of concentric outer and inner squares into one mark (24). Their centres agree within 0.003 pt per pair. Axis spans in points, tick origins, centres and both lists of paths are preserved. The two independent readings of the same artwork agree within 0.001 wt% and 0.01 °C. Those tolerances check the transfer, not experimental precision. Plot IDs follow drawing order. Rounding the chart to laboratory precision would overstate the evidence.
* **Open discrepancy.** C3, C4, C7, C8 and C9 have centres above the textual calcite ceiling of 227 °C. C4 and C9 clear it even after subtracting a half symbol height (about 2.9 °C). The highest centre is about 231 °C. Retain both accounts until the original stage records are available. Never add these marks to histogram totals, extrapolate missing marks or pair one with a gas row by proximity.

Run `python urals.py` from `source/occurrences` after retrieving the registered inputs. The normal mine build generates the area table and community layer. `python check_workings.py --sources` checks the built release and repeats extraction against the local files.
