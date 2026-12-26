---
name: asterisms-run-experiment
description: "Execute an authorized experiment or comparison, capture settings and failures, and create a traceable record linking the plan, code, inputs and outputs."
---

# Run a traceable experiment

Read the protocol, accepted SDRs and execution instructions. Confirm authorized resources, input access and intended scope. Identify unresolved choices that could invalidate the comparison. Preserve a plan before accessing confirmatory outcomes.

1. Locate or create an [experiment record](../../../templates/experiment.md). Identify the exact source revision and relevant local changes, environment, input release or manifest, preprocessing, configuration, working directory, command, seeds, split recipe and compute requirements.
2. Use a distinct run identifier and output location. Keep generated bulk artifacts out of Git. Avoid overwriting earlier runs. For expensive work, estimate resources and run a small permitted check first.
3. Check expected inputs, independent units, partition integrity and baseline behavior. Stop affected work if a check undermines validity, confidentiality or the agreed budget. Record the failure and its implications.
4. Capture actual execution, deviations, errors, incomplete runs and retries. State what was known when a change was made. Never silently replace a failed attempt with a successful one or tune against protected outcomes.
5. Verify output completeness and plausibility. Keep permitted artifact references, summaries and checksums needed to reproduce the result. Inspect logs before including extracts.

Register each comparison in `experiments/README.md`. On the first comparison, copy the [experiment index](../../../templates/experiments.md) there and link that index in the project summary. Link each numbered record in the first column. Update progress or outcome after attempts and run `./tools/docs/check`. Keep bulk run artifacts out of both books.

**Deliver** the plan reference, attempts, observed outputs and unresolved issues. Distinguish a dry run from a full run. Use `asterisms-analyze-results` for interpretation and update memory if the project state changed.
