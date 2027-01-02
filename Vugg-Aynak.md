# Afghanistan · One mine, two longitudes

[Compare Buzmal](https://syntaxswine.github.io/mineral-globe/#registers/aynak/positions/R137) · [See a district conflict](https://syntaxswine.github.io/mineral-globe/#registers/aynak/facilities/11-17) · [Inspect the field observations](https://syntaxswine.github.io/mineral-globe/#ayfield) · [Test a fluid calculation](https://syntaxswine.github.io/mineral-globe/#registers/aynak/fluids/F10)

**Buzmal's two published points are 30,252 m apart.** The longitude column gives 69°50′ E. A note on the same line gives 69°30′ E. At latitude 35°28′35″ N the first point falls in Hesa-e-Awal, Panjsher. The other falls in Pul-e-Hesar, Baghlan. The district named for the emerald mine in the 2024 yearbook favors the first reading. It cannot identify a tunnel.

## Reading the register

[USGS Minerals Yearbook for 2024, Afghanistan](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-afghanistan.pdf#page=5), released August 2026, PDF 5–12, is the source of the [facilities ledger](Vugg-Aynak-facilities.csv). A key such as 5-28 means PDF page 5 and the 28th band in the ruled table. Count headings inside the grid. The ledger retains all six printed cells before expanding ditto marks. These can carry values across page boundaries. The top edge in PDF points and SHA-256 of the compact UTF-8 JSON array identify the source row.

| Unit of evidence | Count | Limit |
|---|---:|---|
| Facility lines | 233 | 105 mine lines, 114 quarry lines, 14 plant or mill lines |
| Extraction lines | 219 | Five chromium facilities occur on both metal-content and gross-weight bases |
| Distinct linked identifiers | 214 | Includes area and multi-mine descriptions |
| Existing core placements | 2 | Lalander and Daud Khil. 212 identifiers still lack a point in that register |
| Estimated capacity entries | 99 | Another 134 use NA. Capacity gives no production total |

Match on company, facility name and location against the Afghan rows of the [USGS facility inventory](https://doi.org/10.5066/P1KEQASH) preserved in the [globe register](Vugg-Yearbook.csv). The 2024 report supplies detail missing from the shorter register. It is a related source. Count it only once. Ignore punctuation and case, remove the inactive footnote from the district suffix, compare “Mine at” with “Mine in” and remove the Karimzai Group ownership suffix for comparison only. Each of the 219 extraction lines resolves to one identifier. Ten lines each have two indistinguishable entry candidates under their common identifier. Keep both entry IDs. The capacity basis comes only from the PDF. Five gold lines and a steel plant carry an inactive mark. An absent mark provides no guarantee of current activity.

**Do not sum shared capacities.** The C1 pair covers Butak and Buzmal together. C2 covers two Bareak Aab blocks and C3 covers two Helal Mining lines. For [Jegdalek](https://syntaxswine.github.io/mineral-globe/#registers/aynak/facilities/5-29) preserve the printed estimated 0 t. A value printed at that scale cannot disprove small-scale ruby recovery.

## Geography and open questions

[34 provinces](Vugg-Aynak-provinces.csv) · [457 districts](Vugg-Aynak-districts.csv) · [Simplified diagram boundaries](Vugg-Aynak-bounds.csv) · [Location comparisons](Vugg-Aynak-positions.csv)

The boundary edition is from [ARAZI and GSIA via HDX](https://data.humdata.org/dataset/cod-ab-afg), [CC BY-IGO 3.0](https://creativecommons.org/licenses/by/3.0/igo/). Tests use the original district geometries, including any holes. The diagrams show only simplified exteriors, with horizontal distances scaled by 0.83 for regional display. Color indicates report coverage, never a mining footprint. In a conflict the location field is gold and the alternative from the name is pink when identifiable.

- 62 lines match a district name within the province. Another 114 use spelling candidates. The remaining 57 include 26 unresolved district names, 22 with no explicit district label and nine disagreements between name and location. Inspect the [comparison code](source/occurrences/aynak.py) for every alias.
- The nine conflicts are in Nangarhar. Check 7-20 for a construction quarry, 11-17, 11-19, 11-26, 11-28, 12-05, 12-22 and 12-25 for talc mine records and 12-29 for processing. Conflict labels take priority even where an alternative district remains unlocated.
- Across the 67 districts with an uncontested line, 65 have a mine or quarry line. All eight provinces with zero lines remain visible. Seek original contracts, block plans and the geography used in the reporting year. Modern boundaries cannot settle older administrative assignments.

### From a name to a working

The [Orris and Bliss workbook](https://pubs.usgs.gov/of/2002/0110/of02-110.xls) gives historical references at limited precision. See the [existing decisions](Vugg-Afghanistan.csv), [source report](https://pubs.usgs.gov/of/2002/0110/pdf/of02-110.pdf) and [globe methods](Vugg-methods.md). Positions R96, R137, R341, R342, R651 and R84 retain the decimal field values. They create no additional points in this layer. Distances use the WGS 84 ellipsoid. Metre rounding is for replay.

**Buzmal.** Compare E137, F137 and N137 with the [1991 account, PDF 4–6](https://cms.gia.edu/dam/jcr%3A86a21be8-7615-40d2-a4c1-b7c70c07d8a4/SP91A2.pdf#page=4) and [USGS chapter 13A, PDF 22, Fig. 13A–18](https://pubs.usgs.gov/of/2011/1204/pdf/13A.pdf#page=22). A particularly useful archival lead appears on PDF 2 and 30 of that chapter. Samarin and Akkermantsev's 1977 report on the joint Afghan and Soviet work in 1975–76, Technoexport contract 55–184/17500, 166 pages, is the lead for 1:2,000 mapping at Buzmal and Khinj. The [redrafted regional compilation](https://doi.org/10.3133/ofr20201101) shares the contract number but derives from a different original map by Shadchinev and others. The detailed sheets remain outstanding.

**[Bakhud](https://syntaxswine.github.io/mineral-globe/#registers/aynak/positions/R96).** Compare the Oruzgan label in row 96 and the [2011 map, Fig. 18A–3](https://pubs.usgs.gov/of/2011/1204/pdf/18A.pdf#page=6) with [the 2016 account, PDF 3–4](https://pubs.usgs.gov/myb/vol3/2016/myb3-2016-afghanistan.pdf#page=3) and 2024 line 5-25. The coordinate lands in Neash, Kandahar, consistent with Nesh or Nish. Amania and the commodity agree across both yearbooks. The symbol covers a deposit with multiple zones. Seek the detailed 1976 exploration report by Avtonomov and colleagues cited on chapter 18A PDF 8.

**[Jegdalek](https://syntaxswine.github.io/mineral-globe/#registers/aynak/positions/J1).** [Bowersox et al., 2000, p. 111](https://www.gia.edu/dam/jcr%3Ada2302a2-0576-44cf-ac20-b0644d92c56d/Ruby-and-Sapphire-from-Jegdalek-Afghanistan.pdf#page=2) report a GPS survey in **1996**. The readable upper endpoint is 620 m from the rounded position at row 341. Row 341's comment uses 2000, the publication year. The lower endpoint prints 34°25′98″ N, 69°49′80″ E. Both seconds exceed 59. Neither carrying seconds nor recasting them as decimal minutes is justified. Row 342, 1,532 m from row 341, is mica. On PDF 1 the authors also mention Sar-e-Sang lapis, a lead to Sary-Sang row 651 and yearbook line 6-02.

The remaining three [field references](https://pubs.usgs.gov/of/2011/1204/pdf/02A.pdf#page=30) are a marble exposure, a vein observation without visible copper mineralization and a dike. PDF 30, 35 and 39 identify the stations. The GPS in Fig. 2A–28 does not locate the trench in Fig. 2A–29. The Logar deposit sketches in Figs. 2A–31 through 39 are a further avenue for matching historical workings.

## Two measurements from one core

[Waizy et al. (2026)](https://doi.org/10.3390/min16080844), *Minerals* 16, 844, [publisher PDF](https://mdpi-res.com/d_attachment/minerals/minerals-16-00844/article_deploy/minerals-16-00844.pdf), [XML](https://mdpi-res.com/d_attachment/minerals/minerals-16-00844/article_deploy/minerals-16-00844.xml) and [supplement](https://mdpi-res.com/d_attachment/minerals/minerals-16-00844/article_deploy/minerals-16-00844-s001.zip) underpin this section. The changes transcribe, rearrange and recalculate the reported data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Fluid.** Of [eight samples prepared](Vugg-Aynak-cores.csv), only 104-5, Central Aynak, 282 m, supplied usable secondary inclusions. PDF 10–11 describes Linkam THM600 microthermometry on doubly polished wafers at Brighton with a Nikon ECLIPSE E600. Figure 6 and Table 4, PDF 16–17, support [17 observations](Vugg-Aynak-fluids.csv). The row key is the data ordinal. XML tr counts the header too. Keep all 28 question marks across the five quantitative columns as undetermined. F13–F17 share a trail. The authors could not reliably separate later populations. A depth alone does not geolocate the core. The 17 liquid–vapour homogenization temperatures of 156–296 °C do not give primary deposition temperatures.

Four printed ice-derived values span **11.7–20.8** wt% NaCl equivalent. Eleven rows reporting halite dissolution give **32.1–47.4**. The latter is the interval highlighted in the discussion. Both groups refer to sample 104-5. F08 and F09 list dissolution temperatures despite a phase code without Sh. All eleven dissolution entries report a lower liquid–vapour temperature than the dissolution temperature or threshold. The paper warns about this ordering and mixed chlorides. Treat these values as approximate equivalents.

Recalculate using the table's dissolution field where populated, otherwise the negative of the ice temperature if the paper supplies a salinity. Leave F02 and F16 uncalculated. In the following expressions d is ice depression in °C and g is the halite dissolution temperature in °C divided by 100. See PDF 18–19, equations 1–2.

```
ice      1.78d − 0.0442d² + 0.000557d³
halite   26.242 + 0.4928g + 1.42g² − 0.223g³ + 0.04129g⁴
         + 0.006295g⁵ − 0.001967g⁶ + 0.0001112g⁷
```

Twelve match at one decimal from numerical inputs. Three require a separate explanation.

| Reading | Printed input | Printed wt% | Calculation | Interpretation |
|---|---:|---:|---:|---|
| [F05](https://syntaxswine.github.io/mineral-globe/#registers/aynak/fluids/F05) | −13.5 °C | 17.5 | 17.34498 | Varying the melt temperature by ±0.2 °C allows the printed value |
| [F10](https://syntaxswine.github.io/mineral-globe/#registers/aynak/fluids/F10) | −17.5 °C | 20.8 | 20.59892 | The upper test value is 20.74728, just shy of the 20.75 rounding boundary |
| [F12](https://syntaxswine.github.io/mineral-globe/#registers/aynak/fluids/F12) | >400 °C | 47.4 | 47.443 at 400 °C | The inclusion decrepitated. Evaluating the limit cannot recover the true dissolution temperature |

The sensitivity columns vary the printed temperature alone by the typical instrumental precision stated on PDF 11, ±0.2 °C for cooling and ±1 °C for heating. They omit reporting resolution, compositional effects and uncertainty of the equations. The F10 difference is small enough that extra rounding may matter. Retain both values until a laboratory sheet resolves it. No treatment establishes a complete precursor recipe.

**Solid.** [Sample 104-5](https://syntaxswine.github.io/mineral-globe/#registers/aynak/assays/M05) also has a chalcopyrite separate, Table 1, PDF 9. In the workbook, sheet b row 41 (D-104-5) gives the digest readout, sheet c row 10 the metal proportions. Table 3a XML row 7 gives 49.36% Fe and 50.20% Cu **among normalized metals**. These percentages cannot be used as dissolved concentrations in the 17 inclusions.

The [36 assay links](Vugg-Aynak-assays.csv) match all 11 printed metal fields to exactly one sheet c row each. Matching uses half a unit in the last printed digit and respects less-than limits. The same row's sample key identifies the sheet b run with case preserved. The [468 metal entries](Vugg-Aynak-metals.csv) retain raw digest ppb, RSD, values used, cell addresses and the 13-metal normalization including Sb and Tl. Divide the sum of these ppb values by 1,000 to check sheet c column Q in ppm. Divide each adopted value by the ppb sum and multiply by 100 to reproduce AL–AX. Eleven readings recorded as <0.000 in b become 0.001 in c. The audit retains both. Reproducing the arithmetic does not endorse imputing a concentration.

Six paper labels differ from sheet c column AJ, ranging from punctuation to suffix conflicts. For [M30](https://syntaxswine.github.io/mineral-globe/#registers/aynak/assays/M30), the paper says 281-2-S2, AJ18 says 281-2-S1 and E12 of sheet b says D-281-2. AJ17 also says 281-2-S1. The numerical match distinguishes the rows but cannot recover the specimen label. Search the original preparation log.

### What grew first?

[Thirteen texture and event readings](Vugg-Aynak-growth.csv) retain the authors’ alternatives. Compare [Waizy et al., International Geology Review](https://doi.org/10.1080/00206814.2020.1824129), [PDF 11–12, Figs. 7–8](https://eprints.gla.ac.uk/223945/1/223945.pdf#page=11), with the 2026 Fig. 4 caption, which identifies reused images. Do not count reused views as independent observations. In 301-3 exsolution is proposed in one field of view and partial replacement in another. In 3901-1 separate observations record a barite inclusion and a pyrite overgrowth. No single ordering covers the whole deposit.

## Verification

The [source register](Vugg-Aynak-sources.csv) contains 15 retrieval URLs, byte counts and SHA-256 hashes. [Page hashes](Vugg-Aynak-pages.csv) cover 292 PDF pages after splitting and rejoining whitespace with single spaces. Text fingerprints do not authenticate figure interpretation. The workbook member has its own hash. The [embedded tables](Vugg-Aynak.json) and CSVs are listed under `aynak_audits` in [provenance](provenance.json). No external PDF or original workbook is bundled.

From `source/occurrences`, run `python aynak.py` for public checks and `node check_aynak.cjs` to render every record in memory. Add `--browser` to the Node command for offline phone and desktop navigation. For full source replay restore the originals by key under `atlas36/af53`, each with an adjacent `.url` file. Use the previous Afghan and yearbook tables at this revision. Run `python aynak.py --sources --poppler` with PyMuPDF, lxml, openpyxl, xlrd, Shapely, pyproj and Poppler's pdftotext installed. The second reader compares 1,398 printed facility cells in the same ruled bands, all 17 fluid sequences and the 36 sequences of 11 metal fields. Keep `--write` for deliberate reviewed regeneration.

[Reader and checks](source/occurrences/aynak.py) · [Globe views](source/occurrences/aynak.js) · [Navigation tests](source/occurrences/check_aynak.cjs)
