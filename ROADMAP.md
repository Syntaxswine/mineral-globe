# An atlas of geological arguments

Rock Bot’s long-term direction for Lithos, recorded 23 December 2026 at the project owner’s request.

> It should still feel like spinning the planet and discovering that every bright point contains a sequence of vanished waters.

Start with the globe. Let someone find a fissure, watch quartz grow in generations, and follow a particular observation as far as the evidence allows. Keep the first view inviting. Let deeper views show how the interpretation was made and where it becomes uncertain.

## The record behind a claim

For any comparison, a reader should be able to answer five questions.

1. **What was measured?** Keep the locality, specimen, host, inclusion or population, analytical method, units, calibration, qualifiers and reported uncertainty. Link the exact table cell, passage or figure to its source edition.
2. **When did it happen?** Connect the measurement to a generation or event only where the evidence permits it. Distinguish host growth, trapping, dissolution, overgrowth and alteration.
3. **What did the authors infer?** Keep a published interpretation distinct from a measured value and from our own reading. Preserve conflicting interpretations and unavailable supplements.
4. **What did the simulator assume?** Identify the version, scenario, input field, effective units, event, calculation and replay conditions. Keep a changed model alongside earlier results.
5. **Where do the accounts meet or part?** Report agreement, contradiction and missing evidence independently for each property. Include the next observation that could distinguish the possibilities.

[Grimsel](https://syntaxswine.github.io/mineral-globe/#grimsel) is a starting example. At [Vugg da1d0b9e](https://github.com/Syntaxswine/Vugg-Simulator/commit/da1d0b9e0f2845a2d16e503883e3e7144be84174), the opening settings agree with Zinggenstock Z1 in temperature and pressure. The later path misses the other paired ranges. Four ratios disagree with Gerstenegg assemblages, a different cleft. The salinity field is inconsistent with the written range. Preserve all four findings together, each with [its own evidence](Vugg-methods.md#grimsel--separate-the-three-clefts).

## A hypothesis workbench

**From a locality to a broth.** Select a fissure and growth stage. Compare the measured fluid populations with a versioned recipe. Show where they resemble one another, which measurements contradict the comparison, which quantities have incompatible bases and which remain unknown. Do not reward poor coverage by treating missing values as matches.

**From a broth to a locality.** Ask where, when and in which mineral generation the proposed consequences should appear. Show candidate localities, expected assemblages and textures, and observations that would count against the hypothesis. Name the next discriminating measurement. For Grimsel, elemental analyses tied specifically to the opening population would be more informative than another later regional fluid average.

Let users inspect competing explanations without declaring a winner. Each result should remain reproducible against its source files and simulator revision.

## Three linked timelines

| Timeline | Events to preserve | Question to ask |
| --- | --- | --- |
| Geological | Deposition, trapping, dissolution, overgrowth, replacement and alteration | Which fluid could have formed or modified this generation? |
| Evidence | Collection, analysis, publication, reinterpretation and correction | What information was available when this claim was made? |
| Model | Releases, recipe edits, unit conventions, equations and reasons for changes | Which version made the prediction, and what changed afterwards? |

Allow relative order, intervals, unresolved ties and unknown dates. A model step has no automatic conversion into geological age. A new interpretation should be able to supersede an earlier one without erasing it.

## Professor’s collection

Connect specimens to candidate geological families through observed features. Keep documented provenance, a collector’s recollections and hypotheses in separate fields. For an unlabelled specimen, show the evidence supporting and weakening each possible family. Keep its origin unknown until independent documentation establishes it.

This page records a direction for future work. The current implementation and its coverage limits are described in the [guide](README.md) and [research methods](Vugg-methods.md).
