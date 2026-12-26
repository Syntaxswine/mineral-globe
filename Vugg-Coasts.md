# Following a quarry, a mining title and a trapped fluid

26 December 2026 · [Open the register](https://syntaxswine.github.io/mineral-globe/#registers/nc) · [Compare country coverage](Vugg-country-coverage.csv) · [Source downloads and hashes](Vugg-regional-sources.csv)

This pass adds 133 mapped records. An entry can describe an operation, a permit location or the modern use of an old excavation. Several entries can describe the same ground. The atlas counts records and keeps the evidence for linking them separate.

## Which title contains the Koniambo centre?

Start with [NCM-26](https://syntaxswine.github.io/mineral-globe/#registers/nc/NCM-26). Its source feature is FID 26, local ID 29, order 2015-169/PN, Koné / Voh. The centre falls inside [C2-955](https://syntaxswine.github.io/mineral-globe/#registers/nc/C2-955), concession 601, GUERIOUM. The [USGS yearbook](Vugg-Yearbook.csv) lists the operation as NCL0018, inactive in that edition. An authorization, a spatial intersection and an operating report answer three different questions. None locates a specimen from Cagou pit.

### What enters the point inventory

Credit goes to Gouvernement de la Nouvelle-Calédonie, DIMENC / SMC, Cadastre minier de Nouvelle-Calédonie – SMC/DIMENC and Fonds Nickel, 2018. See the [agency catalogue](https://georep.nc/node/1379), [cadastre](https://georep.nc/node/1530) and linked item descriptions for attribution and open licence terms. These are snapshots. Layer edit dates apply to the service, not necessarily to each record.

| Service and layer | Records | Mapped | How to read the record |
|---|---:|---:|---|
| [Mining, M0](https://www.arcgis.com/home/item.html?id=4e485fd6879142d9b52fe1bcea0c2cb1) | 42 | 42 | Centres with 36 extraction authorizations and six closures. |
| Same service, M1 | 3 | 0 | Metallurgical plants, including the separate plant for Koniambo. |
| [Quarries, Q0](https://www.arcgis.com/home/item.html?id=0acca26b6eed48458fc21edea21ea96e) | 65 | 62 | Keep French lithology and a separate English search term. NCQ-65, NCQ-73 and NCQ-81 need shoreline checks. |
| [Former sites, R0](https://www.arcgis.com/home/item.html?id=e0c18f9a6c624adab0848882567da955) | 530 | 27 | Only names explicitly containing mine or carrière, including plurals, pass the text screen. Rehabilitation classes describe restoration. Tracks, erosion and other features remain searchable as context. |

The [640-row site table](Vugg-NC-sites.csv) retains the feature key, local identifier where supplied, raw point, projected check, state and decision. Query the saved layer URL in the source register with the layer's object ID field. The UI links each feature to the service. Live feature IDs may change. The snapshot, local ID and order number help check for reassignment.

The quarry catalogue still mentions 21 January 2020. Fifteen end dates precede the audit date, including 14 mapped records. An elapsed date cannot tell us about renewal or present activity. The field `volume_max` lacks a confirmed unit and supplies no production estimate.

Eleven centres match the 2024 yearbook on operation, operator name and abbreviation, and province. The [explicit crosswalk](source/occurrences/survey_coasts.py) checks both commodity rows per ID. It treats “Goro open pit mine (Goro complex)” as Goro Mine. Only these centres inherit nickel and cobalt from the yearbook. The 22 listings add no extra markers. The other 12 yearbook IDs for New Caledonia still lack a reviewed placement.

### When two polygons compete

The [cadastre service](https://www.arcgis.com/home/item.html?id=e70295d0f4994702ad2d64e6c4156377) contributes 1,854 expired titles in C1 and 1,489 concessions in C2. The [title ledger](Vugg-NC-titles.csv) retains all object IDs and GlobalIDs. A right to explore can exist without excavation. The [GeoJSON](Vugg-NC-titles.geojson) contains the 3,302 geometries passing the checks below. The 41 others have a review row only.

1. For all six layers compare the ID inventory with both service responses. Reject duplicate keys, transfer limits and attribute differences. Transform the native RGNC91-93 / Lambert New Caledonia grid (EPSG 3163) to WGS84 and check the returned points to within 10⁻⁸ degrees before output rounding.
2. Build areas from closed rings in each coordinate system. Require simple linework, valid nonempty polygons, a back-projected Hausdorff distance below 0.01 m, and an absolute area difference below the larger of 1 m² and 0.001% of reconstructed area. Compare geometric areas separately from the reported legal area.
3. Test strict containment in the native grid. Set aside contacts within one metre of either boundary and independently repeat containment on the geographic export. Use the rounded sketch only for display.

The result is **699 point-to-title intersections involving 542 locations**, including contexts and plants. No common date, ownership or identity follows from containment. Three centres have two competing edges each. At ALICE-PHILIPPE and VERSE RACHEL the apparent side even changes between the two coordinate representations.

| Held centre | Adjacent title records |
|---|---|
| [NCM-10](https://syntaxswine.github.io/mineral-globe/#registers/nc/NCM-10) | C2-790, C2-1248 |
| NCM-11 | C2-801, C2-1285 |
| NCM-36 | C2-337, C2-1292 |

A surveyed working outline and the relevant dated title plan would discriminate between these possibilities better than extra decimal places.

## Two former stone quarries in San Marino

The [access guide, pp. 12–13](https://www.unirsm.sm/segreteria-studenti/wp-content/uploads/sites/41/2023/11/sanmarino-per-tutti.pdf#page=12) identifies former extraction sites. The [parking table](https://sanmarinopertutti.com/default.asp?id=356) supplies modern decimal coordinates for Cava Antica (P6) and Cava degli Umbri (P7). We assume WGS84. The two markers locate reuse. Neither defines a quarry face. [Cava dei Balestrieri](https://sanmarinopertutti.com/default.asp?id=377) supplied stone for the Palazzo Pubblico. The guide's p. 59 §15 supplies history but no working position. [All three decisions](Vugg-Titano.csv) are visible in [Quarry histories](https://syntaxswine.github.io/mineral-globe/#registers/coasts).

## Can the Wallis coordinates be recovered?

**Keep all 12 leads outside the inventory.** The [review table](Vugg-Wallis-review.csv) preserves the raw X and Y pairs, both survey decisions and trial coordinates. Six records appear in both editions. A blank second decision means absence in the later table. The evidence for [BRGM/RP-59237-FR, Annex 4, Tables 19–20](https://infoterre.brgm.fr/rapports/RP-59237-FR.pdf#page=113) comes from indexed text. Direct retrieval did not yield the original PDF. Verify printed pp. 109 and 111 and the grid note visually before using it as a location source. October 2009 cartographic review and October 2010 territorial feedback are separate from 2006 field observations.

* The coordinates cannot be the decimal degrees described in the text. The [territorial geodetic control sheet](https://arcims.gouv.nc/website/bgn/pdfs/geo/4902-02.pdf#page=2) uses RGWF96 and UTM 1S. Both WGS84 / UTM 1S (EPSG 32701) and RGWF96 / UTM 1S (EPSG 8903) reproduce the trial positions to within 0.000001°. They cannot identify the original datum.
* Only five positions pass the [Natural Earth 1:10m](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-details/) test. All 12 fall on the finer 2021 land mask in [geoBoundaries gbOpen WLF](https://www.geoboundaries.org/), derived from Sentinel-2 10 m land cover. That resolves a shoreline objection without proving the feature type. Vaifau may be a natural ravine and Fuga Alo may be earthworks.
* **88837** Lac de Laloalo and **88842** Kolotogo differ by 2 and 3 grid units, about 3.61 m if metres. Table 19 distinguishes their activity. Table 20 describes both as active. **93143** Kelemea appears as a crusher in the later table. Keep the Lalaolo spelling in that reference and distinguish the plant from extraction. **93144** refers back to **88801**, which still needs a plan to test whether the two records denote the same working.
* [BRGM/RP-61407-FR, pp. 20–21, Figs. 5–6](https://infoterre.brgm.fr/rapports/RP-61407-FR.pdf#page=21), also from indexed text, reports eight aggregate sites and apparently one operating quarry in 2011. An operator reported 150,000 tonnes of basalt aggregate. Leave it unassigned.
* [Autorité de la concurrence, decision 26-D-02, pp. 14 and 35](https://www.autoritedelaconcurrence.fr/sites/default/files/integral_texts/2026-04/26d02_version_publique.pdf#page=35) distinguishes BTP Sud, small-volume ELF and ETMF's project-specific supply on Futuna. The latter supplied a wharf job. A works contract does not locate the borrow pit. Seek territorial lease plans, extraction orders and the original 2006 site sheets before cross-linking operators to these IDs.

The two supplementary files for the land test are [wf.json](https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/WLF/ADM0/geoBoundaries-WLF-ADM0.geojson) and [wfattr.json](https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/WLF/ADM0/geoBoundaries-WLF-ADM0-metaData.json), WLF-ADM0-48161578, geoBoundaries / IMB, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Save them under `cores27/`. [The checks](source/occurrences/check_coasts.py) pin both SHA-256 values and repeat the tests. The shared regional register covers the 38 inputs for the globe, including the competition decision. It excludes these two ancillary tests and the two unavailable BRGM originals.

## Tuatafa on Futuna

[Trial coordinates](Vugg-Tuatafa-review.csv) · [Control points and replay](source/occurrences/tuatafa.py) · 26 December 2026

Two ALENATO FUTUNA orders dated 28 May 2021 identify one project at Tuatafa in Alo. Neither supplies a BRGM identifier. Keep the twelve older leads above separate. Malaevaka in Taoa is the registered office. The two plans give more useful geographical evidence.

| Order in JOWF 576, 31 May 2021 | What it establishes | Limit |
|---|---|---|
| [2021-525, pp. 21765–21766](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=23), [arts. 1–4](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=24), [plan p. 21768](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=26) | New basalt quarry authorised. Project table gives 7 ha and 75,000 m³ over five years. Article 4 gives a base limit of 15,000 m³ per year with a procedure to request more. | Term begins at notification, includes restoration and may be extended. Notification, any extension and output remain unknown. |
| [2021-526, p. 21768](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=26), [arts. 1–3](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=27), [plan p. 21770](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=28) | Separate screening, crushing and storage permission. The same project table includes 207 kW and the quarry quantities in both orders. | One repeated table, no second pit or second volume. The red marks on the small overview refer to different parts of the project. |

**What would show production?** [Article 6 on pp. 21766–21767](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=25) calls for monthly quantities to the local environment office and six-monthly checks. Seek the monthly declarations and inspection reports first. The operator must also send blasting and extraction plans to the Futuna public works office seven days in advance. Those would establish intentions. The required dimensioned site plan showing actual cut edges would help test the locations. No such filing has been recovered here.

### A scale check before using either plan

* [Quarry plan](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=26), original 718 × 486 JPEG. I read pixel (174, 161) inside the small extraction mark. [Processing plan](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf#page=28), 721 × 492. I read (178, 124) for that quarry and (277, 177) for the works. Measure from top left on the embedded images, excluding the enlarged detail windows. Repeated PDF image objects have identical bytes within each page. Neither the duplication nor the shared base map gives independent confirmation.
* Compare the 13 northern coastal turns tabulated in the script with the 2021 WLF boundary above. These are tentative visual matches. Fit each sheet separately by least squares from pixels to WGS84 / UTM 1S. The quarry symbols fall 29 m apart. On the second overview the processing mark lies about **1.75 km southeast** of the quarry. That mark extends beyond the eastern controls. The fitted distances are approximate and cannot define either footprint.
* The two 1,500 m bars span about 125 pixels, implying 12 m/pixel. Holding north up and fitting translation at that scale leaves about 331 m root mean square residual on each sheet. Free affine fits give 14.2–15.9 m/pixel along the image axes and residuals of 37 and 56 m. Adding five less convincing western correspondences increases residuals to 205 and 196 m. The separation changes to 1.77 km. A repeated cartographic distortion or mistaken shoreline matches can affect both positions together. The CSV also gives the largest movement when any one control is omitted. None of these measures sets an accuracy radius.
* The land tests pass under both fits. These six calculations describe two proposed facilities. They add **zero** mapped mines and no production. The geometry supports a search in the vicinity. It cannot resolve where extraction took place or whether the permit was used.

Save [the issue](https://www.wallis-et-futuna.gouv.fr/content/download/10528/68412/file/JOWF%2520N%25C2%25B0%2520576%2520du%252031%2520Mai%25202021%2520ERRATUM.pdf) as `cores27/wf576.pdf` next to `cores27/wf.json` above. From `source/occurrences` run `python tuatafa.py` with NumPy, pypdfium2, Shapely and pyproj. The script checks file and image fingerprints, key text and both fits against the CSV. Use `--write` to regenerate it. The pixel and coast pairs need independent visual review.

## What does Ca/Na mean at Dzhida?

[Inspect individual rows](https://syntaxswine.github.io/mineral-globe/#registers/dzhida) · [Extracts](Vugg-Dzhida-extracts.csv) · [Thermal groups](Vugg-Dzhida-thermal.csv) · [Paper and authors](https://doi.org/10.3390/min11070725)

In [Table 7, p. 22](https://mdpi-res.com/d_attachment/minerals/minerals-11-00725/article_deploy/minerals-11-00725.pdf#page=22), four Inkur and five Kholtoson entries report Fe, Ca, Mg, Na and K in wt.% as means of two quartz fluid-inclusion water extractions. N. O. Vdovenko used Agilent 4100 MP-AES at NEISRI FEB RAS, Magadan (p. 5). These are 45 bulk analytical fields. We cannot assign an individual inclusion, growth episode or absolute precursor-fluid concentration from them. Keep samples 39−1 and 40−1 distinct even though both carry specimen Khol‐25.

| Calculation from the same printed Ca and Na | Rows consistent with printed Ca/Na |
|---|---:|
| Mass, Ca / Na | 0 of 9 |
| Amount, mass ratio × 22.98976928 / 40.078 | 0 of 9 |
| Charge equivalents assuming Ca²⁺ and Na⁺, twice the amount ratio | 9 of 9 |

We used [CIAAW atomic weights](https://ciaaw.org/atomic-weights.htm). Bound each concentration by ±0.005 in the table's units, divide the smallest numerator by the largest denominator and vice versa, then apply each factor. Check overlap with half a unit of the ratio's last printed digit. These intervals model rounding only. **Charge equivalents are an inferred convention**. The printed heading alone does not confirm it.

Try [row 4](https://syntaxswine.github.io/mineral-globe/#registers/dzhida/4). Ink‐28 contains 1.90 Ca and 1.98 Na. The mass ratio is 0.960, the amount ratio is 0.550 and the charge ratio is 1.101. The last matches the printed 1.101. Even the direction of a comparison against unity depends on the basis. No recipe has been adjusted or verified.

[Table 6, p. 18](https://mdpi-res.com/d_attachment/minerals/minerals-11-00725/article_deploy/minerals-11-00725.pdf#page=18) gives nine host and inclusion groups for quartz, fluorite, hübnerite and muscovite. Preserve the lower bounds, ranges, split vapor and liquid groups, blanks and unusual printed salt and temperature strings, including the ambiguous signs before 47? and 54. Do not use those signs as corrected measurements. The table supplies no sample key for joining to Table 7.

## Growth evidence at three sites

The [ten observations](Vugg-Cagou-Dzhida-growth.csv) include a locator, short search anchor, evidence class and hash of whitespace-normalized page text. Follow local generations in the register. They do not add ten universal mineral pairs to the association network.

* **Inkur, pp. 11 and 20** — three replacement observations concern pyrite I. Cubic pyrite II is separate. Later central muscovite relative to the selvage remains a proposed sequence.
* **Kholtoson, p. 14** — scheelite rims on hübnerite, replacement of pyrite by galena and inferred later chalcopyrite carry different kinds of evidence. Do not use the deposit summaries on pp. 2 and 22 to impose a single strict regional sequence.
* **[Cagou, formerly pit 207](https://syntaxswine.github.io/mineral-globe/#registers/cagou)** — [the Koniambo study](https://doi.org/10.3390/min13040518), pp. 4 and 7–9, Figs. 3–4, ties quartz rims to earlier breccia clasts. Porous quartz follows earlier rims. Pimelite occurs as a final fill. Tiny monophase inclusions on p. 17 support an interpretive temperature discussion. They supply no measured salinity for a recipe.

## Replay

From `source/occurrences`, restore the archived inputs and dependencies described in the project methods. Filter [the source register](Vugg-regional-sources.csv) by `cores27/`, retain original response bytes and compare SHA-256 before rebuilding. Live services may have changed. The [importer](source/occurrences/survey_coasts.py) reads those snapshots offline. The Wallis table is a manual transcription supplemented by the two grid tests above.

```text
python mines.py
python associations.py
node build.cjs
python public_release.py
python check_workings.py --sources
python check_network.py
node public-check.cjs
```

For a narrower check, `python check_coasts.py` replays the service comparisons, shoreline trials, guide lookups and PDF checks against the exported files. PDFium provides the page hashes and original Table 7 extraction. A second reader checks the row strings. The thermal table still requires visual review to verify column boundaries.
