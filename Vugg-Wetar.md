# Wetar · the point stayed still

[Open the review](https://syntaxswine.github.io/mineral-globe/#registers/nile/wetar/Wetar) · [Indonesian survey](https://syntaxswine.github.io/mineral-globe/#registers/nile/regions/I0) · [Drilling](https://syntaxswine.github.io/mineral-globe/#registers/nile/drilling/LKDR0222) · [Barite](https://syntaxswine.github.io/mineral-globe/#registers/nile/barite/097024)

## One operation and two country labels

The ICMM Wetar reference, ICMM08937, stays at 7.706399048° S, 126.3261438° E through three editions. September 2025 row 3506 and July 2026 row 2604 say Indonesia. November 2026 row 2375 says Timor-Leste. [Review the original entries](https://syntaxswine.github.io/mineral-globe/#registers/nile/facilities/ICMM08937) or compare [edition rows](Vugg-Shift-entries.csv) with the [workbook register](Vugg-Shift-sources.csv).

* [Merdeka](https://merdekacoppergold.com/en/business/wetar-copper-mine/) places the operation at Lurang, North Wetar, Southwest Maluku. It distinguishes BKP's mining role from BTR's processing role. Both exploration releases explicitly locate Wetar in Indonesia.
* The point lies inside Indonesia's [copper permit P709](https://syntaxswine.github.io/mineral-globe/#registers/nile/permits/P709), block 3681082072014024. The nearest edge is about 708 m away in WGS84 / UTM zone 52S. The published location is also inside MV-3726 and TW-52566. Three older core positions and **all 184 drill collars** lie inside this permit.
* The [jurisdiction decision](Vugg-Wetar-review.csv) adds a separate [Indonesian reference](https://syntaxswine.github.io/mineral-globe/#wetarmine) at the unmodified point. The original ICMM layer still holds 70 November records. This resolves one country question for the atlas and leaves the publisher's screen reproducible. The coordinate cannot identify a particular pit. Timor-Leste needs independent evidence. No correction has been submitted to the publisher.

## Which permits warrant field research?

[Indonesia's BIG Satu Peta service](https://kspservices.big.go.id/satupeta/rest/services/PUBLIK/PERIZINAN_DAN_PERTANAHAN/MapServer/legend?f=json) identifies layer 4 as *Peta Wilayah Izin Usaha Pertambangan*. The survey covers the 4,608 features returned by this endpoint in the 2 January 2027 snapshot. Creation timestamps run from May 2019 to June 2022. Later operations and rights may be absent. Some areas are offshore. Map markers indicate **permit interiors**, and the 781,907 core positions remain unchanged.

| Screen | Permit features |
| --- | ---: |
| [Entire snapshot](https://syntaxswine.github.io/mineral-globe/#idpermits) | 4,608 |
| [Material label includes QUARRY](https://syntaxswine.github.io/mineral-globe/#idquarries) | 89 |
| Contains a core position | 298 |
| Contains a November ICMM position, including held entries | 242 |
| Overlaps either mapped footprint inventory | 860 |
| Overlaps both inventories somewhere | 495 |
| [Overlaps both and has neither point type inside](https://syntaxswine.github.io/mineral-globe/#idleads) | 293 |
| Of those, footprints share ground inside the permit | 289 |
| [Shared ground covers at least half the permit](https://syntaxswine.github.io/mineral-globe/#idhalf) | 37 |

Rows overlap. The 50% cutoff is a browsing choice. Distinct survey years, licence dates, multiple workings in one permit, open water and incomplete coverage all limit inference. Closely matching shapes may reflect the same input imagery. They cannot establish production, operator or commodity.

Three examples show why the distinctions matter.

* [P3161 · Tanah Laut](https://syntaxswine.github.io/mineral-globe/#registers/nile/permits/P3161) is the only explicit quarry label with overlaps in both inventories. MV-34225 and MV-34226 share about 2.15 ha with TW-53652 and TW-53653 inside it, 38.75% of the permit. Seventeen of the 89 quarry labels intersect at least one inventory.
* [P3533 · Konawe Utara](https://syntaxswine.github.io/mineral-globe/#registers/nile/permits/P3533) has an andesite label and 97.52% shared coverage. Its recorded end date is in January 2025. A renewal or production report is still needed.
* [P637](https://syntaxswine.github.io/mineral-globe/#registers/nile/permits/P637), P1312, P1545 and P1610 each touch both inventories in **different places**. These four stay visible in the broad screen. One shared footprint can also cross multiple permits. For example TW-52560 meets both copper P709 and limestone P3954. Do not transfer either commodity across that boundary.

### A named holder is one more link

The [holder and decision register](Vugg-Wetar-holders.csv) checks all 89 quarry labels, the 37 leads at or above 50% and three Wetar permits. We limited the government query to PT, CV and KOPERASI. It returned 101 of 129 rows, including 66 quarry entries, 32 of the high-overlap leads and all three Wetar permits. The 28 absences mean only that the filter returned no row. The replay matches block, district, commodity, recorded size and both dates without a spatial or name match. Each row links to a one-based feature in holders.json from the source register.

PT Batutua Kharisma Permai is listed for copper P709, limestone P3954 and fill sand P4123 under three different decisions. [PROMINING](https://www.tambang.id/perusahaan/batu-shi-cai/iup/batu-gunung-quarry-besar) also lists PT Batu Shi Cai against P3161's block 2363015332020003 and decision 1870/1/IUP/PMDN/2021, 5.66 ha, ending 20 March 2027. That listing may derive from the same register. Its production-stage designation gives no output quantity or proof of extraction.

### Rebuilding the screen

1. The [source register](Vugg-Wetar-sources.csv) gives exact requests, byte sizes and SHA-256. Check the count and complete object ID response against ten ordered pages of up to 500 records. [P numbers](Vugg-Wetar-permits.csv) are object IDs scoped to this snapshot. The row locator is one-based within the JSON features array. Remove the ID- prefix to recover the source block string. Two different districts, Banyumas P3970 and Boyolali P4022, share 1233025192021001. They remain separate. The identifiers can change on reissue.
2. Preserve province, district, material, permit type, status and class codes. Interpret no status code as operating. The UI adds English glosses for selected materials. [Source-area counts](Vugg-Wetar-regions.csv) keep all 41 supplied province labels including combined areas and offshore categories. Times are UTC conversions of epoch milliseconds. P70 has no end. Four timestamp pairs coincide, including future starts P1531 and P3522. The original lublok field stays separate from the computed area.
3. Reconstruct 4,706 exteriors and 52 holes by Esri ring orientation, requiring one containing shell per hole. Hash the original rings array serialized as compact Python JSON. Validate every geometry before and after transformation to EPSG:6933. Choose a point on the largest part, round to six decimal places, then test containment in both systems. There are 4,572 distinct marker positions. The precision is computational.
4. [Spatial joins](Vugg-Wetar-land.csv) use strict interior tests in EPSG:4326 across all core rows and all 7,270 November ICMM rows irrespective of country label. These return 443 and 273 distinct point identifiers respectively. For footprints use positive-area intersections in each [inventory's native analysis plane](Vugg-Maus.md). Exclude invalid polygons and Tang & Werner features smaller than 100 m². A second pass selects envelope candidates, clips each polygon and verifies the IDs against the first pass.
5. For [areas](Vugg-Wetar-overlap.csv), transform the clipped Maus results to EPSG:6933, clip to the projected permit again and union within each edition. Measure the intersection of those two unions. Divide by the full permit area. Figures are rounded to 0.01 m² and 0.0001 percentage points for replay. Neither the link nor the area is a surveyed excavation boundary. No raw licence polygons or contact records are bundled.

## Two drill campaigns

[Map the collars](https://syntaxswine.github.io/mineral-globe/#wetardrills). Each marker represents one reported hole. Eight pairs share printed metre coordinates, giving 176 distinct locations. The [original grid values](Vugg-Wetar-collars.csv) and [derived positions](Vugg-Wetar-positions.csv) remain separate. Inverse-project WGS84 / UTM 52S (EPSG:32752), round to seven decimal places and require the forward projection within 1 cm of the printed coordinates. Distances to the ICMM point use the WGS84 ellipsoid. The second pass checks each collar using a separate transverse Mercator series. Maximum residual is under 8 mm. An independent crossing count checks all 4,608 markers against the raw rings and the 184 collars plus ICMM point against P709. The rounding test says nothing about survey accuracy.

| Merdeka Table 2 | Holes | Drilled m | Holes with intervals | No interval listed | Unavailable | Intervals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Lerokis, 3 Feb 2025, PDF 12–18](https://merdekacoppergold.com/wp-content/uploads/2025/02/Wetar_Feb_2025_Exploration_Results_Release_vF.pdf#page=12) | 148 | 10,604.25 | 69 | 51 | 28 | 101 |
| [Kali Kuning, 28 Jan 2026, PDF 9–10](https://merdekacoppergold.com/wp-content/uploads/2026/01/Wetar_Jan_26_Exploration_Results_Release_vFF.pdf#page=9) | 36 | 2,769.7 | 18 | 18 | 0 | 19 |

For each report see page 1 for campaign and threshold, pages 24 and 16 respectively for assay protocols, 25 and 17 for survey frame, 29 and 21 for compositing. The operator describes fire assay for Au, four-acid ICP-OES for these years, AAS for selected over-range results and combustion methods CSA03 and CSA104 for total and sulphide S. The reports give no per-cell instrument log.

[Reported intervals](Vugg-Wetar-assays.csv) use downhole metres, Cu/Zn/Pb/Fe/S percentages and Au/Ag g/t. The Cu cutoffs differ, 0.5% at Lerokis and 0.4% at Kali Kuning. Both specify a two-metre minimum and up to two metres of internal waste. The averages are length-weighted. Intervals can differ from true thicknesses. These analyses concern rocks. None measures the dissolved inventory of a fluid.

The row count starts at the first prospect line on each PDF page. Collar fields are attached to the first line in a merged group. Seven sulphide S cells are blank on Lerokis PDF 16 in LKDR0228, 0232, 0233 and 0243. Kali Kuning PDF 10 has one merged KWDE0010 label for two rows. The blank second label remains visible. The page images were checked for those layouts. Independent extraction with Poppler matches the printed sequence and all numeric fields after accounting for merged positions. The hole lengths reproduce both campaign totals.

## Barite, paragenesis and a failed heating test

[Eleven sample summaries](Vugg-Wetar-barite.csv) come from Philip M. Scotney's [2002 Southampton thesis](https://eprints.soton.ac.uk/464943/), [indexed text](https://eprints.soton.ac.uk/464943/1/895100.pdf#page=2), chapters 6 and 8. **Provisional.** The repository landing page was saved. The file itself was unavailable for direct download. No thesis page hash or visual table check is claimed. Individual measurements in Appendix E and the Appendix F isotope protocol remain unverified. The numerical transcription in the replay script makes the calculations reproducible without treating these as primary scans.

* Table 6.1 and §6.3 describe eleven barite samples. The author used a Linkam THM600 stage on polished wafers and reports repeatability of ±0.2 °C on freezing and ±1.4 °C on heating. Read the indexed range “-1.8-3.1” as −1.8 to −3.1 °C based on the reported text and averages. The first and final melt columns are separate. Recalculate **equivalent** salinity with [Bodnar (1993)](https://doi.org/10.1016/0016-7037(93)90378-A), using the magnitude x of final ice depression, 1.78x − 0.0442x² + 0.000557x³. Leave reported values intact.
* Allow 0.05 °C on displayed ice endpoints and 0.05 wt% on reported endpoints. [097106](https://syntaxswine.github.io/mineral-globe/#registers/nile/barite/097106) gives 3.06–5.11 wt% against 2.5–5.1. [097122](https://syntaxswine.github.io/mineral-globe/#registers/nile/barite/097122) gives 3.23–4.65 against 3.2–4.1. Check the original cells first. This screen measures rounding consistency only.
* Total Th count 206 agrees with 253 attempts minus 47 ruptures. Summed first and final melting counts are 33 and 168 against 35 and 163 in the indexed Fig. 6.2. The indexed SD of 59.8 °C for 111931 is impossible over 189–267 °C with n = 17. The sample SD cannot exceed half the range times √(17/16), about 40.2 °C. These differences could originate in transcription.
* [097024](https://syntaxswine.github.io/mineral-globe/#registers/nile/barite/097024) records a barite fill within massive pyrite. One inclusion with fill fraction 0.7 gave [four successive readings](Vugg-Wetar-heating.csv), 239, 247, 251 and 288 °C. The chapter 6 discussion of Fig. 6.5 interprets this as leakage. Do not count the repeats as independent observations. The outer coating in 099917 also postdates its pyrite substrate. The 097122 intergrowth alone establishes no order. The author assigns 099938 to a post-ore vein. The preserved trails are often secondary or pseudosecondary and can postdate the host. No individual inclusion has been assigned a modern drill collar, growth event or complete chemical recipe.
* Chapter 8 §§8.9–8.10 and Table 8.2 report solid barite strontium ratios. Compare by sample number only, retaining the printed 2SE column without guessing its scale. Sample 111943 carries site 63 in Table 6.1 and 215 in Table 8.2. The table and chapter prose also disagree about the range across the wider barite suite and the separate gypsum result. Check the primary pages before combining these data. No concentration, isotopic fluid composition or model correction follows from the join.

## Audit and reuse

Run from [source/occurrences](source/occurrences/wetar.py).

* `python wetar.py` replays the public CSV calculations, comparisons, drill transformations, checks and [embedded data](Vugg-Wetar.json). It requires Python 3.12 and pyproj. See `wetar_audits` in [provenance.json](provenance.json) for byte hashes. The public replay uses the saved geometric joins. It cannot reconstruct the original boundaries.
* For the primary-source replay, place the 20 [registered files](Vugg-Wetar-sources.csv) in `atlas36/strait64` under their key names. Each adjacent `.url` text file contains the matching request URL. Check hashes first. Live pages and services can change or refuse access. Obtain the [footprint inputs](Vugg-Maus.md) and the public mine data parts. Run `python wetar.py --sources --second` with PyMuPDF 1.27.2.3, lxml, NumPy, Shapely 2.1, pyogrio, pyproj and Poppler pdftotext on PATH. [Page fingerprints](Vugg-Wetar-pages.csv) use whitespace-collapsed PyMuPDF text from all 55 report pages encoded as UTF-8. The script compares by default. Add `--write` only for a deliberate refresh after review.
* `node check_nile.cjs --browser` checks register routes, cards, filters, linked samples, drill holes and map returns on desktop and phone. `python check_workings.py` verifies the released archive, IDs and evidence hashes.

Credit BIG and Tim Percepatan Kebijakan Satupeta for the permit service. This is an independent factual index with computed markers. It carries no agency endorsement or assertion of current legal rights. See the originating service for its terms. Source reports retain their own rights. ICMM © 2025–26, [Global Mining Dataset](https://www.icmm.com/en-gb/research/data/2025/global-mining-dataset), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adapted with a separate country decision. The adapted spatial comparisons, including the land, overlap and regional summaries, use [Maus et al. v2](https://doi.org/10.1594/PANGAEA.942325) and [Tang & Werner v2](https://doi.org/10.5281/zenodo.7894216) and are released under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No original source has been amended.
