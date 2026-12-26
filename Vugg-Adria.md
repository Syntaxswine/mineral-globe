# Croatia’s extraction fields and the Ljubija laboratory record

Start with [Plovanija](https://syntaxswine.github.io/mineral-globe/#registers/adria/sites/HRE-151), [Barbati](https://syntaxswine.github.io/mineral-globe/#registers/adria/sites/HRE-803) or [Ljubija sample LJ 010/1](https://syntaxswine.github.io/mineral-globe/#registers/adria/fluids/A01). The Croatian and Bosnian investigations have separate sources. No Croatian field is offered as the location of a Bosnian sample.

## What is being counted in Croatia

The Croatian Ministry of Economy publishes [JISMS](https://registri.nipp.hr/izvori/523) and an [INSPIRE service](https://registri.nipp.hr/izvori/1850). This edition uses 26 December 2026 data. The [source register](Vugg-Adria-sources.csv) preserves request URLs, UTC retrieval times, file sizes and SHA-256 hashes. The services are live and can change.

| Population | Records | Map treatment |
| --- | ---: | --- |
| EP extraction fields | 738 | 673 mapped, 65 withheld |
| IP exploration areas | 93 | Search only |
| TEP requests for extraction fields | 27 | Search only |
| TIP exploration requests | 107 | Search only |
| MR.Mine simple features | 831 | Same EP and IP identifiers. No new pins |
| INSPIRE complex Mine records | 738 | Same EP identifiers. No new pins |
| INSPIRE Commodity records | 869 | One or more products per EP. No new pins |

[Field register](Vugg-Adria-sites.csv) · [Other applications and exploration](Vugg-Adria-limits.csv) · [Full outlines and administrative intersections](Vugg-Adria-areas.csv) · [County review](Vugg-Adria-districts.csv)

Croatia goes from five references to 678, including two MRDS and three European entries. There is no national completeness estimate. Coal, historic workings and industrial stone are represented, but uncovered small workings, historic sites outside surviving rights and changes of operator still need district surveys. These are registry fields. Even an operating label does not establish production. Among the 673, the ministry’s MR labels are operating for 279, closed for 293, care and maintenance for 55 and not operating for 46. Three candidate field markers also fall inside the global land footprints in the [separate screen](Vugg-footprint-points.csv), HRE-21, HRE-360 and HRE-441. This test concerns location alone.

### From an identifier to a marker

1. Read WFS hits, both national GeoJSON exports and the five complex GML collections. Join by the numeric part of the feature ID within this snapshot. Order varies. Compare both CRS copies, EP/IP names, area, dates and polygons with simple MR. For EP follow Mine → MiningActivity → MineralOccurrence → Commodity, check reverse references, and compare the MiningFeatureOccurrence coordinates after reversing GML latitude and longitude. The complex service reports zero returned in its headers despite populated member sequences. Use the actual counts and independent hits query.
2. Retain `sirovina` (main), the complete `sirovine` list with its keys, and the INSPIRE vocabulary separately. The English map label translates the national classification. For instance, a silica sand field with the code fracSand is not evidence of a particular end use. Commodity records do not assign production quantities. Missing application lists stay empty. Eight invalid exploration or request shapes are flagged in the search-only table.
3. Use HTRS96 / Croatia TM (EPSG:3765) metres. Test the provided polygon against an independently parsed `tocke` vertex list including holes. Require topological equality. Compare projected area with reported hectares. The review threshold is the larger of 0.01 ha and 2% of the reported value, a screening choice rather than a legal tolerance. The [area file](Vugg-Adria-areas.csv) keeps full native MultiPolygon coordinates and mismatched lists. The globe uses a 0.3 m simplified preview.
4. Centre a maximum inscribed circle to 0.2 m tolerance in the largest component. Confirm containment in both national exports. The white dot in the preview is the candidate marker, never a portal or lab sampling station. For held fields this candidate remains off the globe. Edge clearance describes the polygon only.
5. Compare the point and the entire polygon with [DGU administrative units](https://geoportal.dgu.hr/services/atom/au/xml), 21 December 2026 edition. Interpret EPSG:3035 axis order northing then easting. The intersections file uses arrays of administrative level, national code, name, point coverage and area fraction. Compare point municipality and county codes against all listed JLS codes. The county review counts each field once, including a separate bucket for markers outside the checked counties. [Natural Earth exceptions](Vugg-point-review.csv) remain visible for eleven mapped fields, including seven without an interior hit on the generalized map.
6. Withhold all four sea salt areas, 47 area discrepancies, 15 divergent vertex lists, one missing list and nine municipal conflicts. Several checks fail on the same field. Barbati reports 534 ha, its polygon measures 5,375.29 ha, the separate vertex list differs and the candidate point is in Lika-Senj instead of the listed Zadar County. Request the original boundary decision before selecting a geometry.

The [overlap file](Vugg-Adria-overlaps.csv) contains 72 unordered pairs with more than one square metre in common, including 51 with both fields shown. Shares are directional. A former field can fit inside a later one or cover a different product. Compare dates and legal successors before assigning a shared operation ID.

## Who worked where

[Review all 32 USGS facilities](Vugg-Adria-facilities.csv) against the [34 Yearbook entries](Vugg-Yearbook.csv) from [USGS](https://doi.org/10.5066/P1KEQASH). Fourteen links cover 15 entries. Eighteen IDs are still unplaced. The first holder and any point test refer to the first candidate. Status, operator, material and location can disagree independently. No facility gets its own additional pin.

* The [Kamen directory](https://www.kamen.hr/en/kontakt/) prints seven quarry points. Assuming WGS84, six intersect just one field with matching company and supporting place and product evidence. [Korenići](https://syntaxswine.github.io/mineral-globe/#registers/adria/facilities/HRV0044) lands in Kanfanar-Sjever and the Kamen Plano address in Stara Kava. Do not transfer that link to other Plano operators. [Mironja](https://syntaxswine.github.io/mineral-globe/#registers/adria/facilities/HRV0043) falls 0.303 m outside Mironja II. Coordinate precision alone could matter. The county also disagrees. The record remains unplaced.
* [Holcim places Plovanija explicitly in Buje](https://www.holcim.hr/proizvodi-i-usluge/agregati/plovanija) and [Vranja in Istria](https://www.holcim.hr/proizvodi-i-usluge/agregati/vranja), consistent with the polygons and DGU. Preserve the USGS Varaždin label alongside these links. [Šumber](https://www.holcim.hr/proizvodi-i-usluge/agregati/sumber) has two fields according to the operator. [Očura](https://www.holcim.hr/proizvodi-i-usluge/agregati/ocura) has multiple candidates and a conflicting USGS county. Hold both operations.
* [Colas Mineral](https://colas.hr/en/colas-mineral) distinguishes the gravel pit at Hrastovljan from the limestone quarry at Puča. The latter accounts for two USGS entries. Keep the USGS wording as supplied.
* The national register supports the operator, field, locality and material matches for Rovinj, Kruševo, Međurače and Vrsine. In particular, USGS lists Kruševo inactive while MR labels it operating. The placement decides no status question.

## How far does a Ljubija leach take us?

Palinkaš and coauthors, [Geologia Croatica 69, 2016](https://doi.org/10.4154/gc.2016.02), Table 1, [printed p. 20](https://hrcak.srce.hr/file/229524#page=18) and [p. 21](https://hrcak.srce.hr/file/229524#page=19). Read [§4.2](https://hrcak.srce.hr/file/229524#page=7) for the Leoben bulk crush–leach method, ion chromatography for halogens and atomic absorption for cations. The table gives material-level measurements. A crushed separate may combine trapped fluids from more than one event or include solutes from the host. No value here calibrates a Vugg recipe.

* [39 rows](Vugg-Adria-fluids.csv) include 25 in the Adamuša block and 14 in the Žune-Dolinac block. Keep 35 listed mineral separates distinct from two dark limestone controls and the final two quartz rows, DZ 106 and DZ 107. Those quartz rows occur under the second heading but are absent from both §4.2 and §5.4 sample lists. Use local row keys, not unique sample numbers. [Z02](https://syntaxswine.github.io/mineral-globe/#registers/adria/fluids/Z02) and [Z05](https://syntaxswine.github.io/mineral-globe/#registers/adria/fluids/Z05) both read DZ 3/II but give sodium values 8,281 and 11,963. Neither was silently renamed.
* [429 analyte cells](Vugg-Adria-analytes.csv) span 11 columns. The parser uses PDF glyph coordinates and both block boundaries. It preserves 378 numbers, four censored entries and 47 blanks. It retains the printed meq/l and meg/l labels and the unusual charge on the nitrate column. These are transcriptions, not endorsements of the notation. Keep decimal commas and less-than signs intact. Row order and printed column numbers locate blanks that disappear from linear text.
* [149 paired tests](Vugg-Adria-unitcheck.csv) compare 39 each of Na, Cl and Ca and 32 Br pairs with the four printed mol/l columns. Compare the first number divided by 22.99, 35.45, 40.078 or 79.904 respectively with the second. Allow half a unit in the last displayed place on each side, propagating the input tolerance through the divisor. All fit. As a separate hypothesis interpret the left headings as meq/L, including reading meg/l as meq/L. Then divide by 1,000 for the monovalent ions and by 2,000 for calcium. None fit. For LJ 010/1 the printed sodium numbers are 7,481 and 325. Division by 22.99 gives 325.4, while 7,481 meq/L would give 7.481 mol/L. The discrepancy is demonstrable. The actual concentration scale and dilution cannot be recovered from that arithmetic alone. Request the original aliquot units, blank corrections, dilution factors and formula sheet. No numerical rescaling is applied to the published analyte data.
* [Eight thermal descriptions](Vugg-Adria-thermal.csv) are unpaired population intervals from §5.2, not measurements on the same samples as the leaches. Light-band primary siderite spans 14.1–16.0 wt% NaCl equivalent versus 5.7–6.7 in vein spar. The [fluorite discussion](https://hrcak.srce.hr/file/229524#page=15) gives Type IV as 5.1–33.4 and later 0.4–5 wt% over the same homogenization interval. Possible subsetting and leakage remain unresolved. Neither interval substitutes for trapping temperature or for a measured fluid recipe.
* [Fourteen growth observations](Vugg-Adria-growth.csv) include district context from [Strmić Palinkaš, Spangenberg and Palinkaš, PDF p. 4](https://gfz.hr/~sabistrmic/Ljubija_MD.pdf#page=4) and the 2016 study. The [Fig. 8B caption](https://hrcak.srce.hr/file/229524#page=8) puts sulphides before quartz, allowing missing phases. [Section 5.2](https://hrcak.srce.hr/file/229524#page=11) puts the investigated Adamuša cavity quartz before sulphides. Keep both accounts until a section or specimen key identifies which generation and void each describes. The Vidrenjak reference is secondary. No raw order edges have been added to the pooled association graph from these observations.

### Rechecking this edition

The [field compiler](source/occurrences/adria.py) and [paper reader](source/occurrences/adria_studies.py) run from the occurrence source directory. The latter uses PDFium character boxes in the fixed source edition. Text receipts use the Python string offset on the normalized PDF page, stripped of U+0002 and with whitespace collapsed, hashed as UTF-8. The [replay](source/occurrences/check_adria.py) checks the public payload, every CSV digest, projected points, polygon intersections, facilities and analytical cells. The full local command is `python check_workings.py --sources`. It also rebuilds the DGU intersection cache from the source ZIP. Historical inputs for the rest of the globe are required for that full command.

For a focused check, use [the 43-file manifest](Vugg-Adria-sources.csv) to populate an ignored `adria43` directory under `source/occurrences`, with a file for each matching download and adjacent `.url` and `.time` files containing its listed URL and retrieval time. Verify SHA-256 before replay. Keep replacements from live services as separate editions. A mismatch cannot verify this version. With Python, lxml, Shapely 2.2, NumPy, pyproj and pypdfium2 available, compare the following output against the CSV files. No game files are needed.

```python
import csv
import adria, adria_studies as lab
csv.field_size_limit(16_000_000)
base = adria.assemble(refresh=True)
all_rows = lab.datasets({k: lab.clean(v) for k, v in base.items()})
for name, rows in all_rows.items():
    assert rows == adria.tab(f"Vugg-Adria-{name}.csv"), name
```

The full area CSV contains large JSON fields. Increase the CSV reader limit before opening it. The archived references are a guide to the sources, not a mirror of all operator pages, journal PDFs or personal details in register downloads.
