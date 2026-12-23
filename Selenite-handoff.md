# Naica and Sicily · selenite split test for the Vugg team

[Open the comparison](https://syntaxswine.github.io/mineral-globe/#selenite) · [Replay data](Vugg-Selenite.json) · [Executable checks](source/occurrences/selenite.cjs) · [Shared probe](source/occurrences/tsumeb.cjs) · [Tsumeb experiment](Tsumeb-handoff.md)

**The same gypsum hydration term explains the observed growth response at all three localities.** At [Vugg da1d0b9e](https://github.com/Syntaxswine/Vugg-Simulator/commit/da1d0b9e0f2845a2d16e503883e3e7144be84174), changing only the water-activity input inside gypsum saturation reproduced the tenfold trial. Freezing that term while changing the stored number reproduced the original. For Naica and Sicily this held through all measured steps and all three seeds. Tsumeb’s earlier crossed tests stop at its first selenite layer at step 70. The [permanent mediation test](Mediation.md) now follows all three sites through their default durations and checks local budgets and allocation histories.

The game was read from Git and executed offline. All probes and substitutions were confined to browser memory. These findings describe the named revision. They do not establish a preferred salinity or a reason to rescale the recipes.

## Questions for the game team

1. **Naica.** Did the scenario intend 500 ppm total S or 500 ppm S already available as sulfate? Check the [recipe note](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L1348-L1353), the redox split and the [cooling handler](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/70k-evaporite.ts#L121-L128) together. In this run the game distinguishes those quantities. Keep the present salinity as a conditional match pending that review.
2. **Sicily.** Can the author tie the initial 5 to a unit and a fluid generation? Keep the first dissolution event separate from the subsequent sulfate reduction. Neither growth sensitivity nor the salinity of the parent evaporite resolves this.
3. **Regression tests.** Compare growth and phase diagnostics separately. In Naica one can reproduce the entire recorded growth history while changing the reported phase confidence. A test of mineral counts alone would miss both effects.

## Intervention and results

Each group starts four new games with the same random seed. The first input is the stored bulk field. The second specifies which salinity the [water-activity function](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/20a-chemistry-activity.ts#L231-L268) uses during [selenite SI](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/40b-supersat-sulfate-Ksp.ts#L54-L91) only. The two crossed arms isolate this path. All other salinity readers, including the [phase assessment](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/24-pressure-science.ts#L264-L287), receive the stored field. No ions are added by the intervention. Event rules, starting material and random seed are held fixed within each group. Inventories can evolve after growth diverges.

| Site, seed 42 | Stored ‰ | Gypsum lookup ‰ | First layer μm | Cumulative μm | First phase assessment |
| --- | ---: | ---: | ---: | ---: | --- |
| Naica, original | 4 | 4 | 10.47849 | 2,845.023 | Gypsum |
| Naica, tenfold | 40 | 40 | 8.74964 | 2,333.297 | Uncertain |
| Naica, hold hydration | 40 | 4 | 10.47849 | 2,845.023 | Uncertain |
| Naica, hydration only | 4 | 40 | 8.74964 | 2,333.297 | Gypsum |
| Sicily, original | 5 | 5 | 13.75286 | 111.670 | Gypsum |
| Sicily, tenfold | 50 | 50 | 11.11799 | 84.008 | Gypsum |
| Sicily, hold hydration | 50 | 5 | 13.75286 | 111.670 | Gypsum |
| Sicily, hydration only | 5 | 50 | 11.11799 | 84.008 | Gypsum |

The cumulative values are the model’s `total_growth_um` at step 320 in Naica and step 200 in Sicily. They are not field measurements. Each tested run ended with one selenite crystal. The crystal had 320 zones in Naica and 10 in Sicily. Final crystal counts for every mineral matched within each site and seed.

| Site | Seed | First differing crystal · vertex | First layer decrease | Cumulative decrease |
| --- | ---: | --- | ---: | ---: |
| Naica | 42 | #1 · 472 | 16.50% | 17.99% |
| Naica | 7 | #1 · 706 | 16.50% | 18.02% |
| Naica | 289 | #1 · 1253 | 16.50% | 18.01% |
| Sicily | 42 | #5 · 352 | 19.16% | 24.77% |
| Sicily | 7 | #6 · 530 | 19.16% | 19.16% |
| Sicily | 289 | #7 · 1143 | 19.16% | 19.16% |

## Causal trace

For a given site and seed, local ion activities, ionic strength, pressure, temperature, the selenite nucleation step, the selected vertex and the first growth draw agree across the four arms. The [saturation calculation](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/40b-supersat-sulfate-Ksp.ts#L54-L91) adds 2 log₁₀(a_w) for gypsum. Anhydrite has no hydration term and its first-layer SI remains constant. In these cases the [gypsum gate](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/40b-supersat-sulfate-Ksp.ts#L148-L171) opens and [σ equals 10^SI](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/40-supersat-sulfate.ts#L454-L458). The [growth engine](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/60-engines-sulfate.ts#L489-L509) proposes 6 × (σ − 1) × a uniform draw. The [time multiplier](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/85b-simulator-nucleate.ts#L1378-L1395) is 5. The excess above 1 amplifies modest changes in σ.

### Naica · first growth at step 1

- At the opening, before the first [cooling pulse at 30](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L1386-L1393), the growth cell is at 55.99987 °C and 0.08 kbar. It contains 600 ppm Ca and 500 ppm total S. [Redox partitioning](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/20c-chemistry-redox.ts#L508-L539) makes 351.298 ppm available as sulfate-S. The [budget](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/19-mineral-stoichiometry.ts#L771-L775) draws from total S. This distinction is independent of the salinity question.
- In the growth cell I is 0.060278 mol/kg. Ca and sulfate activities are 0.00646704 and 0.00473215. Water activity goes from 0.9976 to 0.9770. SI falls from 0.123625 to 0.105501 and σ from 1.329306 to 1.274974. The [edge-of-gate modifier](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/43-initiative.ts#L135-L145) loses one point below 1.3. Final initiative falls from 21.26880 to 20.08894. Seed 42 draws 1.06066225.
- The nominal phase remains gypsum. The boundary falls from 58.996 to 57.451 °C, placing 56 °C inside the ±2.5 °C uncertainty band at 40‰. That diagnostic follows the stored field. The primary gypsum growth gate remains open in both cases. Both activity values are temperature extrapolations beyond 50 °C.
- [García-Ruiz et al. (2007), supplementary Fig. DR9a, p. 8](https://www.garciaruiz.net/Naica/Naica/Literatura_files/supplementary.pdf#page=8) reports a 0.31–1.9 mass % NaCl range from ice melting in 33 inclusions. The 4‰ proxy corresponds to 0.4 wt%, inside the reported range. The tenfold trial corresponds to 4 wt%, above it. This supports the existing conditional comparison only. [Mine waters](Vugg-Naica-water.csv) are a separate population.

### Sicily · first growth at step 15

- Both arms start undersaturated at step 1, with SI −0.058649 and −0.082496. The [step-15 pulse](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L4499-L4502) triggers the [dissolution handler](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/70n-sicily.ts#L34-L46), raising Ca from 600 to 800 ppm, sulfate-S from 300 to 400 ppm and pH from 6.0 to 6.3. The sulfur pools are explicit. The budget debits sulfate-S. The first subsequent sulfate reduction is scheduled at step 25.
- At 30 °C and 0.001 kbar, I is 0.091991 mol/kg. Ca and sulfate activities are 0.00763024 and 0.00476801. Water activity falls from 0.9970 to 0.9700. SI goes from 0.141990 to 0.118143, σ from 1.386725 to 1.312633 and initiative from 23.45111 to 23.21439. Seed 42 draws 1.18541379. Both phase assessments favor gypsum.
- The [scenario](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/data/scenarios.json5#L4443-L4453) labels the source as residual brine and gives 5 without an opening unit. [Rouwendaal et al. (2025), §§5.5–6](https://onlinelibrary.wiley.com/doi/full/10.1111/gbi.70015) discuss possibly elevated salinity during replacement at Monte Palco. This interpretation does not fix a numeric input for a later gypsum generation. The discriminating evidence would be inclusion chemistry and freezing observations tied to that generation.

## Material controls and limits

The first [allocation](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/85b-simulator-nucleate.ts#L1762-L1831) and [final budget](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/19-mineral-stoichiometry.ts#L1065-L1153) accept 100% of the proposed thickness in all 24 runs. On copies with that request fixed, the original budget, tenfold concentration multiplier and tenfold available Ca and S pools all accept the full request. Giving the budget half the required Ca or half the required sulfur reservoir separately halves the accepted thickness and identifies the correct limiter. This makes 120 budget checks. Matched snapshots also show that the concentration multiplier alone leaves SI unchanged at proposal and before debit. These tests do not model a chemically rebalanced brine.

The crossed histories match through the default durations within the quantities recorded. That is stronger than a match of first growth alone. Only the first layer has the detailed local and capacity controls. Later growth can include feedback through depletion, competition and random draws. The larger cumulative response in Sicily at seed 42 should not be treated as a universal percentage.

## Reproduction

1. From `source/occurrences`, use Node, Git and Playwright with Chromium or `CHANNEL=msedge`. Point the commands at a Vugg repository containing the pinned commit. Its checked-out branch can differ.
2. Run `node selenite.cjs /path/to/Vugg-Simulator --check` to verify saved calculations, fingerprints, source locators and agreement with the [seed 42](Vugg-salinity-replays.json) and [additional seed](Vugg-salinity-followup.json) baselines. Omit `--check` for a fresh offline replay compared to the saved result. Use `--write` only for deliberate regeneration.
3. Run `node tsumeb.cjs /path/to/Vugg-Simulator` to replay the reference experiment against [its original records](Vugg-Tsumeb.json). The shared probe captures conditions at proposal and debit separately.
4. In [the JSON](Vugg-Selenite.json), select a group by scenario and seed. Rows follow the four-arm order above. `changes.tenfold` gives the first differing initiative and crystal tuple. The two empty crossed-difference objects mean no mismatch was found. SHA-256 fingerprints cover the game, scenario file, linked source files and ordered step histories. Step numbers start at 1, tuple indices at 0. Histories include each step’s temperature, pressure, ionic strength, initiative calls (mineral, σ, base and final score) and crystals (mineral, birth step, zone count, cumulative μm), rounded to 12 significant digits. The stored salinity, phase assessment and intermediate diagnostics are separate from the history hashes.
