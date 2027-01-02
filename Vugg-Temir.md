# Two anniversaries and one combined coal mine

[Open the eight positions](https://syntaxswine.github.io/mineral-globe/#registers/temir/karaganda/COM-2) · [Browse extraction areas](https://syntaxswine.github.io/mineral-globe/#kazakhstan) · [Test the emerald salinities](https://syntaxswine.github.io/mineral-globe/#registers/temir/emerald/I-2)

The [previous comparison](Vugg-Cairn.md) found two coal references within 101 metres of GN-11475879 in Kazakhstan. The name on the point commemorates the 50th anniversary of the USSR. The nearest project record says Kuzembaev. Why would the two be neighbours?

## Read the operation before choosing a shaft

* The [Kuzembaev mining plan, PDF 120](https://www.gov.kz/uploads/2020/9/16/b2b41560be3edaeddd2f54a25323a920_original.59532024.pdf#page=120) identifies two districts of the combined mine. District 1 was the former 50th Anniversary of the USSR mine. District 2 was the former T. Kuzembaev mine. The [boundary description on PDF 17](https://www.gov.kz/uploads/2020/9/16/b2b41560be3edaeddd2f54a25323a920_original.59532024.pdf#page=17) names the former 50th Anniversary of the **October Revolution** mine to the east and south. Dropping the end of either name would confuse a component with a neighbour.
* The [14 December 2022 filing, KZ14RYS00327203, §3, PDF 5](https://ecoportal.kz/Rubric/RubService/LoadFile/19648#page=5) repeats the district distinction and gives contract 144 of 5 December 1997. Its geographic coordinates have 82 minutes of latitude and 65.28 seconds of longitude. Those fields fail a degrees-minutes-seconds check. No undocumented conversion or repair was used.
* [Object 270127903432000000](https://traderesources.e-qazyna.kz/ru/traderesources/res-subsoil/res-solid-mineral/solidmineralobject/list/270127903432000000/view), [sheet 3, row 9](https://traderesources.e-qazyna.kz/ru/traderesources/res-subsoil/res-solid-mineral/Mining/solidmineralobject/list?p=3), names 15 fields and mentions coal and methane. Its Russian description has the same contract number and date as [the public contract list](https://traderesources.e-qazyna.kz/ru/traderesources/res-subsoil/res-solid-mineral/contracts/mining/list), page 1 row 11. The 2022 filing cites extension to 2042. The list displays 21 January 2050. An amendment or register history is needed to explain that change. The listing is marked saved. The separate contract entry has an active label.
* The one polygon supplied with that object covers only **position 8** of COM00619.00. It also contains GCO-1769, WQC-968, WQC-969 and two gazetteer names. Neither the Kuzembaev project point nor the USSR-anniversary point falls inside it. Keep the listed polygon exactly as supplied. Do not stretch it around all the names in the description.

### Eight positions with a single production history

[Position comparisons](Vugg-Temir-karaganda.csv) use each original Jasansky et al. [facility](https://doi.org/10.5281/zenodo.7369478) position against the 21 Kazakhstan [coal project](Vugg-Forge.md) points from the August 2026 Global Coal Mine Tracker extract. Each has a different nearest project. Printed millimetres preserve the WGS84 calculation and do not imply survey precision.

| Facility position | Closest project | Distance, m | Inside displayed object |
|---:|---|---:|---|
| 1 | Kostenko | 232 | No |
| 2 | Kuzembaev | 36 | No |
| 3 | Saranskaya | 9 | No |
| 4 | Abayskaya | 80 | No |
| 5 | Kazakhstanskaya | 61 | No |
| 6 | V. I. Lenin | 66 | No |
| 7 | Shakhtinskaya | 127 | No |
| 8 | Tentekskaya | 1,002 | Yes |

Position 8 also has the largest offset. No annual production figure is assigned to a component or divided among eight shafts. The combination of the two names is documented. The specific structures at the three nearby points still need an industrial plan with shaft numbers and a grid.

### How far can a regional map take this?

[Figure 2.1, PDF 17](https://hearings.ndbecology.gov.kz/Public/PubHearings/LoadFile/258065#page=17) in a Sherubay Komir filing distinguishes three symbols. Use the original 884 × 754 embedded raster, pixel origin at upper left. The USSR, Kuzembaev and October symbols were read at approximately (566,230), (630,207) and (692,173). These are separate targets. None was used to fit the transformation.

The [control table](Vugg-Temir-control.csv) and [calculator](source/occurrences/temir.py) fit an affine transform by least squares to six named coal-project references in WGS84 / UTM 43N. GN-11475879 is about 683 m from the transformed USSR symbol, 3,859 m from Kuzembaev and 8,456 m from October. Dropping any one control preserves that order. The omitted point can miss by **2,745 m**. These project positions have unspecified spatial precision. The symbol comparison supports a district interpretation only. No new absolute marker was created from the figure.

## A separate national register

The [e-Qazyna extraction object list](https://traderesources.e-qazyna.kz/ru/traderesources/res-subsoil/res-solid-mineral/Mining/solidmineralobject/list) on 1 January 2027 yielded **247** entries on 17 pages. [Objects](Vugg-Temir-objects.csv) retain all 18-digit identifiers as strings, both names, listing status, source page, row and card URL. Import ID fields as text to avoid spreadsheet rounding. The [55 contract entries](Vugg-Temir-contracts.csv) come from four separate list pages. Register status is a snapshot. These listings include past fields, technogenic materials, combined exploration and extraction, draft entries and groups.

| Decision | Objects |
|---|---:|
| Screened geometry · extraction | 133 |
| Screened geometry · exploration and extraction | 36 |
| Public detail returned an HTTP 302 redirect | 73 |
| Self-intersecting boundary | 4 |
| At least one vertex outside the Kazakhstan map screen | 1 |

The 73 redirects include 48 contract-signed listings, 19 drafts and six deleted entries. These decisions record retrieval behaviour. No polygons have been inferred for them. Both names match the list on the 174 available cards. On 29 cards a protocol-signed listing has a payment label on the detail page. One competition has different labels on the two pages. Preserve each pair without inferring a change date.

* [Material terms](Vugg-Temir-materials.csv) preserve 233 short matches on 171 cards, including held objects. These are mentions in descriptions and can include a parent deposit or recovered material. Labels do not certify output or exhaust every substance. The zinc entry for Limannoye uses the Kazakh description where the Russian term is misspelled. Three cards have no assigned material. Fourteen object descriptions give a matching numeric contract portion and issue date. Repeated numbers, suffixes, punctuation and omissions prevent an automatic one-to-one join.
* [209 polygon parts](Vugg-Temir-parts.csv) retain the WKT from the public geometry viewer, the vertex count, validity result and a digest of each WKT string. Interpret x as longitude and y as latitude in geographic degrees, using the atlas WGS84 screen. No independent datum certification. Hold an object if a part is invalid. Check every supplied vertex and the representative point against the same Natural Earth map units as the [name layer](Vugg-Cairn.md). A border disagreement can reflect generalization.
* The **169** plotted objects have 154 distinct label coordinates. Labels lie inside the largest connected component after union, chosen by geodesic area. They do not locate mine entrances. [14 equal-footprint pairs and 9 other overlapping pairs](Vugg-Temir-overlaps.csv) remain distinct. Edge contact alone does not count. These records do not add to the existing 345 Kazakhstan inventory records or the global total of 781,907.
* [Strict interior checks](Vugg-Temir-matches.csv) compare all public positions, including secondary ones, plus the 70 Kazakhstan names from GeoNames. A broad geographic prefilter encloses Kazakhstan. There are 61 inventory hits across 31 objects and 11 name hits. A total of 32 objects have either kind of hit. The other 137 are leads for research. No result establishes a unique operation. © [GeoNames](https://www.geonames.org/about.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), filtered and compared.


## Two fluids in the same emerald?

[Table 3, p. 165](https://ige.org/archivos/laboratorio/esmeraldas_de_Delbegetey_Kazajstan.pdf#page=7) in [Gavrilenko et al. (2006)](https://doi.org/10.1180/0026461067020321) reports [nine inclusion assemblages](Vugg-Temir-emerald.csv) in Delbegetey emerald. The counts sum to 64 inclusions, 16 primary and 48 pseudosecondary. The table gives nine summaries. Total homogenization spans 398–418 °C and calculated salinities span 4.06–9.65 wt% NaCl equivalent. The authors' temperature and pressure interpretation of 420–600 °C and 570–1,240 bar depends on isochores and an upper temperature assumption (PDF 12–13). Keep it separate from the measured transitions.

Look at I-1 and I-2. Both are P1, in growth zones of crystal I. Cooling revealed a carbonic meniscus in one. Its absence in the other is an observation with a detection limit. In I-2, I-3 and III-1 the authors use clathrate behaviour for salinity. For aqueous inclusions they use ice melting. Methane is inferred. The component fractions come from modelling with BULK. The study gives no direct elemental assay of the precursor liquid.

The [texture observations](Vugg-Temir-textures.csv) carry individual limits. P2 may record later trapping along an irregular surface. PS1 and PS2 differ by orientation. PS3 crosses growth zones, so at least that part of the emerald predates the fracture. Healing could occur while the crystal was still growing. The same table records regional intrusion, alteration and dissolution relationships. Read the qualifier before using any row as an order constraint.

### What mass was in the denominator?

[All 144 table positions](Vugg-Temir-cells.csv) include identifiers, blanks, printed values and the PDF word boxes where present. The table is sideways. A minus sign extracts as `ÿ` in this file. The [calculation](source/occurrences/temir_study.py) pairs one Na with one Cl. Set salt mass to 58.44 times the Na fraction and water mass to 18.01528 times the water fraction. Test 100 × salt / (salt + water). Allow ±0.0005 around the three-place fractions and ±0.005 around the printed percentage. Count an endpoint touch as overlap.

* **I-1** gives 4.77674% with a rounding range of 4.62261–4.93054%, below the printed 5.01%. I-13, I-10 and I-14 also fall outside this first test.
* If only the listed components are present, the water fraction plus twice the paired ion fraction plus the reported gas fractions must equal one. Requiring exact closure also puts II-2 outside. The code evaluates the vertices of the feasible region using exact fractions. An empty gas cell remains empty in the transcription.
* **I-2** gives 9.68797% on the aqueous basis, compatible with the printed 9.65% after rounding. Including 44.01 times the CO₂ fraction and 16.043 times the CH₄ fraction in the denominator gives 6.26426%. All three carbonic summaries overlap the aqueous calculation and miss the gas-inclusive calculation with closure.

[Compare all nine tests](Vugg-Temir-salinity.csv). These intervals describe rounding under stated conventions. They omit analytical error and possible differences between averaging compositions and averaging calculated salinities. The individual measurements and model inputs would distinguish those explanations. No published number was changed and no Vugg recipe was inferred.

## A second check in calcite-healed fractures

[Yensepbayev et al. (2022)](https://doi.org/10.51301/ejsu.2022.i2.05) give thermal measurements from limestone fractures in the Pre-Urals. Compare [Table 1 and Figures 2–3, PDF 2–3](https://pdfs.semanticscholar.org/3f66/7fb76b48e65275283c086302fd2b041011f5.pdf#page=2). The two-phase aqueous populations have different homogenization ranges depending on which passage one reads.

| Population | Per histogram | Table, °C | Prose, °C | Freezing / melting plot extent, °C | Reported group salinity, wt% NaCl eq. |
|---|---:|---:|---:|---:|---:|
| Dombar Hills | 17 | 76–106 | 78–106 | −7.5 to −3 | 11.2 |
| Alexandrovka | 13 | 90–255 | 91–242 | −3.3 to 0 | 5.3 |

[52 bins](Vugg-Temir-bins.csv) preserve the plotted intervals, including zeros. [Pixel checks](Vugg-Temir-heights.csv) measure the central columns of the original images 35, 37, 43 and 45. Count pixels where blue minus red exceeds 60. The respective vertical scales are 64, 47, 44 and 50 pixels per count, with a three-pixel tolerance. The charts bound observations. They cannot determine exact endpoints or pair an individual homogenization measurement with an ice transition. Treat the two distributions per locality as views of a population, with 30 observations per variable across both localities. A named quarry elsewhere in the text cannot place the fracture samples.

## Replay

Run from `source/occurrences` in the globe checkout.

```sh
python temir.py
node check_temir.cjs
```

The first check recomputes the study tables and compares the compact [globe data](Vugg-Temir.json). The second checks routes, cross-links and projected vertices. For a full source replay use `python temir.py --sources` with the local atlas inputs, the geometry dependencies and original responses in `steppe33`. The [201 file receipts](Vugg-Temir-sources.csv) cover 21 lists, 174 cards and six PDFs. The 73 redirects have separate `obj<ID>.code` status receipts. A fresh website response may differ. The [27 page fingerprints](Vugg-Temir-pages.csv) use PyMuPDF 1.27.2.3, 144 dpi grayscale and normalized extracted text. The additional Kostenko pages are contextual and supply no fitted control coordinates. The local source cache is excluded from publication.

With the full build inputs, run `python public_release.py`, `python check_workings.py` and `node check_temir.cjs --browser`. The browser check follows position 8, reverse links, mobile routes, withheld records and the chemistry view. The archive manifest lists the public table hashes.

The [Bukuka question](Vugg-Taiga.md) remains separate. No document in this work links the old 3/56 pit 18 specimen to Buk-4 from the 2019 study. Repeated pit numbers in a different mining district supply no such link.
