# Does the chemical change follow the vein?

[Compare the localities](https://syntaxswine.github.io/mineral-globe/#registers/oam/pairs/71) · [Inspect the quartz evidence](https://syntaxswine.github.io/mineral-globe/#registers/oam/events/6) · [Test a metal](https://syntaxswine.github.io/mineral-globe/#registers/oam/bounds/As) · [Open a mine record](https://syntaxswine.github.io/mineral-globe/#mine/OAM-A3751)

## One pair in reach

On either side of a proposed mineral boundary, do we know what was being sampled? From [the 54 original patterns](Vugg-Overprint.md), only three have any member within 5 km of a mapped federal reference. All three are in Ontario. The two Garson patterns reuse the same Mount Nickel locality.

| Pattern | List rows | Within 100 m | Within 1 km | Within 5 km |
|---|---:|---:|---:|---:|
| L10 · Monmouth · zircon | 37 | 10 | 29 | 37 |
| L14 · Garson · pentlandite | 21 | 1 | 10 | 21 |
| L15 · Garson · pyrrhotite | 21 | 1 | 10 | 21 |

Of [159 pair tests](Vugg-OAM-pairs.csv), only **71**, a relaxed match, has references within 1 km on both sides. See [2,851 list rows](Vugg-OAM-nearest.csv) and [all windows](Vugg-OAM-windows.csv). Distances use WGS84 ellipsoidal inverses, preserve nearest ties within 1 mm and keep repeated coordinates. These search radii say nothing about the extent of the orebody. Outside the eight contributing jurisdictions and three Alaskan sites, the inventory has little power to test a pattern.

In the [MED export](https://github.com/PrabhuLab/Mineral-Association-Analysis/tree/9ff7b3d6e3e589b1954e4b421e4b2eb7f3fefa49/data/Extraction_MED_co-occurrences), read field `MED_minerals_at_loc`, rows 31963 and 31976 counting the header. Seven names coincide. Only Dwyer 21759 lists augite, calcite and zircon. Only Little Cardiff Lake Roadcut 205886 lists phlogopite. An omission leaves presence open.

* The [surveyed open cut](https://www.geologyontario.mndm.gov.on.ca/mndmfiles/mdi/data/records/MDI31E01SE00152.html) uses NAD83 zone 17N, 722003 E, 4993979 N. The federal Dwyer point is 21 m away. The MED mine locality is 99 m from the cut. The catalogue labels the occurrence a prospect, yet the exploration history and [Guillet 1964, pp. 15–16](https://prd-0420-geoontario-0000-blob-cge0eud7azhvfsf7.z01.azurefd.net/lrc-geology-documents/publication/IMR012/IMR012.pdf#page=23) document the open cut, adit and fluorspar shipments in 1918, 1943 and 1944. Preserve the dated accounts.
* The roadcut is 58 m from the Dest-Membry mica reference. Guillet places an old pit 200 ft west of the cut. Wilson’s lithology comment gives 2,000 ft. Projecting due west from the surveyed cut puts those hypothetical positions 318 and 261 m from the roadcut respectively. [Recalculate both](Vugg-OAM-dwyer.csv). Neither identifies it.
* Wilson describes replacement in the host. Guillet discusses a regional two-stage origin and names accessory zircon. These statements cannot locate the particular zircon in a replacement zone. Obtain oriented sections across one mapped contact, check for truncation of zircon cores by rims and record which side of the vein and which host each grain came from.

## A second case with physical order

[Dufferin, Nova Scotia](https://syntaxswine.github.io/mineral-globe/#registers/oam/nova/13966) is an independent comparison outside the 54. Ten gold-field openings lie within 100 m of the federal mine reference. The closest, NSO-SAR-1-010, is 13 m away. The marker does not locate the sampled cavities. Two other Dufferin references, 14151 and A4337, describe iron workings.

[Kerr and colleagues (2024)](https://doi.org/10.1029/2024GC011861) show massive quartz cutting laminated veins (Fig. 2d). In crystals from cavities in saddles 3 and 6, all three fluid types occupy later quartz cutting growth zones (Fig. 4d). Type 2 trails cut type 1a. The authors infer that some older inclusions may have reopened and trapped new fluid (Fig. 4e). The proposed change from 1a to 1b has a different basis. The optical selection for laser work excludes 1b. [Eight observations and interpretations](Vugg-OAM-events.csv) keep those claims separate. No complete precursor broth follows from secondary inclusions.

### How far does the contrast survive?

[Original workbooks](https://doi.org/10.5683/SP3/JIZXXK) · Kerr, Borealis version 1.1, CC0. Use the registered suffix JIZXXK. The indexed [article copy](https://terranegeoscience.com/wp-content/uploads/2024/12/Ramlochund_Geochem.pdf) gave a different suffix. The workbook files, checksums and sizes are pinned separately from the article interpretation.

| Data | Original worksheet | Kept | Interpretation |
|---|---|---:|---|
| [A1](Vugg-OAM-thermal.csv) · 747383 | SI1 - Table A1 Microtherm Data | 129 | FI rows. Separate aqueous and bulk wt% NaCl equivalent, total homogenization in °C, calculated bulk fractions. |
| [A2](Vugg-OAM-gas.csv) · 747381 | TABLE _ Raman Table_ALL DATA | 58 | Raman analyses of vapour. Keep the sample string and FI type column independently. |
| [A3](Vugg-OAM-laser.csv) · 747382 | FINAL | 116 | Single inclusions or assemblages. G–Z in ppm. 1,604 numeric values, 690 limits, 26 blank S cells. |

[Header key](Vugg-OAM-headers.csv) restores original names, columns and units. Row numbers include headings. Only the saddle heading carries forward in A1 and A2. No join assumes that identical numbers in different methods identify one inclusion. [721 ratio cells](Vugg-OAM-ratios.csv) re-evaluate from the original operands. All agree at relative tolerance 10⁻¹².

[Compare Table 2 against A1](Vugg-OAM-counts.csv). Five of nine counts differ. Type 1a has 40 aqueous and 38 bulk salinities versus 36 each in the paper. Total homogenization counts for 1a, 1b and 2 are 36, 41 and 35 versus 30, 40 and 34. A1 M116:M120 contains five unusually low 1a values and M60 a high type 2 value. The rows used for the authors’ summaries remain unresolved. Keep all reported observations.

### Concentration or proportion?

The [laser ledger](Vugg-OAM-laser.csv) has two repeated file labels. FINAL rows 35 and 113 give different types for one filename. Rows 49 and 50 share another filename but have different results. Keep the row keys. Removing **both occurrences of each reused label** leaves 81 type 1a and 31 type 2 analyses. Saddle 3 supplies just one type 2 analysis. Restricting the unique files to saddle 6 leaves 32 and 30, with five analytical blocks containing both types. Some blocks have only one row on a side.

For each reported limit, bracket the unknown concentration between zero and the printed threshold. The sample median cannot decrease when any value increases. Evaluate both endpoint sets to bound that median without treating a limit as a measurement. The upper bound is conservative. With a blank cell, leave the full comparison open. The intervals describe possible **row medians**. They do not account for analytical error, sample selection or multiple ablations from one assemblage.

| Saddle 6, unique files | Type 1a median in ppm | Type 2 median in ppm |
|---|---:|---:|
| As | 70.65 | 2.435–2.745 |
| Sb | 31.3 | 3.505 |
| Ca | 731.5 | 2,225 |
| Au | 0.0333–0.0389 | 0–0.02915 |

The study’s laser method uses microthermometric salinity for internal calibration. For a second comparison divide each concentration and limit by the **same row’s** positive Na in column H before taking medians. The mass ratio removes a common multiplicative scale. It cannot independently validate salinity or correct individual analytical biases.

* [Arsenic](https://syntaxswine.github.io/mineral-globe/#registers/oam/bounds/As-Na) and antimony are higher in 1a under all eight comparisons on both bases. This includes each shared block. The strongest next test is to obtain a cavity-level map tying each analysis to its position along a crosscut trail.
* [Calcium](https://syntaxswine.github.io/mineral-globe/#registers/oam/bounds/Ca-Na) is higher in type 2 in ppm throughout. Pooled Ca/Na is slightly higher in 2. Removing repeated filenames reverses the order. In saddle 6 the medians are about 0.334 and 0.251. Relatively more sodium can coexist with higher absolute calcium.
* [Gold](https://syntaxswine.github.io/mineral-globe/#registers/oam/bounds/Au) overlaps in the pooled ppm comparison. Of 32 type 2 rows, 25 give limits. The bounds separate in saddle 6 but overlap in four of the five shared blocks. A pooled gold decline remains uncertain.

[160 ppm comparisons](Vugg-OAM-bounds.csv) · [152 mass-ratio comparisons](Vugg-OAM-sodium.csv). Each row lists its contributing worksheet rows. The early and late column names refer to the order in Fig. 4e. They do not establish that every analyzed inclusion was part of the pictured intersection.

## Federal records and local survey checks

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).

The [Natural Resources Canada inventory](https://open.canada.ca/data/en/dataset/330ec960-cc52-47d9-840b-d93470347ab4) covers historical references in eight jurisdictions. There are 8,771 [source rows](Vugg-OAM-records.csv), 8,732 distinct coordinate pairs and 8,650 map records. Site labels and last updates belong to the 2024 release. An inventory reference can describe part of a larger working. Current operation, remediation and access remain unknown.

| Source jurisdiction | Mapped | Held for working evidence |
|---|---:|---:|
| Ontario | 4,550 | 5 advanced exploration |
| British Columbia | 2,540 | 0 |
| Nova Scotia | 797 | 0 |
| Saskatchewan | 484 | 1 showing and 1 occurrence |
| Québec | 150 | 0 |
| Yukon | 70 | 102 deposits |
| Newfoundland and Labrador | 56 | 12 developed prospects |
| Nunavut | 3 | 0 |

1. Require identical OIDs, coordinates, jurisdiction, local key, commodity code, quantity and last-year fields in the English and French CSVs after null-token normalization. Keep 106 name differences and 152 missing local numbers. Check both services by consecutive OBJECTID and the English OID. The French service identifier field is blank. Compare each service’s attributes with its own language file. The EPSG:3978 map geometry agrees with the CSV points to within 1 mm. This tests reproduction, independent of positional accuracy.
2. Use the federal dictionary, PDF pp. 9–12. Only for BC, supplement with the provincial manual pp. 127–130 after checking both directions of its 162-entry dictionary. [Codes and pages](Vugg-OAM-codes.csv) keep FX, ZC, DO, W and PYR unresolved where no applicable definition was verified. 502 mapped references lack a decoded material. The 41 reported quantities, all in Nova Scotia, are tonnes without an annual series.
3. Screen the source jurisdictions against the Statistics Canada 2021 digital provincial boundaries (EPSG:3347, archived copy listed below). Three BC keys have points outside the province. [MINFILE](Vugg-OAM-borders.csv) independently lists Mountain View, Titan and Riverside in Alaska. Titan has an adit and no production inference. Preserve all three coordinates, count 8,647 additions in Canada and three in the United States. In the globe’s separate Natural Earth map test, 144 new points have no interior match. See [country coverage](Vugg-country-coverage.csv) and [point review](Vugg-point-review.csv). The federal records are separate from the excluded provincial bulk layers.
4. [Compare 797 Nova Scotia references](Vugg-OAM-nova.csv) against all 8,619 openings and 356 positions representing 186 producers. Within 100 m, 714 references have an opening and 617 have several. Preserve the feature number for each position. At Gays River, OIDs 13939 and 13940 are near placer gold. The three NSM-E03-009 base-metal positions are all more than 6 km from either marker.
5. [Compare 172 Yukon references](Vugg-OAM-yukon.csv) to the [Yukon survey](Vugg-Yukon.md). All match on a published number, yielding 137 keys or 57 among the 70 producer rows. In 35 cases positions differ by over 1 km. The largest difference is 10.74 km at Rapid. Keep the records separate. [Comstock](https://syntaxswine.github.io/mineral-globe/#registers/oam/yukon/13354) is a past producer in the federal file. The [survey](https://data.geology.gov.yk.ca/Occurrence/13636) records Porcupine Vein as an alias. The earlier isotope-only hold remains visible. Row 2307 still lacks a reliable sample-stage assignment. Federal Connaught 115N 040 cannot settle the status of 115N 164.

## Bukuka and the missing key

[Two catalogue entries](Vugg-OAM-catalogue.csv) rechecked against the [1957 leads](Vugg-Namur-archive.csv) reproduce both row hashes. Бубякин Б.В. and the 1956 campaign occur in both. A separate accession does not demonstrate a second survey. The title identifies neither a pit number nor the 2019 sample site.

[Compare all 48 printed cells](Vugg-OAM-repeat.csv) for 1-В and 1-С in [the earlier register](Vugg-Bukuka-lakes.csv) and [the lake survey](Vugg-Yukon-lakes.csv). Both transcriptions trace to the same Chechel 2018 Table 1 image, including the unavailable Eh marks. The two sulphate values are 300 and 25 mg/L. Count the table once. An original working plan with numbered pits and a station or sample key is still needed.

## Reproduce the checks

[File URLs, sizes and SHA-256](Vugg-OAM-sources.csv) · [code](source/occurrences/orphan.py) · [release hashes](provenance.json). The evidence reader, derived tables and checks are public. Original downloads stay outside Git. From `source/occurrences`, run `python orphan.py` for table and reader replay. For full verification place the listed downloads at their exact relative paths, restore [MED_export.csv](Vugg-Overprint-inputs.csv) at its recorded hash and run `python orphan.py --sources`. Use Python with openpyxl, pyogrio, pyproj, shapely, NumPy and lxml plus Poppler pdftotext. The paper locators are a manual reading. No script infers geological timing from a distance.
