# China · following a name from the inventory into the mine

[Compare Piaotang](https://syntaxswine.github.io/mineral-globe/#registers/qin/facilities/CHN0909) · [Read the fluorite row](https://syntaxswine.github.io/mineral-globe/#registers/qin/analyses/L57) · [Test K/Rb](https://syntaxswine.github.io/mineral-globe/#registers/qin/checks/L57-KRb) · [Inspect the cassiterite range](https://syntaxswine.github.io/mineral-globe/#registers/qin/limits/S7)

Two Chinese GIS features bear the name **Piaotang Mine**. The USGS describes CHN0867 as tungsten in Dayu and CHN0866 as tantalum in Yichun. Their approximate points share a longitude and differ by 0.09° of latitude, about 10 km. Both plot inside Dayu in the 2017 county layer. The 2024 Yearbook entry CHN0909 agrees with the tungsten operator, commodity and county. Its marker references the mine area. Neither point locates a sampled vein, and there is no reason to move the tantalum point onto the tungsten one.

## Reading the two inventories

* [China GIS](https://doi.org/10.5066/P9HK2K8I) and [Indo-Pacific GIS](https://doi.org/10.5066/P13YRCDU) supply time-specific facility and project files. Dates in the cited reports vary. Compare the [GIS source features](Vugg-Baksan-features.csv), [original grouping](Vugg-Baksan-sites.csv), [coordinate review](Vugg-Qin-positions.csv) and [project decisions](Vugg-Qin-projects.csv).
* [USGS Minerals Yearbook](https://doi.org/10.5066/P1KEQASH) supplies the [entries](Vugg-Yearbook.csv). The [China review](Vugg-Qin-facilities.csv) covers 349 IDs across 391 entries. The [entry details](Vugg-Qin-evidence.csv) include the publication's capacity, units, shared-capacity field, owner array, reported shares and two citation fields. Row numbers include the header. Preserve blanks, NA, estimate codes and missing-share sentinels. Do not add shared capacities or treat capacities as production.
* **88 IDs also occur in the older GIS numbering system.** Treat each ID as scoped to its own inventory. Search for candidates with at least one shared commodity plus either a common name word after excluding generic words, or an exact normalized operator or equity-owner match to an older operator. The normalization strips common company terms and punctuation. The code lists the exclusions. These signals can miss transliterations, subsidiary changes and different commodities at one site.
* The comparison table keeps automatic leads separate from explicit choices. Geography, operator, commodity, prior decisions and counterevidence can be rechecked with the entry IDs and the GIS feature IDs. There are 58 new references, including two to facilities with paired positions, and the existing Fengshan reference. These 59 IDs point to 52 map records. In particular, a reference can cover several products or a corporate operating area. **290 IDs remain open**, including seven specific conflicts, 119 with lexical or company leads and 164 without a hit. The [worldwide backlog](Vugg-Yearbook-gaps.csv) now contains 5,380 unplaced IDs in this inventory alone.

Useful negative results include [Dangping](https://syntaxswine.github.io/mineral-globe/#registers/qin/facilities/CHN0907), where Dayu, Chongyi and the GIS wording disagree, and [Sareke](https://syntaxswine.github.io/mineral-globe/#registers/qin/facilities/CHN1054), where a Wuqia description accompanies a point in Yizhou near Hami. At Pulang the selected point lies in Shangri-La in ADM3, while Deqen County remains in the GIS description. Keep the link provisional. A named concession outline with a survey date would discriminate between the possible locations.

## Where two positions survive

The 811 Chinese facility features reduce to 573 USGS IDs and 600 distinct within-ID positions. Of these IDs, 546 already had one usable point and one failed the country check. For the other 26, group on exact reported coordinates. Use the WGS84 inverse geodesic from the first point. Project to EPSG:6933 and require strict containment in an original valid [Tang and Werner polygon](Vugg-footprint-sources.csv) of at least 100 m². Use the intersection of the sets of polygons across all positions. Six IDs have a shared footprint, identical facility name, operator and division, USGS flag E on both coordinates and both points inside China. Display the first in source order and keep the second selectable. The original GIS review remains intact.

| Facility | GIS ID | Separation in m | Shared polygon |
| --- | --- | ---: | --- |
| Tongshankou | CHN0682 | 11.1 | TW-35588 |
| Chengmenshan | CHN0844 | 24.2 | TW-35977 |
| Fujia | CHN0941 | 199.8 | TW-978 |
| Hongtoushan | CHN0978 | 11.1 | TW-40466 |
| Linglong | CHN1392 | 11.1 | TW-70774 |
| Sanshandao | CHN1470 | 137.8 | TW-38417 |

The unit is a source facility. The polygon may encompass multiple excavations and other infrastructure. Twenty IDs still have competing positions, including a three-position Arehada record. Retain the source positions without a new marker. The independent [public footprint table](Vugg-footprint-points.csv) tests every plotted position, including the six secondary ones.

### Boundary credits and limits

[Vugg-Qin-boundaries.csv](Vugg-Qin-boundaries.csv) is a separate derived database offered under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains information from [geoBoundaries gbOpen](https://www.geoboundaries.org/), Lee Beryman and [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright). ADM1 is 2019 geoBoundaries and Wikimedia Commons, public domain. ADM2 is 2017 National Administration of Surveying, Mapping and Geoinformation of China and Revolutionary GIS, PDDL. ADM3 is 2017 Lee Beryman and OpenStreetMap, ODbL. Links and hashes for every full geometry file and its API metadata appear in the [source register](Vugg-Qin-sources.csv).

Intersect all 600 facility positions and 59 mapped Chinese projects with each layer independently. Each hits array preserves shape name, shape ID and one-based file ordinal. Strict containment leaves four ADM1 blanks and one blank in each other layer. The ADM3 file contains 2,864 features against 2,867 in the API metadata. Use the saved file. No current hierarchy, location precision or jurisdictional determination follows from these tests.

## What the company reported

[Jiangxi Copper's 2024 annual report](https://en.jxcc.com/uploadFiles/file/20250430/b393e724d4b840bb98e11cccd75d5771.pdf#page=40), printed p. 38 §3, names five operations. The [output table](Vugg-Qin-output.csv) converts each reported quantity to tonnes of copper in concentrates by multiplying by 10,000. The displayed values sum to **199,700 tonnes**. Count each line once across its comparison IDs. At Yongping, 0.66 divided by 0.76 yields 86.84% versus the printed 85.84%. The rounded inputs cannot establish the cause. Wushan appears in the output table, but the report does not resolve its competing coordinates.

## From project to operating status

The [project register](Vugg-Qin-projects.csv) compares every attribute, object ID and point of 386 Chinese exploration, 884 Indo-Pacific exploration and 285 Indo-Pacific development features between the USGS geodatabase and its ArcGIS layer package. These distributions share a publisher. Agreement checks extraction and version consistency only.

Keep the 59 Chinese feasibility or pre-production references and 136 Indo-Pacific mine and quarry development references that pass the country screen. The latter include five listed inactive. The GIS metadata defines DsgAttr07 differently across layers. It holds the seventh Chinese commodity, the Indo-Pacific development product or the Indo-Pacific exploration locality. DsgAttr09 is the source year. Of the 195 markers, 156 carry A and 39 carry E. Neither flag establishes current operation.

| Publisher geography | Markers | Publisher geography | Markers |
| --- | ---: | --- | ---: |
| China | 59 | Bhutan | 50 |
| Mongolia | 24 | Philippines | 21 |
| Malaysia | 11 | Papua New Guinea | 9 |
| Bangladesh | 7 | Burma | 3 |
| Vietnam | 3 | Korea, South | 2 |
| Solomon Islands | 2 | Sri Lanka | 2 |
| New Caledonia | 1 | New Zealand | 1 |

Keep 1,037 exploration, inactive or preliminary listings, 174 hydrocarbon entries, 141 other development features and one tailings facility off this layer. Another seven require geographic review, including Chatham Rise and Solwara 1. A terrestrial boundary cannot adjudicate a seabed project. A project may overlap a facility, historical working or permit elsewhere in the atlas.

[Talisman](https://syntaxswine.github.io/mineral-globe/#registers/qin/projects/NZd02) is a 2022 feasibility reference inside permit 51326 in [both New Zealand title editions](Vugg-Waikato-inside.csv), 167.12 m from the edge. [QMAP M1759](Vugg-QMAP-neighbours.csv) lies 286.53 m away. These are separate observations. A surveyed portal or a plan naming both references could support a closer identification.

## A chemical check at Piaotang and Maoping

Hélène Legros, Université de Lorraine, 2017, [doctoral thesis on the tungsten and rare metal hydrothermal systems of southern Jiangxi](https://docnum.univ-lorraine.fr/public/DDOC_T_2017_0266_LEGROS.pdf#page=242), chapter 4, is the analytical source. The [later article](https://doi.org/10.1016/j.chemgeo.2018.11.021) is a follow-up lead. The table findings below refer specifically to the thesis.

1. [Review the methods](Vugg-Qin-archive.csv). The author selected two-phase aqueous inclusions for LA-ICP-MS. The GeoLas 193 nm laser and Agilent 7500c instrument used NIST 610 for calibration and NIST 612 for checks. Sodium was derived from microthermometric salinity and charge balance. Concentrations inherit that calibration. Comparing Na with the same salinity cannot independently validate the fluid. Review the Sn and Ca host corrections before using cassiterite or fluorite analyses.
2. [Table 7](Vugg-Qin-analyses.csv), printed p. 241, PDF 242, lists 32 Maoping and 29 Piaotang analyses. The [1,220 cells](Vugg-Qin-cells.csv) comprise 61 salinities, 976 elemental concentrations or limits and 183 ratio fields. There are 501 numeric element entries and 475 less-than values. Preserve all 29 ratio dashes, even where a calculation from other cells is possible. L1 to L61 are local line numbers. The source supplies no field or laboratory ID for joining an individual row to another table.
3. [Table 6](Vugg-Qin-thermal.csv), printed p. 237, PDF 238, contains 14 groups. Twelve numeric N fields sum to 364. Two rows have footnote c. Keep phases, modes in parentheses and the cases where a printed mode of 340 °C exceeds a printed maximum of 338 or 325 °C. Homogenization is distinct from trapping temperature.
4. [Compare the salinity intervals](Vugg-Qin-limits.csv) in wt% NaCl equivalent for the eight corresponding aqueous deposit, host and generation groups. Count a boundary value as inside. **23 of 61 lie outside**. These are population-level discrepancies. Selection, grouping and transcription could all matter. Keep reported salinities and resist assigning a spot temperature or a reconstructed recipe.

| Deposit and generation | Table 6 range | Table 7 range | Outside |
| --- | ---: | ---: | ---: |
| Maoping quartz 2-III | 0.4–9.0 | 0.5–6.0 | 0/6 |
| Maoping cassiterite 1-III | 5.8–11.2 | 8.3–10.0 | 0/7 |
| Maoping quartz 4-IV | 7.7–12.6 | 9.0 | 0/5 |
| Maoping fluorite 1-VI | 8.1–11.1 | 1.0–9.6 | 2/4 |
| Maoping topaz 4-VI | 5.6–7.0 | 6.4 | 0/10 |
| Piaotang quartz 1-I | 0.4–3.8 | 0.9–5.2 | 5/8 |
| Piaotang cassiterite 1-I | 2.4–6.2 | 6.2–10.3 | 9/11 |
| Piaotang fluorite 1-II | 0–7.7 | 4.7–10.0 | 7/10 |

### Which ratio was printed?

For a pair of numeric ppm values divide A by B for the mass quotient. Multiply by atomic weight B divided by atomic weight A for a molar ratio. Use Li 6.94, Na 22.98976928 and K 39.0983 from [CIAAW](https://www.ciaaw.org/atomic-weights.htm) and the [abridged table](https://www.ciaaw.org/abridged-atomic-weights.htm). These are fixed conventions for the calculation. No sample isotope analysis enters the screen.

For each printed ratio p and computed value x, the [checks](Vugg-Qin-checks.csv) count agreement when the absolute difference is at most half the last displayed unit of p plus a chosen fraction of x. The fractions 5%, 10% and 15% test sensitivity to rounding. They have no statistical confidence interpretation. Keep any censored numerator or denominator out of the point comparisons.

At 10%, of 107 testable labels printed as molar, 69 fit only molar, 25 only mass and 13 both. The mass-only group includes 16 Na/Li and nine K/Na. The mass-only **count** stays at 25 under all three screens, but just **23 rows of the ratio table** remain in that group every time. L30 and L33 Na/Li enter between 5% and 10% while L36 and L60 K/Na become compatible with both. For the 46 testable K/Rb ratios printed on a mass basis, 37 fit and nine fall outside at 10%.

**L57, Piaotang fluorite 1-II.** Na 12,000 and Li 260 ppm give 46.15 by mass and 13.93 by mole. The table prints 45.9. K 5,200 ppm with Rb below 69 ppm requires K/Rb above 75.36 on the displayed values, yet the table prints 25. L56 gives 24. Later in the block, L59, L60 and L61 print 14, 26 and 43. The preceding lines yield 13.64, 26 and 43.08. A displaced cell is worth checking. Both adjacent tests stay within one host and generation. No cell was moved or filled. The most useful next record is the original integration worksheet with inclusion IDs, unrounded concentrations, ratio formulas, salinity assignment and stage notes.

### Three kinds of sequence

The [growth register](Vugg-Qin-growth.csv) records 21 ordered relations and one coeval occurrence. For example, Maoping fluorite 1 and kaolinite are coeval in G11. The order of names carries no time direction. Follow G12 for the subsequent porous fluorite.

[Liu et al. 2021](https://doi.org/10.3390/min11080883) provide a second Piaotang scheme. The [underground sample table](Vugg-Qin-galleries.csv) gives 12 sample IDs across the 268, 328 and 448 m levels, with 370 SEM cathodoluminescence images in total. G18–G22 link directly to textures and figures. Keep that study's Q1, Q2 and Q3 labels separate from the thesis's numbered generations. Gallery level, image count and relative growth order have different meanings. The links show how to return to a locality without assigning the laser rows to a PT17 sample. These supplementary observations remain in the mine register, separate from the pooled growth network and any Vugg settings.

## Replay and provenance

The [source register](Vugg-Qin-sources.csv) lists retrieval metadata, paths, file sizes and SHA-256 digests. For studies the passage fingerprint covers the cited PDF page's whitespace-normalized PDFium text. Figure locators still require viewing the page. The program reads the 61 × 20 laser grid by word position and checks it against a separate PDFium reading order. Merged host labels must align with the midpoints of their row blocks. The cell register records the nominal column centre and actual row top in PDF points.

In [qin.py](source/occurrences/qin.py), start with `projects`, `positions`, `boundaries` and `review`. The [study reader](source/occurrences/qin_studies.py) contains the extraction, named calculations and locators. For two source formats use the geodatabase and the corresponding layer package p20 directory. Verify each archive with its ScienceBase MD5 before processing. A conservative access-parameter screen substitutes a SHA-256 digest for 115 project citations and 33 Yearbook reference fields. To replay, take the named field in the original row, collapse whitespace to single spaces, trim, encode UTF-8 and hash. A match confirms the citation text, without asserting that the cited URL is live.

With the source cache restored, run `python check_workings.py --sources` in `source/occurrences`. This calls [check_qin.py](source/occurrences/check_qin.py) and checks public hashes, coordinates, entries, phase groups and recomputed ratios. The desktop and mobile checks also exercise the new controls. Source archives, complete papers and original working directories are not redistributed.
