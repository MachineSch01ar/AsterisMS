# Evidence and reproducibility

## Trace a source

For a paper, record a stable identifier, the sections or figures inspected and any missing text. For a review, include search dates, queries, eligibility rules, exclusions and how each claim was extracted. Note corrections, conflicting observations and limits of coverage. Check the primary source before relying on an AI-generated summary.

The shared [resource catalog](../../resources/README.md) describes potential sources. Document the release, access conditions, permitted transformations and exact input selection for an analysis in its project.

## Record a comparison

1. Define the question, unit of analysis, outcome, comparator, uncertainty measure and stopping rule. Preserve a dated confirmatory plan before inspecting held-out outcomes.
2. Create an [experiment record](../../templates/experiment.md) under `experiments/`. On the first comparison, create `experiments/README.md` from the [index template](../../templates/experiments.md) and add the index to the project summary.
3. Add a row linking the record in the first column. State the comparison and current progress or outcome. Keep one row per comparison. Additional runs with new seeds belong in the same record.
4. Record the code revision and local changes, environment, commands, permitted input manifest, preprocessing, split recipe, settings, randomness and output references. Keep bulk outputs outside Git.
5. Include every material attempt, failed check and deviation. State when the change occurred and what was already known. Link consequential changes to their [decision records](decisions.md).

## Report the result

Describe what was observed, what it might mean, alternative explanations and remaining uncertainty. Preserve the baseline and the conditions of each comparison. Link to evidence and reproduction instructions. Label exploratory results, simulations and AI-generated material clearly. Keep incomplete drafts in working notes until ready for inclusion.

When conclusions change, retain the original conditions and record the correction. Update affected reports and the project handoff. A report spanning projects should link to the specific revisions used.
