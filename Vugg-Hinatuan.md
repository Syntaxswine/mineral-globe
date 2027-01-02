# Hinatuan · three points inside a parcel, one locality conflict

[Try the four boundary tests](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/trials/246-WGS84) · [Explore Caraga in 2015](https://syntaxswine.github.io/mineral-globe/#phrights) · [Inspect Acupan fluids](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/balatoc/F5)

The [first Philippine review](Vugg-Suyoc.md) found a nickel survey symbol, a production reference and a named project in San Jose, City of Surigao. The operator placed the mine in Talavera, Tagana-an. The closest of those points lies 2.19 km from the mapped Talavera boundary. A signed agreement lets us ask a different question. Do the points belong inside the area described by the company?

## Reconstructing both parcels

The [Hinatuan agreement](https://resourcecontracts-nrgi-prod.s3.amazonaws.com/98/98-mpsa-no-246-2007-xiii-smr.pdf#page=6) gives 46 corners on Parcel I and six on Parcel II. Its cover dates MPSA 246-2007-XIII-SMR to 25 July 2007. The [bureau profile](https://www.mgbr13.ph/wp-content/uploads/MGB-ROXIII-2023-HMC-Quick-Facts.pdf) agrees on XIII. That resolves the Roman numeral disagreement between pages 15 and 52 of the [company report](https://nickelasia.com/assets/documents/NAC-17-A-Annual-Report-2024.pdf#page=52) in favour of page 52.

The [location plan, Annex B, PDF 4](https://resourcecontracts-nrgi-prod.s3.amazonaws.com/1109/1109-annexes-mpsa-no-246-2007-xiii-smr.pdf#page=4) labels three Hill Top areas within the larger parcel. The northwestern, western and eastern areas occupy only part of it. The [environmental certificate, PDF 2](https://eiais.emb.gov.ph/internal/Secured/Uploads/ECC/d66c04c6-9e39-435e-b5fe-c8386eb2e3b5.PDF#page=2) describes 577 hectares of extraction within the agreement. Neither those words nor a parcel outline locates an individual pit.

The [corner register](Vugg-Suyoc-corners.csv) preserves printed order and decimal precision in 196 pairs across four documents. Read the first two digits in N_mmss and E_mmss as minutes, the next two as seconds and the remaining digits as fractions of a second. Thus 452922 means 45′29.22″. Use the page image when checking the values. In Hinatuan the searchable text loses decimal points and misreads a longitude degree digit. We compared the ordered corners with the vector paths in the [January 2015 Caraga control map](https://www.mgbr13.ph/MGB-R13DataFiles/MMD/Tenements/2015/CaragaTenementMap_January_2015.pdf). All 52 matched within 17 m when interpreting both sets of numbers directly in the printed grid. This checks the transcription against a later rendering, which may derive from the same survey.

The geographic coordinates alone do not specify a transformation. We kept each parcel intact through four fixed trials. The table gives distances in metres to the nearest agreement boundary in WGS84 / UTM zone 51N. All three points are inside Parcel I in every trial. The project point lies closest to the edge in the first trial.

| Trial | [M621](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/survey/M621) | [Hinatuan production](https://syntaxswine.github.io/mineral-globe/#mine/COM00541.00) | [Tagana-an project](https://syntaxswine.github.io/mineral-globe/#mine/ASI-1275) |
| --- | ---: | ---: | ---: |
| WGS84 as printed | 214 | 579 | 36 |
| [PRS92, EPSG 15708](https://epsg.io/15708) | 332 | 720 | 188 |
| [Luzon 1911, EPSG 1161](https://epsg.io/1161) | 347 | 732 | 200 |
| [Luzon 1911, EPSG 1162](https://epsg.io/1162) | 360 | 752 | 220 |

**The agreement is a strong match to [PHL0079](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/yearbook/PHL0079).** These three markers could still represent different parts of the operation. Their original precision matters, especially the project position at two decimal places. The [PSGC boundaries](https://github.com/faeldon/philippines-psgc-shapefiles/releases/tag/v1.0.1) place 98.77–100% of the computed area in San Jose and none in Talavera. The agreement prints 773.7700 ha against about 770 ha calculated on the WGS84 ellipsoid. Both discrepancies stay open. A dated municipal boundary and the original approved survey plan with datum and area computation would distinguish the alternatives. No position moved.

## Taganito · reproducing a file

[Switch the datum on the globe](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/trials/266-Luzon1). Section IV of the [signed amendment](https://resourcecontracts-nrgi-prod.s3.amazonaws.com/85/85-mpsa-no-266-2008-xiii-smr.pdf#page=6) describes 42 successive corners including lettered ones. The Mines and Geosciences Bureau published object 507 in the same order with a final closing vertex. Corners 6 and 10 coincide. The intervening path encloses a hole. The shoreline condition on page 7 also matters when interpreting the extent of extraction.

| Trial | Largest mismatch against object 507 |
| --- | ---: |
| WGS84 | 201.190 m |
| PRS92 | 17.592 m |
| Luzon 1911, EPSG 1161 | 0.070 m |
| Luzon 1911, EPSG 1162 | 20.544 m |

The [168 residuals](Vugg-Suyoc-residuals.csv) identify a likely processing step. **EPSG 1161 excludes Mindanao**, despite giving the closest numerical reproduction. EPSG 1162 covers Mindanao. The small residual measures agreement with the published digital coordinates. It cannot establish centimetre accuracy on the ground or tell us which datum the surveyors intended. A single conversion per polygon avoids silently changing operations across a boundary. The [independent JavaScript check](source/occurrences/check_suyoc.cjs) starts with Clarke 1866, converts to Earth-centred Cartesian coordinates, applies the two fixed translations and compares the results in a local tangent plane without using PROJ.

[Object 507](Vugg-Suyoc-agreement.csv) gives approval at 16:00 UTC on 27 July 2008, or midnight on 28 July at UTC+8. That local date matches the [catalogue](https://resourcecontracts.org/contract/ocds-591adf-4197629132). The amended document carries **18 June 2009** and explicitly names nickel on page 2. The [2023 mine profile](https://www.mgbr13.ph/wp-content/uploads/MGB-ROXIII-2023-TMC-Quick-Facts.pdf) agrees and gives a 2034 expiry. The bureau polygon lists iron, gold and silver and an expiry in 2033. Both versions remain available. The [processing profile](https://www.mgbr13.ph/wp-content/uploads/MGB-ROXIII-2023-THPAL-Quick-Facts.pdf) uses a separate MPP number while repeating the mine dates and area. Its chromite output cannot be assigned to the mining parcel.

## Toledo · two addresses can both be relevant

[Agreement 210](https://resourcecontracts-nrgi-prod.s3.amazonaws.com/92/92-mpsa-no-210-2005-vii.pdf#page=6) has 31 corners. [Agreement 264](https://resourcecontracts-nrgi-prod.s3.amazonaws.com/104/104-mpsa-no-264-2008-vii.pdf#page=6) gives 71 for the whole area. We used the whole-area traverse once. Its nine internal parcels are a separate breakdown. The dates on the covers agree with directory effectivity, 28 April 2005 and 9 July 2008. The agreements name Atlas Consolidated. The catalogue uses Carmen Copper.

Under all four trials, [210](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/trials/210-WGS84) and [264](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/trials/264-WGS84) each intersect Biga and Don Andres Soriano. Biga covers roughly 36–37% and 8–9% respectively. About 2.92 grid hectares overlap between the two reconstructions. The [calculation table](Vugg-Suyoc-operations.csv) separates ellipsoidal from projected areas. The overlay keeps the printed turns, including the space within corner 19 of 264 treated as a typographic gap. Repeated vertices can cause self-contact. We compared the polygonal portions of Shapely’s linework and structure repairs. Their differences were below 0.001 m², including a small sliver in 210 where latitudes at corners 25 and 29 differ by 0.001″. The overlap alone cannot place the Carmen and Lutopan workings.

## Reading the 2015 map alongside production records

The [map key](Vugg-Suyoc-titles.csv) lists 53 Mineral Production Sharing Agreements (MPSAs). Labels are abbreviated. The commodity key preserves the metals and materials named in the table. A historical title can list different commodities from the later production reports. The one-page PDF also contains other kinds of rights. This pass covers the MPSA block only.

We recovered the map’s 18 graticule lines, fitted the two axes to the 15-minute spacing and checked the interior printed longitude and latitude labels. The [78 red, white-outlined paths](Vugg-Suyoc-paths.csv) retain zero-based PyMuPDF drawing indices. The PDF draws a label repeatedly with small offsets. We required complete groups of nine text centres inside a valid single path and exactly one number. **52 paths passed**. A 53rd, path 5693, has no internal number but reproduced the six ordered corners of Hinatuan Parcel II. Six self-touching paths, one compound path, two ambiguous label cases and 16 more without an internal label stay off the map. Several paths can belong to one title.

[53 map markers](https://syntaxswine.github.io/mineral-globe/#phrights) represent parts of 37 agreements. Calculated path areas can be much smaller than the entire title. For example, the one accepted part of 134 covers about 167 ha while the table prints 7,679 ha. No missing outline is inferred. Paths locate a historical right at map precision and do not demonstrate extraction or present tenure. These 53 join the original 211 [Philippine references](https://syntaxswine.github.io/mineral-globe/#phwork) in the archive. None changes the [268-record country baseline](Vugg-country-coverage.csv).

The [directory comparison](Vugg-Suyoc-editions.csv) preserves 25 entries from [2022](https://www.mgbr13.ph/wp-content/uploads/MGBROXIII_DirectoryOperatingMinesQuarries2022.pdf) and 23 from [2023](https://www.mgbr13.ph/wp-content/uploads/MGBROXIII_DirectoryOperatingMinesQuarries2023.pdf). We selected the MPSA and processing permit (MPP) bands on pages 1–2, counting two header rows. Other agreement types, small-scale entries and sand and gravel permits remain outside that comparison. We matched on permit class and numeric stem for navigation. Read the operator, date, suffix and area fields before treating two listings as the same legal interest.

The [bureau’s 2023 fact sheets](https://www.mgbr13.ph/mineral-statistics-corner/quick-facts/) yield [20 profiles](Vugg-Suyoc-profiles.csv) and 22 output quantities across 18 profiles. They include wet and dry ore, doré, mixed sulfides, scandium oxalate and chromite. The amounts retain their respective units. Neither Adnama nor Oriental Vision gives a gross production amount. [Oriental Vision](https://www.mgbr13.ph/wp-content/uploads/MGB-ROXIII-2023-OVMPC-Quick-Facts.pdf) still reports 423,547 wet metric tonnes exported. Do not fill the production field from exports.

[Thirteen additional yearbook IDs](Vugg-Suyoc-yearbook.csv) have leads. One matches the Hinatuan agreement, five match operations and seven remain related leads. The latter include a conflict at Libjo, where the yearbook names Lone and the profile gives Osmeña and Plaridel. The 71 IDs without a core position now comprise one site, two agreement matches, five operation matches, twelve related leads and 51 open cases. Operation and agreement matches do not create new precise coordinates.

The [national contract index](Vugg-Suyoc-catalogue.csv) captures 129 unique open contracting IDs from [the first 100 results](https://api.resourcecontracts.org/contracts?country_code=PH&per_page=500) and [the remaining 29](https://api.resourcecontracts.org/contracts?country_code=PH&per_page=100&from=100). It includes related documents, non-mining resources and annexes. The four agreements above and Hinatuan Annex B were checked against the actual PDFs. The other entries remain discovery leads.

## Acupan · separate populations and a missing comparison

At the Balatoc Diatreme, [Figueroa et al. (2022)](https://doi.org/10.1016/j.oregeorev.2022.104826) describe a wall-to-centre transition from grey to white quartz in veins 90 and 99 at L-2000. In several breccias white grades into clear quartz. Microthermometry of Stage III cement was restricted to GW 4/7 at L-1875. Grouped names combine related orebodies. The [eight local observations](Vugg-Suyoc-events.csv) include a stibnite crosscut at GW 3/13, separate from the measured GW 4/7 population. The authors observed neither a crosscut nor a gradational contact linking Stage IV calcite to earlier stages.

The [six populations](Vugg-Suyoc-balatoc.csv) separate liquid-rich from vapor-rich quartz inclusions. See [methods §3, results §4.2 and Figure 9](https://eprints.soton.ac.uk/468117/1/1_s2.0_S0169136822001342_main.pdf#page=6). The paper reports a Linkam THM 600 stage and the Bodnar salinity conversion. [Stage III liquid-rich inclusions](https://syntaxswine.github.io/mineral-globe/#registers/suyoc/balatoc/F5) show two homogenization temperature modes at 230–240 and 280–290 °C. They share one reported range of 1.1–6.0 wt% NaCl equivalent. The paper interprets mixing in these breccias and boiling in the earlier veins. To test a precursor recipe we would need paired readings and sample identifiers. A modal range cannot supply the missing pairs.

The [13 sulfur values](Vugg-Suyoc-sulfur.csv) follow Table 1. All five negative measurements belong to Stage V sulfides from GW 4/7. Both Stage IV measurements came from GW 11. **Stage and sampled locality change together.** A repeat across both stages at the same locality would help separate time from geography. Table 1 measures solid pyrite and sphalerite. The values cannot supply a dissolved sulfur concentration.

We could read the repository’s indexed full text, but could not archive the PDF locally. The [Southampton record](https://eprints.soton.ac.uk/468117/) verifies the principal temperatures and interpretation. The detailed ranges, textures and isotope rows remain manual transcriptions with locators. An automated replay of the stored transcription cannot independently verify those against the missing PDF.

An earlier [Sawkins et al. (1979) study](https://doi.org/10.2113/gsecongeo.74.6.1420) reports [seven gases](Vugg-Suyoc-gas.csv) in fluid inclusions across the Antamok and Acupan study. The combined amount was below 1 mol per 100 mol water. This is one bound on the sum, without individual gas amounts. The [indexed abstract](https://api.openalex.org/works/doi:10.2113/gsecongeo.74.6.1420) gives no assignment to a particular 2022 population. The gas evidence stays at district scale.

## Replay and limits

From [source/occurrences](source/occurrences), run the following on the public checkout with its mine parts present.

```sh
python suyoc.py
node check_suyoc.cjs
node build.cjs --rebuild
node check_suyoc.cjs --browser
```

Original replay also requires the [previous Philippine cache](Vugg-Suyoc.md#replay). Place files matching the [41 additional hashes](Vugg-Suyoc-hsources.csv) in `atlas36/h46` with each exact URL in the matching `filename.url`. Run `python suyoc.py --sources --poppler`. Keep the old snapshot if the API response changes. The [42 page digests](Vugg-Suyoc-hpages.csv) use collapsed UTF-8 text or raw RGB samples at 72 dpi for pages with no text. The processing code is [hinatuan.py](source/occurrences/hinatuan.py). Replayed with PyMuPDF 1.27.2.3, pyogrio 0.13.0, Shapely 2.2.0 and pyproj 3.8.0 with PROJ 9.8.1. Renderer revisions can change drawing order and digests.

The code verifies document sizes for the four agreements and the location plan against their repository metadata. Poppler independently checks the presence of the 22 output numerals in their corresponding sheets. Signed corners and the 2015 key were read visually. Matching a byte digest establishes which file was used. It cannot certify a manual reading. [Display plans](Vugg-Suyoc-plans.json) use metres in UTM 51N. Excerpts from PSA/NAMRIA administrative boundaries via OCHA, [CC BY-IGO 3.0](https://creativecommons.org/licenses/by/3.0/igo/), are clipped and simplified at 12 m for display. Calculations use the original geometries.
