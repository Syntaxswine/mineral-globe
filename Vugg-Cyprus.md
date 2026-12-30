# From Skouriotissa to a single vapour measurement

[Compare two mine symbols](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/phoenix) · [Troodos temperatures](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/troodos/CY5_1_4) · [Oman row V15](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/laser/V15) · [Bukuka 1940](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/bukuka/2)

These investigations ask what can be attached to a particular place, mineral generation or fluid. The two Cyprus inclusion studies and the Semail workbooks retain their own sites. Nothing here assigns a fluid to the mine symbols or changes a Vugg recipe.

## Which point is Phoenix?

The [Cyprus topographic catalogue](https://data.gov.cy/el/dataset/theseis-metalleionlatomeion-topografikos-hartis) has a trap. The Greek REST and JSON resources point to [layer 5](https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_GR/MapServer/5), now mountain summits. [Greek 6](https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_GR/MapServer/6) and [English 5](https://eservices.dls.moi.gov.cy/arcgis/rest/services/National/Topography_EN/MapServer/5) agree on 97 mine and quarry symbols. The [marker table](Vugg-Cyprus-markers.csv) retains the GUID, class, imagery code, native metres, longitude and latitude and both record links. The check inverts Web Mercator independently to within 10⁻⁹ degrees. That tolerance checks conversion arithmetic only.

Each point falls in exactly one of 613 DLS community polygons. The globe combines the class and object number with this derived community. The source supplies no operating dates, commodity or working name. The DLS addition took Cyprus from 13 to 110 records by source country. With 14 subsequent [Pleiades references](Vugg-Attica.md), the [country ledger](Vugg-country-coverage.csv) counts 124 by label and 111 by map location across **all** sources. Twelve of the new points intersect units outside the country list and retain the [actual outline labels](Vugg-point-review.csv). The overview uses simplified Natural Earth units. None of these boundary tests determines jurisdiction.

* **22 mine and 75 quarry symbols** enter the globe. Of these, 15 mines and 19 quarries fall strictly within mapped mining land. [Maus](Vugg-Maus.md) covers 25 and [Tang and Werner](Vugg-footprint-points.csv) covers 22, including 13 shared hits. This leaves 12 fewer Maus outlines without either a point or a Tang and Werner overlap.
* [DLS 6](https://syntaxswine.github.io/mineral-globe/#mine/CYD-6) and [DLS 7](https://syntaxswine.github.io/mineral-globe/#mine/CYD-7) lie 529.41 m apart on opposite sides of a community boundary. They share TW-11920 and MV-7223. Both have GSD mine 2 as their closest mine marker, at 475.95 and 243.31 m respectively.
* [BGS CR/06/129, Fig. 64](https://www.moa.gov.cy/moa/gsd/gsd.nsf/7D8AA8B4C6C20C1BC22583C200464C43/%24file/002_Chalkouha_Final_Report.pdf#page=116) puts Phoenix west of Phoukasa and Three Hills to its southeast. The relative position suggests Phoenix for 6 and Phoukasa for 7. [GFZ Fig. 11](https://gfzpublic.gfz.de/pubman/item/item_5013792_1/component/file_5014250/STR_2208.pdf#page=36) repeats the outline. Counting this twice would give a false sense of precision. A surveyed pit plan tied to the same epoch and control points could test the interpretation. Both IDs stay open.

### Independent records and limits

The [Mines Service](https://data.gov.cy/index.php/en/dataset/285) CSV and XLSX agree on every one of 280 fields in [35 history rows](Vugg-Cyprus-history.csv), spanning 1921–2016. The Phoenix rows alone separate 1973–74, 1979–96 and 1996–2016. The quantity column lacks an explicit unit in these files. Leaching can revisit mined material. No tonnage or cumulative production is inferred. The Department of Lands and Surveys and Mines Service data are adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). English working labels, spatial tests, cross-references and formatting are added here.

The Geological Survey Department's [mineral resources map](https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer) and [Mines2023 service](https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer) are compared by object and field. Public service access alone does not grant a redistribution licence. Keep the references and comparison results separate from the DLS inventory.

| Question | Result | Evidence |
| --- | --- | --- |
| Do two services describe the same points? | 24 market-surveillance entries, 292 old licences and 35 mines. Two Greek status strings differ, at mines 2 and 3. The hosted raw Greek material field is empty for all 292 old licences, though their two use fields match. | [351 checks and source links](Vugg-Cyprus-editions.csv) |
| Do positions agree? | Mavrovouni object 1 shifts 1,130.76 m. DLS 5 lies 59.78 m from the map service point. The nearest distances use WGS84 geodesics. Native UTM 36N checks cover the usable newer points. | [35 mine leads](Vugg-Cyprus-mines.csv) |
| Can we use all lines as areas? | 135 of 145 quarry outlines close and are valid. Nine stay open and one is invalid. 16 DLS points lie inside eligible outlines. Of 25 quarry zones, 21 qualify. Both services agree on all zone names, classes and vertices to within a micrometre of arithmetic precision. | [170 line tests](Vugg-Cyprus-lines.csv) |
| Can we inherit an older quarry commodity? | Of 293 newer entries, 212 carry Producer and 81 Restored. These are service labels. New 286 and old 285 have unusable positions. New 179 has no older exact point. Of 291 exact position pairs, 255 English material labels match and 36 differ. | [Object pairs and source links](Vugg-Cyprus-quarries.csv) |
| Can we place all 16 USGS facilities? | All 21 product rows remain unplaced. CYP0014 has six inactive rows. GSD mine 2 says licensed. Licence and production status answer different questions. | [Facilities](Vugg-Cyprus-facilities.csv) · [72 locality leads](Vugg-Cyprus-locality.csv) · [USGS country tables](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-cyprus.pdf#page=6) |

## What survived the overprint?

At Phoenix, [Figure 79 and the next page](https://www.moa.gov.cy/moa/gsd/gsd.nsf/7D8AA8B4C6C20C1BC22583C200464C43/%24file/002_Chalkouha_Final_Report.pdf#page=124) show a chalcocite coat on fractured pyrite. The report describes the pyrite as unaltered. This supports a later surface event with the older grain preserved. Digenite occurs along chalcopyrite edges and fractures. The alteration sentence puts chalcocite after digenite, while the printed sequence reverses the two. Figure 82 overlaps their ranges. [Both readings](Vugg-Cyprus-growth.csv) remain marked as a conflict. The covellite fracture fill provides a separate relation. A section showing the mutual contact of the two copper sulphides in the same generation would be more discriminating than another nearby occurrence.

At Tourounjia only one of three wafers supplied usable inclusions. [T06, Table 15](https://www.moa.gov.cy/moa/gsd/gsd.nsf/7D8AA8B4C6C20C1BC22583C200464C43/%24file/002_Chalkouha_Final_Report.pdf#page=97) records 12 apparent primary quartz inclusions with two clusters. The table leaves individual membership unspecified.

* All 12 homogenization temperatures average 208.77 °C. Omitting the two lowest entries, rows 1 and 4, reproduces the rounded 205–249 °C range and 222 °C mean (222.42 °C). This is a reconstruction of a possible selection. The report discusses necking without identifying both exclusions.
* The 11 last ice melts average −2.236 °C, compared with −2.08 °C printed. Applying the stated polynomial −1.78T − 0.0442T² − 0.000557T³ to the negative temperatures gives no exact two-decimal salinity matches. Allowing ±0.05 °C for input rounding and ±0.005 wt% for output rounding admits all 11. [Inspect each interval](Vugg-Cyprus-T06.csv). No source value is corrected.

For Troodos, [Quandt et al.](https://doi.org/10.1594/PANGAEA.920674) give [78 individual homogenization temperatures](Vugg-Cyprus-troodos.csv), all from Cyprus in this file. At CY5_1, six analcime inclusions span 183.5–210.7 °C and three calcite inclusions span 147.3–172.3 °C. The [vein descriptions](https://publikationen.bibliothek.kit.edu/1000117990/66038555#page=6) allow late blocky calcite after incomplete sealing. [Fig. 9d](https://publikationen.bibliothek.kit.edu/1000117990/66038555#page=19) also shows analcime cutting older blocky veins. Temperature alone cannot select a generation. [176 Cyprus rows in four related files](Vugg-Cyprus-labels.csv) include 20 matching sample strings in 920675 and five in 920677. A common label does not show that two procedures analyzed the same droplet. PANGAEA data are adapted under CC BY 4.0 with source row numbers, label matches and host comparisons added.

## Recovering the ophiolite workbooks

[Richter and Diamond (2022)](https://doi.org/10.1016/j.gca.2021.11.012), [research ZIP](https://ars.els-cdn.com/content/image/1-s2.0-S0016703721006578-mmc4.zip), adapted under CC BY 4.0. The [five member hashes](Vugg-Cyprus-members.csv) cover four workbooks and the contents PDF. The [earlier journal transcript](Vugg-From-Askar.md) stays intact. Published numbers below refer to that transcript. A fresh check of the typeset article remains open.

### What was measured?

**File 1** contains [196 thermal rows](Vugg-Cyprus-temperatures.csv), 164 Semail and 32 Troodos. Of these, 171 have numeric Th. The Semail note at row 167 records no inclusions and stays out of this count. The [42 blocks](Vugg-Cyprus-blocks.csv) group rows by worksheet layout. They are compared by sample or context with [37 Table 4 summaries](Vugg-Oman-thermal.csv). Block identifiers begin with S or T and the first Excel row. Laser keys below use a different namespace. A blank context cell stays blank.

* In Semail, G records origin, M ice melt, N “Realistic Salinity”, O halite melt and P liquid–vapour homogenization. Troodos uses H, O, Q, P and R respectively. The salinity headers omit units. The [earlier table](Vugg-Oman-thermal.csv) retains its own definitions.
* [S97](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/thermal/S97) reproduces 263–273 °C for loss of vapour in the presence of halite. It says S where the Table 4 comparison gives PS. The nearby PS block S92 has 400–405 °C. Selecting by either the temperature or the origin alone would give a misleading link.
* S150 records syntaxial quartz overgrowth at LR-A-Ep17 Qz 3. The same sample stem has calcite in Table 4 row 34, at a different temperature. Keep the quartz description with its original rows. The workbooks do not give a unique thermal-row to laser-acquisition key.

**Files 2–4** cover LR17-BUN-Ta, Bani Umar North, Oman. [116 timestamped rows](Vugg-Cyprus-analyses.csv) comprise 28 spilite, 27 epidosite, four vapour and 57 brine analyses. S37 says actinolite and has no elemental entries. Repeated or copied filenames may represent repeat measurements. [1,392 isotope fields](Vugg-Cyprus-laser.csv) retain 722 numerical cells including Na normalizers, 344 limits, 138 n.a., 114 dashes, 58 DEL flags and 16 blanks.

**Five single detections coincide.** File 4, vapour row 15, 11:52, analysis `LR17-BUN-Ta-A4-3`, Info `LR17-BUN-Ta-A6`. D15, E15, J15, L15 and O15 contain the only numerical Li, B, Ca, Br and Ba entries in the four vapour rows. This establishes a shared acquisition row. The two labels still require reconciliation before assigning a unique physical inclusion. In contrast, brine Cl and Br have dashes on all 57 individual rows. H71 and L71 are group values only.

### How did the workbook reach a fluid composition?

The sheet names, conversion inputs normalized to one gram Na and Na = 1 support mass ratios for spilite, epidosite and vapour despite the concentration header. The brine LVH_Mass worksheet reports µg/g. The [48 comparisons](Vugg-Cyprus-molal.csv) record source range, numeric support, summary calculation, input basis, conversion, final molality, supplied spread and Table 5 locator. The replay checks central values. It does not reconstruct the reported error model. Br uses the median in both early-numbered files even under an average label. Vapour uses medians. The workbook treats Br differently in the conversion, taking nominal moles directly. Chloride uses the stored balance.

* **46 of 48** final molalities round to the earlier transcription, conditional on reading the malformed epidosite Mg string `9.8eE-4` as `9.8E-4`. The comparison uses decimal precision as transcribed.
* [Epidosite Fe](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/chem/EFe) is a method difference. The sole numeric signal is J38. File 3 uses a limit of 0.0035 in J42 (see J45 and conversion A15), giving 0.000717665 mol/kg H₂O. The transcript gives a 300 °C equilibrium calculation of 0.000004 mol/kg H₂O.
* [Vapour Na](https://syntaxswine.github.io/mineral-globe/#registers/cyprus/chem/VNa) remains unresolved. File 4 uses F17 = 1, B12 → AA12 and Final result C6 = 0.212811751 mol/kg H₂O. The transcript reads 0.231. The workbook gives molar K/Na = 0.075011045 / 0.212811751 ≈ 0.35248. The transcript gives 0.075 / 0.231 ≈ 0.32468. Rounding cannot explain that separation. Check the journal typesetting and original calculation history before choosing a value.

**Three conversion sheets, the same residual pattern.** [Saved totals and visible sums](Vugg-Cyprus-totals.csv) disagree in 15 of 24 comparisons. Define Δ as the saved total less the sum of the eleven visible entries. For File 2, use row 20 and rows 9–19. Shift columns one right for File 3. Shift rows one down for File 4.

| Identity tested in each sheet | Meaning |
| --- | --- |
| ΔO, ΔR and ΔU are zero to numerical precision | The three 1:1 columns reconcile. |
| ΔN − ΔP = N18 | The difference between nominal salt and 1:2 residuals equals the nominal Br entry. |
| ΔP × P21 = ΔS | The 1:2 factor carries the discrepancy into weight percent. |
| ΔV + ΔW = ΔS | The cation and chloride residuals account for that weight difference. |

These identities locate the discrepancy without explaining the missing terms. The signed 1:2 weight residuals are +0.138085, −0.026557 and +0.208525 percentage points for Files 2, 3 and 4. [The executable check](source/occurrences/troodos_fluids.py) uses the stored salt factors and total water to replay the downstream molalities. It does not independently regenerate the ternary program, infer omitted species or establish why the sodium transcript differs. The brine sheet lacks this conversion trail.

## What did the 1940 record identify?

The USSR Academy Institute of Geological Sciences [volume 53, printed page 190](https://www.ginras.ru/library/pdf/ign53_1940.pdf#page=193) discusses Belukha and Bukuka together. The authors infer sulphides superimposed on the earlier wolframite stage and distinguish early octahedral or cube-octahedral fluorite from later cubic fluorite locally. The [eight gas fractions](Vugg-Cyprus-bulk.csv) total 99.94% for roughly 30 cm³ from 362 g of quartz. The joint discussion cannot resolve a particular working, inclusion generation or potential contamination.

[Table 5](https://www.ginras.ru/library/pdf/ign53_1940.pdf#page=194) is more specific. The [two solid wolframite analyses](Vugg-Cyprus-wolframite.csv) keep the working labels `Белуха, ж. С, шт. 31` and `Букука, шт. 3`. The latter reports 11.38 FeO, 11.63 MnO and 76.12 WO₃. Numeric components sum to 100.463 and 100.373 respectively, consistent with printed totals 100.46 and 100.37. The table supplies neither fluid concentrations nor a link to [pit 18 or Buk-4](Vugg-Chita.md). Both archive hostnames returned identical bytes over HTTP. They are copies of one publication.

## Reproduce the comparison

From `source/occurrences`, run `python check_cyprus.py` with the project's Python dependencies to check the public extracts, totals and panel JSON. Run `python check_workings.py` to verify IDs, positions, the embedded copy and the release manifest. [The source register](Vugg-Cyprus-sources.csv) records 48 files with URLs, byte counts and SHA-256. The [30 page checks](Vugg-Cyprus-pages.csv) cover whitespace-normalized PDF text and unscaled grayscale pixels. PDF rendering and live service responses can change. Preserve the original snapshots separately.

For full replay, restore the files to `source/occurrences/troodos84/` by their registered names, with the project's Natural Earth units archive alongside the scripts. Run `python check_cyprus.py --sources` to compare originals, ZIP members, cached workbook cells, statistics, PDF pages and GIS results. The workbook reader never saves over an original. The command requires openpyxl, Shapely, pyproj, pyogrio, pypdfium2 and Pillow. Only `--write` deliberately refreshes the public extracts. [Survey import](source/occurrences/cyprus.py) · [audit and source locators](source/occurrences/check_cyprus.py) · [browser tests](source/occurrences/public-check.cjs)
