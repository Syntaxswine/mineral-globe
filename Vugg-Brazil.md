# Brazil · which station, which quartz?

[Browse the survey](https://syntaxswine.github.io/mineral-globe/#brazil) · [Lamego](https://syntaxswine.github.io/mineral-globe/#brazil/lamego) · [Cuiabá](https://syntaxswine.github.io/mineral-globe/#brazil/cuiaba) · [Leachates](https://syntaxswine.github.io/mineral-globe/#brazil/leach)

A road cut, an open cut and an underground sample can all carry the same mine name. The globe uses the station as an address for a study. The paper supplies the geological setting of the fluid. Neither locality link places an individual inclusion at the surface marker.

## Which stations enter the globe?

On 26 December 2026 we read the [Serviço Geológico do Brasil, SGB–CPRM mineral occurrence service](https://geoportal.sgb.gov.br/server/rest/services/geologia/ocorrencias/MapServer/0). Nine ordered requests over OBJECTID ranges match the separate ID list and count. Each of the 36,484 records has a distinct ID_OCORRENCIA. Only 36,483 distinct ID_AFLORAMENTO values occur. Follow the occurrence identifier in live queries because an OBJECTID can change. The [source register](Vugg-regional-sources.csv) gives all URLs, local filenames, byte counts and SHA-256 fingerprints under `brazil/`. No service dump, paper or boundary file is republished here.

We considered all 12,489 Mina or Garimpo economic entries plus 1,168 other entries with working exposures. The remaining 22,827 have neither signal. Read the [13,657 candidate decisions](Vugg-Brazil-stations.csv) in the order of the [screen](source/occurrences/brazil.py). Each held row has one first reason. Further issues may remain.

| Evidence | Records | Reading |
|---|---:|---|
| Economic class and working exposure | 3,911 | 1,558 working faces, 1,428 quarries, 893 mine exposures and 32 borrow pits |
| Economic class with no exposure type | 4,685 | Approximate occurrence proxies |
| Working exposure with conflicting or unknown class | 1,168 | 592 flagged unexploited and 576 indeterminate |
| Economic class with another type of exposure | 2,638 | Includes field visits on roads, streams, trenches and natural outcrops |
| Material | 236 | 235 water or hydrocarbon entries. One unexpected americium listing awaits the field sheet |
| Positioning and descriptions | 944 | 116 arbitrary title points, one uncertain method and 827 place descriptions needing review |
| Municipal check | 75 | 57 different municipal names, six missing or conflicting state labels and 12 without a unique interior match |

5,719 mapped entries are classified Mina and 2,877 Garimpo. The two activity columns are identical across all 36,484 rows. They supply one historical status signal. We leave the widely repeated underground/GPS field out of the mining-method interpretation. Of the mapped entries, 2,847 are marked active, 2,005 inactive and 3,744 have no status. DATA_CADASTRO dates registration. Extraction dates and present activity need separate evidence. Five mapped records have no substance. Keep the Portuguese SUBSTANCIAS field alongside English search equivalents. Material presence, production and tonnage are distinct claims.

The map uses WGS84 X and Y. Each agrees with the 4326 service geometry within 0.00000001 degree. Source precision varies from handheld GPS to small-scale maps. The [IBGE 2024 boundaries](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2024/Brasil/) supply 5,573 polygons in SIRGAS 2000. We require a unique interior point, matching state and matching municipal name after case, punctuation and accent normalization. The reverse check indexes the points and tests polygon containment. These tests measure consistency at municipal scale. No coordinate was snapped. We retain all 8,596 records at 8,584 distinct coordinates across 26 federal units. Acre has no qualifying station in this pass.

The [global map review](Vugg-point-review.csv) retains 32 SGB records without an interior match and six that Natural Earth places in Guyana or Uruguay. The finer IBGE test supports the Brazilian label. The [independent footprint intersection](Vugg-footprint-points.csv) puts 266 stations in 178 mapped mining polygons. A polygon can contain several operations and a mine may occupy several polygons. These records bring the Brazilian source-label count to 10,019 across six inventories. The number of distinct mines is unknown.

## Lamego · the same mine name on two kinds of field trip

SGB-70835 (SJ-0541) identifies the Cabeça de Pedra open cut as a working face. It lies within TW-8184. Its inactive flag belongs to the station registered 2 October 2018. SGB-70833 is a separate Lamego working face. Occurrences 70782 and 70787 are dry drainage and road-cut stations near the mine. Both stay off the layer. The earlier Cabeça de Pedra occurrence 15077 was labelled unexploited. The evidence does not establish an opening date.

[Morales et al. (2016)](https://doi.org/10.1016/j.oregeorev.2015.08.009), [published Table 4, p. 523](https://repositorio.ufmg.br/bitstream/1843/76269/2/Metal%20source%20and%20fluid%E2%80%93rock%20interaction.pdfA.pdf#page=14) and [manuscript p. 63](https://eprints.whiterose.ac.uk/id/eprint/90344/7/Lameglo%20pre-publisher.pdf#page=63) agree after punctuation normalization. See PDF p. 7 for calibration and salinity, p. 8 for quartz, sulfides and the pseudosecondary interpretation, p. 12 §7.1 for sample assignment and p. 15 for recrystallization.

| Sample | Vein | Host rock | Quartz / inclusion | Reported salinity in wt% NaCl equivalent |
|---|---|---|---|---:|
| 9-8 | V1 | Banded iron formation | I / IA | 2.43 |
| 11-3 | V2 | Banded iron formation | I / IA | 3.67 |
| 11-7 | V2 | Carbonaceous phyllite | I / IA | 10.2 |
| 9-7 | V3 | Carbonaceous phyllite | II / IB | 10.56 |
| 11-2 | V3 | Carbonaceous phyllite | II / IB | 9.81 |

The high value in 11-7 overlaps the range of sample summaries for recrystallized quartz. A simple rise with quartz generation would miss the wall-rock contrast. Compare 11-3 with 11-7 before attributing a difference to time. The first 13 elements form panel T4A. Nine rows also have a second inclusion count and a separate As, Ag, Sb, Au panel T4B. Preserve both Ag columns. Shared row numbers do not justify paired individual-inclusion ratios. No empty second panel was counted as an analysis. Dashes conflate below detection and unmeasured. Na depends on the salinity calibration.

## Cuiabá · separate events and separate measurements

SGB-12331 identifies the mine on a 1:25,000 map in Sabará. It lies within TW-8190. Its registration dates to 29 October 2003. The occurrence describes banded iron formation, while the Veio de Quartzo study analyzes andesite-hosted veins. The link is at mine scale. [USGS yearbook](Vugg-Yearbook.csv) entries BRA0140 and BRA0289 identify the operations at state scale. Neither receives a precise USGS pin from these comparisons.

[Kresse et al. (2020)](https://doi.org/10.1007/s00126-019-00941-0) describe the analytical procedures in [the NERC manuscript, pp. 7–8](https://nora.nerc.ac.uk/id/eprint/528921/1/Kresse-min%20dep.pdf#page=7). The publisher’s separate DOCX files were unavailable in this pass. The [UFMG thesis deposit, p. 52](https://repositorio.ufmg.br/server/api/core/bitstreams/fc44d7b2-2fe0-481a-9fe2-ff57d73dab3a/content#page=52) contains ESM 4 and [p. 53](https://repositorio.ufmg.br/server/api/core/bitstreams/fc44d7b2-2fe0-481a-9fe2-ff57d73dab3a/content#page=53) contains ESM 5. The thesis title page is dated 2018. The deposited copy includes the journal article. File equivalence to the publisher supplements is unconfirmed.

* ESM 4 gives minimum, maximum, mean and median for three groups. Na, K and Fe are wt%, As and Au are ppm. The median gold concentrations are 12 ppm in FIA 8D, 7 in 11D and 29 in 13. The paper also reports these medians on manuscript p. 17. These are statistics for 4, 6 and 4 inclusions, respectively. Do not interpret them as twelve individual measurements or a continuous time series.
* ESM 5 gives 40 printed rows of averages in ppm. The raster contains 480 analyte cells, including 48 unexplained dashes. We read the merged labels visually. The export records row spans for shared FIA, N and salinity. The independent check uses the first row as a digit key and matches all 1,416 characters in the twelve element columns. Sodium inherits the salinity assumption. The V3 block includes Qz2 and Qz1 entries as printed. Keep it distinct from [Table 7](https://nora.nerc.ac.uk/id/eprint/528921/1/Kresse-min%20dep.pdf#page=34), where Qz2 is also grouped under V1. A future review should compare the underlying laboratory identifiers. We omit the reaggregated medians from the new assay totals.
* Table 6 on that same page gives nine leachate columns. Three sulfate entries are undetected. Cations were measured by atomic emission and anions by ion chromatography. The 7 mL extraction has an unknown contribution of inclusion fluid. These 54 ppb fields remain separate from the laser data.

## Reproduce and challenge

[Inclusion ledger](Vugg-Brazil-inclusions.csv) · [Growth readings](Vugg-Brazil-growth.csv) · [Extraction](source/occurrences/brazil_fluids.py) · [Checks](source/occurrences/check_brazil.py)

There are 797 LA-ICP-MS element fields with 704 numeric entries, including 69 salinity-dependent Na values. Excluding those leaves 635 other numerical fields, including repeated statistics. These are study-specific evidence in the mine directory. They do not increment global individual-inclusion or mineral-pair counts. The nine texture and growth readings include seven directed relations. Mutual crosscutting and late association remain unordered. Neither study establishes a complete starting fluid.

From `source/occurrences`, run `python check_workings.py` for the public tests. With the frozen files under their registered paths, run `python check_workings.py --sources` for the raw evidence including the cell test. To isolate Brazil, use `python -c "import check_brazil, check_workings as w; check_brazil.sources(w.table)"`. The parser uses Python 3.10+, NumPy, Pillow, pypdfium2, pyogrio, pyproj and Shapely 2. Live service features may change. Compare hashes before interpreting a difference.
