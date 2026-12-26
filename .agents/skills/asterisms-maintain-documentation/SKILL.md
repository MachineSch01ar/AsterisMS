---
name: asterisms-maintain-documentation
description: Maintain AsterisMS book navigation, register chapters, troubleshoot mdBook builds and validate shared or standalone documentation.
---

# Maintain the AsterisMS book

Read the [authoring guide](../../../docs/contributing/documentation.md) and relevant summary and registers. Scope the task to the requested documentation. Route scientific choices to `asterisms-record-sdr` and substantive report writing to `asterisms-write-report`.

1. Edit the authoritative Markdown. Preserve paths and anchors where possible. Update incoming links and check redirects when moving a published page.
2. Register shared pages in the [root summary](../../../SUMMARY.md). For investigations, use the [project index](../../../projects/README.md) and project-local summary. Mirror folders beneath their README pages. Only register decisions and experiments in the first column of their registers.
3. Check both the combined reading path and the affected standalone book, including headings, figures and the shared appendix. An omitted reference may be an intentional repository path. Never solve a broken link by importing operational content, restricted data or entire directories.
4. Run `./tools/docs/check` from the root. Diagnose failures at the source. Never edit generated output as a fix.

**Deliver** the affected chapters, checks performed and any unresolved links or disclosure questions. Use `asterisms-review-disclosure` before sharing. Local builds stay local. Every push or merge to `main` publishes the combined book after validation.
