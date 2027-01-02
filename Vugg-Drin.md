# When the stream is inside and the mine is outside

[Start at Kçira](https://syntaxswine.github.io/mineral-globe/#registers/drin/kcira/DRF-KM) · [Explore Earth](https://syntaxswine.github.io/mineral-globe/#drin) · [Compare vein waters](https://syntaxswine.github.io/mineral-globe/#registers/drin/populations/Frashtan-late)

The copper study describes surface and waste at the abandoned mine and a vein in a dry stream. With its printed coordinates, the **mine** station falls about **54 m outside** the old area. The **stream** lies **209 m inside**. Using containment to identify the mine would select the stream. A historical gallery plan tied to the survey grid, or field notes identifying a particular opening, would help decide what part of the mine the station represents. A field visit to waste need never enter the underground footprint.

[Station DMS](Vugg-Drin-stations.csv) · [Geometric comparison](Vugg-Drin-kcira.csv) · [Váczi-Lovász et al., 2024, PDF pp. 6–8](https://doi.org/10.3390/min14020195) · [ASIG historical layer](https://geoportal.asig.gov.al/geonetwork/srv/api/records/637f72ff-48db-4229-8f19-fa34b00f9f3c)

The mineral map adds a third location, DRD-113. Its printed easting and northing (4,402,250 and 4,653,350 m) lie along the diagonal of DRM-23 to the nearest metre. The transformed edge misses by 0.004 m. That number measures the arithmetic, well below the map's resolving power. The field positions are about 606 and 241 m from the resource reference. Thirra vein 6c is a separate comparison with DRD-111. We assume WGS84 for the paper coordinates and retain the original notation.

## What is counted

| Evidence | On Earth | Withheld | Meaning |
|---|---:|---:|---|
| Albanian historical areas | 63 | 2 | 31 copper, 22 coal, seven iron, two iron–nickel, one salt. A control zone and hazard feature stay off. See the apparent field swap on DRM-9. |
| Albanian extraction permit areas | 573 | 7 | 505 labelled active in the map. Other statuses include revocation and expiry. Exploration held separately. |
| Albanian resource references | 861 | 50 | Two coordinate representations pass or fail the grid check. |
| Albanian literature stations | 10 | 0 | Three copper study locations and seven outcrops for the calcite study. |
| Lebanese gravel quarry areas | 7 | 0 | One Nabatieh extract. Only interior labels shown. |
| **References** | **1,514** | **59** | One operation can generate many records. |

[Site decisions](Vugg-Drin-sites.csv) · [Country comparison](Vugg-Drin-coverage.csv) · [Historical fields](Vugg-Drin-history.csv) · [Sixteen Yearbook leads](Vugg-Drin-yearbook.csv)

These references stay outside the main inventory. Albania has 47 existing records. Lebanon has six, all missing commodity assignments. Leave the 11 and five unplaced Yearbook IDs open. A nearby permit can belong to another part of the same company. Never copy gravel across records by proximity.

## Can we follow an authorisation through time?

The [AKBN register dated 7 July 2026](https://www.akbn.gov.al/wp-content/uploads/2026/07/Rregjistri-i-lejeve-minerare-07.07.2026.pdf) lists 520 numbered rows including exploration R501. Read the [cells and boxes](Vugg-Drin-register.csv) beside the [ASIG permit layer](https://geoportal.asig.gov.al/geonetwork/srv/api/records/499865be-c2c5-4648-9817-3e9969bb4357). Compare identifiers after removing the agency prefix. Keep slash suffixes, even a doubled slash. If there is no exact match, compare the leading digit string only as a lead.

* [441 exact IDs, 68 stem-only candidates and 11 unlinked rows](Vugg-Drin-links.csv). A polygon ID can recur, so count distinct register rows. Only 198 give a single candidate marked active with matching locality, material, numeric date parts and area in km². Locality and material comparisons strip accents, punctuation and case. None of the tests demonstrates extraction.
* [2025 shapes](Vugg-Drin-previous.csv) and [2026 shapes](Vugg-Drin-permits.csv) yield [584 same-ID pairs](Vugg-Drin-editions.csv). Of those, 578 agree to within one millimetre by discrete symmetric Hausdorff distance in EPSG:6870. Six cross-pairs compare different pieces of permit 583/1. Permit 1835 repeats a shape under DRP-406 and DRP-559. Keep every source feature. The four new unmatched features and unmatched older DRA-22 are edition differences, without an inferred opening or closure.
* The [geometries](Vugg-Drin-geometry.csv) preserve polygon rings. 58 permit labels fall outside their areas. Use an interior representative point there and retain the original label. Amber outlines mark old areas. Mint outlines mark permits. Repeat KML queries at different sizes agree byte for byte on the old and 2026 layers. This tests those requests only.
* [743 shared areas](Vugg-Drin-overlap.csv) use a minimum overlap of 1 m². The screen includes [131 administrative areas](Vugg-Drin-zones.csv) for context only. [162 point comparisons](Vugg-Drin-point_links.csv) distinguish 157 inside from five at an edge within 1 m. Neither threshold measures positional accuracy. The data cannot establish present safety or access.

## Two positions for one place

For the [mineral map](https://geoportal.asig.gov.al/geonetwork/srv/api/records/2d15960a-6c3e-48d9-8a82-2c92b1b3d09a) test Albanian 1987 zone 4 (EPSG:2462) against the published KML. This is an inference about the [printed grid](Vugg-Drin-grid.csv). 861 positions agree within half a metre, a consistency screen for duplicated coordinates on a 1:200,000 map. Seven of the [50 discrepancies](Vugg-Drin-conflicts.csv) also change district in our coarse screen.

[Paç 4,5](https://syntaxswine.github.io/mineral-globe/#registers/drin/deposits/DRD-494) shows the risk. The map places it in Tropojë, about 82 m from the Paç 1–6 permit. The printed grid gives Librazhd, 122.4 km away. Register rows R133 and R194 support the northern district by name. A detailed deposit sheet could establish which coordinate belongs to the occurrence. Both candidates remain off Earth.

For [Lebanon](https://www.arcgis.com/home/item.html?id=316c53aa8abb40f58d31731e08ec5f2b), credit the American University of Beirut. Two service exports repeat the same seven features byte for byte. DRQ-2 and DRQ-3 at Mazraat Bsaffour cross a [coarse district boundary](Vugg-Drin-districts.csv). Keep the survey district. These checks establish neither national coverage nor present operation.

Administrative screens use [geoBoundaries](https://www.geoboundaries.org/) gbOpen LBN ADM2 (public domain) and ALB-ADM2-67620474 (published November 2, 2026, [CC BY 2.5](https://creativecommons.org/licenses/by/2.5/), derived from Albania districts blank 2.svg by Krzysztof Zajączkowski (Malyszkz), based on a map by Golbez with updates by Albinfo). Intersections and shares are derived here. Albanian source credit goes to ASIG, AKBN and SHGJSH. The [source register](Vugg-Drin-sources.csv) preserves metadata endpoints and queries.

## What the inclusions can tell us

[de Graaf et al., 2019](https://doi.org/10.1306/02151918034) report seven outcrops in [Table 1](https://research.vu.nl/ws/portalfiles/portal/272099899/Fluid_flow_evolution_in_the_Albanide_fold_thrust_belt.pdf#page=6). The PDF text layer turns coordinate primes into 9 and 99. We checked the rendered table, retaining the extraction alongside DMS. [Table 2](https://research.vu.nl/ws/portalfiles/portal/272099899/Fluid_flow_evolution_in_the_Albanide_fold_thrust_belt.pdf#page=15) contains 36 vein rows and five hosts. MU4 lacks a carbonate pair, so 35 vein rows have both solid values. The [164 cells](Vugg-Drin-cells.csv) preserve blanks, printed values, units and boxes.

The Amsterdam measurements release **bulk inclusion water** by crushing calcite, then measure isotope ratios by TC-EA continuous-flow isotope ratio mass spectrometry. See PDF pp. 6–7 for preparation and standards (reported 1 SD of 0.23‰ for oxygen and 1.30‰ for hydrogen). Keep water on VSMOW separate from calcite on VPDB. These are direct fluid observations. Individual entrapment events, solute concentrations and a complete starting recipe remain unknown.

| Frashtan stage | [Sample IDs](Vugg-Drin-samples.csv) | Median water δ¹⁸O, ‰ | Median water δ²H, ‰ |
|---|---|---:|---:|
| Prefolding 2 | FR1, FR4 | −3.45 | −38.0 |
| Synfolding | FR2, FR3.1, FR3.2 | −6.90 | −47.9 |

Both medians fall. FR3.1 and FR3.2 share an orientation and might represent repeated sampling. For the [26 paired waters](Vugg-Drin-populations.csv), the graph shows each row and recomputes ordinary least squares of hydrogen on oxygen, without weighting. Excluding possibly recrystallised TE1 moves the six-row synfolding medians from −6.05 and −44.1 to −6.4 and −46.3 across five rows. JG2, TE6 and TE7 retain unknown timing. Compare the order evidence on PDF pp. 8, 10–11 with Fig. 4C before inferring a regional sequence.

The [14 growth observations](Vugg-Drin-growth.csv) separate nine copper-study observations from five vein relations. The [108 pyrite analyses](Vugg-Drin-epma.csv) belong to solid material. In [Table 2, PDF pp. 14–16](https://doi.org/10.3390/min14020195), Fe, S and totals use weight percent. Other columns use ppm. Of [1,620 assay cells](Vugg-Drin-assays.csv), 935 fall below detection and 685 are numerical, counting totals. Only 25 rows give numerical Co and Ni. The numerical mass sum adds trace ppm divided by 10,000 to Fe and S. Compare P15-23 at 100.771 wt% with the printed 100.87. Preserve the difference without inventing concentrations for censored cells.

## Replay

From `source/occurrences` run `python drin.py` and `node check_drin.cjs` for the public tables, geometry, interface routes, cross-links and analytical values. Run `node check_drin.cjs --browser` with Playwright and Chromium for offline mobile and desktop interaction. Set CHANNEL to msedge to use Edge.

For original-source replay, place matching bytes from the 27 [source receipts](Vugg-Drin-sources.csv) under the named files in local `gulf35/`, with each URL as UTF-8 in a sibling file with `.url` appended. Use the release's inventories, PyMuPDF 1.27.2.3, Shapely 2.1, NumPy and pyproj. Run `python drin.py --sources` to compare without replacing tables. The [62 page checks](Vugg-Drin-pages.csv) include extracted text and grayscale at 144 dpi. A changed service or renderer requires investigation before regeneration. The [map builder](source/occurrences/drin.py) and [laboratory transcription](source/occurrences/drin_study.py) separate machine comparisons from reviewed readings. A successful replay cannot authenticate the inferred datum or settle the open identities.
