# Which metals followed the brine?

[Compare R-009-8](https://syntaxswine.github.io/mineral-globe/#registers/suomi/contrast/38) · [Find the drill cores](https://syntaxswine.github.io/mineral-globe/#registers/suomi/cores/33602) · [Recalculate the Shigar analogue](https://syntaxswine.github.io/mineral-globe/#registers/suomi/populations/I) · [Review permits](https://syntaxswine.github.io/mineral-globe/#registers/suomi/records/SYK-7488) · [44 source files and fingerprints](Vugg-Suomi-sources.csv)

[Compare the 54 spatial candidates](Vugg-Overprint.md#how-many-patterns-reuse-the-same-places). The [case summaries](Vugg-Suomi-cases.csv) and [location reuse](Vugg-Suomi-reuse.csv) use the existing worldwide catalogue independently of the Finnish measurements.

## Two fluids from the same specimen

R-009-8 gives us a stronger control than matching mineral lists in nearby workings. It holds the specimen label constant. [Michallik and colleagues](https://doi.org/10.1016/j.lithos.2020.105852) interpret the late carbonic and halite-bearing populations at Luumäki as products of fluid separation. Sometimes these types occupy the same trail in smoky quartz. The [worksheet](https://doi.org/10.17632/cg3nsh79b3.1) calls the host at B37 core zone quartz. It supplies no trail ID. Keep that distinction when moving between the article and this particular pair.

| Sheet1 | III · row 38 | IV · row 37 |
| --- | ---: | ---: |
| Inclusions contributing to the assemblage | 6 | 5 |
| Salinity in wt% | 1.4470 · P38 | 34.1 · P37, footnote b |
| Total homogenization temperature in °C | 372.11 ± 17.02 · N38/O38 | 441.54 ± 7.01 · N37/O37 |
| Cu in µg/g | 710 ± 210 · AV38/AW38 | <12 · AV37 |

[All nine within-specimen comparisons](Vugg-Suomi-contrasts.csv) use every type III × IV combination in the same sample. Luu 04/05-6 contributes five, Luu14-8 three and R-009-8 one. The saline assemblage has higher Na, K, Li, Mn, Fe and Cl in all nine comparisons. Copper goes the other way in three. Across 24 elements per comparison, 182 reported contrasts are higher in IV, eight higher in III and 26 unresolved. One row can recur. These directions compare means and upper limits without a significance test, a partition coefficient or a mass balance. A detected positive value at or above a strict upper limit gives a direction. Two limits, zeros, blanks, an ambiguous limit and ties receive no order.

A repeat experiment would need co-registered trail images and inclusion-level laser signals, including checks for solids. This tests a possible explanation for localized contrasts in the [54 spatial candidates](Vugg-Overprint.md). It does not assign a Finnish event to those candidates.

## How much of the recipe travels?

The [pinned Shigar comment](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L2231-L2232) refers to a Finnish analogue. P30:P32 contains 11.1312043, 6.2619330 and 6.7421642 wt%. Their arithmetic mean and sample SD give 8.0451 ± 2.6834 wt%, reproducing the reported 8.0 ± 2.7 at the printed precision. Weighting by D30:D32 (11, 4, 5) instead gives 9.0601. This establishes one way of recovering the summary, without proving the authors’ weighting. All three type I assemblages belong to the same specimen, Luu14-15.

The [versioned unit audit](Vugg-salinity-audit.csv) reads 8‰ for a water-activity proxy of 0.8 wt%. The archived seed 42 comparison with 80‰ found no growth change over 70 steps. That replay used a temperature extrapolation at 600 °C. The pocket estimate of 380 ± 80 °C and 1.2 ± 0.7 kbar in the article derives from beryl and fluid constraints at a different stage. Use neither temperature as a direct calibration of the other.

| Conditional ratio | Three Finnish means, range of ratios | Pinned model inventory |
| --- | ---: | ---: |
| K / Na | 0.08352–0.32453 | 80 / 40 = 2 |
| Fe / Mn | 5.316–5.862 | 40 / 0.8 = 50 |

[Eight ratios for each row](Vugg-Suomi-ratios.csv) divide original reported concentrations in µg/g. Compare to the corresponding initial fields in [the recipe audit](Vugg-broth-audit.csv) only if the quantities are comparable on a common mass basis. A ratio of means need not equal the mean of individual ratios. X30:X32 gives Be below 4.8, 3.2 and 1.5 µg/g respectively. The bounds propagate through Be/Li. No analogue here verifies Shigar water or justifies changing a recipe.

### What survives the spreadsheet

* [40 assemblages](Vugg-Suomi-fluids.csv) span 253 inclusions and 12 sample labels. The 30 smoky quartz, six core quartz and four gem beryl rows remain assemblage summaries throughout. Carry A and B labels only inside their source blocks. Preserve the original columns in [2,760 cell records](Vugg-Suomi-cells.csv) including type, style and value.
* [960 LA-ICP-MS fields](Vugg-Suomi-analytes.csv) comprise 560 positive means, two numerical zeros, 301 explicit upper limits, an ambiguous `<0` at AD29 and 96 blank gem beryl fields. Keep adjacent deviations, the questioned F35 value and near-zero P29. L37 contains about 195.89 under a CO₂ heading. This placement in a type IV row needs clarification. Never shift columns to make them look plausible.
* [Population replay](Vugg-Suomi-populations.csv) keeps the four untyped T cells separate, even though the paper discusses type II fluids in beryl. Type II quartz reproduces 8.1 ± 0.9. The archived type III mean is 1.2527, rounding to 1.3 against the abstract’s 1.2. The type IV mean of 39.65 lies on a rounding boundary with already rounded halite-based entries. Retain the abstract’s 39.6 alongside it.
* The [1993 locality account](https://www.gia.edu/doc/A-New-Gem-Beryl-Locality-Luumaki-Finland.pdf#page=3) separates earlier common beryl and later pocket material. [Growth notes](Vugg-Suomi-growth.csv) keep the [2004 mine visit](https://www.gia.edu/dam/jcr%3A09182bb5-7201-41c2-a612-0939e83cae61/FA04.pdf#page=61) apart from the fluid study. Poutiainen’s [four quartz populations](Vugg-Suomi-road.csv) come from [loose road-work crystals](https://www.geologinenseura.fi/sites/geologinenseura.fi/files/sgs_bt_063_2_pages_087_093.pdf#page=5) with an uncertain bedrock source. The published question mark in the secondary CO₂ field is retained.

**Data credit and use.** Radoslaw Michallik (2021), [Luumäki supplementary workbook, version 1](https://data.mendeley.com/datasets/cg3nsh79b3/1), [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/). The worksheet extracts, reorganized tables, contrasts, ratios and plots are adaptations for this noncommercial atlas. Preserve these terms for reuse. No transfer into the simulator. The articles and service records have their own terms.

## From drill core to mine

[GTK mine 327](https://rakka.gtk.fi/general-information/220/mines) and [MED 21777](Vugg-feldspar-family.csv) are independent locality references. The [archive comparison](Vugg-Suomi-cores.csv) uses layer 30 from GTK’s exploration service. A 4 km square centred on the mine, operator lookup, archive numbers 33591–33606 and a prior service edition return identical attributes for 16 holes. The two-hole GeoJSON control has null geometries. Use EASTING and NORTHING in EPSG:3067. Transforming the legacy YKJ attributes from EPSG:2393 agrees to within 0.5 m for all 16. This checks coordinate consistency, without measuring field accuracy. R-006 and R-010 share a point.

| Core | GTK archive | E, N (m) | Length | Boxes |
| --- | --- | --- | ---: | ---: |
| R-009 | 33602 | 539861, 6759903 | 32 m | 6 |
| R-011 | 33604 | 539853, 6759933 | 34.9 m | 7 |

Both records retain the archive spelling KÄNNYTSALO. Karelia Beryl Oy drilled them in 2006. The records show receipt on 24 November 2009 and storage at Loppi, 932:7960. The study’s sampling text names both cores. Only R-009 has a corresponding prefix in the worksheet. Seek a sampling ledger, marked box photograph or depth ticket connecting R-009-8 to a specific interval. The suffix alone is insufficient. No assigned depth, pit face or measured fluid coordinate follows.

## From permit to extraction

The Finnish Environment Institute (Syke) maintains [NOTTO](https://www.ymparisto.fi/fi/luvat-ja-velvoitteet/maa-ainesten-ottamisen-luvat-ja-ilmoitus/maa-aineslupa-tietojarjestelma-notto). This atlas filters and transforms the [WFS service](https://www.syke.fi/fi/ymparistotieto/avoimet-rajapinnat/paikkatietorajapinnat) under [Syke’s CC BY 4.0 terms](https://www.syke.fi/fi/ymparistotieto/kayttolupa-ja-vastuut). The screen uses [Statistics Finland’s 2026 municipalities](https://stat.fi/en/services/statistical-data-services/geographic-data/statistical-areas/municipality-based-statistical-units), generalized to 1:1 million. GTK mine and exploration records are adapted under [GTK’s open licence](https://www.gtk.fi/en/open-licence/). The [source register](Vugg-Suomi-sources.csv) records the service queries, sizes and SHA-256 digests for the 30 December 2026 snapshot.

1. Compare the returned number of rows to a WFS hits request in each all-status layer. Rock has 7,296 rows, sand and gravel 31,114, and other 2,333. A second download partitioned by active and expired status agrees on every selected property, including coordinates, after normalizing nulls and whitespace in area labels. Use lupa_id for joins. Feature numbers can change between pages. The [40,743 layer rows](Vugg-Suomi-layers.csv) preserve both result positions and feature fingerprints.
2. Group the [39,888 permit IDs](Vugg-Suomi-records.csv) before screening. First failing condition wins. For the 177 layer conflicts the first variant supplies display fields only. Permit 5788 has the same quantity in two layers but different coordinates. A further two IDs, 34823 and 37779, disagree between geometry and coordinate fields. See [all 179 conflicts](https://syntaxswine.github.io/mineral-globe/#registers/suomi/holds/5788). No selected correction.
3. Hold 18,680 sentinel totals of −999 and 4,794 zeros. Require positive reported extraction and a positive licensed category. Another 527 miss the one-polygon municipality and name test, which accepts Finnish, Swedish and English names. Boundaries and names can change. Preserve those leads for historical checks.
4. Map 15,708 permits in 285 municipalities. The 2,825 in-force and 12,883 expired permit records give 14,904 distinct positions. At 734 positions multiple permits remain separate. The coarse world map misses 93 and gives a neighbouring country for 15. Keep the municipal evidence and the [point exceptions](Vugg-point-review.csv). A reference can be imprecise even if both maps agree.
5. The material display uses licensed categories. The 10,615 sand and gravel and 3,539 rock permits each have one positive category. Leave 1,554 mixed or other permits without a specific commodity. Never distribute the total across products. In source k-m³ units, permitted minus taken minus remaining equals zero for 13,853 and one for 1,855. The 1,340 negative remaining values are reported as stored. Permit amendments, reporting intervals and legal interpretation need further work.

[GTK comparisons](Vugg-Suomi-near.csv) use WGS84 geodesic distances from 211 Finnish mine records to the screened permits. Include all 160 hits within 2 km of 63 references plus the nearest for the other 148. Four pairs are within 250 m. Preserve the older 87-reference comparison as a separate cohort. Permit SYK-7488 lies 368 m from GTK-327 and reports 3,003 k-m³ under Other. No beryl assignment follows. [USGS facility comparisons](Vugg-Suomi-facilities.csv) give 34 review leads for 26 IDs across 44 product rows in [the Yearbook facility inventory](https://doi.org/10.5066/P1KEQASH). Plural workings, operator histories and products still need review. The [next comparison](Vugg-Emirates-facilities.csv) places 13 of those operations using the USGS Finland chapter and GTK records. The other 13 remain open.

## Reproduction

From `source/occurrences`, run `python suomi.py` to check the derived tables and embedded register input. With the exact [source snapshots](Vugg-Suomi-sources.csv) at the listed paths, `python suomi.py --sources` replays the original WFS layers, archive queries and spreadsheet with pyproj, Shapely and xlrd. Live services can change. Use `--write` only for a deliberate refresh. Compare the public tables first if a historic response is unavailable. The earlier [GTK mine register](Vugg-Finland-mines.csv), boundaries, [recipe](Vugg-broth-audit.csv) and [Yearbook](Vugg-Yearbook.csv) provide the joins. `node check_suomi.cjs` exercises every detail and town selection. The globe checks also verify the public register, regional coordinates, links and file hashes.
