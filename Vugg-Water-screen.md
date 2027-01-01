# A river, a salt lake and two different kinds of water evidence

[Open Allakh-Yun](https://syntaxswine.github.io/mineral-globe/#mine/MV-44818) · [Open Qarhan](https://syntaxswine.github.io/mineral-globe/#mine/MV-44749) · [Open Bukuka](https://syntaxswine.github.io/mineral-globe/#mine/KUK-1) · [Browse the screen](https://syntaxswine.github.io/mineral-globe/#maus)

[South Africa](Vugg-Karoo.md) adds references in 68 formerly unmatched Maus polygons. Of these, 58 were eligible in this water comparison. The water observations themselves have not changed. [Bukuka](https://syntaxswine.github.io/mineral-globe/#registers/karoo/resources/Bukuka) has conflicting historical operating accounts and no recovered link to pit 18.

The three hardest questions here have different answers. We can place a historical gold parcel within a much larger mapped disturbance. We can measure the chemistry of fluids sealed in halite beyond the mapped ponds. We still cannot assign a Bukuka sample to pit 18. Each conclusion rests on a different spatial test.

## Allakh-Yun, Sakha · MV-44818

![Koro-Samyr and controls](Vugg-Koro.svg)

[A. G. Churakova, Tomsk Polytechnic University, 2020, p. 19](https://earchive.tpu.ru/jspui/bitstream/11683/60582/1/TPU925094.pdf#page=19) reports open working and dredging from 1965 at Koro-Samyr. The text distinguishes exploration downstream at Koro-Zvon in 1969–72. [Figure 5.11](https://earchive.tpu.ru/jspui/bitstream/11683/60582/1/TPU925094.pdf#page=86) identifies those two reaches, Bayagantay-Zvon and Most. The printed grid on this schematic lacks coordinates. Treat the sites as named historical evidence without new point markers.

**Which part is mapped?** The small table in [Figure 2.3 on p. 20](https://earchive.tpu.ru/jspui/bitstream/11683/60582/1/TPU925094.pdf#page=20) explicitly identifies land outside the prior licence. The [2018 bulletin](https://geoinform.ru/byulleten-52018-2-2/) identifies that licence as ЯКУ 00962 БЭ. Search for Коро-Самыр. The [Drazhnik directory](https://nedradv.ru/nedradv/ru/find_nduser?obj=10f7520b909df3eb96b3edc18d6aa154) lists the outside parcel separately from dredges 146–149. The lower edge of the parcel is visible at corners 4 and 5. Six of the eight nominal positions lie inside the satellite boundary.

| Geographic test | Printed area | Portion inside MV-44818 | Portion of MV-44818 covered |
| --- | ---: | ---: | ---: |
| Koro-Samyr, outside prior licence | 2.06 km² | 96.16% | 1.38% |
| [Mar, Yakutnedra Order 45](https://yakutsk.rosnedra.gov.ru/data/Fast/Files/202303/550125b18b867f9a8675106cb269a02f.pdf) | 1.41 km² | 12.27% | 0.12% |
| [Kaverzny, Yakutnedra Order 46](https://yakutsk.rosnedra.gov.ru/data/Fast/Files/202303/537a64b3b07f2bb29a586deddf074f26.pdf) | 0.32 km² | 0% | 0% |

The 2023 notices offer subsurface rights. Neither establishes mining on the dates of the satellite mosaic. The reconstructed areas are 2.05785, 1.41421 and 0.31915 km². These agreements check the scale of our readings. They cannot establish a datum. Preserve [all 31 printed corner positions](Vugg-Water-corners.csv), provisionally interpret them as WGS84, project all vertices into UTM zone 53N and intersect with the original unsimplified polygon. The reverse percentage uses its area in this grid. Repeat at nine combinations of 0 and ±250 m easting and northing, including the origin. Across [27 tests](Vugg-Water-tests.csv), Koro-Samyr ranges from 72.79 to 100%, Mar from 5.73 to 20.49%, and Kaverzny remains separate. These shifts are sensitivity checks with no assigned probabilities.

**Archive trail.** [Thesis p. 115, items 18–21](https://earchive.tpu.ru/jspui/bitstream/11683/60582/1/TPU925094.pdf#page=115) points to the 2018 Yakut geological information packet, the 2010 dredging project, the 2009 reserve study and the 2016 Drazhnik addendum. Seek the originals and the boundary with its datum. The [parcel listing](https://nedradv.ru/nedradv/ru/find_place?obj=48cdf6de830d494abc38a379c435683b) cites Order 112 of 1 March 2018. [Rosnedra Order 1310](https://rosnedra.gov.ru/activity/auktsiony-i-konkursy/izveshchenie_o_predstoyashchem_provedenii_auktsionov_rossypnoe_zoloto_respublika_sakha_yakutiya_keme/) concerns Most, a different reach. Its 853 kg figure is a C1 reserve amount. It cannot serve as annual output. [History ledger](Vugg-Water-history.csv) retains the Soviet-era accounts as retrospective evidence. Figure 5.3 shows altered grains at Most. Cavities and hydroxides alone cannot prove new growth in the placer.

## Qarhan, Qinghai · MV-44749

![Location of ISL1A in relation to the two outlines](Vugg-Qarhan.svg)

The original position of borehole ISL1A is **37°03′50″ N, 94°43′41″ E**. The core is in Bieletan. Neither mining survey contains the point, even though the wider salt-lake system is conspicuous. [Song et al. (2017), Figure 1 and §3.1](https://mdpi-res.com/d_attachment/minerals/minerals-07-00057/article_deploy/minerals-07-00057.pdf#page=3) describe extraction of interstitial brine and open transport to a pond entrance about 28 km away. Evaporation during transport changes the chemistry. That distance describes the authors’ process. It is not a measured line between our core and this polygon. Lake names cannot resolve the two lithium facilities CHN0492 and CHN0499. [The yearbook comparison](Vugg-Qin-evidence.csv) records collisions with different mine names.

### Ancient fluids

[Li et al. (2021), Table 1, p. 6](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2021.698229/pdf#page=6) reports 171 fluid inclusions grouped into 12 halite samples. [All 96 elemental means](Vugg-Water-inclusions.csv) retain sample, depth, age, inclusion count, element, units, [XML](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2021.698229/xml) row and column. The program checks both header spans and every row against the PDF.

* Mg, K and Ca are in **g/L**. Br, Sr, Li, B and Rb are in **mg/L**. The LA-ICP-MS calibration uses artificial standards and assumes **141.62 g/L Na**. This fixed value cannot independently confirm a sodium concentration. Three Br means print as 0.00. Retain those strings and avoid inferring an absence or a detection limit.
* The authors infer concentration, dilution and renewed concentration. The 25.32 m sample Q-9 has 5.07 g/L Mg. Q-3 at 5.00 m reaches 214.73 g/L. At 11.10 m Q-5 has the highest Ca and Sr means. The authors discuss a calcium-rich inflow. These means cannot establish covariance within individual inclusions.
* Using the printed relation, age in ka equals (depth in metres + 10.266) / 1.2091. Q-3 gives about 12.626 ka against 12.64 printed. Preserve both. The individual spectra, inclusion-level measurements and mapping between geological episodes and any particular recipe remain open.

### Regional brines and salt precipitation

[Song et al., Tables 1, 2 and 5](https://doi.org/10.3390/min7040057) provide three additional forms of evidence.

1. [Thirteen regional entries](Vugg-Water-pools.csv) separate interstitial, surface and subsurface fluids. Table 1 credits Zheng et al. (2002), reference 18. Preserve printed ranges, dashes and ratios. The Mg and Li columns differ by a factor of 1,000 in units.
2. [Thirteen X-ray diffraction rows](Vugg-Water-solids.csv) record percentages of halite, bischofite and carnallite. Carnallite first appears at 1.2944 g/cm³. Bischofite is already present in both earlier rows. Halite returns to 70% in row 6. Keep the final two densities in printed order, 1.3891 then 1.3692. Phase abundance in the collected solids gives limited sequence evidence. The rows do not establish a petrographic order of nucleation.
3. [Original and residual brines at 25 °C](Vugg-Water-ions.csv) retain the six molalities and calculated activity coefficients for each state. Multiply the printed molalities by the respective charges +1, +1, +1, +2, −1 and −2. The sums are −0.0001 and +0.0002 equivalents/kg. This is a unit and transcription check. It does not validate a thermodynamic model or an entire Vugg broth.

## How the water screen works

[Source: EC JRC/Google](https://global-surface-water.appspot.com/download) · Global Surface Water v1.5, occurrence, 1984–2024 · [source register](Vugg-Water-sources.csv) · [original Maus study and licence](Vugg-Maus.md)

We chose twelve 10° tiles. Four cover the Russian, Chinese, Mexican and Bukuka case studies. The other eight cover the largest groups of unmatched MV reference points on the same grid at [4564cbd](https://github.com/Syntaxswine/mineral-globe/commit/4564cbd48bd167c49a9c89a3b505a3a8067efe81). Only complete polygons within one selected tile enter the screen. This purposive sample cannot estimate global rates. The [country table](Vugg-Water-coverage.csv) separates screened and total unmatched leads. Eight screened polygons have no single assigned map unit.

In [Maus 2019](https://syntaxswine.github.io/mineral-globe/#maus), open the evidence filter. The browser keeps these comparisons separate from inventory totals.

| Screen | Outlines |
| --- | ---: |
| Screened polygons | 11,184 |
| Of those, no inventory position and no tested Tang & Werner intersection | 5,367 |
| Unmatched with 25 or more valid centres | 4,917 |
| Of those, at least half the centres reach 50% water occurrence | 12 |
| Of those 4,917, no positive occurrence value | 2,709 |
| Unmatched under 25 centres or beyond the pilot | 14,989 |

The [Irish survey](Vugg-Irish.md) places references inside 31 previously unmatched footprints outside the pilot. [Cyprus](Vugg-Cyprus.md) accounts for 12 further outlines outside this pilot. [Yukon](Vugg-Yukon.md) places references inside another 32 outside the pilot. The [federal inventory](Vugg-OAM.md) removes a further 36 from the unmatched set, ten within the pilot. The [Norwegian survey](Vugg-NGU.md) links positions to another 25 previously unmatched outlines outside the pilot. The [Swedish working records](Vugg-Berg.md) account for another 50 outside the pilot. [Mimosa South Hill](Vugg-ReefMap.md) puts an underground working reference inside MV-3391 in Zimbabwe. Its 13,815 valid cell centres had no positive water value. The sample leaves the unmatched set. This tells us nothing about groundwater in the workings. [Argentina](Vugg-Terrace.md) adds interior positions to 22 previously unmatched Maus outlines outside the pilot. [Ontario](Vugg-Lode.md) adds interior points to 124 previously unmatched outlines, 42 within the eligible pilot set. [Haileybury, MinCan row 52](https://syntaxswine.github.io/mineral-globe/#mine/MCN-52) places a limestone and lime reference inside [MV-37432](https://syntaxswine.github.io/mineral-globe/#mine/MV-37432). This removes one eligible outline from the pilot's unmatched group. Its 797 valid cell centres include 32 with a positive water value and 10 at or above 50%. The historical point gives no present water level. The [Namibian area comparison](Vugg-Rutile.md) places two licence interior markers, NMA-66B and NMA-185, inside MV-32834 and MV-37833 respectively. Both are outside the pilot. They change the unmatched count without supplying a water observation or a surveyed working. The [Brazilian title screen](Vugg-Lavra.md) places new markers inside 208 more previously unmatched outlines. Of these, 54 were in the pilot and all 54 met its threshold. Their pixel observations are unchanged. Seven more outlines outside the pilot now contain [Jamaican guide points](Vugg-Harbour.md). [Jordan and Fiji](Vugg-Jetty.md) account for four further outlines outside the pilot. Of 19,906 remaining unmatched outlines worldwide, 4,917 meet the pilot threshold. The other 14,989 lack a usable test here.

[Rooiberg and Glenover](Vugg-MinEx.md) now place MXA-45154 inside MV-32468 and MXA-101641 inside MV-34917. The two South African polygons leave the unmatched set. Their screened pixel counts remain unchanged. Both locations are coarse. These links cannot establish which part of a polygon was mined or flooded.

Two [DIADATA references](Vugg-Pipes.md), DIA-0635 and DIA-0651, now fall inside MV-42490 in Guyana. It leaves the unmatched set. The original 13,487 valid centres include 935 with a positive water value and 463 reaching 50% occurrence. The screen describes the polygon as a whole. No individual excavation is identified as flooded.

Read [cell counts](Vugg-Water-screen.csv) in nominal 0.00025° grid coordinates, with zero-based pixel offsets. Exclude values above 100 and keep zero distinct from missing. Use strict interior membership, including holes. Percentages describe the share of valid **cell centres** above a threshold. The three thresholds overlap. Neither surface area nor contemporaneous pond boundaries follow from these numbers. Salt crust, ice, turbid water, ephemeral channels and short-lived flooding can complicate interpretation. Zero recorded occurrence cannot prove dry conditions.

[Boundary ledger](Vugg-Water-boundary.csv) lists the 2,328 cells in 1,271 polygons where an independent GDAL scan disagrees with the centre test. All are within 0.00000001° of an edge. Recounting with either method leaves all comparison categories unchanged. The 25-cell cutoff is a display choice. It is not an accuracy claim. The two map plates use nearest-neighbour display in UTM. All numerical tests use the underlying native data.

### Bukuka

Reconstruct the [2019 study box](Vugg-Kukulbey-mines.csv) using the published figure calibration. [Neither polygon survey intersects it](Vugg-Water-controls.csv). The separate box test finds 11 of 28,865 nominal centres with any positive occurrence, none reaching 50%. That cannot exclude small, short-lived or poorly detected pools. We still need a pit plan with a sample key. The 2018 water table and 2019 rock samples stay separate.

### Reproduction

Store the 24 inputs in `source/occurrences/portal71` by the file names in the source register. Add each URL and UTC timestamp as plain-text `.url` and `.time` sidecars, without extra whitespace. Verify file lengths and SHA-256 first. See [Maus](Vugg-Maus.md) for the two parent surveys. In the research environment with Rasterio, Shapely 2.1, pyogrio, PyProj, NumPy, Pillow, lxml and Poppler, run `python water_mines.py` then `python water_maps.py`. Rebuild the public edition and run `python check_water.py --sources`. The test checks the raw files, recreates both plates, reads both forms of Table 1, repeats the source calculations and compares the browser tables. A second human reading of Figure 2.3 and the other printed maps is still valuable.

[Extraction](source/occurrences/water_mines.py) · [Map production](source/occurrences/water_maps.py) · [Audit](source/occurrences/check_water.py). The adapted Maus tables and both map plates carry [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) under the attribution in [Vugg-Maus.md](Vugg-Maus.md). The underlying studies and survey layers retain their own credits and terms.
