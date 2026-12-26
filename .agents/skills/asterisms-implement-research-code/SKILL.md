---
name: asterisms-implement-research-code
description: "Write, refactor or debug software, notebooks or tests that implement a research procedure in AsterisMS. Use when correctness of the implementation affects scientific interpretation."
---

# Implement the intended procedure

Read the project's design, relevant SDRs, run instructions, dependency files and nearby tests. Inspect the working tree. Identify the scientific behavior that must remain true before changing code.

1. Define inputs, units, shapes, missing values, expected outputs and failure conditions. Clarify ambiguities affecting the scientific claim. Preserve current behavior during a refactor unless the requested change includes a scientific correction.
2. Follow the local stack and conventions. Make the smallest coherent change. Keep data access configurable and transformations inspectable. Separate exploratory notebook state from the repeatable path to reported results.
3. Test a tiny synthetic example with an independently worked expected answer. Include a relevant edge case or deliberate failure. Check ordering, grouping, time boundaries, missingness and randomness where they matter. Verify that invalid inputs fail visibly.
4. Run relevant project checks. For notebooks, test a clean execution where permitted. Inspect outputs for disclosure, accidental dependencies and unintended changes to reported quantities.
5. If fixing a bug changes past conclusions, identify the affected records, explain the direction of the risk and flag reruns. Preserve old results with their original context.

**Deliver** the change, how it was validated, remaining limitations and any scientific consequences. State exactly which checks ran and why any requested ones remain incomplete.
