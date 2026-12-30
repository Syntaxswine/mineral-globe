# What can a village marker tell us about a quarry?

[Explore Moldova](https://syntaxswine.github.io/mineral-globe/#registers/moldova/map) · [Inspect the Slobodca plan](https://syntaxswine.github.io/mineral-globe/#registers/moldova/plan/10) · [Check the brine conversion](https://syntaxswine.github.io/mineral-globe/#registers/moldova/units/GK07)

The globe adds **154 locality references at 128 positions** from [Expert-Grup’s Resursele minerale din Republica Moldova](https://www.resurseminerale.md/ro/resources-map). One reference can cover several working sections. The same position can serve several deposits. With the two existing NEU references, the [country ledger](Vugg-country-coverage.csv) now counts 156 records by source and 155 by geographic outline. Neither count establishes how many quarries are open.

## From the map to the individual section

I compared the markers, list and grid in Romanian, English and Russian. All nine views give the same 811 ordered entries by ID and location. The [row register](Vugg-Moldova-map.csv) keeps the Romanian terms and both translated substance labels. The working vocabulary follows the Romanian terms. For example, *calcar* maps to limestone and *gresie* to sandstone. Using the portal’s English labels alone would introduce chalk and ceramics in their place.

| What was counted | Result |
|---|---|
| Different locality IDs | 711, at 530 distinct coordinate pairs |
| Material entries per ID | 635 singles, 54 doubles, 20 triples and two groups of four |
| Recovered detail pages | 711, including ID 447 with no corresponding section row |
| [Reserve values](Vugg-Moldova-reserves.csv) | 533 dated 1 January 2019 and two dated 15 December 2020. Values use the source units. They are inventories, not production totals. |
| Sections described as worked | 189 across 157 IDs at 131 positions. Three IDs remain off the working map. |
| Remaining entries | 274 in reserve, 35 prepared, 25 with no development planned, 288 historically flagged by the portal |

The [sections](Vugg-Moldova-entries.csv) match 810 map entries by ID, coordinates and the combination of use, substance and status, including multiplicities. The card order can differ. For 32 entries, multiple map ordinals fit. All alternatives are shown. Entry 447 retains its map information and a zero for the missing detail row. The historical flags cover 286 IDs and cannot establish present circumstances. The public extract omits personal details.

Four IDs span different statuses (120, 165, 304 and 377). At [Druța](https://syntaxswine.github.io/mineral-globe/#registers/moldova/cards/120), the section east of the village was prepared. Two west of it were listed as worked. Each MDQ reference uses only the working sections for its material list.

The [published charts](https://www.resurseminerale.md/ro/graphic) agree on status and ranked material and substance counts. Regional counts largely follow IDs. The [comparison](Vugg-Moldova-charts.csv) finds 707 against 711. The Tiraspol grouping gives 48 against 51 and the chart omits Bălți ID 14. The discrepancy remains open.

### Three location holds

Seven of the 711 IDs fall outside Moldova in the [outline check](Vugg-Moldova-borders.csv) against Natural Earth. Just one passes the working filter. A separate [settlement comparison](Vugg-Moldova-controls.csv) checks normalized names, districts and great-circle distances. It flags working references within 1 km of an out-of-district namesake and over 10 km from a matching-district name. This is a search for contradictions. A pass cannot verify a mine position.

| ID | Reason to withhold |
|---|---|
| [200 · Criva](https://syntaxswine.github.io/mineral-globe/#registers/moldova/cards/200) | The outline places the marker in Romania, 724 m from the Moldovan village reference. The gypsum section describes an offset from Mămăliga station. ID 419 shares the coordinates. A surveyed working would help resolve the border question. |
| [284 · Mereni](https://syntaxswine.github.io/mineral-globe/#registers/moldova/cards/284) | The Cimișlia namesake is 0.444 km away. Mereni in the stated Anenii Noi district is 44.553 km away. |
| [714 · Valea Perjei](https://syntaxswine.github.io/mineral-globe/#registers/moldova/cards/714) | The Cimișlia namesake is 0.628 km away. The Taraclia match is 68.104 km away. |

No locality moved. The outline is a cartographic reference. [GeoNames](https://www.geonames.org/) provided the settlement coordinates and administrative names under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The table selects, normalizes and compares those records with Expert-Grup.

## Survey evidence and the four missing facility locations

At [Slobodca](https://syntaxswine.github.io/mineral-globe/#mine/MDQ-324), the [November 2025 drawing, figure 6.1.2](https://orhei.md/media/files/files/2_con__inut_ceam_slobodca_petri__com_2026_8665435.pdf#page=14) prints 16 corners. Reconstructing them in MOLDREF99 / Moldova TM (EPSG 4026) gives 229,777.18 m² against a reported 23 ha. The drawing concerns a proposed sector. It cannot date an exposed quarry face.

* [The two survey tables](Vugg-Moldova-survey.csv) on PDF pages 18–19 give 25 records from 1972 and 24 from 2025. The headings switch from Y X to X Y. Sonda 18 and 19 repeat, supporting the same first-number-as-northing reading in both tables.
* [The nearest surveyed points](Vugg-Moldova-plan.csv) coincide with 12 corners in plan. Corner 11 misses by 0.045 m. The other three miss by 28.734–30.427 m. Even coincident positions can have different heights. Corner 10 gives 117.80 m and Sonda 5 gives 117.3 m.
* [The axis test](Vugg-Moldova-orhei.csv) places the Orhei marker 1,366.32 m outside the drawing. Reversing the axes gives 21,966.52 m. Keep Slobodca II (325) separate.

[Compare the four USGS names in the globe](https://syntaxswine.github.io/mineral-globe/#registers/moldova/links). Seven [facility commodity rows](Vugg-Yearbook.csv) remain unplaced. The [2024 Moldova chapter, PDF p. 5](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-moldova.pdf#page=5) provides a second way to check their names.

| Facility | Evidence and limit |
|---|---|
| MDA0003 · Criva | Card 200 agrees on Knauf, gypsum and Criva. The border issue remains. |
| MDA0006 · Cosăuți | Card 188 describes granite, sandstone and aggregate 0.5 km east of Cosăuți. Egoreni 122 shares the operator and marker but places its deposit 2 km east. Do not collapse these or the older NEU entry. |
| MDA0007 · Ciorna | [Card 298](https://www.resurseminerale.md/ro/quarry_details/298/ciorna-s-ciorna-r-ul-rezina) pairs locality Ciorna with deposit Rezina II, Lafarge, clay, limestone and sand/gravel. The [2025 decision](https://primaria-rezina.md/wp-content/uploads/2025/08/Acord-de-Mediu-modificare-proiect-recultivare.pdf#page=1) names Lafarge. The [2026 application, p. 12](https://primaria-rezina.md/wp-content/uploads/2026/08/2026.08.05-Cerere-Acord-Mediu_HOLCIM_Moldova_.pdf#page=12) identifies Holcim as successor. This is the strongest name correspondence. |
| MDA0008 · Bogdănești | Card 289 agrees on Agroindservice-M, bentonite and Florești district. The [2015 AGRM opinion](https://www.moldovacurata.md/fileman/Concluzia_geologica.pdf#page=1) places the surveyed deposit 1 km west of **Prodănești**. The USGS name remains unexplained. Card 18 in Briceni does not settle the question. |

For Ciorna, the [21 vertices](Vugg-Moldova-rezina.csv) in the [2026 filing, pp. 91–92](https://primaria-rezina.md/wp-content/uploads/2026/08/2026.08.05-Cerere-Acord-Mediu_HOLCIM_Moldova_.pdf#page=91) enclose **521.927 ha** in printed order. The [transformed locality](Vugg-Moldova-ciorna.csv) sits 600.43 m outside. The reported 548 ha less 111.8, 30.5, 60.07 and 13.68 ha gives 331.95 ha. The [area checks](Vugg-Moldova-scope.csv) distinguish the listed points, the mining perimeter and the area after exclusions. The application discusses an influence zone. The listed points alone cannot recover the excavation footprint.

For Prodănești, the opinion records 1974–76 exploration and gives a [2014 balance](https://www.moldovacurata.md/fileman/Concluzia_geologica.pdf#page=2) of 279.5 thousand tonnes of bentonite and 4,958.1 thousand m³ of construction limestone. The 2019 card prints 559 and 4,967 respectively. The bentonite figure is exactly twice the earlier figure. A dated reserve revision would help distinguish a change of basis from a reporting issue.

## A local overprint at Zolushka

[Inspect the texture](https://syntaxswine.github.io/mineral-globe/#registers/moldova/cave). In [Andrejczuk’s 2007 monograph, printed p. 55, PDF p. 57](https://imwerden.de/pdf/andrejchuk_peshhera_zolushka_2007.pdf#page=57), microscopic tabular gypsum occurs in fine calcite in the cave rhythmite. The author attributes the gypsum to recrystallization and describes later dissolution and replacement by calcite grains. This supports a **local gypsum → replacement calcite** relation. It does not put every calcite grain after every gypsum crystal. A fresh quarry specimen discussed on the [next page](https://imwerden.de/pdf/andrejchuk_peshhera_zolushka_2007.pdf#page=58) came from Mămăliga several kilometres west. It remains separate. A phosphate name and formula in this discussion conflict, so no species assignment is added.

The [cave reference](https://imwerden.de/pdf/andrejchuk_peshhera_zolushka_2007.pdf#page=21) concerns a transboundary system. It cannot locate a particular pit or specimen. This is an independent example for the [overprinting study](Vugg-Overprint.md). It leaves the 54 spatial candidates unchanged.

[Compare the waters](https://syntaxswine.github.io/mineral-globe/#registers/moldova/water/Ni). [Tables 6.4 and 6.5](https://imwerden.de/pdf/andrejchuk_peshhera_zolushka_2007.pdf#page=187) give [81 mean and range positions](Vugg-Moldova-waters.csv), including printed dashes, for three settings. The tables count 23 cave lake samples and three quarry spring samples. The slope spring counts change from 12 to three. Units remain table-specific. For nickel in quarry springs the mean of 6.2 µg/L falls below the printed 6.3–8.3 range. Both remain visible. Environmental water does not identify the fluid that grew the gypsum.

## Recalculating the trapped brines

[Inspect 59 halite inclusion rows](https://syntaxswine.github.io/mineral-globe/#registers/moldova/salt/GV01). [Zimmermann (2000), Table 5, pp. 742–743](https://ajsonline.org/article/60819.pdf#page=20) assembles analyses from several studies. [The transcription](Vugg-Moldova-salt.csv) uses a block and row key because sample numbers repeat. The 19 KP, 14 GK and 20 GA rows report K, Mg and sulfate by the Petrichenko method. The six GV rows from Poland report Na, K, Mg, Ca, Cl and sulfate by EDS-SEM. That gives 195 printed ion fields. Blanks remain unreported and zeros stay as printed. The sw flag records the table’s seawater screen. No inference about a Moldovan parent fluid follows.

The [replay](source/occurrences/moldova_fluids.py) normalizes Mg, K/2 and sulfate to 100 in the order used by Zimmermann. The largest absolute difference across 177 shares is below 0.08 percentage points. Using charge equivalents, 200 × (cations − anions) / (cations + anions) reproduces all six printed charge balances to one decimal. This checks arithmetic, leaving the imbalances in place.

### Where the two publications diverge

[Compare the 18 repeated groups](https://syntaxswine.github.io/mineral-globe/#registers/moldova/units/GK07) with [Galamay and colleagues (2004), Table 1](https://bibliotekanauki.pl/articles/191589.pdf#page=4). The join uses the underlying study and borehole plus the sample or depth where available. The two papers repeat observations. Counting each appearance as an independent assay would overstate the evidence.

The [54 comparisons](Vugg-Moldova-conversion.csv) preserve each later cell including sample counts. The earlier table reports mmol per kg of water, the later table g per litre of solution. For molar mass M in g/mol, the conversion requires a volume of solution per mass of water. We solve for that quantity as (mmol/kg water × M) / (1,000 × g/L solution). M is 39.0983 for K, 24.305 for Mg and 96.06 for sulfate.

* Applying the [Table 5 footnote](https://ajsonline.org/article/60819.pdf#page=21) as a direct multiplier of 1.325 overpredicts all 54 earlier concentrations. The printed results fall 16.61–18.58% below those predictions.
* The median implied multiplier is 1.1041745 L/kg. **53 of 54** are within 0.001 of 1.325 / 1.20. That ratio fits the numbers. The papers compared here do not establish a sample density or explain the missing step.
* The exception is potassium at [Ep-2, sample 59, 225.8 m](https://syntaxswine.github.io/mineral-globe/#registers/moldova/units/GK07). The later row 21 prints 4.4(3) g/L. The earlier GK07 prints 121.4 mmol/kg water. Holding Mg at 13.5 and sulfate at 8.6 g/L gives the following test.

| K input | K using the fitted multiplier | Relative K/2, Mg, sulfate in 2004 order |
|---|---|---|
| Printed 4.4 g/L | 124.3 mmol/kg | 8.0, 79.2, 12.8 |
| Trial 4.3 g/L | 121.4 mmol/kg | 7.9, 79.4, 12.8 |
| Reported across the tables | 121.4 mmol/kg | 7.9, 79.4, 12.8 |

The trial reproduces both printed summaries. The proportions can share the same underlying calculation and supply no independent measurement. The next target is the original Galamay and Karoli worksheet for sample 59. Neither published cell, any pooled count nor any Vugg setting was changed.

## Did another copy identify Bukuka pit 18?

[Compare the pages](https://syntaxswine.github.io/mineral-globe/#registers/moldova/bukuka). The [journal PDF](https://izvestiya.tpu.ru/archive/article/download/2258/2057/853#page=5) and [repository copy](https://repository.geologyscience.ru/server/api/core/bitstreams/48402830-4d79-4ae4-8ed7-53e4aa77fa00/content) of Redina and colleagues (2019) have identical bytes. The earlier archived PDF differs in bytes. [All 13 pages](Vugg-Moldova-bukuka.csv) match in normalized text and rendered greyscale pixels. They preserve a single publication. Buk-4 is still a quartz vein sample without a numbered pit. The [historical trace](Vugg-Bukuka-trace.csv) describes a stockwork at pit 18. A field label or sample register could connect them.

## Replay and attribution

* [729 source records](Vugg-Moldova-sources.csv) list file names, byte lengths, SHA-256 and URLs. [Page fingerprints](Vugg-Moldova-pages.csv) identify the tables and figures, including image-only pages. Read the rotated Table 5 and the original drawings alongside their transcriptions. The checks test derived quantities and registered images. They cannot replace visual reading of a scan.
* Expert-Grup supplies the [map and detail cards](https://www.resurseminerale.md/ro/resources-map) under its [attribution terms](https://resurseminerale.md/ro/termeni-si-conditii-3431.html). The [source adapter](source/occurrences/moldova.py) selects reported working sections. The [study builder](source/occurrences/check_moldova.py) preserves the wider index, controls, page checks and separate research tables. [The globe view](source/occurrences/moldova.js) reads [the study data](Vugg-Moldova.json).
* From `source/occurrences`, run `python check_moldova.py` against the committed extracts and [Zbudza transcription](Vugg-Zbudza.json). Run `python check_workings.py` to test the public records, data hashes and embedding. The full source replay uses `python check_moldova.py --sources` with the registered inputs relative to `portal83/`, including `../gaps26/sk04.pdf`, plus `literature/kukulbey/redina19.pdf` and `../countries.zip` relative to the working directory. Use the project's Python environment with lxml, pyogrio, Shapely, pyproj, pypdfium2 and Pillow. Different PDF renderers or versions can affect pixel hashes.
* The private source cache is excluded from the repository. Live pages can change. Check the hashes before treating a fresh download as the same edition. Reserve `--write` for an intentional rebuild, then regenerate the public release and its provenance. The browser checks cover the direct mine link, map, holds, survey, chemistry and archive views.
