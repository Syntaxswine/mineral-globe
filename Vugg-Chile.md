# Chile · can a precise point identify the wrong pit?

[Open the Chile survey](https://syntaxswine.github.io/mineral-globe/#chile) · [Faena 140010](https://syntaxswine.github.io/mineral-globe/#chile/FAENA-140010) · [Follow the quartz](https://syntaxswine.github.io/mineral-globe/#chile/escondida) · [Compare figure marks](https://syntaxswine.github.io/mineral-globe/#chile/plot)

## From 37,635 facilities to 11,234 mapped records

[SERNAGEOMIN, Instalaciones WGS84 layer 2](https://arcgisawa.sernageomin.cl/server/rest/services/Instalaciones_WGS84/FeatureServer/2) gives each installation an ID, a parent operation (faena), separate status fields, materials and two coordinate representations. This snapshot carries GIS date 2026-07-20 and synchronization lot `20260720_174202`. These are GIS metadata. They do not date mining, closure or field surveys.

The [decision register](Vugg-Chile-installations.csv) preserves all 17,098 candidates under 11,836 parent IDs. Start with the installation ID and use the file and OBJECTID to find the exact feature. The [source register](Vugg-regional-sources.csv) lists 18 inputs under `chile/` with request URLs, byte lengths and SHA-256 digests. The count, ID lists, type summary, layer schema and nine data requests allow a second check for omissions. We request named fields, omitting owner contact and tax information. The service can change. If a hash differs, keep the new snapshot separate.

| Installation type | Mapped | Interpretation |
|---|---:|---|
| MINA SUBTERRANEA | 7,799 | Underground installation |
| MINA RAJO ABIERTO | 3,389 | Open pit |
| CANTERA | 34 | Quarry |
| MINA - LAVADERO | 12 | Placer working |
| BOCA MINA, LAVADERO | 0 | Entrance or washing location alone is insufficient |

The records occupy 10,987 distinct coordinates under 8,496 parent IDs. At 221 positions multiple installations coincide. A faena can span several workings. We preserve the separate IDs and make no automatic merges with earlier inventories. Chile now has 14,729 public records across six sources, with no estimate of completeness. A listed mineral or material need never have been sold. The globe shows the original Spanish and searchable English terms. Bare numeric searches of eight or more digits require a whole number. This keeps a search for withheld MRDS 10400137 from returning Chilean CLM-410400137 by suffix.

The installation status and parent flag answer different questions. **5,856 abandoned installations have a parent marked S**, and five entries marked ACTIVA have a parent marked N. The directory preserves both fields. An abandoned mine remains useful historical evidence.

### What the filter leaves out

Each held row receives the first applicable reason in [decision()](source/occurrences/chile.py). Among 5,864 held records are 3,011 deleted entries, 911 possible access points or components, 726 under project review, 700 commune conflicts, 249 proposed works and 175 ambiguous installation names. A name filter can hold a real working, especially one named for a shaft. The 911 are a useful review queue. Compare the original name and parent operation with a working plan before promoting one. Blank site IDs keep held rows off the globe.

Ñuble has no candidate under these six types. All 14 Aysén records have the Argentine transformation described below. Neither result establishes absence of mining. The largest mapped groups are Coquimbo (4,206), Atacama (3,636) and Valparaíso (1,459). Copper dominates the filtered register (9,053). Quarry coverage is thin.

### Does an access point identify a working?

[Review the 911 components](https://syntaxswine.github.io/mineral-globe/#chile/access) in the [access register](Vugg-Chile-access.csv). Under the [survey service](https://arcgisawa.sernageomin.cl/server/rest/services/Instalaciones_WGS84/FeatureServer/2), the 911 installations belong to 528 operation IDs. Compare only on `id_faena`. 481 have a mapped sibling under that key, 20 at exactly the same coordinates. The other 430 span 254 operations with no mapped sibling here. Shared management and even identical coordinates cannot identify an individual opening.

Eight names suggest a possible open pit or quarry despite an access or component term such as *Pozo* or *Portal*. These words could also occur in place names. Start with the two Pudahuel pumicite leads, 1312400028 and 1312400042. Seek an explicit extraction classification or a plan showing the working and access separately. All 911 stay outside the plotted count.

### Replaying the grid

| ArcGIS operation suffix | EPSG operation | Rows | Nominal operation accuracy |
|---|---:|---:|---:|
| PSAD56 15 | 6971 | 1,904 | 17 m |
| PSAD56 16 | 6972 | 14,747 | 17 m |
| PSAD56 17 | 6973 | 413 | 17 m |
| SAD69 19 | 6976 | 1 | 7 m |
| SAD69 20 | 6977 | 19 | 6 m |
| SAD69 2 | 1865 | 14 | 9 m |

1. Preserve both source ordinates, UTM zone and datum. Unproject PSAD56 18S or 19S (EPSG 24878 or 24879) or SAD69 18S or 19S (29188 or 29189). Apply the **named** operation from the source to geodetic latitude and longitude.
2. Compare to the WGS84 point by ellipsoidal distance. Every replay is within 0.001 m. The reverse check starts from the published WGS84 point and requires the recovered grid to agree within 0.02 m. These tolerances test arithmetic. They say nothing about how well the original point locates a working.
3. [EPSG 1865](https://epsg.io/1865) applies to mainland Argentina. All 14 uses reproduce numerically. Three rows are already deleted and the other 11 are held for datum review. Do not substitute a different operation by proximity.
4. Transform to EPSG 5360 and require strict containment in one of 345 valid polygons from [SUBDERE, DPA 2023](https://ide.subdere.gov.cl/descargas/SHP/Limite_DPA_03082023.rar), member `DPA_2023/COMUNAS/COMUNAS_v1`. Compare normalized region and commune. One explicit alias admits Llayllay / Llaillay only in [commune 05703](https://www.subdere.gov.cl/divisi%C3%B3n-administrativa-de-chile/gobierno-regional-de-valpara%C3%ADso/provincia-de-san-felipe-de-aconca-4). Keep the original label.
5. The coarser world map flags [ten exceptions](Vugg-point-review.csv) among mapped CLM records, five unmatched and five with another label. The national labels remain visible. [413 records](Vugg-footprint-points.csv) lie inside 147 [Tang & Werner v2](https://doi.org/10.5281/zenodo.7894216) land footprints. Containment alone cannot resolve identity.

## Where is Escondida Norte?

The two open pits in faena 140010 share a datum and UTM zone. The [grid comparison](Vugg-Chile-pits.csv) tests a geological description against the coordinates.

| Installation | OBJECTID | PSAD56 19S E | N | Decision |
|---|---:|---:|---:|---|
| 210100070 · main | 29919 | 494025 | 7316260 | Mapped installation |
| 2000003045 · Norte | 1150 | 493279 | 7315925 | Held |

The grid delta is −746 m east and −335 m north. After transformation the geodesic is 818.1 m at azimuth 245.8°. [Williams 2003, first paragraph](https://repositorio.sernageomin.cl/server/api/core/bitstreams/ec8ac4bc-c14e-4c51-a2c2-9f27af930059/content#page=1) places the Norte deposit about 5 km north of the mine. Both supplied points sit within TW-7054. The adjacent TW-7053 contains Zaldívar installation 210100489. We cannot assign a footprint to Norte by moving up the map. A shared administrative point, transcription error or differing reference features remain possible.

Follow-up leads include [BHP 2015, concessions map](https://www.bhp.com/-/media/bhp/documents/investors/news/2015/150825_bhpbillitonresultsyearended30june2015.pdf?hash=E40104DB45FF08F71FF09FB9F6F20C1C&la=en#page=65), [the operator’s 2023 report, figures 7-3 and 12-2](https://www.sec.gov/Archives/edgar/data/811809/000119312523228105/d430164dex961.pdf#page=138) and [Chile’s environmental file 3606](https://seia.sea.gob.cl/expediente/ficha/fichaPrincipal.php?id_expediente=3606). We could identify the maps in indexed material but could not retrieve the original operator PDFs for a grid fit. Seek dated pit outlines with labeled survey control and a tie to installation 2000003045. An independently located pit would be a separate observation until that tie is verified.

## What the quartz records

[Riveros et al. 2015, pp. 215–218](https://repositorio.sernageomin.cl/server/api/core/bitstreams/b3c9d2c0-778c-4c34-8c89-ecb0b12fa20d/content#page=1) describe 120 samples from outcrop and drill core in the central mine area. The paper reports 20 double-polished sections, SEM cathodoluminescence imaging, microthermometry of 143 inclusions on a Linkam THMS600, and LA-ICP-MS on 80 inclusions using a 213 nm laser and Agilent 7500cs at the Natural History Museum in London. These totals cannot be added to recover a count of distinct inclusions. We lack the individual assay rows, sample locations and a pit assignment.

- [Growth](Vugg-Chile-growth.csv) retains four directed relationships from §§3.1 and 4.2. Q2 overgrows Q1. Q3 fills fractures in the older quartz and spaces left by dissolution. Molybdenite-rich veins cut Cu–Fe sulfide veins. Shared boundaries with Q3 do not order sulfide growth. The authors’ cooling and pulse interpretation remains distinct.
- [Chemistry](Vugg-Chile-fluids.csv) retains 21 reported concentrations and two Mo detection flags for five fluid populations. Host assignments come from §3.2 and chemical values from §3.3. IF35-85A in transitional veins contains 0.17% Mo while early veins are below detection. IF35-85B has no detected Mo. Blank numerical fields remain blank. Percent to ppm assumes a common mass basis. Preserve the original units for any comparison.
- [Plot marks](Vugg-Chile-plots.csv) record eight black lines on linear axes in figures 1 and 2 and 24 red or black lines on logarithmic axes in figure 3. Read the embedded rasters at native width. With horizontal pixel x from the left, interpolate v = v₀ + (x − x₀)(v₁ − v₀)/(x₁ − x₀). For log axes report 10^v. Recompute at x ± 2 to see sensitivity to placement. Extra digits support reproduction only.

For Cu, the prose gives vapor IF90 at 1% and brine IF20H at 0.7%. The red lines give roughly 10,519 and 7,667 ppm. The black lines give roughly 754 and 5,245 ppm, reversing their ranking. The caption does not define both statistics. Do not select a mean, infer a partition coefficient or substitute a plotted line for a measured starting broth. The next discriminating evidence would be a legend defining the statistics or a sample-level table linking growth zones to individual inclusions.

## Reproduction

From `source/occurrences`, [chile.py](source/occurrences/chile.py) screens the 18 registered inputs with the existing atlas dependencies, including pyproj, pyogrio, Shapely, NumPy and pypdfium2. Use a libarchive tar with RAR5 support to read the DPA archive. [escondida.py](source/occurrences/escondida.py) checks the sequence of printed values and units against PDF text. The geological reading and graphical axis choices are human-reviewable interpretations. The source PDFs and survey files stay upstream.

Run `python check_workings.py` against the public build and `python check_workings.py --sources` with the source files restored. [check_chile.py](source/occurrences/check_chile.py) reverses the grid conversion, indexes points against polygons in the opposite direction, verifies the two neighboring footprints and checks for vertical lines of the selected color in each raster row. These tests catch transcription and arithmetic errors. They cannot identify a statistical convention or resolve geological provenance.
