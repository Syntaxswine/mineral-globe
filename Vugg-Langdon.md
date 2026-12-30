# Can different fluids give the same answer?

[Move the two sliders](https://syntaxswine.github.io/mineral-globe/#registers/langdon) · [Try the 15 sample sets](https://syntaxswine.github.io/mineral-globe/#registers/langdon/cases/clean) · [Check a grid](https://syntaxswine.github.io/mineral-globe/#registers/langdon/grid/24) · [Files and hashes](Vugg-Langdon-sources.csv)

**One apparent requirement disappears when we admit another mineral host.** In the [original Pennine comparison](Vugg-Fells.md), the fluorite recipe can only be reproduced by a mix that includes the Langdon barite extract. The two tests below show what it takes to change that answer. They use the same [archived recipe](https://github.com/Syntaxswine/vugg-simulator/commit/da1d0b9e0f2845a2d16e503883e3e7144be84174) and leave Vugg unchanged.

## First check what the laboratory reported

[Kraemer et al. (2019)](https://doi.org/10.1016/j.oregeorev.2019.03.014) give 47 Alston and 38 Askrigg bulk crush-leach records in [supplementary Tables 1 and 2](https://ars.els-cdn.com/content/image/1-s2.0-S0169136818308989-mmc1.docx). The [443 nonblank concentration cells](Vugg-Langdon-limits.csv) retain the printed values in µg/kg as analysed. Treating the approximate ppb limits on [PDF p. 10](https://eprints.whiterose.ac.uk/id/eprint/144563/2/Pennines%20-REE.pdf#page=10) as mass fractions flags seven cells.

* [Settlingstones #45](https://syntaxswine.github.io/mineral-globe/#registers/langdon/records/45) has K 12 against about 20 and Br 0.8 against about 1. Its high Cl/Na gives it considerable influence. Both new comparison groups omit it. The original 34-row experiment remains reproducible.
* Five Askrigg Br results range from 0.61 to 0.83 against about 1. These do not enter the Alston test. No flagged cell has been zeroed or replaced by a limit.
* The paper discusses repeat analyses of extracts. Neither this precision statement nor barite stretching on PDF p. 13 identifies the fluid in a particular growth band.

## What must supply the sodium?

Use Na 80, Cl 200 and K 15 for `reactivated_fluorite_vein` on the [same mass basis](Vugg-broth-audit.csv). At fixed Cl/Na 2.5, seek K/Na 0.1875. [Every row set and limit](Vugg-Langdon-tests.csv) is indexed by the one-based [extract register](Vugg-Fells-ratios.csv).

| Extracts allowed | Number | Result at the published values |
| --- | ---: | --- |
| Original hosts, omitting #45 | 33 | Langdon #39 must supply 21.59–38.54% of Na |
| As above, also removing #39 | 32 | Maximum K/Na 0.11913 |
| All Alston hosts, omitting #39 and #45 | 45 | Dorth Gill #31 and #32 jointly supply 11.52–80.91% of Na |
| As above, removing both Dorth Gill rows | 43 | Maximum K/Na 0.17758 |
| Dorth Gill pair alone | 2 | K/Na 0.24314, too high |

Either Dorth Gill quartz row can be omitted individually. The alternative depends on access to at least one of them. Restrict labels to AL96 and remove #39 while reinstating the suspect #45. The maximum rises to 0.18518, or 0.18661 allowing half a last displayed place per assay. A hypothetical ±1% allowance raises the upper envelope to 0.18892. Those two sensitivity checks vary Na, Cl and K together at each row’s box corners. They do not establish analytical errors or uncertainty in Li and Br.

### What would another measurement tell us?

Weight each extract by its share of the **sodium mass**. Its Cl/Na, K/Na, Li/Na and Br/Na contribute with the same weight. Nonnegative weights sum to one. Fixing the first two ratios leaves three linear equalities including the sum. Extremes can therefore be represented with at most three contributing extracts. The [calculation](source/occurrences/langdon.py) enumerates feasible triples with exact fractions, projects them onto the Li/Na and Br/Na plane and checks that every triple lies in the resulting [polygon](Vugg-Langdon-vertices.csv). The 33- and 45-row sets give 252 and 867 feasible triples respectively.

At **Li/Na 0.0115 and Br/Na 0.015**, both groups fit all four ratios. These two extra targets are hypothetical. Vugg supplies neither. [Exact solutions](Vugg-Langdon-witness.csv) reconstruct all four ratios from rows 3, 6, 12, 18, 39 and 47 in one group and 2, 6, 18, 24, 31 and 43 in the other. The browser interpolates inside triangles for other slider settings. Displayed percentages are rounded.

**Withhold West Rigg quartz #24 and the two polygons no longer touch.** The calculation finds a separating edge by exact arithmetic at the printed values. That result motivates checking the sample label. It cannot establish an actual mixture, geological coevality, fluid volumes or an age for mineralization. Even the two extracts labelled AL96-13 at Langdon could sample different generations.

### Which measurement could separate the alternatives?

Even with #24 withheld, the Li/Na intervals still overlap at roughly 0.00921–0.00982. The Br/Na intervals also overlap. Either measurement in isolation can therefore be ambiguous. Measure **both on the same extract**, alongside the same Na, Cl and K determinations.

One way to check the separation is to subtract 0.30 times Br/Na from Li/Na. At fixed Cl/Na and K/Na, this linear combination reaches its extremes at the [listed vertices](Vugg-Langdon-vertices.csv). The 33-row minimum is 0.00684388 (clean vertex 10, rows 12, 39 and 47). The 44-row maximum is 0.00626500 (hold vertex 8, rows 18, 27 and 31). Restoring #24 raises the second maximum to 0.00741135 (other vertex 7, rows 18, 24 and 31). The two sets again admit a common solution.

The coefficient was chosen **after** inspecting these data to illustrate the gap. It has no independent geological significance. A position on one side of the gap alone cannot show that a point lies inside a particular polygon. This is a reason to check the West Rigg label and obtain paired replicate measurements for a documented generation before assigning any fluid.

## Check the field labels before choosing a fluid

[Cann & Banks (2001)](https://doi.org/10.1144/pygs.53.3.187), printed p. 190, Table 2, provides [25 earlier label groups and nine salinity entries](Vugg-Langdon-earlier.csv). These are provisional readings of [the accessible text layer](https://www.academia.edu/30599594/Constraints_on_the_genesis_of_the_mineralization_of_the_Alston_Block_Northern_Pennine_Orefield_northern_England). An original scan is still needed, especially for the AL96-14 lower endpoint. F, Q, C, B and S identify fluorite, quartz, calcite, baryte and sphalerite. None of these salinities is assigned to a later extract.

* West Rigg AL96-5 has NY 908 393 in the earlier table and the 2019 fluorite row. Quartz reads NY 903 393, 500 m west. The earlier salinity is for calcite. The field notebook, split list or a scan showing the original grids would distinguish a transcription difference from separate sampling positions.
* Settlingstones AL96-21 reads NY 842 682 in the earlier table, 4 km north of NY 842 642 in the supplement. The northern square contains BGP-5084 and the memoir’s Frederick Shaft grid. Both coordinates survive. Proximity cannot select the specimen’s location.
* AL96-24 and AL96-26 exchange mine names in the later paper’s prose. Compare PDF pp. 17, 18 and 27, the supplement and the earlier label table before assigning Hilton or Cambokeels.

The [480 solid fields](Vugg-Langdon-solids.csv) use supplementary Tables 4 and 5 with one-based XML table, row and column positions. Blanks, BaO text, below-detection marks and replicates remain distinct. [Ten solid isotope rows](Vugg-Langdon-isotopes.csv) come from Table 6. Thermal ionization results retain both printed 2σ fields. Only label matches to fluorite are offered. A bulk extract can combine inclusions from several stages.

## Which observations establish order?

[Dunham’s northern memoir](https://webapps.bgs.ac.uk/Memoirs/docs/B01796.html) supplies two revealing contrasts. The [passage register](Vugg-Langdon-passages.csv) gives one-based HTML paragraph positions or PDF pages and text fingerprints.

* **Settlingstones, paragraph 1832.** Platy pseudomorphs and surviving sulphide bands support replacement of baryte by witherite. Dragged mineralization and slickensides record movement after some vein fill at Grindon. Neither observation identifies the trapping stage of AL96-21.
* **Langdon, paragraph 1659.** A crosscut connects the Shop Level to West End and North Slit. It records human access. Baryte in the north and south and purple and amber fluorite centrally are a lateral contrast. The next useful observation would be a labelled cut surface showing how the two hosts meet. The [loose iron ore](Vugg-Langdon-iron.csv) at Langdon Moss belongs to Table 64 column 3, including Fe₂O₃ 62.91 with no displayed unit. Its 10 m grid cell stops 50 m south of the AL96-13 cell. We keep all three columns of solid results separate from inclusion chemistry.

### How many workings are represented?

The [English register](Vugg-Langdon-workings.csv) adds 257 scheduled areas and 21 memoir references. They are records of evidence. A shaft can serve several veins, a single mine can have many openings and a designated area can include several workings. There are **no identity merges** here.

1. Compare the complete ID response against 11 pages of [Historic England’s Scheduled Monuments layer](https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/ArcGIS/rest/services/National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer/6). Check for a stable edition before and after retrieval. Of 20,007 entries, the title screen returned [500 candidates](Vugg-Langdon-monuments.csv). Review leaves 98 contextual entries and 145 unrelated or landmark references outside the map. Titles can omit working evidence. This is partial coverage.
2. Read the 500 full polygons in ten batches in British National Grid, EPSG:27700. Compare object IDs, attributes and areas. A roster fingerprint binds manual decisions to the reviewed titles. Every mapped official point is inside its own polygon, though 23 differ from the supplied text grids. Retain both. The only outside point among all 500, Tunnel Quarry 1409857, remains in context. Material is specified for 182 mapped areas and three memoir references. A colliery label alone did not supply a material.
3. The [663 strict interior pairs](Vugg-Langdon-interiors.csv) cover 101 areas. Measure edge distance in metres. [Sample intersections](Vugg-Langdon-cells.csv) use the entire 100 m square against all 257 polygons. Fourteen extract rows across ten squares intersect seven protected areas. [Pike Law](https://syntaxswine.github.io/mineral-globe/#registers/langdon/area/1015835) contains both the Pike Law and Flushiemere squares. Only the [illustrations](Vugg-Langdon-windows.json) clip and simplify the shapes. They use an 800 m window and offsets from the southwest corner of the sample square.
4. Plot [memoir grids](Vugg-Fells-memoirs.csv) at cell centres. Keep doubtful locations, including a plan without a located portal, off the map. [Three coastal points](Vugg-point-review.csv) have no interior match on the coarser world layer. HEM-1013273, HEM-1017779 and HEM-1021324 remain source-labelled GB. The [country register](Vugg-country-coverage.csv) now carries 145,789 UK records. Of 449 UK Yearbook IDs, 204 still need placements.

© Crown Copyright 2026. Contains Ordnance Survey data © Crown copyright and database right 2026. Released under OGL. Contains British Geological Survey materials © UKRI 2026.

## Could pit 18 be recognized by a spectrum?

[Compare columns 11 and 7](https://syntaxswine.github.io/mineral-globe/#registers/langdon/pit/7) in [Ontoev (1964), printed p. 137, Fig. 2](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4). A visual reading of the bismuthinite diagram checked against 300 dpi Poppler and PDFium renders records [182 cells](Vugg-Langdon-spectrum.csv) and [14 column comparisons](Vugg-Langdon-pit.csv). The 128 resolved strokes indicate marks on paper. Missing marks are not chemical zeros. Line lengths do not supply concentrations here.

Column 11, pit 18 specimen 3/56, differs from column 7, vein 3 specimen 558/56, only in the Cd mark. The text places third-generation bismuthinite after pyrrhotite and before chalcopyrite. The figure does not assign that sequence to the individual specimen. [Redina et al. (2019), PDF p. 7](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=7) report primary and pseudosecondary quartz inclusions in Buk-4, rows 13–15. The solid spectrum supplies no chain of custody for the quartz. A collection ledger, specimen ticket or sampling map tying Buk-4 to an opening remains the discriminating evidence.

## Replay

Run from `source/occurrences`. The [reader](source/occurrences/langdon.js) uses [one bundled study](Vugg-Langdon.json). The [script](source/occurrences/langdon.py) checks the public tables with `python langdon.py` in the prepared globe workspace. The pinned recipe and the Pennine inputs follow the [Fells setup](Vugg-Fells.md). For `python langdon.py --sources`, restore the 32 registered files at the relative paths with matching SHA-256 and use the original spatial, PDF and XML dependencies, including pdftoppm. A changed service response needs a new review. The script cannot verify the inaccessible scan by replaying the earlier text transcription. Only use `--write` to regenerate after checking the source edition.
