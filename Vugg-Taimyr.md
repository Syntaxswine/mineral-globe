# Three names, one town coordinate

[Map symbols](https://syntaxswine.github.io/mineral-globe/#norilsk) · [Norilsk II](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/map/N6-9) · [Norilsk I core](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/core/NP-29-W) · [Komsomolsky textures](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/growth/G4) · [Sukhoi Log fluids](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/extracts/SL3)

Norilsk I, Norilsk II and the Norilsk–Talnakh district share a point in one inventory. The deposit records and maps let us separate the names and locate the approximate areas. They leave a different question open. What, specifically, did the historical producer label for Norilsk II describe?

## Read the older evidence first

The [edition register](Vugg-Taimyr-editions.csv) takes every Russian reference in the [previous release](Vugg-Disc.md) strictly between 68.5° and 70° N, 87° and 89° E. These 14 MAS, 19 MRDS and one report entry include 11 held records. Their original coordinates, commodity codes, production flags and review status survive. [Nine pairs](Vugg-Taimyr-repeated.csv) share identical coordinate strings. The [57 memo entries](Vugg-Taimyr-memos.csv) point into the original FoxPro file using the [Disc 2 member fingerprints](Vugg-Disc-members.csv). LOCATION and SYN help distinguish an entrance, an ore body and a reference point.

- MAS 4520000153, 4520000150 and 4520000107 all give 69°18′ N, 88°11′ E, TOWN, 5,000 m precision and 1935 as first production. The [three producer entries](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/history/DM-4520000150) do not justify three excavations at the marker or three independent dates. The concentrator also uses that position.
- The [1983 record for Norilsk II](https://reports.geologyscience.ru/kadastr_view_one.php?id=1250) gives А-43 / А-1001 and a description placing the deposit 7 km southeast of Norilsk. It mentions exploitation of other deposits. Its silence on working this one cannot prove that it was never mined. The [1984 Norilsk 1 entry](https://reports.geologyscience.ru/kadastr_view_one.php?id=1443) places that deposit 3 km south. The [2018 Norilsk I entry](https://reports.geologyscience.ru/kadastr_view_one.php?id=53955) preserves both А-74 and А-1220. Its reference point has moved about 1.12 km. The change of document does not measure migration of mining.
- These are [five catalogue entries](Vugg-Taimyr-catalogue.csv) from the Vernadsky State Geological Museum service, including the Skalistyy northern sector and Ugolny stream. All display a ±60 minute approximation warning. The preserved state describes the passport. The points are context only. The original survey files and underground plans remain to be checked.
- [Mertie 1969, printed p. 60](https://pubs.usgs.gov/pp/0630/report.pdf#page=65) places Norilsk II at about 69°00′ N, 89°00′ E. His p. 62 describes disseminated sulfides. MRDS M045645 cites Mertie in LOCATION, warns of inaccurate seconds and gives 69°18′24″ N, 88°17′08″ E. That is **44.29 km** from the printed estimate. Both survive in the comparison. No conjectural correction was applied.
- [Miroshnikova, p. 22](https://mgri.ru/science/protection/pdf/Miroshnikova/dissertation.pdf#page=22) recounts discovery of sulfide ores beyond Bolshaya Bariernaya in 1925 and the naming of Norilsk II. [Czamanske and others, Fig. 3B](https://pubs.usgs.gov/of/2002/of02-074/Resource_Geology/Resource_Geology.pdf#page=59) distinguishes the two intrusions on opposite sides of the fault. It places Medvezhy Creek on Norilsk I. [Likhachev 2020, PDF p. 3](https://repository.geologyscience.ru/server/api/core/bitstreams/21f8a5d4-d996-4f5f-b081-d449a514b83c/content#page=3) distinguishes Norilsk I, Norilsk II and Chernogorskaya. The intrusion outlines are geological evidence. Mining requires a separate source.

## Which symbols correspond to operations?

[Zientek and others 2017, Fig. N6](https://pubs.usgs.gov/pp/1802/n/pp1802n.pdf#page=23) shows ten symbols for nickel, copper and platinum-group element deposits. We assign local keys in PDF drawing order, retaining the labels printed next to them.

| Local keys | Map evidence | Operating evidence and limits |
| --- | --- | --- |
| N6-1 to N6-5 | Oktyabr’sk, Komsomolsk, Taimyrsky, Mayak and Skalisty mines | [2024 operating report](https://ar2024.nornickel.com/en/business-overview/operational-performance.html) identifies five underground mines working Talnakhskoye and Oktyabrskoye collectively. [2003 diagram](https://pubs.usgs.gov/of/2003/of03-059/of03-059.pdf#page=2) and Fig. N7A distinguish more mine areas. The report alone cannot allocate each shaft to an orebody. |
| N6-6 and N6-8 | Medvezhy Creek open pit and “Zopolyarny” Mine | [2007 study area, p. 16](https://fmm.ru/images/8/89/NDM_2007_42_Spiridonov_eng.pdf#page=1) names Medvezhy Ruchei and Zapolyarny at Norilsk I. The operator describes open-pit and underground mining by Zapolyarny. Its [resource account](https://ar2024.nornickel.com/en/business-overview/mineral-base.html) places activity in the northern portion of Norilsk I. No separate 2024 production assigned to Medvezhy. |
| N6-7, N6-9 and N6-10 | Maslovskoe, Noril’sk II and Chernogorskoye deposits | Keep as deposit symbols. In particular, MAS labels Norilsk II a producer while MRDS gives PROD N. A development plan, annual mine-level return or equivalent site document would help establish any extraction. |

The [operator index](Vugg-Taimyr-operator.csv) numbers HTML paragraphs from one, hashing their normalized text. It includes the Norilsk Concentrator paragraph to distinguish processing from extraction. This pass leaves the six missing producer IDs in this district on the [122-ID follow-up list](Vugg-Disc-unmatched.csv). It changes neither the public inventory of 781,907 nor the [country totals](Vugg-country-coverage.csv).

### Reconstruct the printed grid

The [grid lines](Vugg-Taimyr-grid.csv) and [symbol outlines and fills](Vugg-Taimyr-boxes.csv) use zero-based PyMuPDF drawing indices, in PDF points from the upper left. Ignore the legend square. Match each remaining stroke to the independent fill within 0.005 pt and use the stroke centre. Label placement was checked on a rendered page. The [symbol register](Vugg-Taimyr-symbols.csv) stores both the page position and the estimate.

Interpolate longitude from the x positions of the 88° E and 88°30′ E meridians at the symbol's y. Interpolate latitude from the y positions of the 69°30′ N and 69°10′ N parallels at its x. N6-1, N6-2, N6-3 and N6-5 extend north of the upper parallel. This local approximation uses the printed graticule. No mine boundary or surveyed datum transformation is inferred.

There is a measurable scale discrepancy. The 8 km horizontal bar corresponds to **7.38–7.43 km** at symbol latitudes on that grid. A square spans about 0.82 km diagonally. Treat the six decimal places as calculation output only. [Distances](Vugg-Taimyr-offsets.csv) follow the Disc haversine convention. The Norilsk II square falls 0.56 km from the 1983 catalogue point and 7.18 km from the Zapolyarny square. These are useful regional checks. A 0.56 km difference is smaller than the symbol diagonal and says little about a precise site. Conversely, Taimyr M046621 and Gora Chernaya 4520000151 differ by over 30 km from the candidate symbols. They remain separate.

## What is in the rock?

The [Norilsk core viewer](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/core/NP-29-W) follows five holes in [USGS Open-File Report 02-74](https://pubs.usgs.gov/of/2002/of02-074/). The [121 columns](Vugg-Taimyr-cores.csv) carry original sample numbers, rock codes and height in metres **above the base** of the intrusion. The five series are NP-29 at Norilsk I (22), KZ-1713 and KZ-1799 at Talnakh (20 and 34), KZ-1879 at Kharaelakh (28) and SG-28 at Lower Talnakh (17). Neither a height nor a number establishes a collar coordinate, date or mining depth.

The [assay register](Vugg-Taimyr-assays.csv) retains 48 fields per sample. Of 5,808 cells there are 5,535 numeric results, 52 upper limits, 210 other marks and 11 blanks. Preserve distinctions between hyphens, dashes, n.d. and blanks. In the viewer, hollow dots mark limits. Pt and Pd can overlap. A single high reading says little about average grade.

For instance, NP-29-W gives 6.5 m, rock code t and sample number 691.6. Compare [spreadsheet](https://pubs.usgs.gov/of/2002/of02-074/Geochemistry_Tables/Norilsk-1_NP-29.xls) and [text file](https://pubs.usgs.gov/of/2002/of02-074/Geochemistry_Tables/Norilsk-1_NP-29.txt). W36–37 give 9,100 ppm Cu and 9,300 ppm Ni. W40–41 give 2,500 ppb Pt and 47,000 ppb Pd. The [hole sketch](https://pubs.usgs.gov/of/2002/of02-074/Resource_Geology/Resource_Geology.pdf#page=59) places NP-29 on the Norilsk I intrusion. The sketch does not locate the assayed rock at the Medvezhy Creek pit. These are rock assays, separate from the fluid measurements below.

The replay reads worksheet one in each XLS and the corresponding Mac Roman tab-delimited text. Every sample column in rows 1–58 is checked. Compare numerical workbook cells against half the last printed decimal unit plus a small floating-point tolerance. Compare text cells after stripping padding. The two representations check transcription and rounding only. Retain original labels including H20+ in NP-29. The source headers set wt % for the major species, ppm for trace elements other than Pt and Pd, ppb for Pt and Pd and dimensionless isotope ratios.

## What grew later?

[Spiridonov and Gritsenko 2007, pp. 18–19](https://fmm.ru/images/8/89/NDM_2007_42_Spiridonov_eng.pdf#page=3) distinguish the broader Norilsk ore field from a particular vein system at Komsomolsky. The [ten observations](Vugg-Taimyr-growth.csv) include eight local textural readings, a model of sulfide zoning at Talnakh and a separate monazite overgrowth at Sukhoi Log. Row order is for navigation. It does not connect unrelated textures into one chronology.

In the Komsomolsky veins, calcite overgrows and replaces dolomite. In another relation, niccolite relics are enclosed by rammelsbergite 1, then nickelskutterudite 1. A second rammelsbergite rim and zoned nickelskutterudite follow in [Figs. 5–6](https://fmm.ru/images/8/89/NDM_2007_42_Spiridonov_eng.pdf#page=6). [Fig. 9A](https://fmm.ru/images/8/89/NDM_2007_42_Spiridonov_eng.pdf#page=11) records third-generation overgrowth. No internal ordering of the two diarsenides is inferred.

### Check analysis 48

[Table 3 on p. 24](https://fmm.ru/images/8/89/NDM_2007_42_Spiridonov_eng.pdf#page=9) links analyses 46–48 to an overgrowth on safflorite and 49–51 to isolated grains. Check the [printed fields](Vugg-Taimyr-probe.csv) and [six calculations](Vugg-Taimyr-iron.csv). The nickel count anchors a within-row atomic ratio. Any common normalization cancels.

```
Fe atoms implied by Ni = Ni atoms × (Fe wt % / 55.845) / (Ni wt % / 58.6934)
analysis 48            = 0.904 × (0.20 / 55.845) / (18.86 / 58.6934)
                       ≈ 0.010075
```

Using [standard atomic weights](https://ciaaw.org/pubs/TSAW-2007.pdf#page=4), the printed Fe count 0.100 is 9.9252 times the result. The other five ratios of printed to implied values fall between 0.9579 and 1.0130. A decimal place merits investigation. This test cannot identify which input or reporting step is responsible and leaves the published values intact.

### Calcite and an older extract report

The [fluid ranges](Vugg-Taimyr-fluids.csv) keep two distinct levels of evidence.

1. The 2007 paper reports primary NaCl–MgCl₂ inclusions in calcite from arsenide veins, 6.5–12.6 wt % NaCl equivalent. It estimates deposition at 127–216 °C and 0.1–0.9 kbar. The named analysts are on PDF page 4. There is no individual inclusion table tying the intervals to a particular working or generation. Do not join these endpoints.
2. The [COFFI digest, PDF page 24](https://cms.eas.ualberta.ca/pacrofi/wp-content/uploads/sites/29/2024/06/Pacrofi_Vol11_1978a.pdf#page=24) refers through Chemical Abstracts 91, 77039f to V. S. Aplonov and A. A. Moskalyuk (1978), Nauka, pp. 119–122. It gives 3.66–33.9 mg per 100 g of sample and pH 7.45–8.0 for extracts. The early Russian paper and individual measurements remain research leads. The denominator is sample mass, and extract pH need not reflect trapping conditions.

## Sukhoi Log is a separate deposit

[Distler and others 2004](https://doi.org/10.1016/j.oregeorev.2003.08.007) report fluid work at Sukhoi Log, far from Norilsk. The [2005 reference DU-131-20](https://syntaxswine.github.io/mineral-globe/#registers/disc/sites/DU-131-20) is a way into the evidence. The point does not locate the samples.

### Populations and a ratio that needs explanation

[Table 12, printed p. 36](https://repository.geologyscience.ru/server/api/core/bitstreams/0f8d6f5e-d222-4b32-9256-7cde852bcb4f/content#page=30) reports [seven groups](Vugg-Taimyr-populations.csv) with counts summing to 969. There are 713 in quartz–sulfide veinlets and 256 in quartz veins. The population register retains the original interval directions and the type numbers. Individual temperatures, salinities, pressures and gas abundances cannot be reconstructed by pairing endpoints. The authors heated before freezing on a THMSG-600 stage. Their salinity estimate for type 1 includes an adjustment for water in gas hydrate. The gas concentration convention follows the text on printed p. 38. Vapor mole percentages on p. 39 stay separate.

[Check group P2](https://syntaxswine.github.io/mineral-globe/#registers/taimyr/groups/P2), 184 inclusions in veinlet quartz. Assume, just for the check, that each ratio uses the two concentrations on a common basis for the same set of observations. CO₂ spans 1.8 to 7.6, methane 0.3 to 1.1. Even the lowest possible ratio is 1.8 / 1.1 ≈ 1.64, above the printed lower limit of 1.1. At the highest CO₂ value, even the greatest methane concentration would give 7.6 / 1.1 ≈ 6.91, above the printed maximum of 1.9. These are bounds, not synthetic pairs. [P4 and P6 pass the same limited test](Vugg-Taimyr-ratios.csv). The raw observations, selection rules for the ratio column and definition of the ratio would help distinguish different subsets or bases from a printing error.

### Four quartz extracts

[Table 13 and extraction method, printed p. 38](https://repository.geologyscience.ru/server/api/core/bitstreams/0f8d6f5e-d222-4b32-9256-7cde852bcb4f/content#page=32) describe breaking open inclusions at 450 °C, determining water by sorption and subtracting background. The heating temperature is a laboratory setting. The [sample register](Vugg-Taimyr-extracts.csv) retains the mass, solution volume and recovered water. The [156 analytical cells](Vugg-Taimyr-chemistry.csv) preserve 98 numbers in g/kg water, 42 blank cells meaning **not detected** and 16 n.d. cells meaning **not determined**. No blank was set to zero.

| Quartz sample | Numeric fields | Na, titration / ICP-MS | K, titration / ICP-MS |
| --- | ---: | ---: | ---: |
| 2/198 | 16 | n.d. | n.d. |
| 6/237 | 19 | n.d. | n.d. |
| 36/72 | 33 | 3.937 / 2.497 | 1.147 / 0.420 |
| 6-198.2 | 30 | 3.100 / 2.080 | 0.920 / 0.960 |

For 36/72 the two K results differ by a factor of 2.73. [Method comparisons](Vugg-Taimyr-methods.csv) use the footnote identifying titration and the unmarked ICP-MS rows. No average or preferred reading is imposed. The sample label 6/237 occurs twice in [Table 11](https://repository.geologyscience.ru/server/api/core/bitstreams/0f8d6f5e-d222-4b32-9256-7cde852bcb4f/content#page=29) beside a siderite-bearing veinlet association. It cannot select a fluid population. All four extracts pool inclusions from many quartz grains. This evidence does not verify an entire precursor solution.

## Replay and inspect

From `source/occurrences`, the following commands use the checked-in files.

```sh
python taimyr.py
node check_taimyr.cjs
python check_workings.py
```

- [taimyr.py](source/occurrences/taimyr.py) recomputes map estimates, distances, core profiles, comparisons and the [reader payload](Vugg-Taimyr.json). [check_taimyr.cjs](source/occurrences/check_taimyr.cjs) exercises 201 readings and their routes, including the separated 24,759 historical and ten N6 positions. Run `node check_taimyr.cjs --browser` with Playwright and Chromium for local phone and desktop interactions, dimensions, plotted elements and marker returns. Set CHANNEL to msedge for Edge.
- For source replay, save the exact files listed in the [26-file register](Vugg-Taimyr-sources.csv) to `source/occurrences/atlas36/taimyr38/`. Put each URL in a UTF-8 file next to it with `.url` appended to the full filename. Also put [Disc 2](https://pubs.usgs.gov/dds/dds-52/dds52_disc2.zip) in `source/occurrences/atlas36/disc2.zip`. Check the digests before using these files. The public release contains the registers and derived data. Publisher files and temporary images remain outside the repository. Mutable web pages may change.
- Run `python taimyr.py --sources`. Tested with Python 3.12, PyMuPDF 1.27.2.3, pdfplumber 0.11.9, lxml, xlrd 2.0.2 and Poppler pdftotext 25.07.0. The [36 page hashes](Vugg-Taimyr-pages.csv) cover raw gray pixels at 72 dpi and can vary between renderers. Compare file hashes first. Reserve `--write` for a deliberate rebuild.
- PyMuPDF extracts the printed grid, strokes and fills. pdfplumber independently checks all 20 rectangle positions. Poppler layout compares all seven Table 12 rows and all 39 Table 13 row strings. The second Poppler pass independently assigns each of the 114 nonblank Table 13 entries to its nearest sample heading and element label and checks the other 42 locations are empty. The article's non-XML minus code in the adjoining text is removed only from that bounding-box parse. Study interpretations, visual labels, figure readings and manually selected links still require judgement.

The historical data, graticule estimates, solid assays, grouped inclusions and bulk extracts remain distinct. No simulator code or recipes were modified.
