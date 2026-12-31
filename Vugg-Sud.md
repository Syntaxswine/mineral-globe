# When a band survives moving four mines

[Change the positions](https://syntaxswine.github.io/mineral-globe/#registers/sud/fits/L14-cards) · [Inspect the 1983 symbols](https://syntaxswine.github.io/mineral-globe/#registers/sud/symbols/W47-4) · [Read the inclusion table](https://syntaxswine.github.io/mineral-globe/#registers/sud/groups/QB) · [Inspect quarry water evidence](https://syntaxswine.github.io/mineral-globe/#registers/sud/quarries/ITQ-3483)

## Which of the 54 patterns need a particular locality?

[Replay the gap in Binghi](https://syntaxswine.github.io/mineral-globe/#registers/sud/stress/L45-joint-62861-63090) · [Check the Black Hills](https://syntaxswine.github.io/mineral-globe/#registers/sud/stress/L36-one-138354) · [All 1,598 trials](Vugg-Sud-stress.csv)

The gap is the largest distance between consecutive **projected positions along the newly fitted axis**. It need not equal the distance between the two mines. The existing classifier rejects a gap above the smaller of 44% of span and 72% of the 15 km search radius. The original length, width and minimum count tests still apply.

| Run family | Trials | Result |
| --- | ---: | --- |
| Original fits | 54 | 50 bands and four lines |
| Remove positions shared by eligible lists | 54 | No classification change. 66 shared positions across 14 candidates, counting each window separately. |
| Also let held records flag a shared position | 54 | No classification change. 72 shared positions across 16 candidates. |
| Remove each shared eligible positive position separately | 5 | All five retain bands |
| Remove one positive position from the original | 720 | 662 bands, 58 lines |
| Remove all shared positions, then one more positive position | 709 | 648 bands, 59 lines and two failures due to gaps |
| Separate the two possible Binghi combinations | 2 | One band and one gap |

A held record can flag a reused coordinate in the stricter exclusion. It never supplies positive evidence. The two shared-position screens retain all [20 eligible original-field comparisons](Vugg-Overprint-original.csv), including the [seven selected comparisons](Vugg-Overprint.md). Many windows reuse positions and many runs give the same input. These counts do not estimate probabilities. Removing a location from the map is a sensitivity test. It cannot establish an interval of barren rock.

* **L45, muscovite.** The Pine and Burtons lists share position 63090. Removing it alone leaves a 5.611 km gap. Removing Empress Shaft alone leaves 6.464 km. Removing both positions opens 8.742 km between Duck Creek Bismuth and Tunnel Lode Shaft, above the 7.338 km limit. Retaining Pine–Burtons and removing Empress and the Tunnel Lode position instead leaves a band. In the stricter screen the extra removal of Empress opens a 9.664 km gap to Dyke Deposit. The original Dyke / Binghi River comparison is still available even when the band fails.
* **L36, triphylite.** A held Highview Prospect row shares position 138410 with Wright Mica Lode. Withholding this position and Ross Mine (MED 19860) opens 7.647 km between Tin Mountain and Crown against a limit of 7.410 km. Either removal on its own leaves a band. Shared coordinates do not make Highview and Wright the same operation.

Join stations to [the 2,851 candidate records](Vugg-Overprint-records.csv) by area and position. The stations field records position@km in order, measured from one end. The zero-based gap_index gives the first station of the largest interval. The drop, code and name fields describe the singled-out position, if any. The excluded and lost fields give every position withheld and the positive subset. The two extra joint cases resolve the L45 gap after looking at the result. For each trial the Python audit independently recomputes the spherical geodesic inverse and obtains the axis through singular value decomposition. Every station agrees within 0.501 m with the rounded engine output.

### Check Empress before interpreting an event

[NSW-162139](https://syntaxswine.github.io/mineral-globe/#mine/NSW-162139) is [mine row 3656 and occurrence row 13253](Vugg-NSW.csv). Its field-checked position is 11.6 m from MED 242947 by WGS84 inverse, within the 50 m accuracy label. The [Burtons and Pine survey references](Vugg-Pine-survey.csv) lie 15.5 m and 720.1 m from their shared catalogue point. These numbers describe agreement between published locations. Original survey precision is limited.

Seven additional fixed-window trials substitute the three named survey references for the three positive catalogue labels, without changing a mineral list. Run `python sud.py` and look for NSW L45. With all nine positions the maximum gap is 5.682 km. Each single removal still gives a band. Remove Empress and Burtons, leaving Pine, and the gap is 7.130 km against 7.342 km. Remove Empress and Pine, leaving Burtons, and it is 6.479 km against 7.342 km. Removing all three reproduces the 8.742 km failure. The two tentative Pine and Burtons assignments affect the geometry. They do not locate an individual cut.

[NSW Geological Survey Report 42, p. 25, ML 6, Fig. 4 and file LB 33/6170](https://nswdpe.intersearch.com.au/nswdpejspui/bitstream/1/2525/1/Geological%20Survey%20Report%20No%2042%20Mineral%20Deposits%20in%20the%20Binghi%20District%20Northern%20New%20South%20Wales%201966.pdf#page=24) describes cassiterite aggregates with rutile inclusions in the Empress albitite. An ore sample collected on the dump contained abundant chlorite and pyrite but little cassiterite. The report qualifies the depth trend and compares it with deeper Burtons workings. Its record of water near the shaft collar applies only to the historical inspection. See also printed pp. 10–11 for inclusions and associations, p. 13 for the uncertainty about vertical position and pp. 14–15 for the authors’ district-scale interpretation. I used indexed text. The download yielded a challenge page, so no original file hash is claimed.

The next test is to trace the reported muscovite to a specific sample at each working. Distinguish the wall rock, an early tin assemblage and a crosscutting mica-bearing alteration zone with a logged section and a petrographic contact. A difference in ore grade or depth alone cannot establish a second mineralizing event.

## The geometry holds. The sequence is still open.

In the [54-area review](Vugg-Overprint.md), L14 and L15 point to the same set of localities around Sudbury, Ontario. Pentlandite and pyrrhotite share every one of the 16 positive rows. Their fitted bands therefore agree exactly across 29 tests each. Counting this as independent support for two events would be circular.

Four [original catalogue rows](Vugg-Sud-raw.csv) place Blezard, Creighton, Gertrude and Frood at 46.5° N, 80.966666666667° W. Separate the four and the [27 additional pairs](Vugg-Sud-pairs.csv) introduced by pooling disappear. Every extra combines one of three mapped names specific to Creighton relative to Frood with one of nine specific to Frood relative to Creighton. None has both names in any one of the four Ontario cards' literal economic ore and gangue rows either. This check does not cover synonyms, surrounding text or every specimen. [Inspect the original lists](https://syntaxswine.github.io/mineral-globe/#registers/pine/pools/L14-75143).

| Same 15 km window for either mineral | Positive rows | Positions | Span × width, km | Axis |
| --- | ---: | ---: | --- | ---: |
| Published catalogue positions | 16 | 14 | 24.396 × 6.828 | 66.452° |
| Remove the shared position | 13 | 13 | 24.372 × 6.481 | 67.017° |
| Use Ontario mine cards | 15 | 15 | 24.369 × 6.491 | 67.082° |
| Also omit Frood, Stobie and their combined label | 12 | 12 | 24.377 × 6.465 | 66.913° |

[All fits](Vugg-Sud-fits.csv) · [Individual positions, offsets and exclusions](Vugg-Sud-paths.csv) · [Replay code](source/occurrences/sud_fit.cjs)

Keep the original projected centre and engine settings. Count only listed records inside the circle, once per position. Four unlisted records and one held record remain outside the positive set. Creighton moves 23.751 km from the centre and drops out. Blezard and Frood remain at 8.563 and 9.165 km. Mine card f lands about 9 m from the combined Frood–Stobie position in this projection. Treating both as independent is questionable. The sensitivity runs therefore keep either, both or neither set of labels. No raw row moves.

For the three listed labels at the shared point, choose the mine card or each mapped alternative. This gives 2 × 4 × 3 combinations including the all-card choice. Add the original, the omission and three tests of overlapping labels. Across both minerals the 58 band axes range from 66.452° to 67.109° modulo 180°. This tests the selected window and alternatives only. It neither reruns the global search nor estimates a statistical confidence interval.

## Which part of the mine?

[Ontario references](Vugg-Sud-names.csv) · [Six AMIS records](Vugg-Sud-register.csv) · [46 feature locators](Vugg-Sud-features.csv) · [67 comparisons](Vugg-Sud-distances.csv)

* [Gertrude](https://www.geologyontario.mndm.gov.on.ca/mndmfiles/mdi/data/records/MDI41I06NE00013.html) identifies an open pit. In [AMIS 05268](https://www.geologyontario.mndm.gov.on.ca/mndmfiles/amis/data/records/05268.html), feature 4 matches it at 484181 E, 5144898 N. Six features use that same position. Rows 1 and 7 share the western position. The map symbol is 236 m from that pair and 1,675.3 m from the pit. This favours the western group as a search area. The particular working remains unknown.
* The [1899 inspection, printed p. 99](https://prd-0420-geoontario-0000-blob-cge0eud7azhvfsf7.z01.azurefd.net/lrc-geology-documents/publication/ARV09/ARV09.pdf#page=105) places the shaft on lot 3 and six test pits farther west on lots 4 and 5, concession I. It does not identify a 1983 symbol. The Creighton heading on that same page concerns Stobie Falls. The preceding page describes a Great Lakes Copper property in Blezard township. Neither name alone establishes identity.
* [Creighton](https://www.geologyontario.mndm.gov.on.ca/mndmfiles/mdi/data/records/MDI41I06NE00005.html) has multiple shafts. Keep the test pits of AMIS 00594, 10.5 km from the MDI location, and the separate gold property apart. Likewise, Junior Frood is a trench record. The Stobie pit and the combined Frood–Stobie card represent different spatial detail.
* Hydrothermal overprinting would need an oriented sample from a specified working, petrography establishing a rim, replacement or crosscutting relationship, and analyses on either side. A second locality list would not settle the order.

On [P.2602 west, PDF 3](https://prd-0420-geoontario-0000-blob-cge0eud7azhvfsf7.z01.azurefd.net/lrc-geology-documents/publication/P2602/P2602.pdf#page=3) and [P.2603 east, PDF 2](https://prd-0420-geoontario-0000-blob-cge0eud7azhvfsf7.z01.azurefd.net/lrc-geology-documents/publication/P2603/P2603.pdf#page=2), read the [seven symbol centres](Vugg-Sud-symbols.csv) at 6,784 px on the long side with pdftoppm. Fit a full affine per sheet using four [graticule crosses](Vugg-Sud-grid.csv). Withheld residuals of 15.95–24.95 m describe grid agreement only. The old graticule is compared numerically in NAD83 / UTM 17N without establishing its datum or applying a historical shift. Line weight, symbol placement, scan distortions and reused feature coordinates limit interpretation. The second eastern Frood–Stobie number is obscured in part. Its group assignment uses the nearby Stobie label. No individual shaft assignment follows. The 1900 district map is context only.

## A comparison with physical evidence

At Broken Hammer in the North Range, [Péntek, Molnár, Watkinson and Jones (2008)](https://doi.org/10.2113/gsecongeo.103.5.1005) describe old magnetite consumed by chalcopyrite in some grains and a second magnetite generation on others. [Figure 5A–B, BH-03 and BH-16](https://minedocs.com/20/Economic_Geologist_Inc_Sudbury_Foofwall_Type_Mineralization_2008.pdf#page=7) shows why a single sequence can hide different paths. [14 observations](Vugg-Sud-growth.csv) retain repeated descriptions, intergrowth and enclosure separately. They are neither 14 independent events nor evidence for the four mines above. Preserve the scale difference between rare pyrrhotite in the broader discussion of disseminations on p. 1015 and the statement of absence at Broken Hammer on p. 1021.

[Table 5 on p. 1021](https://minedocs.com/20/Economic_Geologist_Inc_Sudbury_Foofwall_Type_Mineralization_2008.pdf#page=17) · [Five quartz inclusion groups](Vugg-Sud-groups.csv) · [40 column checks](Vugg-Sud-cells.csv)

Microthermometry gives 25 populated mean/range/count triplets and 15 blank fields. Counts vary by phase. These are overlapping summaries, never 25 individual inclusions. Layout locators give one-based lines and character columns on PDF page 17 using Poppler text in layout mode. Preserve the following conflicts.

* In silicate–quartz–sulfide veins the IB halite minimum is 143 °C in the table and 219 °C in the paragraph on p. 1020. Total homogenization starts at 151 °C. The IB group mixes primary and early secondary trapping.
* Both IB and II eutectic and ice means fall outside the ranges printed beside them. The table shows 61, 47, 51 and −16 °C. The prose gives IB ice endpoints of −62 and −43 °C and II endpoints of −30 and −13 °C. The last range includes −16. No sign or endpoint has been silently replaced.
* For the same vein family the type IA salinity range is 33–44 wt% NaCl equivalent and IB is 29–44. Secondary II uses 17–25 wt% **CaCl₂** equivalent. These use different phase models. Total IA homogenization can follow SX1 dissolution. None of these estimates establishes dissolved ion inventory, trapping temperature or a complete precursor. Keep the massive-vein II range of 128–225 °C distinct from the 105–157 °C range in the type II prose.

## A national quarry outline can contain many working records

[Search Italy](https://syntaxswine.github.io/mineral-globe/#registers/sud/quarries) · [Regional intersections](https://syntaxswine.github.io/mineral-globe/#registers/sud/contacts) · [Same-coordinate example](https://syntaxswine.github.io/mineral-globe/#registers/sud/overlaps/ITQ-360-ITQ-361)

The [Geosciences IR catalogue](https://hub.geosciences-ir.it/catalogo_dati/dataset/database-of-italian-quarries-and-hydrogeological-parameters) credits Università degli Studi della Tuscia, Dipartimento di scienze ecologiche e biologiche (DEB), under Creative Commons Attribution. The [download](https://hub.geosciences-ir.it/git/geosciencesIR-products/datasets/-/raw/main/Database-nazionale-cave/Cave.zip) contains Cave.gpkg. Its geometry table is dated December 2025. The catalogue describes active quarries without establishing the activity date of each site. No claim of current operation, mineral species or quarried commodity follows. All 20 regions are represented. The [Italy total](Vugg-country-coverage.csv) is 11,319 inventory records, including 4,197 without a commodity, across overlapping inventories. This does not give a count of unique quarries.

1. Match the 4,043 SiteObservationView features to Cave-database by gml_id, FID, identifier, label, region and hydrogeological complex. Keep [attributes and hashes](Vugg-Sud-water.csv). Never derive the ID from the row number. The published Quarry sequence skips 1045, 1103 and 1590. For example, FID 3480 is Quarry_3483.
2. Read ETRS89 EPSG 4258 horizontal coordinates, discard Z for spatial work and validate every multipolygon. Transform to EPSG 3035 for area and [4,114 part references](Vugg-Sud-parts.csv). Test relative area error against 0.002%. Pick an interior point on the largest part, transform back and require the six-decimal marker to be strictly inside the original part. If rounding fails on a smaller part retain its full native interior point. [4,043 markers](Vugg-Sud-quarries.csv) occupy 4,041 distinct locations. The marker is a viewing aid. It does not identify an entrance or active face.
3. Compare against [Istat municipal boundaries for 1 January 2026](https://www.istat.it/storage/cartografia/confini_amministrativi/non_generalizzati/2026/Limiti01012026.zip) in the layer’s UTM zone 32N, without an epoch correction. All points fall inside exactly one municipality. The coarse world map assigns two to Switzerland, three to Slovenia and six to no single unit. All eleven remain in [point review](Vugg-point-review.csv). Even the closest of these lies 78.3 m from its Istat edge.
4. Keep the [4,764 municipality intersections](Vugg-Sud-municipal.csv) and both region labels at ten disagreements. At [ITQ-2053](https://syntaxswine.github.io/mineral-globe/#registers/sud/quarries/ITQ-2053), about 0.5 m² of the projected footprint touches Lavello in Basilicata. The remaining 99.9995% lies in Cerignola in Puglia. A boundary sliver does not settle the correct administrative label. Use the equal-area field for area comparisons across Italy. The municipal shares are computed separately in the reference grid.
5. Intersect full projected polygons before sketch simplification. Report area to 0.001 m² and retain intersections that round positive, without counting shared edges. The extra digits aid replay and do not measure accuracy. [North-up plans](Vugg-Sud-plans.csv) use the same scale on both axes and simplify to about half a display unit. [92 national pairs](Vugg-Sud-overlaps.csv) share reported area, 42 below one square metre and five covering at least 95% of their union. Two pairs share a marker, 360/361 at Branzi and 365/366 at Camerata Cornello. Their intersection-over-union scores are 0.988236 and 0.992514. Preserve separate source IDs.
6. [425 contacts](Vugg-Sud-contacts.csv) connect 197 national footprints to 406 active or closed layer objects under 264 regional CAVA numbers. In 204 contacts the shared area is at least half the union. Layer and published status disagree in 81 contacts. Retain both. [Regione Lombardia · Catasto cave](Vugg-Lombardy.md), CC BY 4.0. Derived outlines, status comparisons and area intersections.
7. [514 Tuscan symbols](Vugg-Sud-tuscany.csv) lie strictly inside 72 national polygons. Of those, 37 already held for review remain off the globe. Retain a separate record even when a point falls well within the boundary. Fonte dei dati: Regione Toscana – [Pietre Ornamentali e marmi (BD_PIOR)](Vugg-Pine.md), CC BY 4.0. Transformed positions and geometric comparisons.

## Where water was mapped

[ITQ-3483 at Pontirolo Nuovo](https://syntaxswine.github.io/mineral-globe/#registers/sud/lakes/ITQ-3483-70601) has national classes of 8–20 m for water level and <50 m for distance to water. In regional CAVA 1832, feature 70601, mapped as reclaimed lake, covers 23.38% of this national footprint. Feature 70598, mapped for extraction in groundwater, covers 13.21%. Each lies entirely inside to the reported precision. Do not add the fractions or infer a chronological sequence. Both regional attributes read Attiva.

Check [all 48 water features](Vugg-Sud-themes.csv), including misses, against the [22 positive intersections](Vugg-Sud-lakes.csv). Six of 31 reclaimed-lake objects and 16 of 17 groundwater-extraction objects touch 14 national footprints with measurable shared area. These are two regional themes, with different meaning and unknown date alignment. They cannot establish the sensitivity of a national water classifier.

Across the database 2,161 footprints have a national water-level class of 0–8 m, 778 have a water body within the <50 m category, and 556 meet both conditions. These are national-scale contextual classes. No contemporaneous floor elevation, water surface, hydraulic connection, permeability or dewatering record is established. Current flooding remains unknown.

## Bukuka · a translation lead

[The Russian index](Vugg-Pine.md) points to Ontoev, Nissenbaum and Organova in Geokhimiya 1960, no. 5, pp. 414–426. [The 1977 Danish bibliography, p. 68](https://2dgf.dk/xpdf/bull26-01-02-41-68.pdf#page=28) gives an English citation on the same Bukukinsk galena topic, pp. 494–509. Its journal title is problematic. The [serial history](https://catalog.library.tamu.edu/Record/in00000303358/Description) places Geochemistry International from 1964. Use the predecessor **Geochemistry** for 1960. [CiNii AA00655005](https://ci.nii.ac.jp/ncid/AA00655005) lists the 1960 run including issue 5 at Keio’s science and technology library, Osaka Metropolitan University’s Sugimoto Library and Tokai University’s Shizuoka Library. [Geochemical News 30](https://geochemsoc.org/application/files/7417/5332/1365/Geochemical-News-030.pdf#page=8) records the translation of issues 3–8.

These are bibliographic leads. The Danish bibliography was readable through the indexed text. Direct retrieval returned HTTP 454, and the Georgian catalogue handle returned HTTP 410. No local article, confirmed English pagination or sample-to-pit link. Seek a galena separate number, collector’s label and plan tying a named working to the 2019 collection. No conversion of a deposit name into a pit assignment.

## Reproduce

[File URLs, sizes and SHA-256](Vugg-Sud-sources.csv) · [PDF page text checks](Vugg-Sud-pages.csv) · [Builder](source/occurrences/sud.py) · [View checks](source/occurrences/check_sud.cjs)

Run from source/occurrences with the project Python environment (NumPy, Shapely, pyproj, lxml and pyogrio), Node and Poppler. Run `python sud.py` for published-extract replay, then `node check_sud.cjs`. The latter renders every selector state, checks navigation, the fitted rectangle dimensions, the two minerals’ individual point sets and the flagged thermometric values. The UI uses positions rounded to a metre for plotting. The engine fits before rounding.

For an original-source check, restore the 17 files under sud110 as named in the source ledger plus the [MED input](Vugg-Overprint-inputs.csv), the [Istat download](source/occurrences/istat.py) and the [Lombardy register](source/occurrences/lombardy.py). Check byte hashes before replay. Dynamic HTML can change. Run `python sud.py --sources` to compare the archived inputs, map controls, table values and derived ledgers without writing. Use `--write` only for intentional regeneration. The visual symbol picks are transcribed in the builder, so an independent check should reread the original images. The Ontario comparisons use individual public cards. The Ontario bulk layer remains excluded. The simulator and its recipes remain untouched.
