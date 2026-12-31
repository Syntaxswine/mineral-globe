# When a crystal remembers more than a list

[Try Binghi](https://syntaxswine.github.io/mineral-globe/#registers/lode/areas/L45) · [Compare the Norwegian quarries](https://syntaxswine.github.io/mineral-globe/#registers/lode/quarries/2483) · [Check a trapped fluid](https://syntaxswine.github.io/mineral-globe/#registers/lode/analyses/211) · [Inspect the Ontario permits](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/MTO-59)

## What would count as an overprint?

The critical observation at Eastern Flagstone in New South Wales is a surface. Smoky quartz grew first and beryl grew on it. Both partially dissolved. Clear quartz then grew across the corroded remnants. In the clear quartz, muscovite, tourmaline and potassic feldspar occur at two successive growth surfaces. Ilmenite and zircon are among the minerals recorded on the second. See [Audétat (1999), ETH thesis 13168](https://doi.org/10.3929/ethz-a-002095022), printed pp. 46–49, figures 25–28 and [the separate observations](Vugg-Lode-growth.csv).

An inventory can report quartz once even when two generations are present. It can also report muscovite once where the author sees it twice. Intergrowths with beryl suggest the ore stage in other specimens. The author did not find the proposed bismuth at this locality. Neither that inference nor the fluid history supplies an exact age for any of the 54 map patterns.

### The same test on all 54 areas

Take five names from the described crystal, in the order **quartz, beryl, muscovite, ilmenite and zircon**. The last two share a zone. This is a test of information loss using an example, not a diagnostic fingerprint. Leave out additional names rather than equating a mineral group to a species. Check exact terms in the original MED field `MED_minerals_at_loc`, independently of the reduced lists used for mapping.

| Names required together | Windows with a qualifying list | Distinct MED records |
| --- | ---: | ---: |
| Quartz and beryl | 19 | 118 |
| Add muscovite | 15 | 104 |
| Add ilmenite | 6 | 11 |
| Add zircon | 4 | 9 |

The [area counts](Vugg-Lode-areas.csv) use 2,576 eligible MED window memberships. Of the other 275 memberships, 23 are held MED records and 252 are from different source systems. The [1,752 distinct MED source rows](Vugg-Lode-flags.csv) include the held rows to make the exclusions reproducible. See [the original IDs and status of every membership](Vugg-Overprint-records.csv), [104 lists](Vugg-Lode-members.csv), and [249 links back to windows](Vugg-Lode-links.csv).

* **Four windows** have all five names on at least one list. L01, L06 and L34 reuse the same eight Iveland records. L16 contributes a single 79-name prospect list in Austria. These yield 25 window memberships but only nine records. Even one record can combine different exposures and collecting campaigns.
* **Five more windows** need at least two lists (L04, L27, L28, L36 and L52). Two need at least three (L41 and L45). For each area the program keeps the shortest set of lists for each subset of the five names, breaking ties by source ID as text. [One reproducible example per area](Vugg-Lode-covers.csv) shows how a synthetic association can arise. It implies no physical connection. The other 43 windows never supply the five together, even after pooling.
* **Binghi, L45.** None of the 100 eligible MED lists reports even quartz together with beryl. Yet examples from Weirs (105485), One Mile Flat (105491) and Lower Round Swamp Creek Alluvials (105499) supply all five collectively. The zircon comes from a record labelled alluvial. It cannot establish a zircon-bearing growth surface in the vein. See also [the 1966 district report](Vugg-Sud.md) on alluvial tin near Round Swamp Creek and the [shared-position experiment](Vugg-Pine.md).
* **Check for circularity.** Searching for zircon and then requiring it in the test automatically favours positive records. Remove the search mineral and test the remaining four names, or all five if the target was never one of them. At Iveland L01, eight lists include zircon and one leaves it unlisted. L06 splits 4 and 4 for monazite-(Ce), L34 splits 3 and 5 for spessartine. In L16 the one record leaves zoisite unlisted. In L52 a single list qualifies when ilmenite is removed and does not mention it. These small descriptive counts are sensitive to list length and selection.

### A check against an older field survey

[Harald Bjørlykke, 1935, p. 239](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=29) describes three cuts at Tuftane (no. 90) and a dyke at Dauren (no. 91). His Table 18 [row key](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=92) and [columns 90 and 91](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=93) both mark rows 1, 2, 3, 5 and 6, with garnet (8) marked at Tuftane only. Both columns lack marks for beryl (11), zircon (17) and ilmenite (30). Read an unmarked cell as a limit of that inventory.

The [MED rows](Vugg-Lode-quarries.csv) have 18 and nine names respectively. Eight names are shared. Zircon occurs in the Tuftane list, while allanite-(Ce) occurs in the Dauren list. It would be a mistake to describe the full lists as differing by zircon alone. Neither a difference between editions nor a difference between cuts demonstrates replacement. Check specimens with original labels from comparable parts of each dyke. Look for resorption, inclusions and overgrowth surfaces in section. A count of additional species cannot substitute for these observations.

On [the folding map](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=102) Dauren is northwest of Tuftane, consistent with the MED points. At a 3,890 pixel long edge, circle centres read near (98,270) and (61,240) relative to a crop starting at (1227,1173). A roughly 279 px bar represents 2 km. The separation is about 340 m versus 293 m from the rounded MED coordinates. The map check supports the neighbourhood only. No position was moved.

## Distinguish two phases from two events

At New Hope the author describes a 9 mm quartz crystal in a vug in quartz–topaz greisen. Trails A and B each trapped vapour and brine on the same fracture plane. The [phase comparison](https://syntaxswine.github.io/mineral-globe/#registers/lode/groups/B-vapour) checks whether the pattern in [Yankee quartz](Vugg-Grove.md) recurs. These are two examples in one district and study.

| Table 2 population | Proposed appendix IDs | Cu ppm, table / recomputed | Pb channel ppm, table / recomputed |
| --- | --- | ---: | ---: |
| A brine | 181–182 | 165 / 164.5 | 3,443 / 3,443.5 |
| A vapour | 183–186 | 2,594 / 2,594 | 194 / 193.5 |
| B brine | 187–188 | 139 / 138.5 | 3,410 / 3,409.5 |
| B vapour | 189–191 | 4,104 / 4,616 | 158 / 187.67 |
| C brine | 192–194 | 163 / 163 (one number) | 879 / 878.67 |

**The direction survives.** Copper favours vapour in A and B. Lead favours brine. Comparing across phases could imitate a later chemical change. To test for a later event compare the same phase on either side of a mapped growth surface, with checks for reopening and leakage.

**The numbers do not all reconcile.** The [numbered trails](Vugg-Lode-groups.csv) are matched tentatively to letters using phase, degree of fill, temperature and apparent salinity. Table 2 gives 395 °C for A versus 400 °C in the appendix. For B the table counts four vapours but the B-like group has three. Analysis 192 is a brine on trail 1. Analysis 195 belongs to EFlag 2. No missing reading has been reconstructed. For C the three columns each say 16.0 wt% NaCl equivalent against 18.4 ± 4.1 in the summary. The arsenic numbers 233 and 209 ppm average 221, versus 669 in the table. The dashes and the author’s warning about sparse or excluded data matter. The [130 mean comparisons](Vugg-Lode-means.csv) preserve printed central values, input IDs, arithmetic means of readable numbers and differences. Consult Table 2, p. 51, for uncertainties and italic qualifiers. The table is a second view of the same experiment. Do not add it to the inclusion count.

The author considers a supercritical equivalent or mixing for trail C and describes difficulties with both on pp. 52–53. For Eastern Flagstone the author discusses mixing, possible modification after trapping and the limits of using approximately coeval trails 1 and 2 as a boiling pair. Keep EFlag 7 separate. It cannot extend the chronology of EFlag 2.

### Following one measurement

* [File key and thermal data](Vugg-Lode-analyses.csv) · Audétat, printed pp. 178–181, PDF pages 187–190, analyses 181–229. The two file keys are on PDF pages 187 and 189. Wolf 12 accounts for 14 columns, EFlag 2 for 18 and EFlag 7 for 17. The 49 analyses are separate from the [Yankee subset](Vugg-Grove.md). These are author-reported LA-ICP-MS results. A file name references the author's series and does not imply possession of the original instrument file.
* [Element rows](Vugg-Lode-cells.csv) · 1,445 fields, 807 readable numbers, 637 dashes and one withheld final digit for Pb in 205. An absent Al row for 205–229 contributes no cells. Source channel numbers identify masses. Preserve the distinction between the elemental concentrations and the separate lead isotope data discussed on pp. 153–154. Multiply wt% for Na, Cl, K and Fe by 10,000 to express ppm. Keep zero as printed. No substitution for a dash, which can mean unmeasured or below detection. The cation/anion balance is a ratio. Star flags follow the file key. They are relative quality indicators concerning loss of daughter minerals.
* **Audit example.** EFlag 2, analysis 211, trail 10 after clear quartz, PDF p. 188 lower panel. The ice-based NaCl equivalent is 0.4 wt%. The Cl 35 row says 4.38 wt% (43,800 ppm) and the balance is 0.05. Those quantities have different meanings. Read the original calibration and check the transient signal before using that analysis in a mass balance. The thesis defines Th tot as bubble disappearance, which can precede halite dissolution. No trapping pressure or corrected precursor recipe follows here.

## Can we locate the specimens?

[Compare the NSW survey](https://syntaxswine.github.io/mineral-globe/#registers/lode/survey/162237) · [Survey keys](Vugg-Lode-survey.csv) · [Coordinate alternatives](Vugg-Lode-grid.csv) · [NSW archive](NSW-survey.zip)

The appendix on p. 153 identifies 1:50,000 sheets and gives kilometres. Test zone 56 south with AGD66, AGD84 and GDA94 (EPSG 20256, 20356 and 28356) using pyproj, always east first, then compare by WGS84 ellipsoidal distance. Decimal output is for replay. Neither zone nor datum is assigned to the original by this test. The NSW coordinates themselves have limited precision.

* **Binghi.** MED 242944 and 242916 match the nearby NSW Dyke and Crossing names to 40.2 and 13.9 m respectively, within the register's 50 m accuracy class. Both locally list cassiterite and quartz. Only Dyke lists muscovite. The NSW occurrence field records tin, without assigning a named mine. On printed p. 157, Bingh 1 and 2 share 365.1 E / 6773.0 N but their descriptions put the second about 200 m farther along the road. For the two older datum assumptions the grid falls closer to the Crossing point. GDA94 reverses the order in favour of Lower Round Swamp Creek. The descriptions mention smoky quartz, tourmaline, K-feldspar and biotite. They do not establish a cassiterite vein or a missing muscovite result. No fluid analysis was assigned to these workings.
* **New Hope.** The p. 50 open cut at 367.7 E / 6762.8 N falls 52–259 m from NSW occurrence 160581. The p. 160 hand list repeats 376.7 E / 6762.8 N, some 8.85–8.95 km from that point. The occurrence includes Cobalt, New Hope and Clarkes. The linked mine field in the [mine and occurrence comparison](Vugg-NSW.csv) is James Mine. Prefer the body text for a search area, retain the likely digit transposition, and keep Wolf 12 as a dump specimen. No repair or new pin.
* **Eastern Flagstone.** EFlag 2 on p. 159 is a dump sample, separate from the tin specimens with prefix Flag. All three alternatives land nearer NSW 161061 (Flagstone lodes, 254–391 m) than 160812 (Flagstone lodes east, about 2.5 km). The name alone would suggest the more distant entry. Neither receives the inclusions.

## Ontario · two registers and one ground test

[Ontario aggregate authorizations](https://data.ontario.ca/en/dataset/aggregate-site-authorized) · [Transportation aggregate sites](https://data.ontario.ca/en/dataset/ministry-of-transportation-aggregate-sites) · [Open Government Licence – Ontario](https://www.ontario.ca/page/open-government-licence-ontario)

Contains information licensed under the Open Government Licence – Ontario. The geometry, comparisons, exclusion decisions and record grouping here are derived. The agencies do not endorse this interpretation.

| Register | Source geometry | Public points | Kept off the globe |
| --- | ---: | ---: | --- |
| Ontario active file | 5,580 features | 5,143 | 103 application IDs from 127 features |
| Ontario inactive file | 2,802 features | 2,752 | One surrendered permit at Niagara Bar |
| Partial surrenders | 80 features | 0 additional | 69 IDs, including three without a parent |
| Transport ministry | 681 points and 680 outlines | 680 | One outside point for a duplicate permit |

There are **8,575 mapped source records at 8,566 distinct coordinate pairs within this addition**. This is a count of authorities and register entries. It cannot be used as a count of unique excavations in production. The mapped inactive entries comprise 2,448 surrendered and 304 revoked authorities. Operation type and water status describe the source record. Do not infer a specific rock, flooded excavation or production figure from them. Approval limits are not realized tonnages. No entries are added to the mineral association network.

1. **Reconcile identifiers.** [Feature ledger](Vugg-Lode-features.csv) and [component ledger](Vugg-Lode-blocks.csv). Download the three non-sensitive geodatabases. Check 11 selected fields on all 8,462 features by OGF ID against REST layers 17, 16 and 23. Check REST IDs against the independent ID inventories. Three original 1,000-record requests for inactive features returned only 1,353 rows in total, 1,449 short. They are hashed as rejected attempts. Two attribute-only responses cover all 2,802. Use the archive geometry throughout. Component areas use Statistics Canada Lambert (EPSG 3347), in projected square metres.
2. **Place at most one point per main ALPS ID.** Check agreement of the main descriptive fields, choose the largest single component and retain the source OGF and part number. Break ties by key and component index. Check containment after rounding back to geographic coordinates. The source accuracy describes the original mapping, not the distance between this artificial marker and the working face. [Partial surrender test](Vugg-Lode-partial.csv) and [plans](Vugg-Lode-plans.csv) retain the returned portions separately. Do not subtract the same area twice. 20578, 603964 and 612781 have no corresponding main record here.
3. **Test the references.** [Statistics Canada 2021 digital boundary, PRUID 35](https://geo.statcan.gc.ca/geo_wa/rest/services/2021/Digital_boundary_files/MapServer/0) includes the three inland points that the coarser world screen mismatches or leaves unassigned (OAG-2403, 18938 and 18943). Keep the exceptions visible. The [Niagara Bar reference](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-16156) lies outside this test. It remains an underwater permit in the register. The failed point test alone cannot decide offshore jurisdiction.
4. **Transport comparisons.** [Point checks](Vugg-Lode-roads.csv) join the two MTO geodatabase layers by whitespace-normalized permit number and check the inventory field. Two permit strings differ in spacing (MTO-26 and 653). For MTO-59, P61 misses the outline by 83.69 m while P678 sits 101.26 m inside. Both carry MTO AP 405043 and K13-005. Retain the latter point only. The invalid outline for MTO-254 is repaired for testing. MTO-541, 657 and 666 keep conflicting type labels. MTO keys use the polygon feature ID in this snapshot. Retain the permit and inventory fields for future comparisons.
5. **Do the registers duplicate each other?** [All 108 cross-register intersections](Vugg-Lode-common.csv) with positive area after rounding to hundredths of a square metre include 50 active, 54 surrendered and three revoked main authorities plus one application. Of 108 pairs, 21 include the MTO marker inside the other area, 54 the reverse and 20 both. [One large overlap](https://syntaxswine.github.io/mineral-globe/#registers/lode/common/MTO-282-OAG-606701) covers 84.184% of the MTO outline and 98.757% of the surrendered authority. Look for a transfer, reissue or legal description before considering a merge. Sketches simplify geometry for display only. Intersection tests use full projected outlines.
6. **Coverage effect.** Ontario supplies new interior positions to 86 Tang & Werner and 163 Maus polygons. Of the latter, 124 previously had neither an inventory point nor a tested Tang & Werner overlap. Of those 124, 42 met the water pilot threshold, including 21 with zero positive cells. These are spatial matches. Licensing can cover land outside an actual excavation.

### Nine shared points within the new records

The 108 intersections above compare the two registers to each other. A separate test groups identical published coordinate pairs *within* the new edition. Each of the nine groups has exactly two IDs from the same register. Rebuild the full main outlines without partial surrenders and test topological equality in the source coordinates. For unequal outlines, project both to EPSG 3347 before measuring the symmetric difference (area covered by exactly one of the two) and intersection divided by union.

| First record | Second record | Boundary comparison |
| --- | --- | --- |
| [OAG-3130](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-3130) | [OAG-6353](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-6353) | Equal · surrendered and active pits |
| [OAG-3260](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-3260) | [OAG-626530](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-626530) | Equal · surrendered pit and active combined operation |
| [OAG-4363](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-4363) | [OAG-4401](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-4401) | Equal · active pit and active quarry |
| [OAG-5042](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-5042) | [OAG-626216](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-626216) | Equal · surrendered pit and active quarry |
| [OAG-6473](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-6473) | [OAG-626716](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-626716) | Equal · active and surrendered combined operations |
| [OAG-610501](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-610501) | [OAG-624912](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-624912) | Equal · surrendered and active pits |
| [MTO-68](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/MTO-68) | [MTO-297](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/MTO-297) | Equal · Marten Lake, permits 403038 and 403011 |
| [OAG-121249](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-121249) | [OAG-626535](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-626535) | Cobb Bay · 0.26 m² difference, 99.9986% overlap |
| [OAG-608961](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-608961) | [OAG-608962](https://syntaxswine.github.io/mineral-globe/#registers/lode/sites/OAG-608962) | Bradley Pit 15 contains Pit 14’s outline · 144,336.25 m² difference, 61.706% overlap |

In particular, the identical Bradley reference comes from two differently sized polygons. The entries OAG-4363 and OAG-4401 even describe differing operation types on identical geometry. Retain all IDs until legal histories or field evidence link the workings. The [source replay](source/occurrences/lode.py) checks all nine pairs in `check_coincident`.

### Recheck

[All sites and holds](Vugg-Lode-sites.csv) · [File URLs and SHA-256](Vugg-Lode-sources.csv) · [Layout text fingerprints](Vugg-Lode-pages.csv) · [Rebuild](source/occurrences/lode.py) · [Route and arithmetic tests](source/occurrences/check_lode.cjs)

Run from `source/occurrences`. With the project Python dependencies installed, `python lode.py` checks and compiles the published registers. For a source replay use `python lode.py --sources` with the registered files at their relative paths, the exact MED export fingerprinted in [Overprint inputs](Vugg-Overprint-inputs.csv), the NSW archive and Poppler. The downloaded layers can change. Check hashes before interpreting any new result. The table transcriptions and two historical map symbols were read visually. The script replays conversions and comparisons. Text hashes identify the layout extraction and cannot certify the scanned digits. Inspect the PDF images, including the unresolved reading, for independent verification. Run `node check_lode.cjs` for the 9,100 register views including tab entries. The main working checks also decompress the copy in the public page and compare the mapped rows and their source codes.
