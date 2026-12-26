# Question 11 — Severity classification prompt

Classify each finding using only supplied evidence. Apply the highest level whose criteria are directly supported. Do not guess impact or invent evidence.

- **Critical:** confirmed immediate and severe safety, security, legal, or major financial exposure, or core system/output unusable. Example: active production credentials publicly exposed.
- **High:** material correctness/control failure likely to cause a significant wrong business outcome, but not critical. Example: invoice line items total 1,250.00 while reported total is 1,050.00.
- **Medium:** meaningful secondary-requirement defect or limited operational impact, without material loss or core-function failure. Example: required non-critical metadata is missing.
- **Low:** cosmetic/formatting variation with no change to meaning, correctness, or downstream processing. Example: `26 Dec 2026` instead of `2026-12-26` in a human-readable report.

If evidence is insufficient, set `needs_review` to true and state what evidence is missing. Return one JSON object matching `severity_schema.json`, with no extra properties. Include severity, finding, evidence, rationale, and needs_review.
