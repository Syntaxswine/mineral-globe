# What can a lake outline or a mineral inclusion establish?

[Pulau Ubin on the globe](https://syntaxswine.github.io/mineral-globe/#mine/SNG-11) · [Compare the quartz gases](https://syntaxswine.github.io/mineral-globe/#registers/chita/lugokan) · [Bukuka archive](https://syntaxswine.github.io/mineral-globe/#registers/chita/archive)

[16 source fingerprints](Vugg-Straits-sources.csv) · [26 observations, limits and page fingerprints](Vugg-Straits-evidence.csv) · [Independent replay](source/occurrences/check_straits.py)

## Singapore · a history of different endings

The [14 references](Vugg-Straits-quarries.csv) point into present landscapes. The [features register](Vugg-Straits-features.csv) also keeps five rejected or unresolved positions. Singapore now has 17 records by source label, including the original three GeoNames records. The count includes overlapping accounts. It cannot tell us how many operators or excavations there were.

| Globe records | What the source permits |
| --- | --- |
| SNG-2, 3, 4 | [Scenic Quarries, stops 2–4](https://isomer-user-content.by.gov.sg/87/3a118cd7-48b1-4b99-93e7-93c1cf68dbcc/Scenic%20Quarries%20NParks%20Self-guided%20Tour.pdf) identifies Little Guilin, Poh Kim and Sin Seng. The guide names Poh Kim Granite Quarry. Stone remains the broader label at Little Guilin and Sin Seng. The [Rifle Range history](https://www.nparks.gov.sg/visit/parks/rifle-range-nature-park/history) supports the former working. The wetland covers only part of the park. |
| SNG-5, 7, 8 | [Bukit Timah, printed pp. 61–62](https://www.roots.gov.sg/-/media/Roots/Files/bukit-timah-heritage-trail/2018-refresh/nhb_bukittimah_trail-booklet_web.pdf#page=65) describes rainwater filling Hindhede and Singapore quarries. Dairy Farm was filled in after closure in the 1970s. Its modern reference is the meadow. |
| SNG-11 | [Pekan on the heritage trail](https://www.roots.gov.sg/-/media/Roots/Images/landmarks/ubin-experience-tour/Ubin-Experience-Self-Guided-Tour.pdf#page=2) opened as Municipal Quarry No. 1 in 1947. [NHB](https://www.roots.gov.sg/places/places-landing/Places/landmarks/pulau-ubin-heritage-trail/pekan-quarry) dates closure to 1970. [NParks](https://pulau-ubin.nparks.gov.sg/biodiversity/placesofinterest/quarries-of-pulau-ubin/) records the former name Ho Man Choo. The broader island history goes back further. |
| SNG-12 through 15 | [Ketam, Kekek, Ubin and Balai](https://isomer-user-content.by.gov.sg/324/05e72f0a-4491-40cb-a25a-7b9c6ddd8d22/PulauUbin_Mapboard%20Sign_20181023_Final_Outlined.pdf) are labelled on the island map. Aik Hwa operated from 1964 to 1999 according to NParks. Those dates apply to the company. Granite is the island industry context for the map-only entries. |
| SNG-21, 22 | [Tampines, printed pp. 34–36](https://www.roots.gov.sg/-/media/Roots/Files/tampines-heritage-trail/nhb_tampines_trail-booklet.pdf#page=20) distinguishes Bedok Reservoir from the rain-filled Avenue 10 pit. Both were sand excavations. The approximate depth of the latter is reported indirectly. |
| SNG-31 | Seng Chew agrees in name between the mapped lake and GeoNames. Its product remains blank. |

The [five offsets](Vugg-Straits-offsets.csv) compare WGS84 reference positions. The heritage stop for Pekan lies 199.2 m from the lake reference. Gammon and Seng Chew are 311.0 and 32.3 m from their respective landscape points. The two generically named features tested against Seng Kee lack a name link. A sand stockpile and a company address also fail to demonstrate extraction. No coordinates were replaced or records merged.

### Balai and Petai

[Open the eastern pair](https://syntaxswine.github.io/mineral-globe/#mine/SNG-15). The [NParks map](https://isomer-user-content.by.gov.sg/324/05e72f0a-4491-40cb-a25a-7b9c6ddd8d22/PulauUbin_Mapboard%20Sign_20181023_Final_Outlined.pdf) shows one connected water tint under the Balai label. Two separate modern mapped water polygons have a minimum edge separation of **106.2 m**. Could the map be offset?

1. Render the park map with Poppler at 36 dpi. Flood-fill four-connected pixels of RGB 204, 230, 232 from five fixed seeds. One eastern component reaches both lobes.
2. Fit a translation, rotation and uniform scale from the four western tint centres to the corresponding polygon centroids in SVY21 / Singapore TM (EPSG:3414). The fit gives 3.13845 m per pixel. Neither eastern outline enters the fit.
3. Leave each western control out in turn. Prediction errors are 6.8, 1.6, 8.2 and 15.1 m for Ketam, Kekek, Ubin and Pekan. These are registration checks on four shapes, without a survey accuracy guarantee.
4. Both withheld centres fall on pixels of the same eastern component. [Inspect the residuals, positions and decisions](Vugg-Straits-Ubin.csv). A generalized symbol could explain the difference. A change in water level, a hydraulic connection and two separately operated quarries are all unproven. Petai remains visible in the diagram only. Seek dated operating plans and surveyed shorelines.

The [source replay](source/occurrences/check_straits.py) also reprojects both eastern centres under every three-control fit. Both land in that same connected component in **all four refits**. The table gives shifts from the four-control prediction, in metres at the full-fit scale. These shifts measure sensitivity to registration choices, not movement of a shoreline.

| Omitted control | Balai shift (m) | Petai shift (m) |
| --- | ---: | ---: |
| Ketam | 5.5 | 4.3 |
| Kekek | 1.2 | 1.0 |
| Ubin | 3.4 | 3.1 |
| Pekan | 24.3 | 20.9 |

The globe uses a point inside each contemporary feature, calculated separately from the centroids in the fit. Areas and gap use the full projected geometry. Only the [display outlines](Vugg-Straits-outlines.csv) are simplified at 6 m and rounded to metres. The coarse country layer misses all five Ubin pins. All five fall inside [island relation 2243165](https://www.openstreetmap.org/relation/2243165/history). The [country report](Vugg-country-coverage.csv) retains the independent 12-point spatial count. No government water polygon was used.

**Geometry credit.** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The adapted Singapore geometry data in the feature, offset, Ubin and outline registers and their embedded copies are available under ODbL 1.0. The [BBBike Singapore extract](https://download.bbbike.org/osm/bbbike/Singapore/Singapore.osm.pbf) has a 2026-12-26 UTC replication timestamp. Its MD5 matched the [accompanying checksum](https://download.bbbike.org/osm/bbbike/Singapore/CHECKSUM.txt). These URLs roll forward. Check the [SHA-256 register](Vugg-Straits-sources.csv) before comparing bytes. Each feature links to its edit history. Park and heritage publications provide separate historical evidence.

## Lugokanskoe · what supplies the time arrow?

[Redin et al. (2020)](https://doi.org/10.15372/RGG2019085) use “Lukoganskoe” in the English title and “Lugokanskoe” in the body. [Copper passport 1215](https://reports.geologyscience.ru/kadastr_view_one.php?id=1215) gives Лугоканское, 1988, А-124 and А-1896. Its position (52.6006° N, 119.7510° E) carries an approximate ±60′ warning. It identifies a deposit in the catalogue. No working, specimen coordinate or operation has been inferred.

[Textures, pp. 184–186](https://sibran.ru/upload/iblock/f29/the_lugokanskoe_au_cu_skarn_deposit_i_xmlns_myobj_urn_articulus_highlight_eastern_transbaikalia_i_mi.pdf#page=11) distinguish earlier skarn alteration from three productive assemblages. Polymetallic sulfides occupy cracks in earlier sulfides. Gold–bismuth mineralization overprints both assemblages. The four analytical groups split that last event by setting. No order is assigned between 3 and 4. This is an external comparison for the [54 assemblage candidates](Vugg-Overprint.md).

| Group | Raman rows in quartz | Microthermometry Σn | Interpretation limit |
| --- | ---: | ---: | --- |
| 1 · gold–pyrite–chalcopyrite–arsenopyrite | 13 | 133 | Primary type III rows 12 and 13 give 86 and 100 vol% N₂. The three primary type II rows give 20.7–26. The early assemblage already contains contrasting gas compositions. |
| 2 · gold–polymetallic | 7 | 74 | All seven report 100 vol% CO₂ with N₂ undetermined. A decline to zero nitrogen cannot be demonstrated. |
| 3 · gold–bismuth in skarn | 2 | 60 | Heating data cover 30 quartz and 30 calcite inclusions. Both Raman rows are quartz. |
| 4 · gold–bismuth in limestone crush zones | 4 | 52 | Two rows report 100 vol% CO₂ and two report 100 vol% H₂O. The other components remain as printed. |

[Methods, p. 176](https://sibran.ru/upload/iblock/f29/the_lugokanskoe_au_cu_skarn_deposit_i_xmlns_myobj_urn_articulus_highlight_eastern_transbaikalia_i_mi.pdf#page=3) identify the Linkam THMSG-600 and Ramanor U-1000 and alpha300R instruments. The paper gives no per-row instrument key. [Table 3, p. 189](https://sibran.ru/upload/iblock/f29/the_lugokanskoe_au_cu_skarn_deposit_i_xmlns_myobj_urn_articulus_highlight_eastern_transbaikalia_i_mi.pdf#page=16) gives [26 gas-phase readings](Vugg-Straits-gas.csv). P means primary and P–S primary–secondary. N.d. means not determined. Traces remain traces. CH₄, NH₃ and H₂S have a separate non-detection note. Numerical fields total 100 in each row without renormalization.

[Table 2, p. 186](https://sibran.ru/upload/iblock/f29/the_lugokanskoe_au_cu_skarn_deposit_i_xmlns_myobj_urn_articulus_highlight_eastern_transbaikalia_i_mi.pdf#page=13) gives [nine grouped heating and freezing records](Vugg-Straits-thermal.csv), covering 319 measurements by the printed n values. No one-to-one match to the Raman rows is supplied. Salt systems are interpretations. Preserve the group 4 table entries “(3.3)6.4–11.7” wt% NaCl equivalent and “–8 to –4(2)” °C alongside the prose readings 3.3–11.7 and –8 to –4(–2). Do not pool them into a single recipe. The most useful next record would be an inclusion identifier shared by spectroscopy, heating and a petrographic image.

## Bukuka · specimen or working?

[Yurgenson (2021)](https://doi.org/10.24930/1681-9004-2021-21-1-90-102) reports 85 veins and stockworks on p. 92. The [auction synopsis](Vugg-Pyrenees.md) gives about 120 veins. Definitions and survey coverage remain uncertain.

- [Figure 6](https://www.lithosphere.ru/jour/article/viewFile/1400/1275#page=7) assigns БК-22 to early wolframite–sulfide–quartz and БК-16 to late fluorite–sulfide–mica–quartz. They are different specimens.
- [Figure 11](https://www.lithosphere.ru/jour/article/viewFile/1400/1275#page=10) gives БК-16-4-2-2 in Russian and БK-16-4-2-2-2 in English. Preserve the different letters and suffixes until an accession list settles them.
- [Figure 14](https://www.lithosphere.ru/jour/article/viewFile/1400/1275#page=11) shows early solid wolframite–hübnerite enclosed in a quartz–muscovite–sulfide aggregate (БК-5-3). The texture gives relative order. It supplies no fluid measurement.

**Pit 18 remains unresolved for Buk-4.** The [bibliography](https://lavrovit.ru/?page_id=66) points to individual workings in Barabanov (1961). [Volume 1](https://sci.ru/disk/file/107430) requires authentication. Its catalogue entry alone cannot place a modern specimen. Seek the pit index, a numbered plan, then the specimen register. The [previous archive evidence](Vugg-Chita.md) ties 3/56 to pit 18 only.

## Replay

Run `python check_straits.py` in [source/occurrences](source/occurrences) for the public tables, passport fields, offsets and exact reconstruction of [the embedded study](Vugg-Straits.json). Run `python check_workings.py` to compare the public mine rows, country counts, flags and manifest.

For original-source replay, supply the exact [listed inputs](Vugg-Straits-sources.csv) under `portal80/` and run `python check_straits.py --sources`. Use Python with pyproj, shapely 2.1+, pyogrio, NumPy, Pillow, lxml, pypdfium2, pdfplumber and Poppler's pdftoppm on PATH. The [importer](source/occurrences/singapore.py) and [checks](source/occurrences/check_straits.py) preserve typed OSM IDs, geometry hashes, PDF row heights and column boundaries. Page fingerprints cover normalized text, not a page image. The regeneration flag `--write` overwrites the study extracts. The original source files are not bundled.
