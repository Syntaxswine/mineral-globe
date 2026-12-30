# Mexico · what does one symbol identify?

Counts here describe the [first national pass at f65047b](https://github.com/Syntaxswine/mineral-globe/tree/f65047b). The [Cananea follow-up](Vugg-Cananea.md) extends that inventory and revisits the 477 empty polygons.

[Open the 1979 Fresnillo sheet](https://syntaxswine.github.io/mineral-globe/#registers/plata/symbols/D674847-202). Five points on this sheet share the same lead, zinc and silver list. The paper that analysed silver-bearing fluids identifies a stockwork. Which map point, if any, represents the sampled vein? We have no field sketch connecting those two observations.

## Coverage and location

Fuente: INEGI, Conjunto de datos vectoriales Geológicos. Continuo Nacional. Minas y otras ubicaciones geológicas, 2002. Conjunto de datos vectoriales Geológicos serie I, 1979–2002. Marco Geoestadístico. DENUE 11/2026. [Use terms](https://www.inegi.org.mx/inegi/terminos.html). The globe selects features, translates labels, transforms coordinates, assigns state names and compares adjacent marks. Interpretations and any errors in these transformations belong to this project.

| INEGI layer | Extraction rows | Repeated marks | Records added | Missing commodity |
| --- | ---: | ---: | ---: | ---: |
| [National](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=702825267612) · MINA | 4,464 | 182 | 4,282 | 0 |
| [Sheets](Vugg-Plata-sheets.csv) · MINA | 1,277 | 18 | 1,259 | 49 |
| Sheets · BANCO DE MATERIAL | 744 | 59 | 685 | 669 |
| Total | 6,485 | 259 | 6,226 | 718 |

[Mexico](Vugg-country-coverage.csv) goes from 1,675 to 7,901 public records. The source labels give 719 without a named material including one older entry. New references span 31 federal entities. Tlaxcala lacks selected marks in these files. We have placed 5 of Mexico’s 98 Yearbook facility IDs. All 93 other IDs stay open. A dated map gives neither an operating history nor a count of distinct mines. The other inventories may include these workings.

**Reconstruct the search.** The saved [source register](Vugg-Plata-sources.csv) lists every retained catalogue entry and download, UTC capture time, byte length and SHA-256. The 1:250,000 discovery pass covered the 11-digit product stems 70282567450–70282567569 and 70282523657–70282523679 with check digit, plus products 702825219406 and 702825219413. Filter the catalogue for geological vector entries at that scale with SHP downloads. The 143 returns cover 142 distinct sheet codes. This search may miss other series or unindexed products. Two F13-9 Aguascalientes editions (1982 and 2002) have identical SHP and DBF bytes. Seven packages lack a matching point layer. Another 33 contain one without either target class. The other 103 have extraction marks. No zero proves absence in the field.

**Follow one record.** [Symbols](Vugg-Plata-symbols.csv) keeps the UPC, file, layer, one-based SHX record shared with DBF, FC, original labels and projected coordinates. MXN uses the national OBJECTID. MXD and MXB use the detail UPC suffix and row. The 117 national and 10 sheet geothermal records and 1,919 national volcanic features are searchable context only. Their historic activity fields have no present-day interpretation. Secondary uses such as fill, masonry or crushing stay in a use column. Among mapped banks only ten explicitly say sand and six gravel.

* At 1:1,000,000 we read the ITRF92 Lambert conformal conic geometry with its PRJ. The X_COORD and Y_COORD attributes are 97.179–232.261 m away in the native grid. We retain both pairs. We have no basis to attribute the shift to a specific error.
* Detail sheets use NAD27 per dconj250ge.rtf and UTM north from sheet zone. After inverse projection on Clarke 1866 we apply the Mexico onshore NAD27 to WGS84 (18) translations of −12, +130 and +190 m in geocentric axes. Coordinates are rounded to seven decimals for replay. Physical accuracy depends on the original map. Zihuatanejo E14-7 has conflicting ITRF92 PRJ and NAD27 metadata. It contributes zero selected points.
* Every mapped point is inside one [INEGI entity](https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgee/). The generalized [world test](Vugg-point-review.csv) instead puts MXN-N1007 and MXB-D675530-193 in the US and finds no interior for MXN-N4236. Both classifications remain visible.
* The repeat key is native grid, exact SHP x and y and feature code. We require agreement on material fields and use, retain all addresses and select the earliest edition then row. At 6,159 positions, 61 have two distinct symbols and three have three. Different marks keep separate IDs.

[Compare both scales](https://syntaxswine.github.io/mineral-globe/#registers/plata/comparisons/N67-D675653-53). The [278 candidate pairs](Vugg-Plata-comparisons.csv) include every national and detail reference within 1 km by WGS84 inverse geodesic. English commodity sets coincide for 124, intersect partly for 103 and are disjoint for 36. Fifteen lack a label on one side. This is a search radius. No pair was merged.

[The independent footprint test](Vugg-footprint-points.csv) places 55 new references inside 42 mapped land-use polygons. Of these, 27 polygons previously lacked an interior public record. Mexico still has [477 of 557 footprints](Vugg-footprint-coverage.csv) without a point. A shared polygon may contain several workings.

[Sector 21](Vugg-Plata-directory.csv) supplies 3,380 establishment leads across oil and gas (87), mining other than oil and gas (2,982) and support (311). We publish counts by state and activity and withhold establishment coordinates. In Fresnillo, records 6724805 and 11770837 under 212232 are just 0.499 m apart. One names the company and the other a tourist mine museum. The next useful evidence would be an operator plan with named entrances, dated outlines or survey control.

## Silver in the fluid, silver in the rock

[Consejo de Recursos Minerales, F13-B47](https://mapserver.sgm.gob.mx/InformesTecnicos/CartografiaWeb/T322004ARRR0001_01.PDF#page=48) describes a stockwork about 200 by 700 m and 60 m deep on printed p. 45. [Page 47](https://mapserver.sgm.gob.mx/InformesTecnicos/CartografiaWeb/T322004ARRR0001_01.PDF#page=50) gives vein 2137, levels 165–340, 470–1,147 g/t silver and 1–3% lead and zinc. Those are solid grades. INEGI F13-3 rows 202–206 have matching commodity names only.

[Wilkinson, Simmons and Stoffell (2013)](https://doi.org/10.1038/srep02057), [open text](https://pmc.ncbi.nlm.nih.gov/articles/PMC3690384/), Figures 1–2 and Table 1, pp. 2–4 and methods pp. 5–6. Cerro Proaño quartz samples 115A and 115B. The [18 assemblages](Vugg-Plata-groups.csv) represent 50 analyses. Each [cell](Vugg-Plata-elements.csv) keeps its original precision and qualifier. We compare all numeric strings from Europe PMC XML to PDF p. 4, normalizing the PDF text layer’s comma glyph for the less-than sign after visual inspection. Four missing homogenization temperatures remain undetermined.

* The [silver view](https://syntaxswine.github.io/mineral-globe/#registers/plata/groups/F3) separates 180 LA-ICP-MS means from 54 minimum detection limits and 18 chloride standards derived from freezing-point depression. The authors report unreliable sodium measurements and no detected gold. A less-than cell records the lowest limit among inclusions in a group without detections. A single such limit cannot bound every inclusion.
* The figure IDs are reconstructed from the ordered groups, counts and printed Ag labels in panels 1E and 1G. B20–22 have no further table row. The third row’s 23 ppm Ag and 8.8 wt% NaCl equivalent identify an apparent Type 2 group. The results text instead cites A13–15 as Type 1 in a later crack. A26–28 is a high-salinity candidate only. We preserve the fracture and overgrowth relations separately from the disputed assignment. The authors warn that three-dimensional growth zones complicate alignment even within a crystal.
* The paper reports 30 Ag detections and a 14 ppm overall mean. [Four arithmetic tests](Vugg-Plata-averages.csv) replace each censored Ag group by zero or its printed limit. The simple means are 5.9444 and 6.1389 ppm. Weighting each published row by N gives 9.402 and 9.520 ppm. These sensitivity cases do not establish a corrected mean. Recover the authors’ individual analyses, handling of non-detections and weights first. The PMC package and [Tasmania file list](https://api.figshare.com/v2/articles/22906835) yielded no individual spreadsheet. The archived PDF matches both metadata checksums.
* As a partial charge check, divide (2 × Ca / 40.078 + K / 39.0983) by (Cl / 35.45) using ppm by mass. Assemblages 1 and 4 give 1.19253 and 1.03607. Neither exceeds unity if Ca and K are reduced together by 30% and 50%, respectively, using the scale of possible errors discussed on p. 6. This stress test holds the chloride standard fixed. The missing sodium, possible additional anions, shared calibration and absent individual covariance prevent a complete balance.

## A skarn can record several fluids

[Camprubí et al. (2019)](https://doi.org/10.3390/min9010058), Table 1 pp. 14–15. The [38 rows](Vugg-Plata-coahuila.csv) report 958 MVT-like, 555 late hydrothermal and 350 skarn inclusions. Preserve homogenization temperature and pressure, ice melting or halite dissolution and separate wt% CaCl₂ (four starred rows) from wt% NaCl equivalent (27). Seven hydrocarbon-related rows lack salt values. La Aurora C3 prints 14.4 in the range column against a 14.3 mean. La Fácil C20 and C22 retain the printed connector “o”. C30 combines fluorite and calcite. C38 uses daughter halite. The PDF caption defines HC as hydrocarbons.

[Levresse et al. (2011)](https://doi.org/10.1016/j.crte.2011.01.006), Table 2 p. 348, §§5–6. [Six populations](Vugg-Plata-pilote.csv) report 169 El Pilote fluorite inclusions. Count the solid melting continuation lines only once. We cannot exclude overlap between studies. Compare the [Type 3 measurements](https://syntaxswine.github.io/mineral-globe/#registers/plata/pilote/P2) directly.

| Green fluorite, n = 7 | Table 2 | §6.1.1 |
| --- | --- | --- |
| Th, °C | 160–352 | 160–325 |
| Protocol | Includes freezing fields | Heating only |
| NaCl, wt% | 19.6–20.4 | 22.1–22.9 |
| KCl, wt% | 11.3–12.9 | 4.1–4.9 |
| Total, wt% NaCl equivalent | No separate field | 31.7–32.5 |

We retain the table headings and flag the text differences. Never add the equivalent and component fields. Type 4 repeats the Type 3 sylvite and halite intervals despite the narrative treatment of KCl. Purple fluorite in rhyolite spans 13.9–15.7 in the table and 13.6–15.6 wt% NaCl equivalent in §6.2. The table places white fluorite in limestone. The text narrows this to the outer marble aureole.

[Sixteen growth relations](Vugg-Plata-growth.csv) record dissolution textures, overgrowth, brecciation, cement and crosscutting with page-text fingerprints. At La Fácil an early fluorite growth broke before later fluorite cemented it. At El Pilote a retrograde assemblage cuts the skarn and purple retrograde fluorite precedes white. No individual analysis inherits a growth age by proximity. These are independent study tables. They make no changes to Vugg recipes or simulation code.

## South Georgia · which plan numbers the quarry?

[Compare the registers](https://syntaxswine.github.io/mineral-globe/#registers/plata/harbour/H91). Gustafsson (2019), [pp. 252–253](https://pure.rug.nl/ws/portalfiles/portal/77805594/Complete_thesis.pdf#page=268), lists feature 91 as a quarry at Prince Olav Harbour. [The 2009 expedition report](https://www.polar.se/media/qsajafj0/polarforskningssekretariatets-arsbok-2009.pdf#page=32) describes total station mapping, GPS for larger features, measured drawings and a photographic survey. The original detailed field report and a legible tie for feature 91 remain outstanding.

[The comparison](Vugg-Plata-harbour.csv) aligns printed numbers only. We checked the [2011 inspection plan and key](https://www.gov.gs/wp-content/uploads/2022/10/Main-Report-July-2011.pdf#page=88) and reconciled shared attributes across all 436 KML and DBF records of [South Georgia GIS](https://sggis.gov.gs/data/README.html), accessed 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The adapted comparison selects 46 station entries, Basberg IDs 1–47 except 35. The inspection key has 38 entries. Both put the Brutus and cemetery at 37 and 38. In the 95-feature thesis list those are 73 and 56. No missing ID or station centroid can locate the quarry. No mine pin was added.

## Replay

Restore each source at the relative path in the source register under `source/occurrences`. Save its URL and capture timestamp in adjacent `.url` and `.time` files. Check byte counts and hashes before replay. The original archives and personal directory fields stay out of the repository. Use [plata.py](source/occurrences/plata.py) with the occurrence build dependencies including pyproj, shapely, lxml and pypdfium2. The normal mine and public builds generate the tables and embedded view. [check_plata.py](source/occurrences/check_plata.py) runs inside `python check_workings.py --sources` to reconcile public records, fingerprints, original geometry, group totals and derived fields. The interface tests exercise the links from map to source and back.

## The quarry and the football pitch

A [2014 account of football on South Georgia](https://patmcguinness.blogspot.com/2014/04/football-in-antarctica-south-georgia.html) suggests a ropeway may have brought gravel from a quarry west of the pitch at Prince Olav Harbour. It credits LASHIPA-6. [Dag Avango’s field bibliography](https://dagavango.blog/field-work/) lists the expedition report as Gustafsson, Avango, Basberg and Rossnes, Groningen, 2011, for the 2009 field season. Check both dates in catalogue searches. The [source hashes](Vugg-GeMMA-sources.csv) identify the two accounts.

This is a secondary lead. Compare [H91, H57 and the ropeway references](Vugg-Plata-harbour.csv) against the field plan. A compass direction supplies neither a distance nor proof that the gravel came from H91. Leave the position and commodity link unresolved.
