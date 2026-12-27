# Which mine did the laboratory mean?

[Hövbulag](https://syntaxswine.github.io/mineral-globe/#registers/paro/samples/S31) · [Gidaphug Top](https://syntaxswine.github.io/mineral-globe/#registers/paro/portal/B32) · [Xianglin row 101](https://syntaxswine.github.io/mineral-globe/#registers/paro/inclusions/X101) · [Akai E14](https://syntaxswine.github.io/mineral-globe/#registers/paro/urals/E14)

The globe adds 71 Bhutanese and 19 Mongolian **source references**. The same mine can have a facility point, a survey centre, a project marker and several sample locations. Keep each source’s position, time and purpose visible.

| Country | Public records after this survey | Yearbook facilities placed | What remains open |
|---|---:|---:|---|
| Bhutan | 241 | 10 of 17 | Seven facility identities, two suspect portal pairs and the extent of individual leases |
| Mongolia | 1,137 | 13 of 19 | [Licence work](Vugg-Anas.md) adds 753 project references and four placements. [Archive checks](Vugg-Eruu.md) add 178 and place two more IDs. Six remain open |

Use the [country register](Vugg-country-coverage.csv) and the [facility queue](Vugg-Yearbook-gaps.csv) together. Neither counts all workings in a country.

## Mongolia · three places for a sample

[Follow-up](Vugg-Anas.md) links the 2015 feasibility reference to Bulagt and identifies two mining licences at Anas. All three published points for the Hövbulag sample fall outside the named area.

**Lab 220962** is a channel sample identified as Hövbulag in Delger, Govi-Altay. Find [WoCQI](https://pubs.usgs.gov/of/2010/1196/data/WoCQI_v1_1.xls) sheet WoCQI-version 1, row 1001. The two field IDs, lab job ERP-00389, mine name and laboratory number establish which analyses to compare. For example, CE1001 and L1AsPpm in analytical feature 28 both give 5.06 ppm As in raw coal.

| Evidence | Latitude, longitude | District screen |
|---|---|---|
| Workbook row 1001, existing marker WQC-1001 | 46.283333…, 92.2 | U’yench |
| Later analytical attributes, blue sample 31 | 46.137722, 97.214368 | Delger |
| Figure 3 symbol over Khuv bulag, deposit 97 | about 46.17032, 97.19903 | Delger |

The workbook and symbol differ by roughly **386 km**. Delger has support from both the lab description and the Mongolian report listings below. The workbook position now carries a warning. No record establishes where along a bench the collector stood. A field sheet, original coordinate log or georeferenced sampling plan for Hov-I-1-11/02 could decide this. The deposit lacks an activity label, so the symbol creates no additional mine marker.

### Recovering the map without rewriting it

[Trippi and Belkin, USGS OFR 2015–1144](https://pubs.usgs.gov/of/2015/1144/) supply [Table 1](https://pubs.usgs.gov/of/2015/1144/ofr20151144.pdf#page=12), [Figure 3](https://pubs.usgs.gov/of/2015/1144/ofr20151144.pdf#page=9) and three GIS layers. The source maps date to 2002 and 2009. Read the projection and registration limitations on printed page 5. No claim of present operation or metre-level accuracy follows from the decimal places.

- The [deposit register](Vugg-Paro-deposits.csv) pairs 175 printed positions with features by MapIDNum. Both skip 174. Every DBF longitude equals its row’s latitude. Every point geometry agrees with the printed longitude and latitude to within 0.000001° on each axis. This is internal agreement between two representations of one map. We use the printed pair. The map displays the 17 active and two inactive historical labels. The other 156 have no activity label. Table 1 supplies “Active” for Baganuur 23 and Shivee-Ovoo 31 where the DBF says “Location *”.
- The [37 samples](Vugg-Paro-samples.csv) use a separate MapNumber sequence in the analytical layer. Compare fields, geometries and workbook numbers independently. All 19 symbol groups coincide numerically with deposit features. **Blue 31 ≠ deposit 31**. Blue 5 and 6 name Shivee Ovoo but plot on Alagtogoo 30. Blue 13 and 14 name Sharyngol, have Eldev in the second field ID and plot on Zuun dalan. Keep them separate from northern samples 15 and 16.
- Twenty-four sample rows have a compatible name at the symbol, eight fall on a different name, four lack a secure name link and one has the district conflict above. The compatibility screen includes transliterations. Inspect the two IDs and both labels before inferring identity.
- [Assay audit](Vugg-Paro-assays.csv) compares 37 lab numbers × 12 fields, including sulfur forms, ash and trace elements. All 439 numeric comparisons and five literal upper limits agree. The common source is the USGS coal project. Repetition checks transcription, not analytical accuracy. Printed pages 5–6 identify collection in 2002, ASTM methods and the split between the commercial and USGS labs. No transfer to water chemistry.
- Analytical metadata specify Beijing 1954. Deposit and coal area layers declare WGS84. For the screen only, compare as-written numbers on the WGS84 ellipsoid with no assumed datum transformation. Treat district and basin intersections as approximate. Districts use the [2021 simplified Mongolia boundaries](https://www.geoboundaries.org/api/current/gbOpen/MNG/ADM2/) from the National Statistical Office of Mongolia and OCHA ROAP via geoBoundaries, MNG-ADM2-93677404, [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/). The [source register](Vugg-Paro-sources.csv) pins the snapshot. Derived names and codes are point-in-polygon comparisons. No endorsement implied.

### Three archive editions

The [2015 register](Vugg-Paro-archive.csv) covers all 111 entries in the supplied list, 19 with reviewed subject notes. The [companion index](Vugg-Paro-index.csv) covers 84 entries in the earlier HTML table and 129 exploration reports in the later PDF. These 324 leads are **catalogue entries**. Search terms, district strings, dates, licence tokens and repeated numbers are retrieval aids. They can include prefixes dropped in extraction, historical numbers and numbers referring to separate parts of a deposit. The lists cover different report classes and periods.

| Question | Documents to request | Limit |
|---|---|---|
| Which Hövbulag? | [2012 row 66, fund 6618](https://mrpam.gov.mn/news/geologi-medeelliin-tuvd-2012-ond-shineer-orson-tailanguudyn-jagsaalt) describes 2010–11 lignite exploration. [2020 row 117, report 9426](https://ngs.gov.mn/wp-content/uploads/2023/04/%D0%A5%D0%B0%D0%B9%D0%B3%D1%83%D1%83%D0%BB-2020.pdf#page=9) describes 2019–20 follow-up. Both give 15266Х. [2015 row 19, fund 7588](https://mrpam.gov.mn/public/news/700/Tailan%202015.pdf#page=2) gives 17121А for open pit feasibility. [Environmental review, PDF 20](https://khural.mn/storage/files/50/san7.pdf#page=20) independently locates the project name in Delger. | This favours the eastern district. An exploration licence and a mining licence can have different extents. The listings postdate the sample. |
| Which Sharyn Gol? | [2012 funds 6562 and 6585](https://mrpam.gov.mn/news/geologi-medeelliin-tuvd-2012-ond-shineer-orson-tailanguudyn-jagsaalt) mention Darkhan-Uul and a 2000–10 extraction record. The 2010 exploration entry and [2015 fund 7613](https://mrpam.gov.mn/public/news/700/Tailan%202015.pdf#page=4) share 1498А. | Supports the northern district. Does not assign southern field IDs. |
| Can we recover the older Anas work? | [Funds 7673 and 7674](https://mrpam.gov.mn/public/news/700/Tailan%202015.pdf#page=9) refer to 1981–84 publicly funded exploration, a later Shar Khad allocation for 14532А and a separate 2011 extraction report. [Report 9223, PDF 3](https://ngs.gov.mn/wp-content/uploads/2023/04/%D0%A5%D0%B0%D0%B9%D0%B3%D1%83%D1%83%D0%BB-2020.pdf#page=3) names the continuation of body 3 and body 4 in the Shar Khad area under 12829Х. [EIA 9931, fields 4, 8 and 9](https://www.eic.mn/envimpact/more.php?reportid=9931) describes a combined open and underground project in Tumentsogt, approved 5 August 2026. | Request the original drilling plans and section sheets. Neither Soviet authorship nor continuity of parcels is established. An assessment does not prove operation. |

## Bhutan · separate addresses within a mining area

[Portal](Vugg-Paro-portal.csv) · [Survey comparisons](Vugg-Paro-comparisons.csv) · [Facility decisions](Vugg-Paro-facilities.csv) · [Field visits](Vugg-Paro-visits.csv)

The [DGM public map](https://dgm.gov.bt/MineralPortal/Information.do) calls getMineCoordinateDetails.do with an empty POST for “All Existing Mines”. We preserve only the displayed name, locality, latitude and longitude, plus derived checks. B numbers are one-based response ordinals for this snapshot. Reordering a live response can change them. Compare the display hash over that four-field JSON array first.

The first applicable screen holds 85 absent names, 95 missing pairs, 11 zero pairs, three values outside angular limits, one repeated coordinate, two points outside national district polygons and two possible transpositions. This leaves 71 references. B26, B37 and B62 fall inside Bhutan’s NSDI districts despite a generalized world outline assigning India. They remain flagged in [point review](Vugg-point-review.csv). A blank commodity means the name did not establish it.

We checked 73 named in-district rows and 50 USGS project listings against the 95 [survey centres](Vugg-Druk-centres.csv). Distances use WGS84 geodesics. Thirty-three rows have the same normalized name as the nearest centre. In four cases the nearest centre differs from the name or manual comparison point. The remaining categories distinguish the Gidaphug case, two district conflicts and simple proximity. None of these screens merges markers.

- **B38 and B39.** Khanuekhola at Deorali plots in Samtse, 57.83 km from BTM-8. Kharbari Dara at Tading plots in Dagana, just 185 m from that Khanuekhola centre. Review [lease B197-16](https://www.bhutanaudit.gov.bt/wp-content/uploads/2020/08/Performance_Audit_Report_on_Mining_and_Quarry_2014.pdf#page=197) and the Yearbook’s Samtse listing. Keep both off the globe until a map or survey establishes the actual locations.
- **Gidaphug Top.** [Nortak’s 24.17-acre lease and RSA’s 67.21-acre lease](https://www.bhutanaudit.gov.bt/wp-content/uploads/2020/08/Performance_Audit_Report_on_Mining_and_Quarry_2014.pdf#page=195) concern separate mines. B32 and BTd43 are 37.92 m apart. BTM-25 is 189.75 m from B32 and 209.95 m from BTd43. The similar names, lease and company support one Top operation, with no surveyed lease outline here. The [USGS project](Vugg-Qin-projects.csv) cites MAS and JICA, so these are partly dependent. B22 is the RSA lead. B23 is a stone quarry.
- **Evidence time.** JICA’s [25 October 2019 itinerary](https://openjicareport.jica.go.jp/pdf/12357372.pdf#page=40) covers two mines. [The visit](https://openjicareport.jica.go.jp/pdf/12357372.pdf#page=42) describes preparation at Top at about 3,300 m, using “limestone” under a marble heading. Figure 5-4 shows stripping. The [Japanese account](https://openjicareport.jica.go.jp/pdf/12357331.pdf#page=42) adds about an hour of uphill travel. The [regional overview](https://openjicareport.jica.go.jp/pdf/12357372.pdf#page=147) describes exploitation. Preserve the tension without dating first production.
- **Yearbook.** The [earlier review](Vugg-Druk-facilities.csv) retains three survey-based placements. Maure, Pakchina, Tintalai, Kangrezi, Marung Ri, Penden and Homdhar gain portal references using mine name or spelling variant, district, material where available, operator and historical lease evidence. Homdar is the portal spelling and lacks a confirmed surveyed centre. The audit distinguishes Lampathey from Tintale and a Haurikhola limestone mine from its stone namesake. Titi is closer to the Penden portal point than the Penden survey centre. Keep the Penden reference tied to its name, PCAL and Pugli.

## Two kinds of fluid record

[Su et al. 2026](https://doi.org/10.3390/min16090933), Minerals 16, 933, and [Kuandykov et al. 2026](https://doi.org/10.3390/geosciences16110473), Geosciences 16, 473, both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The registers adapt, translate and compare measurements. They do not change Vugg, assign a paired broth, or add sample points without defensible locations.

**Xianglin, eastern Himalaya.** In the [supplement](https://mdpi-res.com/d_attachment/minerals/minerals-16-00933/article_deploy/minerals-16-00933-s001.zip), Sheet1 has 320 rows. Exclude 13 headers and attach 51 second transition lines to the merged rows above. [256 data rows](Vugg-Paro-inclusions.csv) give 166 L, 39 V, 47 C and four S records. Preserve every reported transition including vapor-rich descriptions paired with homogenization to liquid. Seven excess repeated row signatures remain because no unique inclusion or specimen key is supplied. These are 256 spreadsheet observations, not a proven count of distinct cavities.

Columns I, K and L give final ice melting, homogenization temperature and wt% NaCl equivalent. The method on PDF 9–10 uses a LINKAM THMS600. For the 161 aqueous rows with an ice field, apply Bodnar (1993), explicitly printed in [Appendix A, PDF 22](https://mdpi-res.com/d_attachment/geosciences/geosciences-16-00473/article_deploy/geosciences-16-00473.pdf#page=22).

```
d = abs(Tm_ice_C)
wt_pct_NaCl_equivalent = 1.78*d - 0.0442*d**2 + 0.000557*d**3
```

146 agree within 0.005 percentage point. The other 15 become compatible if both fields can vary by half a hundredth. This is a sensitivity test. The instrument rounding history is unknown. Another 44 aqueous rows lack ice values. C-type values require a separate CO₂ method. S-type carbonate-bearing inclusions have no reported salinity. NaCl equivalence does not measure individual ions.

[Table 1 comparison](Vugg-Paro-populations.csv) reproduces the ten group counts. Use the precision of each printed endpoint and mean with inclusive half-unit tolerance. Three groups merit review.

| Group | Printed | Workbook |
|---|---|---|
| Early C | 369 °C maximum | 382 °C in K101, 4.51 wt% in L101. Header 74. Row 102 continues the transition. |
| Early V | 368 °C mean | 368.62857 °C over 35 rows |
| Proximal L | 315 °C and 6.29 wt% | 312.10417 °C and 6.12646 wt% over 48 rows |

Proximal V falls on the rounding boundary at 4.295. PDF 13 describes C inclusions in fluorite too. Table 1, PDF 15 and the workbook support seven distal C entries in quartz. Do not move them into fluorite. Figure 8 gives [six panel and species readings](Vugg-Paro-raman.csv) including CO₂, N₂, H₂S, CH₄ and a CaCO₃ daughter. The middle plot labels 1087.93 cm⁻¹ while PDF 17 gives 1084–1087. Nine samples and twelve spots cannot be linked one-to-one to the thermal table.

[Figure 5](Vugg-Paro-growth.csv) records which of five stages each of 19 mineral bars intersects. A break separates two drawn occurrences. Width is not a calibrated abundance. [Eleven observations](Vugg-Paro-relations.csv) distinguish local crosscuts, associations and interpretation across both papers. Some sulfide veinlets cut cassiterite and others intergrow. No order is assigned to every grain.

**Sakmara zone, southern Urals, Kazakhstan.** [Five sample summaries](Vugg-Paro-urals.csv) preserve seven temperature groups and 49 measurements, using Tables 1 and 2 and Appendix A. All ten range endpoints reproduce within 0.05 percentage point. For E14 and S10 the counts cover the entire sample. Never split a count between thermal bands, infer which temperature belongs to which salinity or assign an age from the host unit. The paper offers underlying measurements on request.

## Rechecking the work

In [source/occurrences](source/occurrences), [paro.py](source/occurrences/paro.py) and [paro_studies.py](source/occurrences/paro_studies.py) produce the registers. [check_paro.py](source/occurrences/check_paro.py) checks them in the release harness. [paro_index.py](source/occurrences/paro_index.py) checks the companion CSV separately. Use the existing repository environment including GDAL, pyogrio, Shapely, pyproj, lxml, xlrd, openpyxl and pypdfium2. The full source replay requires the original snapshots.

- [Fingerprints](Vugg-Paro-sources.csv) give input paths, URLs and SHA-256. Save retrieved files in paro60 with URL and UTC timestamp sidecars named by appending .url and .time. Use the pinned boundary snapshot. Verify hashes first. Live pages and portal order can change.
- New PDF page hashes cover whitespace-collapsed PDFium text. The archive also hashes the extracted entries. For the [companion list](Vugg-Paro-index.csv), the 2012 row hash covers compact UTF-8 JSON of normalized cells. The 2020 hash covers the entry through the last archive date. Use prior.html and ngs.pdf as named there. Save [EIA 9931](https://www.eic.mn/envimpact/more.php?reportid=9931) as anas.html. Snapshot SHA-256 was `1fd8027db10ac3d41b450fc3395e75e30ca2efc00cdb95bb8b4d126e696cfb69`. Only the date, project and district are checked.
- Run `python paro_index.py`, `python yearbook_gaps.py` and `python check_workings.py --sources` to compare the local evidence. A public checkout can reassemble the interface with `node build.cjs --rebuild`. Original portal responses, report PDFs and laboratory workbooks remain with their publishers.
