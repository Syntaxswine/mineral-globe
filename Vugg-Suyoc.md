# The Philippines · which point belongs to a mine?

[Explore the Philippine archive](https://syntaxswine.github.io/mineral-globe/#phwork) or go straight to [Biga](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/towns/0702251004), [Taganito](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/projects/PHX-3) or [Suyoc quartz](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/thermal/Q7).

The original archive added 211 map references. The [Caraga review](Vugg-Hinatuan.md) brings the Philippine supplement to 264. A survey symbol, a point inside a named community and a mining agreement can describe the same operation. **The number of distinct mines remains unknown.** Keep the [country baseline](Vugg-country-coverage.csv) separate. Eight lists contribute 268 Philippine records, 231 with positions.

## Where an old province name helps

The [Mines and Geosciences Bureau](https://controlmap.mgb.gov.ph/arcgis/rest/services/GeospatialDataInventory_Public) returned [655 metallic and 52 nonmetallic records](Vugg-Suyoc-resources.csv). The public layers give 321 prospects, 291 explored resources and [95 operating or stopped entries](Vugg-Suyoc-working.csv). We matched the object IDs to each layer’s complete ID response. National completeness and the observation dates are unknown.

Feature replies omitted geometry and the metallic GeoJSON returned null geometry. For each of the 95 entries we queried the public point layer for its extent by OBJECTID. In EPSG 4326 each minimum equalled its maximum on both axes. We projected those coordinates to Web Mercator and compared ten grouped envelopes to separate server queries in EPSG 3857. Every bound agreed within 0.015 m. This checks the conversion and grouping. It cannot establish field accuracy.

We checked all 42,026 feature codes and labels against the corresponding CSVs in [v1.0.1 of the PSGC release](https://github.com/faeldon/philippines-psgc-shapefiles/releases/tag/v1.0.1). The files combine third-quarter 2026 Philippine Statistics Authority codes with PSA/NAMRIA boundaries distributed by OCHA on 6 November 2023 under [CC BY-IGO 3.0](https://creativecommons.org/licenses/by/3.0/igo/). We used the standard barangay layer in EPSG 32651 and required one valid containing polygon for each symbol. A barangay is a local administrative unit.

Of the [94 plotted symbols](https://syntaxswine.github.io/mineral-globe/#phmet), 74 agree on province, eight use equivalent names and 12 fit older boundaries or names.

- [RA 9355 §2](https://lawphil.net/statutes/repacts/ra2006/ra_9355_2006.html) places Loreto, Basilisa and Cagdianao in Dinagat Islands, formerly in Surigao del Norte. [RA 7878 §2](https://lawphil.net/statutes/repacts/ra1995/ra_7878_1995.html) accounts for Pasil in the division of Kalinga-Apayao.
- [RA 7228 §1](https://lawphil.net/statutes/repacts/ra1992/ra_7228_1992.html) places Kiamba in Sarangani and prints *Maasin*. [M459](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M459) lies in Kablacan. [RA 5866 §1](https://lawphil.net/statutes/repacts/ra1969/ra_5866_1969.html) explicitly joins Kablacan to *Maasim* under South Cotabato, the province in the survey.
- [M42](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M42), M44 and M45 say Davao. [RA 6430](https://lawphil.net/statutes/repacts/ra1972/ra_6430_1972.html) applied that name to Davao del Norte. [RA 8470](https://lawphil.net/statutes/repacts/ra1998/ra_8470_1998.html) includes New Bataan and Maragusan in Compostela Valley, renamed Davao de Oro under [RA 11297](https://lawphil.net/statutes/repacts/ra2019/ra_11297_2019.html). These names fit the positions without dating the entries.

No coordinates moved. The map separates [49 operating labels](https://syntaxswine.github.io/mineral-globe/#phop) and [45 stopped labels](https://syntaxswine.github.io/mineral-globe/#phstopped). [M479](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M479), a stopped iron entry for La Union, falls outside the polygons. Its coordinates remain in the table only.

## One barangay, three permits

The [Region VII directory for 2025](https://r7.mgb.gov.ph/wp-content/uploads/2026/10/DIRECTORY-OF-OPERATING-MINES-AND-QUARRIES-CY-2025.pdf) lists 147 entries for Cebu and 112 for Bohol. Its 211 producing and 48 nonproducing labels include processing. The [extract](Vugg-Suyoc-directory.csv) omits tax, contact, officer and contractor fields. Locate each entry by PDF page and one-based table band, counting the two header rows, or by top and bottom in points. R214–R216 preserve amendment text clipped after N.

We took the primary locality before any secondary plant address. Province and municipality must agree with the directory columns. We normalized case, punctuation and administrative prefixes. If two barangays appear together, both must resolve uniquely in that jurisdiction. Of 259 entries, 188 matched, including 12 naming two barangays. Another 42 have a municipality mismatch or list, 24 need spelling or subdivision review, four lack locality detail and one failed the province or format check.

Of [116 matched barangays](Vugg-Suyoc-localities.csv), two had processing permits alone. The [other 114](https://syntaxswine.github.io/mineral-globe/#phvii) have markers inside their largest polygon component. The marker represents a community. It cannot locate a quarry face. [98 communities](https://syntaxswine.github.io/mineral-globe/#phoutput) had a producing label outside the processing category. The [outlines](Vugg-Suyoc-outlines.json) simplify the administrative shapes by 12 m and the Taganito agreement by 4 m, rounded to metres for display.

At Biga, Toledo, [R13](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/directory/R13) lists copper under agreement 210 and R14 lists copper, gold and silver under 264. The directory gives effectivity on 28 April 2005 and 9 July 2008. The [bureau’s company profile](https://r7.mgb.gov.ph/carmen-copper-corporation/) reports approval on 25 November 2005 and 10 December 2008. Both fields matter. The [2022 sales sheet](https://r7.mgb.gov.ph/wp-content/uploads/2023/07/2022-Metallic-Mineral-Sales-By-Contractor.pdf) places 264 at Don Andreas Soriano and 210 at Biga. R198 adds a separate sand and gravel permit at Biga, marked nonproducing. These documents cannot locate the Carmen and Lutopan workings individually.

## Can a project place a yearbook entry?

The [USGS facility tables](https://doi.org/10.5066/P1KEQASH) contribute [104 Philippine commodity entries](Vugg-Yearbook.csv) across [84 facility IDs](Vugg-Suyoc-yearbook.csv). Thirteen already have core positions. Of the 71 remaining, the [follow-up review](Vugg-Hinatuan.md) now identifies one mine site, two agreement matches, five operations, twelve related leads and 51 open cases. [Three mapped references](https://syntaxswine.github.io/mineral-globe/#phprojects) illustrate the distinction.

- **Lepanto.** The [prospectus, PDF 56](https://www.lepantomining.com/_files/ugd/d6dc2e_90d664f498f64849b35054ecffa95e98.pdf#page=56) gives latitude 16°50′15″ and longitude 120°47′45″. Assuming north, east and WGS84 places [PHL0036](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/yearbook/PHL0036) in Palasaan, Mankayan. The [2017 report, PDF 16–17](https://www.lepantomining.com/_files/ugd/d6dc2e_9b9df34473264895bc6f8286c8bed7d6.pdf#page=16) prints “south” for longitude. East is an explicit trial. Victoria retains its own identity.
- **Masbate.** The [technical report, PDF 41](https://s204.q4cdn.com/324791784/files/doc_downloads/2025/10/22/Masbate-Technical-Report-December-31-2016.pdf#page=41) gives whole minutes. The project reference lies 1.0555 km from IPP-PHL003, already linked to PHL0044. PHL0045 identifies a plant.
- **Taganito.** Object 507 was the only agreement returned by the approved-tenement query. That says little about national coverage. Its [fields](Vugg-Suyoc-agreement.csv) give 4,862.71 ha, July 2008–2033 and an iron, gold, silver and associated minerals description. Two Shapely repairs of a self-touching ring yielded the same polygon, 4,862.1581 ha on WGS84. [Nickel Asia’s 2024 report](https://nickelasia.com/assets/documents/NAC-17-A-Annual-Report-2024.pdf#page=53) gives 4,863 ha, a June 2009 grant and 2034 expiry (PDF 53 and 16). PDF 69 reports 8.6 million wet metric tonnes of saprolite and limonite in 2024. The agreement links to PHL0033 at agreement scale only. The HPAL facility is separate (PDF 10).

The [nearest comparisons](Vugg-Suyoc-comparison.csv) screen the [three projects](Vugg-Suyoc-projects.csv) and 94 survey symbols against 289 core positions within 115–129° E and 3–22° N, excluding endpoints. The one-based position index includes alternate coordinates. Five survey symbols fall within 1 km of an existing reference. Distances use a sphere of radius 6,371.0088 km. No records merge on distance.

### Five symbols produce six short-distance matches

The [candidate table](Vugg-Suyoc-neighbours.csv) retains every core reference within 1 km, plus ASI-1275 as a named comparison. Each of the seven pairs shares a barangay in this boundary edition. Even that stronger condition leaves two candidates for one survey point.

| Survey label | Neighbour and separation | What remains open |
| --- | --- | --- |
| [M189](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M189) | Insular Chromite at 0.9478 km | Chromium and a past-production label agree. The survey gives no operator. |
| [M246](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M246) | Irahuan Venture/Macasset/Peak at 0.7300 km | A historical plan would help separate the Bacungan workings. |
| [M247](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M247) | Palawan Consolidated at 0.3391 km and Irahuan at 0.3850 km | Just 45.9 m separates the two distance estimates. Neither carries an accuracy guarantee. |
| [M621](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M621) | Hinatuan at 0.9267 km and Tagana-an Nickel Project at 1.2402 km | Both named references and the survey point fall in San Jose, City of Surigao. |
| [M623](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M623) | South Dinagat Project at 0.4313 km | Both points fall in Talisay. A project name alone cannot establish the working. |

**M621 now has a [signed parcel check](Vugg-Hinatuan.md).** [Nickel Asia, PDF 52](https://nickelasia.com/assets/documents/NAC-17-A-Annual-Report-2024.pdf#page=52) names Talavera, Tagana-an, on Hinatuan Island for the 774 ha agreement. [PDF 15](https://nickelasia.com/assets/documents/NAC-17-A-Annual-Report-2024.pdf#page=15) prints 246-2007-XII-SMR while PDF 52 prints 246-2007-XIII. The survey symbol, Hinatuan production reference and Tagana-an project reference lie approximately 3.30, 3.13 and 2.19 km respectively from the nearest edge of the mapped Talavera polygon (1606725012, EPSG 32651). A disagreement with that boundary could also reflect mapping or jurisdiction history. [PHL0079](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/yearbook/PHL0079) now has an agreement match. The municipal discrepancy remains open. None of the three points was moved.

## Which vein preserves a temperature–salinity trend?

[Soberano et al. (2021)](https://doi.org/10.1016/j.oregeorev.2021.104035) identify primary inclusions in quartz from three Suyoc vein types. The [accepted manuscript](https://eprints.gla.ac.uk/233883/2/233883.pdf#page=60) describes LINKAM 10002L measurements on PDF 10–11 and classification on PDF 15–16. The [56 readings](Vugg-Suyoc-thermal.csv) retain Table 2 row, panel, printed precision and PDF coordinates. Q7 means quartz column group, row 7. Adjacent panels have independent rows.

Using the magnitude θ of final ice melting depression in °C, the paper’s Bodnar conversion gives 1.78θ − 0.0442θ² + 0.000557θ³. All 56 values reproduce at one decimal place in wt% NaCl equivalent, including S23 (−0.80 °C, printed 1.40). This is an equivalent salinity. Individual dissolved ion concentrations remain unknown.

Select a reading from the list to omit that row from the correlation between homogenization temperature and printed salinity. The [calculations](Vugg-Suyoc-contrast.csv) also include Spearman ranks with averaged ties. The last column counts observations in the authors’ reported modal bands, including both endpoints.

| Vein | Pearson r | Range after omitting any one row | In modal band |
| --- | ---: | ---: | ---: |
| [Quartz](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/thermal/Q7) | 0.47459 | 0.43567 to 0.52740 | 8/15 |
| [Quartz–sulfide](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/thermal/S5) | 0.10908 | −0.04788 to 0.27709 | 4/23 |
| [Quartz–carbonate](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/thermal/C18) | −0.05022 | −0.27568 to 0.25837 | 8/18 |

Only the quartz group keeps its sign throughout. This sensitivity check supports the authors’ distinction in Figure 9. It cannot by itself establish their proposed dilution by meteoric water (PDF 18, lines 402–404). The ranges measure sensitivity to one omission. They have no confidence level.

[Table 3](Vugg-Suyoc-isotopes.csv) gives one inclusion-water δD per group, −65, −66 and −63‰ relative to SMOW. Quartz separates were heated above 700 °C in vacuum and the released fluids analyzed for hydrogen isotopes by VG Optima (PDF 12, 61). Those bulk measurements cannot be assigned to individual Table 2 rows. The oxygen values for quartz are measured and those for water calculated. Pyrite sulfur uses VCDT.

The [12 growth observations](Vugg-Suyoc-growth.csv) keep nine local order relations separate from three textures with no assigned order. In the [Elizabeth tunnel](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/growth/E2), a quartz–carbonate vein cuts a quartz–sulfide vein (PDF 13 and Figure 4d). That crossing leaves the position of the quartz-only population open. At Victoria, PDF 36 of the 2017 report gives early quartz → carbonate → later quartz → gypsum. PDF 37 and the prospectus PDF 63 repeat the same thermal evidence. The combined maximum of 227.8 °C exceeds both reported host maxima (218.0 °C in quartz and 227.5 °C in sphalerite). The original readings are needed to settle the difference.

## Replay

Run from [source/occurrences](source/occurrences) with the public mine parts present. The [source register](Vugg-Suyoc-sources.csv) contains 140 exact requests, sizes and SHA-256 digests. Replay also requires the [new Caraga cache](Vugg-Hinatuan.md#replay-and-limits). For the original cache place matching originals under `atlas36/ph45/` by filename, with each URL stored alongside in `filename.url`. Live endpoints can change. Compare digests first. The [47 page digests](Vugg-Suyoc-pages.csv) cover UTF-8 PyMuPDF text with whitespace collapsed.

```sh
python suyoc.py
node check_suyoc.cjs
node build.cjs --rebuild
node check_suyoc.cjs --browser
python suyoc.py --sources --poppler
```

Browser tests use Playwright. Original replay uses PyMuPDF, pyogrio, Shapely 2.1 or later, pyproj and Poppler’s pdftotext. The second PDF reader checks 168 thermal cells, 31 isotope-table numbers by row and column and 3,105 directory fields or groups. It joins three clipped amendment labels to the adjacent dates during comparison. [Code](source/occurrences/suyoc.py) and [interface tests](source/occurrences/check_suyoc.cjs) retain the checks. No simulator inputs change.
