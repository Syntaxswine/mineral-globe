# Butte · can a map separate two stages of mineralization?

[Explore stages and CO₂](https://syntaxswine.github.io/mineral-globe/#mineral-layers/overprint/Butte) · [Poulin](https://syntaxswine.github.io/mineral-globe/#mine/10012454) · [Silver King](https://syntaxswine.github.io/mineral-globe/#mine/10014477) · [Original search and controls](source/occurrences/mineral-layers/README.md) · [Page addresses and fingerprints](Vugg-Butte-sources.csv)

The 5 km Elba comparison in Mineral Layers picked out two groups of records listing quartz and pyrite. One group adds chalcocite and the other rhodochrosite. Equalising list length and reading an extra MRDS field did not remove the split. Two records illustrate why those checks alone cannot establish overprinting.

## Read from the card back to the rock

[USGS MRDS](https://mrdata.usgs.gov/mrds/) gives ore and gangue terms at mine scale. Both selected records cite Walter Harvey Weed, [USGS Professional Paper 74](https://doi.org/10.3133/pp74), 1912, and [Plate X](https://pubs.usgs.gov/pp/0074/plate-10.pdf). The references below concern the author's mine descriptions. They do not confirm the entire mineral list at a level.

| Record | Observations | What remains open |
| --- | --- | --- |
| 10012454, Poulin | [Printed p. 166, PDF p. 178](https://pubs.usgs.gov/pp/0074/report.pdf#page=178) places the workings on the Syndicate lode. Weed describes a lean, dry quartz vein between the 600 and 1,200 ft levels. | The reference spans printed pp. 160–166. The chalcocite-bearing fractures discussed on [p. 165](https://pubs.usgs.gov/pp/0074/report.pdf#page=177) continue the **Keegan** account from p. 164. Do not transplant them to the Poulin shaft. |
| 10014477, Silver King | [Printed pp. 250–251, PDF pp. 266–267](https://pubs.usgs.gov/pp/0074/report.pdf#page=266) distinguish a worked branch, a split toward Plymouth, a zinc-rich vein and a cross fault at the east face of the 250 ft level. Weed describes replacement and open-space quartz textures. | The cited description does not locate the MRDS rhodochrosite on that face. Crosscutting, texture and a named mineral have different spatial support. |

The proposed field test still needs two localities on one named vein at comparable depth in the same host. Compare weathering, quartz generations and crosscutting textures first. A coherent district pattern can be real even when these two mines cannot establish its cause.

### Underground labels

The [Montana Bureau of Mines and Geology collection](https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/data.html) identifies L25 volume 1 and P25 volume 2 in [its CSV](https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/assets/data/metadata.csv), rows 104 and 256 including the header. Use book and sheet names as well as the item URL. One volume can include several workings. Credit to the collection and original archives. The volumes are in copyright and are linked at source.

- [L25 volume 1, PDF p. 76](https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/objects/L25_Vol_1_MR.pdf#page=76) labels the Silver King 200 sill. Pages 78, 80, 82 and 84 run from 250-4 down to 250-1. [Page 86](https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/objects/L25_Vol_1_MR.pdf#page=86) labels Silver King 250 sill at bottom left, with 5595 in red. At the top, near grid 260, a shaft is labelled Plymouth. This supports a connection in the plan area. It cannot identify the exact face Weed saw or date this sheet to his visit. Page 94 has Silver King tabs but the plotted sheet itself says Carrie 250 sill.
- [P25 volume 2, PDF p. 1](https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/objects/P25_Vol_2_BSBPA.pdf#page=1) identifies Poulin North. Pages 36 and 40 carry Ravin 700 labels. A book title cannot assign a stope to a mineral sample.

## Compare observations and calculations

Rusk, Reed and Dilles (2008), [*Economic Geology* 103, 307–334](https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf), provide a district comparison. Open **Butte → CO₂** on either mine card. The dots have no supplied mine, sample or individual inclusion IDs. The authors describe seven samples for the Raman work. No dot is assigned to either mine or to a specific mineral generation.

1. [Methods, p. 309](https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=3) specify a Dilor XY Raman microprobe and a heating stage. The method uses the CO₂ to H₂O peak area ratio in homogenized inclusions. The estimated analytical precision and accuracy are better than ±1 mol% over this range.
2. [Figure 7 and text, p. 319](https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=13) report 19 Raman determinations in B35 and B60 inclusions spanning 3.1–7.8 mol% CO₂. The ICE calculation uses ice melting, clathrate dissolution and a bubble volume estimate. The authors separately discuss 106 inclusions with both transitions observed.
3. [Figure 9, p. 320](https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=14) compares calculated and Raman CO₂ on the same inclusions. The PDF contains [13 filled square markers](Vugg-Butte-Raman.csv), including two overlapping marks near 5 mol%. We count a fill once and ignore its outline. No inference about the other analyses follows from the number of plotted marks.
4. Using the symbol centres, eight of thirteen pairs differ by at most one mole percentage point. The largest absolute separation is about 2.4 points for F9-1, with measured CO₂ near 3.5 and calculated near 5.9. This is a descriptive check. The 1.06-point separation for F9-5 is close to the chosen cutoff. Two decimals in the CSV are useful for replaying the drawing. They do not describe laboratory precision.

**Replay.** The point labels follow PDF drawing order. The zero-based operation index comes from the decoded page content stream. Convert a marker centre (x,y) in PDF points measured from bottom left to mol% by multiplying each axis fraction by 8. Fractions are (x − 326.652) / (548.446 − 326.652) and (y − 501.125) / (722.129 − 501.125). The check also interpolates between neighbouring tick marks. Archive the PDF and verify the file hash before using any operation offset.

## Keep the chronology conditional

[Table 1, p. 314](https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=8) gives [ten directed comparisons](Vugg-Butte-growth.csv). EDM means early dark micaceous, PGS pale green sericitic, BQ/QMB barren quartz or quartz–molybdenite, GS gray sericitic and MS Main Stage. Most BQ/QMB veins cut EDM veins, but the authors report reversal at depth. Retain both observations with their context. Do not force one global order or infer a sequence of individual crystals from a vein class.

[Table 3, p. 322](https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=16) summarizes [six inclusion populations](Vugg-Butte-fluids.csv). Keep the phase of homogenization, H₂O–NaCl salinity basis and CO₂–H₂O gas basis distinct. The reported counts sum to 4,171. The atlas adds six summaries, with no reconstruction of 4,171 laboratory rows. B20(MS) includes primary and secondary material. Ranges do not define paired values for a precursor fluid.

[Check script](source/occurrences/check_butte.py) · restore the files named in Vugg-Butte-sources.csv under source/occurrences/portal78 with URL sidecars named like rusk.pdf.url, omitting the page fragment. Run python check_butte.py --sources from source/occurrences. The --write option rebuilds the reviewed tables and browser data. File and page-content hashes identify the edition. Reinspect the rendered pages when a scan changes.
