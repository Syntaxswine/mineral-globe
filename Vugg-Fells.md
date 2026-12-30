# One sample changes the answer

[Try the mixture](https://syntaxswine.github.io/mineral-globe/#registers/fells) · [Withdraw one extract](https://syntaxswine.github.io/mineral-globe/#registers/fells/omit/39) · [Check a UK location](https://syntaxswine.github.io/mineral-globe/#registers/fells/locations) · [Source files and SHA-256](Vugg-Fells-sources.csv)

[Follow-up with quartz and laboratory limits](Vugg-Langdon.md) keeps this original selection intact. Langdon #39 remains necessary after withholding Settlingstones #45 in that selection. The wider set admits a different solution involving Dorth Gill.

## Can two ratios agree at once?

The [archived Vugg revision](https://github.com/Syntaxswine/vugg-simulator/commit/da1d0b9e0f2845a2d16e503883e3e7144be84174) assigns Na 80, Cl 200 and K 15 to `reactivated_fluorite_vein`. Treating those three fields on their [common mass basis](Vugg-broth-audit.csv) gives Cl/Na 2.5 and K/Na 0.1875. We took the 34 Alston extracts already used for these [68 comparisons](Vugg-broth-ratios.csv). This reproduces that selection of 22 fluorites, ten barites, one calcite and one sphalerite. The other 13 Alston rows are quartz. The 38 Askrigg rows provide an external comparison.

**The 22 fluorite extracts cannot reach the specified K/Na, even with unlimited mixing.** Their largest ratio is 0.12602. Requiring the same mixture to reach Cl/Na 2.5 reduces the maximum to 0.11913. Eight separate [individual inclusion laser analyses](Vugg-Pennine-fluids.csv) from Hilton and Rogerley give K/Na of 0.0585 to 0.1200 with estimated sodium. Those measurements lack the paired chloride for this test.

| Extracts allowed | Largest K/Na at Cl/Na 2.5 | Does the range include 0.1875? |
|---|---:|---|
| Alston fluorite | 0.11913 | No |
| All 34 Alston rows | 0.42890 | Yes |
| Without Langdon barite | 0.11915 | No |
| Without Settlingstones barite | 0.37773 | Yes |
| Without any barite | 0.11913 | No |
| Askrigg fluorites | — | No mixture reaches Cl/Na 2.5 |

[Exact bounds and endpoint rows](Vugg-Fells-mixtures.csv) · [All 34 omissions](Vugg-Fells-omissions.csv) · [Concentrations and ratios](Vugg-Fells-ratios.csv)

[Langdon AL96-13](https://syntaxswine.github.io/mineral-globe/#registers/fells/samples/39) is the only row whose removal reverses the pooled answer. ESM Table 1, Word row 46 gives 350 K, 807 Na and 1,597 Cl in µg/kg of extract for barite. The [fluorite with the same label](https://syntaxswine.github.io/mineral-globe/#registers/fells/samples/14) gives K/Na 0.05289 against the barite’s 0.43371. Settlingstones barite alone also exceeds the target K/Na, but its Cl/Na of 21.92 excludes enough of it at Cl/Na 2.5 to make that substitution fail. **None of the 26 site and grid groups reaches both targets independently.**

The figure shades hypothetical mixtures. Every sample has positive sodium. If a sample supplies fraction *w* of total sodium mass, it contributes *w* times its own ratio to each pooled ratio. At fixed Cl/Na, the extreme K/Na values occur on line segments joining samples. The [calculation](source/occurrences/fells_study.py) uses exact rational arithmetic on the printed inputs before rounding for display. For endpoints with Cl/Na values *x* and *u*, the sodium share of the first is (*u* − 2.5) / (*u* − *x*). Neither volume nor trapping age follows. This deliberately permissive calculation ignores reaction, analytical error, differences in leaching and possible host contamination. A feasible mixture need never have existed.

### How much influence must the Langdon row have?

Among all feasible combinations **21.49% to 38.81% of the sodium mass** must come from Langdon barite. This bounds the mathematical contribution of a particular extract under these assumptions. No fluid volume, paragenetic sequence or share of past flow can be inferred.

| Endpoint | Langdon barite, row 39 | Second extract | Settlingstones barite, row 45 |
|---|---:|---|---:|
| Minimum | 21.4884% | Heights fluorite, row 21, 77.8953% | 0.6162% |
| Maximum | 38.8078% | Hilton fluorite, row 19, 59.8823% | 1.3099% |

Two checks agree. Three equalities fix total sodium share and the two target ratios. At an extreme point at most three weights need to be positive. The omission test requires row 39. Of 528 possible pairs of other rows, 266 triples give nonnegative solutions. The [exact calculation](source/occurrences/fells_study.py) substitutes their weights back into both equations.

A second check covers mixtures of any size directly. Take the signed height above the line through rows 21 and 45, normalized so that row 39 has height one. Every other row is on or below the line, so the target height bounds the required share from below. Repeat with rows 19 and 45. All other rows are on or above this second line, giving the upper bound. The two endpoint mixtures attain the bounds.

## Why the plot looks different

[Kraemer et al. (2019)](https://doi.org/10.1016/j.oregeorev.2019.03.014) describe [sample preparation on PDF page 10](https://eprints.whiterose.ac.uk/id/eprint/144563/2/Pennines%20-REE.pdf#page=10). The sampled bands can contain mixed inclusion populations. The [Word supplement](https://ars.els-cdn.com/content/image/1-s2.0-S0169136818308989-mmc1.docx) contains 47 and 38 extract rows. We compared these to [the existing transcription](Vugg-Pennines.csv), including every reported Na/Br and Cl/Br. All 170 ratios are compatible with **mass** ratios when each printed value spans half a unit of its last displayed place. These are rounding intervals only.

The [two plotted panels](https://eprints.whiterose.ac.uk/id/eprint/144563/2/Pennines%20-REE.pdf#page=44) agree with **molar** ratios. Multiply the two concentration ratios by 79.904/22.98977 and 79.904/35.45 respectively. We read 15 selected symbol centres from the original JPEG objects on PDF pages 44 and 45. The largest calculated displacement after conversion is under one pixel. Every unconverted displacement exceeds 119 pixels. The [selected centres and axis limits](Vugg-Fells-figure.csv) count pixels from the upper left. This checks the convention on a subset. It does not independently identify overlapping symbols. The [six regional thermal rows](Vugg-Fells-thermal.csv) retain the source blanks, including repeated region names left blank in Table 3. Treat their salinity and temperature intervals as group evidence.

## What would discriminate between the stories?

* [Dunham, northern volume](https://webapps.bgs.ac.uk/Memoirs/docs/B01796.html), HTML paragraph 1384, describes early quartz and massive chalcopyrite, a wall assemblage whose timing is disputed, possible reopening with coarse fluorite, then later quartz, chalcedony and carbonates cutting the main fill. [Read the four Groverake observations](https://syntaxswine.github.io/mineral-globe/#registers/fells/events/4). Crosscutting supplies a partial order. Keeping phase II open matters.
* At [Frazer’s Hush](https://syntaxswine.github.io/mineral-globe/#registers/fells/history/n900), the mine incline at NY 8900 4435 lies inside the published NY 890 443 sample square. The paper describes quartz separating fluorite generations. PDF page 9 points to ESM 2, but AL96-10/p*, AL96-10/p and AL96-10/g* occur in **Table 1**. The K/Na values of 0.07301, 0.07949 and 0.10561 have no demonstrated band order.
* At [Yew Tree](https://syntaxswine.github.io/mineral-globe/#registers/fells/history/n1010), Dunham’s opencut at NY 9950 3550 coincides with [Bollihope L21 Quarry](https://syntaxswine.github.io/mineral-globe/#mine/BGP-829) at the printed precision. The AL96-27 label reads Yewtree and its square contains that position. The entrance or dump where the specimen was collected is unknown.
* At Langdon, neither NY 8501 3399 nor NY 8504 3355 falls in NY 851 336. The key next observation is a labelled section through the fluorite and barite contact. Record truncation, growth zones and secondary trails before measuring paired Na, K and Cl in primary inclusions in each zone. A high ratio confined to younger barite would support a later change. Finding it in primary early fluorite would instead challenge the present fluorite comparison.

[15 passage checks](Vugg-Fells-events.csv) use one-based HTML paragraph numbers or PDF pages with whitespace-normalized text hashes. [Two memoirs](Vugg-Fells-memoirs.csv) include [Dunham and Wilson’s southern volume](https://webapps.bgs.ac.uk/memoirs/docs/B01792.html). We indexed 1,843 northern and 772 southern bracketed grid mentions. Seven have uneven precision. The others define 10 m or 100 m cells in the British National Grid. Offsets count characters from zero in whitespace-normalized HTML text, with 80 characters of context on each side included in the hash. A working term immediately precedes 1,130 mentions, 94 cells contain a mapped index point and 11 mentions fall in [sample squares](Vugg-Fells-positions.csv). These sets intersect. The reader shows their union of 1,179 mentions. Repeated mentions and historical names stay separate.

## What changed on the UK map?

We started from [the first UK comparison](https://github.com/Syntaxswine/mineral-globe/blob/09a00de/Vugg-BritPits.md). The 264,550 open service entries still resolve to 258,700 references. [All index decisions](Vugg-BritPits.csv.gz) preserve the supplied point and status. This edition maps 143,944 references. All 142,650 earlier points retain their names, status, original service IDs and coordinates. Of the 1,293 additions from the shoreline check, 1,287 rely on working names and six also have a reviewed yearbook link. One further point inland, Gunheath China Clay Works (GBR0366, BGS 246014), now has a reviewed link. Others remain in context (111,992), have a possible other use (2,261) or need a jurisdiction or shoreline check (503). A name alone supplies no confirmed product.

### One shoreline, two coordinate checks

The common global boundary leaves 2,608 potential Great Britain points with a British National Grid fit and no interior label. We used [ONS counties and unitary authorities, December 2024, full resolution clipped at Mean High Water](https://www.arcgis.com/home/item.html?id=e0e00383f27d4437ae87d26e673c2d54). The area index and 22 geometry pages cover 218 authorities. Compare the original grid position and the service longitude and latitude projected back to EPSG:27700. Require a grid residual below 15 m, a single identical authority in both tests, and over 15 m inside the native boundary for a new exception. Both positions come from the BGS record. Agreement tests coordinate consistency and shoreline generalisation.

Of those 2,608 points, 106 fall outside the native polygons and 79 further points fail the remaining checks. The 2,423 passing points still need a working name or reviewed link. We keep 1,293. The [3,022 comparisons](Vugg-Fells-coast.csv) also include directory candidates and conflicting results in the opposite direction. Thirty mapped points in the common GB interior miss the detailed native polygons. These remain visible for review. Irish grid records receive no new shoreline exception. The globe keeps its original worldwide point test separate. This preserves 145,789 UK source-labelled records across inventories, including the 1,293 additions outside that boundary.

* [Belle Vue Farm Quarry](https://syntaxswine.github.io/mineral-globe/#registers/fells/coast/1512) passes both tests in Dorset, 547.435 m inside the native boundary. This distance is a calculation on the dataset. It carries no claim of survey precision.
* [MV-40119](https://syntaxswine.github.io/mineral-globe/#mine/MV-40119) now contains BGS 1963, 250517, 250518 and 250519. All four use the name Cruicks Quarry. Keep their separate reference IDs. Counting four independent mines would require additional evidence. [The four footprints with additional positions](Vugg-Maus-points.csv) together gain 11 links, including Gunheath. Only MV-40119 leaves the set with neither mapped positions nor tested overlap.

### Which yearbook names describe the same place?

[All 449 facilities](Vugg-British-yearbook.csv) · [458 line and cell tests](Vugg-Fells-trials.csv) · [Earlier and current decisions](Vugg-Fells-links.csv) · [Global gaps](Vugg-Yearbook-gaps.csv)

From the [2020 BGS directory](https://www.bgs.ac.uk/mineralsuk/download/directory-of-mines-and-quarries-2020/?wpdmdl=486), PDF pages 33–157, the parser reads three columns separately and joins wrapped titles at 10.9–12.2 pt line intervals. The 2,276 grid lines include repeated working names. Compare the normalized name before a parenthesized qualifier to both BGS and USGS. Require the yearbook town, operator evidence, one local BGS reference and an agreeing administrative area. Use 100 m British grid cells and single metre Irish grid pairs (EPSG:29903), transforming Irish points for the authority comparison only. Spelling variants for Durham, Herefordshire and Rhondda Cynon Taf and [the two successor areas in Cumbria](https://elibrary.cumbria.gov.uk/) are explicit in [the code](source/occurrences/fells.py). Hold competing IDs such as GBR0340 and GBR0343 for Forest Wood at BGS 3813.

Of 245 accepted locations, 141 have agreeing company stems, 39 use Tarmac trading names, one uses British Fluorspar and one differs by “The”. Another 24 use [Hanson](https://www.heidelbergmaterials.co.uk/en/news-and-events/today-we-become-heidelberg-materials), 11 [Aggregate Industries](https://www.holcim.co.uk/news-and-resources/press-releases/Holcim-UK-Rebrand), 17 [Cemex group](https://www.cemex.co.uk/privacy-policy) and 11 [Breedon group, report p. 125](https://www.breedongroup.com/content/dam/breedon/corporate/documents/investors/results-reports-presentations/annual-reports/ANNUAL%20REPORT%202020.pdf#page=125). The final two references were consulted online and are outside the archived file hashes. Group evidence helps locate a working. It does not establish legal succession, title or uninterrupted activity.

**79 retained, 166 added and five withdrawn.** The 245 facilities cover 247 of 455 commodity entries. For 80 yearbook facilities assumed active, BGS records inactive (52) or ceased (28). Milldam has inactive versus ceased. Neither status field establishes present operation. All five withdrawn locations retain the underlying BGS record without the earlier association.

| Yearbook ID | Working | Reason to withdraw |
|---|---|---|
| [GBR0202](https://syntaxswine.github.io/mineral-globe/#registers/fells/locations/GBR0202) | Whithill | Warwickshire versus Dorset |
| [GBR0256](https://syntaxswine.github.io/mineral-globe/#registers/fells/locations/GBR0256) | Glen | Middlesbrough versus Doncaster |
| [GBR0290](https://syntaxswine.github.io/mineral-globe/#registers/fells/locations/GBR0290) | Crieve Hill | Mid Ulster versus Fermanagh and Omagh |
| [GBR0397](https://syntaxswine.github.io/mineral-globe/#registers/fells/locations/GBR0397) | East Hall Farm | Brent versus Havering |
| [GBR0481](https://syntaxswine.github.io/mineral-globe/#registers/fells/locations/GBR0481) | Blashford | BGS 55244 at SU 127 086 and 135069 at SU 146 077 both match town and Tarmac. See PDF pp. 103, 116 and 148. |

204 UK IDs remain unplaced. The next records to seek are planning applications with quarry outlines, working names, products and dates. Of these IDs, 181 contain a quarry word with a blank facility type. The [global table](Vugg-Yearbook-gaps.csv) keeps these leads separate from stated mines.

### Replay

From `source/occurrences`, `python fells_study.py` checks the public tables and compact reader data without the raw material. For the source pass, restore files at the paths in [the register](Vugg-Fells-sources.csv) and [regional source inventory](Vugg-regional-sources.csv), including BritPits, the common map units and the USGS inputs. Use the project Python and Node dependencies, Poppler, PDFium, pdfplumber, Pillow, lxml, pyogrio, Shapely and pyproj. Run `python fells_study.py --sources` to compare source bytes, layouts, grid matches, printed cells, passages and symbol locations. Coordinates and hashes preserve the original reading. The geological interpretations still require human review.

For a rebuild with those archives, first run `python fells.py --write`, then `python mines.py`, `python fells_study.py --write`, `python yearbook_gaps.py --write`, `python water_mines.py` and `python public_release.py`. Run `python check_workings.py`, `python check_water.py`, `python yearbook_gaps.py` and `node public-check.cjs`. The release keeps the original Vugg revision, scenario settings and 54 overprint candidates.

Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains OS data © Crown copyright and database right 2024. Contains British Geological Survey materials © UKRI 2026. [ONS licences](https://www.ons.gov.uk/methodology/geography/licences) · [BritPits](https://www.bgs.ac.uk/datasets/britpits/) · [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
