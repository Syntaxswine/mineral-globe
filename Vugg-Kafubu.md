# A mine name, a pit and a stone

[Compare the copper and salt records in Chile](https://syntaxswine.github.io/mineral-globe/#registers/kafubu/americas/LMF-CL226R659) · [Follow the Finsch longitude](https://syntaxswine.github.io/mineral-globe/#registers/kafubu/earlier/1073) · [Read the Kagem gas spectra](https://syntaxswine.github.io/mineral-globe/#registers/kafubu/fluids/R5) · [Check the early quartz population](https://syntaxswine.github.io/mineral-globe/#registers/kafubu/populations/E1T)

## Three limits on identity

* A reused ID can describe unrelated facilities. Chile's CL226 occurs at Las Luces and at a salt operation about 550 km farther north.
* One operation may cover many workings. Chama belongs to Kagem in Zambia. A Kagem coordinate cannot locate an individual cavity, even when an author attributes the stone to Kagem.
* A similar longitude discrepancy recurs in 19 African records. The later name match supplies a reason to investigate, with no authority to move the earlier point.

## Latin America and the Caribbean

The [USGS facility survey](https://doi.org/10.5066/F7MG7MM6) covers different reporting years in 2013–15. [All 1,557 source records](Vugg-Kafubu-lines.csv) preserve ROWID, FACID, year, product, reference IDs, operator, owner, capacity, unit, combined-capacity flag, location accuracy and reported coordinates. Use the CSV record number for a second locator. Text whitespace is normalized. Units and flags stay in source notation. A combined capacity can recur across commodities and facilities. Leave it unsummed. Neither a capacity nor a historical status establishes output today.

The [596 groups](Vugg-Kafubu-americas.csv) use 779 records with FACTYPE M, MP or B. The mine class can include mills. Group within the edition by FACID except CL226, split at rows 659 and 757. Within 578 groups on the map, USGS marks 506 positions exact and 72 approximate. Seven have more than one position within a 5 km span. The marker uses the first row, and every coordinate remains visible under its ROWID. The 5 km screen is a local review threshold. It cannot establish a common footprint.

| Off-map reason | Groups | Next check |
| --- | ---: | --- |
| Name appears to describe a plant alone | 7 | Find the contributing excavation or a site plan |
| Construction or development | 5 | Seek dated evidence of extraction |
| Country or coast mismatch | 4 | Compare the reference with detailed shoreline or jurisdiction data |
| Positions more than 5 km apart | 2 | Seek separate location evidence for CL181 and PE39 |

The [download log](Vugg-Kafubu-sources.csv) includes the complete ZIP, the data member and its metadata. The data member matches the USGS catalog digest. For the XML, the ZIP member, direct file and FGDC responses agree with one another at 29,679 bytes and MD5 `1a8708636d8f560fc1381d0de8ac9f3e`. The catalog lists `d5165d63ce858dbcc1875de5daea456d`. The reason remains unknown.

### What changed at country level

In the [country register](Vugg-country-coverage.csv), Ecuador (5 new records), French Guiana (3), Panama (1) and Trinidad and Tobago (13) each gained a second inventory. Two inventories can share underlying sources or describe the same operation. In French Guiana, 88 of 94 records still lack a listed commodity.

| Country | USGS Yearbook IDs without a reference before | Still open | Newly linked |
| --- | ---: | ---: | ---: |
| South Africa | 127 | 111 | 16 |
| Zimbabwe | 68 | 56 | 12 |
| Zambia | 46 | 36 | 10 |

The earlier counts can be replayed against the [preceding country table](https://github.com/Syntaxswine/mineral-globe/blob/106f6b6ab5199add25c9dc6b242e0f8bc86e7395/Vugg-country-coverage.csv). The Yearbook counts IDs, including groups or processing facilities. A missing reference does not establish a missing mine.

## Africa across three editions

1. [USGS Open-File Report 2006–1135](https://pubs.usgs.gov/of/2006/1135/) [Table 1](https://pubs.usgs.gov/of/2006/1135/table1.xls) has 1,592 data rows. [Earlier positions](Vugg-Kafubu-earlier.csv) retain 504 mine, quarry and offshore mine rows outside the existing Middle East and Asia comparison area. Use **record** for the physical Sheet1 row and **position** for the original identifier. No new pins come from this file. Of the 504, 228 coordinate pairs agree with their angular form to within one arcsecond, three more within 0.00501°, four conflict, five have incomplete angular notation, 182 have decimals only and 82 lack a usable decimal pair.
2. [USGS Africa GIS](https://doi.org/10.5066/P97EQWXP) supplies [880 survey references](Vugg-Kafubu-africa.csv) for comparison. Two remain withheld. The file retains the status, reference year, operator, commodity, mineral product, feature IDs, location method and USGS confidence. A later reference is a comparison at survey scale. The operation may have moved or changed name.
3. [2024 Minerals Yearbook](https://doi.org/10.5066/P1KEQASH) supplies 1,205 [facility comparisons](Vugg-Kafubu-links.csv). The explicit [reviewed list](source/occurrences/kafubu.py) links 107 IDs across 25 countries, covering 168 commodity entries. All use existing operation points, 93 labeled approximate and 14 exact. Of the rest, 83 have a placement from another review, including [Gakara and Nyakabingo](Vugg-Tarn.md), [six in Namibia and Uganda](Vugg-Rutile.md), [Porto Inglês](Vugg-Rift.md), four [Tanzania links](Vugg-Tanzania-links.csv) and twelve [southern African operation references](Vugg-ReefMap-facilities.csv), 736 had no candidate under this name test, 67 had multiple candidates, three have a [separate manual comparison](Vugg-Reef-links.csv) and three have [diamond operation evidence](Vugg-Pipes-links.csv). Another 206 need more review. These counts measure results of this search. Check spelling, translation, operator changes and historical boundaries before ruling out a match.

The [matching rules](source/occurrences/kafubu_studies.py) normalize accents and punctuation and remove generic working terms. They restrict comparisons by country. The Yearbook search needs at least three normalized characters. The operation links require evidence from the name, the normalized operator and a shared commodity. ZMB0055 uses an explicit alias and the common emerald product because the two editions use singular and plural gemstone labels. See [Gao et al. §2 and Fig. 1](https://doi.org/10.3390/min13101260) for Chama, Libwente and Fibolele. The figure and text describe the operating status differently. A single facility link does not place each product at a particular pit.

The earlier search requires four characters and one distinct later reference for a distance check. Of 109 comparisons with both coordinates, 49 fall within 25 km. Another 41 exceed 25 km outside the flagged group. **Nineteen rows in seven countries** have earlier minus later longitude within 0.06° of +1° and latitude within 0.06° of zero. All 19 lack DMS controls. Magadi occurs twice. For example, Finsch (1073) differs from AFR-ZAF056 by +1.003343° longitude and +0.001005° latitude, about 98.16 km. The pattern could reflect a transcription or conversion issue. Check a contemporary survey map, production report or original coordinate register before correcting any row.

## What water was inside the crystal?

The [2004 study by Seifert and colleagues](https://www.researchgate.net/publication/229008391_Emerald_mineralization_in_the_Kafubu_area_Zambia) is readable as full text. The [EPA abstract](https://hero.epa.gov/reference/1281050/) independently preserves the summary of the early quartz conditions. The publisher PDF could not be retrieved. The [28 entries](Vugg-Kafubu-populations.csv) are manual readings of the authors' prose, with individual locators. They are ranges, limits, alternative interpretations and model estimates from a study of 12 samples. They do not count individual measurements. The saved abstract cannot verify every value. Use printed pp. 31–32, Fluid inclusions, and the Fig. 23 caption on p. 34.

* S1–S5 preserve five disjoint salinity intervals in wt% NaCl equivalent for the aqueous fraction. The histogram pools hosts. Do not assign a band to a particular emerald or pair it with a temperature mode. First melting suggests additional salts. The individual concentrations remain unknown.
* A1–A2 describe the authors' estimates for combined gases in the fluid. A3–A5 refer to the gas phase alone. For KA-7 the two possible admixtures are alternatives, 10 mol% nitrogen **or** 3 mol% methane. Adding them would invent a composition.
* E1T and E1P give minimum trapping estimates for quartz in MA3a, ME3 and ME5. The authors infer early, main and late stages and say the early and main stages cannot be separated in the field. The higher amphibolite temperature constraint and the vein minimum describe different geological quantities. The regional temperature estimates remain separate from the Raman data.

The [Raman register](Vugg-Kafubu-fluids.csv) includes 14 assignments and four pooled descriptions. The tick diagrams reproduce peak positions or intervals only. Three assignments are host controls including channel water, one is a solid and ten concern inclusion fluids. Two CO₂ lines in one spectrum are evidence for one species. They supply neither abundance nor separate samples.

* [Zwaan et al. 2005](https://www.gia.edu/gems-gemology/summer-2005-emeralds-kafubu-zambia-zwaan), pp. 129 and 132, describe the protocol and textures. The [one-page spectrum](https://www.gia.edu/dam/jcr:7df78cb8-2fa9-4e77-a073-d95f88d164d8/Summer-2005-gems-gemology-Fluid-Inclusions-Zambian-Emerald.pdf) labels the host, CO₂ and methane. The supplement identifies Zambia only. Its labels were read visually. The complete file has a fingerprint even though the page has no extracted text.
* [Gao et al. 2023, PDF Fig. 9](https://mdpi-res.com/d_attachment/minerals/minerals-13-01260/article_deploy/minerals-13-01260.pdf#page=9) shows two gas and liquid pairs. K1 and K2 in the panel column identify pairs in the diagram only. The authors' K1–30 designations belong to stones in a trader-sourced lot. The plot supplies no stone-to-trace key. Five stones had treatments. R5 and R10 retain the shared 1281 cm⁻¹ annotation. R12–R13 are controls. The XML calls the spectrum Fig. 8. Check the PDF version when comparing.
* The [11 growth observations](Vugg-Kafubu-growth.csv) distinguish contacts and enclosure from proposed replacements, nucleation and dissolution. In Fig. 31 of the 2005 study, magnetite and actinolite both occur in fluorapatite inside emerald. Neither interior phase is shown to precede the other. No global sequence or simulator recipe follows.

## Bukuka

The [archive cards](Vugg-Kafubu-archive.csv) add a [retrospective account, p. 120](https://imgre.ru/assets/files/book/kolnib.pdf#page=121) of exploration under Д. А. Зикс in 1912. It describes four veins, three shallow shafts and up to 30 trenches or cuts. The [reserve listing](https://nedradv.ru/nedradv/ru/find_aucc?obj=a92f529c3962cda8dcd124919ca39bd5) points to report 7858 and protocol 1344. Neither supplies the working-to-sample key needed to connect [pit 18 to the 2019 material](Vugg-Bukuka-trace.csv). Seek the original plans together with a sampling ledger that actually identifies a working.

## Replay

Run `python check_workings.py` in `source/occurrences`. The [checks](source/occurrences/check_kafubu.py) compare the shipped tables, recorded hashes, map IDs, Yearbook entries and important contrasts. For an original-source replay, use `--sources` with the frozen inputs, including the [listed files](Vugg-Kafubu-sources.csv) in `steppe56` and the previous regional downloads in their original paths. Each archived response has sibling `.url` and `.time` files with the recorded URL and UTC timestamp. The ZIP members are read directly. The spreadsheet uses xlrd, the geodatabase uses pyogrio and PDF text uses pypdfium2. Page hashes cover whitespace-normalized embedded text. Figures and manual readings still require visual or textual review.
