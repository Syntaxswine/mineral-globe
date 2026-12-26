# Slovenia · what counts as a working?

[Inspect a record](https://syntaxswine.github.io/mineral-globe/#registers/sava) · [Municipality gaps](https://syntaxswine.github.io/mineral-globe/#registers/sava/districts) · [Compare USGS names](https://syntaxswine.github.io/mineral-globe/#registers/sava/facilities) · [Growth](https://syntaxswine.github.io/mineral-globe/#registers/sava/growth) · [Fluid checks](https://syntaxswine.github.io/mineral-globe/#registers/sava/fluids)

## Four registers, three different kinds of evidence

[GeoZS / Slovenian Mining Book](https://ms.geo-zs.si/) via the [national open data catalogue](https://podatki.gov.si/dataset/geozs-rudarska-knjiga), Geological Survey of Slovenia and the ministry, CC BY 4.0. [GURS](https://www.e-prostor.gov.si/dostopi/javni-dostop/) provides the municipality screen. The extracts are adapted, translated, screened and joined here. The register is dynamic. Use the [file inventory](Vugg-Sava-sources.csv) to distinguish a new edition from a failed reproduction. No personal address, tax ID or holder ID fields are exported. A profile link may lead to a larger official file.

[All 4,767 profiles](Vugg-Sava-sites.csv) match a list row by official ID and name and a GIS record by ID. Only **4,084** enter the public map. 683 stay in the searchable register. Count references, not distinct businesses or operations. Six pre-existing EUR records retain their separate source IDs.

| Register | Reviewed | Added | Map threshold after spatial checks |
|---|---:|---:|---|
| SIR · rights | 448 | 400 | Solid resource and exploitation right, including expired entries. No inference of production. |
| SIQ · field survey | 4,038 | 3,612 | Identified pit with a working, closure, reclamation or overgrowth status. Potential resources and general study areas remain leads. |
| SIM · metal | 215 | 44 | Mining method with operating status or explicit operating year, outside unresolved investigation classes. |
| SIC · coal | 66 | 28 | Same working test. Status and maximum production fields are historical labels. |

The metal catalogue combines 152 occurrences and 63 deposits. Neither label proves mining. Eight occurrence rows give years but retain an unexamined status. Field survey classifications are not individual findings of liability. Extraction volumes stay as printed, with no annualization or conversion of concession limits to output. The ore field describes mineralization. Even an explicit method cannot prove recovery of each listed mineral. Zero years and missing dates are unknown. The website and map flag disagree for Kamna Gorica (SIR-37). Check the contracts before interpreting status.

[Document index](Vugg-Sava-documents.csv) preserves permit, gazette, contract and report locators. Row and item are one-based within the section. The report date is the first four-digit year in the citation. The digest covers the signature and title of that item, or all displayed columns in the row for administrative records, normalized whitespace, joined with a vertical bar and hashed as UTF-8. An indexed attachment is a lead unless independently fingerprinted. A contract repeated under several reporting years is shown together on screen. No count of legal instruments is inferred from the 7,981 contract lines.

## Location and identity

* Reconcile all layer object IDs independently with the native EPSG:3794 features and the WGS84 exports. Check the combined historical layers against their component attributes. Historical grid Y and X survive in the CSV. Use the published D96/TM E and N for validation. Seven zero pairs would plot far from the site. Hold all seven, with no inferred replacement. The downloadable site CSV retains even the diagnostic transform. The interface suppresses that false position.
* [All 212 municipalities](Vugg-Sava-districts.csv) use current GURS polygon interiors. Of 4,767 points, 4,702 agree with at least one named municipality, 54 land in another, four lie outside the union and seven lack usable coordinates. 194 municipalities have a mapped working, six have only a right and 12 have no mapped record in these registers. Place-name normalization handles bilingual names and municipal prefixes. A changed municipal boundary can produce a mismatch. Hold conflicts. Thirteen nonzero grid positions serve 27 records. Hold all until individually distinguished.
* [469 polygon checks](Vugg-Sava-areas.csv) use signed native ring areas, independently generated WGS84 polygons transformed back to D96/TM and the official area field. Four points miss their 334 site polygons and 45 miss their 69 historical polygons. Hold those points too. These are overlapping tests. The 66 decision polygons serve different purposes and need not include a site marker. [Studence](https://syntaxswine.github.io/mineral-globe/#registers/sava/sites/SIM-5093) has a nearly 10 km offset. The [historical map](https://ms.geo-zs.si/Dokumenti/KartaPremogovnikRudnik/5093.pdf) is insufficient for relocation.
* [Containment leads](Vugg-Sava-overlaps.csv) relate point observations to the full area layers, without removing later decision masks. There are 287 containments for 258 points and 27 rights. Exploration and non-solid resources account for 252, including 211 under the broad Murska depresija exploration area. The remaining 35 include seven held points and 28 mapped pairs. Different dates, survey targets and levels of precision prevent automatic merging. Display sketches simplify boundaries at 0.25 m and round to 0.1 m. All measurements use full geometry.

[The 2024 national bulletin](https://www.geo-zs.si/wp-content/uploads/2025/10/bilten-2024web.pdf#page=16), pp. 16–21, contains [155 lines for 147 areas](Vugg-Sava-bulletin.csv). Page.row resets below each header. Merged cells carry downward. The row fingerprint retains the raw five extracted cells including line breaks and None for merged cells. All linked IDs have a contract entry in 2024. Exact normalized area names narrow 146 lines to one ID. Contract year distinguishes seven others. For Lajše, operator history distinguishes GISA (19.21, SIR-246) and TOPOS (19.22, SIR-259). Ten further IDs have 2024 contract rows without that table link. The difference needs instrument-level review.

[49 USGS IDs, 63 entries](Vugg-Sava-facilities.csv) compared to [USGS](https://doi.org/10.5066/P1KEQASH). Twenty-two operation links cover 31 entries. No new pins from this crosswalk. Read the reason and candidates in order. First-candidate municipality and six-character operator prefix checks are safeguards after manual name, place and material review. They do not establish identity by themselves. The national list describes 2024 and USGS currentness reads 26 February 2026. Check successive rights before treating an extension as the original pit. Zidani Most has an operator and rock match but conflicting municipalities. Ravno has quartzite versus quartz sand. Others lack evidence to distinguish multiple areas.

## Two plan reconstructions

[Marker table](Vugg-Sava-plans.csv) · D96 columns converted by 3TRA as printed. Area by closed polygon in marker order, overlap by polygon difference.

* [Stahovica sheet 3](https://ms.geo-zs.si/Dokumenti/Karta/Stahovica_156.pdf#page=3) gives separate 2016 and permit positions. The 2016 quadrilateral agrees with p4-433500 within 0.01 m² in area. The permit version is about 4,446 m² larger. The [8 September 2021 partial termination](https://ms.geo-zs.si/Dokumenti/Dovoljenje/Stahovica_361-7_2021_39.pdf) motivates a test against p3-371872. The decision geometry extends 8.748 m² beyond the full outline. Subtracting their intersection leaves 231,110.405 m², 260.405 m² above the register's 23.0850 ha. This is a geometric residual, with no legal boundary inferred.
* [Mežica (Žerjav)](https://ms.geo-zs.si/Dokumenti/Karta/Me%C5%BEica%20(%C5%BDerjav)_85.pdf) gives ten markers from UL 81/2002. Their polygon matches p8-433576 within 0.01 m² in area. This is the limestone and tailings right, separate from the historical metal and coal records. No orebody position follows from the quarry.


## From the wall of a cavity to the chemistry

[Growth evidence](Vugg-Sava-growth.csv) records 24 directed observations and one spatial texture. Page text anchors are zero-based Unicode character spans over PDFium bounded text with U+0002 removed and whitespace collapsed. The span hash is UTF-8 SHA-256. An anchor locates the passage. Read its surrounding paragraph for interpretation.

* [Idrija decision 09-3/88-1960](https://ms.geo-zs.si/Dokumenti/DovoljenjeRudisca/5030_09-3_88-1960.pdf), 5 July 1960, §§1–3 and attachment list. Mercury extraction was underway. The 11 June 1960 plan, 1∶1,000 with nine markers, and separate schedule are needed. The archive scan does not recover their positions. SIM-5030 reports 1490–2008. Do not assign mine-wide dates to individual cavities.
* [Drovenik et al. (1990)](https://www.geologija-revija.si/index.php/geologija/en/article/download/647/627#page=38), pp. 434–437. The Grübler cement crusts are numbered in space. Crusts 2, 4 and 6 are each interpreted as younger than both neighbours. Abraded cinnabar pebbles with intact new crystals in Priprava 2 support remobilization. There is no sample-level tie to the later chemistry.
* [Palinkaš et al. (2004)](https://doi.org/10.5169/seals-63745), Grübler Table 1 p. 179. Three host summaries are provisional transcriptions of [searchable mirror text](https://www.academia.edu/2952456/Ore_forming_fluids_in_the_Grubler_orebody_Idrija_mercury_deposit_Slovenia). DataCite confirms the citation. The [publisher scan](https://www.e-periodica.ch/download/smp-001:2004:84::383/pdf#page=8) could not be checked. There is no PDF hash for this table. Calculated mmol/kg and host salinity ranges are separate. All three reported charge ratios and the cinnabar chloride/sulphate ratio require review. Section 4.4 discusses unmeasured ions and possible solid dolomite contamination. Those issues affect charge balance, without explaining a disagreement between two calculations from the same cells.
* [Šoster (2026)](https://www.geologija-revija.si/index.php/geologija/en/article/download/1954/2034#page=5), Mežica, Moring body, Fig. 2 and Tables 1–2. [Five sphalerite concentrates](Vugg-Sava-concentrates.csv) are solid INAA data. Preserve Table 2’s Cl-poor versus the Br-poor description for ME-H-4 and ME-H-5. ME-H-4 has bromine below a 5.0 mg/kg detection limit. Distinguish replacement texture, cavity fill and later fracture infill. A sample’s colour or halogens do not establish its position in the sequence.


## Croatia · a leachate is not a starting fluid

[Palinkaš et al. (2010), Geologia Croatica 63, 93–115](https://hrcak.srce.hr/en/file/86354#page=6), Rude, Samoborska Gora. Quartz replaces siderite on p. 95. Late veins cut earlier mineralization on p. 97. The textures on p. 101 support several replacement and overgrowth relations. Both galena and barite receive youngest-phase language in different contexts. No forced final ordering of that pair.

[Table 1](Vugg-Sava-thermometry.csv) spans pp. 104–105. The 64 thermal rows retain the three printed sections and the solid subscript as S_A. The fourth stratiform quartz row prints −1.1 °C ice melting and 9.2 wt% NaCl equivalent together. Retain for review. Th is present in 50 rows, reported salinity in 56. Observe the table’s molality and salt fields independently. There are no explicit sample links to Table 2.

[Table 2 p. 107](https://hrcak.srce.hr/en/file/86354#page=15) reports [14 bulk analyses](Vugg-Sava-fluids.csv) with 121 populated ion cells. The Leoben method on p. 98 used ion chromatography with a Dionex DX-500 for halogens and atomic absorption for cations. These are µmol/L of leachate. Neither a concentration in the trapped fluid nor a growth generation follows from a host label. The authors discuss a primary-dominated population assumption, mostly secondary inclusions in detrital quartz and missing charge carriers in §6.2. S8/A is galena by its row and the discussion, absent from the caption. S6/B prints Q = 9.66. The text gives 1.0–7.1 for stratiform material and also mentions cation excess up to 9.6. No charge-balancing ions added.

[Ratio replay](Vugg-Sava-ratios.csv) uses only reported entries. Q divides Li + Na + K + 2 Mg + 2 Ca by Cl + I + Br + 2 SO₄. Five blank bromine cells remain blank and carry no numerical contribution. Unlisted species in the provisional Idrija table are likewise omitted. A printed 0.0 is distinct from an empty cell or a dash. Test printed ratios first against recomputation. Then allow each input and output a half-unit at its last printed decimal, truncate concentration lower bounds at zero and divide numerator and denominator extremes in opposite directions. This models possible rounding of displayed numbers only. Of 51 Rude ratios, 43 reproduce directly including all 14 charge ratios. Eight more are compatible with rounding. Of ten Grübler checks, four remain outside those bounds. Do not mix the two concentration bases.

## Rebuild

[Importer](source/occurrences/sava.py) · [Study tables](source/occurrences/sava_studies.py) · [Checks](source/occurrences/check_sava.py) · [Reader](source/occurrences/sava.js). The archive is a receipt list. Raw profiles and third-party PDFs stay out of the public repo.

From the occurrences directory, restore named source files under `sava42/` with sibling `<filename>.url` files holding their exact URLs without a newline. Check SHA-256 before replay. Live HTML including session or revision changes can differ. Use the same frozen source snapshot for byte-for-byte comparison. Dependencies include lxml, pyproj, shapely 2.1, pdfplumber and pypdfium2. Run the regular mine, association and public builds with all earlier inputs restored, followed by `python check_workings.py --sources`, `python check_network.py` and `node public-check.cjs`. The source pass reconstructs the GIS joins, profile extracts, PDF table cells and derived tests. It checks the saved transcriptions and their fingerprints, without independently rereading visual plan labels, adjudicating growth interpretations or authenticating the provisional mirror against an inaccessible original.

## Velenje · an empty satellite outline?

![Overlay of the mining area and satellite outline with five photo checks](Vugg-Velenje.svg)

[GeoZS plan 22](https://ms.geo-zs.si/Dokumenti/Karta/Velenje_22.pdf#page=2) · 2025 GURS orthophoto with 2026 cadastral municipalities. The point for the underground lignite right misses TW-46684. The full area intersects over half of it. A marker-only test misses that relationship. Compare every Slovenian satellite polygon with all 469 register polygons. Entries are positive intersections. Absence here can also mean a site has no available polygon.

| Satellite | Register shape | Right | Share of satellite area | Reference to polygon, m |
|---|---|---|---:|---:|
| TW-46680 | p8-433652 | SIR-20 · Podgora | 38.330% | 0.00 |
| TW-46683 | p4-433536 | SIR-655 · Andraž 3 | 95.956% | 0.00 |
| TW-46683 | p8-433553 | SIR-575 · Andraž 2 | 89.645% | 30.19 |
| TW-46683 | p8-433645 | SIR-312 · Andraž – širitev | 46.833% | 0.00 |
| TW-46683 | p8-433760 | SIR-137 · Andraž | 15.577% | 0.00 |
| TW-46684 | p4-433494 | SIR-22 · Velenje | 55.637% | 260.01 |
| TW-46685 | p4-433565 | SIR-509 · Paka pri Velenju 2 | 79.092% | 0.00 |

Use the [Tang and Werner source inventory](Vugg-footprint-sources.csv), original equal-area EPSG:6933 vertices transformed to EPSG:3794, unsimplified outlines and area in that same projected plane. Zero distance denotes a point in or on the footprint. Rights from different years can overlap. Never sum these percentages.

**What lies under the outline?** The 23 markers on sheet 1 reproduce the D96/TM perimeter within 1.2 m² of symmetric difference. Fit a six-parameter affine transformation from the yellow marker centres on sheet 2 to the printed coordinates. The largest residual at the fitted controls is 1.47 m. This measures registration of the drawing, not field accuracy. The checks below are hand-selected points on the 2025 photograph. Compare with PDF points measured right and down from the top left. These five points do not define the land cover of an entire polygon.

| Photo check | PDF x, y | Grid E, N rounded | TW | Right | Nearest TW edge, m |
|---|---|---|---|---|---:|
| A · industrial structures | 190.3, 391.8 | 504252, 136934 | in | out | 107 |
| B · basins | 342.5, 386.6 | 505487, 136976 | in | in | 83 |
| C · pale strip between lakes | 397.8, 323.1 | 505936, 137491 | in | in | 90 |
| D · west lake | 258.2, 306.7 | 504803, 137624 | out | in | 562 |
| E · east lake | 509, 328.4 | 506838, 137448 | out | in | 683 |

The [regional transition study](https://crti.si/wp-content/uploads/2023/04/prehod_iz_premogovnistva.pdf#page=163), §8.3, Fig. 47 and §8.3.1, describes ash and stabilized material placed between the subsidence lakes to maintain an embankment. It supports that process in the district. The exact fill limits and dates inside this satellite outline remain unverified. The regional study was read online without a saved file. The plan shows mixed surface uses and does not justify an additional open pit or changing either Velenje record.

[Replay the overlay](source/occurrences/sava_surface.py) from the occurrences directory with `python sava_surface.py --check`. Keep the plan as `sava42/p22plan.pdf` and its URL sidecar. Plan SHA-256 `011f3a5b44cfd94864a9a0804aa08c5592a2f5e9e939b7851fcd790ece6d491d`. The simplified graphic is for orientation. It contains no aerial imagery.
