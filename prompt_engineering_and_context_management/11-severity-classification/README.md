# Question 11 — Explicit Severity Classification Criteria

**Suggested certification domain:** Anthropic Claude Architect — Prompt Engineering, Reliable Classification, Structured Outputs, and Evaluation. This is a study mapping, not an official exam-domain classification.

## Objective

Replace vague severity labels with explicit, testable criteria and a concrete example finding for every level. This exercise uses `critical`, `high`, `medium`, and `low`.

## Decision criteria

- **Critical:** confirmed immediate and severe safety, security, legal, or major financial exposure, or failure that makes the core system/output unusable. Example: active production credentials are publicly exposed.
- **High:** material correctness or control failure likely to cause a significant wrong business outcome, but below the critical threshold. Example: line items sum to 1,250.00 while the invoice total says 1,050.00.
- **Medium:** meaningful defect affecting a secondary requirement or causing limited operational impact, without material loss or core-function failure. Example: a required non-critical department metadata field is missing.
- **Low:** cosmetic/formatting variation that does not change meaning, correctness, or downstream processing. Example: `26 Dec 2026` instead of `2026-12-26` in a human-readable report.

Choose the highest severity directly supported by evidence. Do not infer unproven impact. If evidence is insufficient, set `needs_review` to `true` and explain what evidence is missing. Adapt thresholds to your organization's risk policy.

## Run

```bash
pip install -r requirements.txt
python main.py
python -m unittest -v
```
