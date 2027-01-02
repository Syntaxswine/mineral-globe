# When two districts share a position

[Compare the 13 districts](https://syntaxswine.github.io/mineral-globe/#registers/far/districts/DM-4520003082) · [Explore the survey](https://syntaxswine.github.io/mineral-globe/#northpacific) · [Inspect the 40 holds](https://syntaxswine.github.io/mineral-globe/#registers/far/held)

## East Kolyma and Taigonoss

MAS rows 4657 and 4658 both give **N622300 E1505001**. Their names and commodities differ. The first describes East Kolyma and lists tin. The next describes Taigonoss and lists gold. The joint Russian and US geological compilation places the districts far apart.

| Record | Survey district | Digital position | From MAS |
| --- | --- | --- | ---: |
| [East Kolyma](https://syntaxswine.github.io/mineral-globe/#registers/far/districts/DM-4520003081) | P56-01 · Debin-Orotukan-Srednikan | 62°22′49″ N, 150°49′54″ E | 0.35 km |
| [Taigonoss](https://syntaxswine.github.io/mineral-globe/#registers/far/districts/DM-4520003082) | P57-01 · Taigonoss | 62°06′57″ N, 161°13′53″ E | 538.60 km |

The [1993 table, PDF pp. 192–193](https://pubs.usgs.gov/of/1993/0339/report.pdf#page=192) includes tin at Orotukan. The [subsequent summary, p. 33](https://pubs.usgs.gov/of/1996/of96-513-b/plac.pdf#page=33) lists gold as the major commodity of P56-01, and refers to cassiterite and scheelite, including uneconomic concentrations. This does not establish district-wide tin output. P57-01 describes at least twelve placers on the peninsula. The consecutive duplicate MAS position suggests copying. No source here proves how that happened. Both surveys cite the same earlier communications, so agreement between editions carries limited independent weight.

Of the [13 Russian MAS references](Vugg-FarEast-districts.csv) with no core position within 10 km in the [frozen comparison](Vugg-Disc-unmatched.csv), 11 have district counterparts within 570 m. The second large separation is [Allakh-Yun](https://syntaxswine.github.io/mineral-globe/#registers/far/districts/DM-4520000319). The MAS point refers to a town, 329.10 km from the survey district. Later record [P84](Vugg-NE-Asia.csv) repeats the district's coordinates. All distances use the stored MAS decimal angles and the digital survey angles with a spherical radius of 6,371.0088 km. The original raw MAS angles are retained. None of the district comparisons establishes a unique mine.

Check names as well as numbers. Chaanay shifts from Q59-02 to Q59-01. Ryveem and Kuvet shift from R01 to R60. Keperveem under Bilibino prints 165°60′ E in both editions, consistent with rounding the digital 165°59′39″ E. The earlier compilation lists a separate Karalveem placer at 166°00′ E. See [PDF p. 198](https://pubs.usgs.gov/of/1993/0339/report.pdf#page=198) and the [digital district summary](https://pubs.usgs.gov/of/1996/of96-513-b/plac.pdf#page=52).

## North Pacific coverage

Nokleberg and colleagues' [Open-File Report 96-513-B](https://pubs.usgs.gov/of/1996/of96-513-b/rfenatab.pdf) bears **1997** on its title page. Its regional compilation covers selected deposits and districts. Its named placers, prospects and production examples do not give a complete inventory or a current operating census.

| Map interior | Lode records | Placer records | Total |
| --- | ---: | ---: | ---: |
| Russia | 581 | 83 | 664 |
| Canada | 224 | 32 | 256 |
| United States | 237 | 43 | 280 |
| Held | 37 | 3 | 40 |
| Survey | 1,079 | 161 | 1,240 |

The [survey](Vugg-FarEast-survey.csv) preserves the printed and digital coordinates, major and minor commodities, deposit type, references and row locators. [Position checks](Vugg-FarEast-screen.csv) use the same Natural Earth map units as the country screen. Twenty-seven positions lack a single interior and 13 disagree with the supplied lode region. The placer export has no region field. Land is a display check only. Small islands, shoreline differences and border precision need individual review. The 1,200 displayed references occupy 1,194 distinct coordinate pairs in a separate historical layer excluded from core counts.

Five sets of displayed rows share coordinates. They include Tuguchak-1 and -2, the two Dambuki parts, the three Zeiya-Selemdzha parts and two Canadian pairs. [Ymir-Nelson-Slocan](https://syntaxswine.github.io/mineral-globe/#registers/far/survey/FEP-0013) repeats the exact position of Tulameen-Similkameen even though the sheet numbers differ. Cariboo-Hixon and Cariboo-Quesnel-Horsefly also coincide. These records remain separate, with links between all coincident survey entries, including those held.

Twelve rows lie outside the nominal sheet implied by the map code. This is an additional screening assumption, using 4° latitude rows from A at the equator and 6° longitude columns from 01 at 180° W. Edges count as inside. Some differences are a few arcseconds and districts can span sheets. The flag appears in the evidence and marker cards without moving a position. Investigate M11-06 and M11-09 against British Columbia field records before using those coordinates.

A second check looks for each normalized name, deposit type and nonblank commodity string in the PDF header band of the corresponding row. Short element symbols can recur elsewhere in that band, so this check cannot verify commodity rank. Eight long lode names stop early in the printed header. I checked those rows visually at PDF pages 25, 45, 53, 71, 95, 110, 120 and 221 (M10-33, N09-03, N10-06, O05-05, P04-07, P06-24, P08-14 and R53-03 respectively). The globe retains the longer digital names.

The same printed identifier can refer to a lode and a placer. Two identifiers even recur within the lode table, O08-08 for Kensington and Jualin, R55-01 for Tuguchak-1 and Tuguchak-2. Keys therefore include series and logical record ordinal. The [2003 comparison](Vugg-FarEast-editions.csv) matches each series separately at the nearest arcsecond without using the district number. The 251 matching source rows yield 259 candidate pairs, 227 with equal names ignoring case. Only 65 pairs have a later mapped working reference. This screen can miss a repeated site whose coordinates changed. No pair is merged.

## From placer gold to a bedrock fluid

The survey suggests that the Karalveem lode supplied gold to a placer in the Karalveem valley. Compare the [district example](https://pubs.usgs.gov/of/1996/of96-513-b/plac.pdf#page=52) with [lode R58-05](https://pubs.usgs.gov/of/1996/of96-513-b/lode.pdf#page=229). They describe different features. The later underground samples have no published collar coordinates here.

Kondratiev, Savva, Gamyanin, Kolova, Semyshev, Malinovsky and Kondratieva (2017), *Отечественная геология* 3, pp. 26–44, [repository record](https://repository.geologyscience.ru/items/015e87ca-b2cf-4120-9e17-671cbdf94a67). The following page links use the repository PDF.

* [Methods, pp. 29–30](https://repository.geologyscience.ru/server/api/core/bitstreams/06020bd4-65a5-4a66-ba6a-2fa9a3d2fd2a/content#page=4). A Linkam THMSG-600 was used. The authors describe 25 quartz plates, 65 homogenization measurements and 32 eutectic and melting measurements. They applied no pressure correction. The proposed fluid systems are based on cryometry. Salinity is calculated from ice melting for the water–salt system and gas-hydrate melting for the CO₂-bearing system. The method points to reference 23 for the latter, yet 23 concerns fault mapping and 24 concerns clathrate melting. No substitution or recalculation is assumed.
* [Table 7, p. 43](https://repository.geologyscience.ru/server/api/core/bitstreams/06020bd4-65a5-4a66-ba6a-2fa9a3d2fd2a/content#page=18). [Ten groups](Vugg-FarEast-groups.csv) across four sample numbers report 181–310 °C and 2.35–5.86 wt% NaCl equivalent overall. Each row summarizes at least five inclusions. Decimal commas, ranges, gas-phase Г, joint laboratory * and absent or unclear transition н are preserved. Sample 3002 retains the printed borate formula. Zone 75 and zones 74a/75a retain their separate labels. There is no basis for attaching a single temperature, pressure or ion assay to individual inclusions.
* [Table 6, p. 42](https://repository.geologyscience.ru/server/api/core/bitstreams/06020bd4-65a5-4a66-ba6a-2fa9a3d2fd2a/content#page=17). The [30 stage rows](Vugg-FarEast-growth.csv) follow the authors' diagram. Stages 1–5 are pre-ore, vein I, vein II, zones and secondary. The [47 original vector marks](Vugg-FarEast-strokes.csv) are reconciled to row labels. At least 15 PDF points of overlap with a stage column are required to ignore small extensions under clipping masks. Dashed entries and the question mark on Schirmerite survive. The chart shows stage presence only. It cannot assign a quartz generation to any measured fluid group.
* [Bulk analysis, pp. 40–41](https://repository.geologyscience.ru/server/api/core/bitstreams/06020bd4-65a5-4a66-ba6a-2fa9a3d2fd2a/content#page=15). The discussion refers to Kryazhev, but [reference 14, p. 44](https://repository.geologyscience.ru/server/api/core/bitstreams/06020bd4-65a5-4a66-ba6a-2fa9a3d2fd2a/content#page=19) names **Kekura**. Each major ion group sums to 1.00 in the printed units. The text also mentions mineralization of 25 g/L. The [21 bulk fields](Vugg-FarEast-unassigned.csv) stay unassigned pending a laboratory or sample record. No recipe or simulator setting changes.

### Following reference 14

[The proceedings, printed p. 89, PDF p. 91](https://www.spsl.nsc.ru/FullText/konfe/Shilo-100.pdf#page=91), resolve the subject of the citation. Kryazhev, Dvurechenskaya and Uyutov describe Kekura. Their [three columns](Vugg-FarEast-kekura.csv) give chloride of 1.2, 0.3 and 1.1 g/kg water for Krutaya, Pologaya and the ore field flank respectively. None matches the later 0.03. This rules out a direct transcription of a chloride column. It does not identify which analysis was quoted.

[Inspect Kekura](https://syntaxswine.github.io/mineral-globe/#registers/far/kekura/Kek1). The table reports 120 quartz inclusion analyses and six bulk analyses in their respective sections. The shared KCl–NaHCO₃ cell gives −12.5 to −7 °C. The common indicators are As, Sb, B, Li, Rb and Au. The columns preserve zone-specific indicators, homogenization, salinity, bulk chloride and four molar ratios. The abstract separates early Pologaya and later Krutaya mineralization. Its zone summaries do not pair each thermal reading with a bulk analysis. No coordinates are inferred from the district.

## Replay

From `source/occurrences`, run `python far.py` and `node check_far.cjs`. These check the public data without network access. For a full rebuild, save the [listed originals](Vugg-FarEast-sources.csv) under their file names in `atlas36/taimyr38`, with each URL in a sibling `.url` file appended to the full name. Supply the project's `ne-units.zip`, PyMuPDF and the existing geography dependencies. Run `python far.py --sources` to compare against the committed tables. Add `--write` only for intentional regeneration.

The parser splits on a carriage return followed by a map identifier and tab. Physical line counts include blank lines and embedded returns. Each zero-based byte range excludes trailing returns. The two digital angle representations agree within 10⁻⁸ degree. All printed pairs and map keys match the digital export in order. Seventeen records print 60 minutes. The screens preserve those strings and use the digital coordinates. The [page hashes](Vugg-FarEast-pages.csv) use PyMuPDF's extracted UTF-8 text and may depend on extractor version. File hashes cover the original bytes. The [build script](source/occurrences/far.py) distinguishes manual historical interpretations from generated data. Run `node check_far.cjs --browser` after the public build to test phone and desktop paths.
