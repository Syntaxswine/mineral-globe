# At the working face · Brazil

[Two boundaries at Garimpo Billig](https://syntaxswine.github.io/mineral-globe/#registers/faces/boundary/MM-0127) · [Spin the Brazilian stations](https://syntaxswine.github.io/mineral-globe/#brfaces) · [Replay an imperial topaz calculation](https://syntaxswine.github.io/mineral-globe/#registers/faces/test/AP50-1)

## Where did the geologist stand?

At Salto do Jacuí, the mineral occurrence lists only a map sheet as the place. Three identifiers recover a working name. The distinction matters because the nearest mineral title marker and the polygon containing the point identify different applications.

1. [SGB occurrence 58991](https://geoportal.sgb.gov.br/server/rest/services/geologia/ocorrencias/MapServer/0/query?where=ID_OCORRENCIA%3D58991&outFields=*&returnGeometry=false&f=html) gives station 313895, field MM-0127. The [field description](https://geoportal.sgb.gov.br/server/rest/services/geologia/afloramentos/MapServer/0/query?where=ID_AFLORAMENTO%3D313895&outFields=*&returnGeometry=false&f=html) describes large pits, agate geodes averaging under 30 cm, subordinate opal and sandstone dikes. The [photo catalogue](https://geoportal.sgb.gov.br/server/rest/services/geologia/afloramentos/MapServer/2/query?where=ID_AFLORAMENTO%3D313895&outFields=*&returnGeometry=false&f=html) gives 25485 and 25486. The direct file for 25486 returned HTTP 404 here. The caption and the image have different verification status.
2. The [original map files](https://rigeo.sgb.gov.br/server/api/core/bitstreams/ada1d1d2-3439-4a8f-ac27-d6b5ca5f441d/content) put the same field and station at outcrop row 2 and the occurrence at mineral row 1. [Godoy et al. (2016), Table 6, printed p. 63](https://rigeo.sgb.gov.br/server/api/core/bitstreams/2e7c4fa6-dc7c-44bd-a7ab-898c7871271d/content#page=64) lists agate and opal separately in rows 16 and 17. Both coordinates agree at the printed precision. [Page 64](https://rigeo.sgb.gov.br/server/api/core/bitstreams/2e7c4fa6-dc7c-44bd-a7ab-898c7871271d/content#page=65) connects MM-127 to **Garimpo Billig** twice. The zero-padded identifier is unique among the 135 outcrops. [Figures 61–63](https://rigeo.sgb.gov.br/server/api/core/bitstreams/2e7c4fa6-dc7c-44bd-a7ab-898c7871271d/content#page=66) show the pit and a face.
3. [JCF-524 and JCF-525](https://rigeo.sgb.gov.br/server/api/core/bitstreams/2e7c4fa6-dc7c-44bd-a7ab-898c7871271d/content#page=53) are volcanic host samples. Neither identifier appears in the ten laboratory columns of Table 3. No sample-to-fluid assignment follows. The printed point for [Angico 15386](Vugg-Artigas.md#why-keep-angico-at-29-s-in-the-record) is 3.7981 km away. Recovering Billig’s name gives no reason to assign that amethyst to this pit.

### Same working, conflicting activity

[Read all 19 field accounts](https://syntaxswine.github.io/mineral-globe/#registers/faces/sheet/MM-0127) · [Row crosswalk](Vugg-Faces-sheet.csv) · [Published map](https://rigeo.sgb.gov.br/server/api/core/bitstreams/60c8ed3a-0bcf-40ee-b9c2-1350080ede0c/content)

The report's 18 resource rows describe 16 stations. Each matches the two original vector files and the national occurrence by field code, station, coordinates or ID as applicable. Both the agate and opal rows survive at MM-0121 and MM-0127. Eleven stations agree on the active flag. MM-0127 and [MM-0122, Ibarama](https://syntaxswine.github.io/mineral-globe/#registers/faces/boundary/MM-0122) are active in print and inactive in the national file. Three have blank national status. MM-0062 merits care even though the broad flags agree. The national reason says intermittent where the table says suspended.

Status chronology cannot be reconstructed from registration and publication dates. For example, the 2011 registration for MM-0127 predates the 2016 report. The snapshot provides no date for a change in status. The mapped accuracy class is 5–100 m. Neither source establishes present operation.

Of the 16 stations, 14 are on the working layer. MM-0073 and MM-0103 are classed as hillsides, despite evidence of extraction in the notes. Three additional working exposures in the outcrop file have no Table 6 row. MM-0124 describes a small disused quarry, MM-0133 a roadside extraction and MM-0071 a borrow excavation. This yields [17 GPS points on this sheet](https://syntaxswine.github.io/mineral-globe/#brsheet). Some DBF notes end at character 254. The national MM-0079 note also has quotation marks around a term where the DBF truncates it. The two fingerprints preserve the difference.

## How far can an inventory marker be from its own boundary?

A second test uses Angico’s uncorrected coordinates. No accepted title contains them. The nearest edge in a local 0.05° search is 234.6 m away at [ANB-810803-2015](https://syntaxswine.github.io/mineral-globe/#mine/ANB-810803-2015), FID 46618, listed for chalcedony. This cannot locate the sample or eliminate a historical working.

The [ANM review](Vugg-Lavra.md) uses representative positions inside selected mineral titles. An interior marker can be far from a field station inside the same polygon. I compared two independent spatial questions for all 3,947 stations below.

| Within 1 km of a core position | Inside at least one selected ANM polygon | Outside every selected ANM polygon |
| --- | ---: | ---: |
| Yes | 831 | 618 |
| No | [96](https://syntaxswine.github.io/mineral-globe/#brtitles) | [2,402](https://syntaxswine.github.io/mineral-globe/#bropen) |

Only 486 of the 831 have a nearest inventory point that belongs to a containing title. The entire [distance register](Vugg-Faces-nearby.csv) retains 3,261 positions, with secondary positions included. The [polygon matches](Vugg-Faces-parcels.csv) retain 953 station–polygon pairs for 927 stations. Of those, 902 fall in one, 24 in two and one in three. Boundaries can cover multiple workings and the grants can postdate the observations. The 2,402 are **coverage leads**. The spatial tests establish neither a new operation nor a count of missing mines.

At Billig, the closest marker (187.8 m) is [ANB-810561-2007](https://syntaxswine.github.io/mineral-globe/#mine/ANB-810561-2007), an opal title. The station lies 28.0 m outside that polygon. The point lies **26.0 m inside** [ANB-810856-2011](https://syntaxswine.github.io/mineral-globe/#mine/ANB-810856-2011), a chalcedony title with its marker 468.9 m away. Both edges lie within the 100 m outer value of the survey class. The [Ibarama station](https://syntaxswine.github.io/mineral-globe/#mine/AFB-313900) is outside the selected titles, 69.8 m from a 2026 saibro boundary. The report lists crushed stone. No claim of responsibility, ownership or exact commodity identity is implied.

The calculation uses the [41,779 accepted geometries](Vugg-Lavra-areas.csv) from the [SIGMINE archive](Vugg-Lavra-sources.csv), checked by individual WKB fingerprints and file SHA-256. WGS 84 station coordinates are transformed to SIRGAS 2000 (EPSG:4674). Test strict interior in both directions before projection. The [two insets](Vugg-Faces-boundaries.csv) use SIRGAS 2000 / UTM 22S (EPSG:31982), with distances to full boundaries, a 1.2 km selection distance, drawing only to 1,250 m per side of the centre, rounded to metres. The white circle is an illustration of the upper accuracy value. Distances to core positions use a sphere of radius 6,371.0088 km and the existing four-decimal km screen. Both tests use the published inventory snapshot alone.

## The national review

[Survey service](https://geoportal.sgb.gov.br/server/rest/services/geologia/afloramentos/MapServer) · [Station register](Vugg-Faces-stations.csv) · [Federal units](Vugg-Faces-coverage.csv) · [Previously held records](Vugg-Faces-review.csv) · [Catalogue references](Vugg-Faces-illustrations.csv)

The [earlier selection](Vugg-Brazil.md) began with mineral occurrences. This one begins with field observations. The 2 January 2027 snapshot has 10,128 outcrop IDs across the five tested exposure classes. Of those, 3,024 already have an SGB core link and 3,157 remain outside the new layer. Hold reasons, in priority order after excluding core duplicates, are uncertain gallery use (781), other prior exclusions (618), positioning method (1,741) and municipal checks (17).

The additional **3,947 stations at 3,901 distinct positions** comprise 1,371 quarries, 1,337 working faces, 724 borrow pits and 515 mine exposures. All have a GPS method, WGS 84 point and matching state and unique municipality in the [2024 IBGE file](Vugg-regional-sources.csv). The layer spans all 26 states. The Federal District has no record in the selected exposure classes. The 52,087 Brazilian core records and 96 unplaced yearbook IDs in the [country ledger](Vugg-country-coverage.csv) are unchanged. The separate station layer appears under Historical & survey layers.

* **What is recorded?** For 3,434 of the GPS stations, no occurrence matched by station ID across all 36,484 mineral records. Display the observed rock separately. Only 510 of all 3,947 have a linked substance. Field notes exist for 2,664. A place description triggers the earlier caution flag at 1,356. The point marks where the survey registered an exposure, which may include a road cut or adjacent ground. GPS does not by itself identify a pit entrance. The review does not assume current production.
* **What happened to the 827 vague descriptions?** The same station identifiers and exposure types now give [513 GPS positions](https://syntaxswine.github.io/mineral-globe/#brreview) from 514 records. The [Bonito station LR-0098](https://syntaxswine.github.io/mineral-globe/#registers/faces/stations/AFB-459495) has both 70382 (blank material) and 70383 (limestone). Only the 14 Sobradinho entries have the additional Table 6 check here. Of the other 313, 60 use maps and [MB_399](https://syntaxswine.github.io/mineral-globe/#registers/faces/review/57160) gives Erval Seco while its point falls in Redentora. The other 252 IDs returned no station in the two direct queries. A mixed control returned both known positives. The missing responses leave these cases open.
* **Acre** had no qualifying station in the earlier screen. Four Rio Branco field descriptions now identify [brick clay](https://syntaxswine.github.io/mineral-globe/#mine/AFB-308844), [a clay working](https://syntaxswine.github.io/mineral-globe/#mine/AFB-308849), [road material](https://syntaxswine.github.io/mineral-globe/#mine/AFB-308851) and [another clay exposure](https://syntaxswine.github.io/mineral-globe/#mine/AFB-308866). Three have no core position within 1 km. None has a matched SGB commodity row.
* **Photographs** are a catalogue check. Of the 84,222 illustration records, 5,939 link to 2,188 screened stations, including 945 of the mapped set with at least one catalogue entry. Row numbers are one-based within the returned files. Original descriptions and captions remain at the publisher. The digests use the decoded strings in UTF-8 with no normalization and an empty string for null.

### Which rock samples can follow a point?

[Open the quarry analysis](https://syntaxswine.github.io/mineral-globe/#registers/faces/rocks/JCC-805) · [All 530 cells](Vugg-Faces-rocks.csv) · [Table 3](https://rigeo.sgb.gov.br/server/api/core/bitstreams/2e7c4fa6-dc7c-44bd-a7ab-898c7871271d/content#page=43)

The report describes Acme ICP-MS routines 4A and 4B on printed p. 41. Table 3 gives ten volcanic rocks. Eight field labels match the sample list in the outcrop DBF after normalizing zero padding and hyphens. Two suffixes remain unresolved. MM085 faces MM-0085-A, and MM120G faces MM-0120. An exact sample match can occur without a working exposure. The raw decimal commas remain. Oxide percentages and the unnamed trace units are kept separate. Rows 32 and 33 of the analyte block both print Ni. For JCC-805 one reads 2.3 and the next 10. Neither row was renamed. These are **rock analyses** and should never be used as concentrations of the parent water.

## Imperial topaz · two ways to count salt

[Antônio Pereira](https://syntaxswine.github.io/mineral-globe/#registers/faces/fluids/AP50-1) · [Capão do Lana](https://syntaxswine.github.io/mineral-globe/#registers/faces/fluids/CL-1a) · [Growth observations and hypotheses](Vugg-Faces-growth.csv)

### Which fluid did the crystal record?

The [2007 congress paper by Rojas et al., p. 2](https://repositorio.usp.br/directbitstream/04443a44-4eb7-416d-86c6-110d7da60a63/2767943.pdf#page=2) gives the Antônio Pereira working as 658956 E and 7754021 N. A [trial](Vugg-Faces-trial.csv) with WGS 84 / UTM 23S places it 184.8 m from [SGB-74952, field MF-0634](https://syntaxswine.github.io/mineral-globe/#registers/faces/stations/AFB-507107). The coordinates on that page lack an explicit datum and zone. The outcrop register describes imperial topaz extraction at Antônio Pereira. Neither source links AP50 to that face. Neither point lies within an accepted ANM title. The closest boundary in a local 0.05° search belongs to [ANB-000369-1965](https://syntaxswine.github.io/mineral-globe/#mine/ANB-000369-1965), FID 427, for dolomitic limestone. The distances in SIRGAS 2000 / UTM 23S are 171.7 m from MF-0634 and 355.8 m from the trial position. The title cannot substantiate topaz extraction.

The authors describe primary aqueous inclusions and later carbonic fluids. [Table 2, p. 3](https://repositorio.usp.br/directbitstream/04443a44-4eb7-416d-86c6-110d7da60a63/2767943.pdf#page=3) describes **one secondary and two pseudosecondary groups** for AP50. None is labelled primary. The paper reports thermal measurements, suggests Na and Ca salts from phase behaviour and warns of metastability or other ions. [Table 3 and the conclusions](https://repositorio.usp.br/directbitstream/04443a44-4eb7-416d-86c6-110d7da60a63/2767943.pdf#page=4) report FLUIDS-derived compositions and a qualitative FTIR interpretation. No individual Na, Ca or methane concentration can be recovered from those statements. The three printed fractions sum to one even though the discussion mentions other components. Treat them as the reported model system.

The [2009 study, pp. 12–13](https://repositorio.usp.br/directbitstream/e5aa043d-7517-47c9-ae2e-7638c6947e2a/1758190.pdf#page=4) reports primary total homogenization mainly at 290–320 °C, lower values for pseudosecondary inclusions and study-wide salinities near zero to 9.6 wt% NaCl equivalent. Its [bibliography](https://repositorio.usp.br/directbitstream/e5aa043d-7517-47c9-ae2e-7638c6947e2a/1758190.pdf#page=8) identifies the 2007 paper. The 2009 ranges do not supply missing AP50 measurements. The [three AP50 rows](Vugg-Faces-AP50.csv) preserve separate CO₂ melting, CO₂ homogenization, eutectic, ice and clathrate temperatures. CO₂ homogenization alone gives no whole-fluid trapping temperature.

[Bello et al. (1996), pp. 93–96](https://repositorio.usp.br/directbitstream/4baa92f4-0271-43cf-940f-c2503ceaec68/0921551.pdf#page=3) classify Capão do Lana inclusions by texture (letters a–d) and sample group (numbers 1–3). Type d occurs along healed fractures terminating inside topaz. They interpret this as pseudosecondary. On [p. 101](https://repositorio.usp.br/directbitstream/4baa92f4-0271-43cf-940f-c2503ceaec68/0921551.pdf#page=11) they suggest later Group 3 trapping from lower carbon dioxide fractions and lower homogenization temperatures, while retaining an alternative involving fluid interaction. The numbered groups alone cannot establish a timeline. Neither their groups nor the AP50 groups are single-inclusion assays. No Capão sample has been assigned the Antônio Pereira coordinates.

[All 12 Capão rows](Vugg-Faces-capao.csv) keep the original order of each slash pair. The CO₂ phase volume is in percent, temperatures in °C and densities in g/cm³. The row keys join [Table I](https://repositorio.usp.br/directbitstream/4baa92f4-0271-43cf-940f-c2503ceaec68/0921551.pdf#page=4) to [Tables II–III](https://repositorio.usp.br/directbitstream/4baa92f4-0271-43cf-940f-c2503ceaec68/0921551.pdf#page=5) by group and letter. The high-temperature range in Table I repeats a CO₂ heading. Its adjacent mode and discussion support total homogenization as the intended reading. Groups 2b and 2c show dashes in both high-temperature fields. A Table III mean comes from average clathrate melting, so keep it separate from Table II endpoints. [Printed p. 98](https://repositorio.usp.br/directbitstream/4baa92f4-0271-43cf-940f-c2503ceaec68/0921551.pdf#page=8) starts Group 3 salinity at 6.51, while the lowest Table II entry in that group is 6.81.

### A numerical diagnostic

[Replay AP50](https://syntaxswine.github.io/mineral-globe/#registers/faces/test/AP50-1) · [Inspect the impossible fraction](https://syntaxswine.github.io/mineral-globe/#registers/faces/test/CL-2c) · [All calculations](Vugg-Faces-fractions.csv)

Test a salt-and-water denominator. For water fraction W and the printed salt fraction S, compute

```text
wt% = 100 × 58.44 × (S / n) / (18.01528 × W + 58.44 × (S / n))
```

Use n = 1 for formula units. Use n = 2 as a diagnostic for an entry counting both ions of NaCl. This excludes carbon dioxide from the aqueous denominator in both cases. A [FLUIDS ISOC example, Buthelezi (2018), Appendix 3.2.2](https://wiredspace.wits.ac.za/server/api/core/bitstreams/add69347-19e2-4781-9f1e-281ebc721923/content#page=198) describes dissociated-ion inputs. That example is from a different study. It does not establish the option used by Rojas or the meaning of their XNaCl column. It also does not demonstrate a particular degree of physical dissociation.

| AP50 group | Printed wt% | Formula units | Half salt fraction |
| --- | ---: | ---: | ---: |
| 1 | 8.03 | 14.86651 | 8.03016 |
| 2 | 3.48 | 6.73116 | 3.48280 |
| 3 | 3.42 | 6.59425 | 3.40954 |

The third result would round to 3.41 using displayed inputs alone. Allowing ±0.00005 in each printed four-decimal input and ±0.005 in the printed salinity yields overlap for **all three** under n = 2 and none under n = 1. These are arithmetic intervals, not instrument uncertainty. Test closure separately using a maximum sum discrepancy of 0.00015. Reproducing the salt calculation does not establish a complete fluid chemistry.

At Capão do Lana, pair the first endpoints as printed and the second endpoints as printed. Where there is one salinity, try it against both sides. Independent ranges need not refer to the same inclusion. For this diagnostic, 17 of 24 endpoint comparisons fit n = 1 and none fits n = 2. Fourteen fit both n = 1 and closure. Eight triples miss closure and one includes an impossible fraction, **1.1864** for the first XCO₂ of 2c. Retain it verbatim. The salinity test for that endpoint still succeeds because CO₂ is absent from the calculation. The original FLUIDS inputs and outputs with units and component definitions could resolve the convention. No simulator values have changed.

## Replay and audit

The [source ledger](Vugg-Faces-sources.csv) gives the exact download URLs, byte counts and SHA-256 fingerprints. Save each file unchanged in `source/occurrences/atlas36/face43` with its URL in a UTF-8 file named by appending `.url`. Use the same [Brazil station files](Vugg-regional-sources.csv), IBGE boundary ZIP and [Brazil title archive](Vugg-Lavra-sources.csv) under the paths in their ledgers. Revised upstream exports can have different contents or object IDs. Reproduce the specified snapshots before interpreting any differences. The publisher's three bundle MD5 values and sizes were also checked. [Page fingerprints](Vugg-Faces-pages.csv) use PyMuPDF text with whitespace collapsed. These and the full file hashes identify the source. The topaz tables were transcribed visually, including commas converted to decimal points. A reader should check those images independently.

From `source/occurrences` use Python 3.12 with pyproj, Node and Playwright. Source and spatial rechecks also use PyMuPDF, pyogrio, Shapely 2.1+, NumPy and SciPy.

```sh
python faces.py
python faces.py --sources --spatial
node check_faces.cjs
node check_faces.cjs --browser
```

[Source replay](source/occurrences/faces.py) checks field identities, geometry, caption IDs, analytical table positions and arithmetic. [Interface checks](source/occurrences/check_faces.cjs) cover map filters, mobile views and links. The optional second distance check uses unit vectors, a three-dimensional spatial tree and chord lengths independently of the grid search.

### A comparison with Bukuka

What worked at Billig was a specific field number, a uniquely matching table entry, mapped rows and a sentence naming the working. At Bukuka, [Ontoev, Fig. 2, column 11](https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4) ties bismuthinite 3/56 to pit 18. [Redina et al., p. 94](https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page=5) describes quartz sample Buk-4 without the matching working number. The [museum and archive investigation](Vugg-Bukuka-trace.csv) remains open. A 2019 field label, sampling traverse or numbered working plan tying that specimen to a site would change the decision.
