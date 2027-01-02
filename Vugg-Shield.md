# From a mineral inventory to a trapped fluid

[Find the nine mine and quarry labels](https://syntaxswine.github.io/mineral-globe/#saudiwork) · [Read the Taiwan register](https://syntaxswine.github.io/mineral-globe/#registers/nile/rights/R27) · [Compare the five populations in Buffalo quartz](https://syntaxswine.github.io/mineral-globe/#registers/nile/thermal/T25)

A survey can put a name on a map without saying whether anyone dug there. A licence can specify what may be mined without locating an excavation. A quartz crystal can preserve several waters without saying which one delivered the ore. The three readers keep those distinctions visible. These are optional references. They leave the baseline mine counts and simulator inputs unchanged.

## Saudi Arabia

The [metallic volume](https://ngd.sgs.gov.sa/media/1052/mineral-potential-assessment-volume-1-metallic-minerals.pdf) and [industrial volume](https://ngd.sgs.gov.sa/media/1051/mineral-potential-assessment-volume-2-industrial-minerals.pdf) of the 2016 Minerals Inventory and Potential Assessment Report are hosted by the [Saudi Geological Survey](https://ngd.sgs.gov.sa/en/). This extraction covers selected coordinate tables in both volumes. It is neither an operating census nor a complete export of the underlying MODS database.

| Evidence | Result |
| --- | --- |
| [Decimal-coordinate entries](Vugg-Shield-mods.csv) | 992 on 49 metallic pages and 957 on 34 industrial pages |
| [Mapped rows](https://syntaxswine.github.io/mineral-globe/#saudimods) | 1,946 at 1,812 numeric positions. A literal string comparison gives 1,822 because trailing zeros differ. |
| Status column recovered | 215 occurrences, 30 prospects, 9 mining projects, 6 mines, 2 quarries and 1 abandoned quarry. No status extracted for 1,686 rows. |
| [Held positions](https://syntaxswine.github.io/mineral-globe/#registers/nile/mods/I442-7) | I442-7 and I442-8 share cells. I207-10 fails a strict Natural Earth land test near the coast. |
| [Other listings](Vugg-Shield-missing.csv) | Five names without a pair. Al Khuraybah has a DMS longitude west of Saudi Arabia. All six remain off map. |
| [One-kilometre comparisons](Vugg-Shield-near.csv) | 43 links from 41 entries to 6 baseline records, 21 GeoNames records and 3 historical Hijaz entries. Zero identity merges. |

**How to read a row.** In M466L-16, M means metallic, 466 is the one-based PDF page, L is the left block and 16 counts decimal pairs in that block. I means industrial. The vertical locator is the centre of the first coordinate word in PDF points from the top. M531 and I446 print latitude first. M466 contains prospect-area centres, sometimes with several identifiers. Jibal An Nijaf lacks a printed number. Fields and old names retain abbreviations and unusual spellings. A blank status can mean the table has no usable status column. An occurrence may be repeated in another commodity discussion.

**An example worth checking.** [Shuwaytihah-SE](https://syntaxswine.github.io/mineral-globe/#registers/nile/mods/I230-1) appears under diatomite and again in a dolomite appendix. Both rows give MODS 2696 and the same point. Retain both table contexts. Neither table heading alone proves extraction there. The later portion of I442 also discusses historical titanium listings under different principal commodities. The reader gives precedence to an explicit row field and flags this history.

**Extraction.** The [reader](source/occurrences/shield.py) scans the text layer with the page clip disabled. It uses vertical rules or header bands to recover columns, checks adjacent coordinate columns at the same height, and handles line wraps and the two blocks on M466 explicitly. Six false candidate pages contain other numeric material. The manual exceptions in the unplaced table are separate from the decimal scan. This process can miss coordinates embedded in figures, prose, other formats or scans without text.

148 rows extend past at least one visible page edge on I109, M466, M497, M498 and M502. The clipped field counts word boxes in the recovered row, including fields absent from the public extract. [Page hashes](Vugg-Shield-pages.csv) use all text-layer words in extraction order joined with one space. Row hashes use the selected row words, with any additional wrapped words appended. Both use UTF-8 and SHA-256. A second pass expands the media box **in memory** and checks 3,898 coordinate tokens with Poppler by page and multiplicity, then checks horizontal order and vertical alignment for each pair. It does not independently classify the sites.

The [country check](source/occurrences/yearbook.py) uses Natural Earth 1:10m map units. Shoreline generalization can exclude a valid site. No coordinates were moved. Distances use WGS84 geodesics at the printed numbers, assuming geographic degrees. Decimal precision does not establish a survey datum or positional accuracy. Compare mapped entries to baseline points in 33–57° E, 15–34° N and to mapped Saudi [names](Vugg-Nile-names.csv) and [Hijaz workings](Vugg-Hijaz-workings.csv) using a 0.02° prefilter, then a threshold of 1,000 m before rounding.
**One promising crosswalk.** Five gold listings lie within 1 km of [HJ-27](https://syntaxswine.github.io/mineral-globe/#registers/hijaz/workings/HJ-27). [M59-24](https://syntaxswine.github.io/mineral-globe/#registers/nile/mods/M59-24) gives MODS 1243, Jibal Umm Quryyat-SW3, formerly Kwar Ash Shamali. The name resembles Khor ash Shamali in the historical list. Its 36.60000000° E, 26.21666700° N agrees with 36°36′ E, 26°13′ N to rounding. The 0.03 m separation is a conversion artefact. The old whole-minute coordinates have kilometre-scale granularity, and both compilations could reproduce the same original observation. The alternative name Khor al Gibli also occurs at [HJ-30](https://syntaxswine.github.io/mineral-globe/#registers/hijaz/workings/HJ-30). Prioritize a numbered workings plan or a MODS card citing the old survey before linking the 29 samples to a particular excavation.

## Taiwan

The Geological Survey and Mining Management Agency's [existing mining rights](https://data.gov.tw/en/datasets/126847) register is dated 5 March 2025. [Official CSV](https://www.gsmma.gov.tw/uploads/1741594407442ZdXNLrbn.csv) · Open Government Data License 1.0 · [district extract](Vugg-Shield-rights.csv).

All 112 district identifiers are distinct. 101 rights cover solid minerals and 11 list oil and gas. Eleven locality fields cross physical lines. Each fingerprint covers the original bytes of one CSV record including its terminator. The display separates the two locality lines with a slash and adds English commodity glosses. Areas are hectares. The holder column is omitted. Two names contain a literal question mark. Seventeen listed end dates precede preparation, so this snapshot cannot establish current validity. The register gives no coordinates. No municipal centroid or nearby mine was substituted.

Both gold records mention Yilan. R74 also mentions Hualien. Neither establishes a link to the Chinkuashih samples. Three separate catalogue leads in the study reader give different positions. IPP-TWN033 and 10069689 are much closer to each other than to 10142213. Their names and commodities do not identify sample sites.

## What did the quartz trap?

Wang, Sasaki, Sasada and Chen (1999), [Chemical Geology 154, 155–167](https://doi.org/10.1016/S0009-2541(98)00129-6), [National Taiwan University copy](https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/930c9d55-f0a9-4b5e-b437-ebbf8b5f4887/content). Table 2 uses Changien where the prose and Figure 4 use Changjen. The reader keeps the table spelling in population records.

- [Table 2, p. 158](Vugg-Shield-thermal.csv) gives 29 populations in 21 samples. The two count columns sum separately to 706 homogenization temperature measurements and 672 salinity measurements. These are summaries. Sample 160 alone has 30 temperatures and 36 salinities. The software never creates fictitious individual pairs. Sample 202 prints 12–4.3 with mean 2.2. The mean remains visible and the interval stays out of the plot.
- [Sample 164](https://syntaxswine.github.io/mineral-globe/#registers/nile/thermal/T25) is quartz cement in porous silica. Ice melting gives means of 3.8 and 20.5 wt% NaCl equivalent. Final halite melting gives 40.3, 37.9 and 47.5. The last mean has only two observations. Table 2 marks all five primary. The discussion on pp. 161–162 allows pseudosecondary trapping. Five groups in one sample cannot establish a sequence of five fluid pulses.
- [Table 3, p. 163](Vugg-Shield-bulk.csv) gives six bulk quadrupole mass spectrometry analyses. There are 24 numerical mol% values, six Ar results below detection, three qualitative SO₂ detections and three SO₂ dashes. The article discusses possible oxidation of H₂S and air contamination. The CSV gives the column and the cell position in PDF points. Samples 209 and 132 each occur under both primary and secondary trapping in Table 2. Bulk gas cannot select one population.
- [Figure 4, p. 163](Vugg-Shield-peaks.csv) gives seven labelled maxima across eight ion traces in sample 201. The plot says 5–70 on the total trace while the caption discusses 2–70. Trace 8 appears to read N₂O at mass 18. The prose discusses water. No reassignment is made. A burst near 367 °C during heating may represent several inclusions. Counts have no conversion here to mole fraction, trapping temperature or dissolved concentration. The raw embedded image stream hash allows a fresh visual review.
- [Eight stage observations](Vugg-Shield-events.csv) separate overgrowth, crosscutting and pore filling from association or suggested overlap. At Penshan, the study describes quartz overgrowths but does not place a particular bulk gas analysis in an overgrowth. Late barite can carry gold. A gold assay alone cannot select an ore stage.

For a precursor comparison the useful next observation would be a co-located chemical analysis of independently classified inclusions in a petrographically identified quartz growth zone. No simulator recipe is validated by this release.

## Replay

From `source/occurrences` in the repository environment run the following commands.

```sh
python shield.py
python shield.py --sources --second
node check_nile.cjs
node check_nile.cjs --browser
```

The first check uses the published tables, asserts counts and ranges, replays hand-coded stage and unplaced entries and reconstructs the public JSON. The [source manifest](Vugg-Shield-sources.csv) gives URLs, sizes and hashes. Keep the five Saudi and Taiwan files under `atlas36/ore61/` with adjacent `.url` sidecars containing the source URLs. Restore `ne-units.zip` in the working directory. Mutable catalogues may change. A hash mismatch requires a separate edition. The release also pins the public mine parts in [provenance](provenance.json).

Use PyMuPDF 1.27.2.3, Shapely, pyogrio, pyproj and Poppler pdftotext for the full pass. It rebuilds from the original files and compares to the published tables. The second pass checks the Saudi pairs and reparses each Taiwan register byte span separately. Figure readings, the six extra listings and stage interpretations require a human review. [Reader tests](source/occurrences/check_nile.cjs) cover holds, routes, links, counts, selection and phone and desktop layouts.
