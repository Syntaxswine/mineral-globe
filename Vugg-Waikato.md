# A point on a coast, a sample in a vein

[Open the New Zealand register](https://syntaxswine.github.io/mineral-globe/#registers/waikato) · [Follow Kalguty vein 87](https://syntaxswine.github.io/mineral-globe/#registers/waikato/chemistry/K-197-W) · [73 source files, dates, hashes and requests](Vugg-Waikato-sources.csv)

## New Zealand • 7,146 source records

The [Talisman project](Vugg-Qin.md) adds one reference inside permit 51326 in both editions. The initial Waikato release added 5,813 markers. It restores the published coordinates of two USGS facilities after review, adds 5,132 Aggregate & Quarry Association records and 679 names from the separate GERM layer. The [country register](Vugg-country-coverage.csv) retains the publishers’ labels. A second count uses Natural Earth interiors. Both can include duplicate operations. No title, output row or regional deposit below adds another marker.

### Two coast checks

Start with [USGS INDOPAC](https://doi.org/10.5066/P13YRCDU), [the feature rows](Vugg-Baksan-features.csv), [the seven comparisons](Vugg-Waikato-review.csv) and [the land outlines](Vugg-footprints.csv). Both coordinates missed the generalized Natural Earth coastline. LINZ Topo50 puts them inside land at its scale. The positions were left unchanged.

* [Rockies • IPP977](https://syntaxswine.github.io/mineral-globe/#registers/waikato/review/IPP977) falls inside LINZ 8771, **53.93 m inside mining permit 52661** and 67.44 m inside Tang & Werner outline TW-43109. NZP&M lists Rockies Mining Limited and 14.24 ha. The [Stockton planning report, §4.2.2](https://ttpp.nz/wp-content/uploads/2024/12/Appendix-1b-BCZ-2-Stockton-Mine.pdf#page=10) connects RC10055, the opencast coal site and that permit. The plateau name does not connect this site to Stockton’s reported tonnage. No Rockies row was found by name in the eight annual tables below.
* [Waikato North Head • IPP968](https://syntaxswine.github.io/mineral-globe/#registers/waikato/review/IPP968) falls in LINZ 9133 and 558.63 m inside TW-50620. The **target** in its map citation, distinguished from the viewport centre, is 2,045.66 m away and 354.44 m inside the same footprint. The [iron tracker reference](https://syntaxswine.github.io/mineral-globe/#mine/GIO-100000129355) for NZL0025 is 2,232.50 m from IPP968 and 171.68 m inside. [NZ Steel evidence, paragraphs 8–10](https://www.waikatodistrict.govt.nz/docs/default-source/your-council/plans-policies-and-bylaws/plans/district-plan-review/hearings/hearing-1/submitter-evidence/proposed-district-plan-hearing-1-evidence-grant-huggins-for-nz-steel.pdf#page=4) describes the river mouth, concentrate pipeline and a licence through 2066. The current service returned no mining title covering the USGS point. Recover the licence plan before making a boundary or face claim.

Tang & Werner mapped mining land, including processing or waste areas. Positive edge distances mean inside, negative outside. The [existing screen](Vugg-methods.md#a-point-outside-an-outline) checks the published geometry in EPSG 6933. For local distances the study transforms its vertices and points to NZTM2000, EPSG 2193. Point separations use WGS84 geodesics. Decimal places permit replay and do not imply survey precision.

### From the national service to the markers

GNS Science / Earth Sciences New Zealand and AQA supplied the [quarry layers](https://gis.gns.cri.nz/server/rest/services/NZL_CriticalMinerals/NZL_AQA_Quarry_Database/MapServer). Adapted with credit under the [GNS web maps CC BY notice](https://maps.gns.cri.nz/). The layer metadata had no separate licence statement. We selected fields, converted coordinates, expanded material codes and added flags and comparisons. Retain the raw field alongside any expansion.

| Layer | Records | Mapped | Basis |
|---|---:|---:|---|
| 1 | 2,077 | 2,077 | 916 operating and 1,161 part-time |
| 2 | 3,033 | 3,033 | 2,103 historic, 872 recently operated and 58 under care and maintenance |
| 3 | 2 | 0 | Ancillary records only |
| 4 | 22 | 22 | Satellite sites with their own coordinates |
| 6 | 2,166 | 679 | GERM names outside AQA, unconfirmed activity |

[All 7,300 records](Vugg-Waikato-quarries.csv) use layer plus object ID within this export. AQA reuses 613 object numbers across layers. Even Q_INDEX 1683 recurs, once for a part-time commercial site (1-1667) and once for a historic farm site (2-1668). Keep both. The AQA file status is REVIEW for 3,304 records. No operating status was inferred from that flag.

The importer compares complete ID sets and all attributes in native and geographic exports. Reprojected mapped points agree within 0.02 m with the service coordinates. The 28 paths in [layer 5](Vugg-Waikato-relations.csv) retain their full measured lengths, including bends. Each endpoint needs the corresponding Q_INDEX and the exact native location. Every published satellite is accounted for. Four starts still have no point carrying the required index anywhere in the export. The missing pairs are L3 → 241, L13 → 1549, L16 → 2038 and L22 → 2431. For the first two, the nearest published point is the parent itself (Macdonald Quarry and Osterns). For L16 the nearest is GERM 2601, Winstones Lower Quarry, 273.77 m away. For L22 it is GERM 2557, Vincent’s Quarry, 162.56 m away. To replay, minimize Euclidean NZTM distance from each line’s x1 and y1 to the east and north columns of the quarry table. These are search leads only.

GERM markers require a whole word quarry, quarries, pit or pits in the name and exclude tailings. Inspect the names before using them as evidence of a working. The register retains 1,467 context rows, 14 sharing one remote position, Ashburton River with a 336.923 m attribute discrepancy, and five title candidates with shoreline conflicts (OBJECTID 898, 1545, 2646, 2911 and 4414). The 13 AQA points outside Topo50 stay visible with warnings given explicit quarry classifications and potential marine extraction. The [shore test](Vugg-QMAP-shore.csv) covers all 7,146 markers. [898 pairs within 500 m](Vugg-QMAP-neighbours.csv) include at least one QMAP member. Proximity does not merge sites.

### Where two maps share a source

[90 grid matches](Vugg-Waikato-coordinates.csv) emerged from comparing both native axes of 1,116 mainland QMAP points with the 5,811 mapped quarry records. Round the two QMAP coordinates to whole metres in EPSG 2193. Compare both integers exactly. The Chatham point uses a different grid and is excluded. In this snapshot the result also equals the subset of 790 new QMAP-to-quarry pairs within 1 m of each other on the map. The published geodesic differences are 0.07–0.67 m. **All 90 QMAP records report 500 m positional accuracy and name GERM as their source.** These small differences say more about the shared coordinates than about the survey accuracy.

For 89 GERM candidates compare ordered codes after stripping spaces and empty semicolon fields. Of these 86 agree. All three exceptions merit a source check.

| QMAP | Quarry register | Difference to verify |
|---|---|---|
| [M552](https://syntaxswine.github.io/mineral-globe/#mine/NZQ-M552) | [Mc Laughlins Pit](https://syntaxswine.github.io/mineral-globe/#registers/waikato/quarries/6-1060) | QMAP has SandFel together. GERM separates Sand and Fel. Check the field delimiter. |
| [M652](https://syntaxswine.github.io/mineral-globe/#mine/NZQ-M652) | [Horokiwi Quarry](https://syntaxswine.github.io/mineral-globe/#registers/waikato/quarries/6-1084) | GERM also lists Sand. |
| [M1733](https://syntaxswine.github.io/mineral-globe/#mine/NZQ-M1733) | [Lunn Avenue Quarry](https://syntaxswine.github.io/mineral-globe/#registers/waikato/quarries/6-1199) | GERM also lists Dim. |

The last pair links different vocabularies. [QMAP M1684](https://syntaxswine.github.io/mineral-globe/#mine/NZQ-M1684) labels a working quarry with Lst and Agg. [Jeffery’s Quarry](https://syntaxswine.github.io/mineral-globe/#registers/waikato/quarries/2-2672) is historic in AQA and lists limestone. A dated quarry plan could distinguish a change of status from an adjacent working. No names, products or operating statuses are transferred.

This comparison sits beside the map. Reproduce it from the three published parent tables and their provenance hashes with `python check_waikato.py` from `source/occurrences`, using only the Python standard library. Add `--write` to regenerate the CSV. The live globe retains all 90 pairs separately.

### Mineral rights and production

New Zealand Petroleum & Minerals material is © Crown Copyright and reproduced with permission from [www.nzpam.govt.nz](https://www.nzpam.govt.nz/about/copyright/). The [spatial service](https://www.nzpam.govt.nz/maps-geoscience/minerals-webmaps) and [production statistics](https://www.nzpam.govt.nz/nz-industry/nz-minerals/minerals-statistics/industry-statistics) can change. Retrieval dates are in the source register. Verify current rights separately.

* [1,923 title observations](Vugg-Waikato-permits.csv) span 1,280 permit numbers. The [NZP&M layer](https://gis.nzpam.govt.nz/server/rest/services/Public/Permits_Minerals_Layers/FeatureServer/1) has 1,093 features and the [separate mirror](https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/Petroleum_and_minerals/FeatureServer/30) has 830. They share 643 numbers. The mirror credits NZP&M. Its effective date remains uncertain. Differences do not establish grants or closures. Only the four reviewed corporate operators are shown.
* Use the permit number to join the current feature attributes to 14 geometry batches in NZTM. Ring parity allows holes and disconnected parcels. The mirror has GeoJSON geometry. Compare only Mining Permit, Coal Mining Licence, Mining Licence and Special Purpose Mining Permit (749 and 638 features respectively). [762 point–title comparisons](Vugg-Waikato-inside.csv) cover 416 distinct inventory records. The test checks each primary point, with boundary hits distinguished. Output from the two versions stays separate.
* [Four new operation references](Vugg-Yearbook.csv) cover six USGS commodity entries. Macraes NZL0019 and Martha Underground NZL0022 match name, place and OceanaGold group. Macraes lies inside 52738. Martha lies inside 41808, named Favona. Neither fact locates a component pit or the separate Favona listing NZL0021. Imerys’ Mahimahi NZL0026 and Matauri Bay NZL0027 match USGS names, operator and product, with AQA clay points 281.02 m and 163.73 m away. The same firm’s permit 52591 is more than 15 km from all four clay points. Resolve land tenure independently. Nine Mile NZL0042 and the plural Ngakuru NZL0043 also remain unplaced.
* [229 annual observations](Vugg-Waikato-output.csv) include 139 coal rows from 2018–2025. Preserve 33 missing quantities and six printed zeros. A star means suspended in 2018 and private in later returns. Other footnotes cover stockpiles, closure and partial Crown reporting. Seven coal names have operation references where names and operators agree. For gold, retain Macraes and Waihi separately from 1993–2025, 32 rows each. Coverage combines open and underground from 2008 and 2006 respectively. Ironsand is national only, with 17 quantities and nine withheld years from 2017. This register is separate from the atlas’s annual-series filter.

## Kalgutinskoye • Altai, Russia

[History](Vugg-Waikato-history.csv) starts with the [2018 Altai archive proceedings, pp. 67–68](https://gosarhiv-ra.ru/wp-content/uploads/2020/07/Materialyi-II-arhivnyih-chteniy.pdf#page=67). They distinguish discovery in 1937, wolframite extraction during exploration in 1938 and the creation of Kalgutstroy in 1941. Industrial opening came later. Follow reference 18 to B. G. Sementsov (2004), issue 1, pp. 58–79, and Baklakov’s exploration and industrial reports in the territorial geological archive. This is a historical synthesis. The underlying surveys remain to be located.

Two earlier publication leads deserve a separate search. [Page 660 of the primary chemistry paper](https://www.sibran.ru/upload/iblock/6fd/6fdf84785672342f361c5cf21e68bd2a.pdf#page=14) cites M. S. Baklakov, Советская геология, 1945, no. 8, pp. 43–50. The indexed bibliography for [Webmineral entry 1639](https://webmineral.ru/deposits/item.php?id=1639) points to Baklakov and Rusanov in Вест. ЗСГУ, 1939, no. 1, pp. 1–17. The latter page refused direct retrieval (403). Neither original article was recovered. Check the names and plates in the actual issues before assigning any coordinates.

The [1988 West Kalguty cadastre record](https://reports.geologyscience.ru/kadastr_view_one.php?id=19682) gives ТГФ Г-1-283 and РГФ Г-1-4420 for the southwest flank of the first exploration area. It does not locate the adits. The [NE Asia register](Vugg-NE-Asia.csv) lists L743 Kalgutinskoye 1 (W–Mo) and L745 Kalgutinskoye 2 (Fe). Neither coordinate becomes a working. Kalguty adit 18 is unrelated to the search for pit 18 at Bukuka.

### What is in the quartz?

Borovikov and colleagues (2016), [original Russian edition](https://doi.org/10.15372/GiG20160401). [Page 652](https://www.sibran.ru/upload/iblock/6fd/6fdf84785672342f361c5cf21e68bd2a.pdf#page=6) connects sample IDs to the material. [Thermometry](Vugg-Waikato-thermal.csv) keeps seven printed rows from Table 1. [Table 2](Vugg-Waikato-chemistry.csv) gives 84 fields in four sample columns representing 20 inclusions. The table has 16 calculated chloride fields and 68 element fields, including seven upper limits and two undetermined fields. Its 56 ranges above means and 19 single values do not give individual measurements for every inclusion. Retain descending intervals, printed zero endpoints and detection limits. Element analyses used LA-ICP-MS in Irkutsk. The method on pp. 652–653 uses cryometric salinity for normalization. Calculated NaCl is distinct from total wt% NaCl equivalent.

| Quartz | Source locality | Stage | Inclusions in Table 2 | W, g/t | Mo, g/t |
|---|---|---|---:|---:|---:|
| К-149 | West Kalguta, surface, vein 201 | I | 3 | 240 | <9.2 |
| К-197 | Adit 18, vein 87 | I + II | 1 | 1160 | 320 |
| К-371 | Adit 15, vein 69–70 | II | 11 | 47 | 27 |
| К-299 | Adit 20 | II | 5 | 240 | 500 |

[Figure 3 and caption](https://www.sibran.ru/upload/iblock/6fd/6fdf84785672342f361c5cf21e68bd2a.pdf#page=5) show chalcopyrite, molybdenite and muscovite in fractures in wolframite from vein 87. This establishes an order relative to wolframite. The section lacks a sample ID. The shared vein does not identify it as К-197. [Nine growth relationships](Vugg-Waikato-growth.csv) separate five texture or crosscutting observations from four author interpretations. Stage numbers in the two papers are local to each account.

### When a summary changes the question

[The 2020 study](https://sciencejournals.ru/view-article/?a=GeoKhim2001002Borovikov&j=geokhim&n=1&v=65&y=2020) (DOI [10.31857/S0016752520010021](https://doi.org/10.31857/S0016752520010021)) reports vein classes in **Table 1** and credits Borovikov et al. (2016). Use the article caption, as a sign-in table precedes it in the HTML. P19 and P20 count HTML p elements from one, including author blocks. [Compare 63 fields](Vugg-Waikato-comparison.csv) by chemical pattern and vein class. Values in g/t and mass ppm are numerically equivalent. Of those fields 56 agree numerically and four limits correspond to symbols. The three remaining comparisons are К-149 Cu <36.6, К-149 Mo <9.2 and К-197 Sn <1.7 against zeros. Preserve both reports without replacing a limit by zero. Sample IDs are missing in the summary. There is no distinct column for К-371.

[Gas fractions, aqueous species and thermal fields](Vugg-Waikato-gas.csv) remain at vein scale. The 2020 table puts 530–420 °C in a homogenization row. P20 derives that interval from sulfur isotope fractionation. Keep this formation estimate out of comparisons with the 210–205 °C homogenization interval of К-299. Re–Os ages in P19 suggest separate pulses. The uncertainty following 213 ± is missing in the HTML. None of these data verifies a complete precursor broth.

### Replay and next checks

See [inventory ingestion](source/occurrences/waikato.py), [comparisons](source/occurrences/waikato_studies.py) and [checks](source/occurrences/check_waikato.py). Use the release build environment and restore the request bodies under `source/occurrences/waikato52` by filename with the recorded URL and UTC in adjacent `.url` and `.time` files. Compare SHA-256 before trusting a later download. The input services can change IDs, dates or geometry. Raw third-party publications and survey dumps are excluded. With the local source cache, run `python check_workings.py --sources` from `source/occurrences`. This compares every native point, rebuilds the two title screens, tests present-day title intersections independently ring by ring and re-reads both Russian tables by printed position using Poppler.

Next checks include the Waikato licence plan, West Coast RC10055 Appendix 10, the four unresolved satellite starts, the five GERM shoreline candidates and surveyed plans for Kalguty adits 15, 18, 19 and 20. None of those gaps is filled by nearest neighbour.
