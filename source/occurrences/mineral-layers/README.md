# Mineral Layers · Experimental

[Open Mineral Layers on the globe](https://syntaxswine.github.io/mineral-globe/#mineral-layers) or choose **Field evidence → Mineral layers** in the public or offline globe. Mineral Layers searches the association records included with Lithos. It finds lines, broader bands and possible transitions between nearby mineral assemblages. These are patterns in reports. They do not establish a vein, a geological contact, production, or a mineral's absence.

## Overprint study

[Open the study](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/L06) · [Read the findings and limits](../../../Vugg-Overprint.md) · [Try Butte](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/Butte)

The study pins 54 candidates to the public network, with three matching rules at 1, 2 and 5 km. Each map circle stays at 15 km. The study opens the existing alignment inspector for omissions and globe projection. The Butte tab draws from a separate district study. It contributes no votes to the 54.

Run from `source/occurrences` with Node and Python 3. With the public checkout alone, the first two commands repeat the search on the embedded data, check the original-field digests and verify all nine table fingerprints. The last three reread the originals and need Shapely 2.1+, pyproj and pypdfium2.

~~~sh
node mineral-layers/screen.cjs
python mineral-layers/report.py
python mineral-layers/context.py --source /path/to/original/source
python mineral-layers/alaska.py
python mineral-layers/iveland.py
~~~

Restore the five paths in [the input register](../../../Vugg-Overprint-inputs.csv) below the source folder. Save [Mount Hayes](https://pubs.usgs.gov/of/2004/1266/of2004-1266.pdf), [Juneau](https://pubs.usgs.gov/of/2003/0456/pdf/of03-456.pdf) and [Iveland](https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf) beside build.cjs as mount.pdf, juneau.pdf and iveland.pdf. Scripts verify exact bytes and text anchors. Inspect the actual pages before changing an interpretation. The source PDFs are external.

To regenerate this edition, first run `node mineral-layers/screen.cjs --records --write`, then context.py with the source directory and `--write`, then screen.cjs without `--records` and with `--write`. Run alaska.py, iveland.py and report.py in order with `--write`. Review the resulting pairs, the four exceptions and district addresses. The public release script records the CSV hashes. Run the public build and repeat the checks without `--write`. For a different network, first replay and review its candidate identities and manual links. The bundle rejects a network hash mismatch.

## Try a comparison

1. Open **Field evidence → Mineral layers**. On a phone, expand Field evidence first.
2. Try **Two mineral groups** and **Group vs. neighbors**. Select **Compare layers**, then pick another mineral to ring its locations. Try the **Lines** and **Bands** tabs or the **Texas line** shortcut.
3. Select **Show on globe**. Rotate, zoom and select a marker. **Compare** returns to the same results. **Clear** ends the overlay. A mine-linked record offers **Open mine on globe**.
4. To focus on a region, center the globe there before opening the tool and choose a distance under **Globe center**. **Use [mineral]** requires the globe's selected mineral in group A. The default search considers every eligible mineral. **All records** plus **Include broad and element labels** gives the broadest coverage.

The default **Two mineral groups** test excludes triplets with two minerals in common. **Group vs. neighbors** includes every other eligible list. **Shared pair + one change** looks specifically for triplets with two terms in common.

## Find alignments

[Find alignments](https://syntaxswine.github.io/mineral-globe/#mineral-layers/alignments) tests one reported mineral at a time. Use the button at the top of **Mineral layers**. No compositional difference or pair of groups is required. Both searches run locally on demand, leaving the main layer filters, source records and permanent mineral list intact. Select a row to compare maps at the same scale. Choose a bright point or a record, omit whole coordinates, and project either fit onto the rotating globe. The results CSV follows the display filters. The evidence CSV keeps the supporting records and current omissions from both maps.

### Worldwide

The default uses a 15 km radius, five or more distinct positions, and all list lengths. Open the radius summary to change the radius, minimum support, required number of mapped layers per record or evidence. Search names, countries, source codes and window IDs with the text filter. The displayed locality is a nearby record name. The map center and the observations can lie in different places.

The worldwide pass uses the atlas association network, including broad labels. It scans each source separately and fits all eligible positive positions for each name in each circle. It has no 75-result limit and does not select a subset of points to make a fit pass. Each coordinate votes once for a given mineral and source. Two different minerals at identical sites keep separate results. The original-list extension uses the seven indexed sources and their eligible fields described below. It does not include additional material, unreviewed prose or records outside the network. **Lists + traced workings** adds only reviewed MRDS record and mineral pairs traced to a working. **Traced, omit two summaries** additionally withholds the Nome and Jamestown ankerite records as a sensitivity check. Neither option adds unresolved exposures.

The fitted axis, full transverse width and maximum gap use the same rules as the original Lines and Bands tabs. A qualifying span reaches 45% of the search radius. Width may reach one eighth of span for a line or one third for a band. The maximum gap along the axis must be at most 44% of span and at most 72% of radius. The axis bearing in the CSV is measured clockwise from north modulo 180°. With **Group overlaps**, a higher-ranking fit represents another if the same source and mineral share at least 55% of the smaller set of supporting coordinates. Grouping precedes display filters. Clear the checkbox to inspect the full set.

In the 184-layer public edition, 167,585 network records supply 184 mapped labels and 4,560 additional names. There are 72,256 mineral and circle combinations with enough support. Of 6,526 qualifying fits, grouping keeps 4,746 representatives, including 688 for additional names. The [520 without earlier points](https://syntaxswine.github.io/mineral-globe/#mineral-layers/unseen) include 77 lines and 443 bands across 149 additional names. These share no supporting position with the same mineral and source in any of the earlier 2,189 comparisons, including traced additions, whether the earlier fit succeeded or failed. The original candidate search excluded mapped labels, so they receive no novelty designation.

[Stricter checks](https://syntaxswine.github.io/mineral-globe/#mineral-layers/shortlist) keeps 54 of the 520 representatives, four lines and 50 bands. Of the 520, 68 retain a line or band after every individual position is dropped in turn. Of those 68, 54 also fail the geometry test when every eligible site in the circle is fitted together. This last check asks whether the entire distribution of reporting locations already forms a similar shape. A failure of the full set cannot rule out survey bias, shared documents or chance. A successful full set can reflect a real mineralized corridor. These are exploratory screens across many overlapping searches.

[Blacksburg](https://syntaxswine.github.io/mineral-globe/#mineral-layers/blacksburg) illustrates the dependence problem. MRDS and MED both give phlogopite lines about 22.5 km long at 13 positions. Twelve MED coordinates are within 25 metres of an MRDS coordinate. Twelve MRDS records share an indexed first reference. All 13 MRDS records have only one mapped layer, so requiring three removes every positive. Preserve the two source views separately. Counting 26 independent observations would require additional evidence.

### What was missed?

[Replay the five original searches](https://syntaxswine.github.io/mineral-globe/#mineral-layers/missed) preserves the original eligible records, group membership, role filters, radii and support minima. The comparison only changes how additional minerals enter the spatial test. All 892 ranked results are revisited. Of these, 737 reached the original minimum on both sides and 540 contributed the 2,189 shortlisted comparisons. The replay fits every additional mineral with enough positive positions across both groups, including traced working observations. The earlier eligibility label is computed from the filed lists before those additions. The second map opens the same source and circle to all list lengths, roles and record types.

| Original selection | Lines | Bands | Fits |
|---|---:|---:|---:|
| Already shortlisted | 52 | 141 | 193 |
| One or both groups too small | 45 | 37 | 82 |
| Equal reporting rates | 0 | 5 | 5 |
| Only one position on the higher-rate side | 0 | 1 | 1 |
| All fits | 97 | 184 | 281 |

The 88 skipped fits use 75 distinct combinations of source, mineral and supporting coordinates. Six fits repeat the same support set as an earlier fit. Thirty-three share no earlier supporting position for that mineral and source. Of all 88, 84 still fit after opening up the record filters, 22 survive every single-position omission, and 19 lose the fit when all originally eligible sites are used together. These counts overlap. The worldwide and replay results must not be added together.

[Equal shares](https://syntaxswine.github.io/mineral-globe/#mineral-layers/equal) finds six bands after adding traced workings. Jumper already entered the earlier shortlist on its filed counts. The five additional comparisons cover four areas. Two overlapping Persimmon Peak–Las Tablas microcline comparisons cover every eligible position. East Tennessee pyrrhotite does too, and widens beyond the threshold on expanding to all records. Saint Mary's analcime occurs at 4/16 and 2/8. That exact set of six points appeared in a different comparison near Franklin.

[Smart Mine](https://syntaxswine.github.io/mineral-globe/#mineral-layers/smart) is the one skipped fit satisfying all three stricter checks in this replay. The MED lists report muscovite at 4/8 and 7/14 locations. The 11 positions form a 20.07 × 5.80 km band. All 11 individual omissions retain a fit. All 22 eligible positions together are too wide. Opening to 26 sites leaves the same 11 positives. They have ten distinct lists. The MED records here have no comparable indexed MRDS lineage.

For **Jumper**, the three-layer search leaves out the two-layer Alameda and Vulture records. Adding both in the same circle gives ten ankerite positions and a 17.12 × 2.46 km band. With Jamestown withheld, nine positions form a 17.12 × 0.82 km line. Also omitting Rawhide still leaves eight positions along 17.12 × 0.86 km. The dependence on Rawhide described below is specific to the more restrictive record selection.

## Which recorded minerals are missing from the globe?

Open **Missing minerals**. **This district** compares the original fields for the current groups. **All results** looks across the current boundary, line and band shortlists. It lists each additional name once, showing the largest difference first. Select a name, use **Matching results** to switch districts and open an original record to check the spelling, role, ID and source link. **Show locations on map** adds gold rings that follow the same record test in **Compare radii** and **Show on globe**.

Try **Missing minerals → All results → Pyrrhotite** with the default 15 km mine search. Near Sarah Ellen the MRDS ore field lists pyrrhotite at 24 of 24 A locations and 0 of 8 B locations. Muscovite has the same counts in gangue. Those 24 records have 14 distinct ore and gangue lists. Near Mcdonald Mine all 28 records listing stilpnomelane repeat the same list. Check the references before interpreting either pattern.

**Save CSV** exports one row per matching comparison, respecting the name filter. The district view includes singletons and names with no comparison. The all-results view requires the chosen minimum on each side, a nonzero difference and at least two locations listing the mineral on the higher side. In this edition the default scan compares 129 of 168 shortlisted patterns and returns 196 comparisons for 51 candidate names. A candidate can appear in several overlapping circles. Do not sum their counts. The display ranks by absolute percentage-point difference, then total supporting positions, ore positions and name. The CSV retains the sign of A minus B.

### Evidence ladder

Open **Missing minerals → All results → Pyrrhotite → Evidence ladder** with the default 15 km search. Change the mineral above the ladder to compare candidates within the same window. **Source lineage** traces a selected record, including records with no listing. **Map** compares the listing positions with the locations behind matched lists, repeated fields, a shared work or a reviewed observation. Gold rings count positions. The ladder counts the units named in each row. Several positions can share one list. **Save records CSV** preserves individual record IDs, list groupings, source links, reporting controls and observation status.

Each step asks a separate question about the original records. The gap is the percentage listed on side A minus the percentage listed on the other side. A missing denominator gives **Not assessable**. No step provides a confidence score. These checks leave membership, rankings and the permanent layers unchanged.

| Step | Counting rule | Why counts change |
|---|---|---|
| All records | Count each qualifying original record separately, including eligible records at one position. | Shared locations, unrelated rows, short lists and positions with incomplete coverage stay outside the comparison. |
| Distinct lists | Count identical ordered primary fields once per side. | Equal lists can reflect similar mineralogy. Different lists can descend from a single report. |
| Source-lineage groups | Count a first-reference group once per side if any member lists the mineral. Show mixed groups and their denominators. | A missing indexed first entry is excluded. This recount starts from records. Shared reports and reporters indicate possible dependence. A reference alone cannot attribute a mineral identification. |
| Comparable reporting | Return to distinct lists. Match on the MRDS record grade and the total number of remaining names after hiding the candidate. Other sources use list length alone. | Exclude unknown or conflicting grades, incomplete lengths and combinations missing on one side. All eligible lists in each shared combination count, even with unequal group sizes. A second MRDS test matches grade and the two lengths separately. |
| Locality-specific observations | Count reviewed links only when source, ID, candidate and eligible field agree. | Other records remain unresolved. This small register has positive observations only. It supplies no absence or prevalence comparison. |

For reporting length, count distinct trimmed, case-folded terms in each primary field. Hide the selected name in every primary field in which it occurs. Preserve the complete ordered fields for list equality and keep the extra MRDS material field out of both tests. Repeating a term in two roles affects both role lengths. A retained gap can rest on just a few comparable lists.

**Sarah Ellen.** Promising regional mineral contrast. Observation independence unresolved. Sarah Ellen-specific confirmation still missing.

In this release, pyrrhotite goes from 24/24 vs 0/8 records to 14/14 vs 0/7 lists. The first-reference view has 3/3 vs 0/4 groups. Grouping by both reference and list gives 15 vs 7 combinations. The first reference is a reproducible grouping choice, never an assertion that it supplied the mineral names. All 24 A records refer to [Wright and Raman (1948)](https://pubs.usgs.gov/of/1948/0003/report.pdf#page=16), including four history mentions without a full title entry. The three matched lists per side still separate for pyrrhotite and muscovite. Cubanite separates in two of those three comparisons using its own matched records. The separate ore and gangue test has zero pairs and no verdict.

[Mindat at Sarah Ellen](https://www.mindat.org/loc-103420.html) cites [MRDS 10079992](https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10079992) for the three names. The survey section describes the workings. The source chain adds no independent sample. The reviewed register in ladder.js links pyrrhotite to [Gossan Howard microprobe data](https://pubs.usgs.gov/of/1978/1068/report.pdf#page=71), [the Betty Baker exposure](https://pubs.usgs.gov/of/1978/1068/report.pdf#page=101) and [Cranberry dump material](https://pubs.usgs.gov/bul/0455/report.pdf#page=128). A [guidebook account of muscovite dating at Iron Ridge](https://pubs.usgs.gov/of/1978/1068/report.pdf#page=68) is labelled as a secondary attribution. Do not transfer evidence across mines, catalogue aliases or mineral names. For additions, verify the named locality, mineral, field, evidence type and page before adding the exact record key and testing the exclusions.

### Reference data

The bundled lineage.json.gz covers the 60,296 public MRDS IDs in the current network. Its compact record grades come from the same archive as the mineral lists. The reference and reporter tables join only on the 59,901 IDs with matching coordinates in the detailed archive. Of these, 49,904 have an indexed first reference. Other sources have no comparable report index here. The browser inflates these tables on demand in the existing worker.

Use the [USGS MRDS archives](https://mrdata.usgs.gov/mrds/) or the [Penn State mirror](https://www.datacommons.psu.edu/download/canary/canary-downloads/other-minerals/mineral-resource-online-spatial-data-usgs/mineral-resource-occurrences/mineral-resources-data-system-mrds/). The detailed file is rdbms-tab-all.zip, SHA-256 `5ae9a451d862a7c4d0ef87b76751c9f3a74a025fd5e9fae3c469fbd0e6dd2b8d`. Reference.txt line 1 gives the first citation. Retain identifiable dated first entries and citations shared across records. Match complete normalized citation text before shortening display labels, with the reviewed title variants in lineage.py. Variant spellings can split one work. Generic citations can combine several. Reporter.txt uses original R rows only. The month is an entry date. The [USGS record grade](https://data.usgs.gov/datacatalog/data/USGS%3A5d712a5ae4b0c4f70cfd4e54) concerns completeness.

When the public network changes, refresh the three indexes against the same built page. After running missing.py below, run these from source/occurrences, giving the full archive path as the second argument. Rebuild the public page and offline hashes, then run the checks below. Keep raw archives outside Git.

~~~sh
python mineral-layers/lineage.py mrds.zip rdbms-tab-all.zip --write
python mineral-layers/lineage.py mrds.zip rdbms-tab-all.zip
python mineral-layers/notes.py mrds.zip rdbms-tab-all.zip --write
python mineral-layers/notes.py mrds.zip rdbms-tab-all.zip
~~~

### Search geological notes

Open **Missing minerals → Search geological notes**. Use **Current filters** or run five searches on demand in the local worker. The latter combines the defaults, all records with broad names, nearby lists with two minerals at 35 km, a minimum of three locations at 5 km, and ore only at 35 km. Candidate selection and ranking still use the original structured fields. The survey examines each candidate in its own comparison. Names that never qualified for a comparison remain outside this search.

In the 184-layer edition, the five searches return 2,189 overlapping comparisons. Of these, 983 use MRDS, 955 have at least one Geology comment and all 983 have a Geology or Deposit comment. The other 1,206 comparisons (MED, Tasmania and Victoria) lack comparable notes here. Of 8,172 distinct MRDS records, 8,126 match the detailed archive by ID and coordinates within 0.00001° per axis. There are 3,254 with Geology comments. These coverage numbers differ from the numbers of mentions.

| Fields | Record and mineral pairs | Records | Minerals | Comparisons touched |
|---|---:|---:|---:|---:|
| Geology | 71 | 63 | 15 | 52 |
| Geology and Deposit | 145 | 132 | 18 | 104 |
| All comments | 161 | 148 | 24 | 117 |

Counts are cumulative. Match case-insensitive whole terms, including components of hyphenated descriptions. Compare with both comma-separated ore and gangue fields even in ore-only mode. Three of the 161 pairs occur in Other material. The displayed excerpt surrounds the first match per comment line. Negation, qualifiers, historical names, host rocks and neighboring properties require context. Most mentions are unreviewed. The readings in notes.js are keyed to one record and mineral. A positive trial never adds a permanent layer or changes a record.

**Repeated wording.** Within a field and mineral, compare a window of nine case-folded words with punctuation removed, normally four words on each side of the first match. Shift the window at a line boundary. Shorter lines skip this test. Separately compare the complete original comment text including whitespace. Require two different records. In Geology, 40 of 71 pairs share a window and 14 share a complete comment. These counts can overlap. Repetition flags a possible documentary relationship. It cannot establish how many field observations were made.

### Geographic scope and documentary lineage

Open **Missing minerals → Search geological notes → Geographic scope & lineage**. Choose **No heading** to review the 46 unheaded record–mineral pairs. Search for a place, mineral or record number. The three filters must match the same occurrence of the mineral name. Expand a row for the passage, the basis for each interpretation, links to the source record and related text. The same details appear in Geological notes and Source lineage for individual candidates. Save passages CSV keeps each mention separate, while the record exports summarize the attributes.

The 71 Geology pairs have 128 name mentions. The heading describes where editors placed the text. A local or regional Geology heading carries forward in numbered Geology lines within the same MRDS record until another recognized heading occurs. No heading means neither heading preceded the mention. In this edition 20 pairs occur only under regional headings, five under both headings and 46 under neither. The 46 pairs cover 39 records and 61 mentions. Repeated mentions can belong to a single account.

| Interpreted scope of unheaded passages | Pairs | Basis |
|---|---:|---|
| Specimen / working | 11 | A sample, particular exposure, trench, vein or mine level |
| Mine | 15 | A named deposit, prospect or mine-scale feature, sometimes at another property |
| District | 2 | A provisional district reading of the Austinville–Ivanhoe sequence |
| Region | 11 | A belt, formation or regional metamorphic history |
| Unresolved | 7 | No defensible assignment at those scales |

These are readings of the surrounding text in the pinned archives. A rock name can describe host material, and a metamorphic grade can use a mineral as a label. Neither establishes a separate mineral identification. Of 2,189 comparisons, 955 have at least one linked Geology comment. Another 28 MRDS comparisons have other comments only. The 1,206 outside MRDS remain unexamined by this test. Missing coverage never counts as evidence for either side.

**Lineage** follows the individual mention. Traced observation requires a checked report describing that observation. Shared or inherited description flags identical comments, matching sentences or a reviewed textual relationship. The sentence test requires the whole sentence, case-folded with collapsed whitespace, and at least nine words. It compares with other coordinate-matched records, including ones that already list the mineral. This differs from the short nine-word window used for screening. Sentence boundaries are approximate and can split at abbreviations. Unique wording leaves independence unresolved. A shared passage can describe several genuine observations.

Among the 46 pairs, 18 have evidence of shared or inherited text, two have at least one traced observation and 26 remain wholly unresolved. At [Wackwitz](https://dggs.alaska.gov/webpubs/mirl/of/text/mirl_of80_08.pdf#page=27) the polished sections support jamesonite. The later phase list has its own unresolved specimen history. At [Norwegian](https://pubs.usgs.gov/pp/0157/report.pdf#page=95) Knopf describes quartz and ankerite at the 300 ft level in a second vein in the footwall. [Divide Hill](https://pubs.usgs.gov/of/2002/0113/ofr20020113.pdf#page=293) describes expectations based on [Divide](https://pubs.usgs.gov/of/2002/0113/ofr20020113.pdf#page=158). Ankerite and pyrrhotite in that comparison are excluded from the positive trial at Divide Hill.

**Wildman Mahoney and Lincoln.** Filter by Local Geology and shared lineage. Both [Wildman](https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10310692) and [Lincoln](https://westernmininghistory.com/mine-detail/10310639/) describe the 1906 consolidation in Identification line 1. Wildman Geology 3 connects the vein systems. Both local sections in Geology 4 contain the same sentence on shear-zone alteration. Both have the same original reporter and month. The longer Lincoln paragraph ends with Hazlitt and Russell (1990), also cited elsewhere at Wildman. The [2015 technical report](https://www.canadianminingreport.com/company_resource/150724_NI43-101_Sutte_Lin_F.pdf#page=58) groups the properties and [describes comparable alteration](https://www.canadianminingreport.com/company_resource/150724_NI43-101_Sutte_Lin_F.pdf#page=78). Neither the original extent of the sentence nor the direction of reuse has been established. The 1990 field guide text has not been checked. The linked passages remain available even with location or work exclusions.

Readings live in passages.py and are compiled by notes.py. Verify them against the original wording before changing archive editions. Unreviewed cases default to unresolved scope. No interpretation supplies a map listing or alters the original comparison.

### Compare visual evidence

[Open the comparison browser](https://syntaxswine.github.io/mineral-globe/#mineral-layers/compare) or use **Missing minerals → Compare visual evidence**. The five original searches run on demand, using the current edition. Choose any two views. Filter to changed counts or fits, changed line or band classification, all comparisons, or windows without Geology coverage. Select a result to load its original filters. You can also compare a single candidate directly from its records or evidence ladder.

The two maps fit the **candidate mineral** at eligible positions across both groups. They retain the original mapped mineral groups and search circle. One position with multiple positive records votes once. Each map uses the same north-up scale, with a full-circle option. The fitted span is the range along the principal axis. The shaded width spans the full transverse range. A dashed segment marks a rejected gap along the axis. A line or band requires the selected minimum number of positives and the same width, span and spacing thresholds used in the original search. These exploratory fits can survive even when both sides have the same reporting rate.

The visual tests have their own reversible selections. Click a point or choose a record to see its source, location flags and role in each map. The checkbox removes that record only from the second view. **Omit one position at a time** tests the fitted shapes by dropping each entire coordinate separately, including co-located records. It cannot identify common documentation by itself. **Save comparison CSV** exports the actions, local coordinates, group counts, dimensions, controls and report links. Counts use original list identities and recompute common reporting strata after exclusions.

| View | Evidence used |
|---|---|
| Filed lists | Eligible structured entries under the selected filters. |
| Traced notes | Also count the reviewed Wackwitz jamesonite and Norwegian ankerite observations from the Geology audit. |
| Traced workings | Also include the named Rawhide and Great App observations from the separate report review. Only the matching MRDS record and mineral qualify. |
| Reported exposures | Also test Bellows Creek, Center Creek Beach and Pacific Quartz observations whose original documentary lineage remains unresolved. |
| Summaries out | Start with reported exposures and withhold the reviewed Nome district and overlapping Jamestown records for ankerite. The reason differs at each locality. |
| Uncertain sites out | Traced workings without the positions marked as uncertain by the Alaska location review. |
| Shared listings out | Traced workings with listed records withheld when every indexed Geology mention of that mineral repeats elsewhere. This does not establish that the list itself was copied. |
| Idaho analogies out | Traced workings without the reviewed ankerite comparisons in Table 23. |
| Count shared prose | Deliberately permissive test. Start with traced notes and add reviewed, unblocked shared descriptions as if local. Do not interpret those additions as confirmed observations. |

The ore-only search does not assign an ore role from prose. Reports attached to existing listings add context without a second vote. The linked-text index uses the same exact comment and sentence rules as the omission survey. The 184-layer edition has 2,189 overlapping comparisons contributed by 540 of 892 ranked search results. Only 955 have any Geology comment. The additional report review does not change the earlier 71-pair audit. Missing coverage cannot establish independence.

#### [Hendrickson, Alaska](https://syntaxswine.github.io/mineral-globe/#mineral-layers/hendrickson)

The broad 15 km window takes its name from a prospect. [Cathcart, p. 238](https://pubs.usgs.gov/bul/0722f/report.pdf#page=76) describes its adit and sulfides without identifying ankerite there. [Hawley and Hudson, NM286](https://pubs.usgs.gov/of/2002/0113/ofr20020113.pdf#page=672) describe quartz, ankerite and albite in veins in pit bedrock at Center Creek Beach. They mention a 1995–98 operation and list a 1942 report as their primary reference. The observation history remains unresolved.

Adding the pit description turns six dispersed positives into a provisional seven-point band measuring 18.49 × 4.44 km. [NM250, p. 590](https://pubs.usgs.gov/of/2002/0113/ofr20020113.pdf#page=590) explicitly summarizes the Nome mining district. Its map point is not evidence of a working there. Withhold it and the projected gap reaches 11.04 km against a limit of 8.16 km.

#### [Jumper & Golden Rule, California](https://syntaxswine.github.io/mineral-globe/#mineral-layers/jumper-golden-rule)

[Julihn and Horton, Bulletin 424](https://digital.library.unt.edu/ark:/67531/metadc38783/) describe the three veins and altered schist at Jumper and Golden Rule on pp. 41–42. [Rawhide, pp. 26–27](https://digital.library.unt.edu/ark:/67531/metadc38783/m2/1/high_res_d/metadc38783.pdf#page=40) describes a tunnel and drill holes in ankerite-mariposite. [Dutch-App, p. 37](https://digital.library.unt.edu/ark:/67531/metadc38783/m2/1/high_res_d/metadc38783.pdf#page=53) identifies ankerite in the Great App vein. Both MRDS gangue lists name quartz and dolomite. Preserve them and test each additional historical report once. [Knopf, p. 36](https://pubs.usgs.gov/pp/0157/report.pdf#page=50) gives an Eagle Shawmut analysis under historical carbonate terminology. The test does not reclassify minerals under modern species definitions.

Adding Norwegian, Rawhide and Dutch-App changes the 15 km comparison from 4/15 vs 1/5 to 6/15 vs 2/5. That is 40% on both sides. The pooled eight-point fit is a 17.12 × 2.49 km band. [Jamestown MRDS 10072448](https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10072448) also names Jumper, Dutch App, Rawhide and Harvard. Its overlap warrants a sensitivity test. Harvard has its own description on p. 34 of Bulletin 424. Omitting Jamestown narrows the fit to a seven-position line 17.12 × 0.80 km. Either Eagle-Shawmut record can then be removed individually and the line still passes. Removing Rawhide instead creates an 8.20 km gap and the fit fails. Several descriptions share a publication, and mine coordinates need not coincide with the reported veins.

### Sensitivity tests

Open a candidate or **Missing minerals → Case studies**. All three test panels share a reversible state for that mineral. A new comparison starts fresh. The original ladder and maps stay unchanged. Save the records CSV to retain selections, sources, excerpts and reasons for exclusion.

- **Spatial stability** reruns the original geometric tests on the retained positions at the same center, scale and group definitions. Omitting a position removes all co-located records. Only locations in the comparison are selectable. Flags cover explicit MRDS approximate point references and a limited review of [Chapman and Foster, table 1](https://pubs.usgs.gov/pp/0625d/report.pdf#page=10). A question mark concerns locality. Applying a mine-name flag to other entries is an optional sensitivity test. Unflagged positions can also have errors.
- **Dependence** removes or isolates records sharing a work, reporter, list or passage. Each trial rebuilds comparable groups. The stricter comparison requires matching completeness grade, separate counts of other ore and gangue names, and the same first reference. A distinct list counts once on each side if it has a qualifying record. An unknown reference cannot supply a match. No matched denominator means the test is unassessable. The geometry responds only to spatial omissions.
- **Geological notes** tests a mention as positive on its own record while holding the retained memberships, list signatures, lengths and matching strata fixed. A position or matched list counts once. Reviews that explicitly identify absence or a different property are blocked from positive trials. Other excerpts still need manual review. None of the tests measures confidence or geological absence.

**Examples from this release**

- Cunningham, Alaska. Omitting four positions associated with [Harris and Brown](https://pubs.usgs.gov/pp/0625d/report.pdf#page=12) and [Cleary Hill](https://pubs.usgs.gov/pp/0625d/report.pdf#page=13) turns the band by 0.29°. The same-first-work test changes from 1/6 vs 0/6 to 0/5 vs 0/6. Testing the [Wackwitz jamesonite description](https://dggs.alaska.gov/webpubs/mirl/of/text/mirl_of80_08.pdf#page=27) gives 0/5 vs 1/6. The nearby Bellows Creek trench names both jamesonite and boulangerite. It remains outside this matched set.
- Constitution, Idaho. [Table 23, p. 69](https://pubs.usgs.gov/pp/0445/report.pdf#page=76) and [p. 71](https://pubs.usgs.gov/pp/0445/report.pdf#page=78) compare several mineral descriptions to other mines. Removing the six reviewed records in the original split-field match changes ankerite listings from 8/17 vs 2/16 to 2/11 vs 1/15. The same-first-work comparison then has no denominator. The broader paper filter uses explicit Idaho PP 445 references in the compact archive.
- Esperanza, Chile. Folding two checked variants of Boric, Díaz and Maksaev (1984) into one citation gives 12/17 vs 8/12. Nicolasa has one variant and 3/10 vs 4/8. Common documentation limits interpretation of both.
- Kennedy Mine, California. Ten records in the survey have the identical 3,816-character Geology comment naming ankerite. Nine are on side A of this line. Counting all nine as positives moves 2/12 vs 1/23 to 11/12 vs 1/23. This illustrates the risk of treating repeated prose as local evidence.

### Reading the evidence

- These are candidates for review. A listing does not establish abundance, production, a common origin or the cause of a pattern. A zero is an unlisted term within the checked population. The ranking is descriptive and examines many names.
- Joins require an exact source and source record ID. The extra mineral must be on a record that independently supplies the group. A location gets one vote even if a term appears in several fields or on duplicate records. For a split, shared positions and unrelated locations do not vote. For a line or band, the comparison uses other locations in the same circle with a list at least as long as the selected group size.
- Positions with incomplete source coverage are left out of the denominator. The ore filter excludes gangue. The MRDS additional material field stays visible for context. It never contributes a vote.
- A list signature compares the complete ordered source fields for a positive record, including the original spelling and punctuation. MRDS uses ore and gangue together. A repeated list may reflect common recording practices or similar material. Distinct lists do not establish independent sampling.
- The [archived MED vocabulary](https://github.com/PrabhuLab/Mineral-Association-Analysis/tree/9ff7b3d6e3e589b1954e4b421e4b2eb7f3fefa49/data/Extraction_MED_co-occurrences) supplies candidate names. Matching uses whole comma-separated terms, trimmed and case-insensitive. Bare elements and recognised atlas names and aliases are excluded. Variants, subgroup names, ambiguous terms and unrecognised spellings can still require manual review. The index does not add new atlas layers or search sites outside the association network.

### Source coverage and updates

The compressed index covers 164,766 public association records. Original USGS MRDS records supply ore and gangue. MED supplies only direct leaf locality lists. The remaining inputs are VMS column 41, the pCu and sedCu Minerals fields, Tasmania gangue and Victorian associated minerals. For the last two, the source is the original field transcription in the regional register. See [source register](../sources.json) and [regional inputs](../../../Vugg-regional-sources.csv). The three restricted bulk inventories, measurement-only records and individual study summaries are excluded. A source without comparable lists is marked unavailable.

A clean checkout rebuilds the page from the tracked `missing.json.gz` without the raw archives. To refresh it after changing the network, first build the new public page and manifest. From `source/occurrences` run the following with Python 3.12, NumPy, pyogrio and the referenced archived inputs. Supply `--inputs PATH` for a separate source/occurrences directory holding the research files. The copper and VMS archives reside one level above those inputs.

~~~sh
python mineral-layers/missing.py --write
python mineral-layers/missing.py
~~~

Rebuild the public release and run the checks below. The generator checks input hashes, the public network, exact IDs and coordinates. It stores a dictionary of unlisted terms, source record references, numeric signatures and row locators. It never writes to the research archives. When reviewing an updated export of any upstream database, recheck the recorded input hashes and field definitions. Rebuilding only the interface will not ingest new source files.

## How far does a pattern extend?

Select **Compare radii** in a district to compare 2, 5, 15, 35, 75 and 150 km circles. Each circle keeps the center, source, mineral sets and filters fixed. A regular radius change in the search panel still scans a new grid. Choose a circle to see the result and the reason a fit failed. Select a bar to see that strip on the map. **Save PNG** saves all six maps.

For boundaries, the 14 strips run from group A toward B along the original line between their centers. For lines and bands they follow the original long axis. The bars count distinct locations and the strips at the edges cover less ground. Hatching marks the part excluded by a globe center distance limit. Country and source filters can also affect coverage.

**Wider matches first** reorders the results in the current tab by how many larger circles qualify. Each must pass the geometry test, add at least one exclusive location to each group and stay within 20° of the original direction. A line can become a band and vice versa. A reversed A-to-B split does not qualify. The test skips circles cut by the distance limit and splits that lose support in the additional source field check. Ties retain the original score order. Selecting the button again restores that order. The 20° tolerance is exploratory. These circles overlap and reuse records.

## Can we isolate a local change?

Keep the defaults and select **Shared pair + one change**. Choose **5 km**. Near Elba, Montana, both groups list quartz and pyrite. One adds chalcocite and the other rhodochrosite. Inspect Poulin Mine (MRDS 10012454) and Silver King Mine (10014477). At Ontario Mine in Utah look for quartz and sphalerite with chalcopyrite or pyrite. Compare Lucky Bill Shaft (10014898) and Park-Utah No. 2 Shaft (10011501). The nearby place names label windows. They cannot assign a set to a particular mine.

A location earns a vote only if one record lists all three terms. Two terms in common must be present on each side. The search keeps equivalent triplets when their spatial membership is identical, then takes one comparison per pair of spatial groups. A complete subset without an exclusive population on both sides cannot pass. This means a pure addition to an otherwise unreported background needs separate evidence. The geometry test uses distinct positions in one source and excludes positions supporting both triplets.

**Compare layers** counts additional positions listing the common pair among eligible records. It reruns the geometry separately at each exact list length using the longest qualifying filtered list per exclusive position. To persist, a split must also keep the direction of the A-to-B axis within 90° of the original. A test with too few positions has no verdict. This is a sensitivity check on the same observations. Matching the number of terms cannot correct different analytical methods, localities copied between catalogues, repeated geological objects or preferential reporting. Results describe selected triplets, even where the records contain many more minerals.

### Replay on public network 39c6d88ba6fa

Run `node mineral-layers/replay.cjs` to write a local `.layers-review/replay.json` with hashes, filters, observations, source IDs, list lengths and results. The table uses the default mine scope, strict labels and all roles. Each search ranks and suppresses overlapping windows independently. Counts describe the displayed shortlist, with no estimate of event frequency or statistical significance.

| Radius | Minimum on each side | Candidates | Persists | Weakens | Too few comparable locations |
|---|---:|---:|---:|---:|---:|
| 15 km | 5 | 28 | 0 | 0 | 28 |
| 5 km | 5 | 12 | 2 | 0 | 10 |
| 35 km | 5 | 70 | 3 | 3 | 64 |
| 15 km | 3 | 71 | 2 | 2 | 67 |
| 15 km | 8 | 7 | 0 | 0 | 7 |

At 15 km the leading Mcdonald Mine window has 28 exclusive locations on the siderite side, each with four listed minerals. All five on the magnetite side list three. Comparing those populations cannot distinguish reporting depth from an overprint. At 5 km Elba retains the separation with five listed minerals (8 vs 5) and six (6 vs 5). Ontario Mine retains it at five (9 vs 7). The 5 km setting was explored after inspecting the default. These are leads for follow-up.

Check for repeated sampling of one vein, host changes and differences in recording practice first. Seek comparable samples from the same host across the inferred split. Record both candidate minerals, detection limits, weathering depth, textures and crosscutting relations. Use paired inclusion analyses only where the mineral generations are tied to their hosts. A spatial association alone cannot establish a shared starting fluid, a later event or its cause.

## Field audit · can a catalogue create a boundary?

Switch to 5 km, choose the shared pair test and open **Ontario Mine → Compare layers**. The apparent Park City split holds within one list length and fails a separate check. MRDS lists quartz and sphalerite on both sides. Galena also occurs at every exclusive location. The three-mineral search reports selected subsets of longer lists.

| Treatment of the 5 km window | Chalcopyrite only | Pyrite only | Both |
|---|---:|---:|---:|
| Association layer | 13 | 12 | 3 |
| Exclude the 11 disputed locations | 2 | 12 | 3 |
| Count the extra role at those locations | 2 | 12 | 14 |

All eleven have pyrite in `other_matl` on the **same row** as the chalcopyrite-bearing triplet. Both perturbations fail the five-location minimum. Keep the original memberships. The result concerns the MRDS choice of columns. It cannot establish a boundary between these minerals in the rock.

[USGS MRDS](https://mrdata.usgs.gov/mrds/) · mrds.zip SHA-256 `31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477`. Check mrds.csv rows 14692, 14695, 14698, 14700–14702, 14704–14706, 85767 and 99335, counting the header as 1. The corresponding dep_id values are 10014899, 10014902, 10014905, 10014906, 10014907, 10014908, 10014910, 10014911, 10014912, 10087986 and 10101915. Compare the raw ore, gangue, other_matl and ref columns.

[Boutwell (1912), USGS Professional Paper 77, printed p. 107, PDF p. 145](https://pubs.usgs.gov/pp/0077/report.pdf#page=145) gives a direct check against the mining descriptions. At Kearns-Keith (10014906) the author describes pyrite mixed with chalcopyrite below the Hanauer tunnel. At Daly-Judge (10101915) he describes pyrite within sphalerite on the 1,250-foot level west. Both references cite Boutwell. These checks trace the catalogue back to an earlier report and share its evidence. The same page locates pyrite in quartz and with sphalerite at Ontario near shaft 2, 1,500-foot level. Keep mine and level separate. PDF SHA-256 `f0f521432aac3b82e9a96d5235ba6a74ba4aed56b0675a7c917ea0e2dbf81029`.

[Salau](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/Salau) compares two examples of fragment and cement relationships in polished sections. These drawings illustrate the order in figure captions. They do not represent measured outlines. The six readings on the linked mine card are a provisional transcript from a separate study. [Survey evidence and limitations](../../../Vugg-Pyrenees.md#salau).

At Elba in the Butte district, the same role check finds no opposing additions. The 5 km window has 28 chalcocite-only positions and 18 rhodochrosite-only positions, with eight further detailed positions listing the quartz–pyrite pair. Enargite occurs at 20 of 28 and galena at 11 of 18 respectively. [Reed and Dilles, Ore Deposits of Butte, Montana, p. 25](https://mbmg.mtech.edu/pdf/geologyvolume/ReedDillesButteChapter_Final.pdf#page=25) describe comparable changes across vein zones and a complex growth history. A useful next test follows a single named vein at comparable depth across the two areas. Check for progressive changes along it versus later crosscutting minerals. No event is assigned to the Elba window. PDF SHA-256 `6888130c7dd64c7e34b8c824fcc619198ecb11710cdb5db163b881523b5357f8`.

### Replay the field check

`python mineral-layers/other.py` verifies [the side table](other.json) against the pinned archive in source/occurrences. The optional `--write` path regenerates it. It contains 9,105 source IDs with one or more exact matches to 174 lowercase ASCII keys in comma-separated other_matl, after trimming and folding case. Only these conflicting labels, source row numbers and IDs are needed for the check. The extension does not load raw archives at runtime. If the archive changes, review its edition before refreshing this check.

For MRDS and all roles, inspect the original exclusive groups in a fixed window. Mark an exclusive position as disputed only if a record already supporting that side literally names the opposite distinguishing mineral in the separate field. Count once per coordinate. No new sites are admitted, no sparse lists are padded, and words from different rows cannot combine. Fail if an exclusive count falls below the selected minimum or the shared count exceeds 40% of the smaller remaining group. A pass here checks only those two counts. Unrecognised names, synonyms and other unexamined fields remain possible. The catalogue and ordinary rankings are unchanged.

At five locations per side, 1 of 12 tested 5 km windows loses support. At 15 km, 1 of 27 tested loses support and one of the 28 candidates is outside this test. At 35 km, 1 of 64 tested loses support. Results from overlapping windows are dependent. Replay JSON records the exact challenged IDs for each window.

## Data and limits

- adapt.js maps the atlas's sites plus network extras, mineral keys, term roles and mine flags into the worker's tables. It preserves the atlas site ID for source links. There is no second membership database. The separate MRDS field audit challenges selected boundaries without changing the groups. Refreshing the globe's association payload refreshes the analysis when the page is rebuilt. New mine markers without mineral lists cannot participate.
- worker.js and engine.js compare one source at a time. The required minerals must occur together on one record. Exact positions count once per group. Shared positions and sparse records are identified separately. Working in one survey reduces coverage artifacts but cannot eliminate them.
- Searches use overlapping circles and local azimuthal equidistant coordinates. The engine groups sets with identical spatial membership. Boundary checks use the 24 best supported groups per side or compare a group to all remaining sufficiently detailed positions. The dashed estimate requires local support from both groups. Lines and bands use fitted axes, width and gap limits. Up to 75 ranked results per type are shown. The method panel explains the thresholds.
- The UI uses a shadow tree to avoid conflicts with the atlas. map.js projects fitted paths back to longitude and latitude. globe.js uses the atlas's current rotation and screen geometry. Showing the overlay keeps the search available for returning to it. Closing the explorer or clearing the overlay terminates its worker. The native globe keeps its ordinary layers visible. The background can look soft at district zoom.
- The globe edition uses nearby locality names and a globe-center distance filter in place of the standalone page's separate administrative polygons. The Texas preset runs a real USGS MRDS scan near the example. Results can change with coverage. Source terms and licenses in the globe still apply.

## Checks

The standard public build includes Mineral Layers. The analysis worker starts when the explorer opens. The large mine index loads separately when a mine is opened. For a local checkout, keep the adjacent Vugg-index files with index.html.

From source/occurrences, the following checks use the public data in a clean checkout. The preview flag writes a separate copy for a byte comparison. The engine tests verify counts, exclusions, duplicate locations, gaps, the date line, all three boundary tests and the Texas line.

~~~sh
node build.cjs --layers-preview
node mineral-layers/engine.test.cjs --compare-preview
node mineral-layers/notes.test.cjs
node atlas_parts.cjs --offline
~~~

With Playwright and Edge installed on Windows, test the checkout, the standalone download with networking disabled, or a deployed version.

~~~sh
node mineral-layers/browser.test.cjs
node mineral-layers/browser.test.cjs --offline
node mineral-layers/browser.test.cjs https://syntaxswine.github.io/mineral-globe/
~~~

The notes tests also reconcile every fit in the earlier visual replay, all 6,526 default worldwide fits and the worked examples. The browser test opens a temporary browser, checks the desktop and phone views, record navigation, native rotation and picking, overlay cleanup, comparisons and PNG export. Test screenshots are local to .layers-review in the checkout root. The test closes its browser and verifies the automation port has been released.
