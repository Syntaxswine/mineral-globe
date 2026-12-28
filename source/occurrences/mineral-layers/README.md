# Mineral Layers side quest

This opt-in extension searches the association records already shipped with Lithos. It finds lines, broader bands and possible transitions between nearby mineral assemblages. Its results describe listings in source records. They do not establish a vein, a geological contact, production, or a mineral's absence.

## Try it without changing the release

In a clean checkout of main, run these commands from the repository root with Node 22 or later.

~~~sh
cd source/occurrences
node build.cjs --layers-preview
node mineral-layers/engine.test.cjs
~~~

Open **Mineral-Layers-preview.html** in the repository root. Keep the adjacent Vugg-index files there for opening full mine records. The preview reads the public catalog and network in index.html and verifies the existing payloads. It writes only the ignored preview page. A standard build without the flag is unchanged.

1. Open **Field evidence → Mineral layers**. On a phone, expand Field evidence first.
2. Try **Two mineral groups** and **Group vs. neighbors**. Select **Compare layers**, then pick another mineral to ring its locations. Try the **Lines** and **Bands** tabs or the **Texas line** shortcut.
3. Select **Show on globe**. Rotate, zoom and select a marker. **Compare** returns to the same results. **Clear** ends the overlay. A mine-linked record offers **Open mine on globe**.
4. To focus on a region, center the globe there before opening the tool and choose a distance under **Globe center**. **Use [mineral]** requires the globe's selected mineral in group A. The default search considers every eligible mineral. **All records** plus **Include broad and element labels** gives the broadest coverage.

## Integration review

This preview builds on [863f911](https://github.com/Syntaxswine/mineral-globe/commit/863f911) by the Mineral Layers agent. The original engine and desktop and phone suites passed against [d53f870](https://github.com/Syntaxswine/mineral-globe/commit/d53f870). That handoff searches 167,585 public association records across 184 minerals. The default mine search returned 53 boundaries, 40 lines and 75 bands. The default boundary rule excludes triplets with two minerals in common. The neighbor test can include any other eligible list.

Main adds **Shared pair + one change** to the Boundary test menu. This is a separate review mode. The ordinary site, release and offline builds exclude the extension. Only the preview flag activates it. The environment switch and public build flag from the handoff are retired here. No generated preview or test output ships. A future default release needs another review of those data, browser interaction and the preview hooks.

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

engine.test.cjs checks the preview against the unchanged public page, source counts, data exclusions, duplicate locations, gaps, the date line, both boundary modes and the Texas line. Run it against an ordinary public checkout before adopting the feature as a default.

For a browser test on Windows, make Playwright resolvable to Node and install Edge, then run the following from source/occurrences after creating the preview.

~~~sh
node mineral-layers/browser.test.cjs
~~~

The test opens a temporary browser, checks the desktop and phone views, record navigation, native rotation and picking, overlay cleanup, comparisons and PNG export. Test screenshots are local to .layers-review in the checkout root. The test closes its browser and verifies the automation port has been released.
