# Does salinity still act through gypsum hydration?

[Inspect the historical comparisons](https://syntaxswine.github.io/mineral-globe/#mediation) · [Run a GitHub check](https://github.com/Syntaxswine/mineral-globe/actions/workflows/selenite.yml) · [Saved evidence](Vugg-Mediation.json) · [Experiment](source/occurrences/mediation-run.cjs) · [Assertions](source/occurrences/mediation.cjs)

**At [Vugg da1d0b9e](https://github.com/Syntaxswine/Vugg-Simulator/commit/da1d0b9e0f2845a2d16e503883e3e7144be84174), the mediation test passed in nine scenario and seed combinations.** Freezing the water-activity input in gypsum saturation restored the recorded original history. Changing that input alone reproduced the recorded tenfold history. This holds for the tested interventions, seeds, observables and durations.

| Site | Stored salinity trial | First growth difference | Last step tested | Seeds |
| --- | --- | ---: | ---: | --- |
| Tsumeb | 2 → 20‰ | 70 | 200 | 42, 7, 289 |
| Naica | 4 → 40‰ | 1 | 320 | 42, 7, 289 |
| Sicily | 5 → 50‰ | 15 | 200 | 42, 7, 289 |

Four fresh games per combination give 36 runs and 8,640 steps. This extends the [first Tsumeb experiment](Tsumeb-handoff.md) from step 70 through 200. With seed 289, crystal 54 begins at step 70 and ends with eight zones. Crystal 58 begins at step 78 and ends with 123. The original and frozen arms finish with 31.844 and 397.671 μm of accumulated growth respectively for crystals 54 and 58. The tenfold and isolated arms finish with 28.215 and 315.902 μm. Those are simulated increments accumulated per crystal, not measured sizes.

## Four arms, two falsifiable predictions

| Arm | Stored field | Input to gypsum water activity | Required comparison |
| --- | --- | --- | --- |
| Original | Authored | Authored | Establish a growing selenite reference |
| Tenfold | ×10 | ×10 | Establish a measurable response |
| Frozen | ×10 | Authored | Reproduce Original at every step |
| Isolated | Authored | ×10 | Reproduce Tenfold at every step |

The [probe](source/occurrences/mediation-run.cjs) substitutes a salinity value in memory only when the [gypsum SI function](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/40b-supersat-sulfate-Ksp.ts#L54-L91) calls the [water-activity calculation](https://github.com/Syntaxswine/Vugg-Simulator/blob/da1d0b9e0f2845a2d16e503883e3e7144be84174/js/20a-chemistry-activity.ts#L231-L269). All other readers see the stored field. The tests require active lookups, distinct treatment and reference activities, a first-layer response, equal starting resources at the first debit, and a first σ ratio equal to the squared activity ratio within 10⁻⁸. A disconnected hook or four insensitive runs fail.

The two crossed comparisons must match all seven ordered histories. Continuous values are rounded to 12 significant digits before comparisons and SHA-256 hashing. Step numbers begin at 1. Indices within each history begin at 0.

| History | Recorded at each step |
| --- | --- |
| Selenite | Every selenite crystal’s ID, birth step, zone count, cumulative growth and last zone thickness |
| Bulk inventory | Ca, total S, sulfate-S if explicit, concentration multiplier |
| Local budget | Crystal ID, pre-debit quantities, requested and accepted thickness, post-debit quantities for each selenite budget call |
| Competition | Crystal ID, initiative, requested thickness, allocation fraction and minerals in the competing group |
| Initiative | Ordered calls for all minerals with σ, base and final initiative |
| All crystals | Ordered mineral, birth step, zone count and cumulative growth |
| Fluid state | Temperature, pressure and ionic strength |

The stored field itself, phase confidence and unobserved simulator state are outside those comparisons. In [Naica](Selenite-handoff.md#naica--first-growth-at-step-1), the separate phase assessment becomes uncertain at 40‰ even when growth matches the original. The [Sicily comparison](Selenite-handoff.md#sicily--first-growth-at-step-15) leaves the intended unit unresolved. No salinity target, ion budget or geological growth rate is validated by this regression.

## Run before a Vugg release

The [GitHub workflow](.github/workflows/selenite.yml) belongs to mineral-globe. On the workflow page choose **Run workflow** and supply a full public Vugg commit SHA or `main`. It resolves one SHA for the entire three-seed matrix. Relevant pushes to the globe’s main branch run the archive checks and replay seed 289 on the historical game. Relevant pull requests run the archive checks. Changes in the separate Vugg repository do not trigger this workflow automatically.

For an unpublished local commit, run from `source/occurrences` in this repo. Use Node 22 or newer, Git and Playwright with Chromium or an installed Chrome or Edge channel. The [loader](source/occurrences/vugg-snapshot.cjs) reads the committed game and scenario asset with Git, checks the bundled scenario bytes, blocks external network access in the browser and removes its temporary copy on exit. It does not use uncommitted game edits. Choose a trusted local revision.

```sh
node --test mediation.test.cjs
node mediation.cjs --check
node mediation.cjs /path/to/Vugg-Simulator
node mediation.cjs /path/to/Vugg-Simulator --ref HEAD --seed 289
node mediation.cjs /path/to/Vugg-Simulator --ref HEAD --output /path/to/new-run.json
```

- The first two commands work offline without a game checkout or Playwright. They verify the archive and exercise failure cases on disposable copies. They do not replay the simulator.
- Omitting `--ref` selects the historical commit. Other revisions are resolved once. Omitting `--seed` covers all three seeds in separate offline browser contexts. Specify 42, 7 or 289 for a focused run. The optional output must be a new file. The program writes completed observations before evaluating the contract so a failed comparison can be investigated.
- The live check compares arms **within the selected revision**. A different growth rate from the historical release is allowed. The historical check separately reconciles the first-layer hashes with [Tsumeb](Vugg-Tsumeb.json) and the complete original observables with [Naica and Sicily](Vugg-Selenite.json). Stored fingerprints are summaries. A fresh replay compares the actual ordered records.

## If a check fails

Read the scenario, seed, history, first differing step and before/after tuple in the failure. `necessity` compares frozen to original. `sufficiency` compares isolated to tenfold. Review the local budget or competing group before attributing a difference to water activity. A missing hook, changed recipe, changed duration or loss of the first growth response also stops the test. These failures require interpretation. A newly supported physical mechanism could legitimately break the old prediction. Preserve the earlier evidence and document any newly justified contract in a separate revision.
