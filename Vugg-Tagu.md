# Tagu · Which mine does the point represent?

[Compare locations](https://syntaxswine.github.io/mineral-globe/#registers/tagu/locations/1) · [Follow the vein textures](https://syntaxswine.github.io/mineral-globe/#registers/tagu/growth/G01) · [Recalculate salinity](https://syntaxswine.github.io/mineral-globe/#registers/tagu/fluids/GC) · [Check a quarry outline](https://syntaxswine.github.io/mineral-globe/#registers/tagu/agreements/41)

**Three adits lie within about 360 m of a published mine coordinate.** Two linked US registry positions fall about 60 km away, in Phetchaburi, Thailand. Even the old Myanmar index position lies over 8 km from that same coordinate. Searching only around a registry pin would miss the described workings.

## A location test at three scales

The [position ledger](Vugg-Tagu-locations.csv) records the source coordinate or image pixel, an administrative check and distance on the WGS 84 ellipsoid. The reference is Table 3 of [Htun, Yonezu, Myint, Tindell and Watanabe (2019)](https://doi.org/10.3390/min9110654), PDF 21, Tagu row. It gives 12°14′05″ N and 98°59′54″ E for the deposit. Its function as an entrance, centroid or survey control is unknown.

| Evidence | Offset from Table 3 | What the evidence permits |
|---|---:|---|
| Figure 2B, adit 1 | 70 m | Eastern working in metasediments |
| Figure 2B, adits 2 and 3 | 334 and 360 m | Western workings in granite |
| ESCAP ref. 257 and (257) | 8,232 m | Shared historical reference at 12°16′ N, 99°04′ E |
| [MAS 5460700016](Vugg-Disc-mas.csv), row 979 | 60,082 m | Country conflicts with the plotted position |
| [Linked MRDS 10158798](Vugg-Disc-links.csv), ordinal 154704 | 60,099 m | Same conflict. The shared identifier makes these dependent evidence |

The offsets are reported at computation precision to make the comparison repeatable. Field accuracy is much lower. Only the [three approximate symbols](https://syntaxswine.github.io/mineral-globe/#tagu) enter the adit filter. Earlier records retain their source coordinates.

The [publisher PDF](https://mdpi-res.com/d_attachment/minerals/minerals-09-00654/article_deploy/minerals-09-00654.pdf#page=5) embeds Figure 2 as image 250, 1528 × 2349 pixels. Use the top left as origin. Green symbols at (1230,1864), (531,1888), (489,1844) give adits 1–3 respectively. Along panel B the 5″ longitude ticks are at x ≈ 90, 364, 639, 914, 1190 and 1465. The latitude ticks are near y = 1392, 1667, 1949 and 2226. Linear interpolation between the end ticks gives

```
longitude = 99 − (25/3600) × (1465 − x) / 1375
latitude  = 12 + 14/60 + (15/3600) × (2226 − y) / 834
```

The 50 m bar spans roughly 150 pixels. The longitude ticks imply about 82 m across that distance. Keep the conflict visible. The [Phyo and Myint study](https://www.maas.edu.mm/Research/Admin/pdf/18.Daw%20Aye%20Pyae%20Phyo%20%28311-330%29.pdf#page=12), printed pp. 321–324, also describes the host contrast and gives 360 and 395 m elevations for adits 2 and 3. Its sketch has different spacing. A mineralized vein 35 cm wide is associated with two tunnels and a shaft. The text does not give positions sufficient to map three more openings. The studies share a coauthor.

ESCAP printed p. 42 restricts the veins to granitoid. Htun et al. PDF 6 report over 30 mineralized veins in metasediments and restrict *massive* veins to granitoid. The older account could describe a different portion of the workings. An original Kontapin or Tagu plan with numbered survey stations and a stated datum would help distinguish changed coverage from a location error.

**Lead for the next search.** The indexed text of [Kyushu University repository 4060151, PDF 53](https://catalog.lib.kyushu-u.ac.jp/opac_download_md/4060151/eng2967.pdf#page=53) places *Kuntabin* alongside Tagu. On 2 January 2027 both the catalog and API download links returned HTTP 403 here. No PDF fingerprint is available in this pass. Search that spelling as well as Kontapin for dated samples and a mine survey. No new sample attribution or independent confirmation follows from the search result.

## What was measured in the quartz?

[Four populations](Vugg-Tagu-fluids.csv) in seven samples sum to 297 inclusions. Htun et al. §3.4, PDF 16–19, describe doubly polished sections, a Linkam LK600 stage and a Nikon Y-IM microscope. The authors interpret the inclusions as primary. Table 2 gives the ranges and counts. Text supplies the peaks.

| Host rock around vein quartz | Type | Count | Total homogenization °C | Peak °C | wt% NaCl eq. |
|---|---|---:|---:|---:|---:|
| Granite | A, liquid rich | 89 | 230–370 | 280 | 2.9–10.6 |
| Granite | B, vapor rich | 34 | 310–390 | 350 | 6.7–12.2 |
| Granite | C, carbonic | 61 | 270–405 | 330 | 1.8–5.6 |
| Metasediments | A, liquid rich | 113 | 140–330 | 230 | 1.1–8.9 |

[Recompute the eight endpoints](Vugg-Tagu-replay.csv) using the paper's two equations. For A and B use positive ice depression d = −Tice. For C use clathrate melting T directly. Both temperatures are in °C.

```
ice        1.78d − 0.0442d² + 0.000557d³
clathrate  15.52022 − 1.02342T − 0.05286T²
```

All eight outputs round to the published one decimal. The ±0.05 °C columns illustrate rounding of inputs alone. Instrument error is larger. The authors give ±0.2 °C in the melting interval and ±2 °C above 100 °C. Carbonic phase melting and partial homogenization remain separate from clathrate melting and total homogenization. Range endpoints are paired by monotonicity within one equation only. The publication supplies no adit-level assignment here, no joint salinity and temperature series, and no complete dissolved-ion inventory. This cannot validate a simulator broth.

[Growth evidence](Vugg-Tagu-growth.csv) separates replacement, fracture filling, intergrowth, inferred overlap, crosscutting and displacement. In Htun et al. Figure 10B, wolframite replaces cassiterite and chalcopyrite fills fractures in the wolframite. Panels H and I show later covellite on chalcopyrite. The blebs in sphalerite support the authors’ overlap interpretation. The adit 1 faults are a separate constraint from Phyo and Myint. No numbered adit is assigned to the ore micrographs.

## A 1978 index in a 1996 volume

[UN ESCAP, *Geology and Mineral Resources of Myanmar*](https://repository.unescap.org/bitstream/handle/20.500.12870/4784/ESCAP-2000-MN-Atlas-mineral-resources-Myanmar-v13.pdf?isAllowed=y&sequence=1#page=164), Atlas volume **12**, PDF 1 and 3, is dated **1996** despite the repository filename. PDF 199 note 3 dates the index to **1978**. Note 1 names the underlying compilations. The [digital index](Vugg-Tagu-atlas.csv) retains factual fields, descriptions of our checks and a hash of each source row. It includes deposits, prospects, workings and 32 hot springs.

| View | Mapped | Held | Meaning |
|---|---:|---:|---|
| [All 28 headings](https://syntaxswine.github.io/mineral-globe/#mmlist) | 428 | 108 | 536 entries. Repeated names, coordinates and references are possible |
| [Activity leads](https://syntaxswine.github.io/mineral-globe/#mmwork) | 91 | 21 | 43 mapped entries with selected dated quantities and 48 other reviews |
| [Hot springs](https://syntaxswine.github.io/mineral-globe/#mmhot) | 23 | 9 | Historical thermal observations. No present activity inferred |

The last two views are subsets. The [18-area crosswalk](Vugg-Tagu-regions.csv) counts a mapped point only once and shows 77 held entries with a unique modern area. The other 31 have no unique assignment. No mapped index entry passed in Bago West, Rakhine, Yangon or Nay Pyi Taw. Start with those areas for a modern survey comparison. In contrast, Tanintharyi accounts for 114 mapped entries, including 39 with dated quantities. This concentration can reflect reporting as much as extraction.

**How to read a key.** [192-5](https://syntaxswine.github.io/mineral-globe/#registers/tagu/atlas/192-5) means PDF 192, printed p. 176, fifth ruled band after the header. Count heading bands too. Index reference 257 gives Tagu, a 1939 report of 39 tons of tin concentrate and 159 tons under W. The arsenic occurrence [166-16](https://syntaxswine.github.io/mineral-globe/#registers/tagu/atlas/166-16) shares its number and coordinates. Neither the arsenic heading nor the presence of galena and chalcopyrite confirms a saleable product.

The [production ledger](Vugg-Tagu-production.csv) extracts 82 selected dated quantities across 44 entries. It retains units as printed in tons or t, with no conversion to contained metal or assumption about which ton. W / wolfram keeps the broad source designation. The cassiterite category includes 38 tons of cassiterite concentrates in each of 195-10 and 197-1. The figure for 199-7 explicitly distinguishes metallic Sn. Do not sum adjacent items. See 192-1 for a repeated value, 193-9 and 193-11 for identical figures and 199-7 for potentially overlapping totals. Fractions on 190-9, 191-7, 192-1, 193-1 and 195-4 were read from the page. The shared 1959 report on 191-6 has seasonal amounts in different units with no secure division between mines. Rates, unsigned quantities, ambiguous separators and stocks stay in the reviews.

The first screen searched grade and description for workings and output terms. Manual review adds contexts such as pits, removed ore, slag and the product of a different mine. The 74 review notes include six entries also in the dated ledger. [Shweminbon](https://syntaxswine.github.io/mineral-globe/#registers/tagu/atlas/171-9) has copper minerals in historic gold workings. [Bawhningon](https://syntaxswine.github.io/mineral-globe/#registers/tagu/atlas/172-14) has a quarry remnant near fluorite. Its product remains open. An empty activity field means the review did not capture a signal.

### Reconstruct the rows

On PDF 164–199 the extractor renders grayscale at twice PDF resolution, thresholds and isolates rules, then groups text into eight columns. Each page's grid derives from the scan. The stored top coordinate is in page points. SHA-256 covers the compact UTF-8 JSON array of eight cells before repairs. Of 563 ruled bands, 29 are heading lines. Two continue prior descriptions (165-1 and 181-11). Four shared bands (165-4, 182-2, 191-6 and 194-4) split into a and b. Those pairs retain one original row hash each. The resulting 536 entries keep 14 legibility checks in separate coordinate fields. Do not fill gaps in the printed numbering sequence.

Modern screening assumes geographic degrees north and east and uses [MIMU via HDX](https://data.humdata.org/dataset/cod-ab-mmr), [CC BY-IGO 3.0](https://creativecommons.org/licenses/by/3.0/igo/). For the cross-border check see the [Thai boundaries](https://data.humdata.org/dataset/cod-ab-tha) and the [Thailand source notes](Vugg-Lampang.md). Administrative tests provide names and membership only. No boundary polygons are republished. Recognize spelling variants and subdivisions of Bago and Shan. The holds comprise 62 division conflicts, 17 outside or ambiguous tests, 13 missing or uncertain pairs, 12 unnamed lines and four ambiguous angular marks. The original datum, historical borders and site precision remain open.

## A printed corner and two controls in Cambodia

The Ministry of Industry, Mines and Energy [draft inventory via Open Development Cambodia](https://data.opendevelopmentcambodia.net/en/dataset/list-of-land-for-mineral-concession-areas-draft) is undated. ODC records retrieval in May 2013. The [53 parcel tests](Vugg-Tagu-agreements.csv) expand 47 numbered agreements. Multi-part items are 13, 24, 29 and 33. Search the register by listed party as well as name. The grant or agreement describes an entitlement and its stated purpose. Evidence for actual excavation or a current operator must come from elsewhere.

The [326 corner labels](Vugg-Tagu-vertices.csv) include two partial border references on item 19. The agreement card links the start page. For the five entries split over two pages, use the following additional locators in the [ministry PDF](https://data.opendevelopmentcambodia.net/km/dataset/70c5bb0c-f9c4-4d0d-9d59-93cba73efb2c/resource/7a8e0d2d-85b7-4f04-bf18-3248ab3381c7/download/listoflandformineralareas-1.pdf).

| Item | Agreement starts | Corner coordinates on next page |
|---|---|---|
| 11 | PDF 3 | PDF 4 · B C D F G H |
| 26 | PDF 6 | PDF 7 · I J K L U V W X |
| 31 | PDF 7 | PDF 8 · all ten |
| 34 | PDF 8 | PDF 9 · G H N O P |
| 40 | PDF 9 | PDF 10 · all six |

**[Khvav 41](https://syntaxswine.github.io/mineral-globe/#registers/tagu/agreements/41).** Corner C has an extra raised digit group. Reading the easting as 442900 m continues the line from B. Fit items 39 and 40 first. Their ten vertices match ODC 5 and 4 at whole-metre precision with a shift of −408 m east, +314 m north. Applying that same shift to the six test corners of item 41 matches ODC 3. This supports the reading as a hypothesis. A shared source could explain the match. Neither datum nor surveyed ground position follows from it.

**How the comparison works.** The prior [Cambodia review](Vugg-Mekong.md) gives the ODC layer sources and a separate pooled comparison of ten quarry outlines. Use the grid numbers as tens of metres except for the conditional reading above. For item 25 only, test DMS as WGS 84 projected to UTM 48N. Some letter sequences require a perimeter hypothesis to avoid crossing edges. The test order is in each row. Repeated and incomplete corners stay unresolved. For single outlines of equal vertex count, walk both directions and every cyclic start. Try the median difference along each axis and minimize the sum of residual lengths. Report the largest remaining distance. No rotation, shear, rescaling or movement of the source map is applied.

- 33 parcels agree exactly after individual translation at stored precision. Khvav 41 is the separate conditional case.
- Ten have residuals, including small rounding differences. [Bos Dambang 31](https://syntaxswine.github.io/mineral-globe/#registers/tagu/agreements/31) still differs by up to 4 km. At [Phnom Bak 33c](https://syntaxswine.github.io/mineral-globe/#registers/tagu/agreements/33c) a separate fit still leaves 2 km of discrepancy. This differs from the pooled test because the translation here is fitted to each parcel separately.
- Five have different vertex counts. Three have incomplete or repeated coordinates. One lacks a comparable outline. The ODC candidates come from the previous release's [area register](Vugg-Mekong-areas.csv). Of 51 proposed links, 47 cite the list in ODC's reference field. A shared citation is insufficient to prove identity.

The ODC adaptations and parcel comparisons are attributed to the ministry and Open Development Cambodia, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The current additions transcribe labels, normalize units and perform the comparisons above. Refer to ODC's [concession profiles](https://opendevelopmentcambodia.net/profiles/mining-concessions/) for the published areas.

### Thmei North · two temperatures, two stage vocabularies

[Angkor Resources, 13 October 2026](https://thenewswire.com/press-releases/1Bb4FnjNb-angkor-resources-reports-university-study-supporting-copper-molybdenum-porphyry-potential-at-andong-bor-cambodia.html) summarizes university work at Andong Bor. Table 3 gives quartz fluid ranges of 300–415 °C with 2.2–8.3% salt and 185–233 °C with 3.39–6.45% salt. Table 2 calls the hotter interval Main, while Table 3 calls it Early. Keep both labels and leave the salt basis unassigned. The [two rows](https://syntaxswine.github.io/mineral-globe/#registers/tagu/fluids/TE) are secondary reports. Recover the Kyushu University and Institute of Technology of Cambodia sample key and original measurements before correlating individual vein sets. ODC 430 gives regional context only.

## Coverage and reproduction

The [country counts](Vugg-country-coverage.csv) remain a baseline. Myanmar has 347 public records, 318 with points, and 49 of 302 yearbook identifiers unplaced. Cambodia has 38 public records and 21 of 23 identifiers unplaced. These new historical and parcel filters can overlap the baseline. They add no asserted yearbook matches. No Vugg code or recipe changed.

[Eight source files](Vugg-Tagu-sources.csv) have byte sizes, retrieval URLs and SHA-256 hashes. [67 text digests](Vugg-Tagu-pages.csv) cover the indexed and cited PDF pages after splitting and rejoining whitespace with single spaces. Figure checks also depend on the original bytes. The underlying PDFs and boundary archives are not bundled. [Tagu data](Vugg-Tagu.json) and its CSV components are fingerprinted under `tagu_audits` in [provenance](provenance.json).

From `source/occurrences` run

```sh
python tagu.py
node check_tagu.cjs
node check_tagu.cjs --browser
```

For a full source replay, place files by the exact keys in `atlas36/th49` and put the Thai archive in `atlas36/th48`. Each needs an adjacent `.url` sidecar with the corresponding source URL. Check the fingerprints first. Expect the same ODC areas and Disc rows as this release. Run `python tagu.py --sources --poppler` to compare against the originals without writing files. For a reviewed rebuild only, add `--write`, then rebuild the globe, update the manifest and rerun the public tests.

This pass used PyMuPDF 1.27.2.3, OpenCV 5.1.0, NumPy 2.3.5, Shapely 2.2.0, pyogrio 0.13.0, pyproj 3.8.0 and lxml. The second reader uses Poppler's pdftotext. It checks alphanumeric tokens in the corresponding band for the reference, locality, division and angular fields, tests 76 numbers and six original fraction strings, finds the parties and all 326 corner labels on the specified pages and recovers the four Table 2 sequences. This checks transcription and locator agreement. An independent archival source is still needed to verify the historical claims.

[Extraction and checks](source/occurrences/tagu.py) · [Globe views](source/occurrences/tagu.js) · [Browser and record tests](source/occurrences/check_tagu.cjs)
