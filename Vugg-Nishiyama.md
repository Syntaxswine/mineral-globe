# Nishiyama-higashi · one mean, two answers

This is a source addendum to the [Yano-Shokozan position review](https://syntaxswine.github.io/mineral-globe/#registers/gravel/positions/ASI-995). [Inspect the eight pairs and four growth stages in the globe](https://syntaxswine.github.io/mineral-globe/#registers/namur/jreadings/NH6). These research tables add no sampling position and change no scenario.

## Where the samples belong

**Do not use ASI-995 for the sampling location.** The USGS decimal and degree-minute coordinates both lead to the vicinity of Hiroshima city’s Aki ward. [Matsumoto, report 16, printed p. 2](https://hiroshima.repo.nii.ac.jp/record/2033724/files/GeoRepHiroshimaUniv_16_1.pdf#page=2) locates the mine district in Kawakita, about 8 km north of central Shobara. His Figure 4 on p. 8 includes a scale and cross sections. [The company directory](https://shokozan.jp/office/) separates its mine office from a Kawakita address. Neither is an excavation survey. The globe withholds ASI-995 from the map. It preserves the original point, its administrative intersection and the 80,345 m separation in the position review.

[Hida et al., 1996, p. 62](https://www.jstage.jst.go.jp/article/jcssjnendokagaku1961/36/2/36_2_62/_pdf#page=1) list seven distinct bodies in two host horizons. The [1994 study](https://doi.org/10.11456/shigenchishitsu1992.44.111) distinguishes Nishiyama-higashi from Nishiyama on p. 113, Figure 1. Figure 2 maps alteration zones in the studied deposit. The positions of the individual measured inclusions are unavailable. Keep the district symbol GSJ-12113 and Showa-Shokozan ASI-998 separate. A surveyed tie point on the historical workings plan would help locate this particular body.

## Eight pairs and a discrepancy

[Watanabe et al., pp. 115–117](https://www.jstage.jst.go.jp/article/shigenchishitsu1992/44/244/44_244_111/_pdf#page=6) report paired measurements on the same quartz-hosted fluid inclusions. NH1–NH8 are local transcription IDs in paragraph order. The [eight readings](Vugg-Nishiyama-readings.csv) are a subset of the observations behind the homogenization histograms. Figure 4a–d independently labels four of the salinities. The host in IIa is disseminated quartz in pyrophyllite.

| Zone | Homogenization temperature in °C paired with salinity in wt% NaCl equivalent |
| --- | --- |
| I | 315 / 1.1, 313 / 0.0, 316 / 0.0, 315 / 0.1, 301 / 0.3 |
| IIa | 214 / 0.0, 240 / 0.7, 186 / 3.4 |

The authors used a Linkam TH600 heating and freezing stage. They give errors of ±2 °C for homogenization and ±1 wt% NaCl equivalent for salinity. A reported 0.0 cannot establish pure water. Retain the 3.4 value even though the abstract emphasizes the more common 0.0–1.1 range.

The three IIa entries sum to 4.1, giving an unweighted mean of **1.3667**. Page 117, top left, instead gives **1.1**. Even rounding each input to the nearest tenth cannot explain that arithmetic difference. The difference is smaller than the reported single-measurement error. Extra digits describe the arithmetic only. The underlying worksheet or a different averaging population could settle it. No editorial replacement was made.

## What reaches the modeled fluid

The [calculation register](Vugg-Nishiyama-chain.csv) keeps the discrepancy beside the downstream assumptions. On p. 120, lower right, the paper uses the 1.1 mean for late quartz, assumes a Na–K–Cl system at 200 °C and applies a Na–K geothermometer. It estimates 0.16 mol/kg water Na and 0.01 mol/kg water K. The authors use an ionic strength of 0.17 and estimate K activity at 0.005. They place muscovite–kaolinite coexistence at pH 4.5 under those assumptions. These are model constraints. There is no independent Na or K assay in these eight pairs. The mineral isotope measurements on p. 117 have another material basis.

The [four-stage interpretation](Vugg-Nishiyama-growth.csv) follows the p. 111 abstract and keeps the p. 120 disagreement over the lower end of the diaspore–pyrophyllite range. The abstract gives 280 °C and the discussion says around 285 °C. Adjacent stages overlap in temperature. The source supplies their sequence. It does not assign one inclusion to each growth event.

## Replay

[Source manifest](Vugg-Nishiyama-sources.csv) · [extractor and checks](source/occurrences/nishiyama.py)

Use the same tsukumi64 cache and sidecar layout as the [C30 audit](Vugg-Gravel.md). Run `python nishiyama.py` from source/occurrences with pypdfium2. It re-extracts the eight pairs from the Japanese paragraph, tests the quoted calculation inputs, recomputes the mean, fingerprints the files and compares all four CSVs byte for byte. The growth sequence, methods and interpretation require visual review of the indicated passages. Use `--write` only for a deliberate regeneration.
