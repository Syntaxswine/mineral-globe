# Four deposit inventories and the Ianapera host question

[Open the globe](https://syntaxswine.github.io/mineral-globe/#vohy) · [Country coverage](https://syntaxswine.github.io/mineral-globe/#registers/vohy/countries/MZ) · [Compare editions](https://syntaxswine.github.io/mineral-globe/#registers/vohy/pairs/MRd003) · [Inspect Ianapera](https://syntaxswine.github.io/mineral-globe/#registers/vohy/gas/EQ9-13)

## What the markers mean

These are optional historical survey rows. Deposits, projects, district centres and working mines can share a name or a position. The layers preserve each source separately. They add **3,701 mapped references** across 76 country or territory codes. A further 133 stay in the reader. The core inventory still has 781,907 records.

| Source and control | Listed | Mapped | Held |
| --- | ---: | ---: | ---: |
| [Africa deposits](https://syntaxswine.github.io/mineral-globe/#afdeposits) · attribute and geometry replay against service | 1,190 | 1,161 | 29 |
| [Africa exploration](https://syntaxswine.github.io/mineral-globe/#afprojects) · project and owner fields | 1,093 | 1,078 | 15 |
| [Africa and Middle East](https://syntaxswine.github.io/mineral-globe/#ofre) · printed Table 2 | 1,084 | 1,023 | 61 |
| [Asia Pacific](https://syntaxswine.github.io/mineral-globe/#ofrc) · geometry and row bytes | 467 | 439 | 28 |
| Total | 3,834 | 3,701 | 133 |

**Where to look next.** [Country totals](Vugg-Vohy-countries.csv) group 80 geographic codes and one regional label. Bangladesh, Gambia, Somalia and Western Sahara have only held rows in these extracts. Seven rows described as Korean Peninsula stay under XX. No country is inferred from the coordinates. The [status of each row](Vugg-Vohy-sites.csv) and [boundary exceptions](Vugg-Vohy-borders.csv) capture the gaps. The Asia Pacific extract has no Russian rows. It provides no new link between Bukuka pit 18 and the 2019 samples.

The [nearby reference file](Vugg-Vohy-near.csv) lists 3,054 pairs involving 1,781 survey rows and 1,721 distinct core record IDs. The other **1,920 mapped survey rows** have no core position within 1 km. South Africa contributes 199 of these leads, China 133 and Tanzania 105. Duplicate survey editions can contribute twice. Search uses unit vectors for candidate retrieval and the WGS84 inverse geodesic for the inclusive 1,000 m test, before rounding. The baseline is the decoded primary rows of the public mines payload in [provenance](provenance.json), excluding extra locations and optional layers. A district reference can be many kilometres from its workings. Neither distance class establishes a new operation.

## How to follow a USGS record

* [Padilla and colleagues, 2021](https://doi.org/10.5066/P97EQWXP) supplies AFR_Mineral_Deposits and AFR_Mineral_Exploration. [Fields](Vugg-Vohy-fields.csv) come from the FileGDB definitions. [Original attributes](Vugg-Vohy-africa.csv) retain the object number, all eight commodity slots, location notes, coordinates in the decimal fields, project details and deterministic hashes of the uncleaned fields. Geometry supplies the map coordinate. The ScienceBase MD5 and size agree with the local ZIP. The [published map](https://pubs.usgs.gov/publication/ofr20241041/full) and [service layer 55](https://services3.arcgis.com/0OPQIK59PJJqLK0A/ArcGIS/rest/services/Africa_Mineral_Deposits/FeatureServer/55) are another delivery of the compilation. All 1,190 deposit features matched the service in every attribute and both coordinates. That checks transcription, without adding independent field evidence. The underlying World Minerals Exploration Database is unpublished.
* [Taylor and colleagues, 2009](https://pubs.usgs.gov/of/2005/1294/e/OF05-1294-E.pdf#page=143) supplies E0001–E1084. Each printed row on PDF pages 143–178 has a matching country and name on the facing reference block 36 pages later. Two Central African Republic country labels run into the name column and are split at the end of the country name. [Page addresses](Vugg-Vohy-paper.csv) preserve row number, vertical position in points on the rotated page, reference locator and a hash of the joined citation words. There are 150 empty citation cells. Poppler independently reproduced the coordinate sequence.
* [Open-File Report 2005-1294-C](https://pubs.usgs.gov/of/2005/1294/c/index.htm) supplies C001–C467 in shapefile order. [Row evidence](Vugg-Vohy-asia.csv) includes the deposit type, source citation and byte offsets from file start. Each DBF field was read again by width, each SHP point by SHX address. The two readings agree with GDAL and the point coordinates agree with the decimal fields.

**Two separate location checks.** Natural Earth 1:10m map units identify 125 exceptions. Of those, 69 lack an interior hit, 42 have a different country, seven fall within an unlisted unit and seven have regional source labels. The two Africa GIS layers also require agreement with the release's political polygons and at most 100 m between geometry and coordinate fields. Six fail the first test and seven exceed that distance. The tests overlap. The resulting 133 held records include offshore locations and cartographic boundary differences. No automatic moves were made. Manono-Kitolo (DZd034) is filed under DR Congo and Zaccar (CDd046) under Algeria by the actual country fields and both polygon checks. The ID prefixes disagree. One older Côte d’Ivoire spelling in CId001 has a stray control character, preserved in the CSV and normalized for display.

**Reported activity.** Of 1,093 project rows, 776 say Exploration and only three have exactly the status Production. Two others say Production - Inactive. The [Production layer](https://syntaxswine.github.io/mineral-globe/#afproduction) shows Tongon and Kroondal. [Sissingué](https://syntaxswine.github.io/mineral-globe/#registers/vohy/sites/CIx018) is filed in Côte d’Ivoire and falls there in the original polygons, but falls in Mali in the comparison layer. A mine plan and a dated border survey would help. The Project Active field cannot establish the date of first production. No marker certifies present activity.

### Sissingué · where does the point fall?

The [2015 technical report](https://perseusmining.com/wp-content/uploads/2021/09/20150925_Sissingue_NI43-101.pdf#page=55) distinguishes a project centre from the village and the project site. The collar survey on PDF 93 and the JORC commentary on PDF 395 give WGS84 / UTM zone 29N. Projecting the unedited USGS geometry with longitude first gives **808,424.89 m E, 1,154,530.62 m N**. The northing falls within the 120 m infill interval on PDF 341, but matching a northing alone does not locate a hole.

The [2014 resource model, Table 11.1](https://perseusmining.com/wp-content/uploads/2021/09/20150925_Sissingue_NI43-101.pdf#page=382) extends from 805,847 to 807,547 m E and 1,152,819 to 1,155,849 m N. The GIS point lies **877.89 m east** of that block model. Its rectangle includes some waste for pit optimization and cannot determine the concession or national boundary. Preserve the location conflict pending a georeferenced boundary and a surveyed working. [Calculation, page addresses and SHA-256](Vugg-Vohy-sissingue.csv).

## A longitude sign can move a mine across a continent

For Africa deposit records citing the Open-File Report, subtracting 2,084 from the USGS MRData ID yields 943 unique, in-range, one-based Table 2 ordinals. The 41 other OFR citations also mention PP1802 and fall outside the test range. This offset is an empirical hypothesis. [The comparison file](Vugg-Vohy-pairs.csv) retains both keys. Lowercase NFKD forms with only ASCII letters and digits left give 785 equal names, 152 prefix matches and six different names. There are 38 separations over 1 km. Treat each as a question about edition lineage, even when the names match.

* [Akjoujt Tailings Project](https://syntaxswine.github.io/mineral-globe/#registers/vohy/pairs/MRd003) moves 3,057.95 km between the two points. At the same latitude the printed longitude is positive and the GIS longitude negative. Reversing only the printed sign brings this pair and the Moroccan Timerhdoudine and Tourtite pairs within 100 m. The screen requires an original distance over 1 km. No signs were edited.
* [Asmera Nippon](https://syntaxswine.github.io/mineral-globe/#registers/vohy/pairs/ERd001) is the one change of country label in the 943 candidates. Ethiopia becomes Eritrea with a 26.90 km shift. [Kivu](https://syntaxswine.github.io/mineral-globe/#registers/vohy/pairs/CDd056) keeps the country label, but its printed point is in South Africa.
* [Pebane](https://syntaxswine.github.io/mineral-globe/#registers/vohy/pairs/MGd039) appears as E0399 on [PDF page 154, row 21](https://pubs.usgs.gov/of/2005/1294/e/OF05-1294-E.pdf#page=154) and as MGd039, object 382. Both country labels say Madagascar. The two positions are 4.83 km apart and neither hits a Natural Earth land interior. The GIS division gives Zambezia and its own polygon points to Mozambique. The [district profile, PDF 43](https://biblioteca.biofund.org.mz/wp-content/uploads/2019/01/1547470961-Perfil_Pebane.pdf#page=43) places Quichanga in Pebane. Section 3.7.7 on PDF 66 describes mineral resources at Moebase. A [2023 government report](https://www.mozambiquehighcommission.org.uk/zambezia-exports-372-000-tons-of-ilmenite.html) describes Tazetta Resources extracting ilmenite and zircon in Quichanga since March 2019. Linking a specific operation requires a surveyed project footprint, concession or plan.

## Mozambique's provincial evidence

The [2021 artisanal census](https://inami.gov.mz/wp-content/uploads/2024/07/Censo-de-Mineradores-Artesanais-de-Mocambique-Outubro-2022.pdf#page=17) counts *focos*, or extraction sites. [The ten province rows](Vugg-Vohy-census.csv) are aggregate observations. Neither subtracting atlas points from these figures nor placing them at province centres would recover missing sites.

* PDF 11 gives 583 inactive in the summary. Table 3.1 on PDF 17 and the provincial sum give **585 inactive**, with 1,577 active and 2,162 total.
* Table 3.3 on PDF 18 prints **295** for clay. Adding the provincial entries gives **297** and agrees with Table 3.2. The seven commodity totals recomputed from the provinces sum to 1,577. The provincial sums also match each province's reported active total.
* Tables 3.3 and 3.4 show 483 gold sites, 240 primary and 243 secondary. [Tete](https://syntaxswine.github.io/mineral-globe/#registers/vohy/census/P5) accounts for 155, split 61 and 94. Zambézia accounts for all 14 tantalite entries. The CSV preserves the printed dashes and leaves missing primary and secondary fields empty. The next useful source would be the field register with locality identifiers.

## Ianapera, southwestern Madagascar

[Andrianjakavah Prosper Rakotovao, Toulouse, 2009](https://utheme.utoulouse.fr/files/original/6367583731e5f662af6523362dee1eeb03a07080.pdf#page=137) describes separate workings and shows them in Figure 3-1b. The 1989 Grand working and the 1991 Benato shaft remain district references. On PDF 138 the two symbols are roughly 12 scale bars apart, though the written history describes a few hundred metres from the original discovery. These landmarks need not denote the same origin. The reader uses approximate relative positions only. For a visual replay, render the page crop (48,45)–(550,636) pt at 1.38 pixels per point. In that crop the symbols are near (562,129) and (495,462) px and the 100 m segment runs about 28 px. Neither EQ9 nor S2 can be assigned to a pit from this figure.

[Six relative growth observations](Vugg-Vohy-growth.csv) on PDF 146 and 191 are separate statements. Veins cut host rocks, alteration minerals replace earlier phases and green emerald overgrows a colourless beryl core in type 1. The author also reports quartz inside phenakite and quartz overgrowths around some phenakites. The rim observation cannot place all quartz after phenakite.

### What changed between the two Raman tables

[Table 4-3, PDF 193](https://utheme.utoulouse.fr/files/original/6367583731e5f662af6523362dee1eeb03a07080.pdf#page=193) gives 23 EQ9 numbers on two faces and 15 S2 numbers. [Rows](Vugg-Vohy-gas.csv) preserve face, asterisk, sample and vertical position. [Cells](Vugg-Vohy-cells.csv) preserve the four reported gas columns, including inequalities, zeroes, non-detections and 15 empty S2 nitrogen cells. Of 152 positions, 137 contain an entry. All 38 rows were independently re-read in Poppler layout order.

[Salvi and colleagues, 2017](https://doi.org/10.3749/canmin.1700017) report Raman measurements in Table 5. The comparison uses the [existing transcription](Vugg-Vohy-2017.csv) and checks all 100 fields against the [Ianapera extract from the chemistry register](Vugg-Vohy-register.csv). The 2017 prose and table were consulted online. The recorded hash for that input covers the transcription. The publisher PDF is not archived here.

* **22 candidate pairs** share the sample code and inclusion number including any asterisk. Seventeen are EQ9 and five are S2. Changing the decimal comma, normalizing 0,0 to 0 and reading non detecte as nd gives 83 agreements out of 88 comparisons. The other five are blank N₂ fields in the thesis and nd in the paper. No detection limit is assumed. These are possible repeated observations, so counting them as independent assays would overstate support.
* **16 thesis rows** have no numbered counterpart in the transcription. Six are EQ9 and ten S2. The paper's three Tur1 readings have no row in this thesis table. The [S2 comparison](https://syntaxswine.github.io/mineral-globe/#registers/vohy/gas/S2-4) leaves its earlier table host unassigned.
* **The EQ9 host is disputed.** The [sample list on PDF 188](https://utheme.utoulouse.fr/files/original/6367583731e5f662af6523362dee1eeb03a07080.pdf#page=188) places EQ9 with quartz. The thesis discussion on PDF 192 refers generally to emeralds. The 2017 Raman discussion immediately before printed page 635 explicitly describes EQ9 as distal emerald. The legacy view retains the published attribution with a warning on each affected record. A labelled wafer, photomicrograph or laboratory spectrum log could resolve the host.
* [EQ9 numbers 13 and 14](https://syntaxswine.github.io/mineral-globe/#registers/vohy/gas/EQ9-13) preserve 0.06 and 0.05 mol% H₂S. Both conflict with the strict less-than 0.05 in the article prose and in the thesis discussion on PDF 192. These volatile proportions describe a carbonic phase. They cannot validate an aqueous precursor concentration. No Vugg inputs or simulator code changed.

## Replay and provenance

The [source register](Vugg-Vohy-sources.csv) records URLs, byte counts and SHA-256 values. The [page register](Vugg-Vohy-pages.csv) records whitespace-normalized text and grayscale raster fingerprints for 104 PDF pages. Online services can change. Compare file digests before replay. Raster fingerprints depend on the MuPDF version.

From `source/occurrences`, use the repository Python environment with PyMuPDF, pyogrio, shapely, pyproj, lxml, NumPy, SciPy and Poppler on PATH. The cache is local. Put the ZIP geodatabase and Natural Earth units alongside the scripts. Save afdb22.json as `atlas36/vohy58/catalog.json`. Save the Sissingué report listed in the supplemental calculation as `atlas36/vohy58/siss.pdf`. Store the first eight source rows in `atlas36/vohy58` except toulouse.pdf, which reuses `atlas36/bary57`. Beside each of those eight files put the recorded URL in a file with the extra suffix `.url`. The [review row](Vugg-Vohy-review.csv), transcription and 100-field register extract are bundled. When the complete local exports are present the script also compares them to these extracts.

```sh
python vohy.py
python vohy.py --sources --second
node check_vohy.cjs
node check_vohy.cjs --browser
```

The first check replays derived tables and the reader payload from the published CSVs. The second compares the originals and core geometry, then checks the two printed tables with Poppler. Regeneration requires explicitly adding `--write` to the source run. The browser test uses Playwright with a Chromium installation, or set CHANNEL to msedge. It exercises all six map filters, narrow and wide layouts, five types of nearby links and the study-to-thesis route. The release manifest pins the CSVs and JSON under `vohy_audits`.
