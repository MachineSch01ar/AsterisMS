# Working in AsterisMS

[Home](README.md) · [Ideas](IDEAS.md) · [Projects](projects/README.md) · [Resources](resources/README.md)

Start with a change someone else can check. A question, a useful source, a correction and a reproducible negative result all have a place here.

## Choose a home

| What changed? | Where it goes |
| --- | --- |
| A question came up | Add one sentence to [research ideas](IDEAS.md). |
| An investigation could reach a conclusion or be released independently | [Start a project](docs/contributing/projects.md). |
| You compared alternatives for the same question | Create an [experiment record](templates/experiment.md) and add it to the project's [experiment index](templates/experiments.md). |
| You reran a comparison with another seed | Save a run locally and summarize the series in the experiment record. |
| A scientific choice could change how results are interpreted | Follow the [decision process](docs/methodology/decisions.md) and use the [record template](templates/sdr.md). |
| The next contributor needs to know what changed | Refresh that project's [memory](templates/project/MEMORY.md). |
| Several projects need the same paper, dataset description or definition | Link them to one [resource](resources/README.md). |

## Start a project

Check for overlap in the [project index](projects/README.md), then follow the [project setup guide](docs/contributing/projects.md). The [project template](templates/project/README.md) includes the overview, local book navigation, handoff and decision register.

## Keep the record coherent

A surprising comparison belongs in its experiment record. A subsequent change to the primary outcome warrants a scientific decision record and a disclosure of when the change was made. Link both from memory so someone can retrace the work. Follow the [evidence guide](docs/methodology/evidence.md) when recording a comparison or writing a report.

## Work with assistants

The [assistant guide](docs/contributing/assistants.md) describes how to scope a task and verify the outcome. The [skill directory](docs/skills.md) lists the available procedures. Repository-aware clients can read `AGENTS.md` and discover `.agents/skills/` directly.

## Share deliberately

Start code beside the question that motivated it. When projects need the same behavior and agree on its meaning, extract the smallest reusable part into `shared/<component>/`. Document its interface, checks and compatibility. Keep shared components independent of projects. Exchange reviewed, versioned outputs through a documented format.

For a report spanning projects, add `publications/<slug>/` when needed. Reference the exact reports and revisions. A project-specific tag such as `<slug>/v0.1.0` names a snapshot of the whole repository. It leaves the other projects' release schedules independent.

## Before sharing

The repository is public. Review the [privacy and disclosure checklist](docs/contributing/disclosure.md) before pushing any branch or opening a pull request. Confirm that you can share your contribution under the [applicable license](README.md#reuse-and-citation). Run [the documentation checks](docs/contributing/documentation.md#everyday-commands) locally.

Pull requests run the checks without publishing. A direct push or merge to `main` automatically publishes the combined book after validation. Complete any required research and disclosure review before that push or merge.
