# Iceland · from a quarry number to a single inclusion

[Open the register](https://syntaxswine.github.io/mineral-globe/#registers/namur/quarries/Q18956) · [Trace a chemistry discrepancy](https://syntaxswine.github.io/mineral-globe/#registers/namur/spectra/A171) · [Check Bukuka](https://syntaxswine.github.io/mineral-globe/#registers/namur/archive/B305670)

At [5a82479](https://github.com/Syntaxswine/mineral-globe/commit/5a82479b04d0381f29794482099ea4bc19d5e726) the public map contained **546,817 records**, including 365,664 outside the United States. This edition adds 2,948 Icelandic register points and removes [ASI-995 from the map](Vugg-Nishiyama.md). The [country ledger](Vugg-country-coverage.csv) keeps the source label, point-in-country count, missing material count and unplaced Yearbook IDs separate. Multiple entries can represent one working. None of these counts estimates the fraction of actual mines found.

## How to read Iceland

**[Vegagerðin · Námuskrá](https://www.vegagerdin.is/vegagerdin/gagnasafn/vefthjonustur/namur) · 27 Dec 2026 · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**. We translated selected fields, selected records for the globe, matched permanent numbers, calculated distances and added municipal and coastal checks from [Náttúrufræðistofnun · IS 50V](https://www.natt.is/en/resources/geospatial-data/base-map-data). [Vegagerðin terms](https://www.vegagerdin.is/vegagerdin/gagnasafn/vefthjonustur/skilmalar-vefthjonustur) · [source services, query URLs, retrieval times and SHA-256](Vugg-Namur-sources.csv). This is a snapshot of the road administration’s register. Industrial, private and historical extraction may be incomplete.

[All 3,684 candidates](Vugg-Namur-quarries.csv) preserve the source vocabulary and both coordinate systems. Apply these tests in order, so a record receives one decision.

| Decision | Rows | Evidence |
|---|---:|---|
| Road cut | 239 | STADARFLOKKUN = Skering |
| Status unknown | 291 | EFNISTAKA unrecorded |
| No prior extraction | 108 | Explicit negative |
| Owner objection | 50 | Extraction history insufficient |
| Protection | 23 | Same limitation |
| Conflicting status | 1 | [Uppi á Haga](https://syntaxswine.github.io/mineral-globe/#registers/namur/quarries/Q22918) says in use but also unopened. Test pit 16342 cannot settle this. |
| Outside | 24 | Remaining points missing both independent national outlines |
| Mapped | 2,948 | 2,155 ended, 657 reported in use, 136 exhausted |

The 56 represented municipalities include 2,587 sediment sites, 334 igneous rock sites, 11 mixed sites and 16 without an assigned type. Rock and sediment descriptions are site evidence. They establish neither product quantities nor every extracted commodity. The material field stays empty on 516 points. Registration, edit and restoration dates cannot date the first or last production. Repetition among 2,688 distinct names does not identify the same quarry.

### Position and identity checks

1. Match the WFS GeoJSON to GML feature IDs and every exported property. Read the GML point in ISN93 / Lambert 1993 (EPSG:3057). Compare the source WGS84 point to an independent transformation. Maximum residual 2.86 mm. That measures agreement between formats only.
2. Fetch the five [ArcGIS quarry layers](https://vegasja.vegagerdin.is/arcgis/rest/services/data/namur_fag/FeatureServer) in batches of at most 900 IDs. Reconcile the complete ID lists. Verify the layer geometry against its XY fields, join IDNAMA to FASTNR, then compare both native coordinates and the nine shared attributes. OBJECTID differs from FASTNR in 239 rows. Joining on it would risk assigning tests to the wrong site.
3. Require strict interior hits in the IS 50V land and municipality layers. The same 34 rows miss both, including 10 already held for other reasons. No snapping. The two existing EUR points bring the country total to **2,950**. Of these, 2,774 pass the separate world map test. [176 VGN exceptions](Vugg-point-review.csv) miss the coarser coastline.
4. Keep [all 6,546 surveys](Vugg-Namur-holes.csv) separate. The [three layers](https://vegasja.vegagerdin.is/arcgis/rest/services/data/namur_fag_gryfjurborholur/FeatureServer) distinguish 4,216 test pits, 2,053 boreholes and 277 unspecified tests. Dates range from 1990-10-12 to 2026-12-09 UTC. The 4,402 links cover 614 master numbers, exactly the set with the test flag. Of these, 3,244 tests link to 439 mapped records. The other 2,144 surveys in the export refer to 168 absent parent IDs. No nearest-neighbour substitutions.
5. [611 surveys repeat (200000, 200000)](https://syntaxswine.github.io/mineral-globe/#registers/namur/holes/H5942). Treat this as a possible placeholder. Suppress distance for all 611, including 410 with known parents. Of the remaining 3,992 joined tests, 109 exceed a kilometre in projected distance. This is a review threshold. A parent point need not be an excavation centroid.

### Independent field checks

[Mannvit’s 2022 report](https://www.vegagerdin.is/media/2023/07/nr_1800_888_sprungumyndun-i-grjoti-i-brimvorn-namurannsokn.pdf#page=11) names [six exact register numbers](Vugg-Namur-reports.csv). At Höfðaskarð, §2.4 and Figure 10, the authors put the sampled Efri Höfði working about 150 m west of the earlier entry. Keep the register point and leave the rock sample unlocated.

Fourteen rows say Vikur under SETMYNDUN. Thirteen pass the map tests. [NÍ-98018, PDF p. 3](https://utgafa.natt.is/skyrslur/1998/NI-98018.pdf#page=3) identifies a 1998 licence west of Hekla for Jarðefnaiðnaður hf. Yearbook ISL0005 is a plant in Þorlákshöfn. The company suffix differs. EUR-799 and EUR-800 share the same coarse Hekla coordinates but have different operators. Seek the concession polygon and dated operating records before joining any of them.

## Hoffell granite, Geitafell

[Pilicita et al., Geothermics, 2026](https://doi.org/10.1016/j.geothermics.2026.103637) · [publisher workbook mmc2](https://ars.els-cdn.com/content/image/1-s2.0-S0375650526000428-mmc2.xlsx). These tables come from quartz-hosted inclusions. They have no surveyed relation to the mapped road-material sites.

**[Analyses](Vugg-Namur-spectra.csv) and [channel audit](Vugg-Namur-cells.csv).** Table. S6 rows 5–184 contain 169 fluid analyses and 11 solid-only entries. Rows 185–187 are melt inclusions and excluded. Keep rows even when filenames or sample codes repeat. There are 39 channels in D:AP. Among 7,020 channel positions, 2,190 normalized values are positive. Only 1,908 belong to the fluid rows. Holding four inconsistent rows leaves **1,831 positive fluid values** that reproduce arithmetically. That count makes no claim of analytical accuracy.

For each channel compare the published S6 value to the same cell on cont 1 (the LA-ICP-MS reduction) times its row’s AS factor. The numeric factors follow F / AQ, sodium divided by the cation sum. The introductory description in S6 gives the inverse. Use the workbook formulas for the replay. S6 blanks and cont 1 zeroes are non-detections under the authors’ convention. Preserve the 12 exceptions to their agreement. The other 67 differences are positive pairs that fail the factor test.

| S6 row | Check |
|---|---|
| [87](https://syntaxswine.github.io/mineral-globe/#registers/namur/spectra/A87) | F87 reports 61,461.31 ppm Na, versus 61,465.04 calculated. 29 channels differ. |
| [171](https://syntaxswine.github.io/mineral-globe/#registers/namur/spectra/A171) | 11 discrepancies. All 39 positions reproduce from cont 1 row **172**. |
| [172](https://syntaxswine.github.io/mineral-globe/#registers/namur/spectra/A172) | 14 discrepancies. All 39 positions reproduce from cont 1 row **173**, which also reproduces itself. |
| [178](https://syntaxswine.github.io/mineral-globe/#registers/namur/spectra/A178) | F178 reports 1,247.22 ppm Na, versus 1,247.38 calculated. 25 channels differ. |

The adjacent-row test counts matching non-detections and uses a 0.000001 ppm absolute tolerance. The different filenames and sample codes make a transcription issue plausible. No relabelling. Check the original PYSILLS export before using these rows. Standard deviations on cont 2 and detection limits on cont 3 refer to the reduction. Require unique sample code, filename and class, folding only case and underscore versus hyphen in the class. This recovers the reordered block at 141–146. Leave row 19 unmatched on both sheets and row 137 unmatched for detection limits.

**[Thermal and salinity table](Vugg-Namur-thermal.csv).** S3 has 327 rows, S4 has 80 and S5 has 69. These overlap. Preserve bounds such as >573 °C and >71.06 wt% NaCl equivalent. The brine multiset keyed by depth, grain, Th and class differs at depth 1718, grain 1, S-brine. S3 C258 gives 323 °C and S4 C37 gives 328 °C. Keep both. For S5 prefer freezing (O) over Raman (N) and omit low-quality (+) Raman when K < 1.02. [Row 6](https://syntaxswine.github.io/mineral-globe/#registers/namur/thermal/T5-6) retains a negative Raman result for audit and selects 0.71 wt% by freezing. The seven rejected Raman estimates include six with no substitute. Avoid inferring a one-to-one join between thermal and ablation tables.

[Growth evidence](Vugg-Namur-growth.csv) preserves well sample spellings, the relative ages from replacement and crosscutting, and the distinction between cavity fill and order. The 2025 early and late granite groups have no asserted translation to the 2026 rows. [Nine population summaries](Vugg-Namur-populations.csv) include early B1 means and separate Reykjanes IDDP-2 fluid groups. Core 3’s second generation is **25–30 wt% FeCl₂ equivalent**. Keep this separate from NaCl equivalents. Wetting makes the vapour minima unreliable endmembers. None of these comparisons validates a simulator recipe.

## Bukuka · a plan still needed

[15 catalogue entries](Vugg-Namur-archive.csv) include 309229 already reviewed. B. V. Bubyakin’s 1956 campaign appears in 1957 under [305670, row 21](https://reports.geologyscience.ru/reports_full_list.php?npage=2519) and [122104, row 8](https://reports.geologyscience.ru/reports_full_list.php?npage=22401). Different accessions may describe one report. [300465, row 18](https://reports.geologyscience.ru/reports_full_list.php?npage=9853) concerns ore structure at both Bukuka and Belukha. Index 413952 has incompatible years. The title of 65756 appends Chelyabinsk while its locality field gives Chita. Keep these as search leads.

The index pages expose metadata. The linked fund records did not yield reports or plans. The repository copy of the 2019 paper matches the TPU PDF byte for byte. [Historical 3/56](https://syntaxswine.github.io/mineral-globe/#registers/fjord/archive/P11) belongs to pit 18. [Buk-4](https://syntaxswine.github.io/mineral-globe/#registers/gravel/fluids/B13-1) still lacks a working number. A dated survey plan could locate the historical working. Joining to the modern sample would also require a specimen log, coordinate or explicit cross-reference. No mine pin or sample identity inferred from the shared locality.

## Reproduce

From `source/occurrences`, [namur.py](source/occurrences/namur.py) defines the joins and [check_namur.py](source/occurrences/check_namur.py) tests the counts, keys, offsets and cell calculations. Run `python check_workings.py` against the published payload. Add `--sources` in a full source checkout. Source downloads stay outside the repository. Recreate each manifest path with its original bytes and adjacent `.url` and `.time` files. Live services may have changed. Check hashes before replay. PDF page hashes use the text from the existing PDFium reader. Catalogue row hashes cover the JSON array of space-normalized cells in source order (UTF-8, ensure_ascii=False).
