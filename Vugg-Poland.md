# Poland and the Carpathians · extraction, overlapping deposits and a sample key

[Polish working records](https://syntaxswine.github.io/mineral-globe/#poland) · [Compare two deposit boundaries](https://syntaxswine.github.io/mineral-globe/#poland/overlap) · [Solotvyno](https://syntaxswine.github.io/mineral-globe/#poland/solotvyno) · [Open a brine panel](https://syntaxswine.github.io/mineral-globe/#poland/ions)

### One annual balance, four tables

The [cell register](Vugg-Poland-extraction.csv) records the printed MIDAS identifier, annual extraction field, status, county, page, row number and upper and lower PDF coordinates for each line. The row number restarts within sections. Use page, ID, row and vertical limits together. A dash carries no numerical value.

| PIG-PIB, 31 December 2025 | Printed lines | Lines supporting mapped records | Sum of numerical extraction cells | National total in the table |
|---|---:|---:|---:|---:|
| [Sand and gravel, Table 2](https://www.pgi.gov.pl/images/surowce/2025/pdf/piaski_zwiry_2025.pdf) | 11,376 | 6,848 | 171,318 kt | 171,243 kt |
| [Dimension and crushed stone, Table 3](https://www.pgi.gov.pl/images/surowce/2025/pdf/kamienie_lamane_bloczne_2025.pdf) | 791 | 500 | 82,468.72 kt | 82,468.72 kt |
| [Copper and silver, Table 2](https://www.pgi.gov.pl/images/surowce/2025/pdf/rudy_miedzi_2025.pdf) | 17 | 8 | 30,124 kt ore · 450 kt Cu · 1,527 t Ag | 30,123 kt ore · 449 kt Cu · 1,527 t Ag |
| [Rock salt, Table 2](https://www.pgi.gov.pl/images/surowce/2025/pdf/sole_kamienne_2025.pdf) | 19 | 9 | 2,729 kt | 2,729 kt |

Totals cover all printed lines including held rows. One kt is 1,000 metric tonnes. Rounding before aggregation could account for the discrepancies. We have no unrounded ledger. The extraction field is distinct from geological resources and industrial reserves. The asterisks on gravel names are material flags. Superscripts in the stone names appear inline in the CSV. Several deposits contain multiple lithologies. A deposit can have multiple return lines. For example [Mikoszów](https://syntaxswine.github.io/mineral-globe/#mine/PGI-5785) has both a dash and an 83.77 kt entry.

- Map E (regular extraction), T (intermittent) and Z (discontinued) where location and commodity agree. Also map M (removed from the balance) if the line reports extraction. All 22 such entries are in sand and gravel. Another 19 lines marked Z report quantities. A status at year-end and a quantity for the year answer different questions.
- Hold 4,592 appraisal-only lines and 174 removal lines without numerical extraction. Of the rest, hold 57 without geometry, eight with polygon or area conflicts, three marine entries, two commodity conflicts and two nonnumeric IDs. The two printed **s** cells are Czepów on page 6 and Berberysówka on page 7 of the stone table. Search MIDAS 11049 and 6020 respectively as possible matches. A name match alone did not supply the missing ID.
- Preserve every material-specific entry. In [Sieroszowice](https://syntaxswine.github.io/mineral-globe/#mine/PGI-29), MIDAS 29 connects a copper ore return to a preliminary rock salt appraisal. Only the former contributes a mapped extraction row. The [national balance p. 88](https://www.pgi.gov.pl/surowce/publikacje/bilans-2025/file.html#page=89) also reports recovery of associated salt during copper mining. That is a separate observation about byproducts.
- There are **7,342 distinct deposit IDs** with evidence of working in the four tables, 2,685 with a numerical 2025 entry. This single-year evidence uses its own directory filter. The globe’s time series counts stay separate. Other inventories can refer to the same operation.

### Locating the deposits

The [geological survey](https://www.pgi.gov.pl/midas/dane-przestrzenne.html) updates MIDAS regularly. This comparison uses a frozen snapshot of [current layer 0](https://geologia.pgi.gov.pl/srv/rest/services/midas/MapServer/0) and [selected archive layer 3](https://geologia.pgi.gov.pl/srv/rest/services/midas/MapServer/3). The annual status applies to 2025. A geometry may come from a different date. Match the number, normalized name and commodity, allowing inline lithology footnotes in stone names. Current and archive ID collisions require review. Of the mapped IDs, 119 use archive geometry.

[All 8,578 mapped fields](Vugg-Poland-fields.csv) retain the layer, OBJECTID, document code, original grid label, source location method and attachment where available. The GIS service supplies polygons projected into EPSG 2180. We check ring topology, validity and reported area, then select a point strictly inside each field. Of the 7,342 IDs, 842 have several fields. Only the point in the largest field is plotted. Treat it as a reference inside a deposit. It may be some distance from an entrance or face. No output is allocated among fields.

A separate pass uses the [2025 GUGiK boundary archive distributed by crimemappingdata](https://pkgs.lesscrime.info/crimemappingdata/reference/poland_powiat_boundaries.html). Transform all field references to ETRS89. Require containment in exactly one of 380 county polygons and match the county against each linked return, normalizing punctuation, diacritics and city prefixes. All 8,578 pass. [The coarse global map](Vugg-point-review.csv) puts ten selected markers in Ukraine, five in Belarus and one each in Germany and Czechia. These 17 exceptions remain visible with their Polish source labels. [42 references](Vugg-footprint-points.csv) intersect 30 satellite mining polygons. Presence and absence both need interpretation, particularly for underground extraction.

### When the positions coincide

[The comparison](Vugg-Poland-overlap.json) unions every documented field per ID before calculating intersections in EPSG 2180. Of 632 pairs sharing at least 1 m², 85 overlap more than 90% of the smaller area. Small intersections can be boundary slivers. Calculations precede simplification. Display outlines use a one-metre tolerance and vertices rounded to 0.1 m. The JSON stores pair IDs, both areas and shared area in square metres. It indexes 700 IDs with a populated NAKLADANIE field by layer, OBJECTID and SHA-256 of the trimmed UTF-8 text. Some notes explicitly say that information is lacking.

[Bukówka](https://syntaxswine.github.io/mineral-globe/#mine/PGI-19198) and [Bukówka 2](https://syntaxswine.github.io/mineral-globe/#mine/PGI-21212) explain why the map has 7,341 different positions for 7,342 IDs. Their field B reference points coincide. The [MIDAS note on 21212](https://geologia.pgi.gov.pl/srv/rest/services/midas/MapServer/0/query?where=NR_ZLOZA%3D21212&outFields=*&f=html) identifies a split from Bukówka. Their combined-field outlines share 337,800.843 m². [Table 2 p. 103, rows 63–64](https://www.pgi.gov.pl/images/surowce/2025/pdf/piaski_zwiry_2025.pdf#page=103) distinguishes intermittent extraction with a dash from regular extraction of 191 kt. Preserve both reporting units and leave the physical working count open.


### Three locations in a history of ten salt mines

[The timeline](Vugg-Solotvyno.csv) follows [Szűcs et al. 2021, Table 1 and Fig. 3d](https://nhess.copernicus.org/articles/21/977/2021/nhess-21-977-2021.pdf#page=4). Six earlier workings lack independent map control in this comparison. Mine 10 was built in the late 1980s but the table explicitly says it never worked. Three numbered symbols in [Stoeckl et al. 2020, Fig. 1](https://nora.nerc.ac.uk/id/eprint/528895/1/1-s2.0-S2214581820301750-main.pdf#page=2) support approximate mine areas.

| Mine | Table 1 extraction period | Fig. 1 symbol x, y |
|---|---|---|
| [7 · Francis](https://syntaxswine.github.io/mineral-globe/#mine/SLT-7) | 1809–1953 | 826, 674 |
| [8 · New Louis](https://syntaxswine.github.io/mineral-globe/#mine/SLT-8) | 1886–2007 | 722, 818 |
| [9](https://syntaxswine.github.io/mineral-globe/#mine/SLT-9) | 1975–2008 | 919, 516 |

Table 1 attributes the end of extraction at 7, 8 and 9 to water entering the workings. The 2020 account on p. 3 describes activity at 7 until 1970 and later flooding and abandonment around 2010 at 8 and 9. Extraction, maintenance and final abandonment may have different dates. The sources leave this unresolved.

Read pixels from the upper left of the 1,496 × 1,432 embedded raster. Fit longitude linearly at x = 179, 371, 564, 757, 950, 1143, 1335 for 23°50′30″ E through 23°53′30″ E at 30″ intervals. Fit latitude at y = 293, 581, 868, 1155 for 47°58′ N through 47°56′30″ N. The graticule implies about 3.23 m per pixel in each direction. The 2 km scale bar spans about 416 pixels and implies 4.81 m per pixel. Use the graticule alone. The prose also appears to transpose hemisphere labels. These estimates identify neither shaft collars nor underground sample positions.

### A test of which brine belongs to which mine

The [2011 paper by Galamay and Bukowski, Table 1](https://journals.agh.edu.pl/geol/article/download/225/151#page=6) supplies the crucial join. Halite samples 14, 15, 18, 27 and 28 came from Solotvyno mine 9. Sample 3 from mine 8 has a texture illustration but no entry in [Table 3 on p. 259](https://journals.agh.edu.pl/geol/article/download/225/151#page=15). Sample 1 came from Mukachevo borehole 6-T.

[85 chemical entries](Vugg-Carpathian-fluids.csv) include **38 primary ion determinations** in g/L, 29 from mine 9 and nine from Mukachevo. The others are 17 printed sample means, nine values from the discussion of doubtful or secondary populations, 18 comparison values from Table 2 and three pooled Table 3 means. Sample 28 has only one primary Mg reading of 52.0 g/L. The columns lack IDs connecting determinations on the same inclusion. Pairing by position would invent complete analyses.

- [Method, p. 255](https://journals.agh.edu.pl/geol/article/download/225/151#page=11) describes ultramicrochemical analysis by precipitation in glass capillaries. Around 100 µm, an inclusion supplied at most two capillaries. Single determinations have stated errors of 23% for K, 21% for Mg and 38% for sulfate. Repeated measurements reduce the reported error to 10–17%. Na and Cl could not be determined reliably. Leave the full recipe open.
- In [sample 27](https://syntaxswine.github.io/mineral-globe/#poland/ions), the authors reconsider two Mg readings from p. 257, 22.7 and 27.1 g/L, as secondary on p. 259. An irregular inclusion in clear halite gives 21.1 g/L. The accepted primary determinations are 42.6 and 46.8 g/L. Sample 28 has a questioned sulfate result at 17.5 g/L and a separate secondary comparison on pp. 259–260.
- [The comparison](https://syntaxswine.github.io/mineral-globe/#poland/comparison) preserves the two different K summaries for the same five samples. The sample means average to 15.36 g/L with equal weights. That rounds to the Table 3 value of 15.4. Table 2 gives 15.5. We lack the unrounded data and weighting rule. The Solotvyno (7) entry attributed to Kityk and colleagues (1983) is an earlier compilation. The Wieliczka and Bochnia means are locality comparisons without individual working assignments.

[Ten growth observations](Vugg-Carpathian-growth.csv) include three orders. Sample 14 records chevron growth followed by dissolution and a series of nine rhythms followed by four more variable ones. The daily interpretation depends on modern analogues. No ion result is attributed to a specific band. The third sequence comes from the [Lubin district abstract, p. 1226](https://goldschmidtabstracts.info/2011/1226.pdf). It reports secondary inclusions in late cracks, pooling three mines. The abstract supplies no mine-specific ion results. Context and author interpretations remain separate from order.

### Reproduction

The [input register](Vugg-regional-sources.csv) contains paths under `poland/`, retrieval URLs and SHA-256 fingerprints. Live survey services change. Check the fingerprints before claiming an exact replay. From `source/occurrences`, [poland.py](source/occurrences/poland.py) and [solotvyno.py](source/occurrences/solotvyno.py) run within `python mines.py`. With the registered inputs restored, run `python poland_overlap.py` after producing the field register and before `node build.cjs` and `python public_release.py`.

Use `python check_workings.py` on the public release. With local input files, `python check_workings.py --sources` also invokes [the source checks](source/occurrences/check_poland.py) on original PDF identifiers, status and extraction columns, GIS areas and containment through GDAL, county links, map pixels and chemical entries. These tests check the transcriptions and calculations. The choice of printed symbols, geological relationships and field identities remains open to review.
