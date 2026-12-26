# Privacy and disclosure

GitHub exposes the history of every public branch, including files left out of the book. This includes project memory and assistant instructions. Keep private records, identifiers, credentials and restricted files outside the checkout. Use authorized storage for controlled data. Refer to it through documented configuration and use synthetic examples in public tests.

## Review the material that will leave the workspace

- Inspect the staged changes, notebook output, logs, links, metadata and figures. Consider small groups and combinations of indirect identifiers. Check access conditions, consent, attribution and redistribution rights for each input and derived artifact.
- Keep bulk outputs outside Git. Record input releases, retrieval dates, permitted checksums, access instructions and transformations. Preserve the split recipe without publishing participant IDs.
- Check scientific claims against the evidence. Include comparisons, uncertainty, limitations, negative results and plausible alternative explanations. Mark simulated, preliminary and AI-generated material.
- Review the actual HTML, print view, search index and copied assets for the intended audience. Inspect standalone appendices separately. Automated file checks cannot decide whether a paragraph or figure is suitable for disclosure.

## Before a public push

1. Resolve open permission questions with the responsible researcher. Verify [license coverage and attribution](../../README.md#reuse-and-citation) and update citation metadata when authorship changes.
2. Inspect every outgoing commit, including author and committer addresses. A later deletion leaves the earlier version in history. See [GitHub's email settings](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) for using a private commit address.
3. Preserve reports, evidence, tool versions and the exact revision used. Run the [documentation checks](documentation.md#everyday-commands) and review the rendered book.
4. Confirm authorization for the audience and reviewed files before pushing. Resolve concerns before merging a contribution into `main`.

Every push to `main` triggers [automatic publication](documentation.md#publishing-on-github-pages). Validation can block a website update, but the Git commit is already public.
