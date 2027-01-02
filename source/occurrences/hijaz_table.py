"""Field transcription from Johnson & Trent, USGS OFR 72-195, Table 1 and Fig 1.
Suffixes on identifiers are editorial and refer to adjacent unnumbered rows.
Assays in the Au, Ag, and final element columns retain censoring and their grouping.
Coordinates are degrees and minutes, not decimals. Vertical locators are top edges
in page previews of widths listed below. Blank analytical fields have no result.
"""
widths = [1070,1070,1070,1080,1080,1080,1070,1070,1070,1070,1100,1100,1100]
table = """1|1|170|Jibba|2742 3541|Shaw 1936a|Pits|Shallow quartz workings with ruins and grinding stones. Second coordinate printed as an alternative.|2|Returns omitted|||Two positions
2|1|246|Khum al Khumsuk|2728 3602|SAMS undated|Pits|Multiple small workings on faults crossing three aplite dikes.|132|trace to 0.09|||Question marks
3|1|309|Abu Daba|2701 3602|Larken 1936a|Unspecified|No description in this row.|9|max 0.02
4|1|368|Al Khadra (Mojayreemah)|2657 3604|Larken 1936b, Csisko 1936a|Pits|Quartz pockets and stringers in igneous rocks. Ruins.|26|trace to 0.25
5|1|461|Al Buwaydah (Boweda)|2654 3602|Larken 1936c, Csisko 1936b|Pits|Worked granite shear up to 7 m wide and NW quartz veins 0.3–1 m thick.|191|1 at 7.08, 1 at 0.70, 1 at 0.25, rest below 0.10
6|1|569|Hawawit (Howaweet)|2654 3606|Larken 1936d, Csisko 1936c, survey|Pits|One pit deeper than 8 m at vein intersection. North-striking quartz, grinding stones and buildings.|70|trace to 0.42, mean below 0.1
6a|2|172|Silaila||Larken 1936e|Pits|Two pits on 15 cm quartz veins, each pit 3 m deep.|4|0.23, 0.11, 0.08, nil|||3 km north of 6
6b|2|251|Al Marra||Larken 1936f|Pits|Opening on east side of 20 by 6 m vein, 1.5 m deep.|6|1 at 0.19, rest below 0.10|||2 km south of 6
7|2|326|Nabagah|2649 3604|Larken 1937, Csisko 1937|Pits|Worked NW quartz vein in diorite.|700|4 at 0.7 or more, 26 at 0.15–0.7, rest below 0.15|||Question marks
8|2|419|An Naal|2654 3651|Bullock 1936a, Bogue 1953|Pits|N55E quartz veins around 0.3 m thick.|8|nil to 0.28
9|2|502|Abd al Qazaz|2645 3639|Bogue 1953|Pits|Narrow quartz veins.
10|2|561|Umm Harb|2636 3638|Parks 1937, Bogue 1953, survey|Pits|Workings along margins of a 2–8 m quartz vein with few sulfides.|31|1 at 0.35, rest below 0.05
11|3|181|Antar|2637 3615|Shaw 1936b, Csisko 1936d|Unworked|1.4 km long quartz vein. Explicitly described as unworked by the ancients.|200|traces
12|3|260|An Naam|2634 3627|Van de Poll 1936|Trench|Three parallel veins with trenches. Vein lengths 100–130 m.|8|3 at 0.3–0.4, 5 trace
13|3|321|Shizam (Shism at Tasa)|2627 3729|Fakhry 1941b, survey|Pits|Stopes to 10 m deep on NW fractures. Slag and village ruins.|6|trace|trace|0.2–1.5
14|3|398|Al Qubbah|2624 3633|Bogue 1953, Shanti 1963, Okumi et al. 1965, Park 1937, survey|Pits|Diorite-hosted quartz veins. Park estimates 7,000 tons of tailings at 0.3 oz/ton.|Many|mean below 0.2
15|3|521|Abu Glawat (Abul Gallawat, Ash Sha'iba?)|2621 3631|Shanti 1963, Okumi et al. 1965|Traces|Settlement and grinding stones, little quartz. No pit located in the row.||tailings 0.25, grab 0.05
16|4|176|Shaeeb al Bint (Al Bini)|2624 3648|Shanti 1963, Okumi et al. 1965, SAMS|Pits|Worked quartz veinlets in granite. Grinding stones.|2|below 0.1
17|4|270|Umm ar Rihi (Ar Rihi)|2622 3648|SAMS 1936, Shanti 1963, Okumi et al. 1965|Pits|N10E vein in conglomerate, 1.5 m thick and 15 m long. Grinding stones.|2|panning 0.25–0.5, two samples low
17a|4|363|Tufayya (At tafaya)|2622 3648|SAMS 1936, Okumi et al. 1965|Pits|30 m worked along a NE quartz vein in conglomerate.|9
18|4|440|Um Howaweetat ash Shinja|2619 3633|Shanti 1963, Okumi et al. 1965, SAMS|Pits|Shears cut by quartz in metavolcanics. SAMS estimate of 14,000 tons of tailings.|6|mean 0.1
18a|4|536|Twayel Kibra|2619 3632|Shanti 1963|Pits|Worked north-trending shears with quartz veinlets.|50|trace
19|5|182|Al Mitqabel|2618 3633|Shanti 1963, Okumi et al. 1965|Vein|NE quartz vein with alteration, about 120 m long and up to 4 m thick. No excavation specified.|5|0.1
19a|5|262|Umm Twairat|2618 3633|Shanti 1963, Okumi et al. 1965|Pits|Workings on E quartz vein, 100 m long and 1–3 m thick.|1|trace
19b|5|339|Abu Huraimlat|2618 3633|Shanti 1963|Vein|Secondary copper minerals in quartz, pronounced wall alteration. No opening described.|14|below 0.1
19c|5|401|Haramira|2618 3632|Okumi et al. 1965|Pits|One pit on quartz, north-trending zone in porphyrite.||mean 0.1
20|5|463|Um Huwayweetat Efshaigh|2617 3632|Shanti 1963|Pits|Small workings surround a ruined village.|7|trace
21|5|525|Um Hasheem|2616 3633|SAMS, Shanti 1963, Okumi et al. 1965|Pits|Worked veins to 300 m long by 2 m thick.||mean 0.05
22|6|177|Um al Qurayat (Al Gurayat)|2616 3635|Bullock 1936b, Park 1937, Shanti 1963, Okumi et al. 1965, Bogue 1953, survey|Pits|NW fault with quartz, pyrite and chalcopyrite. Seven drill holes below workings.|89|mean 0.1, 70,000 tons in place at 0.18, 50,000 tons stope fill and waste at 0.25
23|6|317|Al Kuhul|2617 3643||Unspecified|No description or assays in this row.
24|6|365|Abu Nafeela (Ra's Abu Nafeela)|2615 3634|SAMS 1936, Shanti 1963, Okumi et al. 1965|Pits|Two veins worked over 650 m. Bedded wall rocks with alteration.|216|mean 0.1, 22,000 tons at 0.18
25|6|457|Ash Shuwatna|2614 3633|SAMS 1936, Shanti 1963, Okumi et al. 1965|Pits|Workings 300 m long, up to 15 m deep on NW quartz veins in metasediments.|250|mean 0.1
26|6|550|Nasra (Al Qurray)|2614 3641|Shanti 1963, Okumi et al. 1965, survey|Pits|Pit in dioritic rock and greenstone. Quartz vein 150 m long with 20 m fault offset.|19|below 0.01
27|7|169|Khor ash Shamali (Khor al Gibli)|2613 3636|SAMS, Shanti 1963, Okumi et al. 1965|Pits|Pit on a vein 100 m long and 2–6 m thick. Compare the name of 30.|29|trace to 0.13
28|7|259|Abu Nethiara|2613 3638|Okumi et al. 1965|Pits|Worked NW quartz in sandstone, one vein 1.3 m thick.|9|mean 0.09, 3,500 tons waste at 0.13
29|7|323|An Nahdein I & II|2611 3636|SAMS, Shanti 1963, Okumi et al. 1965|Pits|NE and NW quartz veins in sandstone, two localities combined.|26|0.05–0.4, mean 0.14, 4,000 tons waste Nahdein II 0.15, 500 tons ore 0.24
30|7|430|Khor al Gibli|2611 3639|Shanti 1963, Okumi et al. 1965|Pits|Infilled workings on a NW vein 200 m long in schistose sandstone. Compare 27 and 31.||max 0.1
31|7|504|Khor al Arja (Al Khaur)|2611 3639|Park 1937, Bogue 1953, Shanti 1963, Okumi et al. 1965|Traces|Large dumps suggest substantial workings. SAMS drilling, NW veins in sandstone.|59|0.33, 17,000 tons waste at 0.35, 12,000 tons in place 0.09
32|8|182|Al Guib|2609 3636|Okumi et al. 1965|Pits|Worked veinlets and a 300 m vein in biotite granite.|3|1 vein sample 0.62
33|8|243|Abu Seirat (Dharamah)|2609 3643|Shanti 1963, Okumi et al. 1965|Trench|Prospect pits on a 50 m quartz vein and adjacent veinlets.
34|8|322|Ab al Maru|2608 3641|SAMS, Bogue 1953, Shanti 1963, Okumi et al. 1965, survey|Pits|NE quartz in granite worked. Nearby north-striking vein described as unworked.|20|max 0.1
35|8|447|Ash Shuhaiba|2608 3640|SAMS, Shanti 1963, Okumi et al. 1965|Pits|East and north quartz veins to 300 m long, one stope 5 m deep.|45|mean 0.1, max 0.9
35a|8|538|Al Wajh district||Okumi et al. 1965|District|Two summaries with potentially overlapping site samples. No unique location.|344 / 800|veins 0.002, old workings mean 0.058|veins 0.082, old workings 0.115||District totals
36|8|584|Umm Faqur (Umm Fogoor)|2612 3759|Fakhry 1941b|Traces|Three veins near ruins and grinding stones over 1.6 by 0.8 km.|3|2 trace, 1 at 0.34|||Question marks
36a|9|169|Al Maeen||Fakhry 1941b|Traces|Two veins, 140 and 210 m, near grinding stones and ruins.|2|0.43, 0.29|||3.5 km southwest of 36
37|9|245|Kabreetiyah|2613 3815|Fakhry 1941b|Pits|Three veins, stopes up to 4 m deep and grinding stones.|4|trace to 0.03|||Question marks
37a|9|307|Kabreetiyah al Hamra||Fakhry 1941b|Pits|Continuation of 37. Small workings with ruins and grinding stones.|1|0.33|||14 km N30W of 37
38|9|383|Zumurrud (Zumurod)|2610 3819|Fakhry 1941b|Pits|Two worked veins 150 and 130 m long, grinding stones and ruins.|2|1.06, 0.30
38a|9|445|Zumurudat||Fakhry 1941b|Pits|Filled pits with little quartz.|1|trace|||Near Zumurud well
39|9|507|Unnamed aerial observation|2605 3821|survey|Aerial|Workings and ruins seen from the air. The authors explicitly consider 37 or 38.
40|9|584|Suwaykah|2551 3710|Bogue 1953|Traces|Ruins and an altered 1.3 km long fault zone in schist with quartz, pyrite and secondary copper minerals.
41|10|175|Mehayfir|2544 3714|Shaw, SAMS 1936c|Traces|Quartz and sparse sulfides along sheared dikes. Ruins with grinding stones.|5|trace to 0.02
42|10|251|Hamim (Hammam)|2531 3719|Bullock 1936c, Bogue 1953, Schaffner 1958b, Shanti 1963, survey|Pits|Stopes 60 m long by 30 m deep on a NW fault. High assay on brecciated vein edge.|12|1 at 3.77, 11 max 0.09|max 0.16
42a|10|374|Al Buhayr (Buhir)|2531 3719|Bogue 1953, Schaffner 1958b|Pits|E quartz vein worked along 40 m.|2|trace
42b|10|451|Al Bonar|2531 3712|Schaffner 1958a|Vein|Scattered small quartz veins. No working identified.|2|trace|0.15
43|10|512|Abu al Maru|2524 3719|Schaffner 1958a|Pits|Two workings 1 km apart with different vein orientations, one position.|4|trace to 0.08|0.08–0.14
44|11|170|Um ar Rihi (Al Uwaymid?)|2509 3724|Schaffner 1958a|Pits|Worked north-striking quartz in schist on both sides of Wadi Samnah. Grinding stones and ruins.|1|trace|0.14
45|11|232|Khol Khol|2508 3725|SAMS, Bogue 1953|Pits|NW vein pits and a 20 m working in gneissic granite. Text places this 6 km south of 44.|3||||Question marks
46|11|341|Unnamed working|2516 3809|survey|Pits|Cut 20 m long by 6 m deep on E quartz vein. Copper minerals and ruins.
47|11|421|Tura'ah|2516 3827|Fakhry 1941a|Pits|Ruins and workings. Latitude minute glyph crowded on scan.|||||Question marks
48|11|483|Al Agangal|2455 3806|Bhutta 1960b, survey|Pits|Caved workings on a 0.6 m wide NE quartz vein in Halaban Andesite. Ruins.|2|0.01, trace|0.77, 0.63
49|11|563|Murayjib|2452 3824|Twitchell 1937, Shanti 1963, survey|Pits|Seven quartz veins near an anticline crest. Stopes 15 m long by 8 m deep.|90|10 above 0.25
50|12|173|Haradah (Murayjib)|2451 3824|Shanti 1963, survey|Vein|Quartz at slate and andesite contact near fold nose. Compare 49.
51|12|250|Khor al Bilwi (Bilwi)|2450 3825|Twitchell 1937, Shanti 1963, survey|Pits|Workings up to 6 m deep near veins on a NNE fault. Three drill holes.|21|2 above 0.05
52|12|330|Hashayim (Umm Hashayem)|2447 3824|Twitchell 1937, Shanti 1963|Pits|Shallow openings along cross fractures at an anticline crest.|20|1 at 0.38, 19 trace to 0.15
53|12|410|Umm Hufra|2443 3825|Twitchell 1937, Shanti 1963, survey|Pits|Worked quartz vein at the granite contact with Hadiyah Slate.|33|trace to 0.66, mean 0.1
54|12|504|Marwa|2423 3827|Twitchell 1933|Pits|Worked quartz stockwork in schistose andesite.
54a|12|568|Ad Darr (placer)|2423 3827|Twitchell 1933|Trench|Wadi Fara'ah, ten drill holes to 13 m depth. No extraction stated.
55|13|202|Lulwa|2417 3823|Twitchell 1933|Pits|Pits on quartz pockets in granitic rock.|1
56|13|267|Guntha|2415 3820|SAMS|Vein|Two north-striking veins in dioritic rock, low dip.||below 0.1|||Question marks
57|13|330|Ghunthar|2422 3811|Twitchell 1933|Traces|26 ruined buildings and many grinding stones associated with quartz in dioritic rock.|5
58|13|393|Rerga|2417 3751|SAMS|Pits|Workings on a chalcedony vein with galena in loose conglomerate. Last assay column changes to lead.|5|trace|trace|low"""
# Crossed hammers, with thin basemap and merged/crowded symbols distinguished.
# x/y down from top left in a 1210 wide rendering, in table number order.
symbols = """232.0 152.7
299.0 179.7
301.0 298.6
308.5 315.8
302.0 327.0 base
317.6 327.6 base
306.6 349.3
487.0 329.0
441.2 365.2
437.6 408.5 base
349.3 400.0
399.4 415.2
634.3 441.7
414.5 457.3 base
409.0 470.0 base
474.5 459.0
469.6 468.4
417.6 480.6
417.4 483.6
414.2 488.1
418.1 492.4
424.1 492.0 crowded
446.3 485.7 base
422.0 497.3
418.0 501.4
452.2 499.2
428.0 505.7
436.7 504.1
428.6 513.3
441.0 513.8 shared
441.0 513.8 shared
428.6 522.1
456.4 523.4 base
449.7 527.2
445.8 530.4
749.2 505.7
807.5 503.1
821.4 517.0
830.6 536.6
558.0 599.3 base
575.2 628.8
592.1 685.8 base
594.0 713.5
614.5 779.3
618.2 781.5
787.0 746.8
857.1 746.2
777.0 840.4
848.6 852.7 base
848.6 857.9 base
850.0 861.8
847.5 874.8
850.8 889.1 base
859.3 978.2
844.2 1005.5
834.2 1013.4
797.2 980.3
719.1 1002.1"""
# 35.5 to 38.5 E by 28 to 24 N, half degrees. Same paper coordinate system.
grid = """181.3 45.3 294.7 46.0 407.7 46.7 521.0 46.7 633.7 46.3 747.7 45.7 860.0 44.7
180.3 174.0 294.0 174.3 407.3 175.0 521.0 175.0 634.0 175.0 748.3 174.3 861.3 173.7
179.0 302.7 293.3 303.0 406.7 303.3 521.3 303.7 634.7 303.3 749.3 302.7 862.7 301.7
177.7 431.0 292.3 432.0 407.0 432.3 521.3 432.3 635.3 432.3 750.3 431.7 864.0 430.7
176.3 560.0 291.3 560.7 406.3 561.0 521.3 561.0 635.7 561.0 751.3 560.3 865.7 559.3
175.0 688.7 290.7 689.0 406.0 689.0 521.7 689.3 636.7 689.3 752.7 688.7 867.7 687.7
174.0 818.0 290.0 819.0 405.7 819.3 522.0 820.7 637.3 820.7 753.7 820.0 869.3 819.0
172.7 947.3 289.3 948.3 405.7 948.7 522.3 948.7 638.3 948.0 755.0 947.3 871.0 946.3
172.3 1076.0 289.0 1076.7 405.3 1077.0 522.3 1077.0 638.7 1076.3 755.7 1076.0 872.0 1074.7"""
