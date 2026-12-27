# Cananea · what filled the largest blank on the Mexican map?

Counts and decisions here describe [b119986](https://github.com/Syntaxswine/mineral-globe/tree/b119986). The [second worldwide survey](Vugg-Maus.md) adds 12 directory positions, resolves three yearbook links and shows why TW-3514 remained empty. Run the name search below with the files at that revision.

[Open the field comparison](https://syntaxswine.github.io/mineral-globe/#registers/cananea/land/TW-3516). The largest of 477 Mexican land-use polygons without an interior public mine position at [f65047b](https://github.com/Syntaxswine/mineral-globe/commit/f65047b) covers 22.76 km². Its original name is “Placemark”. **The evidence points to Buenavista del Cobre’s tailings dam 3.** We leave the excavation in a separate record.

1. [SEMARNAT](https://geomaticasig1.semarnat.gob.mx/arcgis/rest/services/Hosted/Dep%C3%B3sitos_de_jales/FeatureServer/103) feature 57, key 10SON01, expressly identifies Presa de jales 3, Buenavista del Cobre, Cananea. The point is inside TW-3516. Compare [feature 57](https://syntaxswine.github.io/mineral-globe/#registers/cananea/deposits/J57) with the mine locations in [TW-3511](https://syntaxswine.github.io/mineral-globe/#registers/cananea/land/TW-3511). Directory D16 and INEGI M379618 fall there, 3,400.61 m apart. Neither gives the positions of individual samples.
2. [Erick López Mendoza’s 2023 UNAM thesis](https://tesiunamdocumentos.dgb.unam.mx/ptd2023/enero/0835122/0835122.pdf#page=55) describes fieldwork at the same named dam. Its [sample table](Vugg-Cananea-samples.csv) has ten profile identifiers. Treating the reported X and Y as WGS84 UTM 12N puts all eight dam or island identifiers within the polygon and both natural soil controls outside. Table 4.1 does not declare that reference system. These are trial points, including one duplicated pair. The spatial test reinforces the name and leaves the precise boundary and sample positions open.
3. [Figure 4.1](https://tesiunamdocumentos.dgb.unam.mx/ptd2023/enero/0835122/0835122.pdf#page=57) shows PA02 and PB02 separately. [Table 4.1](https://tesiunamdocumentos.dgb.unam.mx/ptd2023/enero/0835122/0835122.pdf#page=58) prints 571963, 3427376 for both. It also repeats PE01-M03, number 21 at 20–40 cm, and skips sequence numbers 14 and 17. We preserved 29 printed rows with 28 distinct sample labels.

**How far do the pins disagree?** [The fit table](Vugg-Cananea-fit.csv) records hand-read pin tips on the original page. Render using `pdftoppm -singlefile -f 57 -l 57 -r 218 -x 760 -y 962 -W 618 -H 743 -png can.pdf pins`. Measure from the upper left of the crop and negate pixel y. For each of 28 point pairs solve a translation, rotation and common scale between figure and printed grid. The unique largest agreeing subset stays the same within 15, 25 and 50 printed grid units. The four anchors PA01, PB01, PA02 and PE01 were selected from these data. A least-squares fit on them gives 1.884 units per pixel, rotation −0.58° and residuals 3.84–6.55 m if units are metres. The other four differ by 150.05–276.62 m. The table repeats the calculation omitting each anchor in turn. This diagnostic cannot recover the authors’ original coordinates. Look for a field GPS export, sample log and explicit datum. The diagram on the globe uses the printed grid only.

## A repeatable country search

[All 557 comparisons](Vugg-Cananea-land.csv) start with the original full-resolution polygons by [Liang Tang and Tim T. Werner, v2](https://doi.org/10.5281/zenodo.7894216) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered on the globe’s Mexican map unit. Every intersection uses strict interior in EPSG:6933. Drawings are locally projected, simplified and scaled for display. Only the new evidence is marked in the insets. The reference point supplies a locality for browsing, without deciding ownership.

| Review result, in priority order | Polygons |
| --- | ---: |
| Already contained a mine inventory position | 80 |
| Gained a first mine inventory position | 95 |
| Still empty of mine points, with a SEMARNAT tailings position | 80 |
| Next, INEGI mine or industrial waste mark | 30 |
| Next, another unplaced lead | 1 |
| No interior lead in these sets | 271 |

The new sources place 200 records inside 141 polygons. [Mexico](Vugg-footprint-coverage.csv) now has 354 such positions and **382 polygons without an extraction reference**. Prior membership is rebuilt by removing only the four new source prefixes. The last 271 include 50 in Sonora, 47 in Chihuahua and 41 in Coahuila. Prioritize the original site plans, closed workings and historical imagery there. A mine footprint can include processing, waste, reservoirs, roads or several workings. Neither the point test nor a district match gives the actual number of mines.

## 6,359 new public records

Fuente: INEGI, [Conjunto nacional de información topográfica a escala 1:50 000, 2025](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551163047), data dictionary version 2022, [Marco Geoestadístico](https://www.inegi.org.mx/servicios/catalogounico.html). [Terms](https://www.inegi.org.mx/inegi/terminos.html). The globe translates classes, selects records, intersects marks with boundaries and computes representative points. INEGI does not supply the identity decisions.

* [Topographic ledger](Vugg-Cananea-survey.csv) covers all 32 federal entities. We retain 1,112 mine points (550) and 5,047 material banks (156). The dictionary, printed pp. 17 and 113, defines extraction features. Only five of those points are classed as defined, 6,154 as approximate. Labels and alternate names stay separate from commodity fields.
* Of 333 salinas, 171 are specifically constructed or adapted for salt extraction (6741). Each gets one tested interior point, with geodesic area and part count in the register. Several pans may belong to one business. A further 162 are natural salt occurrences (6742), retained as context under the dictionary’s distinction on p. 143. Of 3,396 waste points, only the 593 classified “Jale o terrero” (305) enter the comparisons. This includes industrial waste under p. 44. None counts as a new mine.
* Original coordinates are geographic Mexico ITRF2008 on GRS80. We retain their longitude and latitude to eight decimals for the map, assuming negligible displacement relative to this cartography. No survey-grade or epoch correction is implied. All 7,085 selected marks or interior references have one state and one consistent municipal hit across 2,478 municipal polygons. The [generalized world layer](Vugg-point-review.csv) finds no interior at 11 new positions and puts two each in the US and Guatemala. We retain the original assignments.

[Servicio Geológico Mexicano · Directorio de la Minería Mexicana](https://www.sgm.gob.mx/DirectorioMinConsulta/Graficas.jsp) supplies 133 listings under Minas. See [SGM’s metadata and credit conditions, p. 2](https://www.sgm.gob.mx/DirectorioMinConsulta/images/MetaDatosDirectorio_2026.pdf). [All placement decisions](Vugg-Cananea-entries.csv) keep the agency’s activity and product descriptions distinct from the INEGI classification. We compared the query list and spreadsheet export against the individual records, including the coordinates used by the map. We excluded staff and contact information. A separate normalized name search between the mine and address headings in the [printed 2026 directory](https://www.gob.mx/cms/uploads/attachment/file/1073427/Directorio_de_la_Mineria_Mexicana_2026.pdf) found 125 matches. Eight names need another search. A name match alone cannot resolve identity.

The filters run in order.

1. **19** need municipal review, including variations in spelling, boundary or assignment and one point without a municipal interior. [Milpillas D24](https://syntaxswine.github.io/mineral-globe/#registers/cananea/entries/D24) names Cananea. Both the supplied point and the INEGI namesake M326470319, 657.89 m away, fall in Santa Cruz. D24 stays off the map.
2. **Two** share exactly one coordinate pair. La Herradura and Noche Buena give −112.864°, 31.144°. Retain both names for investigation.
3. **Six** do not list extracción or explotación. **77** more lack independent spatial support under the following rule.
4. **29** pass. A point falls inside a mining land-use polygon (21) or has a normalized name match to a mapped feature in the same municipality within 1 km (eight more). The distance threshold is a search convention. A passing point still describes a listing. No sites are merged or declared active.

[SEMARNAT’s tailings inventory](Vugg-Cananea-deposits.csv) preserves all 568 feature IDs returned by the count and feature queries. There are 550 distinct source keys and 565 distinct locations. The municipal code matches the point in 549 cases. Review the other 19 against dated boundaries before drawing conclusions. This evidence can suggest where to look for a processing site. It cannot establish current condition, environmental risk or ore extraction at the point.

## What did the quartz trap?

[González-Partida and colleagues, 2013, Table 1](https://www.scielo.org.mx/pdf/rmcg/v30n1/v30n1a15.pdf#page=6) and the [journal copy](https://rmcg.geociencias.unam.mx/index.php/rmcg/article/download/80/71/100#page=6) give the same sequence of values. We read the typeset columns, retained blanks and checked the sequence against both PDF text layers. The copies reproduce one study.

* [16 rows of quartz inclusions](Vugg-Cananea-fluids.csv) include 12 grouped thermal results for Lucy and María with reported counts summing to 346. Four additional La Caridad and Cananea rows give gas or solid observations without thermal ranges. The authors distinguish primary inclusions in hydrothermal quartz from secondary inclusions in granite phenocrysts. The field for magmatic or ore quartz preserves the table grouping. It cannot date each inclusion.
* The Linkam MDS 600 measurements support NaCl-equivalent salinities from ice melting or halite dissolution under the cited H₂O–NaCl calibration (methods, pp. 201–202). We kept the L-1 halite interval in printed order, 550–481 °C. Salinity is an interpretation of phase behaviour. It does not identify the solutes.
* [16 measured gas cells in seven rows](Vugg-Cananea-gas.csv) come from Raman measurements (LabRam Dilor, 514.5 nm, 40 mW, detector at −30 °C). Each row sums to 100% of the gases reported. We follow the table’s mol% label. The discussion also uses other bases. No conversion to dissolved concentrations or to fractions of the entire fluid is justified here. In the solid observations Ccp means chalcopyrite, He hematite and Ru rutile.

[María M-1](https://syntaxswine.github.io/mineral-globe/#registers/cananea/fluids/M-1) illustrates why we keep column numbers. The headings read CO₂, CH₄, N₂, H₂S, **N₂**. The values are 81, 0.5, blank, 1 and **17.5**. [The discussion on p. 204](https://www.scielo.org.mx/pdf/rmcg/v30n1/v30n1a15.pdf#page=7) and [conclusions on p. 208](https://www.scielo.org.mx/pdf/rmcg/v30n1/v30n1a15.pdf#page=11) support H₂ for that last value. Keep the printed heading and that interpretation side by side pending the spectrum and quantification worksheet. La Caridad C-5 has 1 in the same column. Its assignment stays open. Cananea 5A and 6A place 20 and 19 under the first N₂ heading. No gas result is assigned to a mine point, tailings sample or simulator recipe.

## Growth at Milpillas

[Eleven observations and interpretations](Vugg-Cananea-growth.csv) trace to Noguez-Alcántara and colleagues (2007). [Figure 6a and b](https://www.rmcg.unam.mx/index.php/rmcg/article/download/701/556/1820#page=10) show chalcocite replacing less than 10% and more than 60% of pyrite in **different grains**. These images support replacement direction. They do not time a reaction. [Remnants on p. 378](https://www.rmcg.unam.mx/index.php/rmcg/article/download/701/556/1820#page=11) preserve an additional relationship, with older sulfides inside chalcocite and surviving chalcocite inside oxidation products. The authors’ [sulfate and carbonate stages followed by renewed oxidation](https://www.rmcg.unam.mx/index.php/rmcg/article/download/701/556/1820#page=8) remain an interpretation. No measured fluid from another deposit is substituted for a Milpillas stage.

## Next identity checks in the USGS yearbook

There are [93 Mexican facility IDs still unplaced](Vugg-Yearbook-gaps.csv). The [USGS table](Vugg-Yearbook.csv) and [SGM cards](Vugg-Cananea-entries.csv) give 20 name leads to 18 cards. Two tests show why these have no effect on the placement total.

* **Same name and state, different material.** [Pilares D111](https://syntaxswine.github.io/mineral-globe/#registers/cananea/entries/D111) lists copper and molybdenum in Nacozari de García. See also the [printed group on PDF p. 26](https://www.gob.mx/cms/uploads/attachment/file/1073427/Directorio_de_la_Mineria_Mexicana_2026.pdf#page=26) and INEGI M326222692, 547.99 m from D111. In [USGS](https://doi.org/10.5066/P1KEQASH) record 9145, MEX0057 is Mexicana de Cobre’s copper mine at La Caridad, Sonora. Record 9274, MEX0176, identifies Minera Roca Rodando, wollastonite and Hermosillo, Sonora. Follow up MEX0057 with an operator map of the Pilares workings. Keep the Hermosillo reference separate.
* **Same name, different state.** La Colorada D14 is listed in Sonora and requires municipal review. MEX0164 (9260) gives Zacatecas. MEX0172 (9268) gives Sonora. Neither inherits D14’s point.

| Review queue | USGS facility suffix → SGM card |
| --- | --- |
| A mapped card can support further work | 0055 → D16, 0057 → D111, 0069 → D38, 0093 → D52, 0097 → D146, 0100 → D13, 0156 → D43, 0157 → D110 |
| Card requires a municipal check | 0070 → D24, 0101 → D11, 0102 → D8, 0103 → D51, 0172 → D14 |
| Card shares a point | 0091 → D21 |
| Check activity or operating date | 0071 → D31, 0167 → D152 |
| Seek independent spatial evidence | 0056 → D17, 0087 → D115 |
| State or commodity conflict | 0164 → D14, 0176 → D111 |

Run this name search from the repository root. It strips the leading or trailing mine designation, normalizes accents and compares alphanumeric strings. The remaining 73 IDs include other facility types and names with additional qualifiers.

```python
import csv, re, unicodedata
from pathlib import Path
def key(name):
    stem = re.sub(r"^mina | mine$", "", name.lower())
    return "".join(c for c in unicodedata.normalize("NFKD", stem) if c.isalnum())

def rows(book):
    with Path("Vugg-" + book + ".csv").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

directory = rows("Cananea-entries")
pending = [r for r in rows("Yearbook") if r["code"] == "MX" and not r["site"]]
names = {(r["facility"], r["name"]) for r in pending}
assert (len(pending), len(names)) == (119, 93)
pairs = sorted((code, t["id"]) for code, name in names for t in directory
               if key(name) and key(name) == key(t["name"]))
assert len(pairs) == 20 and len({card for _, card in pairs}) == 18
print(pairs)
```

## Reproduce this pass

Each of the [203 input records](Vugg-Cananea-sources.csv) has a URL, retrieval time, length and SHA-256. Save the original bytes locally under `source/occurrences/portal69/` using the file field. Preserve `.url` and `.time` sidecars and, when present, the exact form body as `.post` and response Content-Range as `.range`. Use the POST field for SGM’s list, HTML spreadsheet and individual cards. The live directory can change. Compare fingerprints before treating any rerun as the same edition.

The INEGI ZIP is 14,354,634,449 bytes. We retrieved the last 65,558 bytes and read the ZIP64 directory (519 files and three directories). Use the byte limits before the slash in each content range to request the same windows, including the local headers and margin. For each of the 24 `.block` files, remove that suffix to obtain the local member key. From `source/occurrences`, after verifying the saved ranges, unpack only the selected members.

```python
import cananea as c
members = c.members()
for block in c.D.glob('*.block'):
    key = block.name.removesuffix('.block')
    (c.D / key).write_bytes(c.decode(members[key], block.read_bytes()))
```

Check uncompressed size, CRC-32 and member SHA-256. Reuse the state layer from the [previous source register](Vugg-Plata-sources.csv) and [original polygon files](Vugg-footprint-sources.csv). [Extraction and interpretation](source/occurrences/cananea.py) use NumPy, pyproj, Shapely 2.1, pyogrio, lxml and pypdfium2 in addition to the wider project dependencies. With the existing local source caches, run `python mines.py`, `python associations.py`, `python yearbook_gaps.py --write`, then `python public_release.py`. Run `python check_workings.py --sources` for [row checks and source replay](source/occurrences/check_cananea.py) and `node public-check.cjs` for the browser routes.
