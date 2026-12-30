# What does a later fluid leave behind?

[Compare two trails at Gauli](https://syntaxswine.github.io/mineral-globe/#registers/iris/cuts/1) · [Inspect a disputed ratio at Schlaining](https://syntaxswine.github.io/mineral-globe/#registers/iris/ratios/12) · [Check the Koralpe quarries](https://syntaxswine.github.io/mineral-globe/#registers/iris/koralpe/247509) · [Search the survey](https://syntaxswine.github.io/mineral-globe/#registers/iris/record/ATQ-2774)

A catalogue tells us where to look. A crosscutting trail gives us an order. The chemistry can still go either way. The three tests here use different localities and different measurement scales. None assigns a fluid composition to a Koralpe specimen.

## Two later trails in one crystal

In Gauli sample KM-G-71 chip 2, **both A9 and A10 cut A8**. The author leaves their order relative to each other open. Compare the [description and table on PDF page 149](https://www.research-collection.ethz.ch/server/api/core/bitstreams/12c50af3-d096-48f4-9b1f-e9508173ae10/content#page=149) with [our cell positions](Vugg-Iris-cells.csv) and [calculation rows 1 and 2](Vugg-Iris-cuts.csv).

| Trail | Na, ppm | Ba, ppm | Pb, ppm | 1,000 × Ba/Na | 1,000 × Pb/Na |
|---|---:|---:|---:|---:|---:|
| A8 | 14,800 | 5.3 | 0.47 | 0.358 | 0.0318 |
| [A9](https://syntaxswine.github.io/mineral-globe/#registers/iris/swiss/KM-G-71-A9) | 14,100 | 6.4 | 0.59 | 0.454 | 0.0418 |
| [A10](https://syntaxswine.github.io/mineral-globe/#registers/iris/swiss/KM-G-71-A10) | 15,200 | 3.2 | 0.39 | 0.211 | 0.0257 |

The signs already differ in the raw concentrations. Dividing by sodium preserves that split. A later trail alone cannot predict loss of Ba and Pb. This comparison tests the direction seen in [Groundrush quartz](Vugg-Tanami.md). Groundrush uses individual inclusion ratios, while each Swiss ratio divides two reported assemblage means. No shared event or common initial composition is assumed.

[Appendix A of K. Rauchenstein-Martinek’s ETH thesis](https://doi.org/10.3929/ethz-a-010342954) gives the petrography and analytical context for the [87 selected quartz fluid inclusion assemblages](Vugg-Iris-swiss.csv). These are broad-panel results from Gauli (23), Gerstenegg (9), Tiefengletscher (18), Cavagnoli (22) and Faido (15). Count each sample and assemblage once in this test. Some Gerstenegg material also appears in the Grimsel investigation. The 87 means cannot be added to an individual-inclusion count. The 1,471 assigned cells preserve limits and printed precision. [42 further tokens](Vugg-Iris-held.csv) after Ag in B4–B7, C1–C3 and D1–D6 remain unassigned on PDF pages 161–162 where entries run beyond the header. Missing and censored terms stay out of the ratios.

We took only the two explicit Gauli branches and adjacent entries in orders the author gives within a chip. The ordering statements are on PDF pages 148–149, 152–153, 155, 161 and 165. These are 29 comparisons, often sharing a trail. Six fall in both ratios, five rise in both, ten differ in sign or tie and eight are incomplete. The data cannot establish frequencies of separate mineralizing events.

[Change each input mean independently](Vugg-Iris-sensitivity.csv) by at most a common fraction δ. A later/earlier ratio factor F can move by up to ((1 + δ)/(1 − δ))² in either direction. The first possible equality occurs at |√F − 1|/(√F + 1). Use the smaller threshold for Ba and Pb. At ±5%, rows 2, 16 and 23 still go down together, rows 1 and 17 still go up together and five mixed comparisons keep their signs. This is a sensitivity test. We do not know the actual errors or their covariance. Measuring both branches individually with paired Na, Ba and Pb and mapping their intersection would help distinguish separate pulses from variation within a population.

## When stibnite carries a later fluid

[Sośnicka and colleagues, Schlaining](https://doi.org/10.1007/s00126-021-01076-x) describe quartz crusts on stibnite and abundant secondary inclusion trails in WL stibnite ([PDF pages 6–9, figures 3–6](https://link.springer.com/content/pdf/10.1007/s00126-021-01076-x.pdf#page=6)). Local intergrowth also complicates a single mineral order. The primary populations they compare have different homogenization temperatures and equivalent salinities, around 240–250 °C and 5.7–7.2 wt% NaCl equivalent in stibnite versus 198–208 °C and 2.9–3.4 in quartz. Secondary inclusions in stibnite resemble the quartz population.

[Table 1, printed page 728](https://link.springer.com/content/pdf/10.1007/s00126-021-01076-x.pdf#page=4) adds a useful check. WL stibnite has molar Cl/Br of 592, close to 578 in WL quartz. Four other stibnite leaches range from 437 to 492. That is consistent with a later contribution. It cannot tell us how much of each generation the crushing released. A test would separate primary-rich cores from trail-rich margins in the same specimen. The two IRIS records in the viewer locate the district only.

[17 host rows](Vugg-Iris-leach.csv) preserve repeated samples, blank cells and the asterisk for IRMS alongside CRDS isotope analyses. Thousands separators in sample numbers are removed. Water δ¹⁸O and δ²H use ‰ VSMOW. Noble gas mass spectrometry reports ⁴He in 10⁻⁸ cm³ STP/g, ³He/⁴He in Rₐ, the ±2σ column and three further ratios. Eight crush-leach analyses report **ppb in the leach solution**. The authors crushed 0.5–1 g portions and used flame emission for cations and ion chromatography for anions (PDF page 5). Neither dilution nor the relative contributions of different inclusions can be recovered from that table.

[Recalculate the 24 molar ratios](Vugg-Iris-ratios.csv) by dividing each mass concentration by its [abridged atomic weight](https://www.ciaaw.org/abridged-atomic-weights.htm). For each numerator and denominator allow half a unit in its last digit, then test overlap with the printed ratio’s rounding interval. Only **16066 stibnite** fails. (3678 / 295) × (39.098 / 22.990) gives 21.20 with bounds 21.16–21.25 rounded outwards. The printed Na/K is 30.5. Holding Na and the ratio fixed would require K near 205 ppb. This inversion cannot identify which field needs correction.

[Figure 7b](https://link.springer.com/content/pdf/10.1007/s00126-021-01076-x.pdf#page=9) follows the printed ratio. The nearest stibnite symbol is around (30.53, 435) versus the printed (30.5, 437). [Eight marker centroids](Vugg-Iris-symbols.csv) come from embedded image Im2, origin upper left. The x-axis spans 139.5–942.5 pixels for 0–100 and the y-axis spans 1131.5–661.5 for 0–800. Nearest same-host printed pairs in pixel space give eight distinct assignments. The plot has no sample labels. It reuses the values and cannot independently resolve the conflict. Retain both readings pending the analytical sheet. Source article and adapted values under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## The Austrian survey and the 54 candidates

Replaying [all 2,851 memberships](Vugg-Iris-nearest.csv) against 11,939 mapped survey references finds [one pattern in range](Vugg-Iris-windows.csv) within 5 km. [The 159 comparison rows](Vugg-Iris-pairs.csv) also keep each trial’s identifiers. Koralpe has no qualifying strict pair. The other 53 patterns are outside this survey’s reach. Their distance from an Austrian quarry says nothing about extraction in their own districts.

[Inspect all 15 L16 localities](Vugg-Iris-koralpe.csv). Eight are within 100 m, eleven within 1 km and all fifteen within 5 km. Geodesic distances on WGS84 describe the submitted coordinates. Their numerical precision exceeds the accuracy of most of the underlying locations.

| Catalogue locality | Nearest survey reference | Gap, m | Discriminating evidence |
|---|---|---:|---|
| [Polanz](https://syntaxswine.github.io/mineral-globe/#registers/iris/koralpe/247509) | ATQ-42179 Polanzbruch | 5.7 | The name and amphibolite fit. Two Mauthnereck columns include zoisite. Neither gives a quarry face. |
| [Fürpaß](https://syntaxswine.github.io/mineral-globe/#registers/iris/koralpe/20214) | ATQ-43829 Fürpass | 26.9 | Zoisite occurs in the host. Oligoclase and epidote occur in a fracture that cuts it. |
| Hartner | ATQ-15985 Hartner | 41.3 | The named marble quarry gives no relative age for the zoisite. |
| [Schwemmhoisl](https://syntaxswine.github.io/mineral-globe/#registers/iris/koralpe/42330) | ATQ-46847 Schwemmhoisl | 75.0 | Keep the survey’s uncertain rock labels. The Burgegg description of fissure minerals needs a specimen tie. |
| Brandrücken | ATI-3114 Weinebene | 46.9 | The lithium prospect supplies local context only. A missing zoisite listing cannot stand for absence. |
| [Gupper](https://syntaxswine.github.io/mineral-globe/#registers/iris/koralpe/20210) | ATQ-2873 Hinterleiten | 182.2 | Marble is compatible but the working names differ. Check quarry limits before assigning the section. |

The remaining three within 100 m are Gams, Engelweingarten and Sauerbrunngraben. The [petrographic readings and page links](Vugg-Matra.md) distinguish host zoisite, fissure zoisite and a later fracture. Pooling those settings could produce an apparent band without a shared overprint. The next useful observation is a located section through both host and fill with a documented crosscutting relation.

## How the working references were admitted

Adapted from © GeoSphere Austria, [IRIS](https://iris.geosphere.at), [deposits](https://gis.geosphere.at/maps/rest/services/IRIS/Lagerstaetten/MapServer), [exposures](https://gis.geosphere.at/maps/rest/services/IRIS/Baurohstoffe_IRIS/MapServer) and [mining activity](https://gis.geosphere.at/maps/rest/services/IRIS/Bergbauaktivitaeten/MapServer), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We translated material and status labels, selected working classes and added comparison fields. The [screening table](Vugg-Iris-records.csv) preserves survey wording, dates, source numbers, file and row, coordinates and the reason for each decision. A survey-era status makes no claim about current production.

* **Deposits.** [5,630 national identifiers](Vugg-Iris-map.csv) cross-check between [INSPIRE](https://geoportal.inspire.gv.at/metadatensuche/srv/api/records/d2dfb7f7-38c3-4cf7-86b6-5d7f60fe33d3) GeoPackage and GML, reading GML latitude first. The 5,613 available detail points agree within 1 cm. We mapped 4,133, including 893 admitted on recorded adits or shafts. Holds include 139 petroleum or gas records, 578 with activity alone, 763 without working evidence under this test and 17 without details.
* **Time.** [8,554 memberships](Vugg-Iris-activity.csv) span eleven period layers. [Eleven differences](Vugg-Iris-disagreements.csv) comprise four positive detail flags missing from the corresponding layer and seven layer hits for five IDs with no detail row. A broad activity period can include investigation or a claim.
* **Exposures.** [9,264 gravel, stone and clay entries](Vugg-Iris-exposures.csv) contain 49 repeated IDs with identical attributes and coordinates. Of 9,215 distinct IDs, 7,806 pass, including 361 bedload extraction references and one trial working. The other 1,409 exposures are held. The material field can list associated rocks and uncertain minerals.
* **Connections.** [348 explicit ABBAU_ID references](Vugg-Iris-extraction.csv) have 133 targets in these layers. Both ends map in 111 cases. Keep both source records even when the separation is small. The additions count records, including historic workings, prospects with physical evidence and groups of workings. A unique mine count requires a separate identity decision.

### Borders

[Austria’s cadastral boundaries](https://data.bev.gv.at/geonetwork/srv/api/records/2d7b8f24-deb9-42eb-82f2-c7c1c7ff7075), © BEV, VGD 1 April 2026, provide 7,850 polygons. We transformed ETRS89 points to Austria Lambert (EPSG 31287) and tested coverage. [All 95 assigned elsewhere in the world layer](Vugg-Iris-boundaries.csv) fall within the Austrian polygons. Seven different points fall outside. A nearest cadastral name for those seven indicates a comparison only. The distance to a cadastral edge can also describe an internal boundary. Treat the 179 within 10 m of an edge with care.

[Hallein](https://syntaxswine.github.io/mineral-globe/#registers/iris/border/ATI-7513) accounts for six. [Article 14, PDF page 9](https://www.gesetze-bayern.de/Content/Pdf/BaySalKonvVertr?all=True#page=9) and the [Bavarian mining history, PDF page 49](https://www.stmwi.bayern.de/fileadmin/user_upload/stmwi/Energie/Bodensch%C3%A4tze/1987-Der_Bergbau_in_Bayern_Geologica_Bavarica_Nr_91.pdf#page=49) describe a salt field on the Bavarian side worked from Hallein. Individual entries still need the field plan. [Neunagelberg](https://syntaxswine.github.io/mineral-globe/#registers/iris/border/ATI-1817) is a separate quartz sand point just beyond the boundary. No coordinate has been moved. Austria is the source inventory label throughout.

### Operation identities

[45 USGS yearbook entries](Vugg-Iris-facilities.csv) cover 42 IDs. We add 27 links covering 29 commodity entries. AUT0039 retains its existing iron-ore reference. [Fourteen remain open](Vugg-Yearbook-gaps.csv). Multiple rows for an operation can share a reference without assigning all products to that pit.

* [Preg](https://syntaxswine.github.io/mineral-globe/#registers/iris/facilities/FAC_AUT0061_01) matches PRONAT and dunite. ATI-137 names ATQ-2774 through ABBAU_ID, 4.439 m away. The [USGS entry](https://doi.org/10.5066/P1KEQASH) describes magnesite as presumed. The [Austrian handbook, PDF page 190](https://www.bmf.gv.at/dam/jcr%3A4abaabea-0c4b-4600-9415-939756f0a79a/MontanHandBuch%202023.pdf#page=190) names the Gulsen operation separately. Keep the mineral association distinct from proof of production at Preg.
* [Pfaffenboden](https://syntaxswine.github.io/mineral-globe/#registers/iris/facilities/FAC_AUT0083_01) matches the operator, limestone and working name. The handbook on PDF page 49 uses Molln. The [Ternberg survey on PDF page 17](https://www.land-oberoesterreich.gv.at/files/naturschutz_db/naturraumkartierung/landschaftserhebung/LE_Ternberg.pdf#page=17) describes the boundary setting and tunnel to Molln. Preserve both place labels.

## Bukuka and replay

[Two Р-153 inventories](https://www.zabarchives.ru/funds/Inventory?fund=00000000-0200-0000-0000-020000049519) include planning and geological records. [Both public lists](Vugg-Iris-archive.csv) returned a header and zero items. The [1955 reserve report, catalogue 309229](https://reports.geologyscience.ru/reports_full_list.php?npage=12186) remains a lead. We could not obtain the working plan or a 2019 sample register from these listings. There is still no sample link to pit 18.

[89 source URLs, sizes and SHA-256 values](Vugg-Iris-sources.csv) identify the snapshots. The full extraction is in [austrian.py](source/occurrences/austrian.py). From `source/occurrences`, run `python austrian.py` to replay the comparisons from the published tables and check the embedded data. With the registered originals at their relative paths, `python austrian.py --sources` also checks extraction, geometry, the PDF tables and the symbols. It uses the globe’s Python dependencies including pyproj, pyogrio, shapely, numpy, lxml and pdfplumber, plus Poppler’s pdftotext. Public services may change after retrieval. Only use `--write` when deliberately rebuilding. No simulator input was changed.
