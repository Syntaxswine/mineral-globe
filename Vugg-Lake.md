# Geita · from a mark on the map to a fracture in quartz

[Explore Tanzania](https://syntaxswine.github.io/mineral-globe/#lake) · [Read a survey symbol](https://syntaxswine.github.io/mineral-globe/#registers/lake/areas/TZM-052) · [Find the later pit](https://syntaxswine.github.io/mineral-globe/#registers/lake/pits/TZM-201) · [Check the salt diagram](https://syntaxswine.github.io/mineral-globe/#registers/lake/fields/3b-High)

**Which opening supplied the sample?** A drill number links two chapters of a thesis. An operation name connects the hill to a production series. Neither tells us which surface opening to click. The globe keeps those links at the resolution of the evidence.

## Northwest Tanzania in 2018

Source: IPIS – International Peace Information Service vzw. [Project and report](https://ipisresearch.be/publication/mapping-artisanal-small-scale-mining-northwest-tanzania/) · [January 2019 map, large PNG](https://ipisresearch.be/mapping/webmapping/resources/img_maps/190123_tza_dgd_mining_a0.png) · [ODC Attribution 1.0](https://opendatacommons.org/licenses/by/1-0/). See the [earlier Tanzania study](Vugg-Tanzania.md) for coverage and access.

The overview gives both 450 and 447 sites. The [January](https://ipisresearch.be/wp-content/uploads/2019/01/1901-ASM-Tanzania_web%C2%AE.pdf#page=25), [May](https://ipisresearch.be/wp-content/uploads/2019/01/1905-ASM-Tanzania_web.pdf#page=25) and [June](https://ipisresearch.be/wp-content/uploads/2019/01/1906-ASM-Tanzania-web.pdf#page=25) files have different hashes and repeat one [table](Vugg-Lake-survey.csv). Count any one grouping once.

| Grouping | Components | Sites |
| --- | --- | ---: |
| Region | Geita 166, Shinyanga 60, Mara 106, Kigoma 115 | 447 |
| Mineral | Gold 337, diamonds 5, limestone 84, salt 11, other 10 | 447 |
| Activity | Mining 150, processing 131, both 166 | 447 |

All three recounts give 84,902 dry-season workers and 70,569 rainy-season workers. PDF page 24 gives 64,618 during the rains. The difference of 5,951 persists across the files. A row export and the authors' counting rules would help resolve it. The original site-level data remain unavailable here.

### Reading the map

The [colour key](Vugg-Lake-key.csv) records seven exact fills, sample pixels and counts before and after masking the insets and legend. On the 14,043 × 9,933 image, expand visible fill by two pixels and join eight-connected components. Measure boxes and colour counts on the original pixels. A one-pixel expansion yields 131 groups, two yields **123**, four yields 117. Twenty mapped groups change membership. Neither the group count nor the amount of coloured ink measures site count. Symbols can obscure each other.

The [123 groups](Vugg-Lake-areas.csv) include 97 gold, 16 limestone, two diamond, two salt and six other marks. The two diamond references reproduce TDF-1 and TDF-2. Keep TZM-012 off Earth at the shoreline and TZM-022 off Earth where a partial star appears below the Kukirango label. Dashed rectangles around the 121 plotted references bound the printed symbols. The widest diagonal is almost 13 km.

Independent linear fits to longitude and latitude ticks give a maximum omitted-tick residual of 0.50003 pixel. [Control points](Vugg-Lake-controls.csv) test registration only. Rounding the label to 0.01° moves TZM-057 from Geita to Chato under the [district screen](Vugg-Lake-sources.csv). Both labels survive. Compare all 88 [assessment positions](Vugg-Tanzania-sites.csv) to the boxes, clamping longitude and latitude separately before measuring the gap on WGS84. [38 pairs](Vugg-Lake-near.csv) involve 33 distinct assessment IDs. Twenty-two pairs fall inside ten boxes. Sixteen more fall within 1 km outside. One box, TZM-052, contains eight points. None of these tests identifies a named user of a chemical.

## Which pit, in which year?

The [AngloGold Ashanti filing](https://www.sec.gov/Archives/edgar/data/1973832/000197383226000062/geitatechnicalreportsumm.htm) describes one operating open pit and three underground mines at year-end 2025. [Figure 3.2](https://minedocs.com/32/Geita-TR-12312025.pdf#page=23) includes older excavations. [Twelve selections](Vugg-Lake-pits.csv) sit on tan fill in the native 2,047 × 1,447 image, PDF object 580. Star and Comet has two selections with a shared history. Names qualified as vicinity refer to nearby features. The points have no claim to be shafts, centroids or exact boundaries.

* Fit metre ticks on each axis. PDF page 20 describes geographic coordinates. Page 65 supplies a drill-collar convention. Applying Arc 1960 / UTM 36S (EPSG 21036) and the onshore Tanzania transformation (−175, −23, −303 m) to the plan is conditional. Interpreting the same grid as EPSG 32736 shifts each label about 314 m. Decimal places allow a replay.
* Three additional selections in Figure 6.19 (PDF 58, object 638) differ by 54, 98 and 21 m in the common grid. Separate interior selections cannot determine the datum. Nine of twelve labels fall on the same four [Maus et al. mining-land polygons](https://doi.org/10.1594/PANGAEA.942325) under both readings. [Containment results](Vugg-Lake-land.csv) carry [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). A footprint can contain several excavations.
* For each position, [find the nearest assessment](Vugg-Lake-assessment.csv) on the WGS84 ellipsoid under both conventions. All twelve nearest IDs persist. TSP-7038, Nambamoja Fine Holdings, lies about 155 or 314 m from TZM-201. The [2018 assessment](https://www.pureearth.org/wp-content/uploads/2021/04/Tanzania-TSIP-Report-UNIDO.pdf#page=26) predates the April 2021 start of Nyamulilima. Its relationship to the later excavation remains unknown.
* [Table 5.1](https://minedocs.com/32/Geita-TR-12312025.pdf#page=29) covers the operation. The [26 annual entries](Vugg-Lake-annual.csv) sum to the printed 128,577,368 tonnes milled and 12,568,908 ounces of gold over 2000–2025. The totals stay with Geita.

The [country register](Vugg-country-coverage.csv) retains 161 Tanzania records and the public inventory retains 781,907 records worldwide. The new layer has 133 selectable references. Adding those to the mine count would mix printed symbol groups, historical positions and repeat views of known workings.

## Two fluids under the microscope

Van Ryt's [2019 thesis](https://doi.org/10.25903/5ef146396bcce) follows quartz in altered diorite. The [sample trail](Vugg-Lake-sample.csv) goes from Table 4.1 on PDF page 90, via Fig. 4.8 and Table 4.2, to [the selection on PDF 125](https://researchonline.jcu.edu.au/63541/1/JCU_63541_Van_Ryt_2019_thesis.pdf#page=125). Ditto marks carry GHDD-0302 down to 302-13A, depth 168.3 with no unit in the header. Chapter 4 repeats 302-13A-168.3. Chapter 5 names GHDD0302-13A. Same hole, suffix and lithology make a common parent sample probable. The exact slice and opening remain unknown. A separate 226-02 depth conflict (293.0 versus 256.3) remains open.

[Nine texture observations](Vugg-Lake-growth.csv) include silicification along the fabric, later gold-bearing microfractures and a tension vein cutting most of them. Locally the two merge. Aqueous type 2b occurs in the microfractures. Type 3b spans several stages of vein growth. Pyrite 2b is a separate classification. The [252 solid assay cells](Vugg-Lake-assays.csv) preserve PDF boxes and the change from Ti to Se in the table headings. Of these, 245 are numbers and seven are below detection. S07 gives mean pyrite Au 3.3 and Te 57 ppm. A solid mean cannot set a dissolved concentration.

### How much of the salt is sodium chloride?

Read **f = mass NaCl / (mass NaCl + mass CaCl₂)**. A fraction of 0.42 means 42% of the salt by mass. The total salt content of the fluid is a different quantity.

| Evidence | Type 2b | Type 3b |
| --- | ---: | ---: |
| Table 5.1, PDF 134, whole aqueous types | 0.55–1 | 0.45–1 |
| Results, PDF 136 and 140, high salinity | < 0.45 | < 0.45 |
| Summaries, PDF 11, 120, 149 and 153 | > 0.45 | > 0.45 |
| Figure 5.9, conditional caption maximum | 0.47 | 0.42 |
| Largest f in high-salinity fill | 0.46953 | 0.41965 |
| Pixel at that maximum | 415, 427 | 1264, 432 |
| Local ±3 pixel sensitivity | 0.46304–0.47593 | 0.41288–0.42633 |

[Ten passages and their context hashes](Vugg-Lake-statements.csv) · [Calculated fields](Vugg-Lake-fields.csv) · [Original figure](https://researchonline.jcu.edu.au/63541/1/JCU_63541_Van_Ryt_2019_thesis.pdf#page=137)

On the native 1,733 × 836 image (object 1113), identify connected fills larger than 1,000 pixels at gray 102 and 179. The apex has y = 25, the 40 wt% baseline y = 730. For each pixel compute h = (y − 25) / 705, total salt = 40h wt%, and f = (x − apex × (1 − h) − left × h) / ((right − left) × h), using the three horizontal coordinates in the field table. The outline shown on screen is simplified. The extrema use actual fill. The same two maxima survive restricting the high fields to above 20 wt% salt.

The caption assumes a common parent salinity. Under that condition the vein field stays below 0.45 while the microfracture field crosses it. The three-pixel check addresses local readout sensitivity only. The diagram reproduces the caption. It cannot settle the conflict in the prose or recover an individual analysis.

[66 histogram bins](Vugg-Lake-bins.csv) preserve figures 5.8 and 5.11 E and F, PDF 136 and 139. Scan five columns per bar from the baseline, bridge separators up to five pixels and use the median top. The heights agree with integer counts to within three pixels. Pool stack colours. The 42 and 101 final ice-melting observations cannot be paired with the 29 and 76 aqueous homogenisation observations from histograms. Plotted bins and textual limits remain separate. Individual inclusion rows, sample identifiers and the original phase-model calculation would be the next discriminating evidence. No Vugg recipe changed.

## Replay

The [ten source fingerprints](Vugg-Lake-sources.csv) give local paths, lengths and URLs. The [51 page checks](Vugg-Lake-pages.csv) record normalized text, grayscale render at 144 dpi and PyMuPDF version. Original files remain external. Use the existing [Tanzania study](Vugg-Tanzania.md) and [Maus land study](Vugg-Maus.md) inputs. Run from [source/occurrences](source/occurrences). For source replay install the project's geographic dependencies, including PyMuPDF, NumPy, OpenCV, Pillow, pyproj and Shapely.

```sh
python lake.py
node check_lake.cjs
# With the original files at the registered paths
python lake.py --sources
# With Playwright and Chromium or CHANNEL=msedge
node check_lake.cjs --browser
```

The [map script](source/occurrences/lake.py) separates symbol groups and pit selections. The [laboratory script](source/occurrences/lake_study.py) checks figure pixels, table headers, sample notes and summaries. Use `--sources --write` only for deliberate regeneration. The public manifest checks the tables, and the full mine replay verifies that no TZM reference entered the inventory.

## Parallel archive check · Bukuka

The searches `Букукинское месторождение "Бук-4" Редина Бортников` and `Букукинское месторождение шурф №18 Онтоев` returned a [deposit lead](https://nedradv.ru/nedradv/ru/find_place?obj=82e0738e5eece7020df2249a67e117c1) already covered by the [archive register](Vugg-Bukuka-catalogue.csv). [Ontoev's specimen 3/56](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) connects to pit 18. The [2019 quartz sample Бук-4](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5) still needs a collection log or a vein plan tying the two identifiers together. [Earlier investigation](Vugg-Taiga.md).
