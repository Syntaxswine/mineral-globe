# Which African deposits have evidence of mining?

[Open Kapoeta](https://syntaxswine.github.io/mineral-globe/#mine/MXA-61446) · [Country counts](Vugg-MinEx-countries.csv) · [Review all 1,888 decisions](Vugg-MinEx-review.csv) · [Source register](Vugg-regional-sources.csv)

A reader searching for the goldfields of South Sudan can now start with two records. Neither is a census of pits. MinEx ID 61446 groups alluvial workings at Kapoeta. The [country list, p. 50, row 38](https://minexconsulting.com/wp-content/uploads/2025/12/WB-Report-list-of-Mineral-Deposits-in-Africa-sorted-by-Country.pdf#page=50) gives startup as “pre 2006”. The [commodity list, p. 29, row 27](https://minexconsulting.com/wp-content/uploads/2025/12/WB-Report-list-of-Mineral-Deposits-in-Africa-sorted-by-Commodity.pdf#page=29) carries the same ID. [World Bank Appendix B, PDF p. 332](https://openknowledge.worldbank.org/bitstreams/f5455d95-9344-4314-a95c-d7d9d890c234/download#page=332) also groups the placer under Kapoeta. The [Enough Project, April 2020, p. 1](https://enoughproject.org/wp-content/uploads/CriminalizationSouthSudansGoldSector-EnoughProject-April2020.pdf#page=1) describes mining across a wider region. The point cannot locate any particular party, shaft or current activity.

## Decision order

| First applicable result | IDs | Treatment |
| --- | ---: | --- |
| No qualifying mine status | 871 | Retain the two source addresses. Some projects have dates in a startup column. A forecast alone cannot establish mining. |
| Outside the named map unit | 11 | Review country, coast, boundary and transcription individually. Retain offshore references here. |
| Exact position shared with another source ID | 84 | Keep all IDs in the review. No preference among same-position records. |
| Map | 922 | A rounded deposit or district reference with an explicit mine status. |

The two listings span 46 country labels with records. The map gains references in 43 countries. No ID qualified for Guinea-Bissau, Libya or Somalia. The status rule accepts operating or closed mines, care and maintenance, old mines, historic workings and named past producers, including restarts or current studies. It retains uncertainty in the printed operating labels. The screen can miss old workings in exploration entries. It does not verify tonnage, dates, ownership, extraction of each commodity or present status.

The two lists use different orders and layouts. They are editions of a single compilation. We joined by original deposit ID. The 1,888 IDs, deposit names, latitude and longitude, primary commodity and startup and shutdown strings agree. One status ends mid-sentence in the commodity list for ID 54594. The longer country-list entry explicitly questions continued operation. A header may also give an inaccurate subtotal. Count the IDs in the body. The coordinates are printed to 0.01 degree, roughly kilometre scale. We use them as geographic degrees, with datum unconfirmed, and require strict containment in the original [Natural Earth 1:10m map units](https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_map_units.zip). The public census still contains overlapping records from multiple surveys.

### Source conflicts worth following

- **Togo.** MinEx 104235 places the Hahotoé–Kpogamé–Kpémé label under Ghana. [USGS 2019, Table 2](https://pubs.usgs.gov/myb/vol3/2019/myb3-2019-togo.pdf#page=3) separates mining at Hahotoe and Akoumape from a processing plant at Kpeme in Togo. The [field study](https://eqa.unibo.it/article/download/13435/14621/54433#page=1) distinguishes the two functions as well. Keep the composite coordinate off-map. Inspect [PH-1212](https://syntaxswine.github.io/mineral-globe/#mine/PH-1212) and Yearbook TGO0009 independently.
- **Zimbabwe.** Globe and Phoenix ID 1734 has positive latitude 18.95 in both downloads. A sign error is plausible. No automatic flip. ID 1752 for Redwing also misses the map unit. A survey tying each to a named shaft or boundary would give stronger evidence.
- **Glenover.** Compare [MXA-101641](https://syntaxswine.github.io/mineral-globe/#mine/MXA-101641) with [PH-1144](https://syntaxswine.github.io/mineral-globe/#mine/PH-1144). The older USGS [phosphate register, sheet row 1146](Vugg-phosphate.csv) gives 27.35° E, 24.68° S and cites MASMILS. MinEx gives 27.16° E, 23.87° S. The [2012 project report, PDF p. 8](https://galileoresources.com/wp-content/uploads/Glenover-Geological-and-Resource-Report-3-August-2012.pdf#page=8) describes a pit roughly 200 m wide. [PDF p. 20](https://galileoresources.com/wp-content/uploads/Glenover-Geological-and-Resource-Report-3-August-2012.pdf#page=20) assigns Lo27 to surveyed collars. [Table 10, PDF p. 51](https://galileoresources.com/wp-content/uploads/Glenover-Geological-and-Resource-Report-3-August-2012.pdf#page=51) puts the block model origin at 16,395 m east and −2,640,930 m north. Take the printed east and north convention, a southwest corner and an unrotated 12 × 13 grid of 30 m cells. The centre is 16,575, −2,640,735 m. Inverse transverse Mercator on WGS84, central meridian 27° E, scale 1, no false offsets, gives 27.16273° E, 23.86851° S. Geodesic distances are about 323 m for MinEx and 91.9 km for the older position. This favours MinEx at deposit scale. Applying the collar grid to the model is an assumption and a different survey specification elsewhere in the report warrants checking. Seek original collar coordinates. Retain both sources and flag the older one on both cards.

## Can colour identify a growth event?

[Ollila (1986), pp. 6–8](https://www.geologinenseura.fi/sites/geologinenseura.fi/files/sgs_bt_058_2_pages_003_011.pdf#page=4) compares light and dark portions of cassiterite. [46 zone rows](Vugg-MinEx-cassiterite.csv) retain 414 oxide percentages and the reported totals. Each row averages two spots. The author used an ARL-SEMQ microprobe at 15 kV, 20 nA on brass and 20 seconds counting time. Table 1 continues over two pages. Preserve the sample code, zone, page and column pair, including 16802 at the end of Leeuwpoort. Group means are excluded.

| Solid samples | Pairs with higher WO₃ in dark portion | Pairs examined |
| --- | ---: | ---: |
| [Rooiberg](https://syntaxswine.github.io/mineral-globe/#mine/MXA-45154) | 2 | 4 |
| Union | 0 | 4 |
| [Zaaiplaats](https://syntaxswine.github.io/mineral-globe/#mine/MXA-34131) | 7 | 7 |
| Leeuwpoort | 6 | 8 |

Nine independently rounded values and a rounded total permit up to 0.05 percentage points of difference at two decimals. Four exceed this check. For Rooiberg 06377-7 light, the sum is 101.10 and the page prints 100.10. The Zaaiplaats differences are +0.14 and +0.09 for the two zones of 06377-158 and +0.08 for 06377-45 light. Keep the printed cells intact. Zeroes do not prove absence.

The [Zaaiplaats inclusion study](https://syntaxswine.github.io/mineral-globe/#registers/veld/ranges/ZP-1) describes separate material. A trend in solid WO₃ cannot estimate dissolved tungsten, tell which band came first or identify the matching quartz generation. A useful next observation would be a mapped section through a dated or oriented growth zone with fluid inclusions tied to the same texture.

## Reproduce

Credit for the Africa compilation goes to [MinEx Consulting](https://minexconsulting.com/mineral-resources-of-africa/) and Pietro Guj, Richard Schodde, Boubacar Bocoum and James Cust, [*Mineral Resources of Africa*](https://www.worldbank.org/en/topic/extractiveindustries/brief/mineral-resources-of-africa), © 2025 International Bank for Reconstruction and Development / The World Bank. The atlas screens selected facts and produces its own index. The report describes its reuse terms on PDF p. 4. Consult the original publishers for rights in their publications. No original PDF is included.

[Regional sources](Vugg-regional-sources.csv) identify the two supplements, publication, landing page and boundary dataset. [Additional checks](Vugg-MinEx-checks.csv) give page and source fingerprints for the follow-ups. Under source/occurrences restore each named file to portal78 with its URL in the adjacent .url file. Keep ne-units.zip in the parent directory. Run python check_minex.py --write, python mines.py, python water_mines.py, python public_release.py and python check_workings.py --sources in the normal build environment. [The reader](source/occurrences/minex.py) uses PDF text boxes and first baselines. [The verifier](source/occurrences/check_minex.py) also uses a separate layout-text pass to check each printed row, including four wrapped Central African Republic records. The two passes share Poppler. Always recheck against the rendered page after a change of edition.
