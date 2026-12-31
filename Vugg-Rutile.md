# Where a later vein can be seen

[Compare the 54 areas](https://syntaxswine.github.io/mineral-globe/#registers/rutile/windows/L06) · [Gold Hill](https://syntaxswine.github.io/mineral-globe/#registers/rutile/windows/L17) · [Otjikoto quartz](https://syntaxswine.github.io/mineral-globe/#registers/rutile/inclusions/OTC239a-11) · [Namibian mining areas](https://syntaxswine.github.io/mineral-globe/#registers/rutile/sites/NMA-45) · [Ugandan leases](https://syntaxswine.github.io/mineral-globe/#registers/rutile/uganda/UG-107) · [Bukuka](https://syntaxswine.github.io/mineral-globe/#registers/rutile/history/Bukuka)

At Interocean in Colorado, narrow ankerite seams cut horn quartz. That settles the order of those two phases locally. Were the seams also later than the ore? The geologists qualify that inference. Did the event account for the report of coloradoite at nearby American? The evidence stops well short of that step.

## How much of a pattern survives without reusing a locality?

We kept the two earlier analyses separate. [Mineral Layers](Vugg-Overprint.md) finds a spatial pattern in reports. [The quarry comparison](Vugg-Karoo.md) asks what changes between nearby lists. Here the unit of comparison is a pair of eligible MED catalogue records in one of the same 54 windows. One list includes the focus mineral, the other omits it. No omission proves absence.

| Separation | All pairs | Contrasts | Areas with at least one contrast | Areas with two or more disjoint pairs |
| --- | ---: | ---: | ---: | ---: |
| Through 100 m | 336 | 41 | 10 | 5 |
| Through 174.5 m | 566 | 89 | 18 | 7 |

Seven areas clear the last hurdle at 174.5 m. Counts refer to pairs, with no coordinate used twice within an area. The rightmost column is a separate test, allowing a complete catalogue list to appear only once.

| Area | Focus | All contrasts | Disjoint at 100 m | Disjoint at 174.5 m | Disjoint lists at 174.5 m |
| --- | --- | ---: | ---: | ---: | ---: |
| L01 · Iveland, Norway | Zircon | 29 | 6 | 16 | 14 |
| L06 · Iveland, Norway | Monazite-(Ce) | 15 | 5 | 10 | 10 |
| L21 · Franklin, New Jersey | Fluorapatite | 6 | 2 | 3 | 3 |
| L31 · Franklin, New Jersey | Edenite | 3 | 1 | 2 | 2 |
| L34 · Iveland, Norway | Spessartine | 14 | 3 | 7 | 7 |
| L42 · Lemhi Pass region, Idaho | Microcline | 4 | 2 | 3 | 3 |
| L45 · Binghi, Australia | Muscovite | 3 | 0 | 2 | 2 |

[Every area and its proof](Vugg-Rutile-windows.csv) · [89 contrasts](Vugg-Rutile-pairs.csv) · [566 original pairs](Vugg-Karoo-pairs.csv) · [source IDs and exact list families](Vugg-Overprint-records.csv)

To verify an upper bound, take the `cover` coordinates in a row. Every qualifying pair has at least one end in that set. Any collection of pairs with no repeated position therefore has at most that many pairs. The `proof` IDs attain the bound. Recompute with `short_cover` and `short_proof` for 100 m, or use `family_cover` and `family_proof` for exact original lists, including spelling and order. Alternatives exist. The maximum counts sum to 54 and 52 respectively, across overlapping windows. These totals are neither unique mines nor independent geological observations. The 89 contrasts reuse 70 different unordered record pairs.

**Norwegian cross-check.** Take all 2,616 industrial mineral registration, deposit and prospect points from the [NGU register](Vugg-NGU-records.csv), including entries withheld for lack of activity evidence. Use the same WGS84 distance comparison rounded to 0.1 m. The 174.5 m limit comes from the earlier Knipan comparison. It has no special meaning for survey accuracy or the reach of a fluid. Across 63 Norwegian contrasts, 21 lack a candidate on at least one side. In 16 the only candidate is shared. The remaining 26 allow both a common reference and a choice of two distinct ones. None compel two separate identifications. [All 59 MED–NGU distances](Vugg-Rutile-anchors.csv) retain blank globe IDs where applicable. In the pairs file, `assignments` runs from listed to unlisted.

Only three pairs have identical remaining names after removing the focus. At [Æretveit](https://syntaxswine.github.io/mineral-globe/#registers/rutile/pairs/L06-189636-189637) the only candidate is NGU 8109, respectively 144.2 and 86.6 m away. Its activity field is blank. The same point lies **43.6 m** from MED 189635, a third record. At Ljosland neither side has a nearby point in these layers. L01-189696-223811 allows shared and separate assignments. Keep the [numbered 1935 descriptions](Vugg-Karoo-field.csv) in view. A matched list, a mine identity and a dated overprint are different questions.

## Gold Hill · five contrasts, one dependency

[All five](https://syntaxswine.github.io/mineral-globe/#registers/rutile/windows/L17) share MED 109831, American. Richard occupies one neighbouring position. Grand View, Interocean, Leoch and Tennessee occupy **one other common position**. Remove American and all five comparisons vanish. [MRDS](Vugg-Rutile-hill.csv) has four records carrying American, Tennessee, White Crow or Golden Harp in a name or alias within 500 m of any of these coordinates. Search Boulder County, Colorado in the saved full export, including occurrences. Distances are metres to the MED ID in the column header. The Leoch and Tennessee occurrence rows remain off the producer map. The American producer point sits 50.4 m from MED American. Proximity cannot resolve its aliases.

* [Lovering & Goddard, USGS Professional Paper 223, Plate 23](https://pubs.usgs.gov/pp/0223/report.pdf#page=250) is embedded in the report. Near Sunshine, read the numbers 62–66, 69 and 70 against the key. American, Interocean, Oceola, White Crow, Grand View, Golden Harp and Richard are distinct labels. The black marks follow productive portions of veins. The map is a sketch, unsuitable for moving shaft coordinates.
* [Printed p. 246, right column](https://pubs.usgs.gov/pp/0223/report.pdf#page=258) links Interocean, Oceola and White Crow claims to one vein and distinguishes two shafts. The left column's mercury observation and tentative coloradoite inference belong to the **Poorman group**, introduced on [p. 244](https://pubs.usgs.gov/pp/0223/report.pdf#page=256). A flattened text search could wrongly assign them to Interocean.
* [Printed p. 247, left column](https://pubs.usgs.gov/pp/0223/report.pdf#page=259) distinguishes the proposed surface junction from the underground observation. It puts petzite, hessite and gold with marcasite in the Brandt specimen. Farther down come the seams and the galena and sphalerite cavities. [The evidence table](Vugg-Rutile-history.csv) records which statements imply order.

**Next discriminating observation.** Register a surface and underground section of the American junction. Find the contact between a carbonate seam and an identified telluride grain. Check the specimen label and analyse the contact on both sides. A crosscutting seam can establish order even when adjacent mine lists cannot.

## Otjikoto · one missing transition and one contested label

Lisias Negonga's [2018 University of Cape Town dissertation](https://open.uct.ac.za/items/de5abf67-69cd-462b-8da9-ceb3ebfdf30c/full) contains a useful control for interpreting overprints. This is a separate deposit in Namibia. Its results cannot constrain the fluid in Colorado.

[Rendered tables](https://open.uct.ac.za/server/api/core/bitstreams/811c726c-1d67-4ce6-bbaf-54bc67cb21a1/content#page=72) · [Inclusions](Vugg-Rutile-inclusions.csv) · [Equation checks](Vugg-Rutile-salinity.csv) · [Growth intervals](Vugg-Rutile-growth.csv)

* **Count by sample.** PDF 71, printed p. 70, reports 82 analysed at OTC239 and 23 at OTU322. Tables 6–8 on PDF 72–75 contain 15 aqueous, 21 aqueous–carbonic and 51 carbonic rows. Count a phase transition once per chip and FI if any ice, CO₂, clathrate, total homogenisation or halite temperature is printed. This gives **66 of 67** tabulated OTC rows and **20 of 20** OTU rows. Both match the text. Eighteen of 105 analyses have no individual row here. Retain all blanks. Row numbers count down each PDF page, restarting on the continuation. Every row has a hash of the 13 extracted cells before classification. A second extraction using Poppler column offsets reproduces all 1,131 cells, including blanks. It also checks the code and both dates beside each of the 233 printed Ugandan row numbers.
* **Timing.** The OTC239a FI 11 row has no transition. Table 7 labels it primary. The caption to Fig. 5-7F on PDF 69 calls it secondary. Exclude it from any timing interpretation. Compare OTU322b FI 5 with Fig. 5-8E on PDF 70, where both say secondary. In 16 Table 7 cells a text extractor returns an extra word invisible on the rendered page. The `clipped` column preserves that text separately. Rows 10, 12, 13 and 14 have no visible timing. We leave them unassigned.
* **Primary and secondary aqueous inclusions.** Four primary salinities span 0.9–32.4 wt% NaCl equivalent, ten secondary values span 5.0–44.5. Saline trails coexist with less saline trails. The five highest secondary values are the five secondary LVS entries. This does not define a universal increase through time. A comparison of matched quartz zones and fluid inclusion assemblages within each wafer would discriminate better.
* **Analytical meaning.** PDF 32 describes the THMSG600 heating and freezing stage. Table 6 reports calculated NaCl equivalents. Table 7 supplies no salinity. The CO₂ and CH₄ mole fractions for 46 carbonic rows are diagram estimates using phase changes, not direct gas assays. PDF 74 gives the model. Densities are calculated. Keep the printed LV for OTC239d FI 32 and the −59.1 °C CO₂ homogenisation of OTC239f FI 50 despite the narrower narrative range. The three cases where halite disappears above nominal total Th are OTC239b FI 4, OTC239e FI 11 and OTC239d FI 29. Verify the original heating paths before using those temperatures.
* **Paragenesis.** [Table 1 on PDF 48](https://open.uct.ac.za/server/api/core/bitstreams/811c726c-1d67-4ce6-bbaf-54bc67cb21a1/content#page=48) has two separate quartz bars. The chart preserves all 13 vector strokes for 12 minerals, in page points from the left. Overlapping horizontal extents express graphical overlap only. PDF 68 places the two samples in mineralised quartz veins. Neither the chip labels nor the chart connect a specific inclusion to a particular quartz bar. Appendix A also describes OTU322 as an albite biotite schist sample. No collar coordinates are assigned from those rows.

### Can the printed equations reproduce the published salinities?

Use the equations on PDF 33. For (3.1) set θ to the positive ice depression in °C. Carry the signed alternative in the audit. The eight ice rows reproduce to the printed tenth. For (3.2) use halite dissolution temperature in °C divided by 100, with all eight coefficients as printed. Check ±0.05 °C around a tenth-degree ice reading or ±0.5 °C around an integer halite reading and half a tenth around the displayed salinity. This is a display rounding test only. All calculations retain the original cells.

| Halite row | Reported wt% eq. | Recomputed | Decision |
| --- | ---: | ---: | --- |
| OTU322b FI 2 | 32.4 | 32.4378 | Same tenth |
| OTC239b FI 4 | 41.9 | 41.4912 | Check log |
| OTU322b FI 4 | blank | 33.1979 | Calculation only |
| OTC239a FI 10 | 44.5 | 44.7214 | Check log |
| OTC239e FI 10 | 42.1 | 42.0342 | Rounding possible |
| OTC239e FI 11 | 31.4 | 30.7866 | Check log |
| OTC239d FI 29 | 30.0 | 29.7380 | Check log |

The text on PDF 71 reports seven halite temperatures yet gives n = 8 for the corresponding salinities. The table shows seven and six respectively. The four residuals warrant checking the original worksheet and coefficients. No correction, ionic recipe, or Vugg change follows. The companion register remains separate from the broader analytical inventory.

## Which dots belong on the globe?

[Atlas areas](Vugg-Rutile-sites.csv) · [cross-edition geometry](Vugg-Rutile-zones.csv) · [claims](Vugg-Rutile-claims.csv) · [earlier USGS points](Vugg-Rutile-africa.csv) · [yearbook decisions](Vugg-Rutile-links.csv) · [country ledger](Vugg-country-coverage.csv)

The [Atlas of Namibia](https://atlasofnamibia.online/chapter-8/mining) map was compiled in 2020. Its large mining areas and small claim dots mean different things. The [map archive](https://the-eis.com/elibrary/sites/default/files/downloads/literature/Atlas_ch_08_14.zip) credits the Ministry of Mines and Energy and Lauren Davidson of the Namibian Chamber of Mines. Its 67 mining licence polygons all have an active title group. The separate activity field records 58 y, eight under care and maintenance and one blank.

We retain 47 area references, including all eight care and maintenance entries. A point on the interior remains inside after rounding to eight decimals. It locates the area only. Nineteen failed the single-country land test, including offshore titles. ML-142 has a blank activity field. Neither group contributes new pins. Do not read spatial matches to remotely mapped mining footprints as confirmation of the precise working. The 406 small claim points supply no markers here. Their audit omits owner and coordinate fields.

Compare the same title type and name against the [April 2026 Chamber archive](https://chamberofmines.org.na/shape-files/). Preserve zero-based file IDs, hashes and derived overlap checks. Transform the older WGS84 outlines to EPSG:32733. Divide the intersection area by union area, combining all matching parts before the overall comparison. Test older USGS positions against the original polygons and the later ones separately. Use unsimplified outlines for all calculations. The small diagrams use independent scales, preserve aspect, and simplify by 0.18 display unit. Geodesic hectares on WGS84 differ from the stated hectares by over 5% at ML-108 and ML-140. Seek the cadastral survey.

* **Same code, changing evidence.** ML-10 is expired in the later file. ML-111 appears as an application, with grant and expiry unset. A shared name does not guarantee a continuing grant. There are 65 other codes listed active. For claims 197 matches are active, 208 inactive and MC-70728 is absent.
* **Elizabeth Bay.** ML-45 now has two parts with the same title attributes. The combined overlap is 44.6295%. Both AFR-NAM003 and AFR-NAM004 fall in the larger later part as well as in the older area. One offshore, one onshore. Leave NAM0012 open. At ML-43 the area and sorting plant also remain distinct. Area 1 and area 43 need concession evidence.
* **Usakos.** Despite 98.9172% overlap, AFR-NAM037 falls 110.5 m outside the later ML-178 outline. Preserve the published position and both epochs.
* **Four operation links.** Compare [2018 Table 2](https://pubs.usgs.gov/myb/vol3/2017-18/myb3-2017-18-namibia.pdf#page=5) with [2024 Table 2](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-namibia.pdf#page=6) through PDF 8. Atlantic 1, Otjikoto, Okanjande and Rosh Pinah link to the named [USGS African inventory](https://doi.org/10.5066/P97EQWXP) operations. Their older points fall in the matching title outlines. Use the original approximate offshore point for Atlantic 1. Check the [environmental plan, PDF 9](https://the-eis.com/elibrary/sites/default/files/downloads/literature/6562_EMP_ML169_B2Gold%20Namibia_Antelope%20Underground%20Project_Otjozondjupa%20Region.pdf#page=9) for shared ML-169 and the [technical report, PDF 17](https://www.northerngraphite.com/wp-content/uploads/2024/04/MSA_NI43_101_Technical_Report_Final_Draft_Clean.pdf#page=17) for the Okanjande corporate chain. Wolfshag remains distinct from Otjikoto. Rosh Pinah contributes three entries for a single operation.

**Attribution.** Atlas of Namibia Team, 2022, *Atlas of Namibia: its land, water and life*, Namibia Nature Foundation, Windhoek, map 8.14. [Terms](https://atlasofnamibia.online/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptations include extraction, interior points, status labels, area calculations and simplified diagrams. The later comparison supplies derived checks. Other sources retain their respective terms. No endorsement is implied.

## Uganda · the missing licence in the annex

[All 233 licence rows](Vugg-Rutile-uganda.csv) · [Named comparisons](Vugg-Rutile-links.csv) · [Revised gaps](Vugg-Yearbook-gaps.csv)

Extract the district and commodity cells on PDF 220–234 of the [Uganda EITI FY 2022–23 report](https://www.ugeiti.org/wp-content/uploads/2025/09/UGEITI-Report-2022-23.pdf#page=220) by printed row edges. The top of PDF 232 continues row 196 from PDF 231. Preserve a separate hash for that fragment. There are 156 EL, 30 LL, 26 ML, 16 MML, four RL and one LML. Publish the party field only for ML. No district proxy points or assertion that all rights were worked. The [2024 USGS table](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-uganda.pdf#page=5) and earlier African inventory supply the operation names. The licence audit checks their context.

* **UGA0040 → AFR-UGA010.** [PDF 109](https://www.ugeiti.org/wp-content/uploads/2025/09/UGEITI-Report-2022-23.pdf#page=109) gives Namekara, ML4651, vermiculite and Manafwa. [PDF 353](https://www.ugeiti.org/wp-content/uploads/2025/09/UGEITI-Report-2022-23.pdf#page=353) includes the district and Bugobelo payment row. The lease is absent from Annex 10. The vermiculite entry at row 67 is **EL00027**, a different right. The [earlier register, PDF 216](https://archive.finance.go.ug/sites/default/files/Publications/UGEITI-Report-FY-2020-2021.pdf#page=216) gives 17.2498 km². Compare the [lease diagrams](Vugg-Karoo.md) before trying to resolve the two separate pits. No new coordinate or facility type.
* **UGA0039 → AFR-UGA011.** The two USGS editions agree on Nyamurilo, tungsten, KI3R and Rubanda. The 2024 footnote marks inactivity. ML4478 lists KI3R Minerals Limited, without “International”. Its 176.7826 ha row in the [2019–20 register, PDF 197](https://www.ugeiti.org/wp-content/uploads/2023/03/UGEITI-Report-FY-2019-2020.pdf#page=197) uses Kabale. Annex 10 row 107 uses Rubanda. Payments mention Muko subcounty. The [corporate table, PDF 248](https://www.ugeiti.org/wp-content/uploads/2025/09/UGEITI-Report-2022-23.pdf#page=248) pairs KI3R with Kitgum. Treat the lease identity as a lead separate from the operation link.
* **UGA0015 open.** Annex 10 row 1 gives ML4647, 3T Mining, coltan and Wakiso. The earlier EITI area is 6.5512 ha. A [seller's description](https://minelistings.com/mines-for-sale/wampeo-tantalite-mine/) uses Wampeo in the title and Wampewo Hills in the summary, identifies ML4647 and refers to 16 acres on sheet 70/1. The corporate table gives Busia. Obtain the original cadastral feature ID and sheet before equating Wampewo and Wampero. The [meeting pack](https://www.ugeiti.org/wp-content/uploads/2025/09/37th-MSG-Meeting-22nd-May-2025.pdf#page=80) repeats the register rows on PDF 80 and 82. Repetition is not independent evidence.

## Bukuka · a citation to chase

The [1981 paper, PDF 5, reference 4](https://fmm.ru/images/a/ab/NDM_1981_29_Sveshnikova.pdf#page=5) names D. O. Ontoev, P. N. Nissenbaum and N. I. Organova for the 1960 Bukuka galena study. The [2018 bibliography, PDF 165](https://diamond.ysn.ru/wp-content/uploads/2021/05/%D0%93%D0%B0%D0%BC%D1%8F%D0%BD%D0%B8%D0%BD-2018.pdf#page=165) credits Ontoev alone. Both lead to *Геохимия*, 1960, № 5. Search by the words **галенитах Букукинского месторождения**. We have not recovered the original from these references. Neither supplies a pit label for the [Buk-4 quartz inclusions](Vugg-Kukulbey.csv). [Ontoev 1964, Fig. 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) places bismuthinite 3/56 at the pit 18 stockwork. See the [specimen register](Vugg-Bukuka-trace.csv). Its host, analytical method and accession remain separate from Buk-4.

## Verification

[24 file fingerprints and URLs](Vugg-Rutile-sources.csv) · [51 page fingerprints](Vugg-Rutile-pages.csv) · [Extraction and checks](source/occurrences/rutile.py) · [View tests](source/occurrences/check_rutile.cjs)

From `source/occurrences` run `python rutile.py` and `node check_rutile.cjs` against the committed registers. For original-source verification, restore the pinned files at the paths listed, including the older Uganda PDF and the same MRDS archive specified in `mines.py`. Install the project GIS dependencies, pdfplumber and Poppler. Run `python rutile.py --sources`. PDF checks use Poppler layout text, individual inclusion cells use pdfplumber, and original files have SHA-256 digests. PDF page numbers count from 1. Shapefile FIDs start at 0. Atlas outlines are for inspection only.

For regeneration after a reviewed input change, rebuild the mine and water registers and refresh the yearbook gap list first. Then run `python rutile.py --write` before the public release. The public build verifies the compressed register against its JSON companion. [Return to the atlas](https://syntaxswine.github.io/mineral-globe/).
