---
name: asterisms-review-disclosure
description: "Inspect a proposed commit, research artifact or release for unintended disclosure, access restrictions, attribution issues and unsupported public claims before sharing."
---

# Review material before sharing

Define the precise files, audience and intended action. Review the actual material that would leave the workspace, including generated artifacts and any history bundled in an archive. Use permitted local inspection. Avoid uploading material to external checkers.

1. Inspect filenames, diffs, staged content, configuration, logs and embedded links for credentials, personal details, identifiers, private paths or access tokens. Review notebook outputs, image and document metadata, hidden sheets, caches and archive contents where relevant.
2. Consider combinations of indirect identifiers, small groups, free text and derived material that may reveal individuals. Check whether synthetic examples or coarser summaries would meet the purpose. Treat uncertain cases as unresolved.
3. Verify access, consent and redistribution constraints for each source and derived output. Check licenses, attribution, citation and usage conditions separately. Record what you could actually verify and which portions require responsible review.
4. Check public claims against the evidence and reported limitations. Ensure drafts, simulations and preliminary results are recognizable. Avoid exposing individual health details in the review itself.
5. For a finding, identify the location and category without quoting sensitive content. Recommend a specific remedy and recheck any authorized changes. Flag exposed secrets or prior history for controlled remediation.

For a book release, inspect the exact edition's `book/` tree, including HTML, print view, navigation, search index, approved image files and any shared appendix. Compare it with the requested scope. Use the [release checklist](../../../docs/contributing/disclosure.md) and report any missing review. Keep staging sources and build tools out of the release.

**Deliver** what was inspected, remaining limitations, blockers and next steps. Never treat a completed inspection as permission to publish, transmit, delete evidence or rewrite history.
