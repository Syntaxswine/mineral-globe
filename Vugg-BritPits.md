# From a UK mine name to a measured fluid

**First review at [09a00de](https://github.com/Syntaxswine/mineral-globe/tree/09a00de).** Counts, decisions and reproduction steps below describe the earlier edition. For the current tables see [the second review](Vugg-Fells.md). It withdraws five of the 84 initial links, adds 166 and retests the shoreline. The individual inclusion readings are unchanged.

26 December 2026 · [Open the UK review](https://syntaxswine.github.io/mineral-globe/#registers/gb) · [Compare the two fluorite populations](https://syntaxswine.github.io/mineral-globe/#registers/pennines/18)

**Contains British Geological Survey materials © UKRI 2026.** [BritPits](https://www.bgs.ac.uk/datasets/britpits/) · [BGS acknowledgement](https://www.bgs.ac.uk/bgs-intellectual-property-rights/open-government-licence/) · [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The survey [describes the free index](https://www.bgs.ac.uk/news/new-data-reveals-latest-mineral-workings-around-great-britain-and-northern-ireland/) as name, location and status. Its commercial attributes are outside this release.

## Three positions for Rogerley

| Evidence | British National Grid, metres | What it locates |
|---|---|---|
| [BGP-837](https://syntaxswine.github.io/mineral-globe/#mine/BGP-837), BGS reference 837 | 401140 E, 538110 N | Rogerley Mine. The 2020 directory square NZ 011 381 contains this point. |
| [BGP-5940](https://syntaxswine.github.io/mineral-globe/#mine/BGP-5940), BGS reference 5940 | 400900 E, 538315 N | Rogerley Quarry. Other references also use this name. |
| [Bouch et al., Table 1](https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf#page=20) | 400900 E, 538400 N | Study locality, interpreting the printed 4009 5384 pair in hundreds of metres. |

The study reference is about 376 m from the first point and 85 m from the second. Moving it to the nearest marker would throw away the difference between mine and quarry. Table 1 calls the locality Rogerley Mine. Tables 2 and 3 use Rogerly Mine. [NQ1011](https://syntaxswine.github.io/mineral-globe/#registers/pennines/17) is a sample identifier. Its five fluid analyses stay at study level. The missing link is a specimen label or underground sampling plan.

[Directory 2020, PDF p. 56, middle column](https://www.bgs.ac.uk/mineralsuk/download/directory-of-mines-and-quarries-2020/?wpdmdl=486#page=56) places UK Mining Ventures at Frosterley and describes specimen recovery. USGS GBR0030 supplies the fluorspar commodity. Neither source establishes tonnage.

## Building the British index

The [compressed CSV](Vugg-BritPits.csv.gz) keeps every decision and all source object IDs. The [service layer](https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0) and [GeoIndex layer](https://map.bgs.ac.uk/arcgis/rest/services/GeoIndex_Onshore/minerals_wms/MapServer/5) use the same name, grid, status and BGS reference fields. The [download register](Vugg-regional-sources.csv) includes queries and SHA-256 values under `pits28/`. The two XML responses from the [GeoIndex WMS](https://www.bgs.ac.uk/technologies/web-map-services-wms/geoindex-wms-services/) independently agree at Balmedie and Milldam. Two spot checks cannot prove identical services across Britain.

The 133 ordered pages cover 264,550 unique service object IDs. There are 258,700 distinct BGS references. Exactly 5,359 references have more than one object. For each repeated reference the importer first requires equal name, status, native grid and returned geographic point. It keeps all object IDs on a single reference. This accounts for 5,850 surplus rows. Milldam has objects 3724, 3725 and 3726 under [one reference](https://syntaxswine.github.io/mineral-globe/#mine/BGP-3684). Different BGS references stay separate even at one coordinate. Different inventories such as WLS can describe the same excavation.

| Evidence screen, first applicable rule | References | Map |
|---|---:|---|
| Outside the UK interior on the common comparison map | 2,926 | Held |
| Names suggesting another use such as transport, recycling, an oilfield or waste | 2,216 | Held |
| Reviewed UK yearbook location | 84 | Shown |
| Working name such as a pit, quarry, mine, colliery or open cast site | 142,566 | Shown |
| Remaining names needing corroboration | 110,908 | Held |

The first group includes other jurisdictions, crown dependencies and coastal cases. A point outside the generalized shoreline is not necessarily misplaced. All 255,774 UK-interior references passed one of the two grid trials. The count of mapped records is **142,650**, of which 140,896 fit the British National Grid (EPSG 27700) and 1,754 fit the Irish Grid (trial EPSG 29903). The importer measures geodesic residuals against the survey's geographic point and requires a single result under 15 m. The check runs the conversion backwards. A small residual alone cannot distinguish closely related datums or prove survey accuracy. The globe retains the returned geographic position rounded to six places, including any original coarse rounding.

| BritPits status | Mapped |
|---|---:|
| A · active | 1,718 |
| C · ceased | 138,407 |
| I · inactive | 2,093 |
| D · dormant | 315 |
| S · special | 15 |
| H · absent from this service legend | 102 |

The [screening code](source/occurrences/britpits.py) gives the exact terms and precedence. This is a text screen. It can miss a real quarry named solely for a farm or retain an incidental use of the word pit. No operating date, mineral species or production quantity follows from the title. The 60,155 material clues use the immediate wording of the name and are searchable via the BritPits evidence filter. Commodity filters use only the separately linked products. The other 142,566 mapped UK index records have blank product fields.

The new points create 605 additional strict [satellite polygon intersections](Vugg-footprint-points.csv) and give 74 previously empty polygons a public position. Compare the 68,522 still empty worldwide. A historical point in a recent polygon does not prove that the same operator or even the same working was present when the image was taken.

## How the 449 yearbook IDs fare

[All decisions](Vugg-British-yearbook.csv) · [USGS entries and original row numbers](Vugg-Yearbook.csv) · [USGS 2024 dataset](https://doi.org/10.5066/P1KEQASH)

| Placement result | IDs |
|---|---:|
| Reviewed working | 84 |
| No exact directory grid match | 253 |
| Operator, place or grid needs review | 50 |
| No exact normalized index name | 45 |
| Multiple grid candidates | 9 |
| Check whether extraction occurs | 8 |

We screened 455 commodity entries. The 84 placements cover 86 entries because Milldam has three products. These are extra links to existing BGS points. They add zero duplicate markers.

1. Compare normalized full names with punctuation and case removed. Retain words such as Mine and Quarry. The published review includes the candidate count even where the grid cannot resolve a match.
2. In the [2020 directory](https://www.bgs.ac.uk/mineralsuk/download/directory-of-mines-and-quarries-2020/?wpdmdl=486), read printed columns independently. The ledger gives PDF page and column from the left, starting at 1. The working name immediately above the grid and the operator line below must agree. Wrapped lines can defeat the screen.
3. Test containment in the exact 100 m British cell or exact equality for a full Irish coordinate pair. Require one BGS reference across the matching cells and a matching town in the USGS location. Check the reverse direction by encoding native coordinates as a directory grid string.
4. Compare operator names separately. Of the 84, 65 agree after normalizing punctuation, ampersands and legal suffixes. Another 18 share the Tarmac trading name and one shares British Fluorspar. Those 19 are location identifications based partly on a shared trading name. Corporate succession and legal entity continuity remain untested.
5. Keep the two status fields. Of 83 placements the USGS labels assumed active, the BGS index lists 66 active, 12 inactive and five ceased. These **17 conflicts** are filterable. USGS lists Milldam as inactive where BGS says ceased. Neither definition resolves the exact closing date.

The final screen set aside Copper Hill and Longlands because multiple references matched their grids. Belle Vue Farm, Perryfield, Southard and North Connel passed the name and operator review but missed the common UK coastline. The next checks are dated planning outlines and higher-resolution coastal boundaries. No points moved.

## Fluids in the North Pennines

[Bouch et al. (2006)](https://doi.org/10.1007/s00126-006-0093-3) · [Repository manuscript](https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf) · [29 analyses](Vugg-Pennine-fluids.csv) · [47 same-row comparisons](Vugg-Pennine-ratios.csv) · [14 local growth observations](Vugg-Pennine-growth.csv)

These results supplement the archived 41-scenario assessment. The separate [study record](Vugg-Pennine-study.json) is tied to the existing [initial fields](Vugg-broth-audit.csv) for `reactivated_fluorite_vein` at [Vugg revision da1d0b9](https://github.com/Syntaxswine/vugg-simulator/commit/da1d0b9e0f2845a2d16e503883e3e7144be84174). Neither simulator code nor the older assessment was rewritten.

### Read the rows before comparing them

[PDF p. 6](https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf#page=6) describes 193 nm laser ablation and an Agilent 7500c quadrupole ICP-MS. [Table 3 on p. 22](https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf#page=22) marks dynamic reaction cell runs with a star. The study estimated sodium by microthermometry and normalized the other concentrations against it. The reported concentrations are in ppm. A number in the `row` column denotes position in the printed table, counted down from the first analysis. The publication groups these lines by sample and mineral, without giving a unique droplet number or trapping generation.

| Sample and locality | Host | Analysis rows | Printed sodium |
|---|---|---|---|
| NQ1040 · Hilton | Barite | 1–11 | 5.0 wt%, 50,000 ppm |
| NQ1040 · Hilton | Fluorite | 12–16 | 6.5 wt%, 65,000 ppm |
| NQ1011 · Rogerly | Fluorite | 17–19 | 6.0 wt%, 60,000 ppm |
| NQ1011 · Rogerly | Quartz | 20–21 | 6.0 wt%, 60,000 ppm |
| NQ1021 · Small Cleugh | Quartz | 22–29 | 7.75 wt%, 75,000 ppm |

The ten trace columns contain 150 numerical values, 82 interference flags, 39 non-detections and 19 unanalysed cells. The Fe flag in row 19 lacks the final period in the extraction. Preserve it. Neither that flag nor a non-detection is zero.

**A reproducible sodium inconsistency.** Sodium mass percent × 10,000 converts to ppm. For [row 22](https://syntaxswine.github.io/mineral-globe/#registers/pennines/22), K is 5,700 ppm. Using 75,000 gives Na/K = 13.16, while 77,500 gives 13.60 after rounding, matching the printed ratio. All eight Small Cleugh ratios fit 77,500 to within half the final printed digit. None fits 75,000. We cannot tell which concentration the laboratory used for calibration. Retain the two input columns, both calculations and the discrepancy flag. Sodium wt% is not NaCl-equivalent salinity.

### Does the starting recipe resemble either fluorite population?

Divide two numerical fields in the same row. Using K as denominator cancels a common multiplicative scale, though it cannot remove element-specific effects, change of phase, evolution during trapping or analytical error. Compare the corresponding model inputs as a mass-ratio screen. Keep barite and quartz out of this comparison. A model setting of zero remains zero, without division by the model ratio.

| Ratio | Usable analyses | Observed range | Initial setting ratio |
|---|---:|---:|---:|
| Mg/K | 7 | 0.100–0.228 | 2 |
| Mn/K | 6 | 0.0129–0.0847 | 1.667 |
| Fe/K | 5 | 0.0886–1.775 | 1 |
| Cu/K | 6 | 0.00233–0.0875 | 0.200 |
| Zn/K | 4 | 0.00233–0.157 | 0 |
| Sr/K | 8 | 0.0367–0.175 | 1 |
| Ba/K | 6 | 0.0129–0.356 | 1.333 |
| Pb/K | 5 | 0.00263–0.211 | 2.667 |

Fe/K spans the model value at Hilton and in the pooled data. It stays below the model in the two numerical Rogerley analyses. The highest usable Hilton value is 7,100/4,000 = 1.775. Rogerley reaches 2,400/5,700 ≈ 0.421. **Check the Hilton subset separately** before interpreting a pooled range. For Pb/K, all five quantified ratios fall below the setting. The four numerical Zn/K observations are positive. The model starts with zero Zn. A starting fluid and a later trapped liquid can differ substantially. These measurements do not justify editing the recipe.

At [West Rigg](https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf#page=29), Fig. 5C records fluorite on a quartz growth zone. [Fig. 6A](https://nora.nerc.ac.uk/id/eprint/7660/1/BouchEtAl.pdf#page=30) shows quartz cement after brecciation of fluorite. The observation at each contact is local. The 14 rows retain these differences, ankerite recurrence at Wellheads, and the breakage and later infill at Eastgate. Each links to the caption and plate. No photographed zone is assigned to an analytical row by proximity.

A useful follow-up would sample dated or petrographically ordered fluorite bands at Hilton and Rogerley. Measure K, Mg, Pb, Zn and Sr together, classify primary and secondary inclusions, and record the exact section and zone. That could distinguish an incorrect opening composition from later dilution or reaction.

## Reproduction

Use [the source register](Vugg-regional-sources.csv), the local input archives and the environment described in the project methods. The 146 new files include the API pages, ID set, metadata, rights statements, WMS spot checks and manuscript. Also restore the previously indexed `literature/islands/dmq20.pdf`, `ne-units.zip` and USGS inputs. Compare hashes before drawing conclusions from a new service edition. IDs and status codes can change.

From `source/occurrences` run the following commands.

```text
python pennine_fluids.py
python mines.py
python associations.py
node build.cjs
python public_release.py
python check_workings.py --sources
python check_network.py
node public-check.cjs
```

[The extractor](source/occurrences/pennine_fluids.py) uses the printed column positions and the visually reviewed merged cells. [The focused check](source/occurrences/check_britpits.py) replays the raw BGS records, grid cells and PDF rows. It uses PDFium to cross-check all 29 Poppler row readings and the recorded page hashes for growth captions. A text hash cannot independently confirm an interpretation of a micrograph.
