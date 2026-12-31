# Central Asia · When the names stay the same

[Explore the 54 windows](https://syntaxswine.github.io/mineral-globe/#registers/pamir/windows/L13) · [Muruntau gas comparison](https://syntaxswine.github.io/mineral-globe/#registers/pamir/compare/7) · [Kyrgyz coordinate trials](https://syntaxswine.github.io/mineral-globe/#registers/pamir/gold/24) · [CAREE mine and occurrence register](https://syntaxswine.github.io/mineral-globe/#registers/pamir/tien/206)

## A change that a list can miss

At Kuru-Tegerek in Kyrgyzstan, the authors describe andradite-rich replacement of garnet skarn. They also describe pyroxene-rich replacement of pyroxene skarn. Read the lower left column of [Soloviev et al. 2024, p. 514](https://journals.rcsi.science/2686-7397/article/download/272943/251987#page=3). A specimen labelled simply “garnet” could sit on either side of the change. Look for an interrupted zone or a replacement front. A compositional traverse through the contact would help decide what happened.

In the **right** column, the descriptions of propylitic zones and late carbonate-phyllic veins share quartz, pyrite, chalcopyrite, molybdenite, pyrrhotite and native gold. The [2018 paper](https://doi.org/10.1007/s00126-017-0729-5) places some gold and sulfide enrichment where alteration overprints magnetite and garnet skarns. Its [abstract](https://hero.epa.gov/reference/4834241/) distinguishes a vapor and brine during boiling. Their reported salinities span 0.6–1.2 and roughly 31–39 wt% NaCl equivalent respectively. A single average would hide the proposed phase separation. [Eight fluid descriptions](Vugg-Pamir-fluids.csv) distinguish homogenization, interpreted cooling and phase separation. Only the first row here names the inclusion host explicitly. These are abstract-level constraints. Individual cells and samples remain unverified.

### Testing the 54 candidates

We kept the previous [distance calculations](Vugg-Scarp-stability.csv), sample positions, matching rules and candidate verdicts fixed. Each [pair](Vugg-Pamir-pairs.csv) joins a listing and a nonlisting by candidate, evidence role and source code in [the locality records](Vugg-Overprint-records.csv). Intersect their **strict mapped lists**, then remove the six recurring names. Only four occur in this vocabulary of background terms. Pyrrhotite can itself be the target. The underlying source may list many more minerals. Missing, unlisted and absent mean different things.

Across [54 windows](Vugg-Pamir-windows.csv), 23 have comparisons under at least one rule. The common names cover the whole shared mapped list for 1 of 7 original, 4 of 34 exact and 9 of 118 relaxed comparisons. Rules reuse localities. Here are the four exact matches, with the earlier position test allowing 100 m per member.

| Pair | Candidate | Shared mapped names | Closer to refitted line |
| --- | --- | --- | --- |
| [1](https://syntaxswine.github.io/mineral-globe/#registers/pamir/pairs/1) | Iveland · zircon | pyrite, quartz | unlisted |
| [31](https://syntaxswine.github.io/mineral-globe/#registers/pamir/pairs/31) | Rainy Creek · pentlandite | chalcopyrite, pyrite, quartz | unlisted |
| [32](https://syntaxswine.github.io/mineral-globe/#registers/pamir/pairs/32) | Rainy Creek · pentlandite | chalcopyrite, pyrite | listed |
| [74](https://syntaxswine.github.io/mineral-globe/#registers/pamir/pairs/74) | Juneau · pyrrhotite | pyrite, quartz | unlisted |

Rainy Creek splits both ways. Pair 32 also lacks consistent bracketing. At Juneau, check which host carries each sulfide at JU156 before comparing the two sites. A locality inventory can combine separate veins.

**How special is four?** Rank each mapped background term by count of non-held candidate records containing it, once per row, ties alphabetically. The four represented names rank 1, 3, 6 and 16. Enumerate all four-name sets taking two from ranks 1–4, one from 5–8 and one from 13–16. Of 96 sets including the reference, 68 cover fewer than four exact pairs, 6 cover four and 22 cover more. One set covers ten. [Try wider pools](https://syntaxswine.github.io/mineral-globe/#registers/pamir/controls/1) and [inspect all frequency vectors and histograms](Vugg-Pamir-controls.csv). Histogram bin zero means no pairs covered. These overlapping combinations are a sensitivity check. They cannot yield a probability for an overprint, establish shared geology or identify a fluid at another locality.

## Muruntau · Can two measurements carry the same label?

[Sergey G. Kryazhev, 2017 dissertation, section 3.4.1](https://www.tsnigri.ru/disser/kryazhev/Kryazhev_dis.pdf#page=168), Uzbekistan. Read pp. 168–169 for the author's sequence, pp. 34–39 for extraction limitations and p. 177 for gas selection. [Observations](Vugg-Pamir-growth.csv) distinguish sequence, replacement and spatial association. In particular, secondary inclusions exist in early hosts.

* [Tables 33–35, pp. 170–171](Vugg-Pamir-inclusions.csv) supply 43 liquid–gas, 15 brine and 17 carbon dioxide groups. Row IDs use table and PDF layout line. Counts and inequality signs belong to the group. П and В are interpreted as primary and secondary. Keep granite, quartz and carbonate blocks separate.
* For table 33, c1 through c5 give eutectic, ice melt, gas hydrate melt, homogenization with phase and mode in °C. In table 34 they give eutectic °C, solid phase count, liquid–gas transition °C, reported NaCl melt °C and MPa. In table 35 they give CO₂/CH₄, homogenization °C and type, density in g/cm³, formation °C and MPa. Blanks, printed dashes, undetermined values and decrepitation retain their distinctions in the CSV.
* [Table 36, p. 172](Vugg-Pamir-bulk.csv) gives 15 bulk quartz rows × 17 fields. Three pre-ore, four gold-quartz and two gold-sulfide rows belong to the deposit. Five barren-vein rows to the west and a gold vein from Auminzatau are separate comparisons. The ruled header places H₂O in ppm, CO₂ through B in mol/kg H₂O and As through Au in mg/kg H₂O. Zeros preserve printed precision. The author cautions that bulk extraction may miss material in insoluble phases. The table cannot establish a dissolved metal recipe.
* A partial charge check uses C = Na + K + 2(Ca + Mg), A = Cl + HCO₃ + 2SO₄ and 100(C − A)/(C + A). All rows close within 0.5% using the printed values. This tests arithmetic only. Covarying or calculated fields could give the same result.

[Shared labels](Vugg-Pamir-compare.csv) require the same host stage. Two literal matches have numeric ratios. A third match requires punctuation normalization. Two other labels have no paired numerical gas ratio. An unmatched or differently staged number never supplies a value.

| Sample | Table 36 CO₂ ÷ CH₄ | Table 35 chromatographic ratio | Gas ÷ bulk |
| --- | --- | --- | --- |
| М-273 | 3.73 ÷ 1.64 | 29 | 12.75× |
| М-231 | 2.65 ÷ 4.43 | 10 | 16.72× |
| МС2/1477 ↔ МС-2/1477 | 2.93 ÷ 2.23 | 13 | 9.89× |

Three sample histories narrow what can be said about timing. [Page 164](https://www.tsnigri.ru/disser/kryazhev/Kryazhev_dis.pdf#page=164) assigns М-273 to earlier label РМ-4-177д. A vein in that zone is cut by a dike, with recrystallization at the contact. The author places arsenopyrite II slightly after quartz II on [p. 165](https://www.tsnigri.ru/disser/kryazhev/Kryazhev_dis.pdf#page=165). [Page 167](https://www.tsnigri.ru/disser/kryazhev/Kryazhev_dis.pdf#page=167) calls the М-256 vein barren despite the ore-stage grouping. It links М-231 to МТ-9 at crosscut 9-2-25, with crosscutting carbonate veinlets at the margins. [Page 173](https://www.tsnigri.ru/disser/kryazhev/Kryazhev_dis.pdf#page=173) discusses primary inclusions in these dated samples. A secondary group at М-256 in table 33 can coexist with that account. Neither a dated vein nor a zone-level contact dates every trapped fluid.

The discrepancy survives restricting the comparison to literal labels. The dissertation discusses selection against visible secondary inclusions for gas measurements. We lack a split log tying the same aliquot, extraction fraction and mapped inclusion population to both tables. Check these before attributing the difference to a later fluid or a unit error. [Graupner and colleagues, ECROFI 2001, pp. 183–184](https://www.nk.ca/~aboo/mining/Muruntau%20model.pdf#page=2) also distinguish later fluids and a restricted brine occurrence. Their sample populations have no automatic crosswalk here.

## Four countries, 86 more inventory records

The [USGS Central Asia release](https://doi.org/10.5066/F7TM7913) covers occurrences, prospects, districts and mines. The [CAREE register](Vugg-Pamir-tien.csv) preserves all 384 workbook records, with 160 in Kazakhstan, 87 in Uzbekistan, 75 in Kyrgyzstan, 60 in Tajikistan and two in Turkmenistan. Each TSR identifier uses the **Excel row**, distinct from ID_CAREE. Check F–K for WGS84 and location notes, R and T for activity and method, U–X for commodities, minerals and alteration, BG for references. Hand-reviewed positive mining evidence, location verification, location class and a country test leave 12 mapped references in Kazakhstan, seven in Uzbekistan, three in Kyrgyzstan and one in Tajikistan. The remaining 361 stay available as context. The selection is incomplete. Never infer rare earth production from inclusion in CAREE.

The Kolesai entrance (198) and Kutessai II pit (206) have 2013 site-visit GPS sources. Aktyuz (163) has a different source and a by-product history. The USGS photo caption identifies both a dike and veins intruding the host at Kutessai II, without ordering them. Check the numbered photographs and caption separately. The workbook, panel image, caption and text metadata all match the supplied MD5 values. The XML metadata file had the listed byte length but a different digest. It is quarantined in the [source ledger](Vugg-Pamir-sources.csv) and supplies no data.

### Kyrgyzstan

[UN ESCAP volume 13](https://repository.unescap.org/items/1431b4f7-a72b-4046-b0b5-46d7e83c7cd3) provides a historical comparison. The [606 entries](Vugg-Pamir-atlas.csv) follow section VI, PDF pp. 138–159. KYA identifiers use the catalogue entry number. The separate map number can repeat. Status is historical. Use the rendered catalogue to check any OCR name or heading. The assigned material follows the section or subheading, with grouped labels preserved. No tonnage is inferred.

* On the 1997 plate, we read work symbols and the sample of other marks by eye. Use `pdfimages -f 2 -l 2 -png un.pdf sheet` to recover the 5817 × 3603 raster locally. The code gives pixel x and y from upper left, marginal ticks, symbol decisions and holds. The index and plate belong to the same publication. Their agreement only checks a transcription.
* Interpolate meridian ticks from the top and foot, then interpolate within 2° intervals. The last interval extrapolates east of 78°. Approximate parallel curvature between side ticks with a quadratic using 172 m per pixel. This is an empirical reading of a printed map. The extra decimals reproduce a calculation. Allow roughly 10 km or more for symbol positions, particularly in clusters or near leaders. Never navigate to them as shafts, entrances or parcels.
* Sixty entries use map positions. Two use deposit minutes. Bozymchak uses [IMC §6.2, PDF p. 276](https://minedocs.com/11/IMC_Competent_Report_Kazakhstan_Kyrgyzstan_05122011.pdf#page=276), with [later operator evidence](https://www.kazminerals.com/our-locations/bozymchak/) alongside the old unexploited designation. The other 543 remain off this layer. Examples include the possible Ak-Tyuz repeat, an obscured mercury symbol near 433, two edge cases falling in Kazakhstan, oil and water, and many unchecked symbols.

[Nikonorov et al., Gold of Kyrgyzstan, book 2](https://www.geokniga.org/bookfiles/geokniga-zoloto-kyrgyzstana-kniga-2-opisanie-mestorozhdeniy-rudnye.pdf) bears a 2004 title page but includes later information, e.g. 2013 on PDF p. 50. We use PDF pages as keys. [All 96 statements](Vugg-Pamir-gold.csv) retain line hashes and the coordinate text layer. Eighty parse strictly. Sixteen have a range, punctuation, character or direction issue. No silent character substitutions. A second Taldybulak in Talas on p. 50 is distinct from the left-bank deposit in Chuy.

We manually linked 23 entries to candidate [ministry register rows, edition 26](Vugg-Kyrgyzstan.csv). Split each 6° × 4° parent sheet into twelve columns and twelve rows, numbered west to east from the north. Test each coordinate against the union of named sheets. Of 18 parseable comparisons, 14 are internal and two are on a boundary within rounding. Sheet agreement only checks a region.

| Entry | Book to symbol | Diagnostic shift | Trial to symbol |
| --- | ---: | --- | ---: |
| [Taldybulak Levoberezhny, p. 24](https://syntaxswine.github.io/mineral-globe/#registers/pamir/gold/24) | 245.15 km | 72°40′ E → 75°40′ E | 1.52 km |
| [Ishtamberdy, p. 36](https://syntaxswine.github.io/mineral-globe/#registers/pamir/gold/36) | 111.93 km | 40°29′ N → 41°29′ N | 1.59 km |

Both trials enter a named sheet. Distances are WGS84 geodesics. The shifts were chosen after inspecting the map. Neither is used as a correction. Taldybulak uses the historical symbol with a conflict notice. Ishtamberdy remains unplaced. Four older approximate USGS references for three deposits are explicitly flagged at their original points. Confirm the contemporary site footprints before reusing them.

[Yearbook decisions](Vugg-Pamir-facilities.csv) link Bozymchak, Taldybulak Levoberezhny, Makmal and Jerooy across nine entries. Together with existing Kumtor and Solton-Sary references this leaves eight of 14 Kyrgyz IDs open. No ownership, evidence of current extraction or unique operation count follows from a match. Eight new TSR records fall inside [Tang–Werner footprints](Vugg-footprint-points.csv), five of which previously had no public point. Thirteen additions intersect the separate [Maus inventory](Vugg-Maus-points.csv), leaving eight fewer polygons without a point. The two surveys overlap. Neither test establishes operator identity.

## Bukuka remains open

A contemporary catalogue gives a more specific retrieval key. In *Летопись журнальных статей* 1960 no. 39, [entry 110255](https://dspace.nplg.gov.ge/bitstream/1234/456920/1/Jurnalnaia_Letopis_1960_N39.pdf#page=44) indexes the Bukuka galena paper with tables, an English summary and 16 references. The indexed text was readable, but the repository returned HTTP 410 on direct retrieval. No local original is claimed. In [Dobrovolskaya et al. 1973, PDF p. 10](https://www.fmm.ru/images/e/ea/TMM_1973_22_Dobrovolskaya_et_al.pdf#page=10), search by the title and issue. The extracted initials of Nissenbaum differ from the catalogue. SHA-256 of the 1973 PDF is `dc382e76294c99d496e21e6742bae4e2fa30fe7cb9e575997fe4b7acf9b05c99`. Neither citation identifies a pit for Buk-4. A table with a working or vein number and a matching 2019 field label would be decisive.

[The 2024 bibliography](https://journals.rcsi.science/0869-6055/article/download/279549/257925#page=10) narrows the earlier Ontoev, Nissenbaum and Organova lead to *Geokhimiya* 1960 no. 5, pp. 414–426. Compare [the 1981 reference list, item 4](https://fmm.ru/images/a/ab/NDM_1981_29_Sveshnikova.pdf#page=5) and [the previous galena review](Vugg-Terrace.md). These references identify a publication. The original sample table remains outstanding. No recovered sample label links 2019 Buk-4 to pit 18.

## Reproduce

In [source/occurrences](source/occurrences), run `python pamir.py` against the released tables and `node check_pamir.cjs` to test every view, link, gas ratio, coverage control and geographic trial. To compare the source extraction, restore snapshots by the relative paths and SHA-256 values in [the source ledger](Vugg-Pamir-sources.csv) and run `python pamir.py --sources`. This requires Poppler, openpyxl, pyproj and the existing Yearbook spatial dependencies. [The page ledger](Vugg-Pamir-pages.csv) fingerprints collapsed whitespace in Poppler layout text. Differences in extraction versions may change line breaks. Use the printed table, sample, stage, heading and page to adjudicate them. Manual readings are reviewable in [pamir.py](source/occurrences/pamir.py). The public build embeds the tables without redistributing the original scans. Vugg code and recipes are unchanged.
