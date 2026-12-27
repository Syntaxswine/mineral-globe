# Where did the quarry go?

[Open Merching on the globe](https://syntaxswine.github.io/mineral-globe/#registers/erz/workings/BAY-7731AG015076). This Bavarian gravel and sand site is marked inactive in 2022. Pick an area in the drawing. Two shapes carry the class *Wasser* and three carry *Verfüllung* (backfill). The union of the water shapes measures 132.482 ha in the projected grid and covers the registry point. That tells us what the survey mapped. The shapes alone cannot tell us how much of a former pit filled, when water arrived, how deep it is or whether it connects to an aquifer.

## Germany · 27 December 2026

[All 13,074 decisions](Vugg-Erz-workings.csv) include the original or derived projected reference, coordinate system, register name, interpreted and source materials, status and location check. A blank `site` means no globe marker. These are records from different times. A company, concession, excavation, associated plant and later restoration project can describe different parts of one operation.

| Register | Read | Mapped | Held | Location evidence |
|---|---:|---:|---:|---|
| [Bavaria](https://www.lfu.bayern.de/gdi/daten/geologie/rohstoff_gewinnungsstellen/rohstoff_gewinnungsstellen_gpkg.zip) | 12,177 | 12,158 | 19 | GeoPackage site reference and image year |
| [Saxony](https://luis.sachsen.de/arcgis/rest/services/geologie/rohstoffe/MapServer/11) | 262 | 258 | 4 | Extraction register, operating or periodically operating |
| [Brandenburg](https://inspire.brandenburg.de/services/bergbau_wfs?SERVICE=WFS&REQUEST=GetCapabilities) | 242 | 215 | 27 | Registered facilities including 14 named remediation areas |
| [Kleve, Viersen and Wesel](https://geoservices.krzn.de/security-proxy/services/wfs_verb_abgrabung?Service=WFS&Version=1.1.0&Request=GetCapabilities) | 393 | 363 | 30 | Interior points of valid operating or completed extraction polygons |
| Total | 13,074 | 12,994 | 80 | Four collections with incomplete and overlapping coverage |

The [country register](Vugg-country-coverage.csv) now has 13,142 German records by source label. Seventy-four of Germany’s 76 Yearbook facilities still lack a reviewed placement. Other states and underground or older sites remain priorities. Germany has no reliable denominator here.

### Reading a Bavarian drawing

Datenquelle: [Bayerisches Landesamt für Umwelt, www.lfu.bayern.de](https://www.lfu.bayern.de) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the documentation PDF and XML in `by.zip`. Status describes the last aerial image. The image years in this extract range from 2014 through 2025. Three planned references, 13 exposure, disposal or construction records and three further state conflicts are held.

1. Join `rohstoff_gwst_ag.objektid` to `bis_id` in `rohstoff_gwst_gwfl` and `rohstoff_gwst_gwfl_umriss`. Keep site ID and original feature IDs. Every dated part agrees with its site year.
2. [30,642 parts](Vugg-Erz-land.csv) include 3,577 water, 9,603 backfill, 13,771 inactive, 932 extraction, 1,913 stockpile or spoil, 444 facility and 402 unspecified. The [site checks](Vugg-Erz-surfaces.csv) cover held records too. A site with no parts has unknown water coverage. Of the **mapped** sites, 1,317 have water and 701 have water covering the point. Of **all** sites, those counts are 1,320 and 703.
3. Measure each original polygon and union only water parts of the same ID before measuring combined water area. Use EPSG:25832 grid metres and divide m² by 10,000. Point coverage includes a boundary. A zero means no recorded water class for a site with parts. It cannot establish dry conditions. Avoid summing across sites.
4. Keep the 12,162 overview polygons separate. There are 15 references without an overview, 16 without parts and 336 points outside their corresponding overview. Retain the source point. The drawing fits all features and the point, simplifies at one part in 480 of the larger dimension and rounds to a 250-unit grid. Thin shapes can disappear. Measurements precede simplification. Shape hashes use little-endian 2D WKB in source order.
5. Of the 267 additions with no translated product field, 48 fall in Bavaria. Descriptive site names can identify prospective materials. They do not fill blank product columns automatically.

### Resolving an operation

[Sächsisches Landesamt für Umwelt, Landwirtschaft und Geologie](https://www.luis.sachsen.de/ida.html) · [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0). Layer 11 ID and name, site number, commodity class and location were compared across MapServer, FeatureServer and WFS representations. These are delivery checks on the same register. Three preparation sites and one long-term priority area were held.

[Two Yearbook links and three unresolved facilities](Vugg-Erz-links.csv) retain seven USGS entries. [Stephan Schmidt’s account](https://www.schmidt-tone.de/unternehmensgruppe/unsere-unternehmungen) identifies Wiesa-Thonberg, distinguishes neighboring Cunnersdorf by firing color and gives the Hasenberg address. Compare [Wiesa](https://syntaxswine.github.io/mineral-globe/#registers/erz/links/FAC_DEU0096_01) with registry numbers 8541 and 8540. USGS also names Westerwald and gives the group rather than the registered company. Treat both links as reviewed operation references. Avoid interpreting them as corporate equivalence or a pit survey.

[© Landesamt für Bergbau, Geologie und Rohstoffe Brandenburg](https://geo.brandenburg.de/karten/htdocs/2020_Betriebspl%C3%A4ne_Erl%C3%A4uterungen.pdf) · [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0). Omit 25 nonqualifying facilities, one unconfirmed copper project and one further state conflict. Preserve three duplicate station codes (m032, s057 and p030). The 14 remediation references have no assigned product.

* [366 plans](Vugg-Erz-plans.csv) comprise 138 main, 83 framework and 145 closure polygons. Match exact station number before testing containment in EPSG:25833. For 258 plans the registered point lies inside, for 100 it lies outside and eight have no match. A plan grants no new point or inferred production date here.
* [443 historical mining areas](Vugg-Erz-historic.csv) retain local codes, grouped names, working periods and notes. Eighteen strictly contain one or more modern register points including [Plessa-Lauch](https://syntaxswine.github.io/mineral-globe/#registers/erz/historic/altber.108). Neither containment nor a shared name establishes continuity. Grouped years cannot be assigned to individual pits.

KRZN · Kreise Kleve, Viersen and Wesel · [dl-de/zero-2-0](https://www.govdata.de/dl-de/zero-2-0). Twelve WFS requests include empty layers. Of 393 polygons, 26 have application or approval status only and four operating records have invalid geometry. Interior references for mapped areas identify neither entrance nor working face. Of 205 without translated commodities, 33 retain KT or SU pending an authoritative key. The remainder are blank.

The **Possible related facility** filter flags six Wesel areas (WI2575, WI1698, WA1469, WA1472, WA1496 and WA2107 under KRN) and LBG-893 in Brandenburg. Names suggest plant, disposal or storage uses. The agencies include them in extraction or operating registers. Count them only as register evidence pending historical plans.

### Map scale and provenance

German administrative overlay derived from [VG250](https://daten.gdz.bkg.bund.de/produkte/vg/vg250_ebenen_0101/aktuell/vg250_01-01.utm32s.shape.ebenen.zip) · [© BKG (2026)](https://www.bkg.bund.de) · [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0) · [Datenquellen](https://sgx.geodatenzentrum.de/web_public/gdz/datenquellen/datenquellen_vg_nuts.pdf). Transform eastern references from EPSG:25833 to 25832 and require one matching VG250_LAN state interior. Four Bavarian references fall in Baden-Württemberg and three Brandenburg references fall in Berlin. Three already fail other tests. Ten accepted records disagree with Natural Earth at the national border (eight Austria, one Czechia, one Poland). See the [global review](Vugg-point-review.csv). No position was snapped.

Datenquelle: KOR250 (WMS), (c) BGR, Hannover, 2020. [BGR explains](https://services.bgr.de/agswa/rest/services/rohstoffe/kor250/MapServer?f=pjson) that the symbols can identify headquarters. [Page counts and object IDs](Vugg-Erz-sheets.csv) trace 4,026 single and 275 clustered symbols on 48 sheets dated 1989–2024. Group by sheet, edition, query page and symbol class. The attribute responses lacked point geometries. No geocoding or new markers. Follow up via state surveys. [GeoRutter](https://georutter.org/de/mines-and-quarries/) helped locate services. Register positions and decisions use agency data.

## What can be recovered from a trapped fluid?

These are separate studies in the [analytical registers](https://syntaxswine.github.io/mineral-globe/#registers/erz/fluorite). No new mine coordinates, simulator assignments or network edges follow from them.

* [A. A. Redina, 2024](https://www.igm.nsc.ru/images/diss/loadfiles_dzubenko/redina/dis-Redina.pdf#page=83) · [15 fluorite groups](Vugg-Erz-fluorite.csv) in Tables 10 and 11 comprising reported counts of 70 in Mongolia and 78 in western Transbaikalia. Count data columns from the left, omitting the label column. Retain CF, VL and VLS as printed, with the author’s primary, pseudosecondary and secondary classifications. Compare Raman spectra and descriptions on PDF pp. 76–81 and 84–89. Te and Tm in Table 10 have negative headings. Values preserve endpoint order with signs restored. Th denotes homogenization temperature. Salinity is wt% NaCl equivalent. Blank means unavailable or unassigned. Eutectics suggest salt systems. A gas identification is qualitative and a trapped solid may be foreign.
* [Generation I at Mushugai](https://syntaxswine.github.io/mineral-globe/#registers/erz/fluorite/F10-4) is pseudosecondary in the table and secondary in prose. Column 7 contains a hotter subset of the same ten inclusions. At [Ulan-Ude](https://syntaxswine.github.io/mineral-globe/#registers/erz/fluorite/F11-7) the two VL populations share a single 135–250 °C range. PDF p. 88 assigns the measured gas and 14.5–16 wt% to the pseudosecondary population. Gas in small secondary VL was unresolved. Gas-rich secondary observations are distinct.
* [Nine growth and event interpretations](Vugg-Erz-growth.csv) retain the source’s caveats, including replacement claims cited through Redina, a tentative timing statement and an overprint. No order is inferred between two products of the same replacement. Arshan’s first group lacks reliable inclusion data. Do not partition the reported fluids between groups II and III. Western Transbaikalia cannot identify [Bukuka pit 18 or Buk-4](Vugg-Bukuka-trace.csv) in the east. The 2019 sample still needs a numbered plan or specimen log.
* [S. Z. Smirnov, 2015](https://www.igm.nsc.ru/images/diss/smirnov/dis_smirnov.pdf#page=169) · [ten quartz rows](Vugg-Erz-quartz.csv) in two southwest Pamir veins. Rotate Table 2.6 clockwise. Count each line under its vein heading including lines without paired values. Record both last columns where both are present. Ice melting and daughter sassolite dissolution constrain estimates in g/kg of other salts as NaCl equivalent and orthoboric acid as H₃BO₃. These are microthermometric estimates, with neither direct elemental assays nor individual specimen counts implied by ranges. Keep the 65 and 69 g/kg lower endpoints despite the higher prose minima on PDF pp. 174 and 168 respectively. Consult the p. 168 method limitation on additional daughter minerals.

### Replay

[45 source receipts](Vugg-Erz-sources.csv) list retrieval times, URLs, byte lengths and SHA-256. Save exact response bytes and UTF-8 URL and UTC time alongside each file under `source/occurrences/erz55/` with suffixes `.url` and `.time`. Live services can change IDs, shapes and content. Compare hashes before replay. [25 page hashes](Vugg-Erz-pages.csv) use PDFium bounded text with whitespace collapsed, encoded in UTF-8. They identify the page extraction. Visually check columns and spans in the original PDFs.

[Importer](source/occurrences/erz.py) · [calculations and table transcription](source/occurrences/erz_studies.py) · [verification](source/occurrences/check_erz.py). In the full local source environment run `mines.py`, `associations.py`, `public_release.py`, `check_workings.py --sources`, `check_network.py` and `node public-check.cjs`. The public repository provides the derived tables and hashes. It does not contain every raw download.
