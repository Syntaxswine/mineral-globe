# Mine returns, Soviet map sheets and Tien Shan fluids

[Search Kyrgyz lists](https://syntaxswine.github.io/mineral-globe/#registers/kg) · [Check Kumtor](https://syntaxswine.github.io/mineral-globe/#registers/kumtor) · [Compare gas analyses](https://syntaxswine.github.io/mineral-globe/#registers/fluid) · [Search MSHA](https://syntaxswine.github.io/mineral-globe/#registers/us)

Download URLs, sizes and SHA-256 values are in the [input register](Vugg-regional-sources.csv). Look for the local names under `gaps26/`. Source addresses can return a later snapshot. [Release hashes](provenance.json) identify the public outputs. All totals describe records. Overlapping inventories cannot yield a count of distinct mines by addition.

## Kyrgyzstan

The [Ministry of Natural Resources, Ecology and Technical Supervision](https://mnr.gov.kg/ru/page/edinyi-reestr-licenzii) publishes several overlapping workbooks. [The row ledger](Vugg-Kyrgyzstan.csv) records the physical Excel row using the edition identifiers below. Read column B for the licence text, C for the object, E for the location and G for the raw commodity. The other columns, including registrant contact details, are unnecessary for this index. Keep rows with a populated licence, object or commodity. Four named rows have no usable licence number. They stay off the map and out of edition links (25 row 6602, all row 6606, cancel rows 3410 and 4252). Empty pre-numbered lines are excluded.

Edition | Workbook | Start row | Sheet field | Rows | Regional sheet passes
---|---|---:|---|---:|---:
26 | 3 Dec 2026 licence list, Лицензии | 3 | L | 1,974 | 1,662
all | 3 Dec 2026 general, Лист1 | 2 | J | 6,927 | 4,362
25 | 29 Dec 2025 general, Лист1 | 2 | J | 6,700 | 4,205
cancel | 3 Dec 2026 cancellations, Аннулированные | 2 | J | 5,733 | 3,200
issued | 2024 issues, Лист1 | 2 | none | 391 | 0

The [replay code](source/occurrences/steppe.py) links editions only where the whole B, C and G tuple is populated, equal after whitespace cleanup and unique on both sides. 1,496 entries in list 26 have exact text in 25. Eight have matching text in the cancellation register. Do not infer a legal status or a mine identity from a match or a gap. No links are propagated transitively. The work code preserves short H entries where present. The cancellation register header distinguishes development, exploration and prospecting. Do not guess a work type from a licence number. The English material filter uses the first keyword match, including a separate group for water and ППВ. Check G for mixture, spelling and meaning.

### What the rectangle means

Use [Lebedev (2020), §3.8, Figs. 21–22](https://api.libraryiksu.kg/elibrary/books/Lebedev%20Kartografia8923.pdf#page=37). A 1:1,000,000 sheet spans 6° by 4°. Number its 144 subdivisions from the northwest, moving east across twelve columns before going south. For a 1:100,000 sheet number n, divide n − 1 by 12 to get row and remainder. West = 6 × (column − 31) + remainder / 2. North = 40° for band J or 44° for K, minus row / 3°. Show the full nominal rectangle 30′ east and 20′ south, with no fine datum adjustment.

Accept complete J/K sheet codes in the regional range, including the Cyrillic К. Keep the raw code. Require nonzero overlap with the named Natural Earth admin-1 region from column E. The named region test only checks broad consistency. No point is assigned to a sheet centre. Keep subdivisions, shorthand and multiple sheets for later review. Of list 26, 150 disagree with the province, 134 cannot be read as a single sheet, 15 lack a resolved region and 13 have no sheet. Across the four georeferenced lists, 13,429 row references pass, spanning 145 sheets. A single pass cannot establish where an excavation lies within a sheet.

### Kumtor

The [Kumtor mine report, effective 1 July 2020, p. 4-1](https://minedocs.com/21/Kumtor_TR_02242021.pdf#page=63) gives 41°52′ N, 78°11′ E. The [concession table, p. 4-5](https://minedocs.com/21/Kumtor_TR_02242021.pdf#page=67) gives five corners as northing then easting in Pulkovo 1942 / Gauss–Krüger zone 14. Reverse coordinate order for the geometry. Treat the rounded reference as WGS84 and transform to EPSG:28414, always x first. It is roughly 6.2 km inside the concession. Datum uncertainty and minute rounding preclude survey precision.

The [USGS historical facility](https://pubs.usgs.gov/of/2010/1255/) NEU-258, position 258, SHP FID 257, has 76.68° E, 42.78° N. It falls about 150.9 km outside the polygon. Preserve that row in the [facility table](Vugg-facilities.csv) as held. The separate mine-area reference [KTR-1](https://syntaxswine.github.io/mineral-globe/#mine/KTR-1) links [yearbook entries](Vugg-Yearbook.csv) KGZ0018_01 and _02 by named operation, Kumtor Gold Co., Jeti-Oguz district, Issyk-Kul and gold-mine context. Silver is a yearbook listing. No bench coordinate follows. “Кичи Кумтор” in the licence list concerns coal.

## What the fluid samples measure

[Graupner et al. (2010), DOI 10.1007/s00126-010-0299-2](https://doi.org/10.1007/s00126-010-0299-2) · [Table 3, p. 676](https://www.ektu.kz/files/DistanceEducation/Resource/430681/fulltext%20%C3%91%20%C3%91%E2%80%9A%C3%90%C2%B0%C3%91%E2%80%9A%C3%91%C5%92%C3%91%20%20%C3%91%E2%82%AC%C3%90%C2%B0%C3%90%C2%B9%C3%90%C2%BC%C3%90%C2%B0%C3%91%E2%82%AC%C3%90%C2%B0%20%C3%90%C2%B4%C3%90%C2%BB%C3%91%20%20%C3%90%20%C3%91%E2%82%AC%C3%90%C2%BA%C3%90%C2%B0%C3%90%C2%B4%C3%90%C2%B8%C3%91%20.pdf#page=10) · [Original cell strings, stage evidence, checks and map bounds](Vugg-Tien-Shan.json)

* **Procedure.** Pp. 671–672. Mineral separates, 0.2–1.5 g, heated in vacuum for 24 hours at 100 °C and crushed. Estimated crushing efficiency 50–100%. VG5400 mass spectrometry after cleanup and trapping. The authors correct blanks, interferences and mass discrimination. Reported error limits are at 95% confidence. Preserve the seven ± terms per row and two final reported ratios.
* **Location and host.** At Charmitan, rows 1–4 are from pit 10 (+900 m), 5–7 from the shaft (+720 m), 8–9 from pit 11. Zarm720-13 occurs twice, once in sphalerite and once in galena. Zarm A appears in pyrite and arsenopyrite. Keep Zarm720-12 mixed. [MRDS 10206904](https://syntaxswine.github.io/mineral-globe/#mine/10206904) is a deposit reference. Kumtor rows 10–11 share a bench elevation but only one names the southern body. Am 10 is from the Severny shaft at Amantaitau, with the pyrite attribution from the comparison on p. 675. NEU-832 groups deposits and cannot place this sample.
* **Scale.** Five yields per separate (He, Ne, Ar, Kr, Xe isotopes) in cm³ STP per gram with the printed powers of ten, followed by four ratios. A yield from crushing a sample cannot calibrate an aqueous recipe without trapped fluid mass, representativeness, extraction efficiency and phase partitioning.
* **Calculation.** With A = ⁴He yield, B = ⁴⁰Ar yield, H = ³He/⁴He in Ra, R = ⁴⁰Ar/³⁶Ar, calculate A × H × Ra × R / B × 10⁴ for the penultimate column. A and B use the same scale. Compare Ra = 1.4 × 10⁻⁶ (table note) and Ra = 21.66 × 10⁻⁶ / 15.58 (p. 672 lab standard). Median absolute differences relative to the printed ratios are about 0.72% and 0.09%. The latter fits most rows better. Kt3994-7 is a counterexample. Compare the final column with B × (1 − 295.5 / R) / A using the atmospheric value on p. 678. These sensitivity checks ignore uncertainty propagation and cannot recover internal laboratory precision.
* **Sequence.** See p. 669 for the stage model, Fig. 3 and pp. 672–673 for the textures, and p. 677 for alternative origins of scheelite II. Only local contacts order grains. Table 2 (p. 675) contains 48 solid element fields and six analysis/grain count pairs. Keep censored values, dashes, parentheses and question marks. Later silver-poorer electrum cuts silver-richer grains even though the population ranges overlap. No alloy row is assigned to an individual crushed inclusion.

## US and territorial mine IDs

[MSHA source portal](https://arlweb.msha.gov/opengovernmentdata/ogimsha.asp) · [Mine columns](https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines_Definition_File.txt) · [Annual columns](https://arlweb.msha.gov/OpenGovernmentData/DataSets/MineSProdYearly_Definition_File.txt) · [Importer](source/occurrences/msha.py) · [All decisions](Vugg-MSHA.csv) · [Annual rows](Vugg-MSHA-years.csv.gz) · [Longitude checks](Vugg-MSHA-longitudes.csv)

Both source ZIP members carry 25 December 2026 timestamps. Those times identify the delivered versions. The underlying operating statuses have their own dates. Preserve the seven-character MSHA ID and leading zeros in the county and subunit codes. Read these as strings when importing CSV. Source line 1 is the header. Split the original bytes on the pipe character and remove only paired outer quotation marks. Embedded quotes in free text can confuse a conventional CSV reader. No operator contacts or travel directions are needed.

### When to display a point

1. Read all 92,173 IDs, retaining MSHA's original mine type, status, coordinates, primary and secondary classifications and portable flag. SIC is a reported classification. Never infer a product tonnage or a verified occurrence of a mineral from a description.
2. Hold 14,577 portable records. Among the rest, hold 5,435 facilities and 126 unspecified mine types. Screen the remaining names for the words mobile or portable. All 1,071 such cases remain open, including possible false positives such as a geographic name. This is a conservative review rule.
3. Of the rest, 35,303 lack a complete position, 58 have invalid positions, 150 lack a matching county key, and 4,892 miss their reported county. A point can fail multiple checks. These counts assign only the first failure.
4. Combine [Census state codes](https://www2.census.gov/geo/docs/reference/state.txt) with MSHA FIPS_CNTY_CD. The Bureau of Mines state code is a different system. Treat the decimal pair as WGS84 for the [2024 TIGER/Line county test](https://www2.census.gov/geo/tiger/TIGER2024/COUNTY/tl_2024_us_county.zip) in NAD83. No source precision or datum guarantee is inferred. Test strict containment. Counties can include water and change over time. A pass cannot establish a working boundary.
5. Show 30,561 candidates under MSH IDs. Includes 30,506 with the US label, 52 in Puerto Rico and three in the US Virgin Islands. Separate label counts follow the atlas convention for territories. Do not merge these records into MRDS or another inventory using proximity. The existing satellite polygon comparison adds 1,614 matches from 1,613 MSHA IDs. A match need not be contemporaneous.

For the [Virgin Islands](https://syntaxswine.github.io/mineral-globe/#registers/us), Springfield 5500002 has a coordinate outside the county. Do not copy an address from 5500009 just because the names agree. The Guam and Northern Mariana files have 19 west-longitude tests including a facility. Fourteen mirror positions pass both the county and generalized land tests. Leave all original positions unchanged and all 19 off the map. Look next for permits, mine plans or an independently surveyed quarry boundary tied by operator and date.

### Reporting history

[Mines](https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines.zip) and [annual returns](https://arlweb.msha.gov/OpenGovernmentData/DataSets/MinesProdYearly.zip) join by ID. Check the current name and state independently. Each of 659,497 rows has a distinct ID, calendar year and subunit combination in 2000–2026. Preserve the original file line, hours and raw coal field. The latest year may be partial. All-subunit hours include office, mill and other non-extraction returns. Annual employment reporting has its own selection criteria. No return cannot prove closure.

34,016 IDs have returns. Of these, 32,231 have positive hours for subunit 01 underground, 03 strip/quarry/open pit, 04 auger or 06 dredge. Of the displayed IDs 15,575 have such evidence. A total of 4,379 IDs have at least one positive annual coal field. Preserve nulls separately from zero. Non-metal and metal operators need not report output in these fields. No conversion into the atlas's separate mined-tonnage series is attempted.

### Replay

From `source/occurrences` with the registered inputs, run `python mines.py` then `python associations.py` to refresh the dependent fingerprints. The licence and gas exporter can also be exercised independently with `python steppe.py`. Build both editions, then run `python check_workings.py --sources`, `python check_network.py`, `node verify.cjs` and `node public-check.cjs`. [The new checks](source/occurrences/check_registers.py) compare source lines and annual keys, repeat the county and sheet screens, check the reciprocal edition matches and reassemble the solid table from its columns. The [operating app checks](source/occurrences/public-check.cjs) also exercise sheet inspection, held and placed reports, sample navigation and the yearbook.
