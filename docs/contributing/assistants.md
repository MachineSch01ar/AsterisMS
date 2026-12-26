# Working with AI

Start with the question, the intended output and the actions you are authorizing. A request to critique a study can end with feedback. A request to implement an agreed comparison should specify the project, permitted inputs and checks.

## Give the assistant a starting point

Repository-aware clients can read `AGENTS.md` and discover `.agents/skills/` directly. Other clients can follow the paths in the [assistant skill directory](../skills.md). The assistant should read the relevant project overview, memory, decision register and applicable full records before relying on them.

For example, ask an assistant to check whether the intended outcome matches what a cited source actually measured. A useful answer names the source location, the gap in inference and a small check that could change the conclusion.

## Review the handoff

Verify sources and commands, inspect the diff and distinguish attempted work from completed checks. Ask which assumptions changed and whether prior results need review. Identify AI-generated material and check it before relying on it. A responsible researcher resolves consequential scientific choices.

## Maintain the skill catalog

For a recurring task, add `.agents/skills/asterisms-<action>/SKILL.md` with matching name and description. Define the expected output and how to check it. Register the skill in the task table in `AGENTS.md`. The directory in the built book uses that table. Test a matching request, an unrelated request and a handoff to another skill. Keep project-specific assumptions in the project.

See the [Agent Skills specification](https://agentskills.io/specification), [Codex skills guide](https://developers.openai.com/codex/skills/) and [GitHub Copilot skills guide](https://docs.github.com/en/copilot/concepts/customizations/agent-skills).
