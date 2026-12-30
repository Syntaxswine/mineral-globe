# Argentina · Two displaced columns and four quartz pulses

[Read Veladero](https://syntaxswine.github.io/mineral-globe/#registers/terrace/sequence/339) · [Compare quartz](https://syntaxswine.github.io/mineral-globe/#registers/terrace/inclusions/21) · [Explore the survey](https://syntaxswine.github.io/mineral-globe/#registers/terrace/sites/AIQ-1578) · [Source fingerprints](Vugg-Terrace-sources.csv)

## Why a mine seemed to move 269 km

Find number 339 in the [SEGEMAR index](https://sigam.segemar.gov.ar/segedoc/res/img/sigam_yacimientos/index.html). Its row gives 31.47055° S, 68.55805° W. The [individual card](https://sigam.segemar.gov.ar/segedoc/res/img/sigam_yacimientos/dp339.html) gives 29.36833° S, 69.95222° W. Those second coordinates also appear in the **preceding** index row. They agree with the printed table on PDF page 17 and lie 3.85 m from the mapped deposit point. The literal index row lies 268,797 m away.

Two cells suggest a test that needs no nearest-neighbour search. On the saved page, count data rows with a deposit link starting at one. In row 1,188 the name field for 25829 contains a coordinate pair. In row 2,952 the commodity field for 316 also contains a pair. The final two location fields are blank. Compare the [cards for 25829](https://sigam.segemar.gov.ar/segedoc/res/img/sigam_yacimientos/dp25829.html) and [316](https://sigam.segemar.gov.ar/segedoc/res/img/sigam_yacimientos/dp316.html) for the expected name and products.

Read every coordinate pair once, left to right, including zeros, across the three fields. Pair the resulting 3,523 positions with the existing 3,523 numbers in order. Keep the source row, column and number beside the test position. Only then compare each interpretation with the map joined by DEPNO. No coordinates were reassigned to mine markers. The test cannot establish how the page was generated.

| Distance to the survey point | Literal location column | Page order |
| --- | ---: | ---: |
| Through 20 m | 1,153 | 3,321 |
| Above 20 m through 1 km | 67 | 81 |
| Above 1 km | 2,277 | 97 |
| Zero latitude or longitude | 15 | 15 |
| Missing comparison | 11 | 9 |

Of the 2,277 large offsets, 2,123 come within 20 m, 56 fall in the middle interval, 96 remain large and two now give zero longitude. All original close matches stay close. [Number 26196](https://syntaxswine.github.io/mineral-globe/#registers/terrace/sequence/26196) gets worse, from 360 m to 135 km. Its card is only 2.2 m from the map. Repeated company names complicate the ordering. The [test ledger](Vugg-Terrace-sequence.csv) includes failures.

I checked 88 detail cards dated 9 December 2026, deliberately including all 59 map/report disagreements over 20 m and selected mine, boundary and index cases. The page-order numbers reproduce 85 cards exactly, including two zero longitudes. Exceptions are 5013, 5052 and 26196. Of the 59 report disagreements, 47 cards come within 20 m of the map. DEPNO 26077 has the appearance of a latitude/longitude swap in the report. The quarry stays on hold. Neither this targeted sample nor agreement among views of a shared database independently validates a field position.

[SEGEMAR's announcement](https://www.argentina.gob.ar/noticias/el-segemar-presenta-el-informe-anual-2025-de-la-base-de-datos-de-yacimientos-de-la) links the [2025 report](https://repositorio.segemar.gob.ar/handle/308849217/5020). The repository did not serve the file during review. The [mirrored PDF used here](https://aceroyroca.com/wp-content/uploads/2026/05/Base-de-datos-de-yacimientos-de-la-Republica-Argentina.-Informe-anual-2025.pdf#page=8) reports 3,508 deposits on 11 November 2025. Its extractable index gives 3,404 distinct coordinates with matching deposit links. The difference of 104 remains open. Of those 3,404, 3,392 match map IDs, 3,333 within 20 m. Print lines and link lines count from one on each page of Poppler layout text.

The [deposit comparison](Vugg-Terrace-deposits.csv) retains all 3,558 distinct IDs from print, HTML and the two [SIGAM survey layers](https://sigam.segemar.gov.ar/sigam/geoservicios/), including 1,986 metallic and 1,558 industrial records. The 20 m tolerance accommodates rounded positions. It expresses no claim of survey accuracy. Offsets use WGS84 ellipsoidal distances. Zero axes are retained but excluded from measured distances. Valle Ancho 26296 has a zero longitude. Search the register by Spanish mineral or alteration field. There are 2,096 association strings and 710 alteration descriptions. Repetitions, shortened labels, uncertain names and blanks matter. A blank cannot prove absence.

## What gets a pin

FUENTE: Instituto Geográfico Nacional de la República Argentina · [layers](https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/CapasSIG) · [conditions](https://www.ign.gob.ar/descargas/tyc1.html) · [dictionary](https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/catalogo-de-objetos-geograficos). IGN metadata dated 24 October 2021. Files retrieved 30 December 2026. No current operation date or endorsement is implied. These freely available derivatives contain transformed coordinates, selected fields, translations and review decisions. SEGEMAR [SIGAM](https://sigam.segemar.gov.ar/sigam/ide/) data under CC BY 4.0 were filtered and compared as described here.

| Survey input | Reviewed | Mapped | Position |
| --- | ---: | ---: | --- |
| IGN extraction points | 1,840 | 1,532 | Inventory point |
| IGN quarry polygons | 416 | 405 | Point on the polygon surface |
| Selected SEGEMAR records | 320 | 278 | Deposit reference at 1:250,000 |

The [decision ledger](Vugg-Terrace-sites.csv) retains 244 points covered by quarry polygons, 45 ambiguous feature types, 27 without a close report point, 19 boundary flags, 15 repeated positions, nine undocumented codes and two petroleum records outside the new pin set. Holds follow the first applicable reason. The [field dictionary](Vugg-Terrace-codes.csv) keeps workbook and metadata labels separately. For example, PPO 26 and 93 come from the workbook. A parenthetical product on the map takes display priority over the code. Check both on AIQ-1578. FUN 6 means active in the inventory. Of the mapped IGN rows, 744 carry 6, 25 abandoned and 1,168 unspecified.

For SEGEMAR, 271 added rows have names beginning Mina, Cantera or Arenera. Seven more have reviewed Yearbook evidence. Treat the 24 shortened suelo seleccion and 18 piedra granític entries as approximate English glosses. A name, a commodity or a deposit size alone does not establish extraction volumes or a distinct operation. 989 pins have no stated product. Different inventories may describe the same place. Argentina rises from 1,069 to 3,284 records. Of 247 screened [land footprints](Vugg-footprint-coverage.csv), 212 still have no public position inside. The new records supply 38 interior points and the first points for 18 footprints.

[All 48 product rows](Vugg-Terrace-annual.csv) point to first lines in the [USGS 2024 Facilities Table, pp. 11–14](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-argentina.pdf#page=11). I linked 21 entries, 14 facility IDs, to 13 anchors using mine name, province and product family. Six IGN anchors also have like-named deposits within 1.62 km. The distance checks corroborate a reviewed match. Two Casposo IDs refer to different products. 21 facility IDs remain unplaced.

- The [Jujuy report, p. 39](https://www.argentina.gob.ar/sites/default/files/lineamientos_estrategicos_para_la_politica_de_cti_-_jujuy.pdf#page=39) distinguishes Loma Blanca extraction in Susques from transport to Palpalá. Retain Palpalá as printed in the USGS mine row.
- On p. 12 a ditto carries Santa Cruz forward for Eris LLC's Gualcamayo. Only the San Juan listing is linked. Córdoba's Cerro Negro fluorspar reference stays separate from the Santa Cruz gold and silver mine.
- The [operator's project centre, p. 14](https://panamericansilver.com/wp-content/uploads/2022/04/Manantial-Espejo-Technical-Report.pdf#page=14) does not choose between the two Manantial Espejo references 585 and 11179. A vein-scale sample map would be more useful.

## Can we tell when an overprint happened?

At [Cerro Moro](https://syntaxswine.github.io/mineral-globe/#registers/terrace/deposits/559) the deposit list repeats chalcopyrite. Counting that repetition as two generations would be a mistake. In [Diego Martín Guido's 2002 thesis, pp. 146–150](https://api.naturalis.fcnym.unlp.edu.ar/server/api/core/bitstreams/cf8f699c-27ff-4862-a957-8ee07a63ea4a/content#page=163), textures supply the sequence.

1. Escondida's first breccia contains wall-rock fragments in fine quartz.
2. The second pulse includes gray veinlets. Porous quartz of pulse three cuts the first breccia. Bands of two and three occur together locally, so a clean time break between those two is uncertain.
3. Guido relates stronger oxidation and secondary enrichment to porosity. Later comb quartz cuts earlier pulses. The author describes this amethyst-bearing pulse as barren.

Test this explanation by comparing porous and compact portions of the same band in fresh material and near a weathering front. Record crosscutting relations, relict sulfides, replacement rims and primary inclusion trails in the *same section*. The [18 relationships](Vugg-Terrace-growth.csv) include interpretations and one overlap. They cannot assign a particular fluid to pulse three.

[Table 4-18, printed p. 168](https://api.naturalis.fcnym.unlp.edu.ar/server/api/core/bitstreams/cf8f699c-27ff-4862-a957-8ee07a63ea4a/content#page=185) gives quartz microthermometry. Keep [24 data rows](Vugg-Terrace-inclusions.csv) distinct from individual inclusions. The line numbers count PDF layout lines. The Bajo Leonardo mode continues on line 30. A plus sign joins two reported values, parentheses remain as printed, blanks stay blank. No sum of summary and selected rows. Guido reports 14 ice-melting measurements and 12 eutectic temperatures. The table has 12 lines with ice melts and 11 with salinity. The printed n values and the prose do not justify manufacturing individual pairs.

- Use positive ice depression d in °C. Independently calculate NaCl equivalent in wt% as 1.78d − 0.0442d² + 0.000557d³, following [Bodnar's equation as reproduced in ODP 158, chapter 13, equation 1](https://www-odp.tamu.edu/publications/158_SR/VOLUME/CHAP_13.PDF#page=4).
- At −2.5 °C, Michelle and Del Dique 2 have 4.074 wt% and 3 Lomas has 4.153 wt%. The equation gives 4.182453. The caption credits FLINCOR 1-2-1. The prose range of 3.87–4.96 agrees after rounding with the separate equation at −2.3 and −3 °C. Raw precision and settings are unknown. Keep the printed results. These are equivalent salinities, with no direct dissolved-element assays.
- [Schalamuk and colleagues, 1999, pp. 1215–1216](https://sedici.unlp.edu.ar/bitstream/handle/10915/133092/Documento_completo.pdf-PDFA.pdf?sequence=1#page=5) report primary two-phase inclusions in María vein sphalerite homogenizing to liquid at 140–197 °C. The 12.28 wt% maximum has no individual temperature pairing. The lower 0.35–6.54% interval does not have an explicit unique host in its sentence. The [range ledger](Vugg-Terrace-observations.csv) separates these claims. [Echeveste and colleagues, 2016, Figs. 3–4](https://revista.geologica.org.ar/raga/article/download/301/417/1215#page=6) give additional replacement textures at district scale.

### A deliberately incomplete water balance

[Water ledger](Vugg-Terrace-waters.csv) · SIGAM thermal manifestations, layer e2.5M, 233 rows at 209 distinct positions. These include 194 wells, 37 springs, one bubbling pool and a reservoir. Blank dates remain unknown. Use objectid, sample ID, area and the row's referencia to trace a measurement. The precise point comes from the shapefile. Its GeoJSON counterpart may be rounded.

Convert the reported mg/L to meq/L by division. For Na, K, Ca and Mg use 22.9898, 39.0983, 40.078/2 and 24.305/2. For Cl, sulfate and bicarbonate use 35.45, 96.06/2 and 61.0168. Use 60.0089/2 for carbonate only when supplied. Calculate 100 × (positive − negative)/(positive + negative). First omit carbonate everywhere, then test the rows that report it. Do not assume carbonate is zero elsewhere.

Of 201 usable seven-ion balances, 178 fall within ±5% and 23 outside. The 32 without a balance include seven with Mg of −0.1 and all other required values present. No substitution for negatives, possible reporting limits or blanks. Keep reported zeros. Of 39 balances with measured carbonate fields, 15 move into the band. [Dique, object 183](https://syntaxswine.github.io/mineral-globe/#registers/terrace/waters/183) goes from +16.03% to −1.81%. This is a sensitivity test. Other dissolved species, analytical uncertainties and unverified trace-field units preclude using it as certification or as a precursor recipe.

### Return to Bukuka

[Ontoev, 1964, Fig. 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) ties solid bismuthinite 3/56 to pit 18. [Pages 144–145](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=11) describe second-generation galena in steep veins and also the pit 18 stockwork, associated with quartz II, wolframite, sphalerite II and other minerals. The author gives upper values of 7.61% Bi and 3.44% Ag for this galena generation. Neither maximum is allocated to pit 18 or necessarily to the same grain. Proposed solid inclusions are not trapped brine.

[Dobrovolskaya et al., 1973, bibliography](https://www.fmm.ru/images/e/ea/TMM_1973_22_Dobrovolskaya_et_al.pdf#page=10) leads back to Ontoev, Nissenbaum and Organova on Bi and Ag in Bukuka galena, Geokhimiya 1960 no. 5. Look for the original sample table and collection descriptions. The 2019 sample Buk-4 still needs a field number, label or traverse linking it to pit 18. No new linkage is asserted.

## Replay

The [source ledger](Vugg-Terrace-sources.csv) records URLs, byte lengths and SHA-256 for 121 files. The [page ledger](Vugg-Terrace-pages.csv) hashes UTF-8, whitespace-collapsed Poppler layout text. IGN and SEGEMAR comparisons use both GeoJSON and zipped shapefile downloads. All five layers pass geometry and field checks allowing numeric rounding, padded blanks and a shorter matching DBF prefix. Use the longer GeoJSON text. An export pair can share upstream errors.

From [source/occurrences](source/occurrences), run `python terrace.py` for a saved-table check and `node check_terrace.cjs` for all reader routes, the index stream, salinity equation and charge calculations. For a source replay restore exact matching snapshots under their listed paths, then use `python terrace.py --sources`. Live services change. Preserve any new edition separately. This path needs Poppler on PATH, lxml, openpyxl, pyogrio, Shapely, pyproj and the globe's survey dependencies. The reviewed facts are provided separately from source documents. The simulator was not changed.
