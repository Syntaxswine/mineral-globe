# Lebanon · what a quarry outline can tell us

[Read the Basfour register](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/groups/1450) · [Compare Kfour](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/matches/DRQ-5) · [Map the possible localities](https://syntaxswine.github.io/mineral-globe/#lbzones) · [Explore the separate Qadisha Cave record](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/fluids/BQ-2-d)

Two mapped excavations near Mazraat Bsaffour have different volumes. Each figure occurs exactly once among 645 entries in the Lebanese Ministry of Environment annex. The matching entries sit together under **Basfour1**, code 1450, on PDF page 15. Together they account for the group's 6,811,358 m³. The same test at Kfour gives a much weaker result. A polygon and a row agree on volume but their areas differ by a factor of about 61.

## Follow a code through the ministry lists

The source is the [Ministry of Environment circular 6/1 of 5 December 2024](https://www.moe.gov.lb/getattachment/15ab821d-c772-4f34-a8d8-9be383b2169d/MEMO-6-1-DATE-05-12-2024-Environmental-guidelines-for-the-Management-of-war-rubble-with-annexes.pdf.aspx?lang=ar-LB). The first page describes the military geographic survey behind the rubble management guidance. The [2023 UNDP account](https://www.undp.org/lebanon/press-releases/ministry-environment-and-undp-publish-study-quarrying-sectors-dues-national-treasury-lebanon) describes a wider survey of over 1,230 quarries. The annex gives a partial view. It cannot establish how many workings exist in Lebanon, which remain open, who extracted material or where waste went.

1. [Printed lines](Vugg-Qadisha-lines.csv) retain eight fields per row, the printed code, PDF page, ordinal among data rows and top edge in points. Pages 3–18 have 788 different codes. The ownership lists on pp. 19–38 have 792 lines covering exactly the same codes. Page order changes.
2. [Parcel entries](Vugg-Qadisha-parcels.csv) carry the source land reference verbatim, including decimal strings and possible placeholders. There are 584 different strings among 645 rows. A repeated lot number across localities cannot identify a specific parcel. The 645 classifications include 226 gravel, 64 sand, 47 ornamental stone, 46 limestone and one rock quarry. Another 256 say multiple and five have the unexplained label “Average”.
3. [Group rows](Vugg-Qadisha-groups.csv) end each contiguous run. Every one has a bold label, an empty parcel field and a code one greater than the preceding parcel code. The 143 subtotals sum to 177,236,088 m³ once. In 138 groups, every parcel has a volume and the sum agrees. Five agree on numeric entries alone, leaving 26 unknown volumes. These are listed quantities, with no annual production rate inferred.
4. [Arsal 32](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/groups/414) occurs in both public and private lists. Compare codes 411–414 on pp. 7, 20 and 30. The 398,386 m³ subtotal enters once and the ownership conflict stays open. The only text difference across repeated codes is 1646 on p. 36, whose company name is clipped by two letters.
5. Parcel areas are absent in 103 entries. There are 105 complete agreements, 22 partial agreements, 14 absent area subtotals and two conflicts. At [Bizbina](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/groups/1515), the 16 rows sum to 47,380 m². The printed 4,041 equals the final three rows alone (350 + 775 + 2,916). A short summation range could explain it. At [Chekka](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/groups/1649), two limestone rows total 947,048 m² against 882,971 printed for the mixed group. Both values survive in each case.

## How much location evidence is there?

[Place decisions](Vugg-Qadisha-places.csv) use the place component and district of 67 distinct name/district combinations. Compare the Latin and Arabic forms in [candidate areas](Vugg-Qadisha-zones.csv). All 1,609 ADM3 features were checked against the corresponding workbook identifiers, names and parent codes. The shorter Danniyeh district label was reviewed separately. The [Council for Development and Reconstruction boundaries via HDX](https://data.humdata.org/dataset/cod-ab-lbn) are used under [CC BY-IGO 3.0](https://creativecommons.org/licenses/by/3.0/igo/). The globe simplifies rings at 18 m in UTM 36N, preserving topology, then returns to longitude and latitude rounded to six decimals. Each label belongs inside the largest original polygon part.

There are 137 groups with 58 possible cadastral localities. A locality outline gives the reader a place to look. It cannot locate a particular lot. Codes 895, 903, 1240, 1646, 1779 and 1888 lack a defensible area. At [903](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/groups/903), four entries say Aley and three say Chouf. At 1240 there are two plausible named areas. These groups remain readable off the map.

[Seven comparisons](Vugg-Qadisha-matches.csv) use the [AUB quarry layer](https://www.arcgis.com/home/item.html?id=316c53aa8abb40f58d31731e08ec5f2b). The response matches both earlier [Drin downloads](Vugg-Drin-sources.csv) byte for byte. Each gravel polygon has a unique matching parcel volume and its largest intersection is in the proposed locality. WGS84 geodesic area of the original geometry agrees within 2% for six. The common numbers may come from the same survey. These are links between records and supply no independent proof of ownership.

| AUB ID | Ministry code | Lot | What to check |
| --- | --- | --- | --- |
| DRQ-2 | 1449 | 23 | 94.064% of polygon area falls in Mazraat Bsaffour |
| DRQ-3 | 1448 | 22 | 98.819% falls there. DRQ-2 and DRQ-3 share a boundary |
| DRQ-5 | 1459 | 990 | Kfour, 334,760 m³ in both records. Polygon 1,378.4 m², listed area 84,300 m² |

[Intersection shares](Vugg-Qadisha-shares.csv) use unsimplified polygons. DRQ-2 and DRQ-3 touch along two lines with a combined geodesic length of 1,138.05 m. They share no area. The [old district comparison](Vugg-Drin-districts.csv) remains available. A cadastral plan with parcel identifiers and the survey's definition of area would test whether DRQ-5 traces only one part of the site. No shape has been enlarged or shifted.

The [USGS 2024 Yearbook, p. 6](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-lebanon.pdf#page=6) yields [five operator leads](Vugg-Qadisha-facilities.csv) already in the atlas. Kahaleh is listed in Baabda while the candidate lies in Aley. None has a confirmed link to these parcels. [Five existing gazetteer names](Vugg-Qadisha-names.csv) all fall outside the 58 selected zones. No core mine count changes.

## Water in the calcite at Qadisha Cave

[Inspect five water extracts](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/fluids/BQ-2-d) · [Try the four sample sets](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/means/unstarred) · [Trace the growth intervals](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/calcite/Q2-281)

This is a separate cave study. Nothing connects the cave water to the quarries. [Nehme et al., Quaternary Research 118, 180–194](https://doi.org/10.1017/qua.2023.24) give a [site](Vugg-Qadisha-cave.csv) at 34°14′38″ N, 36°02′11″ E and 1,720 m. The archived decimal coordinates lie 1.6 m away, consistent with rounding. The map uses the cave location. Individual sample positions inside the cave are unknown.

Page references use the [accepted manuscript at VUB](https://cris.vub.be/ws/portalfiles/portal/107029962/QUA_22_114_R2_2.pdf). The final typeset tables still need checking. Hydraulic crushing released inclusion water from five portions of Qad-2. The lab analyzed water vapor by cavity ring-down spectroscopy using a Picarro L2130i (p. 7). [Table 2 readings](Vugg-Qadisha-fluids.csv) agree between pp. 8 and 29. The water δ²H and δ¹⁸O values apply to pooled extracts. Tfi is an apparent temperature from calcite–water fractionation after Kim and O’Neil, with 1σ errors. No individual bubble temperatures, salinities, dissolved ions or simulator adjustments follow.

### Which three?

The caption on p. 8 flags yields below 0.5 µL/g. The discussion on p. 11 says three exceeded that threshold. BQ_2_d gives 0.29 µL / 0.58 g = 0.50 µL/g and has no star. If the inputs round to the nearest 0.01, the limiting ratios are 0.285 / 0.585 and 0.295 / 0.575. They straddle 0.5. This is a sensitivity calculation, independent of the laboratory precision statement for absolute volumes above 0.2 µL.

| Selection from Table 2 | Count | Mean δ¹⁸O (‰) | Mean δ²H (‰) |
| --- | ---: | ---: | ---: |
| Above the printed threshold | 2 | −7.345 | −43.010 |
| Unstarred | 3 | −6.83333 | −42.57333 |
| All A and B | 4 | −6.50750 | −41.82500 |
| All | 5 | −6.58200 | −37.35200 |

Among these [four arithmetic checks](Vugg-Qadisha-means.csv), only A plus B reproduces both one-decimal means on p. 9. That set includes the flagged BQ_2_a. The passage reporting averages and the later discussion may use different selections. Only unrounded laboratory quantities and the authors’ averaging sheet could settle the distinction. The star on EQ_1 also survives. Derived d-excess equals δ²H minus eight times δ¹⁸O.

### A growth gap can be longer than a growth episode

[NOAA NCEI study 40754](https://www.ncei.noaa.gov/access/paleo-search/study/40754), [Qad-1](https://www.ncei.noaa.gov/pub/data/paleo/speleothem/SISAL-v3/noaa_templates/Nehme2023-Qad_1.txt) and [Qad-2](https://www.ncei.noaa.gov/pub/data/paleo/speleothem/SISAL-v3/noaa_templates/Nehme2023-Qad_2.txt), accessed 2 January 2027. See [SISALv3](https://doi.org/10.25921/jajq-qg60) and [Kaushal et al., 2024](https://doi.org/10.5194/essd-16-1933-2024). Nehme et al. published online in 2023, with the journal issue in 2024.

The [calcite archive](Vugg-Qadisha-calcite.csv) gives 67 and 161 paired oxygen and carbon isotope measurements in ‰ VPDB. Page 7 mentions 230 samples. The deposited files yield 228 pairs. The difference is unexplained. [Four explicit hiatuses](Vugg-Qadisha-breaks.csv) split the series into six growth intervals. The nearest sampled ages differ from some modeled limits on p. 8. For D3 the authors give 7,016 to 5 years before 1950. The adjoining archive rows give 7,016.72 and 62.3 years. No line crosses a hiatus. Age windows link extracts to possible time intervals only. Zero overlap at the single approximate age of level E leaves the association unknown.

[Twenty U–Th rows](Vugg-Qadisha-dates.csv) align horizontally across pp. 27–28. Page 8 mentions 19 ages and singles out the off-axis Qad-stm1-00 result. Nineteen of the twenty rows match archive sample IDs, corrected ages and 2σ errors after removing the printed star. For those 19 rows, the archived ²³⁰Th/²³⁸U activity field is absent twice, agrees once, and differs from the paper by factors of 10 (eight), 1,000 (one) or 10,000 (seven). We leave the ratios as printed. Recalculating dates would require checking original reduction files.

[At 36 mm](https://syntaxswine.github.io/mineral-globe/#registers/qadisha/dates/T16), the paper lists Qad stm2-8.6 at 8,581 ± 36 years BP. Qad-2 line 126 instead lists Qad-stm2-9 at 9,431 ± 43 with its use flag set to no. Page 8 describes all Qad-2 ages as used. A shared depth cannot establish a common sample. The two IDs stay separate. No new chronology has been fitted.

## Replay

[Source register](Vugg-Qadisha-sources.csv) · [114 page hashes](Vugg-Qadisha-pages.csv) · [Extractor and checks](source/occurrences/qadisha.py) · [Browser tests](source/occurrences/check_qadisha.cjs)

From `source/occurrences`, run `python qadisha.py` to reconstruct the group arithmetic and compare the packed view with its public tables. Run `node check_qadisha.cjs` for all ten views, plot structure, links and filters. Add `--browser` with Playwright and Chromium installed to check the local HTML at phone and desktop widths.

For original-source replay, save the eleven files as their register keys under `atlas36/cross55/` with each exact URL in an adjacent `.url` file, e.g. `memo.pdf.url`. Check SHA-256 first. Services can change, including ZIP metadata. Keep changed sources separate. Install PyMuPDF at the version shown in the page register, openpyxl, Shapely 2.1, pyproj, lxml and Poppler's pdftotext. Run `python qadisha.py --sources --second`. Source PDFs stay with the publishers. The second government PDF is a comparator scan only.

PyMuPDF assigns glyphs to cells using the drawn grid. Poppler separately assigns words by column and baseline. The second pass compares 12,640 fields after spacing and Unicode normalization. For mixed-direction Arabic labels it checks character counts, leaving visual order to human review. It explicitly handles the two clipped letters in 1646. The second pass also checks both Table 2 copies and depth, ratio, age and error across the split Table 1. Circular page hashes use raw grayscale pixels at 72 dpi. Other page hashes use whitespace-normalized text. Archive line hashes use UTF-8 without the line ending. Geometry hashes use compact JSON, with original feature order retained.
