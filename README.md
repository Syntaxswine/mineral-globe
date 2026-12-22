# Lithos · Mineral Globe

[Explore the public globe](https://syntaxswine.github.io/mineral-globe/) or download [index.html](https://raw.githubusercontent.com/Syntaxswine/mineral-globe/main/index.html) from the repository for offline use. This research globe accompanies [Vugg Simulator](https://github.com/Syntaxswine/vugg-simulator). [Crystal Atlas](https://github.com/Syntaxswine/crystal-atlas) is a separate collection of mineral ancestry diagrams.

Spin the globe by dragging. Zoom with the wheel or two fingers. Gold dots show occurrence reports, squares show mines and quarries, diamonds show fluid analogues, and triangles mark filtered associations. A mineral occurrence alone does not establish extraction.

## Start with a sample

- Select **Feldspar → Visit Erebus crystal**. The nineteen Antarctic reports include a volcanic anorthoclase occurrence plus eighteen localities with named feldspars. **See included grains** opens two textural observations. Enclosed magmatic melt and aqueous fluids have different origins. The simulator formula stays separate from the broader map.
- Open **Mineral associations → Growth sequences** and search **ZKN002**. The eight North Pulang quartz summaries cover 65 analyses. Choose a vein to filter the readings or open all eight. Follow the parent IDs into Table 4 for isotope comparisons. The point represents the ore section. Individual sample depths and surveyed collar coordinates remain unresolved.
- Search **Bytíz** or **Pohled** to compare crosscutting and replacement in Czech veins. **Xiaorequanzi** distinguishes later quartz-hosted inclusion populations from older massive sulfides.
- In **Mines & quarries → Explore**, try **TAS-3226** for gangue and Tasmanian report references, **WLS-M0508** for a Welsh operating period or **PE-AN1M086** for original Peruvian production lines.

## Coverage

The public snapshot includes **214,109 mine and quarry records**, of which **65,274** have an identified country outside the US. One has no country. Survey coverage is uneven. Records can overlap across inventories. An abandoned or historic working may lack evidence of production. Blank commodities and dates remain unknown.

There are **116 reviewed growth observations across 58 mineral pairs and 32 records**. Each arrow has a local scope. A plus sign leaves the order unresolved. Some claims share a source passage. The 231 study links include 131 rows with an identifiable host stage. Trapping can occur after host growth. No simulator recipes were changed.

The [build manifest](provenance.json) contains the public counts and checksums. [Full research methods](Vugg-methods.md) describe the larger local edition. Three bulk inventories remain local pending redistribution clearance. British Columbia survey interpretations are available as original research notes with approximate locality references. The public site omits BC MINFILE bulk fields and production histories, the Ontario Mineral Inventory and the Nordic deposit inventory. It does not bundle the raw literature, government databases or the local evidence ZIP.

## Audit the evidence

| File | How to use it |
| --- | --- |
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

- Historical MED locality data via [Prabhu et al.](https://doi.org/10.1093/pnasnexus/pgad110) and [their research repository](https://github.com/PrabhuLab/Mineral-Association-Analysis), with Mindat locality references. The adapted MED selection and derived associations retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- [Natural Earth](https://www.naturalearthdata.com/) relief and country geometry. [USGS MRDS](https://mrdata.usgs.gov/mrds/) historical records. [Jasansky et al.](https://doi.org/10.5281/zenodo.7369478) annual series under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Mineral Occurrences from [Mineral Resources Tasmania](https://www.mrt.tas.gov.au/products/digital_data) ©State of Tasmania, [CC BY 3.0 Australia](https://creativecommons.org/licenses/by/3.0/au/). Contains [Natural Resources Wales](https://datamap.gov.wales/layers/geonode%3Anrw_metal_mines) information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- [Queensland MINOCC](https://www.data.qld.gov.au/dataset/ds000004) © State of Queensland and [Western Australia MINEDEX DMIRS-001](https://catalogue.data.wa.gov.au/dataset/minedex-dmirs-001) © State of Western Australia, CC BY 4.0. [Peru INGEMMET](https://www.datosabiertos.gob.pe/dataset/yacimientos-mineros) under Open Data Commons Attribution.
- [Scharrer et al.](https://doi.org/10.17632/3chygmtkmr.1) under CC BY-NC 3.0. Individual PANGAEA and other chemistry sources are listed with their references in the guide and research methods.
