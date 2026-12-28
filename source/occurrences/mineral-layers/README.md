# Mineral Layers side quest

This opt-in extension searches the association records already shipped with Lithos. It finds lines, broader bands and possible transitions between nearby mineral assemblages. Its results describe listings in source records. They do not establish a vein, a geological contact, production, or a mineral's absence.

## Try it without changing the release

The handoff branch is **codex/mineral-layers**. In a clean checkout of that branch, run these commands from the repository root with Node 22 or later.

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

## Adoption by the main agent

Apply the source commit to an integration branch. No generated index, manifest, mine parts or standalone Line Finder snapshot travels with it. Keep the current data work in its own checkout. The only existing files changed are the build entry point and .gitignore. All extension code lives in this folder.

- **For feedback**, use --layers-preview on an internally consistent checkout. It never publishes. The standalone Mineral Layers page is independent of this prototype.
- **For an enabled build**, add --mineral-layers to the usual local or public Node build, or set VUGG_MINERAL_LAYERS=1 just for the normal release process. The environment switch is inherited by the Node subprocess in public_release.py. Keep the usual publication, review and manifest generation steps. A standalone --rebuild with the feature enabled rewrites the page without regenerating release hashes. Use the preview flag for review.
- **To keep it off**, omit the flag and leave the variable unset. The release builder will omit the UI, worker, CSS and all atlas hooks. The branch includes no new package dependency or network endpoint.
- **For a permanent integration**, consider replacing the guarded hooks in bundle.cjs with first-class atlas callbacks. The hooks currently expose the existing lazy association loader and URL resolver, draw after the regular records, give pattern markers first pick, allow a higher zoom while an overlay is active and mount the UI before mine deep links run. A missing or ambiguous hook fails the opt-in build. An ordinary build does not depend on these hooks.

## Data and limits

- adapt.js maps the atlas's sites plus network extras, mineral keys, term roles and mine flags into the worker's tables. It preserves the atlas site ID for source links. There is no second mineral database. Refreshing the globe's association payload refreshes the analysis when the page is rebuilt. New mine markers without mineral lists cannot participate.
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
