# From a mine coordinate to a mineral sequence

[Compare contacts at Salau](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/Salau) · [Explore Llorts](https://syntaxswine.github.io/mineral-globe/#mine/ADR-2907) · [Inspect Bukuka](https://syntaxswine.github.io/mineral-globe/#mine/KUK-1)

The globe adds **26 survey records**. Twenty-three are labelled Andorra, two Spain and one France. The counts describe source references. A single position can represent several openings, and two records can name different levels of the same working. The [country register](Vugg-country-coverage.csv) tracks these distinctions separately from point-in-polygon counts. The [overprint study](Vugg-Overprint.md) still tests 54 candidates. Salau and Butte are separate field comparisons.

## Salau

[Survey yard](https://syntaxswine.github.io/mineral-globe/#mine/SLA-1) · [All positions](Vugg-Pyrenees-positions.csv) · [Growth relationships](Vugg-Pyrenees-growth.csv) · [Fluid readings](Vugg-Pyrenees-inclusions.csv)

### Which position locates the samples?

The [BRGM and INERIS study, printed p. 21](https://www.systext.org/sites/all/documents/bibliographie_APM/Salau/2011_RP_BRGM-INERIS_Salau-Etude-Sanitaire-Preliminaire-IEM.pdf#page=22) names Salau and the former Anglade mine together. It locates the surface yard at level 1230. The measured distances below use the WGS84 geodesic from that reference after converting Lambert II étendu (EPSG 27572) to six decimal places. Printed precision is no guarantee of positional accuracy.

| Reference | Distance from yard | Limit |
| --- | ---: | --- |
| Carreau 1230 | 0 m | The yard is a surface reference. An underground section needs its own survey tie. |
| [Geosite MPY1449](https://www.systext.org/sites/all/documents/bibliographie_APM/Salau/2016_Note_DREAL-Occitanie_Salau-Inventaire-Patrimoine-Geologique.pdf#page=1) | 790.2 m | Conditional on X L2E and Y L2E. The same page says “RGS93”. A geosite and a yard can have different centres. |
| [USGS 10021630](https://syntaxswine.github.io/mineral-globe/#mine/10021630) | 3,017.4 m | Historical Salau Mine. Raw MRDS row 21,230 including header. |
| [USGS 10257219](https://syntaxswine.github.io/mineral-globe/#mine/10257219) | 25,992.5 m | Anglade Salau. Raw MRDS row 250,763 including header. |

The two USGS records cite Société Minière d’Anglade. Preserve both reports and seek a level plan before locating any crystal. No averaging, relocation or automatic merge.

### A local order from broken crystals

[Poitrenaud and coauthors](https://doi.org/10.1051/bsgf/2020044) distinguish scheelite skarn, massive sulfide breccia and late alteration in figure 5. Figure 3b places coarse scheelite with breccia at Véronique level 1230. Figure 6b shows an assemblage of pyrrhotite, chalcopyrite and sphalerite intersecting coarse scheelite. In 6c, pyrrhotite cements broken scheelite. In 6d, both chalcopyrite and pyrrhotite cement arsenopyrite fragments. That last contact leaves the relative age of the two cements open. Figure 6a also shows disseminated pyrrhotite associated with fine scheelite at Bois d’Anglade. Applying one order to all pyrrhotite would lose that distinction.

The [accessible caption text](https://www.readkong.com/page/the-perigranitic-w-au-salau-deposit-pyrenees-france-2145841) underlies the reading. The interactive drawings illustrate fragment and cement roles only. No measured shapes, proportions, section coordinates or fluid assignments were inferred. Figure 6 does not provide a match to the samples below.

### Six provisional inclusion readings

[Fonteilles et al. (1989), p. 1202, Table 5 and the Raman discussion](https://doi.org/10.2113/gsecongeo.84.5.1172) describe analyses in Nancy, of type II inclusions in quartz from type 2 ore along the F1 fault at Véronique level 1230. The authors discuss nine inclusions. Six have interpretable rows. The lettering and slashes in several IDs are damaged. The table preserves both text tokens and proposed sample readings. Gas estimates use Raman readings together with an optical estimate of aqueous filling. The water estimate is indirect. The high-salinity type I population is separate.

| Proposed ID | Position in orebody | CO₂ mol % | CH₄ mol % | Five-component sum |
| --- | --- | ---: | ---: | ---: |
| 24/24 | Centre | 5.80 | 25.74 | 100.018 |
| 20/2 | Border | 6.39 | 10.25 | 98.003 |
| 25/3 | Border | 64.3 | 9.90 | N₂ unreadable |
| 24/10 | Centre | 29.1 | 11.38 | 100.009 |
| 25/5 | Border | — | — | Two unreadable |
| 28/4 | Centre | 39.7 | — | Two unreadable |

The two complete centre readings switch which gas is more abundant. Geography within the orebody alone cannot assign a generation. The 98.003 sum in row 2 deserves a scan check. No value was rescaled. Printed zeros carry no available detection limit. The adjacent spread values retain their printed digits without a statistical interpretation. Density columns were scrambled. A suspected decrepitation problem affects 25/3.

**Verification boundary.** [Indexed IRD scan, p. 1202](https://horizon.documentation.ird.fr/exl-doc/pleins_textes/pleins_textes_6/b_fdi_35-36/41863.pdf#page=31) and [accessible publication text](https://www.researchgate.net/publication/247863316_The_scheelite_skan_deposit_of_Salau_Ariege_French_Pyrenees) refer to the same paper. The text extracts agree on the digits transcribed, but text extraction may share an error. The original page image could not be recovered here. The table therefore stays outside the verified chemistry and broth counts. There is no local PDF fingerprint for that paper. Inspect the scan and the 131-page 1988 Louvain-la-Neuve thesis of A.-D. Krier-Schellen cited in the [bibliography](https://horizon.documentation.ird.fr/exl-doc/pleins_textes/pleins_textes_6/b_fdi_35-36/41863.pdf#page=36). Seek a section key and primary inclusion trails in quartz on both sides of a dated contact before inferring a fluid change.

## Andorra and the upper Valira

[52 source rows](Vugg-Pyrenees-Andorra.csv) · [Five held reference points](Vugg-Pyrenees-held.csv) · [Spanish municipality checks](Vugg-Pyrenees-border.csv)

Turu’s [1998 symposium contribution, printed in 1999](https://calaix.gencat.cat/bitstream/handle/10687/427975/11a%20Diada%20Andorrana_1998_08_22_e.pdf?isAllowed=y&sequence=1#page=25) gives 13 tufa references on p. 25, eight slate references on p. 27 and 13 numbered metal workings plus 18 lettered mineral showings on p. 29. The atlas maps three tufa, seven slate and 13 metal references in Andorra. Six of the metal rows describe prospecting. Commodity names alone cannot establish saleable products. All 18 showings remain off the working layer.

[Turu and Bertran (1995), §3.4](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=4%3Alnventari-dels-tosquers-i-llosers-d-andorra#page=3) identify Lambert III in metres on the 1979 sheets at 1:10,000. The [slate descriptions](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=4%3Alnventari-dels-tosquers-i-llosers-d-andorra#page=7) use the same map series. A separate [Andorran mapping description, §4.3.2](https://www.govern.ad/documents/d/guest/espexo_floraalloctonaand?download=true#page=33) supplies NTF context. We use EPSG 27563 and flag that grid as inferred for the metal table. At Llorts the converted reference falls about 47 m from the [museum marker](https://www.openstreetmap.org/node/6657240115). This is a plausibility check, with no surveyed entrance match.

- **Cal Cotet.** The earlier inventory names both [old](https://syntaxswine.github.io/mineral-globe/#mine/CTE-1) and [new](https://syntaxswine.github.io/mineral-globe/#mine/CTE-2) slate workings in Alt Urgell. The later summary repeats the new coordinate. Both references lie inside IGN municipality 34092525239, les Valls de Valira. Arduix also falls inside that municipality, but domestic suitability alone does not establish a quarry.
- **Held sites.** The Bixessarri tufa coordinate locates the village. Its separately listed slate quarry has distinct evidence. [Ansalonga and La Cortinada](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=4%3Alnventari-dels-tosquers-i-llosers-d-andorra#page=4) have three and two points respectively. The latter’s 1985 oral account fails to identify a specific working. Preserve all five coordinate pairs without midpoint markers.
- **Shared locations.** The two Canòlich workings share one reference. [Upper Sedornet](https://syntaxswine.github.io/mineral-globe/#mine/ADR-2908) and [lower Sedornet](https://syntaxswine.github.io/mineral-globe/#mine/ADR-2909) share a coordinate but occupy separate rows. Seek the unpublished Turu and Ribes survey (1992b) and Turu and Colomer report (1993) in the [bibliography](https://calaix.gencat.cat/bitstream/handle/10687/427975/11a%20Diada%20Andorrana_1998_08_22_e.pdf?isAllowed=y&sequence=1#page=41).
- **Ransol.** The [table](https://calaix.gencat.cat/bitstream/handle/10687/427975/11a%20Diada%20Andorrana_1998_08_22_e.pdf?isAllowed=y&sequence=1#page=29) gives Fm. Seo. The [field discussion](https://calaix.gencat.cat/bitstream/handle/10687/427975/11a%20Diada%20Andorrana_1998_08_22_e.pdf?isAllowed=y&sequence=1#page=34) places the three workings in the Ransol carbonate member. Keep the discrepancy visible. Hydrothermal origin remains a hypothesis.

The [world map units](https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_map_units.zip) place the three Ransol references in France and both Cal Cotet references in Andorra. The more detailed [Andorra boundary](https://www.openstreetmap.org/relation/9407) and [Spanish IGN/CNIG municipality polygons](https://centrodedescargas.cnig.es/CentroDescargas/documentos/atom/au/lineas_limite_gml.zip) support the source assignments. Distances to the detailed boundary use EPSG 32631. The [point review](Vugg-point-review.csv) retains all five differences. Andorra now has 24 public records by label including its previous gazetteer row, and 23 by world polygon. Boundary and museum checks use [Geofabrik’s 2026-01-01 extract](https://download.geofabrik.de/europe/andorra-260101.osm.pbf), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).

### Llorts

[Turu’s 1992 survey](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=28%3Ala-mina-de-llorts-antecedents-historics-i-caracteristiques-geologiques#page=8) describes five water samples from the mine. The mean pH was 3.66 (SD 0.1), and Eh was reported as 0.21 (SD 0.0074) without a unit in that passage. These waters cannot reconstruct the fluid that formed the ore. Iron oxides follow a shear, and the author proposes mobilisation through pyrite alteration. The diffraction assignments on printed p. 128 include goethite, quartz and hematite. Those peaks by themselves give no relative order.

[Figure 11](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=28%3Ala-mina-de-llorts-antecedents-historics-i-caracteristiques-geologiques#page=20) gives 124.22 m³ for galleries A–G. [Figure 4](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=28%3Ala-mina-de-llorts-antecedents-historics-i-caracteristiques-geologiques#page=15) gives 18.48 m³ for H, consistent with 2.64 m² × 7 m. The [text](https://www.fundaciomarcelchevalier.org/patrimoni/articles.html?download=28%3Ala-mina-de-llorts-antecedents-historics-i-caracteristiques-geologiques#page=11) gives 18.43 for H. The totals would be 142.70 and 142.65 m³ respectively. A drainage purpose and two excavation phases are interpretations. Check [the eight volumes](Vugg-Pyrenees-galleries.csv) against the printed figures. The reported ore and gangue components sum to 302.24 t, whereas the text gives 333.20 t. None is used as a production series. [Government account](https://www.govern.ad/ca/l/4671772) places the iron accounts in 1842–1846.

## Bukuka

[Trace the specimens](Vugg-Bukuka-trace.csv) · [Check fluid readings](Vugg-Kukulbey.csv) · [Compare the archival passages](Vugg-Pyrenees-evidence.csv)

[Ontoev’s figure 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) ties specimen 3/56 to pit 18. Its spectrum is for solid bismuthinite. In [Redina and coauthors (2019)](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5), Buk-4 is vein quartz with bismuthinite, pyrite and wolframite. The association numbers in the two papers have independent meanings. The 2019 paper provides no pit number.

| Table row | Buk-4 population | Homogenisation °C | wt% NaCl equivalent |
| --- | --- | --- | --- |
| 13 | Primary VL | 340–350 | 9.2–10.5 |
| 14 | Primary VLC | 340–350 | Unreported |
| 15 | Pseudosecondary VL | 205–245 | 5–6.5 |

These are existing readings. No extra samples or proof of pit identity arise from the archive check. The [2020 auction listing](https://nedradv.ru/nedradv/ru/find_aucc?obj=a92f529c3962cda8dcd124919ca39bd5) and [2024 listing](https://nedradv.ru/nedradv/ru/find_aucc?obj=5f00c4b977d475cc3bd2955194dcc8cf) share all 54 extracted paragraph bodies after whitespace normalisation. Paragraph 7 even refers to 25 October 2024 on the earlier listing. Count one shared account and avoid dating its text from the auction year. Paragraphs 20 and 22 describe vein and stockwork settings and about 120 veins. Paragraph 10 points to reserve inventory 7858 and GKZ protocol 1344 of 23 August 1956. Paragraph 11’s 16329 covers placer work.

All five paragraphs cited above also match paragraphs 6, 9, 10, 19 and 21 of the [deposit page](https://nedradv.ru/nedradv/ru/find_place?obj=82e0738e5eece7020df2249a67e117c1) already in the [Bukuka catalogue](Vugg-Bukuka-catalogue.csv). The 1955 subject and named authors point towards [report 309229, row 2](https://reports.geologyscience.ru/reports_full_list.php?npage=12186). The correspondence between 7858 and 309229 still needs confirmation. The [1915 plan in file 2130](https://gku-gazk.ru/Opisi/f_210_nerchinskoe_gornoe_pravlenie.php) needs a dated numbering key to be useful here.

The priority is a numbered plan and field sample register linking pit, vein and specimen. Seek Bubyakin’s 1956 work through [catalogue 305670, row 21](https://reports.geologyscience.ru/reports_full_list.php?npage=2519) and [122104, row 8](https://reports.geologyscience.ru/reports_full_list.php?npage=22401). Compare the mine plan against the 2019 field notebook. These are leads.

## Reproduction

From `source/occurrences`, run `python check_pyrenees.py` with pyproj installed to replay the transcribed values, sums, gallery arithmetic, geodesics and specimen links. `python check_workings.py` additionally checks the packed public globe, original inventory names, coordinates, assignment differences and the hashes of all nine study exports. [The study module](source/occurrences/check_pyrenees.py) generates the embedded [display data](Vugg-Pyrenees.json) from the same transcriptions.

For `python check_pyrenees.py --sources`, use the 12 portal79 paths and three boundary inputs in the [regional register](Vugg-regional-sources.csv), plus the pinned MRDS archive from the mine build and the existing literature/islands/buk-info.html from the Bukuka catalogue. Use the original bytes, including the saved HTML, with pypdfium2, lxml, pyogrio, pyproj and Shapely. This checks the original survey text and coordinates, boundaries, museum distance, two MRDS rows, 54-paragraph equality and [36 evidence receipts](Vugg-Pyrenees-evidence.csv). File hashes cover raw bytes. Evidence hashes cover the named page, paragraph or English caption after NFKC and whitespace normalisation. Survey table page hashes instead use PDFium text with normalised whitespace. Coordinates and interpretations were reviewed manually. Matching text anchors cannot independently read the figures or verify the Salau transcript.

`python mines.py` writes the Andorran and border tables. `python check_pyrenees.py --write` regenerates the other seven exports against the pinned sources. Run the water and public build steps in the main instructions before validating a new edition. The public exports include transcriptions, source links, limitations and fingerprints. The original scans remain with their providers.
