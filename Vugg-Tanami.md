# Can the next fluid be recognized?

[Compare the Groundrush inclusions](https://syntaxswine.github.io/mineral-globe/#registers/tanami/contrast/Sr88) · [Try the Callie stages](https://syntaxswine.github.io/mineral-globe/#registers/tanami/callie/9) · [Inspect the seven pairs](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/137) · [Source URLs and SHA-256](Vugg-Tanami-sources.csv)

## Groundrush, Northern Territory

A vein records an order. Dark quartz Q1 fractured. Lighter Q2 filled fractures and contains internal bands. Thin black Q3 cuts both. See [Zhou et al. (2019), Fig. 6 and adjacent text, PDF p. 8](https://openresearch-repository.anu.edu.au/server/api/core/bitstreams/fb493eeb-5d61-4d25-bb6a-bfe4429833cf/content#page=8). The authors give early salinities of 17.5–17.7 and later salinities of 17.7–18.2 wt% NaCl equivalent and caution about sample size. The ranges touch. The cut provides stronger evidence of order than the salt values.

The [publisher's supplementary workbook](https://ars.els-cdn.com/content/image/1-s2.0-S0169136819303580-mmc1.xlsx) for [this paper](https://doi.org/10.1016/j.oregeorev.2019.103189) identifies only 1a* and 1b* in sample 12249 as bright-zone inclusions, at Sheet1 C49–C50, note A123. Compare them with rows 31–36 and 40–45. We leave the other twelve individually unassigned. Numbers on fluid inclusion assemblages (FIAs) do not date those groups. No Q3 chemistry is inferred.

| Quantity | FIA 1 · 6 | FIA 2 · 6 | FIA 3 · 2 bright |
| --- | ---: | ---: | ---: |
| Mean homogenization °C, Y37, Y46, Y51 | 235 | 207 | 191 |
| Mean salinity wt%, Z37, Z46, Z51 | 17.52 | 17.70 | 18.00 |
| Sr µg/g, column P | 113.33 | 198.33 | 245 |
| Mean of 1,000 × Sr/Na | 6.54 | 6.02 | 5.41 |
| Mean of 1,000 × Ba/Na | 3.70 | 3.97–4.17 | 1.89 |
| Mean of 1,000 × Pb/Na | 0.877–0.884 | 1.118 | 0.184–0.456 |

**What survives the choice of scale?** For Sr, the sign reverses. P49 and P50 give 280 and 210 µg/g. F49 and F50 give 43,000 and 48,700 µg/g Na. The two individual scaled Sr ratios are about 6.51 and 4.31. Keep only row 49 and its ratio lies between the comparison means. Na was the internal standard, so the raw and normalized results are dependent. The normalized view tests composition at a given Na scale. It does not retrieve the raw instrument signals.

**What survives losing either bright inclusion?** Of 20 element fields, B, Na, Rb, Sr and Cs have higher bright means than both comparison means throughout the censoring bounds. Only Na and Sr retain that contrast with either bright observation alone. For B, one value is below 90 and the other is 1,790. After dividing each measurement by its own sodium before averaging, Ba and Pb alone remain lower in both single-inclusion tests. The two bright Ba values are 30 and 150 µg/g. The two Pb values are 15.8 and below 26.5. The contrast concerns ratios to Na, with no demonstrated depletion mechanism.

For each limit <L, let that observation range from zero to L as a conservative envelope. Keep reported numbers, including zeros. An unreliable result prevents a comparison for that element. Compare all three unweighted mean bounds with strict inequality. Repeat with each bright point omitted in turn, holding the other groups intact. These are sensitivity tests. They give no sampling confidence interval and cannot account for calibration error, selection of ablatable inclusions or dependence within a single piece of quartz. [All bounds](Vugg-Tanami-bounds.csv) · [Recompute](source/occurrences/tanami.py).

**Next observation.** Repeat across independently imaged fractures with inclusion-by-inclusion positions on both sides. Pair ice melting with each ablation, test Ba/Na and Pb/Na with matched limits, and check for mineral contamination. Another specimen with the same crosscutting order would help distinguish a repeatable fluid contrast from variation within 12249.

### Callie, Dead Bullock Soak

[NTGS, AGES 2000, Table 1, PDF p. 44](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/4a3cf70c-5dc5-49b7-b047-16d25db008bb/content#page=44) separates pre-ore quartz (200–400 °C, 6–8 wt% NaCl equivalent), ore quartz (310–330, 7–9), post-ore quartz (200–230, 12–20) and late carbonate (90–130, 13–26). For DBD0431, the supplement's Y15/Z15 and Y28/Z28 pairs are 274 °C with 17.09 wt% and 253 °C with 16.85 wt%. Both salinities overlap both later ranges. Neither temperature fits those later stages.

A discriminating detail appears in the [AGSO Research Newsletter 34, printed pp. 7–8, PDF pp. 6–7](https://www.ga.gov.au/pdf/Corp0015.pdf#page=6). Callie ore-stage gas-rich inclusions gave 310–330 °C and 7–9 wt% NaCl equivalent, with CO₂-rich and N₂-rich inclusions and no methane detected by Raman. The coexisting aqueous population gave **220–360 °C and 8–22 wt%**. Both workbook means fall inside that second rectangle. A population is compatible. No shared inclusion ID, correlated temperature–salinity observation or assignment of DBD0431 to that stage follows.

Two controls in the same newsletter prevent generalizing that comparison. At The Granites, the reported maxima of 73 mol% N₂ and 50 mol% CH₄ describe different inclusions. The coexisting aqueous inclusions gave 240–260 °C and 18–20 wt% NaCl equivalent. At Groundrush the gas-rich population gave 220–460 °C (mode 420) and 4–10 wt%, with methane prominent. Keep those populations apart from the selected laser groups and from the older data summarized in Zhou Table 1.

### From a number to a cell

* [70 individual records](Vugg-Tanami-fluids.csv) and [1,400 analyte cells](Vugg-Tanami-assays.csv) retain sample, group, individual ID, isotope, unit and Excel address. The study covers Callie, Groundrush, Coyote, Dempseys Choice, Kurinelli, Power of Wealth and Kurundi. The Coyote sample remains in Western Australia. The other six name links are deposit-scale. No survey coordinate locates a laser pit.
* The paper's methods and Table 2, PDF pp. 6–7, describe LA-ICP-MS with a 193 nm laser and Agilent 7900, NIST SRM610 external standard and Na internal standardization. There are 787 numbers, 589 detection limits and 24 unreliable results. Notes A121–A123 control interpretation. All 16 Callie Au fields U9–U14 and U18–U27 are limits ranging from <1.6 to <235 µg/g. Groundrush U43 gives 1.7. A high limit could conceal that concentration.
* [14 group rows](Vugg-Tanami-groups.csv) retain homogenization separately. No individual row reports Y. Only 25 rows pair ice melting X with salinity Z. [445 published means and sample deviations](Vugg-Tanami-checks.csv) reproduce using numeric cells alone, within 1e-7 relative or absolute tolerance. X52 and Z52 have enough numbers for a calculation but no supplied deviation. Those two calculated values remain labeled as such. This reproduction of the authors' arithmetic is separate from the limit envelopes above.

## Seven pairs in the 54 patterns

[Return to Mineral Layers](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/L45) · [Original search](Vugg-Overprint-pairs.csv) · [Pair decisions](Vugg-Tanami-pairs.csv) · [Both sides and source pages](Vugg-Tanami-sides.csv)

These are all seven pairs that passed the original-list comparison within 5 km. Removing the focal mineral gives matching lists **in the search vocabulary**. A tied background of only two reported minerals is weak evidence for a common host. The row numbers count entries after the header. The globe also offers the two original sides from each of the six affected candidates.

| Pair | Reports | What limits the interpretation |
| --- | --- | --- |
| [28 · L01](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/28) | Ljosland 5 and Mølland 2 | A pit with alvite and a dump with euxenite represent different exposure and terminology. |
| [29 · L01](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/29) | Tveit 2 and Ivedal 3 | Check the numbered quarry against Varmekrekken. The other list comes from an overgrown dump. |
| [38 · L02](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/38) | MH150 and MH144 | The source questions pentlandite at MH150. At MH144 the proposed alteration is pyrrhotite to marcasite. It cannot explain a pentlandite difference on its own. |
| [68 · L06](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/68) | Ertveit 4 and 5 | Historical separation about 20 m versus 57 m in the search. Monazite lacks a dominant rare-earth analysis. Limited blasting at 5. |
| [83 · L13](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/83) | JU156 and JU160 | Separate schist-hosted veins from altered diorite at JU156 before comparing with gneiss at JU160. |
| [110 · L37](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/110) | School Section 36 and North Wash | [Four USGS records](Vugg-Tanami-utah.csv) use two old MRDS IDs. One in each set has an empty ore field. Only 10015683 names montroseite. The additional rows are no independent check of its distribution. |
| [137 · L45](https://syntaxswine.github.io/mineral-globe/#registers/tanami/pairs/137) | Dyke deposit and Binghi River crossing | Two tin occurrences, with no host or deposit model supplied in the detailed state view. A mica contrast could reflect reporting or different material. |

At Binghi, compare [all 101 reports](Vugg-Tanami-binghi.csv) against the [GSNSW source tables](NSW-survey.zip). One has no occurrence within 100 m, 79 have one and 21 have several. Two nearest-distance ties produce 103 result rows. The named tin pair matches IDs 162477 and 162237 at 40.21 m and 13.90 m, within the stated 50 m accuracy of each reference. Only the crossing carries the field-checked label. Both have SN commodity records. Neither ID has a corresponding mine row. The [Dyke catalogue](https://www.mindat.org/loc-242944.html) also mentions feldspar and sericite, the [crossing catalogue](https://www.mindat.org/loc-242916.html) tourmaline and a small cut. The [Grafton–Maclean catalogue entry](https://nswdpe.intersearch.com.au/nswdpejspui/handle/1/2349) remains a lead. The original sheets and workings need checking. No absence or field relationship is inferred from this comparison.

## Survey decisions

Derived from Northern Territory of Australia (Northern Territory Geological Survey), [MODAT DIP003, March 2023](https://geoscience.nt.gov.au/gemis/ntgsjspui/handle/1/81745?mode=full) and [STRIKE Northern Territory Mines](https://data.nt.gov.au/dataset/strike---northern-territory-mines), [Creative Commons Attribution](https://creativecommons.org/licenses/by/4.0/). Derived NSW comparisons credit Geological Survey of New South Wales, CC BY 4.0. The globe selects, joins, tests and reformats fields. It does not imply survey endorsement.

* [3,440 decisions](Vugg-Tanami-records.csv) reconcile 3,438 Access records, 3,370 occurrence spreadsheet rows and [61 STRIKE mines](Vugg-Tanami-strike.csv). Two STRIKE IDs are new to that database. The three spatial exports agree on names and point positions within the checks in the script. Coordinate tests convert MGA94 zones 52 and 53 to GDA94 and use the GRS80 ellipsoid. The sub-two-metre round-trip threshold tests transcription. Field accuracy is often 100 m.
* 915 entries have mining or working status, 111 more have qualifying production evidence and 192 more have descriptions of physical workings. These 1,218 records have 1,200 distinct coordinate pairs. Multiple positions may also refer to one operation. [Period keys](Vugg-Tanami-production.csv) link 1,132 of 1,160 periods to a commodity and deposit. A positive ore or contained-product amount with a unit qualifies. The 28 unlinked periods stay separate. No attempt is made to sum overlapping periods or operation groups. A reported commodity is not necessarily a recovered product.
* Of 2,222 held entries, 2,215 lack working evidence in this screen. Six specific exclusions cover two tailings entries, a proposed excavation, an explicit negative, lenses alone and questioned shafts. At [Winchelsea](https://syntaxswine.github.io/mineral-globe/#registers/tanami/conflicts/6193) the two positions differ by 10,420.48 m. [Five disagreements](Vugg-Tanami-conflicts.csv) include that position, two STRIKE status changes and two Excel differences. Puwanapi (811) remains at source coordinates in the [coastline review](Vugg-point-review.csv).
* [7,197 ore associations, 5,748 gangue entries and 2,627 textures](Vugg-Tanami-terms.csv) stay at deposit scale. [1,614 alteration observations](Vugg-Tanami-alteration.csv) include 1,132 SYN, 118 PRE, 46 POST, 102 SYN/POST, one PRE/SYN and 215 unspecified. Twenty-three IDs have both separate SYN and POST codes. Twelve qualified for the map. [Juno](https://syntaxswine.github.io/mineral-globe/#registers/tanami/events/2018) records proximal chloritic alteration during mineralization and hanging-wall carbonitisation later (4175–4176). The fields cannot specify which mineral replaced which.
* All [2,851 pattern memberships](Vugg-Tanami-nearest.csv), [159 comparisons](Vugg-Tanami-trials.csv) and [54 windows](Vugg-Tanami-windows.csv) were retested against the Northern Territory references. None reaches the 5 km screen. Groundrush and Callie are independent controls.

### Identity, scale and the Yearbook

Seven operation-level links cover nine [USGS entries](Vugg-Yearbook.csv). Trace the site number to MODAT or STRIKE in the survey table. Gulkula (AUS0019) links through the comments at Dhupuma Plateau 5951. Gove (0020) is 5953, Merlin (0140) 5955, McArthur River (0211, three commodity entries) 5956, Bootu Creek (0240) 5949 and Groote Eylandt (0241) GEMCO 5950. The last uses the island alias and manganese operation. Production and current status are not reverified here.

For AUS0175, USGS names a Tanami open pit at Dead Bullock Soak under Newmont. MODAT 5948 covers the operation, surface and underground. Its alternate names include Callie and a spelling variant of Dead Bullock Soak. Callie 911 shares the exact position and alteration description. The [2004 activities report for MLS 154](https://geoscience.nt.gov.au/gemis/ntgsjspui/handle/1/84069) distinguishes underground extraction, mineralized pit-waste stockpile material and milling at The Granites. Keep the facility at operation scale. A particular pit, stockpile or active face cannot be identified from that pin.

## Replay

From `source/occurrences`, run `python tanami.py` to recompute the bounds and window comparisons from the public CSVs and verify the browser package. `python check_workings.py` checks the manifest, embedded data, map IDs, attributes and coordinates. The original matching rules live in [Mineral Layers](source/occurrences/mineral-layers/README.md#overprint-study).

For full source replay populate the ignored `binghi94/` paths in the [source list](Vugg-Tanami-sources.csv), preserving bytes. Extract the unmodified MODAT/Modat.accdb from dip.zip as binghi94/db.accdb. Install `npm install --prefix binghi94 --ignore-scripts mdb-reader@4.0.0`. Supply the existing mrds.zip and the unpacked NSW-survey.zip members alongside the script. With the globe Python environment including openpyxl, pyogrio, pyproj, shapely, lxml and NumPy, run `python tanami.py --sources`. The separate `--write` switch regenerates the products from inputs. The reader checks counts on each selected Access table. Exploratory reads of Host_Rock and Other_Report_Reference disagreed with their declared counts. They are excluded. The laser PDF and ANU download resolve to identical bytes. Page readings and the interpretation of the seven pairs are human-readable decisions for review, separate from the automatic cell tests.
