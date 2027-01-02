# Where did the old mine IDs go?

[Spin the historical layer](https://syntaxswine.github.io/mineral-globe/#disc) · [Compare countries](https://syntaxswine.github.io/mineral-globe/#registers/disc/countries/RU) · [Follow one ID](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DM-4810330003) · [Inspect the source register](Vugg-Disc-sources.csv)

A producer in one edition can appear as a plant in another. An entire district can inherit a point. A newer paper can reuse an old coordinate. This layer lets you compare those records without making them stand for a single mine, a present-day operation or a sample location.

## What the layer counts

| Source | Rows | On the globe | Held for review |
| --- | ---: | ---: | ---: |
| [MAS/MILS](Vugg-Disc-mas.csv) · Disc 2 | 6,081 | 4,612 | 1,469 |
| [MRDS](Vugg-Disc-mrds.csv) · Disc 2 | 21,170 | 19,386 | 1,784 |
| [Tables 2A and 2B](Vugg-Disc-report.csv) · 2005 | 798 | 761 | 37 |
| **Total references** | **28,049** | **24,759** | **3,290** |

The [country comparison](Vugg-Disc-countries.csv) retains the [250 dashboard units](Vugg-country-coverage.csv) plus a separate row for unresolved labels. This layer plots references in 139 units. A zero means no records passed here for that source and filter. The main inventory remains at 781,907 entries and 782,457 positions. Do not add the two totals. Even within the new layer, 910 coordinate string pairs each occur more than once. The default mine inventory excludes this separate historical layer.

- McFaul and others, 2000, [USGS Digital Data Series 52](https://pubs.usgs.gov/publication/ds52). This pass uses the [second disc](https://pubs.usgs.gov/dds/dds-52/dds52_disc2.zip). Disc 1 is outside this release. The [member register](Vugg-Disc-members.csv) names both DBFs, the FoxPro memo store and the MRDS documentation. Each DBF row is numbered from one and hashed before field selection. Transcribed fields preserve original codes. Padding, whitespace and trailing underscores in display names and some labels are cleaned.
- Nokleberg and others, [USGS Open-File Report 2005–1294D](https://pubs.usgs.gov/of/2005/1294/d/of2005-1294d.pdf#page=113). Table 2A contributes 608 deposits on PDF pages 113–137, Table 2B another 190 on pages 138–145. Keys use PDF page and data row within page. Text runs are grouped by baseline within two points and split at fixed column boundaries after rotation. Wrapped lines rejoin the preceding entry. A second extraction with Poppler, using the printed column headings and corrections for text crossing a heading boundary, agrees on all 5,586 cells ignoring whitespace. This checks transcription. It cannot establish the accuracy or independence of the published locations.

### Positions and context

Open the [position checks](Vugg-Disc-screen.csv) by key. For the DBFs, compare signed decimals against the degree, minute and second fields. Blank seconds count as zero. Degrees, minutes and hemisphere are required. Keep the decimal coordinate only if the two representations agree to within 100 m. For the report use the printed angles, including 65 zero-padded minute strings such as `19 056 E`. Nine malformed angles are held, including four with 60 minutes. No direction is supplied by inference.

The country screen compares the recorded label and explicit aliases with a single containing [Natural Earth map unit](https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_map_units.zip) at 1:10 million. This generalized land test can miss small islands, border and coastal sites. Labels such as Yugoslavia remain unresolved here. The seven MAS rows marked DATABASE TEST ONLY are retained for audit and excluded from the map.

- MAS uses the [point of reference and precision fields](https://pubs.usgs.gov/of/1998/0512/pdf/masnpdictionary.pdf#page=34). The reference can be an ore body or town. Processing plants, wells, plant reference points and precision code 99999 (over 10 km) are held. An empty precision field gives no accuracy guarantee.
- MRDS separates 20,224 sites from 873 districts and 73 regions. Only sites qualify for display. The [range search](Vugg-Disc-ranges.csv) also holds 20 records with explicit angular spans in LOCATION. The pattern looks for DMS pairs separated by TO. Other descriptions of broad areas may remain. The [memo index](Vugg-Disc-memos.csv) gives block, payload byte offset from zero, length and SHA-256 for selected records.
- Specific conflicts can override the land test. Both Antonovogorsk references are held. One lands on Sakhalin, about 1,883 km from Chita catalogue entry 260. The other misses by 55 km. The [distance register](Vugg-Disc-pairs.csv) keeps the comparison points separate. Akchatau has a longitude conflict. At Lyangar, the table says Kyrgyzstan but the coordinates plot in Uzbekistan.
- Forty ID links inherit existing review decisions, recorded in the review column. For example, the [Barbados checks](Vugg-Landing-checks.csv) flag the parish mismatch for Arawak Cement. Its older point also stays off the map.

Two baseline rows lack a single country, as specified in [the coverage calculation](source/occurrences/kukulbey.py). The 250 country totals sum to 781,905. [Pard](https://syntaxswine.github.io/mineral-globe/#mine/10206596) has an empty label. [Orsk Combine](https://syntaxswine.github.io/mineral-globe/#mine/60000607) lists Russia and Kazakhstan together. Both are in the 781,907-row global search. This difference is separate from the unresolved labels on Disc 2.

## When the editions disagree

The [ID comparison](Vugg-Disc-links.csv) matches the original MAS SEQ only to mas_id and original MRDS RECNO only to mrds_id in the [later MRDS export](https://mrdata.usgs.gov/mrds/mrds-csv.zip). The one-based ordinal excludes the header. The row fingerprint covers an ordered compact JSON array of its UTF-8 field values. Repeated identifiers stay separate. Of 27,251 disc keys, 26,667 point to 27,043 later rows counted with multiplicity. There are 343 keys with multiple results. Another 328 MRDS and 256 MAS keys have no exact result. Dates of publication cannot date the mining activity.

The [producer comparison](Vugg-Disc-history.csv) narrows this to the mapped MAS entries labelled producer (2,008), past producer (542) or intermittent producer (4).

| Where the same MAS identifier appears later | Records |
| --- | ---: |
| Main public inventory | 2,158 |
| Plant | 272 |
| Prospect | 2 |
| No exact identifier in this export | 122 |

In 270 of the 272 plant cases, PLT was already populated on the original producer record. In 210 a mining method was also recorded in MINEMET. Compare [Reps, Albania](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DM-4810330003) with [El Aguilar, Argentina](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DM-3570170003). Both contain mining and processing information. A later plant classification alone cannot show that mining ceased.

### What can a nearby record establish?

The [122 missing IDs](Vugg-Disc-unmatched.csv) include 41 in China and 21 in Russia. Search all 782,457 main inventory positions, including secondary positions in stored order. The later overlays are outside this search. Distances throughout this register use the haversine formula with mean radius 6,371.0088 km, rounded to 0.0001 km before the inclusive 10 km threshold. This precision is for replay. The locations themselves can be uncertain by kilometres. There is no country restriction on the search.

- Seventy references have at least one candidate, 52 have none. The [605 position pairs](Vugg-Disc-near.csv) represent 592 pairs of archive and inventory IDs. Additional positions are numbered from 2. A missing candidate says nothing about whether a mine once existed.
- Names are uppercased and stripped to ASCII letters and digits, requiring a nonempty result. This simple check can miss translations, accents and variant spellings. The only equal result, [Poopo District, Bolivia](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DM-3350250022), has nine positions within the radius. The matching name is third nearest, 4.1177 km away.
- The MAS row 518 refers to an ore body and gives 500 m precision. The later entry 60000172 carries a different kind of evidence. It traces through [MRDS BL20343](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DR0-BL20343), row 8030, explicitly coded D for district with EST accuracy. The older district point sits 0.2645 km from that later entry. No working was merged. A mine plan or operation-specific identifier would help distinguish the excavations.

## Bukuka and pit 18

[Compare the original locations and the pit section](https://syntaxswine.github.io/mineral-globe/#registers/disc/cases/Bukuka).

1. MRDS SP00018, row 4125, links to ISMI W0098. The record date is 1985-11-01. The first-production field gives 1915 and PROD reads N. Keep the disagreement. LOCATION starts at byte 5,627,300 of the FPT payload file (block 170524, 33 bytes per block, eight-byte header). It covers 50°30′–52° N and 116°–117° E. Belukha SP00021, row 4127, block 170676, gives the same range.
2. [Table 2A, PDF page 124](https://pubs.usgs.gov/of/2005/1294/d/of2005-1294d.pdf#page=124), data rows 9 and 21, repeats the two printed coordinate pairs and cites McFaul and others. It provides no independent location check. The [1988 foldout, symbol 37](https://stacks.cdc.gov/view/cdc/220202/cdc_220202_DS1.pdf#page=57) groups the pair under Kukulbeysk. [Appendix A](https://stacks.cdc.gov/view/cdc/220202/cdc_220202_DS1.pdf#page=50) distinguishes the names.
3. The SP00018 point lies 25.23 km from [Chita catalogue entry 258](Vugg-Chita-tungsten.csv). A separate PMR record, [W701741](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DR0-W701741), lies 3.35 km from that entry and 2.76 km from the [study reference KUK-1](Vugg-Kukulbey-mines.csv). Neither distance identifies a specimen.
4. GEOL_COM block 170545 describes over 80 veins, two mineralized stockworks and changes with depth. Vertical zoning cannot establish a time sequence. [Ontoev 1964, Fig. 2](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) locates specimen 3/56 at pit 18. [Redina and others 2019, PDF page 5](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5) describes Buk-4 from a bismuthinite-bearing quartz vein. **The link between Buk-4 and pit 18 remains unresolved.** A field register, annotated workings plan or sample ticket that names both would change the conclusion.

## What the trapped gas measures

At Pasto Bueno, Peru, the MAS mine key 3330030056 leads to 10207040. The MRDS district key W002026 appears on both 10207040 and 60001592. The two original disc locations are 18.03 km apart. Open [the records together](https://syntaxswine.github.io/mineral-globe/#registers/disc/cases/Pasto). No analysis inherits a mine coordinate from the district ID.

Gary P. Landis, USGS Open-File Report 89-0679 (1990 on the title page), [method](https://pubs.usgs.gov/of/1989/0679/report.pdf#page=3), [Figure 1](https://pubs.usgs.gov/of/1989/0679/report.pdf#page=4) and [Table 1](https://pubs.usgs.gov/of/1989/0679/report.pdf#page=5).

- [Eight densities](Vugg-Disc-pasto.csv) are from pycnometry. Four rows also give H₂O and CO₂ extracted by crushing wolframite under vacuum without heating. Quantities are per gram of host. PB1–PB8 are local row keys. The suffixes 1–5 distinguish repeated 7Mn-WO4 entries by table order. Blank cells stay blank.
- The table uses µmol/g for CO₂ while the figure labels it µg/g. For [PB7](https://syntaxswine.github.io/mineral-globe/#registers/disc/pasto/PB7), 0.352 µmol/g would mean 15.49152 µg/g using 44.01 g/mol. The plotted unit implies 0.352 µg/g. We retained the original number with both unit labels and used neither to estimate a fluid concentration.
- Least-squares fits of density on the printed water and CO₂ numbers reproduce the published intercepts, slopes and correlations to two decimals. With four pairs, the water slope changes from −4.40 to −8.51 if PB7 is omitted. [Recalculate all eight leave-one-out fits](Vugg-Disc-fits.csv). Fitting the printed numbers cannot decide what their units meant. A lab calculation sheet with calibration and reporting units could.
- [Figure 2B](https://pubs.usgs.gov/of/1989/0679/report.pdf#page=8) shows wolframite along a growth surface now inside quartz. This gives a local sequence including subsequent quartz growth. The caption supplies no link to an individual table row. The [eight evidence notes](Vugg-Disc-growth.csv) distinguish this relation from depth zoning at Bukuka and Belukha and the [Zharikov and Zaraisky thermal reconstruction for Akchatau](https://library.iem.ac.ru/exper/v6_1/np4.html). Model times there are elapsed after intrusion. No simulator settings were changed.

## Reproduce the checks

From `source/occurrences` run the following in a checkout with the published mine parts. The default mode compares bytes and leaves the registers alone.

```sh
python disc.py --near
node check_disc.cjs
python check_workings.py
```

[disc.py](source/occurrences/disc.py) rebuilds the history, distance comparisons, country summary, numeric fits and [packed reader](Vugg-Disc.json) from the checked-in tables. The gas observations and geological readings are manual transcriptions in the script. Review those against the indicated pages. The near search verifies the public part hashes and decodes the inventory. The wider check also compares those decisions with [provenance.json](provenance.json). [check_disc.cjs](source/occurrences/check_disc.cjs) tests the cards, filters, links, countries and gas values. Add `--browser` with Playwright and Chromium installed to exercise the built page offline. Set CHANNEL to msedge for Edge.

For an independent replay from downloaded originals, use the [file register](Vugg-Disc-sources.csv). Check bytes and hashes first. Fetch source files separately and preserve them unchanged.

1. Put disc2.zip, eurd.pdf, masbook.pdf, pasto.pdf and akcha.html in `atlas36/`. Save the precise URL for each as UTF-8 without a trailing newline beside it, adding `.url` to the complete name, e.g. `atlas36/eurd.pdf.url`.
2. Keep mrds.zip and ne-units.zip in `source/occurrences/`. Put tungsten88.pdf, ontoev64.pdf and redina19.pdf in `literature/kukulbey/` beneath it. Where the local review file is unavailable the replay uses the published review column for earlier exclusions.
3. Run `python disc.py --sources --near`. Tested with Python 3.12.14, PyMuPDF 1.27.2.3, Poppler pdftotext 25.07.0 and the NumPy, Shapely, pyogrio and pyproj environment used by [footprints.py](source/occurrences/footprints.py). The [52 page fingerprints](Vugg-Disc-pages.csv) cover raw 72 dpi gray samples and can differ between renderers. Compare file digests first. Add `--write` only for an intentional regeneration after review.

All derived files are inputs to the normal public build. The source ZIPs, individual PDFs and temporary test files stay outside the published tree.
