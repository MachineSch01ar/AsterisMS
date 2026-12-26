---
name: asterisms-audit-dataset
description: "Evaluate the fitness, provenance, access conditions and potential biases of a dataset for a proposed research question before designing an analysis or interpreting results."
---

# Assess data fitness

State the intended inference, target population, prediction or observation time if relevant, and minimum evidence required. Start from the source documentation and permitted metadata. Use only inputs authorized for this purpose.

1. Verify the release, provenance, collection context, inclusion process, allowed use, access terms and any restrictions on outputs. If access is unclear, stop at documentation review and say what remains unverified.
2. Map each required concept to an actual field or observation. Check units, timestamps, availability at the relevant time, definitions, label creation, adjudication and uncertainty. Flag proxies and variables constructed after the event.
3. Establish the independent unit. Inspect repeats, nested observations, overlap across releases, sites and periods, missingness, attrition and selection. Where permitted, distinguish observed counts from counts reported in documentation.
4. Identify leakage routes, population shifts, confounding and unobservable groups. Describe a defensible partition or comparison and what it can establish. Avoid using held-out outcomes to tune the plan.
5. Keep any row-level checks in approved storage. Record reproducible procedures and only safe aggregate findings.

**Deliver** a mapping of required evidence to available fields, a judgment of fit for this particular question, limitations, access dependencies and the smallest check that would resolve remaining uncertainty. Propose a narrower question if warranted.
