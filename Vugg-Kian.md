# Where did the emerald come from?

[Spin the globe with gem references](https://syntaxswine.github.io/mineral-globe/#gems) · [Production reports](https://syntaxswine.github.io/mineral-globe/#gemmines) · [Beyond 1 km](https://syntaxswine.github.io/mineral-globe/#gemgaps) · [Read the Madagascar register](https://syntaxswine.github.io/mineral-globe/#registers/kian/countries/MG) · [Open the laboratory plot](https://syntaxswine.github.io/mineral-globe/#registers/kian/marks/B32)

The label **Morafeno** on a historical emerald record is plausible. The point lies half a kilometre from a settlement of that name. The same record mentions Mananjary, however, and the point lies **310.71 km** from the coastal city. The contemporary field map places the workings close to that city. This release preserves the label, holds the point and makes both pieces of evidence inspectable.

## A global register with three different units of observation

Annegret Flöter, Päivi Lujala and Jan Ketil Rød describe the collection in the codebook supplied with [Päivi Lujala’s GEMDATA download](https://www.paivilujala.com/gemdata.html). [PRIO](https://www.prio.org/data/25) gives an update date of 1 February 2005. Cite Päivi Lujala (2009), *Deadly Combat over Natural Resources: Gems, Petroleum, Drugs, and the Severity of Armed Civil Conflict*, Journal of Conflict Resolution 53(1), 50–71. The sources collate older literature, atlases and place names. PRIO's separate diamond inventory already has its own [review](Vugg-Pipes.md).

| Source | Records | Interpretation |
| --- | ---: | --- |
| [Main register](Vugg-Kian-dbf.csv) | 1,022 | Locations in 61 country or area labels. A record can describe a district, town or individual deposit. |
| [Errata](Vugg-Kian-errata.csv) | 248 | All retained off the map, including rows with coordinates. |
| [Compact table](Vugg-Kian-groups.csv) | 623 | Grouped observations. The codebook says 622 on p. 8. Both the database and shape index contain 623. No extra sites added. |

[Country checks](Vugg-Kian-countries.csv) cover 85 areas across the first two files, matching the printed country name to the globe’s country list after explicit spelling and label normalization. Keep the original FIPS codes and identifiers. Inconsistent FIPS labels make joins by code alone unreliable. Each area's core inventory and unplaced USGS Yearbook count remain visible. The counts may overlap.

The [site decisions](Vugg-Kian-sites.csv) include 943 mapped main records across 57 areas and 863 distinct coordinate pairs. This is a separate archive filter. The core inventory is unchanged. The layer offers [ruby](https://syntaxswine.github.io/mineral-globe/#gemruby), [sapphire](https://syntaxswine.github.io/mineral-globe/#gemsapphire) and [emerald](https://syntaxswine.github.io/mineral-globe/#gememerald) views. A given row can appear in several.

- **Production.** Page 6 defines code 1 as confirmed by the compilation. Of 519 such rows, 480 pass the map screen, including 457 outside the US. Code 0 combines absence and unknown. Code 2 on BM054GEM, CA018GEM and MU001GEM lacks a definition on that page. The last two digits of a location do not convey surveyed accuracy. Two code-0 rows, BR104GEM and US013GEM, have recorded production years. The archive leaves the contradiction visible. A further 95 code-1 records in errata remain off the globe.
- **Years.** A printed 1945 may stand for an earlier year. In the main file 231 discovery and 179 production dates use that value. Zero means missing, as does 99999 for compact dates. Keep year precision separate. The flag 1 means disputed and 2 means precise in the source's scheme. See p. 7.
- **Material.** There are 20 flags. A star indicates 5, the original major-gem flag. Code 1 indicates presence without a ranking. The columns MOGANITE and PERIODIT remain literal and require mineralogical review. Five main rows lack any positive flag. On errata Sheet1 row 95 the Ruby field contains a place name. It contributes no ruby occurrence.
- **References.** The source columns are leads to earlier literature. [The codebook index](Vugg-Kian-references.csv) resolves 186 of 187 different numbered tags cited by the two files. Page 24 steps from URL062 to URL064. [Errata row 187](https://syntaxswine.github.io/mineral-globe/#registers/kian/sites/E187) still has URL063. Supplied URLs can be obsolete.

### A nearby core pin is a reason to look again

A spherical search with a generous radius selects possible neighbours among the 781,907 public records. WGS84 ellipsoidal distance then decides inclusion at 1,000 m. [141 pairs](Vugg-Kian-near.csv) involve 71 GEMDATA locations, 36 of them flagged for production. We tested core reference points, irrespective of commodity, without assigning identities or comparing all permit or quarry footprints.

That leaves **444 historical production references without a core point inside 1 km**, including 423 outside the United States. Brazil contributes 46, Madagascar 43, Tanzania 32, Australia 29, Myanmar 25 and India 23. These are research leads. The source rounds coordinates to two decimals and sometimes supplies a nearby town or an entire region. A true match could readily fall outside this radius. Pearl locations may be offshore and do not establish land extraction.

### Reconstructing the compact groups

The compact shapefile uses World Eckert VI. We transformed each of its [1,022 vertices](Vugg-Kian-vertices.csv) back to WGS84 and compared the multiset in each group with the main table at its original two-decimal precision. Repeated coordinates retain their multiplicity. The two different means on screen use the full reference positions and the compact attribute table respectively.

- [Brazil 121](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/121) and [Sri Lanka 262](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/262) both end their 200-byte membership field with a comma at character 199. Each prints 20 IDs. BR069GEM and CE021GEM through CE053GEM account for the otherwise unlisted records in their countries. Including them reproduces all 21 and 53 vertices. These 34 memberships are inferred. Coincident points carry no inferred order.
- [Papua New Guinea 210](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/210) lists PP001GEM where the main file has CG001GEM. It is the only main record with that country name. Both files put the point at 14° E, 5° S, inside the Democratic Republic of the Congo. This is a proposed cross-reference with a key discrepancy. Neither longitude has been repaired.
- [Atrisan 301](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/301) reads Niger in the main file and Cameroon in the compact file, position source and codebook p. 13. The compact table swaps latitude and longitude. Its actual vertex differs even from that pair. [Egypt 395](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/395) changes one position and [Tajikistan 486](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/486) changes four. These six positions account for every unmatched vertex.
- The codebook p. 10 rules for 20 gem flags, mining, two years and two precision fields yield **548 individual differences in 302 groups**. The [comparison table](Vugg-Kian-differences.csv) stores both values. There are 492 precision differences, six year differences, 12 mining differences and 38 gem-flag differences. [Group 67](https://syntaxswine.github.io/mineral-globe/#registers/kian/groups/67) contains only AS045GEM, yet its production flag changes. No aggregation of neighbouring mines could explain that case. The site filter uses the full file.

The [Natural Earth map-unit screen](Vugg-Kian-borders.csv) uses the existing [1:10m geographic units](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-details/). It finds 57 points without an interior, one unit outside the list and 17 country differences. A failed test can reflect coast generalization, a border or an offshore site. We also hold Atrisan, ID012GEM (Lampung at latitude zero) and the two Mananjary references below. Other checks sometimes overlap these holds. There are 79 distinct main-file holds.

## Madagascar · following a name

[Follow the district evidence](Vugg-Bary.md) from the 1993 quarry sketches to the 2003 mine sections and a redrafted 2020 map. The district diagram adds local detail while keeping the 2006 collection site unresolved.

[Devenish et al. (2023)](https://doi.org/10.1016/j.exis.2023.101311) compiled ruby, sapphire and emerald localities to examine the relationship of gem mining and biodiversity. Their [supplement, pp. 11–17](https://pure.bangor.ac.uk/ws/portalfiles/portal/60819586/Accepted_Version._Supplementary_Information._Mapping_to_explore_challenges_and_opportunities.pdf#page=11) is the basis of the [69 deposits](Vugg-Kian-deposits.csv) and [69 distances](Vugg-Kian-distances.csv). Twelve deposits have a name in the historical gem register, six in the Yearbook. These searches require a complete name within a place field and preserve every hit. They can miss spelling variants. Check material, operator, date and identity separately.

There are 13 primary and 56 secondary deposits. These terms refer to the geological setting. The distance in S4 measures separation from a modeled prospective zone. Zero is possible even when a working's location is uncertain. No new coordinates were inferred from distances or from listed field visits. The [paper's data statement](https://nora.nerc.ac.uk/id/eprint/536018/1/1-s2.0-S2214790X23001016-main.pdf#page=9) leads to a GitHub profile. We did not locate a separate coordinate file there.

Names reconcile after case normalization and four explicit variants (parentheses around Village, Sakameloka, Manamboay ZV and the 2018 rush qualifier). [Two S3 rows for Ambarinakoho](https://syntaxswine.github.io/mineral-globe/#registers/kian/deposits/M05) are indistinguishable. S4 reports 43.05 and 62.48 km. The two rows keep both alternatives. [Andilamena](https://syntaxswine.github.io/mineral-globe/#registers/kian/deposits/M15) has two historical records, one S3 row and a Yearbook listing. At [Maniry](https://syntaxswine.github.io/mineral-globe/#registers/kian/deposits/M51) the deposit is ruby but the facility extracts labradorite. None of these comparisons merges sites.

The [USGS Madagascar 2024 Yearbook](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-madagascar.pdf#page=7) and the [global facility inventory](https://doi.org/10.5066/P1KEQASH) give 19 gemstone entries representing 18 facility IDs. The [crosswalk](Vugg-Kian-facilities.csv) retains the printed row order, product, operator, location and capacity. The aquamarine and quartz rows at Tsaramanga share MDG0010. [Andranondambo and six other sapphire entries](https://syntaxswine.github.io/mineral-globe/#registers/kian/facilities/F13) each carry 9eC2. The note on p. 9 makes this a single shared estimate of 9 metric tonnes. No site allocation or output is established.

### Two distant emerald coordinates

[Pardieu and colleagues](Vugg-Bary.md#a-documented-alias-and-two-different-points) report the historical name Ankadilalana for the Ambodibakoly working. The [two populated-place labels](Vugg-Bary-aliases.csv) are 216.19 km apart. Keep both rows under review.

[Schwarz (1994), Fig. 2 and p. 90](https://www.gia.edu/dam/migrated-assets/_assets/1ab88500652bca5f-Emeralds-Mananjary-Region-Madagascar-Internal-Features.pdf#page=3) shows the cluster and places Morafeno about 30 km southeast of Ankadilalana. [Distances](Vugg-Kian-offsets.csv) use the coastal [Mananjary settlement](https://www.geonames.org/1061335/) and [Kianjavato village](https://www.geonames.org/1063531/) as controls. Both carry the same second-order administrative code, 23209. Place positions from the [GeoNames Madagascar extract](https://download.geonames.org/export/dump/MG.zip), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [eight place checks](Vugg-Kian-places.csv) retain original IDs, lines and hashes, including three already known mine and quarry names.

| Record | From Mananjary | From Kianjavato | Decision |
| --- | ---: | ---: | --- |
| [Morafeno](https://syntaxswine.github.io/mineral-globe/#registers/kian/sites/MA010GEM) | 310.71 km | 277.48 km | Withhold. Another Morafeno, 1058595, is only 0.50 km away. Two other settlements with that name share code 23209. |
| [Ankadilalana](https://syntaxswine.github.io/mineral-globe/#registers/kian/sites/MA015GEM) | 243.46 km | 210.19 km | Withhold. The point falls far outside the mapped cluster. |
| Ambodibakoly | 46.90 km | 6.22 km | Keep as a locality reference. |
| Irondro | 41.97 km | 12.32 km | Keep as a locality reference. |

The Yearbook's regional label for Mananjary is preserved. Neither proximity to Kianjavato nor the generic facility at Mananjary can identify the source of a laboratory chip. MA038GEM has only the broad label Malagasy. It supplies no specific emerald locality for this test.

## Kianjavato · how many fluids and which quartz?

[Vapnik, Moroz, Roth and Eliezri (2006)](https://doi.org/10.1180/0026461067020320), *Mineralogical Magazine* 70, 141–158. [Source PDF](https://repository.geologyscience.ru/server/api/core/bitstreams/7bcfe365-1c46-40b8-8b68-bd296e060553/content). The map is anchored at a settlement. The paper gives deposit-scale provenance. It does not tie the analyses here to one named working.

- [One mixed inclusion](https://syntaxswine.github.io/mineral-globe/#registers/kian/raman/R1284) has [two CO₂ bands and one methane band](Vugg-Kian-raman.csv) at 1284, 1389 and 2914 cm⁻¹. Fig. 9, p. 152 associates final melting at −65 °C and liquid homogenization at −19 °C with this inclusion. Its caption gives no separate sample code or unique host. Peak positions do not establish gas fractions.
- [Daughter phases](Vugg-Kian-solids.csv) follow Fig. 10 and p. 149. Raman measurements identify carbonates and nahcolite in emerald. The authors report nahcolite in two inclusions. The figure counts solid phases. Its bars cannot be converted directly into inclusion counts. Quartz solids were too small for analysis and their carbonate interpretation remains indirect.
- [Twelve thermal observations](Vugg-Kian-thermal.csv) keep phase, host scope and usual versus exceptional readings. Pages 143 and 147 describe a heating–freezing stage and the aqueous ice-melting results. At p. 150 the authors estimate about 1–2 wt% NaCl equivalent. The Fig. 12 calculation uses 2 wt% and selects aqueous homogenization values of 150 and 290 °C. Combined with gas isochores, this gives a modeled 250–450 °C interval at 1.5 kbar. These constraints leave the actual dissolved species and precursor inventory unresolved. Vugg is unchanged.

### Two panels, two counting problems

[The plotted positions](https://syntaxswine.github.io/mineral-globe/#registers/kian/marks/B32) pair CO₂ homogenization with the authors’ visual estimate of the water volume fraction in mixed inclusions. In Fig. 8b the temperature scale runs from 4 to 32 °C, with a 0–100% vertical scale. We use image object 66 on PDF page 11 at 3,569 × 4,129 pixels. Tick checks and connected components locate the marks. [Pixel boxes](Vugg-Kian-marks.csv) use a top-left origin and zero-based coordinates. The reader can recover the plotted estimates from the bounding-box center (x, y).

```text
T = 4 + (x − 481) × 28 / 3009       round to 0.5 °C
water share = (3748 − y) × 100 / 1605       round to 10 vol.%
```

The plot resolves into eight circles for primary emerald inclusions, 13 squares for pseudosecondary emerald, 25 diamonds for quartz and two overlapping positions. The overlaps occur near 9.5 and 27 °C at 20% water. We assign neither host nor multiplicity there. In [Fig. 8a](https://syntaxswine.github.io/mineral-globe/#registers/kian/bins/10), counting the [stacks](Vugg-Kian-bins.csv) gives 11, 14 and 27 respectively, a total of 52. The panels do not supply individual IDs. Multiple measurements can plot at one position. We retain both counts without adding artificial points.

### Growth interpretation

[Four observations and limits](Vugg-Kian-growth.csv) connect Fig. 11 and pp. 146–155. One quartz grain with re-equilibrated CO₂ inclusions may record an earlier event. Other quartz could have grown with emerald or afterward. The paper also interprets several fluid populations as contemporaneous during emerald growth. The atlas keeps those alternatives visible. The 490 ± 8 Ma date on p. 143 refers to phlogopite. It is insufficient to assign an age to an emerald inclusion.

## Replay and attribution

[Download register](Vugg-Kian-sources.csv) · [ZIP members](Vugg-Kian-members.csv) · [111 page checks](Vugg-Kian-pages.csv) · [Extractor](source/occurrences/kian.py) · [UI tests](source/occurrences/check_kian.cjs). Accessed 2 January 2027. Publisher files stay with their hosts.

From `source/occurrences`, `python kian.py` verifies public counts, rebuilds country summaries and checks the packed data. `node check_kian.cjs` exercises all 2,161 browsable records, filters, held IDs and internal record links. Add `--browser` with Playwright and a browser installed to test the offline globe at desktop and phone widths.

For original replay, check file sizes and SHA-256 values. Keep `ne-units.zip` in the working directory and the other nine files in `atlas36/strata56/` by register key with adjacent `.url` files containing each source address. Use the same public map parts. Run `python kian.py --sources --second` with Python 3.12, PyMuPDF at the version in the page table, pyogrio, Shapely, pyproj, NumPy, SciPy, xlrd, lxml and Poppler pdftotext. Mutable pages, gazetteers, rendering libraries and ZIP replacements can change hashes.

The raw reader checks each dBase value and SHX offset against its shape and compares values and geometry with GDAL. CP850 is a reading choice based on the accent bytes in the file. Some names still contain question marks. Row hashes cover original bytes, including the dBase deletion marker. Worksheet hashes cover compact JSON of the original cell values. Text hashes use whitespace-normalized page text and raster hashes use 72 dpi grayscale samples. Poppler independently checks both supplement tables and all capacity cells. Manual figure readings, inferred memberships and name comparisons remain reviewable judgments.
