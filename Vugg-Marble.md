# What can a position prove?

[Open Altıntaş](https://syntaxswine.github.io/mineral-globe/#registers/marble/samples/S49-47) · [Follow a Koru analysis](https://syntaxswine.github.io/mineral-globe/#registers/marble/fluids/TK-61) · [Read the 1946 account of Bukuka](https://syntaxswine.github.io/mineral-globe/#registers/marble/growth/B1)

These are separate studies. No join connects the Turkish marble samples to the Turkish hydrothermal analyses. Material, date, growth order, analytical result and identity each need their own evidence.

## Six marble districts

The University of Warsaw’s [Marmora Asiatica fieldwork](https://marmoraasiatica.uw.edu.pl/fieldowork/) describes GPS, total station and laser scanning. Its [map](https://arcg.is/vyviO) points to app `cd5c2bc5051a41ed8935135aba0370a0`, then web map `17f0b8d94f9d46ae95baf12aa993092a`. We compare its embedded features with the [public service](https://www.arcgis.com/home/item.html?id=904ecfd545234c76adbf8943f13dba25). The two are representations of the same work. The service item gives no separate licence statement. Credit the project and check the source terms for reuse.

| District | Quarry markers | Samples in account | Map markers | Containment changes | Inside all four ways |
| --- | ---: | ---: | ---: | ---: | ---: |
| Göktepe | 20 | 152 | 54 | 20 | 12 |
| Aphrodisias | 89 | 239 | 242 | 21 | 71 |
| Prokonnesos | 126 | 305 | 244 | 20 | 112 |
| Ephesos | 55 | 237 | 236 | 72 | 47 |
| Altıntaş | 56 | 138 | 121 | 29 | 59 |
| Dokimeion | 17 | 173 | 139 | 31 | 71 |
| Total | 363 | 1,244 | 1,036 | 193 | 372 |

The map even exceeds the account in one district. The difference between totals cannot be interpreted as a list of missing samples. See the [sample ledger](Vugg-Marble-samples.csv) and [method descriptions](https://marmoraasiatica.uw.edu.pl/methodologies/). We preserve 2,072 X flags and one XX as printed, including the service field names δ13O in Altıntaş and PWD in Prokonnesos. The markers contain no numerical isotope results. Unset flags are left unmarked.

* [Positions](Vugg-Marble-quarries.csv) use layer and OBJECTID. We matched service order against the embedded feature order, then checked labels, classes, method flags and distances. Retain both source IDs. FID can differ from OBJECTID. All 363 quarry points agree to within 0.54 m. Independent service queries check counts and 4326 output to seven decimal places. This is a numerical check only.
* Transform native 3857 coordinates to WGS 84 / UTM 35N for the local comparisons. Construct areas with holes from closed rings. Compare [316 outline pairs](Vugg-Marble-outlines.csv) by discrete Hausdorff distance in projected metres. The drawings use coordinates rounded to centimetres. [Tests](Vugg-Marble-tests.csv) use full projected precision, strict polygon interior and no buffer. An edge distance rounded to zero can fail the test.
* Of the 363 points, 307 lie in an identically labelled outline and 49 have no linked outline. GO1F, GO1E and E10B fail strict inclusion in their named outlines. E2C lies in M2C, E1AB in E1A_B and DO1A_B in DO1AB. PR60 lies in an unnamed outline and has [no interior country match](Vugg-point-review.csv). The survey establishes the country. PR77 has an outline and no marker inside. We created no extra position.
* At [Prokonnesos](https://marmoraasiatica.uw.edu.pl/quarries/prokonnesos/) the project describes how modern excavation changed the surviving evidence. All 49 A markers lie in the ancient layer and 77 M markers in the modern layer. PR96 occurs once in each. PR59 and PR88 each occur twice in distinct modern outlines. All six positions remain separate. Modern is a survey class. Present-day operation is unknown.
* Of the sample markers, 553 fall inside a service polygon. Swapping just the outlines yields 419, swapping just the points yields 555 and using both web-map layers yields 412. Between the two complete representations 167 leave and 26 enter. All four tests agree for 372 inside and 406 outside. AL1T1 and AL1T2 move 27.39 and 27.37 m respectively. All other pairs agree within 0.54 m. Proximity to boundaries matters even there. No label prefix, point or outline proves a specimen came from a specific excavation.

## Armenia

[47 passport decisions](Vugg-Marble-forms.csv) extend the [earlier register](Vugg-Armenia.md). We reviewed records 116–153 except previously examined 120, plus ten follow-ups from the [footprint leads](Vugg-Armenia-footprints.csv). The original scans remain with the [Geological Fund](https://www.geo-fund.am/en). File links, map coordinates and document keys come from the [catalogue crosswalk](Vugg-Armenia-map.csv). We rechecked both live map axes by record ID.

Read the cover for working status. Only where established, read field 009 on PDF 3, or PDF 2 for 143 and 151. Require compatible material and a discrepancy of at most 30″ on **each** axis between the map and whole-minute field. This is a screening tolerance. The original datum, precision and footprint remain open. No location was adjusted.

Thirty covers do not establish a working. Eleven worked references fail the position test, including 144 by just 1″ beyond tolerance. Record 145 passes the position test but the scan says basalt and the map says travertine. Five pass both checks. These are deposit references, with no guarantee of distinct operations. For Avan, [the salt operator](https://armsalt.am/about/ru) corroborates the locality. The difference is exactly 30″ per axis. The Ararat reference 290 lies in [MV-8446](Vugg-Maus-points.csv). This overlap is an independent spatial observation, not an identification of the footprint.

## What went into the reported ppm?

[Bozkaya et al., Tesbihdere](https://doi.org/10.2478/s13533-012-0169-9) · PDF 11–15, Tables 2–3, §6.3 and Figures 9–10. [Bozkaya et al., Koru](https://doi.org/10.1016/j.oregeorev.2020.103349) · accepted manuscript PDF 7, 20, 53–54.

[Fourteen sample summaries](Vugg-Marble-fluids.csv) of LA-ICP-MS inclusion analyses provide 160 printed ratios, 145 SD entries including literal na, and 134 ppm entries including qualifiers. Small inclusions could be analysed together. At Tesbihdere, the authors use saline endmembers of 10 wt% NaCl equivalent for Tesbihdere and Azitepe and 6 for Başmakçı. These assumptions cannot be assigned to every inclusion. At Koru the authors use K rather than the illite-sensitive K* and publish no ppm row values for TK-44 or TK-83.

The [196 element slots](Vugg-Marble-cells.csv) preserve column centres and mean row positions in PDF points. For each numeric ratio multiply by the sample’s printed Na ppm. Give each of the three printed numbers a half-unit interval in its last decimal place, multiply the first two intervals and test for intersection with the third. This tests compatibility with rounding, without introducing analytical uncertainty or assuming that every mean was calculated the same way. There are 94 overlaps, 16 differences, 14 Na references, 61 incomplete comparisons and 11 skipped because the Tesbihdere PDF has an unresolved ¡ glyph.

The [neighbour test](Vugg-Marble-offsets.csv) tries each adjacent non-Na column for all 16 differences. At TK-61 the ratios under Mn, Fe, Cu and Zn multiplied by 5,498 ppm Na give 3,084.378, 109.960, 214.422 and 137.450 ppm. All overlap the rounding intervals of the preceding Ca, Mn, Fe and Cu entries, respectively, under the rule above. The printed Ca ratio is blank. The Zn ppm of 211 would still lack a ratio in this reading. At TK-21 a single silver ratio also fits the neighbouring Sr cell. The patterns justify checking the laboratory worksheets. **No cell was moved.**

[37 microthermometry rows](Vugg-Marble-thermal.csv) preserve the sample blocks, blank cells, dashes, inclusion classes and the unusual −201 for TDG-36. Seven Koru samples have some matching base mineral, two lack a thermal record, and TK-53 has baryte chemistry but only quartz thermal rows. Tesbihdere identifies quartz in Table 2 without a host column in Table 3. Even an exact sample and mineral match cannot assign a chemical average to one inclusion or generation.

### Reading the figures

[197 legible marks](Vugg-Marble-marks.csv) on ten panels are paired mass ratios relative to sodium. Each row gives the source image ID, pixel centre, plot bounds, scales, sample assignment and four grey levels. These are approximate **plotted symbols**. The same analysis can recur and symbols can hide one another.

Use native grayscale from the embedded figures. Keep isolated circular components away from edges with the expected printed diameters and fill (0.63 to 0.90). Median 3 × 3 samples in the quadrants distinguish the four legend fills. Require the same classification and a unique centre within one pixel at thresholds 205, 213 and 220. Linear interpolation uses the printed endpoints with y reversed. The displayed ±2 pixels describe a reading tolerance only. Twenty K/Na readings exceed 1, where the authors suspect trapped solids. No concentrations were inferred.

A [cross-plot diagnostic](Vugg-Marble-triangles.csv) compares Fe, Zn and either Cu or Pb on three panels within one legend class. Divide each shared-axis discrepancy by the coarser ratio increment for a 452-pixel plot, then take the largest. Four triples agree within one pixel, five within two and five within three. We keep these as candidates. An analytical ID or original export is still needed.

## Evidence through time

[Hanilçi et al., Kışladağ](https://doi.org/10.3390/min10010064) · PDF 7–8 and 11. [Sixteen populations](Vugg-Marble-stages.csv) retain intrusion, vein, quartz generation, inclusion type, temperatures and NaCl equivalent. Table 1 gives some ranges in descending order. Two rows cannot distinguish Q2 from Q4. The authors describe two halite-bearing inclusions in the prose even though the corresponding LVS row omits n.

[23 observations and interpretations](Vugg-Marble-growth.csv) distinguish local crosscutting, replacement and the authors’ proposed histories. Koru has galena filling fractured sphalerite in one texture and sphalerite replacing galena in another. Combining them into a single order would discard an episode.

At [Bukuka, Ozerov, pp. 100–101](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=21), some steep pathways became vein cavities and reopened. His proposed progression from Mo-rich to longer-lived W transport is a historical interpretation. Neither the text nor the [pit 18 landmark](Vugg-Jetty-growth.csv) assigns Buk-4 to that pit. A labelled sample log or georeferenced collection sketch remains decisive.

## Replay

[93 file fingerprints](Vugg-Marble-sources.csv) · [109 grayscale page checks](Vugg-Marble-pages.csv) · [Display data](Vugg-Marble.json). Live features, generated responses and PDF rendering can change. Check exact bytes and renderer version before diagnosing a mismatch.

From `source/occurrences`, run `python marble.py` and `node check_marble.cjs` for the portable checks. For source replay stage the exact originals at the listed relative paths. With PyMuPDF, lxml, pyproj, Shapely 2, NumPy and OpenCV installed, run `python marble.py --sources`. Use `--sources --write` only for deliberate regeneration. Passport and growth readings require visual review against the linked pages. Machine replay verifies the transcription’s use and inputs. It cannot substitute for reading the scans. After the normal mine and release builds, `node check_marble.cjs --browser` checks mobile and desktop navigation in Playwright.
