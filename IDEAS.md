# Ideas

[Home](README.md) · [Projects](projects/README.md) · [Resources](resources/README.md)

Add a question in a single sentence. A possible first check is useful when you have one. These examples are unranked and exploratory. The project index tracks investigations that have begun.

| Open question | An initial check |
| --- | --- |
| Can a cell maturation assay help choose which compounds to test for early myelin formation? | Match the compounds and concentrations across the two screens. Measure how well one ranking predicts the other before training a model. [Assay notes](resources/myelin-assays.md) |
| Can an evidence graph distinguish findings that disagree from findings that concern different experimental conditions? | Ask two readers to classify a small set of claim pairs. Compare text similarity with explicit rules for species, outcome and tissue context. [Assay notes](resources/myelin-assays.md) |
| Do associations with remyelination persist across donors? | Compare pathway summaries within one tissue type. Keep every sample from the same donor together. [GSE283092](resources/README.md#repair) |
| How sensitive are apparent changes in lesion count to small differences in image alignment? | Test stability on repeated scans and controlled alignment changes. [MSLesSeg](resources/README.md#imaging) |
| Can wearable signals forecast fatigue beyond a person's recent self-reports? | Verify the timestamps and availability of repeated labels. Compare with the last known report on a later period. [Mobile and wearable observations](resources/README.md#wearables) |
| When do two definitions of disability progression give different answers? | Construct synthetic visit histories. Vary one relapse or visit date at a time and identify the first disagreement. |

## From idea to project

When a question has a concrete investigation, follow the [project setup guide](CONTRIBUTING.md#start-a-project) and copy the entire [project template](templates/project/README.md). Replace its entry here with a link to the project or remove the entry once the project index links to it. Keep detailed plans in the project.

If an idea needs more room, give it a short note under `ideas/` and link to it here. Create that directory with the first such note.
