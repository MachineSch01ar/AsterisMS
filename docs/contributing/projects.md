# Starting a project

## Decide what belongs together

Check the [project index](../../projects/README.md) for overlap. A comparison for an existing question usually belongs in that project. An investigation that could reach a conclusion or be released independently can have a stable directory of its own.

## Create the initial files

1. Choose a stable lowercase slug with digits and single hyphens between words. Prefer the question over a particular model, date or status. Check for collisions, including differences in case.
2. Copy the entire [project template](../../templates/project/README.md) into a new `projects/<slug>/` directory. From the repository root, replace `your-question` in the following command. The copy only runs if creating the directory succeeds.

   ```sh
   mkdir projects/your-question && cp -R templates/project/. projects/your-question/
   ```

3. Write the question and scope in `README.md`. Describe a useful negative result. Initialize `MEMORY.md` with today's date, verified information, open questions and the next check. Remove unused prompts. Keep `SDR/README.md` empty of records until there is a real choice to document.
4. Keep `SUMMARY.md` beside the overview. It lists the project's chapters, initially just the decision register. The project title opens the overview automatically.
5. Add one row to the [project index](../../projects/README.md). Link the title to `<slug>/README.md` in the first column and provide the purpose, status, topics and latest report when available. Start at Exploring unless the investigation is already further along. Replace a corresponding idea with a link.
6. Run `./tools/docs/check` to validate the combined and standalone books. Inspect the changes before sharing.

## Grow the project as needed

| Optional path | Use |
| --- | --- |
| `protocol.md` | Planned comparisons, endpoints, selection rules and dated deviations |
| `background/` | Context specific to this investigation |
| `experiments/` | [Experiment index and records](../methodology/evidence.md#record-a-comparison) |
| `reports/` | Reviewed findings, figures and manuscripts |
| `notes/` and `notebooks/` | Working notes and exploration |
| `src/` and `tests/` | Independent implementation and checks |
| `_local/` and `runs/` | Ignored copies of permitted public inputs, scratch work and generated outputs |

Add a README for each new documentation section. Follow the [navigation rules](documentation.md#project-navigation) to register it. The project owns its environment, inputs and reproduction instructions. Preserve its path through status changes.
