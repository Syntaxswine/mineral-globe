# Czech deposits, Svatoslav and a Chagos letter

[Inspect Důl Odra](https://syntaxswine.github.io/mineral-globe/#registers/czech/3071221) · [Read Table 6](https://syntaxswine.github.io/mineral-globe/#registers/trebic) · [Read the 1972 evidence](https://syntaxswine.github.io/mineral-globe/#registers/diego)

[The native-grid follow-up](Vugg-Bytiz.md) corrects the boundary comparison, reviews all 54 leads, adds 20 historical area references and follows samples from shaft 19. Counts below use the corrected grid except in the dated lead list.

## A point inside four deposit IDs

[Survey observation 30274](https://syntaxswine.github.io/mineral-globe/#mine/CZO-30274) falls inside B 3071221, 3071222, 3071226 and 3071227. Přívoz and Koblov recur, with different material lists. A dot on the surface cannot identify a seam or establish which entry describes a particular underground working. All four IDs remain available. Follow a drawing number to the survey service, then look up the GF signature in the archive. Look for a shaft plan with a mine name, level and date before assigning an identity.

The layers answer different questions.

* **Which deposits have a history of extraction?** The [ČGS deposit register](https://micka.geology.cz/record/basic/65a1c0a2-1d00-4954-8822-10c90a010852) supplies B deposits. The [2,245 drawing decisions](Vugg-Czech-deposits.csv) compare [Surovinový informační systém layer 10](https://mapy.geology.cz/arcgis/rest/services/Suroviny/Surovinovy_informacni_system/MapServer/10) with the B subset of [aplikace_suris layer 6](https://mapy.geology.cz/arcgis/rest/services/Suroviny/aplikace_suris/MapServer/6). The services share a data provider. This checks transcription and joins, with no independent corroboration of mining. Match CISLO_GF, preserving leading zeroes. All nine other business fields agree. Service object IDs differ. The rows group into 1,523 CIS_LOZ IDs. Exclude 414 marked *dosud netěženo* and 97 with *z vrtu*. The remaining 1,012 IDs cover 1,551 drawings. The source classifies 612 as former, 399 as current and one as occasional.
* **Where is the deposit?** Use the symmetric difference of valid ring interiors for each drawing, union the drawings for each ID in the native grid, project to WGS84 and place a representative point inside the largest component by angular area in WGS84. Test it again after rounding. Keep the marker separate from any entrance, excavation or administrative office. English commodity groups support searches. Raw Czech material and mineral fields describe deposit contents. They do not establish recovery of every constituent or present-day production.
* **What did the survey record there?** [ČGS Důlní díla](https://micka.geology.cz/record/basic/631b133f-8510-4050-9391-1f1c0a010852) gives [30,966 observations](Vugg-Czech-observations.csv) from [layer 0](https://mapy.geology.cz/arcgis/rest/services/Dulni_Dila/dulni_dila/MapServer/0). Use ID_DD for the link. All classification codes survive, including 756 classified as non-workings. The 9,890 boreholes and 1,596 abandoned exploration entries describe different dimensions and can overlap. Keep 54 missing geometries, one missing coordinate pair or component and 34 disagreements off the map. The check compares service x,y to −Y_SOUR,−X_SOUR within 0.01 m per coordinate in EPSG:5514. Transform accepted positions to WGS84 with always_xy. Test strict containment of the original EPSG:5514 point in the native deposit polygons. Of 30,877 points, 27,844 fall outside the selected deposits, 2,432 inside one, 436 inside two and 165 inside four. Only 200 selected deposits contain any. The separate **Czechia · separate DD register** search does not increase mine or coverage counts. Names and positions are historical evidence, unsuitable for navigation or access.
* **Where is the legal mining area?** ČÚZK RÚIAN [layer 22](https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/22) identifies [969 mining districts](Vugg-Czech-districts.csv) with links to Czech mining authority files. [Compare areas](Vugg-Czech-intersections.csv) in EPSG:5514. With a 1 m² reporting floor, 1,036 intersections join 722 deposits to 781 districts. A marker falls outside every district for 99 of those 722 deposits. Another 290 deposits have no reported intersection. Each percentage uses one whole geometry as denominator. Small slivers can be drawing artifacts. A district can have multiple dates, resources and operators. A polygon intersection never establishes an operating relationship. Check the 188 districts without a match against non-exclusive deposits, concessions and annual production before adding sites.
* **Which side of the border?** The Natural Earth comparison places eight Czech deposit references in Poland and six in Germany. All 1,012 points fall inside the [ČÚZK RÚIAN state boundary](https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/19). Preserve the general map results alongside the finer boundary check and the distance to that border. [Control files](Vugg-Czech-controls.csv) record exact requests and hashes. The separate [satellite comparison](Vugg-footprint-points.csv) adds 23 CZB position links and fills 11 formerly empty polygons.

Source credit goes to Česká geologická služba (ČGS), [open data](https://cgs.gov.cz/mapy-a-data/poskytovani-dat) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and ČÚZK RÚIAN, including the mining districts maintained by the mining authority. Adaptations include field selection, English search categories, grouping, coordinate conversion and generalized outlines. The ČGS ZIP endpoints did not respond during collection. Use the named services and the frozen page register to repeat these queries. Object IDs and results can change between snapshots. The DD register is separate from the B deposit filter. Neither covers all Czech quarries.

## Svatoslav

[Buriánek, Dolníček & Novák (2016)](https://doi.org/10.3190/jgeosci.220) report inclusions in quartz and tourmaline. See the [eight groups](Vugg-Trebic-inclusions.csv) and [measurements, model and growth evidence](Vugg-Trebic-evidence.csv).

1. Compare Table 1 on p. 312, §4.4 and Fig. 10 on p. 324, Table 6 on p. 325 and the Fig. 11 labels on p. 326. GB42/P and GB42/N are consistent with the figure captions. Keep the text variants GB42E and GB42N. The last block is GB41/G in Table 6 and Fig. 11. Table 1 assigns GB41/G to granite, GB41/N to a nodule. Section 4.4 calls the sample GB41B. Preserve the disputed assignment. No pit or mine link follows from these labels.
2. Read empty cells down within each block. The secondary quartz row under GB42/P combines liquid and liquid–vapor inclusions. The last row lies under GB41/G quartz and carries a question mark for origin. **317(d)** is decrepitation, so its homogenization field stays empty. **15,2** is the printed clathrate melting temperature in °C. The text gives 398 °C as an upper limit for P and PS inclusions while the table reaches 397 °C. Retain the table values.
3. The Linkam THMSG 600 stage measures transitions. A 532 nm Raman measurement identifies methane near 2917 cm⁻¹ in vapor bubbles. Concentrations come from the authors’ ICE calculation. The nodule interpretation of possible divalent chlorides comes from melting behavior. No direct Mg or Fe assay follows. A modeled range cannot fill a simulator recipe or authenticate a particular inclusion. Separate these grouped measurements from individual analyses in the global network.
4. Fig. 3b documents replacement of K-feldspar by quartz and tourmaline. Fig. 3d shows a vein cutting earlier tourmaline. Keep the longer succession in §5.1 as an author interpretation. A particular sample or time interval cannot be assigned to every step.

## Diego Garcia

The [17 February 1972 BRITREP scan](https://drive.google.com/file/d/1qW2GX8JK0UGNo-vppzbDwPb5Uj-Fql_y/view) was checked visually against the [index and transcript](https://sites.google.com/site/thechagosarchipelagofacts/diego-garcia/erosion). Paragraph 1 establishes blasting and removal of reef material for road building northwest of the airstrip. Paragraphs 2–3 describe erosion and contrast another stretch of coast. Paragraph 6 requests further evidence. The letter supplies a latest date for the observation and no surveyed pit outline or demonstrated cause of erosion.

The [historical construction narrative](https://navy-radio.org/commsta/diego-garcia.htm) describes multiple material sources. [Hamylton and East (2012)](https://doi.org/10.3390/rs4113444) compare lagoon bathymetry. Keep borrow pits on land, reef cuts and lagoon dredging separate pending plans or dated photographs. [One atoll reference](Vugg-Diego-Garcia.csv) uses [GeoNames 1282575](https://www.geonames.org/1282575/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It can plot in water. IO follows the coverage list. No access, current operation or sovereignty inference is intended.

## Reproduce

[Source queries and fingerprints](Vugg-regional-sources.csv) use the quarries37 prefix. Array offsets in the CSV files count features from one within each saved response. [The importer](source/occurrences/czech.py) compares every service page against complete ID queries and reads the typeset Table 6 cells from the frozen PDF. [The checker](source/occurrences/check_czech.py) reconciles the published tables, embedded data and selections. Run check_workings.py --sources with the local source cache to repeat extraction, geometry and membership tests.

## Districts to investigate

**Historical baseline at [4d371d4](https://github.com/Syntaxswine/mineral-globe/commit/4d371d4).** The following list preserves the original round-trip comparison so every decision can be tracked. For current results see [the district review](Vugg-Bytiz.md) and [corrected table](Vugg-Czech-districts.csv).

Among the 195 districts without a qualifying deposit overlap, 64 overlap borehole deposits only, 49 overlap unmined deposits only and 28 overlap both exclusion classes. The other 54 have no reported overlap with any B drawing after applying the same 1 m² floor to each unioned B deposit. The first leads for sand and gravel include Poděbrady - Kluk, Ostrožská Nová Ves and Černovice II. Check the district file and historical production before interpreting these as additional operations. The term “unmined” applies to a deposit record, with no inference about all ground in the district.

Run `python czech.py` from the occurrences folder with the frozen cache and the district table to regenerate these lines. Each link uses the mining authority address in RÚIAN. The last column gives the excluded B ID, reason and intersection area in square metres. Individual areas may overlap and must not be summed as a land total.

| District | Registered name | Material | B overlap | Excluded deposits and m² |
| --- | --- | --- | --- | --- |
| [1-0029](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=1-0029) | Zadní Chodov | radioaktivní suroviny | No B overlap | — |
| [1-0032](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=1-0032) | Brod | radioaktivní suroviny | No B overlap | — |
| [1-0033](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=1-0033) | Bytíz | radioaktivní suroviny | No B overlap | — |
| [1-0034](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=1-0034) | Lešetice | radioaktivní suroviny | No B overlap | — |
| [1-0062](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=1-0062) | Licoměřice | radioaktivní suroviny | No B overlap | — |
| [4-0052](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0052) | Poštorná II | zemní plyn | No B overlap | — |
| [4-0056](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0056) | Vracov I | ropa a zemní plyn | No B overlap | — |
| [4-0057](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0057) | Vracov II | ropa a zemní plyn | No B overlap | — |
| [4-0058](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0058) | Vracov III | ropa a zemní plyn | No B overlap | — |
| [4-0059](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0059) | Vlkoš | ropa a zemní plyn | No B overlap | — |
| [4-0060](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0060) | Vlkoš I | ropa a zemní plyn | No B overlap | — |
| [4-0085](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0085) | Poštorná III | hořlavý zemní plyn | No B overlap | — |
| [4-0086](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0086) | Břeclav | hořlavý zemní plyn | No B overlap | — |
| [4-0110](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0110) | Žarošice I | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0118](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0118) | Charvátská Nová Ves | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0119](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0119) | Poštorná IV | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0127](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0127) | Dambořice III | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0129](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0129) | Velké Hostěrádky | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0130](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0130) | Uhřice u Kyjova I | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0137](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0137) | Charvátská Nová Ves I | ropa a hořlavý zemní plyn | No B overlap | — |
| [4-0155](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0155) | Valtice VII | hořlavý zemní plyn | No B overlap | — |
| [4-0163](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0163) | Janovice I | hořlavý zemní plyn | No B overlap | — |
| [4-0168](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0168) | Břeclav VI | hořlavý zemní plyn | No B overlap | — |
| [6-0083](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0083) | Trněný Újezd | vápenec | No B overlap | — |
| [7-0024](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0024) | Opatovice u Vyškova | droba | No B overlap | — |
| [7-0199](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0199) | Poděbrady - Kluk | štěrkopísek | No B overlap | — |
| [7-0264](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0264) | Dolánky | čedič | No B overlap | — |
| [7-0297](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0297) | Ostrožská Nová Ves | štěrkopísek | No B overlap | — |
| [7-0343](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0343) | Držovice | cihlářská surovina | No B overlap | — |
| [7-0463](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0463) | Vážany | cihlářská surovina | No B overlap | — |
| [7-0549](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0549) | Ochoz u Brna | vápenec | No B overlap | — |
| [7-0575](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0575) | Koterov | stavební kámen | No B overlap | — |
| [7-0608](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0608) | Černovice I | maltové písky | No B overlap | — |
| [7-0610](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0610) | Olšany | kulmská droba | No B overlap | — |
| [7-0646](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0646) | Chodová Planá | cihlářská surovina | No B overlap | — |
| [7-0698](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0698) | Malé Hoštice | cihlářská surovina | No B overlap | — |
| [7-0744](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0744) | Krhová | cihlářská surovina | No B overlap | — |
| [7-0763](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0763) | Šatov | cihlářská surovina | No B overlap | — |
| [7-0765](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0765) | Horní Radouň | žula | No B overlap | — |
| [7-0777](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0777) | Černovice II | štěrkopísek | No B overlap | — |
| [7-0800](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0800) | Krty | stavební kámen | No B overlap | — |
| [7-0858](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0858) | Horusice I | štěrkopísky | No B overlap | — |
| [7-0907](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0907) | Černovice III | štěrkopísek | No B overlap | — |
| [7-0965](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0965) | Malenovice | cihlářská surovina | No B overlap | — |
| [7-0966](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0966) | Stéblová IV | štěrkopísek | No B overlap | — |
| [7-0976](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0976) | Černovice IV | štěrkopísek | No B overlap | — |
| [7-0988](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0988) | Borek nad Labem I | štěrkopísek | No B overlap | — |
| [7-0992](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0992) | Železný Brod I | čedič pro drcené kamenivo | No B overlap | — |
| [7-1016](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1016) | Nelahozeves | štěrkopísek | No B overlap | — |
| [7-1039](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1039) | Rvenice | štěrkopísek | No B overlap | — |
| [7-1046](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1046) | Heřmanice u Frýdlantu III | kámen čedič | No B overlap | — |
| [7-1057](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1057) | Stéblová VI | štěrkopísek | No B overlap | — |
| [7-1096](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1096) | Sojovice III | štěrkopísek | No B overlap | — |
| [7-1146](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1146) | Chlum u Blatné | granodiorit | No B overlap | — |
| [4-0026](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0026) | Bruzovice | zemní plyn | Borehole only | 3083272 (borehole, 9,452,505.5) |
| [4-0027](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0027) | Perná u Valašského Meziříčí | zemní plyn | Borehole only | 3224400 (borehole, 162.8) |
| [4-0031](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0031) | Dolní Dunajovice | podz. skládka zemního plynu | Borehole only | 3214572 (borehole, 6,120,481.5) |
| [4-0034](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0034) | Kostelany | ropa a zemní plyn | Borehole only | 3158171 (borehole, 291,683.7), 3158172 (borehole, 291,683.7) |
| [4-0035](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0035) | Ždánice | ropa a zemní plyn | Borehole only | 3170671 (borehole, 2,118,544.4), 3170672 (borehole, 2,118,544.4), 3268200 (borehole, 2,202,682.7) |
| [4-0038](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0038) | Tichá | zemní plyn | Borehole only | 3216900 (borehole, 470,075.6) |
| [4-0040](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0040) | Dambořice | ropa a zemní plyn | Borehole only | 3230801 (borehole, 410,769.0) |
| [4-0051](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0051) | Moravská Nová Ves I | ropa a zemní plyn | Borehole only | 3246100 (borehole, 3,944.0) |
| [4-0054](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0054) | Dambořice I | ropa a zemní plyn | Borehole only | 3230801 (borehole, 19,990.0) |
| [4-0055](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0055) | Valtice I | zemní plyn | Borehole only | 3170772 (borehole, 900.0) |
| [4-0061](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0061) | Dambořice II | ropa a zemní plyn | Borehole only | 3230801 (borehole, 12,927.5) |
| [4-0062](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0062) | Krásná pod Lysou horou | ropa a zemní plyn | Borehole only | 3236800 (borehole, 4,769.7), 3236801 (borehole, 4,769.7) |
| [4-0067](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0067) | Vlkoš II | ropa a zemní plyn | Borehole only | 3244300 (borehole, 2,393.2) |
| [4-0068](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0068) | Krásná pod Lysou horou I | ropa a zemní plyn | Borehole only | 3236800 (borehole, 9,857.0), 3236801 (borehole, 9,857.0) |
| [4-0069](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0069) | Komorní Lhotka | zemní plyn | Borehole only | 3236700 (borehole, 1,665.1) |
| [4-0070](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0070) | Lanžhot | ropa a zemní plyn | Borehole only | 3155071 (borehole, 648,837.9), 3155072 (borehole, 648,837.9) |
| [4-0072](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0072) | Komorní Lhotka I | hořlavý zemní plyn | Borehole only | 3252600 (borehole, 3,070.4) |
| [4-0080](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0080) | Kloboučky | ropa a zemní plyn | Borehole only | 3268200 (borehole, 2,046.0) |
| [4-0081](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0081) | Mouřínov | ropa a zemní plyn | Borehole only | 3268200 (borehole, 2,539.0) |
| [4-0082](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0082) | Mouřínov I | ropa a zemní plyn | Borehole only | 3268200 (borehole, 2,161.5) |
| [4-0087](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0087) | Morávka | hořlavý zemní plyn | Borehole only | 3258600 (borehole, 2,739.8) |
| [4-0088](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0088) | Uhřice u Kyjova | ropa a hořlavý zemní plyn | Borehole only | 3218600 (borehole, 900.0), 3261100 (borehole, 301.9) |
| [4-0089](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0089) | Žarošice | ropa a hořlavý zemní plyn | Borehole only | 3261500 (borehole, 23,623.7) |
| [4-0091](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0091) | Nevojice | ropa a zemní plyn | Borehole only | 3170671 (borehole, 6,700,844.7), 3170672 (borehole, 6,700,844.7), 3268200 (borehole, 332,871.2) |
| [4-0092](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0092) | Ždánice I | ropa a hořlavý zemní plyn | Borehole only | 3170671 (borehole, 1,447,180.9), 3170672 (borehole, 1,447,180.9), 3268200 (borehole, 1,511,595.0) |
| [4-0093](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0093) | Janovice | hořlavý zemní plyn | Borehole only | 3224300 (borehole, 4,967.5) |
| [4-0094](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0094) | Kloboučky I | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 11,430.4) |
| [4-0095](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0095) | Kloboučky II | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 99,897.4) |
| [4-0096](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0096) | Kloboučky III | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 402,448.9) |
| [4-0097](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0097) | Kloboučky IV | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 979.5) |
| [4-0098](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0098) | Kloboučky V | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 15,574.3) |
| [4-0099](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0099) | Kloboučky VI | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 20,212.5) |
| [4-0100](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0100) | Kloboučky VII | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 44,499.0) |
| [4-0101](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0101) | Kloboučky VIII | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 61,769.5) |
| [4-0102](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0102) | Kloboučky IX | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 75,045.4) |
| [4-0103](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0103) | Lanžhot II | ropa a hořlavý zemní plyn | Borehole only | 3268500 (borehole, 9,714.5) |
| [4-0104](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0104) | Mouřínov II | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 18,320.4) |
| [4-0105](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0105) | Mouřínov III | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 5,176.6) |
| [4-0106](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0106) | Mouřínov IV | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 1,998.2) |
| [4-0107](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0107) | Mouřínov V | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 22,608.6) |
| [4-0109](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0109) | Ždánice II | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 7,465.3) |
| [4-0111](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0111) | Valtice III | hořlavý zemní plyn | Borehole only | 3261700 (borehole, 6,200.4) |
| [4-0114](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0114) | Koryčany | ropa a zemní plyn | Borehole only | 3154600 (borehole, 306,263.0) |
| [4-0116](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0116) | Heršpice | hořlavý zemní plyn | Borehole only | 3170671 (borehole, 40,771.4), 3170672 (borehole, 40,771.4), 3258800 (borehole, 48,650.0) |
| [4-0121](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0121) | Dubňany II | ropa a hořlavý zemní plyn | Borehole only | 3260900 (borehole, 947.2) |
| [4-0131](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0131) | Břeclav I | hořlavý zemní plyn | Borehole only | 3265700 (borehole, 8,642.7), 3266000 (borehole, 8,642.7) |
| [4-0136](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0136) | Tvrdonice I | ropa a zemní plyn | Borehole only | 3261000 (borehole, 1,930.0) |
| [4-0138](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0138) | Břeclav II | hořlavý zemní plyn | Borehole only | 3266000 (borehole, 19,383.8) |
| [4-0140](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0140) | Mouřínov VI | hořlavý zemní plyn | Borehole only | 3268200 (borehole, 2,788.0) |
| [4-0143](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0143) | Břeclav IV | hořlavý zemní plyn | Borehole only | 3268800 (borehole, 9,475.0) |
| [4-0144](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0144) | Charvátská Nová Ves II | ropa a hořlavý zemní plyn | Borehole only | 3267700 (borehole, 8,822.2) |
| [4-0148](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0148) | Bošovice | ropa a hořlavý zemní plyn | Borehole only | 3267800 (borehole, 7,261.0) |
| [4-0150](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0150) | Kloboučky X | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 2,262.0) |
| [4-0152](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0152) | Otnice | hořlavý zemní plyn | Borehole only | 3268100 (borehole, 9,139.0) |
| [4-0153](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0153) | Borkovany | ropa a hořlavý zemní plyn | Borehole only | 3268000 (borehole, 17,781.5) |
| [4-0156](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0156) | Těšany | ropa a hořlavý zemní plyn | Borehole only | 3267800 (borehole, 5,581.5), 3268100 (borehole, 5,581.5) |
| [4-0157](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0157) | Borkovany I | ropa a hořlavý zemní plyn | Borehole only | 3268000 (borehole, 40,089.6) |
| [4-0158](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0158) | Bošovice I | ropa a hořlavý zemní plyn | Borehole only | 3268000 (borehole, 13,132.4) |
| [4-0159](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0159) | Lhotka nad Bečvou | hořlavý zemní plyn | Borehole only | 3224400 (borehole, 148.8) |
| [4-0161](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0161) | Mikulov na Moravě | ropa a hořlavý zemní plyn | Borehole only | 3270100 (borehole, 12,893.9) |
| [4-0162](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0162) | Kloboučky XI | ropa a hořlavý zemní plyn | Borehole only | 3268200 (borehole, 1,910.1) |
| [4-0164](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0164) | Krásná pod Lysou Horou II | ropa a zemní plyn | Borehole only | 3236800 (borehole, 2,764.6), 3236801 (borehole, 2,764.6) |
| [4-0166](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0166) | Klobouky u Brna | ropa a hořlavý zemní plyn | Borehole only | 3268000 (borehole, 12,805.5) |
| [4-0173](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0173) | Valtice VIII | hořlavý zemní plyn | Borehole only | 3271100 (borehole, 8,226.1) |
| [2-0072](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=2-0072) | Trojanovice | černé uhlí | Both exclusions | 3224200 (borehole, 1,851,036.1), 3144200 (unmined, 29,374,436.7), 3144300 (unmined, 33,745,580.8), 3144301 (unmined, 63,141,458.4), 3171900 (unmined, 31,288.2) |
| [4-0006](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0006) | Podivín | ropa a zemní plyn | Both exclusions | 3083172 (borehole, 2,057,789.4), 3257100 (borehole, 106,088.4), 3271600 (borehole, 21,207.8), 3138801 (unmined, 1,818,117.2) |
| [4-0021](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0021) | Dolní Bojanovice VI | ropa a zemní plyn | Both exclusions | 3083072 (borehole, 738,411.8), 3259600 (borehole, 50,993.6), 3264500 (borehole, 59,591.8), 3138801 (unmined, 816,850.0) |
| [4-0024](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0024) | Žukov | karb. zemní plyn, č. uhlí | Both exclusions | 3083972 (borehole, 7,135,015.4), 3072400 (unmined, 10,719,400.0) |
| [4-0025](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0025) | Příbor | karb.zemní plyn, | Both exclusions | 3083672 (borehole, 13,049,575.7), 3072000 (unmined, 3,478,531.8), 3144000 (unmined, 9,571,043.8) |
| [4-0037](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0037) | Tvrdonice | ropa a zemní plyn | Both exclusions | 3082671 (borehole, 135,198.0), 3082672 (borehole, 135,198.0), 3214672 (borehole, 262,450.0), 3138801 (unmined, 262,450.0) |
| [4-0039](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0039) | Krmelín | zemní plyn | Both exclusions | 3224600 (borehole, 1,793.0), 3143900 (unmined, 44,184.8) |
| [4-0049](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0049) | Pstruží | hořlavý zemní plyn | Both exclusions | 3224200 (borehole, 5,806.5), 3258300 (unmined, 5,806.5) |
| [4-0050](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0050) | Pstruží I | hořlavý zemní plyn | Both exclusions | 3224200 (borehole, 3,589.2), 3258300 (unmined, 3,589.2) |
| [4-0073](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0073) | CHÚ Dolní Bojanovice | ropa a zemní plyn | Both exclusions | 3251700 (borehole, 9,974.5), 3265000 (borehole, 9,975.0), 3138801 (unmined, 9,975.0) |
| [4-0074](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0074) | Dolní Bojanovice I | ropa a hořlavý zemní plyn | Both exclusions | 3251700 (borehole, 6,776.5), 3265000 (borehole, 339.1), 3138801 (unmined, 6,776.5) |
| [4-0075](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0075) | Dolní Bojanovice II | ropa a zemní plyn | Both exclusions | 3251700 (borehole, 1,830.5), 3138801 (unmined, 1,830.5) |
| [4-0076](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0076) | Dolní Bojanovice III | ropa a zemní plyn | Both exclusions | 3251700 (borehole, 5,446.0), 3138801 (unmined, 5,446.0) |
| [4-0077](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0077) | Ladná | hořlavý zemní plyn | Both exclusions | 3257100 (borehole, 1,912.7), 3138801 (unmined, 3,712.5) |
| [4-0078](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0078) | Ladná I | hořlavý zemní plyn | Both exclusions | 3257100 (borehole, 2,320.0), 3138801 (unmined, 2,320.0) |
| [4-0112](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0112) | Prušánky | hořlavý zemní plyn | Both exclusions | 3262000 (borehole, 4,564.6), 3265200 (borehole, 4,564.6), 3138801 (unmined, 4,564.6) |
| [4-0123](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0123) | Prušánky II | hořlavý zemní plyn | Both exclusions | 3262000 (borehole, 4,047.7), 3265200 (borehole, 5,955.7), 3138801 (unmined, 5,955.7) |
| [4-0124](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0124) | Nový Poddvorov | ropa a hořlavý zemní plyn | Both exclusions | 3260300 (borehole, 22,290.3), 3138801 (unmined, 22,290.3) |
| [4-0125](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0125) | Starý Poddvorov | ropa a hořlavý zemní plyn | Both exclusions | 3260300 (borehole, 8,777.9), 3138801 (unmined, 8,777.9) |
| [4-0128](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0128) | Dolní Bojanovice V | ropa a zemní plyn | Both exclusions | 3264600 (borehole, 2,664,706.7), 3138801 (unmined, 2,680,164.7) |
| [4-0133](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0133) | Tvrdonice II | ropa a hořlavý zemní plyn | Both exclusions | 3214672 (borehole, 650.0), 3138801 (unmined, 650.0) |
| [4-0134](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0134) | Prušánky III | hořlavý zemní plyn | Both exclusions | 3265900 (borehole, 330.2), 3138801 (unmined, 2,196.0) |
| [4-0135](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0135) | Hodonín VII | ropa a hořlavý zemní plyn | Both exclusions | 3260200 (borehole, 12,648.7), 3138801 (unmined, 12,648.7) |
| [4-0139](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0139) | Břeclav III | hořlavý zemní plyn | Both exclusions | 3266400 (borehole, 4,420.2), 3138801 (unmined, 4,550.0) |
| [4-0141](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0141) | Josefov u Hodonína | hořlavý zemní plyn | Both exclusions | 3267000 (borehole, 3,602.0), 3138801 (unmined, 3,602.0) |
| [4-0142](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0142) | Moravský Žižkov | hořlavý zemní plyn | Both exclusions | 3266600 (borehole, 126.5), 3138801 (unmined, 7,215.0) |
| [4-0151](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0151) | Mutěnice I | ropa a hořlavý zemní plyn | Both exclusions | 3267900 (borehole, 7,792.5), 3138801 (unmined, 7,794.5) |
| [4-0177](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0177) | Ladná III | zemní plyn | Both exclusions | 3083172 (borehole, 28,926.6), 3271600 (borehole, 185,720.7), 3138801 (unmined, 79,832.8) |
| [4-0053](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0053) | Rožnov pod Radhoštěm | hořlavý zemní plyn | Unmined only | 3238600 (unmined, 1,200.1) |
| [4-0122](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0122) | Prušánky I | hořlavý zemní plyn | Unmined only | 3138801 (unmined, 48,249.1) |
| [4-0126](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0126) | Dolní Bojanovice IV | hořlavý zemní plyn | Unmined only | 3138801 (unmined, 1,536.9) |
| [4-0145](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0145) | Moravský Žižkov I | hořlavý zemní plyn | Unmined only | 3138801 (unmined, 5,679.0) |
| [4-0147](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0147) | Ladná II | ropa a hořlavý zemní plyn | Unmined only | 3138801 (unmined, 11,071.5) |
| [4-0149](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0149) | Břeclav V | hořlavý zemní plyn | Unmined only | 3138801 (unmined, 5,778.9) |
| [4-0154](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0154) | Horní Lomná | hořlavý zemní plyn | Unmined only | 3246800 (unmined, 2,354.5) |
| [4-0160](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0160) | Násedlovice | ropa a hořlavý zemní plyn | Unmined only | 3269300 (unmined, 6,333.7) |
| [4-0175](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=4-0175) | Poštorná V | hořlavý zemní plyn | Unmined only | 3271400 (unmined, 9,279.8) |
| [5-0076](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=5-0076) | Horní Slavkov | lithiová ruda | Unmined only | 3268600 (unmined, 247,099.4) |
| [5-0077](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=5-0077) | Trnávka | manganová ruda | Unmined only | 3104804 (unmined, 671,925.2), 3243700 (unmined, 300,992.4) |
| [6-0050](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0050) | Záluží u Třemošné | kameninový jíl | Unmined only | 3121100 (unmined, 51,930.3) |
| [6-0206](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0206) | Podbořany | kaolin | Unmined only | 3111203 (unmined, 795,478.5) |
| [6-0208](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0208) | Podbořany II | kaolin | Unmined only | 3111201 (unmined, 2,293.7), 3111202 (unmined, 327,576.2), 3238800 (unmined, 25,997.5) |
| [6-0294](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0294) | Vinařice u Suchomast | korekční sial. cem. suroviny | Unmined only | 3124600 (unmined, 877,946.0) |
| [6-0331](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0331) | Kobeřice I | sádrovec | Unmined only | 3177400 (unmined, 615,897.6) |
| [6-0350](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0350) | Sudice | sádrovec | Unmined only | 3177601 (unmined, 929,067.5) |
| [6-0352](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0352) | Vížina III | keramické jíly | Unmined only | 3202900 (unmined, 82,250.0) |
| [6-0354](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0354) | Boršov u Moravské Třebové | žárovzdorný jílovec | Unmined only | 3253900 (unmined, 22,397.8) |
| [6-0365](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0365) | Břežany II | žáruvzdorné jílovce | Unmined only | 3153902 (unmined, 618,861.3) |
| [6-0377](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0377) | Kaznějov II | kaolin | Unmined only | 3263102 (unmined, 835,473.5), 3263103 (unmined, 3,790.9), 3264200 (unmined, 4,624.1) |
| [6-0380](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0380) | Horní Olešnice | granátonosná surovina | Unmined only | 3263400 (unmined, 13,389.4) |
| [6-0381](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0381) | Nepomyšl I | bentonit | Unmined only | 3229000 (unmined, 182,019.5) |
| [6-0385](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=6-0385) | Soběkury | bentonit | Unmined only | 3123500 (unmined, 39,897.8) |
| [7-0807](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0807) | Jabkenice | štěrkopísek | Unmined only | 3013900 (unmined, 556,474.6) |
| [7-0843](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0843) | Třebouň | stavební kámen | Unmined only | 3020500 (unmined, 417,032.5) |
| [7-0861](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0861) | Libická Lhotka | kámen -rula | Unmined only | 3027900 (unmined, 82,726.4) |
| [7-0938](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0938) | Lochočice I | čedič | Unmined only | 3047500 (unmined, 559,473.1) |
| [7-0949](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-0949) | Ostrov | amfibolit | Unmined only | 3059100 (unmined, 94,721.3) |
| [7-1038](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1038) | Libouchec | čedič | Unmined only | 3094000 (unmined, 282,943.0) |
| [7-1059](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1059) | Kravaře | štěrkopísek | Unmined only | 3012500 (unmined, 742,134.6) |
| [7-1065](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1065) | Dětaň IV | kámen | Unmined only | 3193801 (unmined, 187,709.1), 3228801 (unmined, 847,861.0) |
| [7-1079](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1079) | Sedlčany I | cihlářská surovina | Unmined only | 3185100 (unmined, 216,634.9) |
| [7-1085](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1085) | Vladyčín | dek. kámen - granodiorit | Unmined only | 3204600 (unmined, 30,082.0) |
| [7-1099](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1099) | Petrovice II | hadec | Unmined only | 3183300 (unmined, 11,625.3) |
| [7-1116](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1116) | Kostomlaty pod Řípem | štěrkopísek | Unmined only | 3158300 (unmined, 95,714.5) |
| [7-1136](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1136) | Stará Lysá | štěrkopísek | Unmined only | 3003400 (unmined, 175,339.1) |
| [7-1139](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1139) | Bělá - Chuchelná | štěrkopísek | Unmined only | 3046200 (unmined, 85,356.0) |
| [7-1144](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1144) | Kostomlaty pod Řípem I | štěrkopísek | Unmined only | 3158300 (unmined, 359,395.1) |
| [7-1168](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1168) | Zbraslav IV | štěrkopísky | Unmined only | 3006700 (unmined, 229,071.2), 3006800 (unmined, 775,487.4) |
| [7-1175](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1175) | Písek u Chlumce n. Cidlinou II | štěrkopísek | Unmined only | 3145400 (unmined, 82,915.5) |
| [7-1178](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1178) | Zhořec u Bezdružic | živcová surovina, živce, živcové štěrkopísky | Unmined only | 3173100 (unmined, 12,071.4) |
| [7-1187](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1187) | Lukavec | štěrkopísek | Unmined only | 3163500 (unmined, 1,668.9), 3163501 (unmined, 651,365.9) |
| [7-1189](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1189) | Medlov I | živec | Unmined only | 3262500 (unmined, 258,603.4) |
| [7-1195](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1195) | Těškov II | stavební kámen | Unmined only | 3201301 (unmined, 57,116.2) |
| [7-1206](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1206) | Žerotín | štěrkopísek | Unmined only | 3216800 (unmined, 768,612.6) |
| [7-1207](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1207) | Dřínov | štěrkopísek | Unmined only | 3003101 (unmined, 99,453.9) |
| [7-1208](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1208) | Velký Osek II | štěrkopísky | Unmined only | 3046702 (unmined, 246,361.1) |
| [7-1210](https://gis.cbusbs.cz/sbspub/index.xhtml?dp=7-1210) | Mohelnice II | tech.využ.kryst.ner. a štěrkopísku (sur.typ: staurolit-SU,abraziva -AB(techn.granát),štěrkopísek-SP) | Unmined only | 3269700 (unmined, 122,987.3) |
