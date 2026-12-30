# The water in two generations of salt

[Open the comparison](https://syntaxswine.github.io/mineral-globe/#registers/pripyat/growth/T5-3) · [Find Mine 2](https://syntaxswine.github.io/mineral-globe/#mine/DDP-54) · [Test the printed means](https://syntaxswine.github.io/mineral-globe/#registers/pripyat/check/T2-3) · [Check Malta](https://syntaxswine.github.io/mineral-globe/#registers/pripyat/malta/68)

## The same mineral twice

At Starobin, borehole 136, the earlier and later crystals are both halite. A comparison of mineral names would find no difference. In [Table 5 and the discussion that follows](https://repository.geologyscience.ru/server/api/core/bitstreams/d24f0c3d-50ce-484e-8109-ca1de5a6411d/content#page=11), Petrychenko and Peryt distinguish sedimentary growth and later growth during burial within small halite plates. Each row compares populations within one plate. The later mean calcium concentration exceeds the earlier mean in all four.

| Area · borehole | Depth, m | Earlier Ca, g/L (n) | Later Ca, g/L (n) | Later / earlier |
| --- | ---: | ---: | ---: | ---: |
| Solonytsya · 9 | 422.7 | 46.8 (4) | 71.1 (4) | 1.52 |
| Kholmy · 238 | 2,420 | 37.0 (6) | 77.7 (3) | 2.10 |
| Starobin · 136 | 450 | 7.6 (8) | 18.1 (3) | 2.38 |
| Kapatkevichy · 236 | 1,112 | 23.5 (5) | 144.5 (3) | 6.15 |

These are [published group means and derived ratios](Vugg-Pripyat-stages.csv). The article reports single-analysis errors for Ca of 37–43%. Neither individual results nor their dispersion are available here for a paired statistical test. Four comparisons cannot define a basin-wide trend or identify a unique fluid. At Starobin the same earlier mean appears in [Table 4](https://syntaxswine.github.io/mineral-globe/#registers/pripyat/ions/T4-4) for 450–456 m with **ten** determinations. Keep the narrower Table 5 comparison with eight. A useful next measurement would be a replicate traverse across a photographed growth contact, tracking Ca and Mg on either side and testing for later leakage.

[Six growth records](Vugg-Pripyat-growth.csv) keep the scale of each inference visible. The [USGS assessment, PDF p. 33](https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb.pdf#page=33) discusses shrinkage from conversion of carnallite to sylvite as a possible cause of disturbed cycles. [PDF p. 38](https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb.pdf#page=38) describes the reverse direction near subsidence troughs in the upper part of the lower sylvinite layer of horizon III, with upward Mg-bearing brines proposed. The [washout mechanism](https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb.pdf#page=37) has a different setting. None orders an individual Mine 2 inclusion. A daughter crystal inside trapped brine records a change inside the inclusion. Those examples supplement the [54 assemblage comparisons](Vugg-Overprint.md) and leave their verdicts intact.

## What did the authors measure?

[Petrychenko and Peryt (2004)](https://doi.org/10.1086/422667), Tables 1–4, supply [56 sample groups](Vugg-Pripyat-hosts.csv) and [168 element fields](Vugg-Pripyat-ions.csv). Join on `key`. For example, T2-3 means third body row in Table 2. PDF pages count from one, with the y value taken from the top of the extracted words in points from the top of the page. Values are g/L. Br in Table 1 is ppm in solid halite. Table 3's printed figure reference and the prose disagree (5 versus 4). Retain plot numbers without moving rows between figures.

- 160 fields are reported analytical means. Their 773 element determinations have different counts by element. They cannot be assembled into 773 individual inclusion analyses. Two fields are unreported.
- [Table 2](https://repository.geologyscience.ru/server/api/core/bitstreams/d24f0c3d-50ce-484e-8109-ca1de5a6411d/content#page=6) identifies bed III at Mine 2. The six K values reconstruct conditions before sylvite precipitation (PDF p. 9). Mg and Ca are measured. The authors describe ultramicrochemical analysis on PDF pp. 6–7 and single-analysis errors of 15–23% for K and Mg.
- [Seven homogenization intervals](Vugg-Pripyat-thermal.csv) and [six mass-spectrometry gas records](Vugg-Pripyat-gases.csv) retain Tables 6 and 7 at their own scales. Each of the two gas populations sums to 100% by volume. No gas population is assigned to a shaft, plotted temperature or recipe.

### Three means to check

For the 102 fields with extrema and a count n, reserve one observation at each extreme. Allow each printed number half a unit in its last decimal place. The smallest possible mean is `((n−1) × low_min + high_min) / n`. Reverse the weights and take upper bounds for the maximum. Test whether the interval for the printed mean intersects this envelope. This tests internal consistency under equal weighting. A pass leaves the chemical accuracy open.

| Key | Ion | Range, g/L | n | Printed mean | Possible mean, g/L |
| --- | --- | --- | ---: | ---: | ---: |
| T1-1 | Ca | 35.5–60.0 | 3 | 53.7 | 43.61667–51.88333 |
| T1-27 | Ca | 96.0–104.0 | 4 | 97.8 | 97.95000–102.05000 |
| T2-3 | Mg | 28.7–32.8 | 3 | 29.1 | 30.01667–31.48333 |

The three published values stay visible and flagged. We need the worksheets or an explanation of the averaging convention to resolve them. The globe makes no substitution or Vugg setting change.

## Which mine does the paper identify?

The [USGS archive](https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb_gis.zip) contains 66 potash records and 41 halite records. All [107 original points](Vugg-Pripyat-points.csv) agree with the separate coordinate attributes within 0.000000001° combined absolute error. In `DDPripyat.gdb`, select the six records with `TYPE_REC=mine` in DDP_Deposits. Starobin 1–4 have ID_NO 53–56. Krasnoslobodsky and Berezovsky have 993 and 991. Production is dated **2012**. The grouped Starobin record (52) and the earlier marker NEU-78 stay separate from the shaft test. In DDP_Halite, only Hal_Dep_ID 2, [Artemivs’k](https://syntaxswine.github.io/mineral-globe/#mine/DDP-H2), has the relevant historical production comment, about 2 Mt/year in 2000–01. It is an area reference. None of these records establishes today's operating status.

[Figure 3–3](https://pubs.usgs.gov/sir/2010/5090/bb/sir20105090bb.pdf#page=34) draws on Rayevskiy and Fiveg (1973) and later work. Read the six labels west to east before comparing distances. In PDF points, pair the coincident shaft boxes, interpolate between opposing [graticule ticks](Vugg-Pripyat-ticks.csv), then measure inverse WGS84 distances to all 66 potash points. Each label's nearest record is the expected one. Five of the [six offsets](Vugg-Pripyat-shafts.csv) fit within one printed symbol width of roughly 846 m. Mine 2 differs by 601.1 m. The 131 filled and 29 hollow [drill symbols](Vugg-Pripyat-drills.csv) are contextual and have no shaft or sample IDs.

[Berezovsky](https://syntaxswine.github.io/mineral-globe/#registers/pripyat/shafts/991) differs by **3,508.7 m**. In the January 2026 Belarus extract, the [mapped mineshaft](https://www.openstreetmap.org/node/7343757101) lies 109.9 m from the database point and 3,493.2 m from the printed position. Only the database point lies within the [named works](https://www.openstreetmap.org/way/148063247). [Two control geometries](Vugg-Pripyat-control.csv) preserve this check. The sources may share earlier mapping. Keep the database position and show the disagreement. Neither surface reference locates the underground sampling face.

Four mine points fall inside [Maus v2 outlines](Vugg-Maus-points.csv) MV-21251, 21254, 21255 and 21256. DDP-55 also falls in [TW-64066](Vugg-footprint-points.csv). Two previously unmatched Maus polygons now contain a point. An interior hit cannot assign ownership, production or outline identity. The [2024 Belarus yearbook](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-belarus.pdf#page=6) still has three unresolved IDs. BLR0015 covers a group. Check Petrikov’s district and a mine plan before using the older resource point (47) for BLR0020. BLR0006 does not distinguish individual peat workings.

## Which quarry is 32?

[Bianco (2021), §3.1](https://www.mdpi.com/2075-163X/11/7/740) connects Quarry 32 to Piccolo Fewda. The printed 447091 E, 3584992 N falls outside Malta under the assumed WGS84 UTM 33N. [ERA's SM32 permit](https://era.org.mt/wp-content/uploads/2025/02/EP-0341-24-SM32-PermitRedacted.pdf) gives Ta’ l-Isqof on Valletta Road. Register rows 74 and 75 associate **SM42** with Piccolo Feudo. Check a dated parcel or a quarry-number concordance before adopting either lead. QRY-55 remains the separate Tal-Warda reference.

The [ERA register](https://era.org.mt/topic/quarries/) supplies [133 entries](Vugg-Pripyat-Malta.csv) with 86 distinct codes including aliases. Several concern waste or repeat applications. Even an application label can repeat, as EP 0047/09 does for HM03 and HM12. The [52 inert-waste entries](Vugg-Pripyat-inert.csv) from the [second ERA list](https://era.org.mt/topic/permitted-quarries/) produce [49 exact application matches and two leading-zero matches](Vugg-Pripyat-applications.csv) with agreeing codes. HM05 shows 0010/20 on the list and 0010/25 in the attachment reference. Keep both years. SM51's 2029 publication date also needs checking.

Of 49 linked permits, 41 cover pages were readable and agreed on application number after normalizing leading zeroes. Eight covers remain unchecked. [HM01](https://era.org.mt/wp-content/uploads/2021/03/OpenFileInBrowser-2-1.pdf), [HM04](https://era.org.mt/wp-content/uploads/2023/07/24.-EP-1377_21-HM04-Website-Permit-1.pdf) and [HM30](https://era.org.mt/wp-content/uploads/2023/07/19.-EP-1379_21-HM30-Website-Permit-1.pdf) say hardstone on the cover and softstone in the register. The live pages and covers were reviewed via the web reader. Archive requests returned HTTP 403. The normalized inputs are human transcriptions, including abbreviated activity tags. Their hashes check the transcription files only. Use the application numbers to reopen the sources if the live row order changes.

Comparing the [Malta yearbook](https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-malta.pdf#page=5) with the register gives five potential Naxxar codes for MLT0003 and no exact Żebbuġ locality for MLT0004 on Gozo. [Both remain unplaced](Vugg-Pripyat-yearbook.csv). No licensed quarry geometry enters the public data.

## European community outlines

Compare the [eleven extracts dated 1 January 2026](https://syntaxswine.github.io/mineral-globe/#registers/pripyat/coverage) with the [country inventory](Vugg-country-coverage.csv). These are geometries tagged `landuse=quarry`. One operation can span many outlines, one outline can contain multiple workings and a name may describe a former use. A resource or product tag alone cannot establish recovery. The separate [community layer](Vugg-OSM-quarries.geojson) and [Berezovsky control](Vugg-Pripyat-control.csv) are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Files, timestamps, publisher MD5s and computed SHA-256 values](Vugg-Pripyat-coverage.csv) link to Geofabrik.

Compared with [eb998cc](https://github.com/Syntaxswine/mineral-globe/commit/eb998cc), 4,854 additional deliveries give 4,790 additional distinct IDs. Fifty new objects are held. Six former holds in the Lithuanian download now have a second delivery and a matching interior test. W50898337 is displayed in Belarus. R16831446, W838365692, W1057933813, W1181348284 and W1215360872 are displayed in Latvia. The result is **4,746 additional visible outlines**, 756 named and 883 with a product or resource tag. The whole layer now has 14,250 visible objects and [245 holds](Vugg-OSM-review.csv). The inventory count changes only through the seven USGS references above.

| Map unit | Delivered | Displayed | Named | Product or resource | Held by source | Inventory rows | Unplaced USGS IDs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Albania](https://syntaxswine.github.io/mineral-globe/#quarries/AL) | 277 | 276 | 52 | 3 | 0 | 47 | 11 |
| [Bosnia and Herzegovina](https://syntaxswine.github.io/mineral-globe/#quarries/BA) | 522 | 506 | 61 | 21 | 0 | 48 | 7 |
| [Bulgaria](https://syntaxswine.github.io/mineral-globe/#quarries/BG) | 632 | 627 | 99 | 52 | 5 | 57 | 21 |
| [Belarus](https://syntaxswine.github.io/mineral-globe/#quarries/BY) | 985 | 963 | 132 | 220 | 17 | 9 | 3 |
| [Estonia](https://syntaxswine.github.io/mineral-globe/#quarries/EE) | 350 | 349 | 191 | 192 | 1 | 617 | 11 |
| [Croatia](https://syntaxswine.github.io/mineral-globe/#quarries/HR) | 528 | 500 | 66 | 34 | 20 | 678 | 18 |
| [Latvia](https://syntaxswine.github.io/mineral-globe/#quarries/LV) | 610 | 603 | 77 | 230 | 0 | 603 | 19 |
| [Montenegro](https://syntaxswine.github.io/mineral-globe/#quarries/ME) | 89 | 84 | 5 | 4 | 2 | 5 | 2 |
| [North Macedonia](https://syntaxswine.github.io/mineral-globe/#quarries/MK) | 136 | 132 | 17 | 15 | 1 | 16 | 19 |
| [Serbia](https://syntaxswine.github.io/mineral-globe/#quarries/RS) | 418 | 406 | 46 | 108 | 2 | 69 | 23 |
| [Kosovo](https://syntaxswine.github.io/mineral-globe/#quarries/XK) | 307 | 300 | 10 | 4 | 2 | 3 | 19 |

Displayed and held columns use the selected map unit and source extract respectively. A duplicate can span two extracts. The [selection tests](source/occurrences/check_community.py) compare geometry and tags across files, and require one displayed or held decision per current ID. XK remains a supplementary reporting unit.

## Replay

From `source/occurrences`, run `python check_pripyat.py` to check the public tables, application matches, growth contrasts, rounding limits, control distances and embedded study input. Run `python check_workings.py` for the published globe, country counts, footprints, OSM decisions and checksums. The browser checks in `public-check.cjs` exercise the map links, comparison tabs and phone layout.

To repeat the original document checks, use the [download list](Vugg-Pripyat-sources.csv). Put mb-quarry.pdf in the working directory and the remaining files in `malta85/`. Place the eleven PBF files in the working directory under the listed local names. Save each publisher checksum in `malta85/<local name>.md5`. Run `python check_pripyat.py --sources`. This uses [pripyat.py](source/occurrences/pripyat.py) and [check_pripyat.py](source/occurrences/check_pripyat.py) to read both geodatabase layers, extract the figure and table rows, compare [archive members](Vugg-Pripyat-members.csv) and [PDF pages](Vugg-Pripyat-pages.csv), recalculate distances and repeat the new region checks. The ERA inputs still require manual source review. Live metadata and file catalogues can change. A new snapshot needs its own comparison before refreshing any fingerprint.

Tested with pyproj 3.8.0, pyogrio 0.13.0, Shapely 2.2.0, pypdfium2 5.14.0 and pdfplumber 0.11.9. PDF text fingerprints use whitespace-normalized text and image fingerprints cover the grayscale pixels at scale 1. OGR issued polygon warnings while scanning the Belarus extract. The selected shaft and works geometries pass validity checks. This makes no claim about the validity of every other feature in the source file.
