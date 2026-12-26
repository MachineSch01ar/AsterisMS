---
name: asterisms-record-sdr
description: "Document a consequential scientific choice in one project's SDR directory. Use for a proposal, explicit decision, rejection, withdrawal, correction or supersession and the resulting register and memory changes."
---

# Maintain a scientific decision record

Use an SDR for a choice that changes interpretation, scope or comparability. Use an experiment record for observations. If the user asked only for discussion, offer draft reasoning in the reply and leave the repository unchanged.

## Establish scope

Read the project README, memory, `SDR/README.md` and related full records. Search filenames, the register and available history for reserved numbers. Use the next unused number above the highest, padded to at least four digits. Check for collisions before writing and again before integrating a branch. Preserve any published IDs.

## Document or resolve

- For a new choice, copy the [SDR template](../../../templates/sdr.md) to `SDR/SDR-NNNN-short-title.md`. State the question, alternatives including the status quo, criteria, evidence, uncertainty, downstream consequences and a specific reason to reconsider. Narrow the scope so the decision is unambiguous.
- Default to **Proposed**. Record **Accepted**, **Rejected** or **Withdrawn** only when explicitly decided by the responsible researcher. A direct, unambiguous decision in the current request counts. If the actual decision date is unknown, record that fact separately from the documentation date. Use a public role and paraphrase the basis. Avoid private quotes.
- Append a dated event and update the status field. Preserve resolved reasoning. Use a dated addendum for a factual correction. If a resolved choice is reconsidered, open a new record and link to the earlier one. Keep changes to an open proposal visible in its dated history.
- A proposed replacement leaves the old decision active. On acceptance, link the new record to its predecessor and the old record to its successor. Mark the old one **Superseded** and append the event to both histories. For partial changes, specify what is carried forward so no scope is left ambiguous.

## Reconcile

Update the [register](../../../templates/project/SDR/README.md) with one row per record, then use `asterisms-update-memory` to reflect what governs now. List affected protocols, code and prior conclusions. Preserve the conditions of past experiments.

The register supplies the book's navigation. Link each ID in the first column, start its record heading with that ID and keep status cells consistent. Run `./tools/docs/check` after changes.

**Check** that statuses and dates agree, links resolve in both directions, the replacement chain is acyclic and no two accepted choices conflict for the same scope. Surface unresolved conflicts for the researcher.
