# Lithos · Mineral Globe

[Explore the public globe](https://syntaxswine.github.io/mineral-globe/) or download [index.html](https://raw.githubusercontent.com/Syntaxswine/mineral-globe/main/index.html) from the repository for offline use. This research globe accompanies [Vugg Simulator](https://github.com/Syntaxswine/vugg-simulator). [Crystal Atlas](https://github.com/Syntaxswine/crystal-atlas) is a separate collection of mineral ancestry diagrams.

Spin the globe by dragging. Zoom with the wheel or two fingers. Gold dots show occurrence reports, squares show mines and quarries, diamonds show fluid analogues, and triangles mark filtered associations. A mineral occurrence alone does not establish extraction.

## Start with a sample

- In **Growth sequences**, search **Taymet** and choose **Bulk chemistry**. The [copper extract](Vugg-copper-audit.csv) has eight top-level entries and eleven components. The trapping stage is unknown.
- Search **Corrida** with **Individual chemistry** for a Raman gas ratio from one Type 1 quartz inclusion. Acanthite and naumannite fill fractures in sphalerite at this deposit. The quartz gases cannot be assigned to those minerals.
- In **Mines & quarries → Explore**, search **IEQ-25** to compare the two directory entries for Farnans Quarry in Ireland.

- Search **Shulu** in **Growth sequences** and select **Individual chemistry**. Open the halite readings to compare 39 primary inclusion analyses. In [Tables 3 and 4](https://www.mdpi.com/2075-163X/12/4/410), 1-2-4 has K of 15,692.79 mg/L. Sodium supplied the calibration.
- Search **14HB70** to see how Stage III quartz at [Hadamengou](https://www.mdpi.com/2075-163X/16/1/99) links to the gold assemblage. The liquid measurements came from diluted extracts. Search **Kola** in the quartz inclusion browser for measurements at room temperature and after heating.
- In **Mines & quarries → Explore**, select **Victoria · MINSITE** and search **VIC-361023**. Compare Brandy Creek’s listed commodities, mineral names, reported production fields and survey references.

- In **Growth sequences**, search **ALR-Py** and select **Bulk chemistry**. Check the two substage II quartz extracts against [Ulug-Sair Table 4](https://www.mdpi.com/2075-163X/12/6/712). ALR-Py identifies a vein. The paper describes the separates as quartz powder.
- Search **Dobroe** with **Individual chemistry** to see 45 quartz Raman rows with retained gas results. Select **With host readings** to include the flagged gas analysis and the separate bulk measurements.
- In **Mines & quarries → Explore**, search **AFR-COD004** to see copper and cobalt at Etoile Mine in DR Congo. The survey assigns an assumed active status for 2018. Use the original commodity rows and location codes to check the source.
- Select **Feldspar → Visit Erebus crystal**. The nineteen Antarctic reports include a volcanic anorthoclase occurrence plus eighteen localities with named feldspars. **See included grains** opens two textural observations. Enclosed magmatic melt and aqueous fluids have different origins. The simulator formula stays separate from the broader map.
- Open **Mineral associations → Growth sequences** and search **ZKN002**. The eight North Pulang quartz summaries cover 65 analyses. Choose a vein to filter the readings or open all eight. Follow the parent IDs into Table 4 for isotope comparisons. The point represents the ore section. Individual sample depths and surveyed collar coordinates remain unresolved.
- Search **Bytíz** or **Pohled** to compare crosscutting and replacement in Czech veins. At Bytíz, Q-4 and dolomite share substage 5. The plus sign leaves their internal order open. **Xiaorequanzi** distinguishes later quartz-hosted inclusion populations from older massive sulfides.
- In **Mines & quarries → Explore**, try **TAS-3226** for gangue and Tasmanian report references, **WLS-M0508** for a Welsh operating period or **PE-AN1M086** for original Peruvian production lines.

## Coverage

The public snapshot includes **234,658 mine and quarry records**, of which **85,823** have an identified country outside the US. One has no country. Survey coverage is uneven. Records can overlap across inventories. An abandoned or historic working may lack evidence of production. Blank commodities and dates remain unknown.

There are **220 reviewed growth observations across 104 mineral pairs and 44 records**. Each arrow has a local scope. A plus sign leaves the order unresolved. Some claims share a source passage. The 466 growth links include 231 rows with an identifiable host stage. Trapping can occur after host growth. No simulator recipes were changed.

Of **184 simulator entries**, 91 have host-specific observations, eight have only pooled evidence and 85 still lack a linked study. Just 31 have numeric analyte data of any kind. The [90-mineral review](Vugg-90-search.csv) adds native copper gas chemistry from Russia, a tennantite observation without chemistry and mixed USGS extracts involving bismuthinite, marcasite and chalcocite. None establishes a dissolved broth. Search results include incomplete coverage and the [reasons for exclusions](Vugg-screen-hits.csv).

This release adds 211 Irish quarry records, 18 growth observations at two Russian deposits, and 36 inclusion records. Of the 134 additional chemical fields, 116 have numerical results. Gas extracts, ratios and thermal summaries remain separate.

The previous release added **17,116 Victorian production centres** and **35 growth observations** from China, Eritrea and Russia. Of the 68 new inclusion records, 39 concern halite, 19 report Raman measurements of quartz inclusions and ten describe pooled quartz extracts. All 470 chemical fields retain source locators. Twenty remain flagged without numerical values.

The expansion at [692ace5](https://github.com/Syntaxswine/mineral-globe/commit/692ace54e2eddbd48890bdd1df7978fde634acfb) added 3,222 historical mine records across 147 country and territory labels. Six new study sites add 51 growth observations. The 83 new inclusion rows include 46 individual gas analyses at Dobroe, quartz leachates at Krupka and separate bulk samples from Russia. Of the 565 new analyte fields, 451 have numerical values and 114 carry qualifiers only.

The [build manifest](provenance.json) contains the public counts and checksums. [Full research methods](Vugg-methods.md) describe the larger local edition. Three bulk inventories remain local pending redistribution clearance. British Columbia survey interpretations are available as original research notes with approximate locality references. The public site omits BC MINFILE bulk fields and production histories, the Ontario Mineral Inventory and the Nordic deposit inventory. It does not bundle the raw literature, government databases or the local evidence ZIP.

## Audit the evidence

| File | How to use it |
| --- | --- |
| [90 minerals](Vugg-90-search.csv), [105 article fingerprints](Vugg-screen-inputs.csv) and [passage reviews](Vugg-screen-hits.csv) | Check the fixed cohort, name patterns, source locators and reasons for holding back results. |
| [Taymet copper](Vugg-copper-audit.csv) and [Corrida quartz](Vugg-Corrida.csv) | Compare the published groups with the figure captions. Both papers use different counts in text and tables. |
| [USGS noble gases](Vugg-noble-gases.csv) | Inspect the 31 fractions by SampleID and MinSpec. Mixtures retain gas data separately from individual hosts. |
| [Ireland quarry rows](Vugg-Ireland.csv) | Check all 234 directory rows, 211 grouped sites, source coordinates and output text. |
| [Victoria source rows](Vugg-Victoria.csv) | Compare all 17,116 SITEIDs with the source features and reference IDs. Preserve the semicolon-delimited production strings and original zeroes. |
| [Regional checks](Vugg-regional-check.csv) | Reconcile the local BC, Nordic and Ontario inventories and the Victorian additions with the [source register](Vugg-regional-sources.csv). |
| [Water checks](Vugg-water-check.csv) | Check 146,209 records and 917,451 positive values across six sources. The separate vent check covers the remaining 4,209 records. |
| [Facility commodities](Vugg-facilities.csv) | Check individual USGS rows, country, survey dates and site status. Coordinates held for review are explicitly labeled. |
| [Inclusion chemistry audit](Vugg-fluid-audit.csv) | Check 1,414 analyte fields from selected studies against sample IDs, claim links, table locations, units, qualifiers, source URLs and file hashes. |
| [Vent counts](Vugg-vent-review.csv) and [held rows](Vugg-vent-held.csv) | Reconcile 44 MARHYS proxies. The 27 Guaymas Basin rows with out-of-range latitude affect 12 ingredient counts. |
| [Growth observations](Vugg-paragenesis.csv) | Start with the claim ID, citation and figure, paragraph or page. Compare the mineral generation and scope to the reported texture. |
| [Growth and chemistry](Vugg-growth-chemistry.csv) | Join on claim ID and check the inclusion host, sample, study locator, classification and limitations. A single row can support several related observations. |
| [ZKN002 crosswalk](Vugg-growth-review.csv) | Inspect the source row spans, sample prefixes, salinities, temperatures and isotope links. |
| [Study positions](Vugg-study-localities.csv) | Verify the position source independently of the geological paper. |
| [Feldspar extension](Vugg-feldspar-family.csv) | Check each added MED or USGS label. Group membership does not identify a specific endmember. |
| [Sources](Vugg-sources.csv) and [regional queries](Vugg-regional-sources.csv) | Retrieve source editions or compare their SHA-256 digests. Live services can change. |
| [Peru production](Vugg-Peru-production.csv) | Source lines may overlap or cover several years. Retain original units. |

## Rebuild and test

The single-page application runs from disk in a recent WebGL 2 browser with gzip decompression support. It makes no data requests during use. Source links open online. The public distribution contains its own four compressed payloads. To rebuild the interface from a clean checkout, run the following with Node 22 or later.

```sh
cd source/occurrences
node build.cjs --rebuild
```

The rebuild verifies all four existing embedded payloads against provenance.json before reusing them. The public smoke test expects the released HTML checksum. Run `node public-check.cjs` with Playwright and Chromium installed. It can also accept a live URL. For a deliberate data refresh, the import scripts in this directory require the original local research files described in the methods. Running `python public_release.py` from those inputs regenerates the filtered page and manifest. Never substitute the local HTML for the public page.

## Attribution and scope

This is a noncommercial research compilation. No ownership of source datasets is asserted. Terms follow each source. The globe selects, rounds, regroups and links observations and preserves source names and IDs. Use **Guide & sources** in the app to find individual papers and data providers.

- [Quarry Directory 2014](https://data.gov.ie/en_GB/dataset/the-quarry-directory-2014-ireland-roi-itm). Contains Irish Public Sector Data (Geological Survey Ireland) licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence. Selected fields, grouped rows and transformed coordinates. The directory excludes mines and records historical quarry status.
- [Mines and Mineral Occurrence Sites](https://discover.data.vic.gov.au/dataset/mines-and-mineral-occurrence-sites) © State of Victoria under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Filtered to production centres, reprojected by the survey service and indexed by SITEID. A production-centre classification leaves current operation unknown.
- Historical MED locality data via [Morrison et al. (2023)](https://doi.org/10.1093/pnasnexus/pgad110) and [their research repository](https://github.com/PrabhuLab/Mineral-Association-Analysis), with Mindat locality references. The adapted MED selection and derived associations retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- [Natural Earth](https://www.naturalearthdata.com/) relief and country geometry. [USGS MRDS](https://mrdata.usgs.gov/mrds/) historical records. [Jasansky et al.](https://doi.org/10.5281/zenodo.7369478) annual series under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Mineral Occurrences from [Mineral Resources Tasmania](https://www.mrt.tas.gov.au/products/digital_data) ©State of Tasmania, [CC BY 3.0 Australia](https://creativecommons.org/licenses/by/3.0/au/). Contains [Natural Resources Wales](https://datamap.gov.wales/layers/geonode%3Anrw_metal_mines) information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- [Queensland MINOCC](https://www.data.qld.gov.au/dataset/ds000004) © State of Queensland and [Western Australia MINEDEX DMIRS-001](https://catalogue.data.wa.gov.au/dataset/minedex-dmirs-001) © State of Western Australia, CC BY 4.0. [Peru INGEMMET](https://www.datosabiertos.gob.pe/dataset/yacimientos-mineros) under Open Data Commons Attribution.
- USGS historical facilities from [Africa](https://doi.org/10.5066/P97EQWXP), [Asia and the Pacific](https://pubs.usgs.gov/of/2010/1254/), [Europe](https://pubs.usgs.gov/of/2010/1257/), [northern and central Eurasia](https://pubs.usgs.gov/of/2010/1255/), [Latin America and Canada](https://pubs.usgs.gov/of/2006/1375/) and [the Middle East](https://pubs.usgs.gov/of/2006/1135/). See the [methods](Vugg-methods.md) for selection rules, field names and exclusions.
- The [Taymet proceedings, pp. 189–191](https://www.igm.nsc.ru/images/Institute_science_events/2023_01_Ultramaf/Ultramafit-mafit-2023.pdf#page=191), [companion mineralogy](https://doi.org/10.19110/1994-5655-2025-3-78-86) and [USGS release](https://doi.org/10.5066/F7ST7N2F) are documented in the [methods](Vugg-methods.md).
- Tables from [Corrida](https://doi.org/10.3390/min11020144), [Ulug-Sair](https://doi.org/10.3390/min12060712), [Dobroe](https://doi.org/10.3390/min13010011), [Konduyak](https://doi.org/10.3390/min15030278), [Pervomaiskoe](https://doi.org/10.3390/min9100572), [Krupka](https://doi.org/10.3390/min14010086) and [Svetlinsk](https://doi.org/10.3390/min10010037) were selected, transcribed, linked and qualified under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [source registry](Vugg-sources.csv) gives author credits and fingerprints.
- [Scharrer et al. (2021)](https://doi.org/10.17632/3chygmtkmr.1) under CC BY-NC 3.0. Individual PANGAEA and other chemistry sources are listed with their references in the guide and research methods.
