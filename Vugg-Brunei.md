# Brunei · two coal workings still needing locations

[Source files and fingerprints](Vugg-Brunei-inputs.csv) · [Solid coal measurements](Vugg-Brunei.csv) · [Verification script](source/occurrences/check_brunei.py) · [Map coverage](Vugg-country-coverage.csv)

The atlas has evidence of historical mining in Brunei even though its mapped inventory is empty for BN. Neither of these two workings has a verified portal, pit or property boundary in this review. No point was added. Coalfield letters, port locations and village names carry less spatial information than a surveyed mine plan.

## Muara and Brooketon

1. The [2014 JOGMEC coal survey, printed pp. 144–146](https://journal.jogmec.go.jp/content/300274013.pdf#page=166) describes commercial extraction from 1883 at Muara and the change of name to Brooketon. It places the working 1.6 km inland from Muara Bay. It lists five seam thicknesses of 4.8, 7.2, 0.9, 1.2 and 0.5 m and a dip of 63°. Its photographs on p. 146 show how hard it is to identify the former workings through vegetation. Figure 3.6-4 region A is a coalfield. A later visitor guide also identifies [the colliery by town and name](https://www.bruneitourism.com/wp-content/uploads/2025/03/Discover-Muara.pdf#page=1).
2. The [Malay gazette, order S 60, schedule p. 2106](https://www.jmm.gov.bn/wp-content/uploads/2026/07/Perintah-Barang-Barang-Purbakala-dan-Harta-Terpendam-Bil-S-60.pdf#page=3) lists **Tapak Lombong Arang Batu**, a coal mine site of 62.205 acres, 2.4 km west of Muara Port. The [Museums Department, 2006 list, item 12](https://www.jmm.gov.bn/monumen-monumen-dan-tapak-tapak-arkeologi/) agrees and lists 1888 under year built. The [English schedule, p. 2110](https://www.agc.gov.bn/AGC%20Images/LAWS/Gazette_PDF/2006/EN/s060.pdf#page=2) calls the same size and offset a “Charcoal Mine Site”. The English text was accessible through the indexed copy. Direct retrieval returned HTTP 404, so it has no local fingerprint. The Malay entry resolves the material. It does not name Brooketon. Keep that identity link provisional. The two distance descriptions use different origins. Neither fixes a longitude.
3. I inspected the Australian Survey Corps [Pelong Rock South West, 1945, T831 sheet 3146-III SW](https://www.awm.gov.au/collection/C2727915) at 1:25,000, accession RC11577.1680. On the [archival sheet](https://s3-ap-southeast-2.amazonaws.com/awm-media/collection/RC11577.1680/bundled/RC11577.1680.pdf), examine Brooketon, the piers and terrain to the west around eastings 4459–4463 km and northings 1454–1456 km on the printed Netherlands East Indies grid. No unambiguous mine symbol or labelled portal was identified there. The map legend distinguishes cliffs and buildings. Assigning one of those symbols to the colliery would need independent evidence.
4. A decisive next record would be the parcel plan for the 62.205-acre protected site or a workings plan with the tramway, shafts and survey ties. A protected boundary could support an area reference. It could still encompass several entrances.

### Three incompatible readings of output

* [Kaur (1995), pp. 79–80](https://oook.info/Sarawak/BabblingBrookes.pdf#page=16) gives 582,412 tons for Brooketon in 1888–1924 after excluding coal used at the mines. Sadong accounts for a separate 876,345 tons. Adding these reproduces the two-mine total of 1,458,757 tons. Do not assign it to Brunei.
* [JOGMEC Table 1.4-2, p. 7](https://journal.jogmec.go.jp/content/300274013.pdf#page=29) describes 650,000 as production in 1888–1924, with coal used at the mine excluded from exports. [The discussion on p. 144](https://journal.jogmec.go.jp/content/300274013.pdf#page=166) describes approximately 650,000 exported for the period it associates with 1889–1924.
* The accounting basis, units and periods need reconciliation using mine and shipping returns. No tonnage was added to the annual production series. The 1924 date closes the historic reporting period here. The survey's summary also mentions later wartime surface mining. It does not fix the extent of the excavation.

## Buang Tawar

[JOGMEC, p. 146, subsection (c)](https://journal.jogmec.go.jp/content/300274013.pdf#page=168) documents small-scale mining for steam launches at Buang Tawar on Berambang Island. The three reported coal beds measure 1.5, 0.6 and 0.48 m. Keep this working separate from the Kianggeh Valley outcrops in (b). Both belong to broad region B on the preceding page. An island centre or a roadside exposure cannot locate the working. Search for an original plan of Buang Tawar and a named landing or shaft tied to a survey grid.

## Chemistry check

[Figure 3.6-5, p. 148](https://journal.jogmec.go.jp/content/300274013.pdf#page=170) attributes ten analyses to an ESCAP report. The [transcription](Vugg-Brunei.csv) preserves six solid-coal fields for each printed row including every n.a. No fluid inclusion or simulator input follows from these measurements. Do not transfer Kianggeh rows to Buang Tawar using the shared B code.

* The headers give the as-received basis. Add moisture, ash, volatile matter and fixed carbon in percent. Total sulfur is separate and heating value is in kcal/kg. Five rows close exactly at the printed precision. Two contain only sulfur. Kianggeh rows 4 and 5 give 101.8% and 102.4%. Tutong row 8 gives 65.0%. The page image confirms 3.7 in the volatile column. Leave that value intact.
* Row 6 assigns Ingei River to B. The legend on [p. 145](https://journal.jogmec.go.jp/content/300274013.pdf#page=167) assigns the Ingei–Topi valleys to D. Keep the discrepancy visible until the underlying ESCAP table can be examined.
* The Brooketon passage on p. 146 gives 11.48% moisture, 1.58% ash, 40.24% volatile matter and 46.7% fixed carbon. The rounded values agree with row 1. The text also reports 0.36% sulfur and says its analytical basis is unknown. Row 1 has no sulfur value. There is no shared sample identifier to justify filling it.

### Replay

Save the five files from the [input register](Vugg-Brunei-inputs.csv) using the listed names in `source/occurrences/gaps-bn/`. Run `python check_brunei.py` from `source/occurrences` with pypdfium2 available. The script compares fingerprints before checking the Malay listings, selected passages, the two-mine total, all ten assay lines and the four-part sums. The HTML may change. Reinspect any changed edition before updating a fingerprint. The 1945 map, figure legend and interpretation of the two language versions still require visual or linguistic review. The source files stay outside Git.
