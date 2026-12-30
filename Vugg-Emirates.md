# Which side of Rainy Creek?

[Switch sources](https://syntaxswine.github.io/mineral-globe/#registers/emirates/scenarios/1) · [Refit a band](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/38) · [Explore all 54](https://syntaxswine.github.io/mineral-globe/#registers/emirates/transects/L02) · [Sources and SHA-256](Vugg-Emirates-sources.csv)

The best spatial comparison turns into a question about a mineral identification. **There is evidence of alteration on both sides.** Rose observed partial replacement in one polished section and proposed a similar history for the other. Which side contains pentlandite remains open.

## A line fitted without the pair

The [Mineral Layers study](Vugg-Overprint.md) and [independent reuse check](Vugg-Suomi.md) preserve the catalogue results. Start with those same [2,851 rows](Vugg-Overprint-records.csv). For each of the [159 comparisons](Vugg-Emirates-pairs.csv), remove both positions, fit a line through the remaining positive positions and ask which point lies closer. Repeat, leaving out one further positive position at a time. Positive margin means the unlisted point is farther away. A change of sign or tie is unstable.

| Matching rule | Pairs | Listing closer every time | Unlisted closer every time | Unstable | Listing closer and both within span every time |
|---|---:|---:|---:|---:|---:|
| Same remaining original inventory | 7 | 1 | 3 | 3 | 1 |
| Same strict mineral core | 34 | 14 | 13 | 7 | 11 |
| Relaxed core | 118 | 51 | 40 | 27 | 38 |

[Compare every window](Vugg-Emirates-transects.csv), including windows with no match. [Plot coordinates](Vugg-Emirates-points.csv) are local east and north in metres, from WGS84 inverse geodesic distance and azimuth relative to the original window centre. Each position votes once. The first principal axis passes through the mean and stops at the two extreme projections. Distance to the finite segment includes overshooting the end. The sign of the cross-track component uses the right side of the north-facing axis. [All 3,779 fits](Vugg-Emirates-trials.csv) include both ends, cross-track and excess distances. A blank omission means just the focal pair was held out. The three rules reuse positions. Selection already saw these records, so these are sensitivity checks within chosen windows. No independent validation, probability or width threshold follows.

| Original pair | Margin across fits, m | Field check |
|---|---:|---|
| [28 · Iveland](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/28) | −2884 to −2883 | Test pit versus dump, historical alvite terminology |
| [29 · Iveland](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/29) | −202 to +394 | Confirm the Varmekrekken identity and sample position |
| [38 · Rainy Creek](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/38) | +1771 to +1817 | Resolve the conflicting tentative identification below |
| [68 · Iveland](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/68) | −51 to −50 | Historical monazite has no species assignment. Relative position is uncertain at this scale |
| [83 · Juneau](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/83) | −301 to −211 | Separate veins in different hosts |
| [110 · North Wash](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/110) | −414 to +63 | Both project beyond the remaining segment on the first fit. Correlate the sandstone bed |
| [137 · Binghi](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/137) | −690 to +1934 | Check in-place rock versus transported tin |

[Norwegian observations](Vugg-Overprint-Iveland.csv) · [Alaska crosswalk](Vugg-Overprint-Alaska.csv) · [NSW location tests](Vugg-Tanami-binghi.csv) · [Original readings and references](Vugg-Overprint-cases.csv). Try omitting [Silver Lode at Binghi](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/137_63123). The margin goes from +808 m to −690 m. [Omit School Section #2 at North Wash](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pairs/110_10572) and −390 m becomes +63 m. These are the only individual omissions that reverse each of those comparisons. Nine separate omissions can reverse pair 29 in Iveland. The selector marks every reversal and the direct link keeps the chosen omission. The fit always uses original membership and never reruns discovery.

A 57 m pair in Norway does not imply 57 m survey accuracy. The two NSW names agree with records 162477 and 162237 within their stated 50 m accuracy, yet that says nothing about bedrock equivalence.

## What changed between the reports?

- [Rose, 1965, locality 4, G-5](https://dggs.alaska.gov/webpubs/dggs/gr/text/gr014.pdf#page=28) describes pyrrhotite partly altered to marcasite. The neighboring gabbro sample 298 is separate. At [locality 8, F-4](https://dggs.alaska.gov/webpubs/dggs/gr/text/gr014.pdf#page=29), Rose observes lamellar marcasite in a sulfide lens just above a fault. The pyrrhotite precursor is **inferred**. Both sites fall under his [third mineralization type](https://dggs.alaska.gov/webpubs/dggs/gr/text/gr014.pdf#page=34). Keep the pentlandite description in the preceding paragraph with its own group.
- The [1965 assays](Vugg-Emirates-assays.csv) report Ni below 0.1% at 4 and 0.50% at 8. The corresponding copper values are below 0.1% and 0.37%. Neither an assay nor separate [North Fork float](https://dggs.alaska.gov/webpubs/dggs/pdf/text/pdf1989_020.pdf#page=20) establishes the nickel host.
- In Nokleberg and colleagues' [1991 Table 2, row 62](https://pubs.usgs.gov/mf/1991/1996c/report.pdf#page=30), Rose 4 is associated with samples 79IL018A and 79IL019A–E. The description does not name pentlandite. The [following page, row 64](https://pubs.usgs.gov/mf/1991/1996c/report.pdf#page=31) cites Rose 8 and prints **pent(?)**. The Ni and Cu maxima convert to the same numbers as Rose 8. Preserve them as related reports. There is no demonstrated new pentlandite analysis.
- The [MH150 entry](https://pubs.usgs.gov/of/2004/1266/of2004-1266.pdf#page=302) now carries a question mark on pentlandite at Rose 4. [MH144](https://pubs.usgs.gov/of/2004/1266/of2004-1266.pdf#page=290) omits it at Rose 8 and cites S34. [Table 2 row 34](https://pubs.usgs.gov/mf/1991/1996c/report.pdf#page=27) is a Cu–Ag vein 28.0 km away. A mistaken cross-reference is plausible. The records do not establish how the mineral attribution changed.

[Check the coordinate readings](Vugg-Emirates-rain.csv). Row 64 really prints 149°59′55″ W. On the [original plate](https://pubs.usgs.gov/mf/1991/1996c/plate-1.pdf) the open square is near 146° W. On a 12,300 × 11,400 render, read from the upper left, inspect (2796,4380) and the label immediately to its left. The 146° ticks at the top and bottom are near x 2816 and 2782. Holding minutes, seconds and latitude constant, substituting 145 for 149 cuts the WGS84 offset to MH144 from 200.6 km to 124.8 m. Row 62 is 108 m from MH150. These are approximate cross-edition checks without a datum transformation. Neither the longitude nor either catalogue position has been edited.

The [four readings](Vugg-Emirates-scenarios.csv) hold the other 18 target positions fixed. MED places the listing 1.797 km closer. If the tentative 1991 mention counts instead, the contrast reverses. Restricting the comparison to Rose's two section descriptions leaves no positive identification. Retaining both tentative mentions removes the contrast too. **Next test** — recover the lens section identifiers and use reflected light and electron microprobe maps across the pyrrhotite–marcasite contacts. Compare fresh cores, replacement rims and the host of Ni separately. No fluid measurements were assigned to these lenses.

## Wadi Bih and two different kinds of heat evidence

[Inspect the frequencies](https://syntaxswine.github.io/mineral-globe/#registers/emirates/hosts/C) · [Cement textures](Vugg-Emirates-growth.csv) · [Counts](Vugg-Emirates-bars.csv) · [Bounds](Vugg-Emirates-bounds.csv)

Mansurbeg et al. (2021), [Water 13, 1908](https://doi.org/10.3390/w13141908), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figures 4–6 document a calcite-filled fracture through dolomite, four cathodoluminescence generations, preservation of a rim around a dissolved core and calcite after local dissolution. These are separate textures. No individual inclusion ID ties them to a temperature. The authors favor direct dolomite precipitation during burial and discuss re-equilibration. The three size groups cannot allocate readings to the four zones.

Two polished sections, LINKAM THMS600G and final ice melting underpin the [published summary](https://mdpi-res.com/d_attachment/water/water-13-01908/article_deploy/water-13-01908-v2.pdf#page=8). The Bodnar conversion reports NaCl equivalents. It does not recover a complete salt mixture. Leave the fine group blank and preserve the small-inclusion limitation on the medium group. The abstract gives 23.4 wt% for dolomite. Section 4.4 distinguishes the size classes.

| Figure 9 | Counts | Reported Th summary, °C | Possible arithmetic mean, °C | Salinity, wt% NaCl equivalent |
|---|---:|---:|---:|---:|
| A · fine dolomite | 17 | 118 | 104.71–114.71 | — |
| B · medium | 20 | 130.5 | 103.00–123.00 | — |
| C · coarse | 68 | 175.5 | 178.82–198.82 | 21.8–25.1 |
| D · blocky calcite | 16 | 148 | 126.25–145.63 | 20.8 |

Assume that ticks mark bin edges, frequencies count observations and §4.4 describes those populations. Multiply each bar count by its left edge and divide the sum by total frequency. Repeat with right edges. The interval includes both endpoints. **Each of the three dolomite averages equals the midpoint of the reported extremes**, outside those bounds. Also, C has a count at 240–260 °C above the reported maximum 233 °C. D gives 148 °C without calling it an average. Its last tick reads 210 despite the preceding 20-degree steps. Trying 220 gives an upper bound of 146.25 °C. The paper need not be using the same statistic or population.

Read the bars visually and compare the central five columns of each bar with the scale in [the original layout](https://mdpi-res.com/d_attachment/water/water-13-01908/article_deploy/water-13-01908.pdf#page=11) and [v2](https://mdpi-res.com/d_attachment/water/water-13-01908/article_deploy/water-13-01908-v2.pdf#page=10). All 27 heights agree, including empty bins. The two layouts describe **one** study. Reinterpreting the ticks as centres can accommodate individual summaries, but neither consistent centre convention explains all three. Across these tests coarse dolomite has a higher implied mean than fine or medium. Fine versus medium remains undecided. Ask for the inclusion list, zone assignments and bin definitions before converting that contrast to a heating path.

The [Wadi Sha’am thesis](https://khazna.ku.ac.ae/ws/portalfiles/portal/19333060/Dolomitization_and_dolomite_cementation_of_upper_Triassic_limestones_Wadi_Sha_am_Ras_Al_Khaimah.pdf#page=109) uses an assumed water isotope value and fractionation equations for the local temperature estimates in Figs. 6-3 and 6-4. Separate the cited measurements in Iraq and Canada. No thesis temperature was added as an observation of a local inclusion.

## Five pore waters at Abu Dhabi

[Compare with the model](https://syntaxswine.github.io/mineral-globe/#registers/emirates/pore/3) · [Table readings](Vugg-Emirates-pore.csv) · [Calculations](Vugg-Emirates-ratios.csv)

Bontognali's [2008 ETH Zürich dissertation](https://doi.org/10.3929/ethz-a-005673286), printed p. 55, [PDF p. 58](https://www.research-collection.ethz.ch/server/api/core/bitstreams/09d7d2ac-9b90-4f3b-a387-d64755eeb35a/content#page=58). Join tables 2.2 and 2.3 by site and depth. Site 2 has readings at 7.5, 16.5 and 27 cm. Site 3 has 15 and 24 cm. Site 1 is a local seawater reference from Wood et al. (2002). Keep asterisks and blanks. The 7.5 cm water lies above the 9 cm top of the buried mat in table 2.1. Water depth and the age of a mat do not date the fluid that precipitated a particular rhomb.

The [pinned sabkha scenario](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L1176) supplies mass-based inputs. Divide each value by its molar mass before taking a ratio. The measured mM values already have a common volume basis. This cancels density for ratios. Compare the sulfate measurement once as moles of S and once as moles of sulfate against two readings of the model's 2700. The calculation sheet includes both masses, field names and results.

| Molar ratio | Measured divided by model | Waters |
|---|---:|---:|
| Mg/Ca | 2.00–5.73 | 5 |
| Ca/Cl | 0.111–0.324 | 5 |
| Mg/Cl | 0.571–0.672 | 5 |
| Sr/Ca | 2.23–3.71 | 4 |
| Fe/Ca | 0.117–0.182 | 5 |
| Sulfate/Cl using S mass | 0.099–0.285 | 5 |
| Sulfate/Cl using sulfate mass | 0.297–0.853 | 5 |

All directions survive moving the two measurements oppositely by one reported ICP-MS standard deviation or 2% for ion chromatography (methods, printed p. 42). This is a sensitivity check. Replicate precision leaves sampling variations unmeasured. **Higher Mg/Ca here accompanies lower Mg/Cl.** Calcium is proportionally further below the model at fixed chloride. Uniform concentration alone would preserve all ratios. Measure Na, density, alkalinity and Ca–Mg–sulfate across the same horizons alongside textures before attributing the difference to a reaction. Modern pore water, a historical seawater reference and the Wadi Bih burial cements remain separate. The comparison leaves the scenario and its salinity unchanged.

## A factory inside both satellite surveys

[Inspect the factory](https://syntaxswine.github.io/mineral-globe/#registers/emirates/plants/9) · [Compare neighboring quarry labels](https://syntaxswine.github.io/mineral-globe/#registers/emirates/records/96) · [All decisions](Vugg-Emirates-records.csv) · [Factory inputs](Vugg-Emirates-plants.csv)

The UAE Ministry of Climate Change and Environment (MOCCAE) supplied the source points, [archived by NYU](https://doi.org/10.58153/w1623-zws90). The December 2018 acquisition date is not a field observation date. The [ministry open-data terms](https://www.moccae.gov.ae/en/open-data/open-data-policy) apply. This is an independent selection and interpretation without ministry endorsement. Use the object IDs to rejoin the files. Personal and telephone fields are excluded.

Of 131 entries at 128 positions, 18 have quarry or mining labels and four have supporting operator evidence. The 22 mapped records include 17 marked open, four closed and one temporarily closed in the archive. The other 109 stay off the globe. In order of exclusion, 17 were installing, two washing units, five have an unresolved emirate mismatch, 40 have only crusher labels and 45 need evidence of a working. Three pairs share coordinates. Shared coordinates cannot identify a common business or excavation. The three coarse country mismatches (122, 124, 129) fall inside Ajman on the finer boundaries. They were withheld independently.

[All 155 comparisons](Vugg-Emirates-comparison.csv) and [70 plans](Vugg-Emirates-plans.csv) include adapted data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Use the GCC extract dated 1 January 2026 in [the existing quarry outlines](Vugg-OSM-quarries.geojson). Strict containment agrees in WGS84 and UTM 40N. Of the 131 entries, 77 are inside, 13 outside but within 250 m and 41 farther away. Thirteen of the 22 mapped points are inside. The closest outline uses polygon distance when outside and nearest boundary when inside. Retain all containing IDs. Display rings use 2 m simplification and decimetre rounding. Use the originals for calculations.

The [geoBoundaries ADM1 metadata](https://www.geoboundaries.org/api/current/gbOpen/ARE/ADM1/) and both archived geometries reproduce seven emirate disagreements in the quarry list including two installation rows. Both editions use the same underlying OSM/Wambacher work. They provide a consistency check only. Keep all three factory label disagreements too.

No ministry quarry coordinate falls inside the original [Tang and Werner](https://doi.org/10.5281/zenodo.7894216) or [Maus](Vugg-Maus.md) polygons. One factory falls inside **both**. Fujairah Cement Industries, object 9, is within TW-47607 and MV-6367. Its nearest quarry-register record (60) is 5.36 km away. No source links these specific inputs to that excavation. The two satellite studies and OSM are mapping different features over different periods. The result cannot establish a false negative rate.

## Fourteen operation links

[Read the 57 entries](Vugg-Emirates-facilities.csv) · [Open the chapter comparison](https://syntaxswine.github.io/mineral-globe/#registers/emirates/facilities/FAC_ARE0088_01) · [Remaining gaps](Vugg-Yearbook-gaps.csv)

Read the [USGS facility database](https://doi.org/10.5066/P1KEQASH) with the [UAE chapter](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-united-arab-emirates.pdf#page=9) and [Finland chapter](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-finland.pdf#page=11). Each entry carries the USGS row ID, PDF page and first relevant layout line, counted from 1 including blanks. Check preceding lines for ditto marks. The chapters and database are related USGS publications.

- At Khor Khuwair, the yearbook names Stevin Rock and Saqr Port. Record 96 spells the operator STEVEN. [Bontrup](https://www.bontrup.com/en/activiteiten/steengroeves/stevin-rock-quarries/) places the limestone operation there and describes the other two quarries, Al Ghail and Kadra. [Stevin Rock](https://www.stevinrock.com/) adds limestone at Al Ghail. The [GAIN newsletter, p. 8](https://aqa.org.nz/uploads/files/GAIN_Newsletter_Jan19_SML.pdf#page=8) describes joint working by RAK Rock and Stevin Rock. Keep separate labels 95 and 96 in OSM-W225382032. Link ARE0088 to the Stevin reference alone. The yearbook's Ghalilah record stays open. The two [Riddhi Siddhi](https://www.riddhi-siddhi.in/company_profile.html) leads remain separate too. Twelve Emirati facilities remain unplaced.
- In Finland compare all [34 GTK leads](Vugg-Suomi-facilities.csv) with the [mine register](Vugg-Finland-mines.csv). The operation links cover Kemi, Kevitsa, Talvivaara, Pyhäsalmi, Kittilä, Jokisivu, Kaapelinkulma, Pampalo, Laiva, Pahtavaara, Hopeakaivos, Siilinjärvi and Tytyri. GTK uses Sotkamo for the Talvivaara mine and carries both Otso and Laiva names. The Pahtavaara gold operation near Sodankylä is distinct from an iron namesake. Keep closure dates, holder changes and the need to verify individual products such as wollastonite at Tytyri. Thirteen Finnish IDs remain open.

The 14 links associate 27 commodity records with existing references. These add no new points beyond the 22 Emirati registry records. No facility association updates the status, mineral list or production history of the linked mine.

## Replay

Use [the module](source/occurrences/emirates.py) from `source/occurrences`. For a published-table replay run `python emirates.py` and `node check_emirates.cjs`. The Node test independently fits the principal angle from second moments and projects each point onto the bounded segment using the rounded map coordinates. In this release it recovers all 159 classifications. The largest difference across 3,779 margins is 0.00186 m. This measures numerical agreement only.

For the raw replay restore the [registered files](Vugg-Emirates-sources.csv) under their listed paths and the two original satellite datasets at the paths in `outlines()`. Run `python emirates.py --sources` with Poppler, NumPy, Pillow, pyogrio, pyproj and Shapely 2.1. The ETH download cover can vary, so compare the source hash first. The table and plate readings are manual transcriptions. Check their locators visually. File comparisons and bar-height replay cannot establish an author's intended interpretation.

The existing mineral graph, scenario files and discovery algorithm stay fixed. Each saved comparison can be opened by its direct link. After rebuilding the public globe, run `node mineral-layers/screen.cjs` and `python mineral-layers/report.py` to check the inputs, then `python check_workings.py` to verify the embedded register and manifest.
