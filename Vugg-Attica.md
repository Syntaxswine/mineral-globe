# Lavrion · Which minerals actually grew later?

[Vein 80](https://syntaxswine.github.io/mineral-globe/#registers/attica/vein/FL8012) · [Thorikos geode](https://syntaxswine.github.io/mineral-globe/#registers/attica/geode/salt) · [The numbered mine plan](https://syntaxswine.github.io/mineral-globe/#registers/attica/grid/M6) · [Search ancient places](https://syntaxswine.github.io/mineral-globe/#registers/attica/places/503211161)

A late generation of iron-poor sphalerite cuts and overgrows earlier sphalerite at Plaka. Near Thorikos, inclusions in a calcite geode record a salinity decrease. Each observation comes from a particular growth sequence. Neither dates the ankerite or epsomite in the district catalogue. No recipe, sample identity or boundary follows from these observations alone.

## One district, two patterns, the same 38 lists

[Ankerite L22](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/L22) and [epsomite L49](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/L49) use the same Mineral Evolution Database rows in window `4:947:1195`. Match by MED code and check original row, name, position and coordinates against [the original ledger](Vugg-Overprint-records.csv). [Each paired entry](Vugg-Attica-lists.csv) retains both reporting flags. “Only” below is relative to these two flags. Unlisted minerals may be present.

| Descriptive screen | Both | Ankerite only | Epsomite only | Neither |
| --- | ---: | ---: | ---: | ---: |
| All 38 | 8 | 7 | 1 | 22 |
| Collapse identical strict mapped sets | 7 | 7 | 1 | 21 |
| Omit names containing slag, sulfate or dump | 5 | 6 | 1 | 10 |
| Require at least 20 strict mapped terms | 5 | 5 | 1 | 2 |

The last three screens start from all 38 each time. Two sulfate localities (269588, 10476) have the same 12 strict terms, and two slag entries (10477, 10481) share another nine. Both repeated sets have identical target flags within the pair. This is sensitivity to repeated *lists*, with no claim of duplicated sites. The name screen is deliberately literal. The last screen shows how strongly the background counts depend on reporting depth. The sites were selected spatially, so these ratios cannot estimate district prevalence.

For each target, take every listed–unlisted pair with the **other** flag held equal and at least two terms in each strict mapped set. The strict field already excludes both targets. Divide intersection size by union size. Distances below use the WGS84 ellipsoid and play no role in ranking. These comparisons reuse rows.

| Target | Pairs | Highest similarity · listed / unlisted | Shared / union | Distance |
| --- | ---: | --- | ---: | ---: |
| Epsomite | 76 | [Sounion 6](https://syntaxswine.github.io/mineral-globe/#registers/attica/lists/10470) / [Sounion 19](https://syntaxswine.github.io/mineral-globe/#registers/attica/lists/10471), both list ankerite | 30 / 43 | 1,487 m |
| Ankerite | 148 | [Km-3](https://syntaxswine.github.io/mineral-globe/#registers/attica/lists/8009) / [Serpieri](https://syntaxswine.github.io/mineral-globe/#registers/attica/lists/8007), neither lists epsomite | 24 / 39 | 1,868 m |

Even the closest epsomite comparison has 13 other differences. Sounion 6 alone lists adamite, jarosite and rosasite in that comparison. Sounion 19 alone lists ten others, including atacamite and sphalerite. The [original 54 cases](Vugg-Overprint.md) keep their original thresholds and verdicts. Sounion 6 and the numbered excavation at Thorikos belong to different place records.

[Esperanza 10472](https://syntaxswine.github.io/mineral-globe/#registers/attica/lists/10472) is the sole epsomite-only row. Its closest historical point is 108.57 m away, yet four are within a kilometre and 42 reported accuracy radii cover the point. [All 1,672 distances up to 15 km](Vugg-Attica-distances.csv) use the 83 new Greek records. The next discriminating observation would be an oriented section or in-place photograph showing an identified sulfate on a documented substrate, with collection conditions, specimen ID and a second exposure across the proposed front. A photograph of minerals stored together would leave timing open.

## Plaka · what survives an analytical recount?

[Frenzel and colleagues](https://doi.org/10.1007/s00126-021-01067-y) show a siderite-rich crosscut at FL8015 and an overgrowth plus crosscutting veinlets at FL8012 ([Fig. 3A, E–F](https://e-docs.geo-leo.de/server/api/core/bitstreams/5e9df3e4-5caa-4170-aa44-2fb6a60b528c/content#page=7)). Siderite in the vein cannot stand in for the target ankerite. The [13 observations](Vugg-Attica-growth.csv) also separate replacements, exsolution, accidental solids and author interpretations from ordered contacts.

[Six samples](Vugg-Attica-samples.csv) retain the printed degrees and decimal minutes and their ESM 1.1 table rows. FL8012 and FL8015 share coordinates 587 m from the MED 1935 marker assuming WGS84. Their labels say Vein 80, their mineralization styles differ and neither is pinned to an exact MED specimen. PLA-7 has a different point. Sample 38 is labelled *near* Vein 80. See the [district description](https://www.oryktosploutos.net/wp-content/uploads/2023/07/Contributions-to-the-mineralogy-of-the-lavrion-mining-district-tzeferisite.pdf#page=11).

| Sample | Electron probe Fe wt% · I → II | Retained laser Fe wt% · I → II | Smallest early minus largest late · probe / laser |
| --- | --- | --- | --- |
| FL8012 | 12.106 → 0.979 | 10.537 → 1.145 | 8.610 / 7.470 |
| FL8015 | 6.640 → 1.490 | 5.800 → 0.943 | 1.360 / 0.892 |
| 38 | 6.745 → 0.280 | 5.691 → 0.503 | 2.820 / 2.536 |

These are arithmetic means of spots in solid sphalerite. [Ranges and counts](Vugg-Attica-iron.csv) and [omission tests](Vugg-Attica-gaps.csv) keep the two methods separate. Removing the largest early value and smallest late value is the worst case for the fall in group means after deleting one per generation. That fall remains positive in every eligible comparison. Sample 38 has only one late probe spot and two late laser spots. Directions are descriptive. Spot counts cannot substitute for independent crystals, and these are different analyses on shared specimens.

* [Electron probe](Vugg-Attica-epma.csv) · Match Raw and Processed by sample and LINE in the ESM 2 workbooks. Of 103 raw spots, 100 Fe entries persist unchanged. PLA-7 loses two rows. Sample 46 line 477 changes from 21.8236 to 10.9118 wt% in N15. Cause unresolved. All nine [ESM 1.5 means](Vugg-Attica-summary.csv) round as printed using processed rows. FL8012 I has seven spots on **both** sheets against eight in summary row 6.
* [LA-ICP-MS](Vugg-Attica-laser.csv) · Join Concentrations, Uncertainties (2SE) and Detection limits by source file, reading the generation column by name. Keep the authors’ yellow Fe cell flags, exclude eight such spots and hold one I/II row apart. Divide µg/g by 10,000 for wt%. The internal standard for sphalerite is zinc. [All nine Table 1 geometric means](Vugg-Attica-published.csv) reproduce to printed precision with the remaining 132 spots. The printed n includes flagged spots in the generation. Do not pool the arithmetic and geometric summaries or use a flag on one element for every element.

## Thorikos · a different archive of fluid change

[Scheffer 2016, chapter 7](https://docnum.univ-lorraine.fr/public/DDOC_T_2016_0270_SCHEFFER.pdf#page=194) uses the outcrops in Figure 65 and the growth zones in Figure 72. PDF page references here count the cover. [Table 9, PDF 204](https://docnum.univ-lorraine.fr/public/DDOC_T_2016_0270_SCHEFFER.pdf#page=204) says freezing caused decrepitation in calcite. The salinities for those bands come from Raman spectroscopy.

| Geode calcite | NaCl equivalent, wt% | Homogenization, °C | Inclusion water δD, ‰ |
| --- | --- | --- | --- |
| Core | 8.4–11.6 · mean 10.1 · n 6 | 115–132 · mean 126 · n 10 | −56.0 and −56.3 |
| Rim | 0–6.4 · mean 2.6 · n 25 | 92–137 · mean 113 · n 23 | −46.5 and −49.9 |

**The salinity ranges are separated by 2.0 percentage points.** The rim temperature range contains the entire core range. A lower mean homogenization temperature alone cannot establish cooling. Counts differ and the paper does not identify which cavities contributed to both measurements. We cannot infer a dilution percentage, pressure-corrected trapping temperature or an exact starting composition.

* [Thermal and gas rows](Vugg-Attica-populations.csv) · 46 fields include explicit non-measurements. Pixel anchors reference the embedded 1240 × 1754 scans. Table 10 reports Raman gas proportions in the non-aqueous phase only. A 0–100 mol% CO₂ range does not describe the entire calcite fluid. The paper associates these inclusions with water-rich vapour. No separate gas populations for the two bands are printed.
* [Table 11, both halves](Vugg-Attica-isotopes.csv) · 33 lines preserve blanks and repeats. Water oxygen in fluorite uses CO₂–water equilibration and mass spectrometry (PDF 193 §3.5.5). For calcite, solid δ¹⁸O increases from 12.8 to 17.4‰. The water oxygen values depend on the assumed temperature and fractionation calibration. Repeated entries under Zheng and Horita are alternative reconstructions.
* [Table 13](Vugg-Attica-leach.csv) · Bulk crush-leach uses about 2 g per sample and a Dionex ICS 3000 with AS20 column (PDF 193 §3.6). The geode's molar Cl/Br interval 162–188 is pooled. Neither endpoint can be assigned to a specific zone. **E** in Figure 76 marks epsomite in a reference seawater evaporation sequence. It is not a measured local epsomite inclusion.

[Replay all 18 endpoint checks](Vugg-Attica-tests.csv). For fluorite, use absolute ice melting depression x in °C. The [Bodnar expression in the Expedition 376 methods, equation 2](https://publications.iodp.org/proceedings/376/102/376_102.html) gives 1.78x − 0.0442x² + 0.000557x³. All six endpoints reproduce the table within 0.05 wt%. The −4.6 °C value gives 7.306944 wt% at Thorikos. Table 9 prints 7.3 and the adjacent prose gives 7.2. This checks the reporting scale in a mixed-salt system.

As a separate consistency check take Figure 76's mmol Cl per kg solution, one mole NaCl per mole Cl and 58.44 g/mol. Multiply by 0.005844 to obtain a **hypothetical** NaCl mass percent. Allow 0.05 wt% and the equivalent of half a printed mmol/kg. Ten of twelve endpoints agree at that tolerance, counting both ends of the same Plaka quartz value and comparing it to the approximate 35% in the text. Agreement can reflect common scaling of the data. It supplies no independent chloride assay.

Both Thorikos fluorite rows give a maximum of 2,138 mmol/kg, equivalent on this basis to 12.494472 wt%, well above the pooled 7.3. Table 13 separates 119 and Topo7 while Table 9 pools Thorikos fluorite. The sample linkage, salts and concentration basis need checking. Megala Pefka's Cl/Br upper bound of 159 also exceeds the stated fluorite ceiling of 144 on PDF 210. All conflicting readings are preserved.

## Is the outcrop at Mine 6?

[Exploring Thorikos, PDF 8–9](https://www.thorikos.be/docs/Exploring%20Thorikos%202018.pdf#page=8) has five numbered mine symbols and four shafts. [Plan measurements](Vugg-Attica-plan.csv) use the vector symbol centres and grid lines on each page. The shaft glyph uses its top plus 13.2 PDF points. Mine 3 is discussed in the text. Shaft 3 has its own symbol and cannot fill the missing mine label.

[Stal's survey history, PDF 191 §7.3.1](https://backoffice.biblio.ugent.be/download/4405489/8570862#page=191) mentions conversion to UTM 35N. The datum for the published plan is unresolved. For Mine 6, E 240456.331 and N 4180820.921 give these distances to the [Figure 65 photo coordinate](Vugg-Attica-photos.csv), 37°44′16.40″ N, 24°03′16.55″ E, assuming WGS84 for the photograph.

| Grid hypothesis | Separation |
| --- | ---: |
| Printed Greek grid · EPSG 2100 | 264,274 m |
| WGS84 / UTM 35N · EPSG 32635 | 2.37 m |
| ED50 / UTM 35N · EPSG 23035 | 182 m |

[All 27 comparisons](Vugg-Attica-grids.csv) include the [six unnumbered red symbols](Vugg-Attica-symbols.csv) read from the geographic frame on PDF 19. Under the second interpretation the two shafts S1 and S2 fall within 6 m of symbols, while Mine 6 is nearly 100 m from the nearest. Those marks have no verified one-to-one relationship. The local sketch uses about 45 screen units per 100 m on both axes. Numeric distances use the ellipsoid.

A 2.37 m residual falls inside the roughly 8.5 m symbol width. This is a **location lead**. The figure supplies no link from Mine 6 to a particular sample or underground gallery. The closest MED entry to the photograph is Thorikos Bay slag, 356 m away. The decisive document would be an original survey with datum and sample stations keyed to the same numbered plan.

## Historical coverage and checks

Pleiades contributors, Ancient World Mapping Center and Institute for the Study of the Ancient World. [Credits](https://pleiades.stoa.org/credits) · [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/) · [GIS exports](https://atlantides.org/downloads/pleiades/gis/). Adaptations include filtering, normalized labels, derived present-day map units, material readings and comparisons. Individual place and component links, source credits and radii are retained.

* [839 places](Vugg-Attica-places.csv) · Screen mine-2, legacy mine, quarry, pit and salt-pan-salina types. [846 component rows](Vugg-Attica-locations.csv) preserve source file, row, confidence, radius, provenance and time bounds. The 663 mapped records require a precise place, one certain component, a reporting unit and consistency with a point where supplied. Salt pans and four ambiguous processing or extraction entries are held. The table gives one primary reason per held place. The counts include mixed-use sites. Some 299 mapped records have 10 km radii despite the precision label.
* [Agrileza](Vugg-Attica-valley.csv) · [ToposText 377240QAgr](https://topostext.org/place/377240QAgr) describes marble extraction. Together these add 664 historical references in 28 present-day reporting units. 585 lack a material reading. Another 41 preserve “lead or silver” as alternatives. Greece gains 83 and now has 172 by label, 167 by point and 32 still unplaced yearbook IDs. None of the new references resolves an annual ID.
* [2,191 independent row checks](Vugg-Attica-oxford.csv) · For Wilson's [Oxford mines v3](https://oxrep.site.ox.ac.uk/mines-database), 11 of 1,399 lack coordinates. 113 have at least one new reference within 1 km, 331 within 5 km. In 283 cases the nearest point lies within the sum of two available positive accuracy values. For Russell's [Roman quarries](https://oxrep.site.ox.ac.uk/stone-quarries-database), PDF pages 3–62, the corresponding counts are 90 and 204 of 792. Forty-four quarry rows share exact coordinates with another row in that list. These checks use the full mapped historical set. No distance threshold establishes identity.
* [Five names against two references](Vugg-Attica-addresses.csv) · Russell Q3-13 Agrileza and Q56-9 Thorikos both give 37.738056 N, 24.053611 E. They lie 53 m from the [Pleiades field GPS](https://pleiades.stoa.org/places/503211161/silver-mine-at-thorikos) with a 15 m radius, and 6.97 km from the ToposText point. Wilson M117 Thorikos lies 4.24 km from the GPS. No coordinates were averaged, reassigned or silently repaired.

## Reproduce

From [source/occurrences](source/occurrences), run `python attica.py` for the conditional comparisons, distance tests, arithmetic and packed view using the published tables. `node check_attica.cjs` renders 1,242 selections and checks internal record links. The original [Mineral Layers replay](Vugg-Overprint.md#replaying-all-54-candidates) retains the same 54 inputs.

For original-source replay use the repository Python dependencies plus pyproj, Shapely, pdfplumber, lxml, openpyxl, python-docx and a tar reader supporting 7z. Populate the ignored local paths in the [17-file register](Vugg-Attica-sources.csv), compare bytes and SHA-256 before use, and run `python attica.py --sources` with the same geographic inputs as the mine build. The Pleiades download URL rolls forward. A newer digest means a new edition. The [script](source/occurrences/attica.py) regenerates extracted sheets, vector controls and calculated tables. Scanned readings and caption interpretations are manual transcriptions, so replay checks their transcription logic and calculations. Visual checking still requires the cited pages. The [manifest](provenance.json) pins the public data. The raw workbooks and source PDFs remain with their publishers.
