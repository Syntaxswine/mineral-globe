# Armenia · when two workings share one coordinate

[Compare the five pairs](https://syntaxswine.github.io/mineral-globe/#registers/armenia/pairs) · [Inspect an Aramus quarry plan](https://syntaxswine.github.io/mineral-globe/#registers/armenia/bounds) · [Read a Zod inclusion trail](https://syntaxswine.github.io/mineral-globe/#registers/armenia/fluids/6)

At Sotk, a closest-point search gives the wrong commodity. The [GeoNames gold mine](https://www.geonames.org/13157389) falls inside **two** satellite outlines (MV-8297 and TW-12800). Its nearest solid geological reference is 3.940 km away, for brown coal. Gold is 3.962 km away. The 22 m advantage for coal is tiny against the resolution of the original surveys.

The [1995 coal form](https://www.geo-fund.am/files/mineral_potential_files/2/15011839844437.pdf#page=4) explicitly calls the locality Sotk (Zod). Section 012 reports small-scale coal extraction in 1940. Section 009 gives a 300 × 200 m area. Its [sketch](https://www.geo-fund.am/files/mineral_potential_files/2/15011839844437.pdf#page=3) distinguishes the two Sotk symbols numbered 1 and 3. The [2012 gold form](https://www.geo-fund.am/files/mineral_potential_files/1/14966858313219.pdf#page=5) prints the **same minute pair**, 40°12′ N, 45°57′ E. Keep the historical coal working in the evidence register. A larger-scale plan is needed to locate it independently of the gold workings.

## Five tests of identity

The [paired readings](Vugg-Armenia-pairs.csv) are targeted tests. They do not estimate the prevalence of duplication. Open the covers and printed fields in [the form register](Vugg-Armenia-forms.csv). Older occurrence forms use §007 where many deposit forms use §009.

| Register IDs | Distance between online markers | What resolves or limits the comparison |
| --- | ---: | --- |
| [27 and 1496](https://syntaxswine.github.io/mineral-globe/#registers/armenia/pairs/27) | 39 m | Sotk gold and coal have different documentary histories. A place name cannot assign a specimen. |
| [57 and 1100](https://syntaxswine.github.io/mineral-globe/#registers/armenia/pairs/57) | 1,437 m | Kajaran copper–molybdenum at 1,800–2,400 m versus granodiorite at 1,100–1,500 m. Moving the copper reference to the printed minute pair would put it on the granodiorite marker. |
| [36 and 876](https://syntaxswine.github.io/mineral-globe/#registers/armenia/pairs/36) | 39 m | Hrazdan iron at 1,850–1,925 m and Gagarin clay at 1,960–2,000 m both fall in MV-19831. Their catalogue provinces also differ. |
| [96 and 120](https://syntaxswine.github.io/mineral-globe/#registers/armenia/pairs/96) | 1,544 m | Armavir and Tandzut aggregate. The lithology and elevations overlap. Compare the §012 locality descriptions to dated lease plans before inferring one operation or two. |
| [75 and 428](https://syntaxswine.github.io/mineral-globe/#registers/armenia/bounds/1) | 4,622 m | Two copies of Jrvezh passport 6. Both give Vardashen as an alternative name, the same acceptance signatures and 29 December 1983. [Yerevan p. 3](https://www.geo-fund.am/files/mineral_potential_files/1/14969444912461.pdf#page=3) and [Kotayk p. 2](https://www.geo-fund.am/files/mineral_potential_files/1/14973796455492.pdf#page=2) agree with marker 428 inside MV-21015. One documentary witness. No pin moved. |

## How the census changes

Start with the [Republican Geological Fund](https://www.geo-fund.am/en) and its [passport catalogue](https://www.geo-fund.am/en/passports_of_mines_and_ore_occurrences?page=1). The [map](Vugg-Armenia-map.csv) has 1,465 distinct positions consistent across three languages. There are 855 solid deposits, 553 occurrences and 57 water entries. The English category “mine” is unsafe as a working-status field. The Russian label describes a deposit. The [catalogue](Vugg-Armenia-catalogue.csv) lists 1,401 documents across 94 pages. Hashing the whitespace-normalized Armenian titles gives 1,329 one-to-one title matches, 28 markers in repeated-title groups and 108 without a title match. In the reverse direction 44 documents lack an exact map title. Even unique title matches can refer to duplicate forms.

We compared **53** [first-pass forms](Vugg-Armenia-passports.csv), including metal deposits and a run of construction materials. [Five follow-ups](Vugg-Armenia-followup.csv) and seven further source checks in the form register bring the review to **65 files**. Follow-up selections overlap earlier evidence and have their own denominators. Only the first pass contributed to the census. The working screen required a documentary match, coordinates within 30″ on each axis and evidence of work. It compares the printed values without a datum repair. Whole seconds in this screen reflect the source precision.

| First-pass decision | Files |
| --- | ---: |
| Entered as coarse deposit references | 12 |
| Coordinates disagree | 23 |
| Working status insufficient here | 7 |
| Coordinates outside the regional envelope | 3 |
| Blank or unclear fields | 3 + 2 |
| Repeated Echmiadzin sand title | 2 |
| Shamlugh locality conflict | 1 |

Five metal references have [operator evidence](Vugg-Armenia-extraction.csv) and seven stone, gypsum or aggregate references have historical working status on the cover. The 12 original additions took Armenia to 35 records across four inventories. [Five subsequent passports](Vugg-Marble.md) bring the total to **40 records** across five inventories, with 39 positions classed inside Armenia by the independent country polygons. The [country table](Vugg-country-coverage.csv) still has seven unplaced yearbook IDs. The totals count records, which may describe overlapping operations. No claim of current activity follows from a historical cover.

Follow each of ten company keys from [Armenia EITI table 4.2.1](https://eiti.org/sites/default/files/EITI_final%20report_2023-2024%20-%20ENG%20revised.pdf#page=57) to [4.2.2](https://eiti.org/sites/default/files/EITI_final%20report_2023-2024%20-%20ENG%20revised.pdf#page=59). The two annual ore quantities belong to the company. Keep wet tonnes, dry tonnes and unspecified tonnes separate. Company output alone cannot identify a shaft or settle a disputed coordinate.

* [Shamlugh](https://syntaxswine.github.io/mineral-globe/#registers/armenia/cards/40) passes the minute test but lies 31.133 km from the named settlement. The form mentions Akhtala station. A settlement centre cannot substitute for the historical station.
* [Echmiadzin](https://syntaxswine.github.io/mineral-globe/#registers/armenia/cards/84) has two maps and two forms with the same title. The railway reference in 1984 and the Zvartnots ruins in 1996 are independent leads. Avoid pairing by catalogue order.
* [GeoNames](https://www.geonames.org/) supplies [162 MN, one MNAU and two settlement controls](Vugg-Armenia-geonames.csv) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We added [nearest solid reference distances](Vugg-Armenia-leads.csv) using great-circle centres. Seven mine names have a solid marker within 250 m. None automatically acquire its identity. The separate Open Data Armenia list in the source register lacks shared coordinates and map IDs. It supplies a further search lead only.

## A quarry plan as a test of proximity

[Aramus](https://syntaxswine.github.io/mineral-globe/#registers/armenia/bounds) has four basalt or doleritic basalt markers within MV-21010. In the [2008 Avag plan, PDF p. 2](https://www.geo-fund.am/files/mineral_potential_files/1/14973809889556.pdf#page=2), block 1-A is bounded by five points. [Trace](Vugg-Armenia-block.csv) the perimeter at a raster width of 1,250 px. The grid origin used here is (227,241) px → (8,471,550, 4,455,900) m, with 50 m steps at (536,243) and (227,547). The linear reading accounts for a small scan tilt. It gives about 3,106 m² against 3,180 m² printed, a 2.3% shortfall. Do not rescale it to force agreement.

Treating the grid as Pulkovo 1942 zone 8 places the block entirely inside MV-21010 with about 144 m to the edge. [Distances to the block](Vugg-Armenia-plan.csv) place the 2002 marker 461 roughly 301 m away and the plan’s own 468 about 403 m away. The nearest marker would select a different section. This is a conditional geometry check. The control points, paper distortion and unknown local datum limit the inference. The [display outline](Vugg-Armenia-aramus.json) is simplified only after the test.

The [37 point–polygon pairs](Vugg-Armenia-footprints.csv) include 32 hits on online solid markers, four on GeoNames records and one on a tested first-pass printed position. Printed comparisons exclude disputed repeated titles, out-of-region or unreadable coordinates. Count repeated points separately by source. We used strict containment in the native layer, then edge distances in EPSG:32638. The Tang & Werner screen excludes polygons below 100 m². See [Maus et al. v2](https://doi.org/10.1594/PANGAEA.942325) and [Tang & Werner](https://doi.org/10.5281/zenodo.7894216). The adapted MV geometry and derived MV data here carry [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) with [full attribution and processing history](Vugg-Maus.md).

## Shahumyan · which point and which grid?

[Compare both grids](https://syntaxswine.github.io/mineral-globe/#registers/armenia/grid). The [Kapan report, table 26](https://minedocs.com/21/ShahumyanProject_TR_09302014.pdf#page=127) gives six survey extents with eastings exceeding 8.6 million metres under a WGS84_38N heading. A literal WGS84 UTM 38N calculation misses them all. [Section 4.3](https://minedocs.com/21/ShahumyanProject_TR_09302014.pdf#page=58) describes Pulkovo 1942 Gauss–Krüger zone 8 for government reporting. [Section 10.4.1](https://minedocs.com/21/ShahumyanProject_TR_09302014.pdf#page=103) records a discrepancy with the old network.

Using that second grid with a generic seven-parameter datum transformation, the 1983 map and printed positions miss all six rectangles. The 2009 online point lies inside three. Its printed minute pair, 781 m away, lies inside all six. Yet the online position lies only about **five metres** inside MV-19826, and the printed one is outside both satellite inventories. The local transformation is still unknown and the rectangles may contain empty terrain. The [raw extents](Vugg-Armenia-extents.csv) and [48 trials](Vugg-Armenia-trials.csv) preserve this disagreement. No collar, vein or inclusion inherits a surface position.

## How far can the fluid evidence take us?

The strongest evidence for an overprint at Zod is a texture. Grigorian, Kozerenko and Manucharyants (1981), Armenian SSR Earth Sciences XXXIV(2), pp. 65–73, describe [lines of secondary inclusions](https://arar.sci.am/Content/118168/file_0.pdf#page=5) in productive quartz. These homogenise at **120–140 °C** against **300–340 °C** for the productive group. The lower range belongs to a later fluid in an earlier host. A 15–20% vapour bubble measures volume. It gives no salinity. The paper also describes [pyrite along fractures in magnetite](https://arar.sci.am/Content/118168/file_0.pdf#page=3). Neither observation supplies absolute age or an individual pit address.

[Read the figure](https://syntaxswine.github.io/mineral-globe/#registers/armenia/chart/A03). We recovered 35 Zod, 20 Meghradzor and 36 Tei bars from [figure 1](https://arar.sci.am/Content/118168/file_0.pdf#page=4). Each summarizes a group of measurements. A03 and A28 both appear to read 210/1, but span about 195–220 and 290–305 °C. B05 and B17 both appear to read 316, at about 180–195 and 270–280 °C. Repetition could reflect different populations, or a label issue. The figure alone does not establish the host or stage of a bar. Keep all 91 intervals separate, with [pixel bounds](Vugg-Armenia-pixels.csv) and [17 tentative labels](Vugg-Armenia-intervals.csv). The [bound issue](https://arar.sci.am/Content/379591/Binder1.pdf#page=70) renders identically. It is one observation in two files.

* [Meghradzor](https://arar.sci.am/Content/118168/file_0.pdf#page=7) puts Au–Te quartz after the polymetallic stage. Its reported 250–280 °C range exceeds the common 230–250 °C range of the earlier group. Sorting by cooling would invert the order. Homogenisation temperature alone cannot diagnose reheating.
* [Kajaran, pp. 43–44](https://www.zcmc.am/upload/iblock/249/k3hqk0g4qy3sznpy05p9nrz3qvuvv7s8/15_36414-Kajaran-NI-43_101Technical-Report-FINAL.pdf#page=43) combines SEM cathodoluminescence and microthermometry. Molybdenite accompanies Q2 quartz. B1 brines reach final homogenisation by halite dissolution at 356 ± 8 to 422 ± 10 °C, after disappearance of the vapour bubble. The report gives 42.6–50.7 wt% NaCl equivalent. The aqueous-carbonic group in another vein context gives 3.3–5.2 wt% from clathrate melting. Preserve these methods separately. The authors discuss boiling. These ranges do not document a matched pair of individual inclusions.
* [Yarra et al. 2016, Shahumyan](https://segconferences.org/seg2016/Conference-Proceedings/files/pdf/Poster-Presentations/Abstracts/P067-Yarra.pdf) describe tellurides in fractured earlier sulfides. The stage 2a mean (4.8 wt% NaCl), 2b maximum (13.31) and stage 3 low (1.56) cannot establish a quantitative concentration curve. The [thesis](https://doi.org/10.14288/1.0354449) remains a lead for individual rows.

The [24 group summaries](Vugg-Armenia-fluids.csv) and [growth and survey observations](Vugg-Armenia-evidence.csv) remain separate from pooled assays and simulator recipes. The 1981 narrative and the plotted bars can overlap. Do not add their counts as independent readings. The most useful next measurement is a petrographically labelled, paired temperature and salinity record across a secondary trail and its host.

## Replay

[Source register](Vugg-Armenia-sources.csv) · [20 normalized PDF text fingerprints](Vugg-Armenia-pages.csv) · [Builder and checks](source/occurrences/check_armenia.py) · [Census selection](source/occurrences/armenia.py)

Run from `source/occurrences` with Python, lxml and pyproj. The first command reproduces the comparisons from the published tables. The second requires original inputs plus pypdfium2, Pillow, NumPy, pyogrio and Shapely.

```sh
python check_armenia.py
python check_armenia.py --sources
python check_workings.py
```

Place the 173 original files by source-register filename in `portal82/`. The country illustration uses Natural Earth in `../countries.zip`. The satellite inputs are [world.gpkg](Vugg-Pilares-sources.csv) in `portal70/` and [the projected shapefile bundle](Vugg-footprint-sources.csv) in `tmp/`. Source hashes fingerprint the captured copies. Live HTML may rotate session fields, GeoNames changes and PDF text extraction can vary by library version. Compare stable IDs, title hashes, coordinates and original scan pages when bytes differ. The public tables omit session data.

The source replay checks all three map language versions, catalogue matches, document hashes, EITI company keys and values, figure pixels, selected text anchors and spatial calculations. It renders the article at 2,200 px height in greyscale, finds dark horizontal runs and converts endpoints on each panel’s reversed temperature scale to approximately 5 °C increments. Manual cover readings, form fields, figure labels, control points and interpretations still require human review. The script’s `--write` option intentionally regenerates the study files. It is unnecessary for verification.
