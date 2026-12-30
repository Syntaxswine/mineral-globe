# A working, a concession and a specimen

Norway, Bukuka and the Kola Peninsula · 27 December 2026

[Follow-up on 30 December](Vugg-NGU.md#how-a-point-reaches-the-globe) compares DMF with 11,951 Norwegian survey points. [The crosswalk](Vugg-NGU-cross.csv) preserves permit containment and neighbour distances separately.

[Open the working register](https://syntaxswine.github.io/mineral-globe/#registers/fjord/workings) · [Compare the two Straumen workings](https://syntaxswine.github.io/mineral-globe/#registers/fjord/permits/K912) · [Read the Ringnes field report](https://syntaxswine.github.io/mineral-globe/#registers/fjord/archive/BV4688-2) · [Follow the Bukuka specimen](https://syntaxswine.github.io/mineral-globe/#registers/fjord/archive/FM) · [Inspect individual gas readings](https://syntaxswine.github.io/mineral-globe/#registers/fjord/gas/R6)

## How much of Norway is here?

The [Norwegian Directorate of Mining](https://www.dirmin.no/) publishes a working register, a concession service and an archive index. All three use geographic points or outlines. Each answers a different question. Data and derivatives © DMF under [NLOD and DMF terms](https://dirmin.no/dmfdata). The directorate cautions that its map can omit workings. The checks below measure coverage of these services on the retrieval date. Pre-register workings, unreported extraction, small pits and historic underground openings remain open research.

| Status in the [working table](Vugg-Fjord-workings.csv) | Working IDs | Map |
| --- | ---: | --- |
| 01 Drift | 1,387 | Registered in operation |
| 04 Ingen aktivitet | 14 | No activity |
| 07 Nedlagt/avviklet | 798 | Closed or discontinued |
| 06 Ikke påbegynt | 100 | Withheld |
| 08 Ikke aktuelt | 2 | Withheld |

The 2,199 added points bring Norway to 2,276 source-labelled records across six inventories. Other sources can describe the same land. The 2,301 DMF IDs include 206 with no listed product, of which 176 enter the globe. A product is a registry category. It cannot establish a production quantity, mineral species or year of operation.

1. Join [national service features](https://dirmin.no/kart/server/wfs3/collections/Uttak/items.json?limit=5000) to the visible table and map popup by **Uttaksnummer**. Ignore the Drupal entity ID and the spatial service feature ID for identity. Preserve both returned coordinates. The public page supplies the more precise point, with each ordinate within 0.000000501° of the service value. Decimal places indicate storage precision.
2. Reconcile all 15 counties across 31 pages. The four product searches returned 2,193 rows across 25 pages for exactly 2,095 IDs. A working can recur across groups or within one group. Glamsland 118 has two entries in the industrial mineral search. Engebø 5136 spans two groups. Neither is a second working. Twenty detail pages give additional checks. For a cell such as `u18:1`, use row one of the table body at `u18.html` in the [page ledger](Vugg-Fjord-pages.csv). Operator fields retain selected organization forms only. Missing operators may reflect that filter.
3. Test the point against its reported municipality in [Kartverket’s 357 polygons](https://nedlasting.geonorge.no/geonorge/Basisdata/Kommuner/FGDB/Basisdata_0000_Norge_25833_Kommuner_FGDB.zip) © Kartverket, layer `kommune`. Use ETRS89 / UTM zone 33N, EPSG 25833, for this check and the grid distances. All 2,301 pass strict containment. Of the 2,199 mapped, Natural Earth places 2,020 inside Norway, misses 177 and puts [Butjern](https://syntaxswine.github.io/mineral-globe/#mine/DMF-3350) and [Bjørkedalen](https://syntaxswine.github.io/mineral-globe/#mine/DMF-5100) in Sweden. Both original points lie over a kilometre inside the Norwegian municipal polygons. Retain both classifications in the [world review](Vugg-point-review.csv).
4. Compare [all 17 Norwegian Yearbook IDs](Vugg-Fjord-links.csv) on operation, place, company and product. Eleven new placements cover 13 commodity entries. One prior iron operation remains linked. Five leads stay open, including a plant and two plural mine groups. The Yearbook can give a finer product than DMF. The link at Tellenes does not independently verify the nickel entry.

## What a boundary can establish

The [concession table](Vugg-Fjord-permits.csv) retains full selected WKT in longitude, latitude. The figure uses local metre offsets, simplified by 0.4 m for display, with holes retained. A gold point marks the working. Edge distances use the unsimplified geometry. A concession may include multiple parts or land that has never been excavated. It can also omit other parts of the operation.

The [national service](https://dirmin.no/kart/server/wfs3/collections/Konsesjon/items.json?limit=5000) returns 1,058 polygons. The 17 county pages give 1,059 rows before deduplication. Bondkall occurs in both Oslo and Akershus. Eidsnes 3680 has a point on the page and no national polygon. Ten six-decimal national polygons fail topology checks. For ordinary matches the valid county shape is retained at source precision after a Hausdorff comparison within 0.0000008°. The paired key is working ID and permit number. Two pairs of permits repeat identical outlines within a working, at 615 and 722.

**Straumen is the exception.** Permit KB-361/14 occurs under both 661 and 5050. The county page shows 5050 with the geometry of 661. Its common link cannot distinguish them. Keep the national service polygons by their own IDs [260](https://syntaxswine.github.io/mineral-globe/#registers/fjord/permits/K260) and [912](https://syntaxswine.github.io/mineral-globe/#registers/fjord/permits/K912). Each contains its own point. No shared-pit conclusion follows.

The union has 1,059 working–permit links across 1,020 working IDs including withheld registrations. There are 934 interior links, 124 exterior links and one without an outline. These cover 917 distinct IDs with at least one interior, 102 with exterior links only and the single point-only ID. Check the historical permit schedule and boundary amendments before treating any offset as an error.

## A mine named in a report 55 km away

[The archive index](Vugg-Fjord-catalogue.csv) preserves all 16,850 report and map entries in four pages. There are 15,286 single points, 1,277 multipoints and 287 missing geometries. These are document references. None generates a mine marker. Use `file` plus `feature` to recover the record in the [source register](Vugg-Fjord-sources.csv). Only the selected documents in the [archive review](Vugg-Fjord-archive.csv) have been read here.

* [BV4688](https://www.dirmin.no/files/bibliotek/BV4688.pdf#page=2) names Ringnes in Flesberg and claim 18/1988. Its catalogue point lies 55,049 m from [working 356](https://syntaxswine.github.io/mineral-globe/#mine/DMF-356) on the WGS84 ellipsoid. Page 5 spells the name Rignes. The 1995 report describes pumping from adit level to about 40 m below it. In 1996 the team pumped down to 55 m and reported an unmapped stope. No present flooding or dewatering status follows.
* [Profile 181](https://www.dirmin.no/files/bibliotek/BVK4711.pdf) labels Ringnesgangen and Klaus stoll. [Profile 179](https://www.dirmin.no/files/bibliotek/BVK4709.pdf) shows Norske Løve levels and three numbered openings. [Sheet 11.2](https://www.dirmin.no/files/bibliotek/BVK14465.pdf) documents separate bands. These are historical sections or plans. Their index positions remain separate from mine entrances.
* [Fourteen relative orders](Vugg-Fjord-growth.csv) distinguish the tentative Ringnes interpretation from Neumann’s [1944 Kongsberg study](https://static.ngu.no/FileArchive/NGUPublikasjoner/NGUnr_162_Neumann.pdf#page=57). The older argentite is replaced by native silver and younger argentite replaces silver. Retaining generations prevents an apparent cycle. Keep Neumann’s terminology. Only the explicitly located observation on p. 71 is attributed here to Kongens grube, 520 m level.

## Bukuka and the question of pit 18

The [museum card](https://fmm.ru/index.php?title=FMM_1_45305&oldid=123199) and [display case](https://fmm.ru/Exp15-2) identify one specimen. The [locality caption](https://geo.web.ru/druza/l-Bukuka.htm) associates 45305 with G. Morozov and 1947. A [year index](https://geo.web.ru/druza/g1947.htm) repeats the caption. The museum confirms the wolframite–molybdenite association on hornfels. It supplies neither a growth order nor a pit number.

In the [existing sample trace](Vugg-Bukuka-trace.csv), Ontoev’s 3/56 is the pit 18 stockwork reference. The 2019 account describes Buk-4 from a quartz vein without a working number. Neither the crystal on display nor the [placer survey lead 16329](https://nedradv.ru/nedradv/ru/find_aucc?obj=5f00c4b977d475cc3bd2955194dcc8cf) closes that gap. In the reserve history the number 18 is a duration in years. The decisive evidence remains a numbered mine plan tied to a field notebook or sample label. [Earlier catalogue leads](Vugg-Bukuka-catalogue.csv) include the 1955 reserve calculation and GKZ protocol 1344.

## Three different views of quartz inclusions

[Kaulina et al. (2017)](https://www.sibran.ru/upload/iblock/16a/16a1258ef5f45305fb195df2bd25a3bf.pdf), DOI [10.15372/GiG20170906](https://doi.org/10.15372/GiG20170906), studied Skalnoe, Polyarnoe and Dikoe in the Litsa district of the Kola Peninsula. The printed Russian table identifiers are retained, including visually similar Cyrillic and Latin letters.

| Evidence | What was recovered | Limits |
| --- | --- | --- |
| [Table 1](Vugg-Fjord-thermal.csv), p. 1336 | 22 quartz generation rows with total homogenization temperature or wt% NaCl equivalent | These are ranges or single reported values. Blank, dash and ditto cells remain unresolved. |
| [Table 2](Vugg-Fjord-bulk.csv), p. 1340 | 11 quartz separates and 11 whole-rock extractions, five gases in mg/kg, C/O/H mol% and two published ratios | Gas chromatography after heating. The 600 °C and starred 800 °C runs measure release from solid samples. |
| [Table 3](Vugg-Fjord-gas.csv), p. 1341 | 20 individual Raman rows, CO₂, CH₄ and N₂ in mol% | 54 numeric cells, three traces and three nondetections. Four rows contain three printed zeros. The sample label in rows 2 and 4 repeats. |

For Dikoe КТ-14/12 the primary and pseudosecondary grouping gives 3.7 wt% NaCl equivalent and the secondary population 17.8–19.5. The individual gas table does not assign these stages. Do not join on sample prefix. The 99.6 mol% CO₂ and 0.4 mol% CH₄ in R6 are gas measurements. They cannot supply a dissolved carbon concentration or an initial simulator recipe.

Keep the inconsistencies. R3 totals 100.4 mol%. B7 lists 540 mg/kg water while the narrative gives 550. The starred B17 reports C, O and H adding to 120.00 mol%. No rescaling, subtraction, substitution or pooling was applied. These tables are separate evidence registers. They add no inferred recipes to Vugg.

## Reproduction

[Import](source/occurrences/fjord.py) · [Evidence and joins](source/occurrences/fjord_studies.py) · [Verification](source/occurrences/check_fjord.py) · [Source URLs, timestamps and SHA-256](Vugg-Fjord-sources.csv)

The raw snapshots live in the local `source/occurrences/ural54` directory, alongside `.url` and `.time` sidecars. The two prior Bukuka PDFs are referenced through the original trace. The 119 source rows include pages, archive scans, data responses and the same two earlier PDFs. Live services change. Check the file hash before treating a new download as the same edition. PDF text hashes use page text extracted by PDFium with whitespace collapsed. Image-only plans have a file hash and sheet locator. From the survey directory, `python check_workings.py --sources` additionally rebuilds the comparison and checks gas cells in a second PDF extraction using Poppler.
