# Reading the map

[Quarries on Barbados](https://syntaxswine.github.io/mineral-globe/#registers/landing/sites/BBQ-11) · [Bukuka pit 18](https://syntaxswine.github.io/mineral-globe/#registers/landing/section/14) · [A frozen inclusion in Spain](https://syntaxswine.github.io/mineral-globe/#registers/landing/quartz/LC129-10-01) · [The exception at Ojo Vecino](https://syntaxswine.github.io/mineral-globe/#registers/landing/factors/51919-Te) · [El Cobre in two countries](https://syntaxswine.github.io/mineral-globe/#registers/landing/growth/ES1)

## Where should the Arawak pin go?

The [USGS MRDS entry 10062303](https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10062303) names Saint Lucy. Its point falls in Saint Michael. [Donovan, 2005, p. 25](https://www.mona.uwi.edu/geoggeol/JamGeolSoc/CJES%20Web%20page/CJESpdf/CJES%2038-3%20-%20Donovan.pdf#page=5) gives 13°17′6″N, 59°38′47″W as directions to the Arawak cement plant. That is in Saint Lucy, **18.35 km** from the MRDS coordinates. The [development plan, §3.10.3.1](https://www.barbadosparliament.com/uploads/sittings/attachments/Barbados%20Physical%20Development%20Plan%20Amendment%20October%202023%20-%20Part%20A.pdf#page=143) distinguishes the supplying quarry at Checker Hall. [USGS, 2024, table 2](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-barbados.pdf#page=4) gives plant capacity. Neither plant directions nor capacity locates an excavation.

Keep the original point and its production history in the [location checks](Vugg-Landing-checks.csv). Withhold the point from the globe. The nearest repeated survey mark to the plant directions is 669 m away. A lease map or operator's plan tying a working to the plant would decide much more than that distance. At Chapel the field stop on p. 28 lies 414 m from BBQ-11. It offers a plausible comparison, with no second pin.

### Count areas before counting mines

[Map 14, large printing](https://www.barbadosparliament.com/uploads/sittings/attachments/Barbados%20Physical%20Development%20Plan%20Amendment%20October%202023%20-%20Part%20A.pdf#page=227) and [smaller printing](https://www.barbadosparliament.com/uploads/sittings/attachments/Barbados%20Physical%20Development%20Plan%20Amendment%20October%202023%20-%20Part%20A.pdf#page=145) in the Barbados Physical Development Plan amended October 2023 repeat the same 2016 survey. The second printing tests whether the mark survives reproduction. It supplies no independent field confirmation.

| Survey category | Areas on globe | Limits |
|---|---:|---|
| Existing limestone quarry | 22 | Status belongs to the survey date. |
| Closed quarry | 7 | Material unspecified. |
| Sand / clay mine | 2 | The legend combines the two products. |

These 31 shapes replace a single placeable record in the country count, a net increase of 30. The [coverage table](Vugg-country-coverage.csv) still flags Barbados as a single inventory. A site may have several shapes. Names indicate adjacent text, with no assignment of ownership. The [2020 ICZM plan, p. 192](https://coastal.gov.bb/wp-content/uploads/2023/04/ICZM-Plan_Vol2_Seg2_Final.pdf#page=106) discusses about 16 registered quarries. Its parishes for Black Bess and Lears differ from the parish tests on similar map labels. The names remain separate observations.

1. Read the two native JPEGs at 1655 × 2144 and 1280 × 1468. The [code](source/occurrences/landing.py) gives the color thresholds and minimum component sizes in `samples`. Select a classified pixel nearest the component centroid. Close gaps in the yellow hatching before choosing a pixel from the original fill. Exclude oil, gas and potential resources. The [area register](Vugg-Landing-sites.csv) uses zero-based pixel boxes in left, top, width, height order. Very small grey marks near (757, 1426) and (522, 1762) fall below threshold. The list may be incomplete.
2. Reserve BBQ-14, a five-pixel limestone core without a separate counterpart. Omit a nested five-pixel fragment from the small print. Check the other 31 one-to-one pairs for color and position by fitting an affine transform to all *other* paired marks. Largest residual in small-print pixels is 1.21. The globe only receives the rows with a site key.
3. Fit 5,819 shoreline pixels against the positive-height edge of Copernicus GLO-30 tile N13 W060. Use robust iterated nearest points in WGS 84 / UTM zone 21N. For X = u − 830 and Y = v − 1070, east = a + cX + eY and north = b + eX − cY. The [fits](Vugg-Landing-fits.csv) give a and b as east and north. Repeat against the alternate geoBoundaries outline and omit each of eight angular sectors in turn for each reference. Full-fit 95th percentiles of nearest-edge distance are 42.29 and 61.44 m. The largest change of a marker across 18 solutions is 32.1 m. These measure sensitivity of the registration. They cannot quantify the error of a conceptual quarry outline.
4. All 32 candidate positions are inside the alternate coastline and on positive terrain. At Gemswick, BBQ-30, the coarse global polygon misses the point. The [land checks](Vugg-Landing-terrain.csv) show 57.2 m elevation and 790.4 m to the nearest DEM shoreline cell. Keep the point under Barbados with its [country polygon exception](Vugg-point-review.csv) intact. This explains the 30 polygon assignments for 31 country records.

**Credit.** The [geoBoundaries](https://www.geoboundaries.org/) checks use BRB-ADM0-86514546 and BRB-ADM1-18249212, geoBoundaries and [Wikimedia](https://commons.wikimedia.org/wiki/File:Barbados_parishes_blank.png), [CC BY 2.5](https://creativecommons.org/licenses/by/2.5/). Derived shoreline fits, distances and parish assignments only. [Copernicus DEM licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf). Derived checks produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## How much does a section through pit 18 tell us?

[Ozerov, 1946, p. 92, Fig. 5](https://pmi.spmi.ru/pmi/article/download/14861/14731#page=13) depicts several quartz bands. Pit and adit both carry the number 18. The text describes a collapse and cites Levitsky p. 151, a lead still to check firsthand. Open the [56 row measurements](Vugg-Landing-section.csv) to test what survives the scan.

Use the 1832 × 2951 embedded raster. In columns 510–807 inclusive count black runs at least 18 pixels long, separately above and below the adit, rows 1120–1152 and 1194–1216. Three runs appear in 52 rows. Allow a single missing pixel inside a run and the count rises to 55. Row 1212 still has two. The diagram on the globe shows the unbridged runs. The gap stays blank. This tests the drawing's legibility. It cannot establish how many veins were continuous through the tunnel.

[Ontoev, 1964, Fig. 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) ties bismuthinite sample 3/56 to pit 18. [Redina and colleagues, 2019, rows 13–15](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=7) give three inclusion populations in Buk-4 quartz. Inspect the [historical sample](Vugg-Bukuka-trace.csv) and [modern table](Vugg-Kukulbey.csv). No working number in the latter makes that join. The missing evidence remains a field or accession record connecting Buk-4 to a working.

## Which inclusion carried potassium?

[Lillo Ramos, Leeds, 1992, p. 248](https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf#page=293) reports Cl, Na, Ca and K in a frozen inclusion from glassy quartz **LC129-10, Cañada Incosa**. [Figure 6.17](https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf#page=308) and the [method on p. 332](https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf#page=377) give a qualitative SEM/EDX result from Barcelona. The author rejects other results because the host also contributed to the signal. Keep the type Ic discussion separate from the unsuccessful type Ib work on p. 246.

The [element register](Vugg-Landing-edx.csv) has no concentrations or inclusion number. The [quartz records](Vugg-Landing-quartz.csv) preserve 30 rows from [sheet 51914](https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf#page=415) and 19 from [53665](https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf#page=412). These are separate samples. LC129-31 belongs to El Cobre. A reader at any one row of LC129-10 sees the sample evidence with its limit. None of the 49 rows inherits the spectrum. Type qualifiers survive transcription. Of 26 legible or partly legible homogenization entries, 25 enter the numerical field. Look again at the faint digit on LC129-31 row 2 before using it.

### Replaying the ice correction

The Linkam THM 600 method on p. 332 prints a factor of **0.933** below freezing. Test multiplication, with decimal rounding at printed precision and half steps away from zero. In the [two selected sheets](Vugg-Landing-correction.csv), none of 98 printed corrections matches this convention. All 98 fit 0.993. For example, −30.0 °C on 51914 row 1 gives −28.0 under the printed factor and −29.8 under the trial factor. The page says −29.8.

Under a single constant multiplier and exact raw inputs, each pair constrains the multiplier to the half-open interval from (|printed| − 0.05) / |raw| to (|printed| + 0.05) / |raw|. For these 98 cells the intersection is **[0.993, 49.85/50.2)**. LC129-10 rows 17 and 18 show the tight limits. This is a numerical fit. It does not identify the calibration actually used.

I checked the same two columns, first melting (Te) and final ice melting (Tmi), on all ten appendix sheets on PDF pages 409–418. See [every row](Vugg-Landing-controls.csv) and [totals by sheet and column](Vugg-Landing-factors.csv). This wider check includes the first 98 cells. It excludes CO₂ columns. Across 307 row positions there are 578 complete subzero pairs, 35 blank pairs and a positive 3.3 with no correction on 53918 row 2. Precision is 0.01 °C on 52490 and 0.1 °C elsewhere. The three tests are 0.933, 0.993 and unchanged.

| Mutually exclusive matches | Pairs |
|---|---:|
| 0.933 alone | 43 |
| 0.993 alone | 386 |
| 0.993 or unchanged | 140 |
| All three | 9 |

All 43 pairs that distinguish the printed factor occur in **one column**, [Te at Ojo Vecino](https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf#page=417). The page has six Te blanks. Its 49 Tmi values all fit both 0.993 and no change. Three also fit 0.933. The bars in the globe count matches independently, so a pair can contribute to more than one bar. Neither a universal replacement nor an explanation for the discrepancy follows from the sheets. The original calibration notes or calculation files could settle it. Both reported columns remain as printed.

## Two deposits called El Cobre

**Spain.** [Rodríguez Sastre and colleagues, 2000, Boletín de la Sociedad Española de Mineralogía 23, Table 4](https://www.semineral.es/websem/PdfServlet?archivo=Bol_Soc_Esp_Min_23_EJ.pdf&mod=archivos&subMod=publicaciones#page=13) gives [nine grouped readings](Vugg-Landing-fluids.csv) across quartz, ankerite, barite and calcite. Preserve the printed endpoint order. Four sample blocks contribute 40 + 6 + 42 + 6 = 94, while the text reports 96. Type V is discussed without its own group here. Leave the difference open. The prose salinities are type or host summaries. They cannot establish elemental concentrations.

Early quartz, chalcopyrite and pyrite occur enclosed in galena. Brecciation precedes a new clear quartz generation. A second brecciation precedes stage 3, where late calcite follows barite. The table assigns 180 °C to calcite (sample mark Sph). The authors extrapolate to barite in their plot. The three barite Th fields stay empty. No shared sample key unites this study with the 1992 worksheets.

**Cuba.** [Cazañas and colleagues, 1998](https://diposit.ub.edu/server/api/core/bitstreams/73261180-bea1-40fc-a0c7-19c539bf5c6d/content#page=2) place their deposit near Santiago de Cuba in the east, despite “western” in the English title. [Five texture observations](Vugg-Landing-growth.csv) distinguish inward growth in Fig. 12C, replacement in Fig. 16D and crosscutting or replacement in Fig. 19D–F. A direction of growth alone cannot order two sulfides. The shared name creates no fluid or stage link to Spain.

## Repeat the checks

Run from [source/occurrences](source/occurrences). The distributed files suffice for the first two commands. The browser check also needs Playwright and a Chromium browser. Set CHANNEL to msedge for installed Edge.

```sh
python landing.py
node check_landing.cjs
node check_landing.cjs --browser
```

For the original-source replay, recover the paths in the [source register](Vugg-Landing-sources.csv) under that directory and compare file bytes and SHA-256. The [page register](Vugg-Landing-pages.csv) records 42 grayscale raster hashes at native PDF scale. Renderer changes can affect pixels. The recorded environment used Python 3.12, PyMuPDF 1.27.2.3, OpenCV 5.1.0, NumPy 2.3.5, SciPy 1.18.1, rasterio 1.5.2, pyproj 3.8.0 and Shapely 2.2.0.

`python landing.py --sources` checks the tables and register against the archived inputs. It recomputes the geography, scan runs and numeric comparisons. Inclusion columns, map labels, text claims and texture interpretations are manual readings. Compare them to the linked pages for independent review. Use `--sources --write` only when rebuilding the tables. The public release hashes the CSVs and [companion data](Vugg-Landing.json) in [provenance.json](provenance.json). The full map reconciliation runs through `python check_workings.py`. These companion studies make no changes to Vugg.
