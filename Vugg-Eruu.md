# Two ways to read Bayangol

[Open the five boundaries](https://syntaxswine.github.io/mineral-globe/#registers/eruu/geometry/MV-016947) · [Inspect 2024 output](https://syntaxswine.github.io/mineral-globe/#registers/eruu/production/P7779-2) · [Explore the archive](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng25-10887) · [Read a different vein at Modoto](https://syntaxswine.github.io/mineral-globe/#registers/eruu/inclusions/I4)

The name Bayangol covers more than one operation. Its reports let us recover the boundary of one licence while leaving the USGS facility unassigned to a specific parcel. The map shows a reference inside that licence. To find an entrance, bench, flooded cut or underground working, we would still need a dated mine plan.

## How 35 corners describe a hole

1. Start with the [March inventory](Vugg-Anas-licences.csv), FID 351, MV-016947. The polygon doubles back on itself. The original inventory retains its failed validity test and blank site field.
2. Compare PDF pages 2–3 of the [2023 Khandgait plan](https://eic.mn/envmng/upload/2023/tamngdocument/17/20230211_6853.pdf#page=2) and [2025 Bayangol plan](https://eic.mn/envmng/upload/2025/tamngdocument/17/20250110_344.pdf#page=2). Both give company registration 5467268 and identical tables. These editions can share a survey. They are two documentary witnesses to one coordinate sequence. [All 70 comparisons](Vugg-Eruu-corners.csv) give the DMS string and the signed residual for each axis. The largest disagreement is under 0.005 arcseconds.
3. Vertices 2 and 28 coincide. Use 1–2, 29–35 and back to 1 for the outer ring. Use 2–28 for the inner ring. The inner ring touches the exterior at the repeated vertex. The [derived geometry](Vugg-Eruu-geometry.csv) passes the validity test and moves no vertex. The inner ring measures 11.631 ha. The remaining ground measures 649.112 ha with the existing area function. Retain the filed 649.01 ha separately.
4. Check [the operator’s retrospective](https://eic.mn/envmng/upload/2025/tamngdocument/19/20251126_5041.pdf#page=4) against [the 2024 account](https://eic.mn/envmng/upload/2024/tamngdocument/19/20241121_7779.pdf#page=2). The [area history](Vugg-Eruu-history.csv) begins at 935.65 ha on 10 November 2011. Transferring 275.01 ha on 12 September 2014 left 660.64 ha, where the 2024 narrative ends. The 2025 report also records a return of 11.63 ha on 9 September 2022 for a water protection overlap. This explains both the area difference and the interpretation of the small ring. Its legal boundary would still need an official cadastral extract.

Only the [new project register](Vugg-Eruu-sites.csv) supplies MNF-016947. The point at 49.65954° N, 107.07740° E is the derived centroid. The automated text screen leaves fund 10016 at “Check project type”. The separate geometry and scope review supplies the placement. MV-022854 at Tsagaan Shoroot still has an invalid boundary. Its [feasibility entry](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz25-10953) cannot repair it.

## Five licences and two operators

| Evidence | What it distinguishes |
|---|---|
| [Exploration fund 9835](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng22-9835) | Work in 2015 and 2021 on III, IV and V of the northeastern central area. The index gives XV-016948 and MV-016947. It does not establish a conversion history. |
| [Fund 10016](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz22-10016) and [E8016](https://eic.mn/envimpact/more.php?reportid=8016) | In 2022, Infinity Space named MV-016947 and MV-022128 together. The feasibility entry gives a design capacity of 3.5 million t/yr. |
| [E8975](https://eic.mn/envimpact/more.php?reportid=8975) and [E8978](https://eic.mn/envimpact/more.php?reportid=8978) | On 4 July 2024 the first assessment specified surface mining on MV-016947, the second underground mining on MV-022128. Compare title field 8 and licence field 11. |
| [Planning rows 260, 261 and 289](Vugg-Eruu-planning.csv) | Later catalogue leads associate III and IV with the first licence and V with the second. The first two entries remain distinct. Use the NO field for these numbers. The service OBJECTIDs are 258, 259 and 287. |
| [E9096](https://eic.mn/envimpact/more.php?reportid=9096) | Bold Tumur Eruu Gol identifies eastern V on MV-021585. A repeated Roman numeral cannot equate bodies in different sectors. |
| [E9712](https://eic.mn/envimpact/more.php?reportid=9712), [fund 11157](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng25-11157) and [fund 11132](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz25-11132) | MV-008888 occurs in western exploration. The joint project also includes MV-017607. Its design capacity is 6.5 million t/yr. The [2008–19 production figure](https://eic.mn/envmng/upload/2025/tamngdocument/17/20250116_726.pdf#page=4) of 37.9 million tonnes belongs to the combined operation. |

[Seven assessment extracts](Vugg-Eruu-filings.csv) link back to the licence and operator fields. The diagram uses a local north-up projection and a rounded kilometre scale. It preserves the boundaries as drawn, including small gaps.

### Why the output table keeps two different percentages

The [17 rows](Vugg-Eruu-production.csv) keep reported units, plan or prior amount, observed amount, reported comparison and recomputation. Compare the cells on each cited PDF page before using any value.

* Infinity Space reports 661.09 thousand tonnes of ore by [20 October 2022](https://eic.mn/envmng/upload/2023/tamngdocument/19/20230202_9211.pdf#page=3), 1,196.388 by [25 October 2024](https://eic.mn/envmng/upload/2024/tamngdocument/19/20241121_7779.pdf#page=2) and 790.1 by [23 October 2025](https://eic.mn/envmng/upload/2025/tamngdocument/19/20251126_5041.pdf#page=4). These are interim figures. The gap for 2023 in this series stays blank.
* The middle row of the 2024 table reports 90.8% overburden removal. The two volumes give 100 × 2757.283 / 6405.47 = 43.046%. The source does not resolve which field is wrong.
* Bold Tumur Eruu Gol reports [2023 year-to-date output](https://eic.mn/envmng/upload/2023/tamngdocument/19/20231214_2290.pdf#page=3) without a clear cutoff in that table. Its [2024 table](https://eic.mn/envmng/upload/2025/tamngdocument/19/20250320_4525.pdf#page=2) has columns ending on 20 and 24 October. The first row gives 106352.567 + 5562.312 = 111914.879 versus a printed cumulative 11914.881. Preserve the differing dates, abbreviated units and printed digits. Other rows, including 55151.568 + 2553.212 = 57704.780 for mined ore, provide controls.

## What the archive adds

The [National Geological Survey](https://ngs.gov.mn/архив/) lists **1,925 entries** in the 20 reviewed downloads. The [page and row index](Vugg-Eruu-archive.csv) has 1,790 distinct fund numbers. It covers 603 exploration entries, 1,027 under feasibility headings, 49 state-funded studies and 246 other reports. These are bibliographic leads. Coverage is limited to the lists identified in the [source register](Vugg-Eruu-sources.csv).

* The feasibility link for 2021 repeats 133 exploration accessions. Keep both file hashes and exclude the repeated list from the 894 feasibility candidates. The 2022 feasibility list jumps from row 52 to 54 on PDF page 4. No synthetic row 53.
* Fund numbers 11140 and 11150 have conflicting subjects in the 2025 state and feasibility lists. Retrieve by series, page, district and number. Full reports and their appendices may require a separate archive request.
* [1,444 token comparisons](Vugg-Eruu-checks.csv) keep literal strings, normalized codes, evidence matches and decisions. Including forms immediately after the word for permit followed by a hyphen recovers 352 mentions. An X suffix remains an exploration lead. The earlier A form requires agreement in province, district, holder and area. Direct MV codes require province, district and at least one of holder or area. Require a mining action in a feasibility entry, a usable cadastral shape, a district control and no previous MCA placement. Names and search tags are text aids. False positives and missed inflections remain possible.
* The rule yields 182 links to 177 different areas, with 164 literal, one normalized and 17 suffix links. The separate Khandgait check brings the addition to **178 references**. The map retains the cadastre's commodity, even when the report is more specific. The positions indicate licence interiors. Multiple licences can serve a single operation.
* The [regional development institute’s planning catalogue](https://www.arcgis.com/home/item.html?id=f54140351aea4ea09c380fed2cd4c8dd) supplies 1,075 index leads. All carry approximate map-sheet centres. No such centre becomes a mine location. The derived reference index records individual queries, hashes and fund-number comparisons. Of these rows, 330 have at least one number in the reviewed Mongolian lists. A number match is a route to the report. The planning table is for planning and reference only.

### When the material fields disagree

The search tags and March material field have different scopes. [Fund 9837](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz22-9837) names iron and zinc across two codes. The iron keyword misses the form төмөр. [Fund 10858](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz25-10858) describes construction stone at Manakht. Its wider Oyu Tolgoi licence also lists metals. [Fund 11102](https://syntaxswine.github.io/mineral-globe/#registers/eruu/sites/MV-017594) concerns construction stone at Tsagaan Davaa-1. The cadastre lists brick clay for the same named area, holder and code. Keep the source materials visible while seeking the revised plan and production return. Neither field alone establishes what was mined.

### Earlier fieldwork to retrieve

| Fund | Request |
|---|---|
| [10454](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng24-10454) | North Bayanbulag lignite. Seek the 1939 and 1951–52 logs and the control used to relocate boreholes in the later survey. |
| [10887](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng25-10887) | Khajuu Ulaan fluorite bodies 2, 3, 5 and 7a. Compare the 1984–88 and 2020–22 sections before assigning any body to one of the three modern licences. |
| [11000](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng25-11000) | Zuun Tsagaan Del, Ikh Khet. Seek the 1977–2024 extraction and reserve ledger for MV-011722. Keep it distinct from Chuluut Tsagaan Del in Töv. |
| [11093](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng25-11093) | Zaamar placers. Seek the 1988 field plan and its 2022–23 comparison. Only an exploration code is given. |
| [10491](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/misc24-10491) | The 1986–90 laboratory programme concerns copper and molybdenum ore processing. Process chemistry cannot identify a parent fluid. |
| [9078](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/ng20-9078) and [9336](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz20-9336) | Bayanmod Dalny vein 17 is a tungsten exploration target. Yamaat vein 1 is an underground fluorite proposal. Neither number establishes a connection to the Lidernaya specimens or Bukuka pit 18. |

The dates above concern Mongolian historical work, including the Soviet period. They do not establish Soviet institutional authorship. Check each full title page and the survey party’s archive before attributing it.

## Two more Yearbook placements

Mongolia now has **1,137 source records** and 13 of 19 Yearbook facility IDs placed. [Field checks](Vugg-Eruu-trail.csv) separate the following cases.

* **MNG0026, Ulaanbulag**. [The project description](https://eic.mn/envmng/upload/2025/tamngdocument/17/20250109_369.pdf#page=4) and [fund 10058](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz22-10058) identify the gold project across two soums. MV-015285 intersects Bornuur, Töv over 636.361 ha and Mandal, Selenge over 568.834 ha in the boundary comparison. The Yearbook says Selenge. The existing interior point stays in Töv.
* **MNG0034, Tumurtiin Ovoo**. [The operator](https://eic.mn/envmng/upload/2025/tamngdocument/19/20251104_7637.pdf#page=2) locates the mine in Sükhbaatar soum 13 km north of Baruun-Urt. [Tables 1 and 2](https://eic.mn/envmng/upload/2025/tamngdocument/17/20250407_3652.pdf#page=4) separate the 38.78 ha MV-000723 from 634.06 ha MV-020759. Each zinc corner matches the first cadastral polygon to within 0.005 arcseconds per axis. [Fund 10330](https://syntaxswine.github.io/mineral-globe/#registers/eruu/archive/tz24-10330) identifies the zinc operation. The cadastre lists construction stone for the second polygon. Both Yearbook commodity entries follow the facility.
* **Six open**. Tsagaan Suvarga still has conflicting province evidence. Bayangol covers multiple parcels. Tsav and the quarry near Olon Ovoot station need specific working identities. One ID aggregates placer mines. [The Chuluut Tsagaan Del plan](https://eic.mn/envmng/upload/2025/tamngdocument/17/20250129_3920.pdf#page=2) reports open-pit mining from 1982, a 1990s interruption and a 2000 restart, but names three fluorite licences.

## What one inclusion can tell us

[Schmidt, Kempe and Dandar (2003)](https://journal.num.edu.mn/geology/article/view/6504), Geological Issues 6, pp. 16–36, examined the Lidernaya vein at Modoto. Follow [39/1C](https://syntaxswine.github.io/mineral-globe/#registers/eruu/inclusions/I4). A corroded quartz grain survives inside cassiterite. The fluid is in that quartz. Only one inclusion was large enough to measure. It homogenized critically at 465 °C and the authors calculated 9.9 equivalent wt% NaCl. This reading cannot stand for the entire cassiterite population.

| Evidence | How to reproduce it |
|---|---|
| [11 thermal lines](Vugg-Eruu-inclusions.csv) | [PDF page 6](https://journal.num.edu.mn/geology/article/download/6504/5724#page=6), rotate 270° clockwise. Read the key on PDF page 7 rotated 90°. The sum of total homogenization counts is 79. Keep the smaller counts at individual phase transitions. The authors use equivalent weight percent relative to water, estimated values, Bodnar’s freezing-point method [1] and Diamond’s clathrate method [2]. A star means liquid CO₂ was absent. |
| [32 composition cells](Vugg-Eruu-compositions.csv) | [Table 2, p. 32](https://journal.num.edu.mn/geology/article/download/6504/5724#page=17) calculates bulk mole fractions for eight specimen contexts. NaCl* includes other electrolytes. The 39/2 methane entry includes nitrogen. A nondetection stays nonnumeric. Do not add simultaneous extrema or assign the single topaz composition to one specific inclusion. |
| [Six volatile observations](Vugg-Eruu-gases.csv) | Compare the text on pp. 20, 23 and 24. Fluorite fluorescence prevented Raman analysis. The absence of a Raman result cannot establish a gas-free fluid. |
| [Twelve growth observations and hypotheses](Vugg-Eruu-growth.csv) | Check the cutting veinlets and enclosure evidence on p. 25 against the alternative histories on pp. 27 and 29–30. The proposed sulfide stage was unconfirmed at the sampled outcrop. These rows remain in the study register with their evidence type. They are excluded from the global count of directional claims. |
| [Eight pressure cases](Vugg-Eruu-formation.csv) | [Table 4, p. 34](https://journal.num.edu.mn/geology/article/download/6504/5724#page=19) separates minima from model estimates. Assuming 180–250 °C for fluorite gives 349–1,555 bar. A separate 200 °C case gives 694 bar. Neither pressure is an independent measurement. |

The paper does not identify a modern licence for these samples. Catalogue rows 363–365 cannot supply the missing tie. No new pit, validated recipe or simulator change follows from this study.

## Check the evidence

[Archive and boundary extraction](source/occurrences/eruu.py) · [Visual transcription](source/occurrences/modoto.py) · [Assertions](source/occurrences/check_eruu.py) · [File register](Vugg-Eruu-sources.csv)

The public CSVs record locators, links and hashes. The local replay uses the original downloads at the listed paths, including retrieval time and URL sidecars for eruu62. Hashes cover file bytes, normalized PDFium page text and row substrings, sorted compact UTF-8 GeoJSON feature objects or the decoded image streams of scanned pages. A matching scan fingerprint authenticates the input to a visual transcription. Compare the signs, row alignment and footnotes yourself when reusing a value. With the source cache and build dependencies in place, run `python check_workings.py --sources` in `source/occurrences`. The geography and fluid tables remain separately auditable.
