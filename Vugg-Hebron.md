# Counting limestone quarries and reading salt inclusions

26 December 2026 · [Southern West Bank](https://syntaxswine.github.io/mineral-globe/#registers/hebron) · [Laser analyses](https://syntaxswine.github.io/mineral-globe/#registers/halite) · [Dead Sea deep core](https://syntaxswine.github.io/mineral-globe/#registers/halite/core)

These investigations share a question about counting evidence. They do **not** describe one geological event. Neither halite dataset is evidence about a West Bank quarry. No simulator input has changed.

## What was counted in the southern West Bank?

Motasem Abukhalaf, [2009/10 thesis, Tor Vergata](https://art.torvergata.it/handle/2108/1256), chapters 3, 4, 6 and 7. [Full PDF](https://art.torvergata.it/bitstream/2108/1256/1/MOTASEM%20ABUKHALAF%20Tesi.pdf). The register preserves **305 map symbols**. This is a historical field and remote-sensing study of limestone quarries, with a mixture of working and abandoned sites. One symbol may stand for a complex. A cluster can include overburden and waste. The register does not establish title, present activity, production, commercial grade, independence or land rights. The reference label PS follows the geographic study area. Six earlier positions inside the map unit retain other source labels. No earlier record was renamed or merged.

[Image positions](Vugg-Hebron-marks.csv) · [Plan readings](Vugg-Hebron-plans.csv) · [Fitted positions](Vugg-Hebron-quarries.csv) · [Image checks](Vugg-Hebron-fit.csv)

| Area | Figure and PDF page | Symbols | Plan PDF page | Candidate matches |
|---|---|---:|---:|---:|
| Outside clusters | 4.9.b, 37 | 40 | — | Not assigned |
| Beit Fajjar | 4.10.b, 40 | 34 | 155 | 34 |
| Irbea | 4.11.b, 48 | 20 | 150 | 20 |
| Shyoukh north and south | 4.12.b, 54 | 67 | 153 | 66 |
| Injas | 4.13.b, 63 | 110 | 148 | 109 |
| Sour Mayen | 4.14.b, 72 | 11 | 146 | 11 |
| Sannoud | 4.15.b, 77 | 23 | 144 | 23 |

The table uses PDF pages throughout. The HBQ identifier combines page and a local ordinal sorted by image y and x. This ordinal does not appear in the thesis. Keep it tied to this edition. The printed label is a separate field. Both [Beit Fajjar](https://syntaxswine.github.io/mineral-globe/#mine/HBQ-40-015) and [Irbea](https://syntaxswine.github.io/mineral-globe/#mine/HBQ-48-019) carry 107. A number alone cannot establish identity.

### Why keep both 292 and 305?

- PDF p. 61 reports 62, 26 and 9 quarries in three Injas groups. Those sum to 97. Fig. 4.13.b has 110 dots. The contour companion on p. 64 repeats the 110.
- [Fig. 7.5.b](https://art.torvergata.it/bitstream/2108/1256/1/MOTASEM%20ABUKHALAF%20Tesi.pdf#page=148) explicitly describes **110 within**, including 97 proposed for open space and 13 for development. It separately describes 13 outside. Counting the latter again to explain the discrepancy would double-count sites. The 13 blue symbols match the development group. We could match only 96 individual green plan symbols to the 110 earlier dots. The missing match is [HBQ-63-096](https://syntaxswine.github.io/mineral-globe/#registers/hebron/HBQ-63-096).
- [Table 6.1](https://art.torvergata.it/bitstream/2108/1256/1/MOTASEM%20ABUKHALAF%20Tesi.pdf#page=134) reports 292 study-wide and 117 clustered at Sair. Its figures fit 97 at Injas plus 20 at Irbea. That arithmetic cannot establish the reason for the omission. The overview has 40 outside symbols including close overlaps. Page 141 shows several close pairs at greater separation. Table 4.2 and the prose on p. 34 also disagree on the combined area.
- In Shyoukh the caption and survey both give 67. [HBQ-54-008](https://syntaxswine.github.io/mineral-globe/#registers/hebron/HBQ-54-008) has no unique plan match. No plan category has been inferred from a caption alone. Of 263 matched symbols, 229 are open-space and 34 development proposals. No proposed use is recorded as implemented. The overview and its crowded symbols remain a separate review target.
- The [ministry service directory](https://geomolg.ps/Geocortex/Essentials/REST/sites/A3/map/mapservices) lists a layer translated as quarries. The Arabic name also suggests crushers. Its data request required a token. The archived response documents that boundary. No points were taken from it. The decisive next evidence would be the thesis author's original Israeli_TM_ Grid GIS export described on p. 24, with its symbol key and survey dates.

### From photographs to the globe

The [fit script](source/occurrences/hebron_fit.py) uses JPEG objects from the thesis and the red band of Copernicus Sentinel-2 L2A. Contains modified Copernicus Sentinel data (2017). [Earth Search catalogue](https://earth-search.aws.element84.com/v1/) · [Element 84 COG archive](https://registry.opendata.aws/sentinel-2-l2a-cogs/). The later images locate the older photographs. They do not establish quarry activity in 2017.

1. In UTM 36N, join SYA rows 9400–9995 to RYV rows 0–2099, columns 0–1699. The top-left pixel centre is 699965 E, 3505995 N. Fit 23 October 2017 (S2B) and 20 February 2017 (S2A) separately.
2. The overview on p. 35 and the dots on p. 37 share the study boundary. Compare left/right outlines near pixel rows 330, 482, 566 and 887. Use the same frame without a shift. Outline agreement is approximate. The two overview bars even show different totals. Use 3400 m over 236 px from the photograph. Page 72's contour image comes first in the PDF object list. Do not substitute the order on screen.
3. Match the high-pass red-channel pattern by normalized correlation in a ±133-pixel search around rough starting positions. Try five scale factors and three rotations. The best angle was 1.1° in every frame. The fit table reports the winning peak and the highest peak outside a 13 × 13 exclusion box at the **winning scale and rotation**. It also gives both seasonal fits. Their centres differ by 0–10 m. They share a satellite product family, grid, search windows and registration method. This is a repeatability test, **not an accuracy radius**. The earlier image dates, original projection processing, symbol placement, local distortion and changes in extraction remain uncertain.
4. The 40 overview centres were read manually, including overlapping discs. In six detail frames isolate red, magenta or yellow symbols. Exclude legends and scale bars. Check all 265 against the adjacent contour map, rescaling Injas. The largest corresponding centre separation is 1.39 contour pixels. Convert the October solution to WGS84 with [hebron.py](source/occurrences/hebron.py). Decimal places preserve the calculation.
5. Read chapter 7 independently. Plan x and y refer to original JPEG pixels except p. 148, where the picture is split into strips. Render that page with Poppler at 2900 px on the long edge, turn clockwise, crop x 490–2449 and y 335–1759, and resample to 1120 × 810. Coordinates start at zero in the upper left. Label readings are provisional. Unclear numbers stay blank. Compare arrangements using affine least squares after bounding-box initialization. Accept only reciprocal matches within 16 plan pixels, with the second nearest over twice as far away. These residuals compare two drawings, not a surveyed location. The green and blue marks on the plan indicate proposed uses.

## Halite as a check on an actual parent water

[Weldeghebriel et al. (2020), Chemical Geology 551, 119762](https://doi.org/10.1016/j.chemgeo.2020.119762) · [accepted article](https://www.sciencedirect.com/science/article/am/pii/S0009254120303016?via%3Dihub=#page=41) · [author copy](https://www.researchgate.net/profile/Mebrahtu-Weldeghebriel/publication/342421959_Combined_LA-ICP-MS_and_cryo-SEM-EDS_An_improved_technique_for_quantitative_analysis_of_major_minor_and_trace_elements_in_fluid_inclusions_in_halite/links/62e7fc7f9d410c5ff37b1885/Combined-LA-ICP-MS-and-cryo-SEM-EDS-An-improved-technique-for-quantitative-analysis-of-major-minor-and-trace-elements-in-fluid-inclusions-in-halite.pdf#page=41). See §§2, 4.5, Fig. 1 and Table 3. The bibliographic metadata is saved. Both article bodies were read via their indexed PDF text. Neither PDF could be downloaded locally. The [reference register](Vugg-Halite-inputs.csv) fingerprints what was actually retrieved. Check original page images before resolving omissions or using anomalous trace concentrations.

[54 laser rows](Vugg-Halite-laser.csv) · [648 fields](Vugg-Halite-cells.csv) · [Growth context](Vugg-Halite-growth.csv)

- Both text renditions agree on 648 concentrations or limits. The two texts represent the **same paper**. They disagree on DS-MS_2 quality (four or five stars), so its rating is blank. Preserve size and S, I or D as independent fields. These are depth classes below the crystal surface, not water depth. The limits printed for the classes are <50, 50–100 and 100–150 µm.
- Twelve modern Dead Sea rows and twelve ZBZ-69 rows appear on author PDF p. 41. Eight WJ-3 and 22 DN-6 rows appear on p. 42. Both versions of the Ukraine block skip DN-6_16 despite the text reporting 23. **Never close that gap by shifting the later IDs.** A later edition or lab export is needed. No claim that an individual inclusion was sampled at a particular mine follows.
- Mg in all 54 rows is an internal calibration input. Modern Mg comes from independently sampled brine. The ancient samples use group cryo-SEM-EDS values. Of the other 594 fields, 120 are upper limits. Sulfate is expressed from measured sulfur. Concentrations are per kg of water. The first eight columns use mmol and the last four use µmol. Na has no concentration column here. Halite contributes to both Na and K signals. The transcript retains values, limits and labels. It does not capture every typographic cue or identify clean subsets of high-scatter Sr and Ba.
- At 40 m near Mishmar Wadi a block grew halite for 42 days in 24.2–24.7 °C water. The study compares 12 single-phase inclusions with brine collected at the same depth and site on 3 September 2019. The tabulated K concentrations sum to 2530 mmol/kg H₂O across the 12 rows. Relative to the printed brine value 180, (2530/12 − 180)/180 gives **+17.1%**. Table 3 reports 12%, §4.5 gives 15%. Retain the discrepancy. The calculation uses rounded cells, and the 2015 reference at 20 m is a separate comparison. Fixed Mg cannot independently validate the method.
- The host context preserves which crystals and textures were described. Aragonite and gypsum in excluded inclusions establish observations in those cavities only. Alternating bands are evidence of changing trapping conditions. They do not order the table rows or establish a mineral succession in a named quarry.

### A different measurement in the same basin

Guillerm, E., Gardien, V., Waldmann, N. D., Brall, N. S., Ariztegui, D., Schwab, M. J., Neugebauer, I., Lach, A. & Caupin, F. (2024). *Dead Sea density during interglacials MIS 7c, 7a, 5e and 5c measured from halite fluid inclusions, and deduced chemical composition, relative volume and precipitated halite*. [PANGAEA 969418](https://doi.org/10.1594/PANGAEA.969418), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Method](https://doi.org/10.1016/j.quascirev.2023.107964).

[Core 5017-1-A](Vugg-Halite-core.csv) contains 1,745 source rows at 80 distinct depths. It preserves the original order, numerical strings and repeated rows, adds data-row numbers, shortens headers and identifies the DOI. There are 1,733 distinct 12-field tuples. Distinct tuples are not an independent count of inclusions. Replication and rounding can give identical values. A stage or age filter does not identify an inclusion across studies.

The measured input is **sound velocity**. Density is reconstructed at 25 °C and one atmosphere. Na and Mg in mmol/L depend on pore-fluid data and evaporation modelling. They are not individual laser measurements and cannot be pooled with the per-kg table. Calculated and observed halite thickness remain separate. Negative model values are retained. No amounts were assigned to Vugg.

## Rebuild and verify

Work in `source/occurrences`. See [survey hashes](Vugg-regional-sources.csv) and [halite inputs](Vugg-Halite-inputs.csv) for the west30 files. The project does not redistribute the thesis or satellite tiles. The catalogue and service metadata may change. Use the original bytes to repeat exact digest checks.

1. Run `python brine_audit.py` to rebuild the two chemistry views from the laser transcript and original PANGAEA tab file. Check the publication manually for the laser transcript.
2. Use `python hebron_fit.py` with OpenCV 4.12, pypdf, Pillow, pyproj, rasterio and NumPy to repeat all 14 fits and six contour comparisons. The general mine build uses the frozen frame measurements.
3. Run the standard mine and release builds. Run `python check_workings.py --sources` and `node public-check.cjs` to check publication. The source checks verify files, placements, cell relationships and methods. The plan readings still need a second human reading, especially crowded labels and pairs.
