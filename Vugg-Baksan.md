# From a mine name to a trapped fluid

[Start with Oyu Tolgoi](https://syntaxswine.github.io/mineral-globe/#registers/baksan/sites/MNG036) to compare a mapped facility with a yearbook entry. At [Tyrnyauz](https://syntaxswine.github.io/mineral-globe/#registers/baksan/timeline) the links go deeper. Two products share a map point, the records disagree about operation, and two generations of mineral replacement run in opposite directions.

## Where the additional 1,146 points come from

USGS records a facility once for each of several products in some cases. Group the [individual rows](Vugg-Baksan-features.csv) by FeatureUID within their release. Give each [facility](Vugg-Baksan-sites.csv) a marker only when the coordinates agree and the country passes the globe's [land test](Vugg-methods.md#world-coverage-by-source-label). A marker can cover several workings, or represent an operation that already has a marker from another inventory.

| USGS layer | Completed | All rows | Mines and quarries | IDs | Multiple positions | Check country | Mapped |
|---|---|---:|---:|---:|---:|---:|---:|
| [China](https://doi.org/10.5066/P9HK2K8I) · CNP | 2022-08-15 | 2,424 | 811 | 573 | 26 | 1 | 546 |
| [Indo-Pacific](https://doi.org/10.5066/P13YRCDU) · IPP | 2023-08-31 | 1,573 | 754 | 628 | 2 | 26 | 600 |
| Both | | 3,997 | 1,565 | 1,201 | 28 | 27 | 1,146 |

The dates come from each Mineral_Facilities XML. China describes the industry in 2019. Neither date establishes when an individual site last operated. The [category screen](Vugg-Baksan-screen.csv) excludes 2,432 rows for processing, oil and gas, refining or petrochemicals, and separately classified brines. The [Indo-Pacific overview](https://pubs.usgs.gov/of/2026/1018/ofr20261018_pamphlet.pdf#page=9) uses broader categories. Brunei and Singapore contribute no rows to this selection.

* China contributes 546, Malaysia 244, Vietnam 58, the Philippines 50, Mongolia 43, South Korea 32, New Caledonia 31, Timor-Leste 30, New Zealand 29, Burma 26, Bhutan 19, Sri Lanka 15, Papua New Guinea nine, Fiji five, Solomon Islands four, Bangladesh and Taiwan two each and Nauru one. [Timor-Leste and Solomon Islands](Vugg-country-coverage.csv) gain a second source each, bringing them to 37 and five records respectively.
* USGS labels 652 positions approximate and 494 exact. Even an exact facility location can refer to an entire complex. [CHN1093](https://syntaxswine.github.io/mineral-globe/#registers/baksan/sites/CHN1093) reports Nei Mongol, China, but its point falls in Mongolia. Check the location source before moving the marker. Near coasts, a failed land test can also reflect the basemap scale.
* 986 mapped IDs have assumed activity, 92 suspension, 45 development and 22 care and maintenance. [Wenshandulong](https://syntaxswine.github.io/mineral-globe/#registers/baksan/sites/CHN1903) has two statuses at one position. OBJECTID 2347 reports assumed activity for tin and 2348 reports suspended zinc. Keep the product attached to the status.

### Two ways to test an apparent match

At [Gold Ridge](https://syntaxswine.github.io/mineral-globe/#mine/IPP-SLB002), INDOPAC OBJECTID 1171 gives 9.5939° S, 160.1298° E. This point falls inside [Tang & Werner footprint 17386](https://syntaxswine.github.io/mineral-globe/#mine/TW-17386). The [plant](https://syntaxswine.github.io/mineral-globe/#mine/SB-1) is 2,749.88 m away on WGS84 and [493.53 m outside](Vugg-methods.md#a-point-outside-an-outline) that footprint in UTM 57S. Both positions can describe the operation. Neither fixes a specific pit. The yearbook retains the plant reference.

[New Zealand](Vugg-Matapu.md) now has 7,146 positions in the shoreline review. The [500 m comparison](Vugg-QMAP-neighbours.csv) with QMAP now covers 898 pairs. One new neighbour of M1777 is the Martha Underground Mine at Waihi, IPP-NZL026, 381.64 m away. Keep the names separate until a plan or survey establishes identity.

The first 27 New Zealand points in this layer are inside both coastlines. Two further New Zealand points fail the coarser test. A separate [Topo50 replay](source/occurrences/check_baksan.py) using the [LINZ island files](Vugg-QMAP-shore-sources.csv) puts [Waikato North Head, OBJECTID 968](https://syntaxswine.github.io/mineral-globe/#registers/baksan/sites/NZL032) inside North Island polygon 9133 and [Rockies, 977](https://syntaxswine.github.io/mineral-globe/#registers/baksan/sites/NZL041) inside South Island polygon 8771. That resolves the land question at this scale. The Waikato feature's own map citation points to 37.351784° S, 174.733635° E, **2,045.66 m** from its listed 37.355° S, 174.7109° E. The [subsequent footprint and title review](Vugg-Waikato.md) supports mapping both USGS coordinates at operation scale. Both remain Natural Earth exceptions.

## When the same ID names two places

The [2024 yearbook](https://doi.org/10.5066/P1KEQASH) has its own numbering. In all 88 cases where a Chinese facility ID recurs, the names differ. [CHN0014](https://syntaxswine.github.io/mineral-globe/#registers/baksan/links/CHN0014-CHN0014) is Longqiao Mine in Anhui in the GIS release and a site in Wenshan, Yunnan, in the yearbook. A different name alone cannot prove that two operations are distinct.

The [300 comparisons](Vugg-Baksan-links.csv) include shared ID strings and name matches within a country, ignoring case and repeated whitespace. We accepted 44 after checking place, a single yearbook candidate, a shared operating entity and a shared commodity. [Oyu Tolgoi](https://syntaxswine.github.io/mineral-globe/#registers/baksan/links/MNG036-MNG0020) links MNG036 to MNG0020. Check the district first for PHL031 and MNG049. A [separate check at Saru Quarry](Vugg-Reef-links.csv) places FJI0007 at IPP-FJI006. Its stone categories differ in specificity. Existing placements retain their original sources.

A separate [24 comparisons](Vugg-Baksan-legacy.csv) use exact names within country against [USGS Northern and Central Eurasia, 2007](https://pubs.usgs.gov/of/2010/1255/). Ten supply area references, one had a placement and 13 remain open. Review [the original precision definitions](https://pubs.usgs.gov/of/2010/1255/NCEURA_DD/USGS_ofr2010_1255_meta.txt) at lines 382–393. Even a fixed position on this regional map can coincide with another enterprise. KAZ0086 is an area link with a differing product list. KAZ0085 and KAZ0087 still need a plan to separate the two workings. At the time of the Baksan release, 775 of 6,380 [yearbook IDs](Vugg-Yearbook.csv) had a reviewed location, covering 1,003 commodity entries.

## Tyrnyauz in the Baksan valley

[Read the 11 dated entries](Vugg-Baksan-timeline.csv) as a history of reports. An [industry retrospective](https://www.vnedra.ru/glavnaya-tema/tyrnyauz-vozrozhdenie-legendarnogo-mestorozhdeniya-12564/) describes bankruptcy and a production halt in 2001. [Deposit passport 1398](https://reports.geologyscience.ru/kadastr_view_one.php?id=1398) gives 43.4166° N, 42.9153° E in 2002 with explicit uncertainty of ±60 arcminutes. Its apparent precision cannot refine the location.

The 2007 inventory marks both the [molybdenum mine, position 510](https://pubs.usgs.gov/of/2010/1255/pdf/USGS_ofr2010_1255_table.pdf#page=16) and [tungsten complex, 613](https://pubs.usgs.gov/of/2010/1255/pdf/USGS_ofr2010_1255_table.pdf#page=19) active at an approximate 43.39° N, 42.86° E. The 2024 yearbook's molybdenum row FAC_RUS0210_01 refers to inactivity as of 2022. We link RUS0210 to NEU-510 at the operation scale. The shared position gives no shaft count. The [four environmental reviews](Vugg-Taiga.md) in 2022–23 concern two project components. A dated production or commissioning report would help resolve the operating history.

### What grew first depends on the generation

[Gramenitskiy & Kononov (2019)](https://journals.eco-vector.com/0016-7770/article/view/15634) describe material from the Mukulansky pit, underground exploration and drill core. In their Slepaya account, pyroxene replaces amphibole during [skarn formation](https://syntaxswine.github.io/mineral-globe/#registers/baksan/growth/G2). During [productive metasomatism](https://syntaxswine.github.io/mineral-globe/#registers/baksan/growth/G7), amphibole replaces pyroxene. Plagioclase and garnet also trade places. Collapsing the two stages would erase that change. The [18 relationships](Vugg-Baksan-growth.csv) include overprints, field relations and the authors' interpretations. An intergrowth alone leaves order open.

### How much fluid chemistry can we recover?

[Prokofiev & Samsonov (2022), printed pp. 128–130](https://www.polezka.ru/wp-content/uploads/2023/02/%D0%A2%D0%B5%D1%80%D0%BC%D0%BE%D0%B1%D0%B0%D1%80%D0%BE%D0%B3%D0%B5%D0%BE%D1%85%D0%B8%D0%BC%D0%B8%D1%8F_End.pdf#page=131) report LA-ICP-MS area ablation of seven primary multiphase inclusions larger than 100 µm in fluorite, with a 50 µm beam and 0.001 J. Page 130 gives **one composition with 28 elements**. [Read each value](Vugg-Baksan-chemistry.csv) in g/kg solution and multiply by 1,000 for mg/kg. Tungsten is 2 g/kg and molybdenum 0.2 g/kg. Sodium is 140, potassium 76, zinc 29 and lead 22.7 g/kg.

Five signal maxima coincide with solution escape and six with cavity opening. Seventeen lack timing assignments. Daughter solids and differences in solubility can affect the ablation signal. We have no chloride assay, individual values or averaging rule. Recovering the 2005 Apatity proceedings, volume 3, pp. 229–231 (bibliography on PDF page 185), and the original analytical records would help. [Chernova's 2008 phase-volume work](https://lomonosov-msu.ru/archive/Lomonosov_2008/06_11.pdf#page=11) has no sample key tying it to these seven inclusions.

The [16 inclusion observations](Vugg-Baksan-thermal.csv) preserve the published order of range endpoints. Last isotropic crystal dissolution at 475–469 °C gives an estimated 57 wt% on an H₂O–NaCl basis. Homogenization at 630–624 °C came with leakage in some inclusions. Neither a trapping temperature nor a complete precursor recipe follows from those observations.

Read the [2026 quartz study](https://journals.rcsi.science/2686-7397/article/view/492803) separately. The abstract distinguishes early gas and brine-melt inclusions from late gas and brine at the leucogranite contact. Type 3B has 35–36 wt% NaCl equivalent and homogenizes at 530–560 °C. No specimen or generation link warrants treating those numbers as the next step in the fluorite history.

### What do the zircons date?

[Soloviev et al. (2021), tables 2–7](https://sciencejournals.ru/view-article/?a=GeoRud2105005Solovev&j=georud&n=5&v=63&y=2021) give [94 zircon spots](Vugg-Baksan-ages.csv). Age uncertainties use 2σ for the first 23 and 1σ for the other 71. Tables 5–7 give uncorrected ratios beside ages corrected for common lead and Th/U disequilibrium. [Rhyolite spot 30](https://syntaxswine.github.io/mineral-globe/#registers/baksan/ages/Z7-30) has conspicuous ratios of 0.71984 and 0.08853 beside 2.134 ± 0.061 Ma. Keep the printed values pending the original reduction. The authors report ages of 2.67 ± 0.04, 2.10 ± 0.08 and 2.05 ± 0.04 Ma and use field relations for the intrusive sequence. These dates constrain rocks. No spot dates the seven fluorite inclusions.

## Recheck a record

1. Follow the [18 source receipts](Vugg-Baksan-sources.csv) to the original files and check the byte count and SHA-256. Use the [China](https://www.sciencebase.gov/catalog/item/64348094d34ee8d4add91365?format=json) and [Indo-Pacific](https://www.sciencebase.gov/catalog/item/65caa1aed34ef4b119cb3427?format=json) file listings to recover named archives if download URLs change. The [yearbook](Vugg-Yearbook.csv) and [regional register](Vugg-regional-sources.csv) track reused inputs.
2. Follow each site’s entries to its inventory, OBJECTID, original location reference and commodity. [Extraction](source/occurrences/baksan.py) reads the p20 geodatabase inside each Mineral_Facilities.lpkx using a 7z-capable tar, pyogrio and Shapely. [Checks](source/occurrences/check_baksan.py) compare ScienceBase sizes and MD5, all attributes by feature ID in both copies, and geometry against longitude and latitude to within 0.000001° on each axis.
3. [The study reader](source/occurrences/baksan_studies.py) indexes PDF pages and HTML paragraph elements from one, preserves row or passage digests and pins hand-reviewed links. Paragraph counts include empty elements. Use the quoted anchor when publisher markup changes.
4. From source/occurrences with the archived inputs in baksan51 (each named source plus .time and .url sidecars) and the existing globe caches, run `python mines.py`, `python associations.py`, `python public_release.py` and `python check_workings.py --sources`. The source check rebuilds the tables and separately reads the 28-element sequence from the PDF. The repository distributes the derived registers. Revisions to remote files may require retrieving the cited editions.
