---
name: asterisms-start-project
description: "Create a new AsterisMS project from the full template when the researcher has chosen to begin an independent investigation. Use exploration for undecided ideas."
---

# Start an independent investigation

1. Confirm the intended question or deliverable and look for overlap in the [index](../../../projects/README.md). A new comparison for the same question can stay in the existing project. If the boundary is unclear, describe the overlap before creating a competing project.
2. Choose a stable lowercase slug with hyphens. Check for an existing directory or index link, including differences in case. Never merge into or overwrite an existing folder. In a partially initialized project, compare the [template](../../../templates/project/) and add only missing files within the requested scope.
3. Copy the whole template into `projects/<slug>/`. From the repository root, for a validated slug held in `slug`, use `mkdir "projects/$slug" && cp -R templates/project/. "projects/$slug/"` or equivalent filesystem operations.
4. Write a title, question, useful negative outcome and boundaries in `README.md`. Initialize `MEMORY.md` with the date, verified starting point, unresolved issues and smallest next check. Remove unused prompts. Keep `SDR/README.md` empty of records until there is an actual decision to document.
5. Register the project, normally as Exploring. Link it from the originating idea if present. Avoid introducing a stack, protocol or speculative folder tree.
6. Keep the template's `SUMMARY.md` beside the overview. Check that the local navigation includes the scientific decision register. The project index supplies the title and position in the main book.

**Check** that all four files exist, their relative links resolve, the index has exactly one entry and other projects remain intact. Run `./tools/docs/check` for the combined and standalone books. Report the project path and first check.
